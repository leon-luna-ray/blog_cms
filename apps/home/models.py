from django.db import models

from wagtail.models import Page
from apps.base.models import BasePage


class HomePage(BasePage):
    max_count = 1
    template = 'home/home_page.html'
