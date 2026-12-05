import logging
import os

from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import ChatMessage, Document
from .rag.services import PDFProcessingError, answer_question, build_index
from .serializers import (
    ChatMessageSerializer,
    ChatRequestSerializer,
    DocumentSerializer,
    UploadSerializer,
)

logger = logging.getLogger(__name__)


class UploadView(APIView):
    """POST /api/upload/ - save the PDF, build its FAISS index, return details."""

    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        serializer = UploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data["file"]
        title = serializer.validated_data.get("title") or os.path.splitext(
            uploaded_file.name
        )[0]

        document = Document.objects.create(title=title, file=uploaded_file)

        try:
            stats = build_index(document)
        except PDFProcessingError as exc:
            document.delete()  # removes DB row, PDF file and any partial index
            return Response({"error": str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        except Exception:
            logger.exception("Unexpected error while processing document %s", document.id)
            document.delete()
            return Response(
                {"error": "Something went wrong while processing the PDF."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        document.page_count = stats["page_count"]
        document.chunk_count = stats["chunk_count"]
        document.status = Document.Status.READY
        document.save(update_fields=["page_count", "chunk_count", "status"])

        return Response(DocumentSerializer(document).data, status=status.HTTP_201_CREATED)


class DocumentListView(ListAPIView):
    """GET /api/documents/ - all uploaded PDFs, newest first."""

    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    pagination_class = None


class DocumentMessagesView(APIView):
    """GET /api/documents/<id>/messages/ - saved chat history for one PDF."""

    def get(self, request, pk):
        document = get_object_or_404(Document, pk=pk)
        messages = document.messages.all()
        return Response(ChatMessageSerializer(messages, many=True).data)


class ChatView(APIView):
    """POST /api/chat/ - answer a question using only the selected PDF."""

    def post(self, request):
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        document = get_object_or_404(Document, pk=serializer.validated_data["document_id"])
        question = serializer.validated_data["question"]

        if document.status != Document.Status.READY:
            return Response(
                {"error": "This document is not ready for chat yet."},
                status=status.HTTP_409_CONFLICT,
            )

        try:
            result = answer_question(document, question)
        except PDFProcessingError as exc:
            return Response({"error": str(exc)}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        except Exception:
            logger.exception("Chat failed for document %s", document.id)
            return Response(
                {"error": "The AI service failed to respond. Please try again."},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        ChatMessage.objects.create(document=document, role=ChatMessage.Role.USER, content=question)
        ChatMessage.objects.create(
            document=document, role=ChatMessage.Role.ASSISTANT, content=result["answer"]
        )

        return Response(
            {
                "document_id": document.id,
                "question": question,
                "answer": result["answer"],
                "pages": result["pages"],
            }
        )