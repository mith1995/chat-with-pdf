import shutil
from pathlib import Path

from django.conf import settings
from django.db import models


class Document(models.Model):
    class Status(models.TextChoices):
        PROCESSING = "processing", "Processing"
        READY = "ready", "Ready"
        FAILED = "failed", "Failed"

    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="pdfs/")
    uploaded_at = models.DateTimeField(auto_now_add=True)
    page_count = models.PositiveIntegerField(default=0)
    chunk_count = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PROCESSING
    )

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.id} - {self.title}"

    @property
    def index_dir(self) -> Path:
        """Folder holding this document's FAISS index (index.faiss + index.pkl)."""
        return Path(settings.FAISS_INDEX_DIR) / str(self.id)

    def delete(self, *args, **kwargs):
        # Clean up the PDF file and the FAISS index along with the DB row.
        if self.index_dir.exists():
            shutil.rmtree(self.index_dir, ignore_errors=True)
        if self.file:
            self.file.delete(save=False)
        super().delete(*args, **kwargs)


class ChatMessage(models.Model):
    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"

    document = models.ForeignKey(
        Document, on_delete=models.CASCADE, related_name="messages"
    )
    role = models.CharField(max_length=10, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "id"]

    def __str__(self):
        return f"{self.role}: {self.content[:40]}"