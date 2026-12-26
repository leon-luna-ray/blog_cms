import emoji
from django.template import Library

register = Library()


@register.filter
def emojize(value):
    """Turn short names such as :smile: into emoji."""
    return emoji.emojize(value, language="alias")
