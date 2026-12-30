from django import forms
from django.contrib.auth.validators import UnicodeUsernameValidator
from django_comments.forms import CommentForm as BaseCommentForm


class CommentForm(BaseCommentForm):
    # No whitespace allowed, so that names can be @mentioned
    name = forms.CharField(
        label="Username", max_length=50, validators=[UnicodeUsernameValidator()]
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("url")

    def get_comment_create_data(self, site_id=None):
        self.cleaned_data["url"] = ""
        return super().get_comment_create_data(site_id=site_id)

    def get_content_type(self):
        return str(self.target_object._meta)

    def get_object_pk(self):
        return str(self.target_object.pk)
