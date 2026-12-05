from django.urls import path

from .views import ChatView, DocumentListView, DocumentMessagesView, UploadView

urlpatterns = [
    path("upload/", UploadView.as_view(), name="upload"),
    path("documents/", DocumentListView.as_view(), name="document-list"),
    path("documents/<int:pk>/messages/", DocumentMessagesView.as_view(), name="document-messages"),
    path("chat/", ChatView.as_view(), name="chat"),
]