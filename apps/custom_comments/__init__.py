# django-contrib-comments looks these two functions up through COMMENTS_APP


def get_model():
    from django_comments.models import Comment

    return Comment


def get_form():
    from .forms import CommentForm

    return CommentForm
