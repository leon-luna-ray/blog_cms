from functools import lru_cache

import emoji
from django.contrib.contenttypes.models import ContentType
from django.http import Http404, HttpResponseBadRequest, JsonResponse
from django.views.decorators.cache import cache_control
from django.views.decorators.http import require_GET
from wagtail.admin.views.generic import DeleteView
from wagtail.log_actions import log

from . import get_model


@require_GET
def mention_query(request):
    """Names of everyone who commented on an object, for @mentions."""
    app_label, _, model = request.GET.get("content_type", "").partition(".")
    object_pk = request.GET.get("object_pk")
    if not (app_label and model and object_pk):
        return HttpResponseBadRequest("content_type and object_pk are required")
    try:
        content_type = ContentType.objects.get_by_natural_key(app_label, model)
    except ContentType.DoesNotExist:
        raise Http404

    names = (
        get_model()
        .objects.filter(
            content_type=content_type,
            object_pk=object_pk,
            is_public=True,
            is_removed=False,
        )
        .order_by("user_name")
        .values_list("user_name", flat=True)
        .distinct()
    )
    return JsonResponse({"result": list(names)})


@lru_cache(maxsize=1)
def get_emojis():
    """Map each short name, e.g. "smile", to its emoji."""
    emojis = {}
    for char, data in emoji.EMOJI_DATA.items():
        if data["status"] != emoji.STATUS["fully_qualified"]:
            continue
        for name in [data["en"], *data.get("alias", [])]:
            emojis[name.strip(":")] = char
    return emojis


@require_GET
@cache_control(public=True, max_age=60 * 60 * 24)
def emoji_list(request):
    return JsonResponse(get_emojis())


class CommentDeleteView(DeleteView):
    """Hides the comment from the site but keeps the record."""

    page_title = "Remove comment"

    def delete_action(self):
        log(instance=self.object, action="wagtail.delete")
        self.object.is_removed = True
        self.object.save(update_fields=["is_removed"])
