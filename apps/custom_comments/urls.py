from django.urls import include, path

from .views import emoji_list, mention_query

urlpatterns = [
    path("mention/", mention_query, name="comments-mention-query"),
    path("emojis/", emoji_list, name="comments-emoji-list"),
    path("", include("django_comments.urls")),
]
