from ..models import BlogCategory, Tag
from urllib.parse import urlparse, urlunparse
from django.http import QueryDict
from django.template import Library
from django.utils.safestring import mark_safe

from ..utils import render_markdown

register = Library()


# get all BlogCategory instances from the DB and display it in template
@register.inclusion_tag("base/components/categories_list.html", takes_context=True)
def categories_list(context):
    categories = BlogCategory.objects.all()
    return {
        "request": context.get("request"),
        "blog_page": context.get("blog_page"),
        "page": context.get("page"),
        "categories": categories,
    }


@register.inclusion_tag("base/components/tags_list.html", takes_context=True)
def tags_list(context):
    tags = Tag.objects.all()
    return {
        "request": context.get("request"),
        "blog_page": context.get("blog_page"),
        "tags": tags,
    }


@register.simple_tag()
def url_replace(request, **kwargs):
    (scheme, netloc, path, params, query, fragment) = urlparse(request.get_full_path())

    query_dict = QueryDict(query, mutable=True)

    for key, value in kwargs.items():
        query_dict[key] = value
    query = query_dict.urlencode()

    return urlunparse((scheme, netloc, path, params, query, fragment))


@register.simple_tag()
def post_page_date_slug_url(post_page, blog_page, absolute=False):
    post_date = post_page.post_date
    base_url = blog_page.full_url if absolute else blog_page.url
    return base_url + blog_page.reverse_subpage(
        "post_by_date_slug",
        args=(
            post_date.year,
            "{0:02}".format(post_date.month),
            "{0:02}".format(post_date.day),
            post_page.slug,
        ),
    )


@register.filter(name="markdown")
def markdown(value):
    # Only editors can write markdown blocks, so the HTML is trusted
    return mark_safe(render_markdown(value))
