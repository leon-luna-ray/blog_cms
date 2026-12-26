import logging
import re

from django.dispatch import receiver
from django_comments.signals import comment_was_posted

logger = logging.getLogger(__name__)


def extract_mentions(text):
    """Usernames mentioned as @name, without duplicates, in order."""
    names = (name.rstrip(".") for name in re.findall(r"(?<!\w)@([\w.+-]+)", text))
    return list(dict.fromkeys(name for name in names if name))


@receiver(comment_was_posted)
def process_comment(sender, comment, **kwargs):
    # The place to send notifications from, if they are ever wanted
    mentions = extract_mentions(comment.comment)
    if mentions:
        logger.info("Comment %s mentions %s", comment.pk, mentions)
