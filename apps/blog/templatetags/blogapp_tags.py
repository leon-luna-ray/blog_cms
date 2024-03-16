from ..models import BlogCategory, Tag
from urllib.parse import urlparse, urlunparse
from django.http import QueryDict
from django.template import Library, loader

register = Library()


# get all BlogCategory instances from the DB and display it in template
@register.inclusion_tag("base/components/categories_list.html", takes_context=True)
def categories_list(context):
    categories = BlogCategory.objects.all()
    return {
        "request": context.get("request"),
        "blog_page": context.get("blog_page"),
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



@register.simple_tag
def url_replace(request, **kwargs):
    (scheme, netloc, path, params, query, fragment) = urlparse(request.get_full_path())

    query_dict = QueryDict(query, mutable=True)
    
    for key, value in kwargs.items():
        query_dict[key] = value
    query = query_dict.urlencode()

    return urlunparse((scheme, netloc, path, params, query, fragment))
