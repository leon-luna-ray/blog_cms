from django.utils.text import Truncator
from wagtail import hooks
from wagtail.admin.ui.tables import BooleanColumn, Column
from wagtail.admin.viewsets.model import ModelViewSet
from wagtail.permission_policies import ModelPermissionPolicy
from wagtail.permissions import register_permission_policy

from . import get_model
from .views import CommentDeleteView


class CommentPermissionPolicy(ModelPermissionPolicy):
    """Comments are written on the site, the admin only moderates them."""

    def user_has_permission(self, user, action):
        return action != "add" and super().user_has_permission(user, action)


register_permission_policy(get_model(), CommentPermissionPolicy(get_model()))


class CommentViewSet(ModelViewSet):
    model = get_model()
    name = "blog_comments"
    menu_label = "Comments"
    icon = "comment"
    menu_order = 250
    add_to_admin_menu = True
    delete_view_class = CommentDeleteView
    form_fields = ["user_name", "user_email", "comment", "is_public", "is_removed"]
    list_display = [
        Column(
            "excerpt",
            label="Comment",
            accessor=lambda comment: Truncator(comment.comment).words(15),
        ),
        "user_name",
        "submit_date",
        Column("page", label="Page", accessor=lambda c: str(c.content_object or "")),
        BooleanColumn(
            "is_visible",
            label="Visible",
            accessor=lambda comment: comment.is_public and not comment.is_removed,
        ),
    ]
    list_filter = ["is_public", "is_removed"]
    search_fields = ["comment", "user_name"]
    ordering = ["-submit_date"]


@hooks.register("register_admin_viewset")
def register_comment_viewset():
    return CommentViewSet()
