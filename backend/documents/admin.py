from django.contrib import admin

from .models import ChatMessage, Document

admin.site.register(Document)
admin.site.register(ChatMessage)