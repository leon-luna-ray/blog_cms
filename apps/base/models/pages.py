from django.db import models
from wagtail.images.models import SourceImageIOError
from wagtail.models import Page
from wagtailmetadata.models import WagtailImageMetadataMixin
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel


class BasePage(WagtailImageMetadataMixin, Page):
    """
    Base model for building pages.
    """

    # SEO
    preview_thumbnail = models.ForeignKey(
        'base.AccessibleImage',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='+')

    promote_panels = Page.promote_panels + [
        FieldPanel('preview_thumbnail'),
    ]

    class Meta:
        abstract = True

    # Values for the wagtailmetadata {% meta_tags %} tag
    def get_meta_url(self):
        return getattr(self, 'canonical_url', None) or self.full_url

    def get_meta_title(self):
        return self.seo_title or self.title

    def get_object_title(self):
        site = self.get_site()
        if site and site.site_name:
            return f'{self.get_meta_title()} - {site.site_name}'
        return self.get_meta_title()

    def get_meta_description(self):
        return self.search_description or "Ray Luna's blog about technology and coffee."

    def get_twitter_card_type(self, request):
        # Pages without an image get the shared social card, see head_meta.html
        return 'summary_large_image'

    def get_meta_image(self):
        return self.preview_thumbnail

    def get_meta_image_rendition(self):
        try:
            return super().get_meta_image_rendition()
        except SourceImageIOError:
            # The file is missing: leave out the card image, still show the page
            return None

    def json_ld(self):
        json = {
            '@context': 'https://schema.org/',
            '@type': 'WebPage',
            'name': getattr(self, 'title'),
        }

        return json
