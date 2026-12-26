from django.utils.functional import SimpleLazyObject
from wagtail.models import Site

from apps.blog.models import BlogPage


def blog_page(request):
    """Make the blog available everywhere, for the sidebar links and search."""

    def get_blog_page():
        site = Site.find_for_request(request)
        return site and BlogPage.objects.in_site(site).live().first()

    return {"blog_page": SimpleLazyObject(get_blog_page)}
