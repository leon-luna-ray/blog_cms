import datetime
import json
from types import SimpleNamespace
from unittest import mock

from django.contrib.auth import get_user_model
from django.core import mail
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django_comments import get_form, get_model
from wagtail.models import Site

from apps.blog.models import (
    BlogCategory,
    BlogPage,
    FormField,
    FormPage,
    PostDetail,
    PostPage,
    PostPageBlogCategory,
)
from apps.blog.timeline import LANES, build_timeline
from apps.custom_comments.receivers import extract_mentions


class BlogTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.site = Site.objects.get(is_default_site=True)
        cls.home = cls.site.root_page
        cls.blog = cls.home.add_child(instance=BlogPage(title="Blog", slug="blog"))
        cls.post = cls.add_post(
            "Espresso", [("paragraph", "<p>A <b>short</b> &amp; strong drink</p><p>Yes.</p>")]
        )
        cls.post.tags.add("coffee")
        cls.post.save()
        category = BlogCategory.objects.create(name="Drinks", slug="drinks")
        PostPageBlogCategory.objects.create(page=cls.post, blog_category=category)

    @classmethod
    def add_post(cls, title, body=(), day=1):
        body = [{"type": kind, "value": value} for kind, value in body]
        return cls.blog.add_child(
            instance=PostPage(
                title=title,
                slug=title.lower().replace(" ", "-"),
                body=json.dumps(body),
                post_date=datetime.datetime(2024, 3, day, tzinfo=datetime.timezone.utc),
            )
        )


class PageTests(BlogTestCase):
    post_url = "/blog/2024/03/01/espresso/"

    def test_home_page_has_categories_and_search(self):
        response = self.client.get("/")
        self.assertContains(response, "/blog/category/drinks/")
        self.assertContains(response, 'action="/blog/search/"')

    def test_works_without_blog(self):
        self.blog.delete()
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_blog_lists_post(self):
        response = self.client.get("/blog/")
        self.assertContains(response, f'href="{self.post_url}"')
        self.assertContains(response, "A short &amp; strong drink Yes.")

    def test_details_and_note(self):
        response = self.client.get(self.post_url)
        self.assertNotContains(response, 'class="details"')
        self.post.note = "Worth it"
        self.post.details.add(PostDetail(label="Roast", value="Medium"))
        self.post.save()
        for path in (self.post_url, "/blog/"):
            with self.subTest(path):
                response = self.client.get(path)
                self.assertContains(response, "<dt>Roast</dt>")
                self.assertContains(response, "<dd>Medium</dd>")
                self.assertContains(response, "Worth it")

    def test_older_and_newer_posts(self):
        self.add_post("Middle", day=2)
        self.add_post("Last", day=3)
        response = self.client.get("/blog/2024/03/02/middle/")
        self.assertContains(response, 'href="/blog/2024/03/01/espresso/" rel="prev"')
        self.assertContains(response, 'href="/blog/2024/03/03/last/" rel="next"')
        self.assertNotContains(self.client.get(self.post_url), 'rel="prev"')

    def test_timeline_needs_two_posts(self):
        self.assertNotContains(self.client.get("/blog/"), 'class="timeline"')
        self.add_post("Second", day=2)
        self.assertContains(self.client.get("/blog/"), 'class="timeline"')

    def test_pagination(self):
        for day in range(2, 13):
            self.add_post(f"Post {day}", day=day)
        first = self.client.get("/blog/")
        self.assertEqual(len(first.context["posts"]), 10)
        self.assertContains(first, "?page=2")
        self.assertEqual(len(self.client.get("/blog/?page=2").context["posts"]), 2)
        self.assertEqual(self.client.get("/blog/?page=99").context["posts"].number, 2)
        self.assertEqual(self.client.get("/blog/?page=x").context["posts"].number, 1)

    def test_filters(self):
        self.add_post("Unrelated", day=2)
        for path in ("tag/coffee/", "category/drinks/", "2024/03/01/"):
            with self.subTest(path):
                posts = self.client.get(f"/blog/{path}").context["posts"]
                self.assertEqual([post.title for post in posts], ["Espresso"])
        response = self.client.get("/blog/category/drinks/")
        self.assertContains(response, "Category: Drinks")
        self.assertContains(response, 'drinks/" aria-current="page"')
        self.assertEqual(self.client.get("/blog/2024/13/").status_code, 404)

    def test_search(self):
        self.add_post("Unrelated", day=2)
        response = self.client.get("/blog/search/?q=strong")
        self.assertEqual([p.title for p in response.context["posts"]], ["Espresso"])
        self.assertContains(response, "Search: strong")
        response = self.client.get("/blog/search/?q=strong&page=99")
        self.assertEqual(response.status_code, 200)

    def test_search_with_blog_as_site_root(self):
        # The rollback after this test does not undo the cached root paths
        self.addCleanup(Site.clear_site_root_paths_cache)
        self.site.root_page = self.blog
        self.site.save()
        self.assertContains(self.client.get("/"), 'action="/search/"')
        response = self.client.get("/search/?q=strong")
        self.assertEqual([p.title for p in response.context["posts"]], ["Espresso"])

    def test_site_search(self):
        response = self.client.get(reverse("search"), {"query": "espresso"})
        self.assertContains(response, "Espresso")

    def test_post_meta(self):
        response = self.client.get(self.post_url)
        canonical = f"{self.site.root_url}{self.post_url}"
        self.assertContains(response, f'<link rel="canonical" href="{canonical}"/>')
        self.assertContains(response, f'<meta property="og:url" content="{canonical}">')
        self.assertContains(response, "<title>", count=1)

    def test_markdown(self):
        self.add_post(
            "Markdown",
            [("markdown", "## Hi\n\n```python\nx = 1\n```\n\n$$x^2$$\n\n$5 or $6")],
        )
        response = self.client.get("/blog/markdown/")
        self.assertContains(response, "<h2>Hi</h2>")
        self.assertContains(response, 'class="language-python"')
        self.assertContains(response, '<script type="math/tex; mode=display">x^2')
        self.assertContains(response, "$5 or $6")
        self.assertContains(response, "tex-chtml.js")
        self.assertNotContains(self.client.get(self.post_url), "tex-chtml.js")

    def test_sitemap_and_robots(self):
        sitemap = self.client.get("/sitemap.xml")
        self.assertContains(sitemap, f"{self.post_url}</loc>", count=1)
        self.assertNotContains(sitemap, "/blog/espresso/")
        self.assertContains(self.client.get("/robots.txt"), "/sitemap.xml")

    def test_not_found(self):
        response = self.client.get("/nope/")
        self.assertContains(response, "could not be found", status_code=404)

    def test_dark_theme_cookie(self):
        self.client.cookies["theme"] = "dark"
        self.assertContains(self.client.get("/"), 'class="dark"')


class TimelineTests(SimpleTestCase):
    def build(self, *dates):
        posts = [SimpleNamespace(post_date=datetime.datetime(*date)) for date in dates]
        return build_timeline(reversed(posts))

    def test_true_distances(self):
        timeline = self.build((2024, 4, 1), (2024, 6, 16), (2024, 6, 30))
        # April to June is 91 days
        self.assertEqual(
            [point.left for point in timeline["points"]],
            [0, round(76 / 91 * 100, 2), round(90 / 91 * 100, 2)],
        )
        self.assertEqual([tick["date"].month for tick in timeline["ticks"]], [4, 5, 6])

    def test_labels_stay_clear_of_each_other(self):
        for days in ([1, 2], [1, 15, 16, 17, 30], [14, 15, 16, 17], range(1, 11)):
            with self.subTest(days):
                points = self.build(*((2024, 6, day) for day in days))["points"]
                labelled = [point for point in points if point.lane is not None]
                self.assertIs(points[-1].lane is None, False)
                for point in labelled:
                    self.assertLess(point.lane, LANES)
                    others = [other for other in labelled if other is not point]
                    self.assertTrue(point.fits(others))

    def test_long_range_has_few_ticks(self):
        ticks = self.build((2019, 11, 3), (2026, 2, 1))["ticks"]
        self.assertLessEqual(len(ticks), 5)
        self.assertTrue(all(tick["show_year"] for tick in ticks))


class CommentTests(BlogTestCase):
    def post_comment(self, **data):
        security = get_form()(self.post).generate_security_data()
        return self.client.post(
            reverse("comments-post-comment"),
            {
                "name": "ray",
                "email": "ray@example.com",
                "comment": "Nice :smile: <b>@ann</b>",
                "next": f"{self.post.url}#comments",
                **security,
                **data,
            },
        )

    def test_post_comment(self):
        response = self.post_comment()
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith("/blog/espresso/"))
        page = self.client.get(self.post.url)
        self.assertContains(page, "Nice 😄 &lt;b&gt;@ann&lt;/b&gt;")

    def test_invalid_comments(self):
        for data, status_code in (
            ({"name": "has space"}, 200),  # shows the form again
            ({"comment": ""}, 200),
            ({"honeypot": "spam"}, 400),
        ):
            with self.subTest(data):
                self.assertEqual(self.post_comment(**data).status_code, status_code)
        self.assertFalse(get_model().objects.exists())

    def test_mention_query(self):
        self.post_comment()
        url = reverse("comments-mention-query")
        params = {"content_type": "blog.postpage", "object_pk": self.post.pk}
        self.assertEqual(self.client.get(url, params).json(), {"result": ["ray"]})
        self.assertEqual(self.client.get(url).status_code, 400)
        params["content_type"] = "no.model"
        self.assertEqual(self.client.get(url, params).status_code, 404)

    def test_emoji_list(self):
        emojis = self.client.get(reverse("comments-emoji-list")).json()
        self.assertEqual(emojis["smile"], "😄")

    def test_extract_mentions(self):
        text = "Hi @ann, @bob. and @ann again, not me@example.com"
        self.assertEqual(extract_mentions(text), ["ann", "bob"])

    def test_admin_removes_comment_but_keeps_record(self):
        self.post_comment()
        comment = get_model().objects.get()
        self.client.force_login(
            get_user_model().objects.create_superuser("admin", "a@example.com", "pw")
        )
        self.assertContains(self.client.get(reverse("blog_comments:index")), "ray")
        edit = self.client.get(reverse("blog_comments:edit", args=[comment.pk]))
        self.assertEqual(edit.status_code, 200)
        self.client.post(reverse("blog_comments:delete", args=[comment.pk]))
        comment.refresh_from_db()
        self.assertTrue(comment.is_removed)
        self.assertNotContains(self.client.get(self.post.url), "@ann")


class ContactFormTests(BlogTestCase):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        cls.form_page = cls.home.add_child(
            instance=FormPage(
                title="Contact",
                slug="contact",
                to_address="owner@example.com",
                from_address="noreply@example.com",
                subject="Contact",
                thank_you_text="<p>Thanks!</p>",
            )
        )
        for label, field_type in (("Email", "email"), ("Message", "multiline")):
            FormField.objects.create(
                page=cls.form_page, label=label, field_type=field_type, required=True
            )

    def test_submission_sends_email_with_reply_to(self):
        self.assertContains(self.client.get("/contact/"), "g-recaptcha")
        with mock.patch("django_recaptcha.fields.ReCaptchaField.validate"):
            response = self.client.post(
                "/contact/",
                {
                    "email": "visitor@example.com",
                    "message": "Hello",
                    "g-recaptcha-response": "PASSED",
                },
            )
        self.assertContains(response, "Thanks!")
        self.assertEqual(mail.outbox[0].to, ["owner@example.com"])
        self.assertEqual(mail.outbox[0].reply_to, ["visitor@example.com"])
        self.assertIn("Message: Hello", mail.outbox[0].body)

    def test_captcha_is_required(self):
        self.client.post(
            "/contact/", {"email": "visitor@example.com", "message": "Hello"}
        )
        self.assertEqual(mail.outbox, [])
