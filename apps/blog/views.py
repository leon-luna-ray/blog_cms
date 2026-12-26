from django.views.generic import TemplateView
from wagtail.models import Site


class RobotsView(TemplateView):
    content_type = "text/plain"
    template_name = "robots.txt"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["wagtail_site"] = Site.find_for_request(self.request)
        return context
