import datetime
import re
from html import unescape

from django.http import Http404
from django.db import models
from django.utils import timezone
from django.utils.formats import date_format
from django.utils.functional import cached_property
from django.utils.html import strip_tags
from django.utils.text import Truncator
from django.core.paginator import Paginator
from modelcluster.fields import ParentalKey
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import Tag as TaggitTag, TaggedItemBase
from wagtail.models import Orderable, Page
from wagtail.admin.panels import (
    FieldPanel,
    FieldRowPanel,
    InlinePanel,
    MultiFieldPanel,
)
from wagtail.admin.mail import send_mail
from wagtail.contrib.forms.models import AbstractEmailForm, AbstractFormField
from wagtail.search import index
from wagtail.snippets.models import register_snippet
from wagtail.fields import RichTextField, StreamField
from wagtail.contrib.routable_page.models import RoutablePageMixin, route
from wagtailcaptcha.models import WagtailCaptchaEmailForm

from apps.base.models import BasePage
from apps.base.models.blocks import BodyBlock
from apps.blog.timeline import build_timeline
from apps.blog.utils import render_markdown


class BlogPage(RoutablePageMixin, BasePage):
    posts_per_page = 10

    # Describes the active filter, e.g. "tag: django". Set by the routes below.
    filter_type = None
    filter_term = None
    filter_slug = None

    def get_paginated_posts(self, request, qs):
        # get_page() falls back to the first/last page for invalid numbers
        return Paginator(qs, self.posts_per_page).get_page(request.GET.get("page"))

    def get_posts(self):
        return PostPage.objects.descendant_of(self).live().order_by("-post_date")

    def get_context(self, request, *args, **kwargs):
        context = super(BlogPage, self).get_context(request, *args, **kwargs)
        context["blog_page"] = self
        context["posts"] = self.get_paginated_posts(request, self.posts)
        context["timeline"] = build_timeline(context["posts"])
        return context

    @route(r"^(\d{4})/$")
    @route(r"^(\d{4})/(\d{2})/$")
    @route(r"^(\d{4})/(\d{2})/(\d{2})/$")
    def post_by_date(self, request, year, month=None, day=None, *args, **kwargs):
        try:
            date = datetime.date(int(year), int(month or 1), int(day or 1))
        except ValueError:
            raise Http404
        self.filter_type = "date"
        self.filter_term = year
        self.posts = self.get_posts().filter(post_date__year=year)
        if month:
            self.filter_term = date_format(date, "F Y")
            self.posts = self.posts.filter(post_date__month=month)
        if day:
            self.filter_term = date_format(date)
            self.posts = self.posts.filter(post_date__day=day)
        return self.render(request)

    @route(r"^(\d{4})/(\d{2})/(\d{2})/(.+)/$")
    def post_by_date_slug(self, request, year, month, day, slug, *args, **kwargs):
        post_page = self.get_posts().filter(slug=slug).first()
        if not post_page:
            raise Http404
        return post_page.serve(request)

    @route(r"^tag/(?P<tag>[-\w]+)/$")
    def post_by_tag(self, request, tag, *args, **kwargs):
        self.filter_type = "tag"
        self.filter_slug = tag
        names = TaggitTag.objects.filter(slug=tag).values_list("name", flat=True)
        self.filter_term = names.first() or tag
        self.posts = self.get_posts().filter(tags__slug=tag)
        return self.render(request)

    @route(r"^category/(?P<category>[-\w]+)/$")
    def post_by_category(self, request, category, *args, **kwargs):
        self.filter_type = "category"
        self.filter_slug = category
        names = BlogCategory.objects.filter(slug=category).values_list("name", flat=True)
        self.filter_term = names.first() or category
        self.posts = self.get_posts().filter(categories__blog_category__slug=category)
        return self.render(request)

    @route(r"^search/$")
    def post_search(self, request, *args, **kwargs):
        search_query = request.GET.get("q", "").strip()
        self.posts = self.get_posts()
        if search_query:
            self.filter_type = "search"
            self.filter_term = search_query
            self.posts = self.posts.search(search_query)
        return self.render(request)

    @route(r"^$")
    def post_list(self, request, *args, **kwargs):
        self.posts = self.get_posts()
        return self.render(request)

    def get_sitemap_urls(self, request=None):
        # Posts are listed here with their dated URLs, see PostPage below
        return super().get_sitemap_urls(request) + [
            {"location": post.canonical_url, "lastmod": post.last_published_at}
            for post in self.get_posts()
        ]


class PostPage(BasePage):
    header_image = models.ForeignKey(
        "base.AccessibleImage",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    tags = ClusterTaggableManager(through="blog.PostPageTag", blank=True)
    note = models.CharField(
        max_length=120,
        blank=True,
        help_text="A short remark, shown in handwriting under the title.",
    )
    body = StreamField(BodyBlock(), blank=True, use_json_field=True)
    post_date = models.DateTimeField(
        verbose_name="Post date", default=timezone.now
    )

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["blog_page"] = self.blog_page
        return context

    @cached_property
    def blog_page(self):
        return self.get_parent().specific

    @cached_property
    def canonical_url(self):
        from apps.blog.templatetags.blogapp_tags import post_page_date_slug_url

        blog_page = self.blog_page
        return post_page_date_slug_url(self, blog_page, absolute=True)

    @cached_property
    def older_post(self):
        return self.blog_page.get_posts().filter(post_date__lt=self.post_date).first()

    @cached_property
    def newer_post(self):
        posts = self.blog_page.get_posts().filter(post_date__gt=self.post_date)
        return posts.order_by("post_date").first()

    @cached_property
    def excerpt(self):
        """Search description, or else the start of the first text block."""
        if self.search_description:
            return self.search_description
        for block in self.body:
            if block.block_type == "paragraph":
                html = block.value.source
            elif block.block_type == "markdown":
                html = render_markdown(block.value)
            else:
                continue
            # Keep words in neighbouring blocks apart once tags are removed
            html = re.sub(r"</(p|li|h[1-6]|td|th|pre)>|<br\s*/?>", r"\g<0> ", html)
            text = unescape(strip_tags(html))
            if text.strip():
                return Truncator(" ".join(text.split())).words(40)
        return ""

    @cached_property
    def has_markdown(self):
        return any(block.block_type == "markdown" for block in self.body)

    def get_meta_description(self):
        return self.excerpt

    def get_meta_image(self):
        return self.preview_thumbnail or self.header_image

    def get_sitemap_urls(self, request=None):
        return []

    search_fields = BasePage.search_fields + [
        index.SearchField("body"),
    ]

    content_panels = BasePage.content_panels + [
        FieldPanel("header_image"),
        FieldPanel("note"),
        InlinePanel(
            "details",
            label="Detail",
            heading="Details",
            help_text="Facts for the log, such as Roast: Medium or Stack: Django.",
        ),
        FieldPanel("body"),
        InlinePanel("categories", label="Category"),
        FieldPanel("tags"),
    ]

    settings_panels = BasePage.settings_panels + [
        FieldPanel("post_date"),
    ]


class PostDetail(Orderable):
    page = ParentalKey(PostPage, on_delete=models.CASCADE, related_name="details")
    label = models.CharField(max_length=20)
    value = models.CharField(max_length=120)

    panels = [
        FieldRowPanel([FieldPanel("label"), FieldPanel("value")]),
    ]

    def __str__(self):
        return f"{self.label}: {self.value}"


@register_snippet
class BlogCategory(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, max_length=80)
    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
    ]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"


@register_snippet
class Tag(TaggitTag):
    class Meta:
        proxy = True


class PostPageBlogCategory(models.Model):
    page = ParentalKey(
        "blog.PostPage", on_delete=models.CASCADE, related_name="categories"
    )
    blog_category = models.ForeignKey(
        "blog.BlogCategory", on_delete=models.CASCADE, related_name="post_pages"
    )
    panels = [
        FieldPanel("blog_category"),
    ]

    class Meta:
        unique_together = ("page", "blog_category")


class PostPageTag(TaggedItemBase):
    content_object = ParentalKey("PostPage", related_name="post_tags")


class FormField(AbstractFormField):
    page = ParentalKey(
        "blog.FormPage", on_delete=models.CASCADE, related_name="form_fields"
    )


class FormPage(BasePage, WagtailCaptchaEmailForm):
    thank_you_text = RichTextField(blank=True)

    content_panels = AbstractEmailForm.content_panels + [
        InlinePanel("form_fields", label="Form fields"),
        FieldPanel("thank_you_text"),
        MultiFieldPanel(
            [
                FieldRowPanel(
                    [
                        FieldPanel("from_address"),
                        FieldPanel("to_address"),
                    ]
                ),
                FieldPanel("subject"),
            ],
            "Email notification",
        ),
    ]

    def send_mail(self, form):
        """Same as Wagtail's, but replying to the email answers the visitor."""
        reply_to = [
            form.cleaned_data[field.clean_name]
            for field in self.get_form_fields()
            if field.field_type == "email" and form.cleaned_data.get(field.clean_name)
        ]
        send_mail(
            self.subject,
            self.render_email(form),
            [address.strip() for address in self.to_address.split(",")],
            self.from_address,
            reply_to=reply_to[:1],
        )
