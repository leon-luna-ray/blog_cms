from ..models import BlogCategory, Tag
from django.template import Library, loader

register = Library()


# get all BlogCategory instances from the DB and display it in template
@register.inclusion_tag("base/components/categories_list.html", takes_context=True)
def categories_list(context):
    categories = BlogCategory.objects.all()
    return {
        "request": context["request"],
        "blog_page": context["blog_page"],
        "categories": categories,
    }


@register.inclusion_tag("base/components/tags_list.html", takes_context=True)
def tags_list(context):
    tags = Tag.objects.all()
    return {
        "request": context["request"],
        "blog_page": context["blog_page"],
        "tags": tags,
    }
