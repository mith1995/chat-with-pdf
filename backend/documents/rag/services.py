import logging
from functools import lru_cache

from django.conf import settings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document as LCDocument
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

logger = logging.getLogger(__name__)


class PDFProcessingError(Exception):
    """Raised when a PDF cannot be turned into a searchable index."""


# ---------------------------------------------------------------------------
# Model clients (created once and reused)
# ---------------------------------------------------------------------------
@lru_cache(maxsize=1)
def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    return GoogleGenerativeAIEmbeddings(
        model=settings.GEMINI_EMBEDDING_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
    )


@lru_cache(maxsize=1)
def get_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.GEMINI_CHAT_MODEL,
        google_api_key=settings.GOOGLE_API_KEY,
        temperature=0.2,
    )


# ---------------------------------------------------------------------------
# 1. PDF -> text pages
# ---------------------------------------------------------------------------
def extract_pages(pdf_path: str) -> list[LCDocument]:
    """Read a PDF and return one LangChain Document per non-empty page."""
    try:
        reader = PdfReader(pdf_path)
    except Exception as exc:
        raise PDFProcessingError(f"Could not read the PDF: {exc}") from exc

    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception as exc:
            raise PDFProcessingError("The PDF is password protected.") from exc

    pages: list[LCDocument] = []
    for page_number, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            pages.append(LCDocument(page_content=text, metadata={"page": page_number}))

    if not pages:
        raise PDFProcessingError(
            "No extractable text found. The PDF may be a scanned image (OCR needed)."
        )
    return pages


# ---------------------------------------------------------------------------
# 2. Build and save the FAISS index for one document
# ---------------------------------------------------------------------------
def build_index(document) -> dict:
    """
    Extract text, split into chunks, embed with Gemini and save a FAISS index
    in faiss_indexes/<document.id>/. Returns page and chunk counts.
    """
    pages = extract_pages(document.file.path)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.RAG_CHUNK_SIZE,
        chunk_overlap=settings.RAG_CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(pages)
    if not chunks:
        raise PDFProcessingError("The PDF produced no text chunks.")

    try:
        vector_store = FAISS.from_documents(chunks, get_embeddings())
    except Exception as exc:
        logger.exception("Embedding failed for document %s", document.id)
        raise PDFProcessingError(f"Embedding failed: {exc}") from exc

    document.index_dir.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(document.index_dir))

    return {"page_count": len(pages), "chunk_count": len(chunks)}


# ---------------------------------------------------------------------------
# 3. Ask a question against one document's index
# ---------------------------------------------------------------------------
PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful assistant that answers questions about a PDF document.\n"
            "Use ONLY the context below to answer. If the answer is not in the context, "
            "reply exactly: \"I couldn't find that information in this document.\"\n"
            "Do not use outside knowledge. Be clear and concise, and mention page "
            "numbers when useful.\n\n"
            "Context:\n{context}",
        ),
        ("human", "{question}"),
    ]
)


def _message_text(content) -> str:
    """Gemini can return a plain string or a list of content parts."""
    if isinstance(content, str):
        return content
    parts = []
    for part in content:
        if isinstance(part, str):
            parts.append(part)
        elif isinstance(part, dict) and part.get("type") == "text":
            parts.append(part.get("text", ""))
    return "".join(parts)


def answer_question(document, question: str) -> dict:
    """Retrieve the most relevant chunks and let Gemini answer from them only."""
    if not (document.index_dir / "index.faiss").exists():
        raise PDFProcessingError("This document has no search index yet.")

    # allow_dangerous_deserialization is needed because FAISS metadata is pickled.
    # It is safe here because we created these files ourselves, never from user uploads.
    vector_store = FAISS.load_local(
        str(document.index_dir),
        get_embeddings(),
        allow_dangerous_deserialization=True,
    )

    results = vector_store.similarity_search(question, k=settings.RAG_TOP_K)
    if not results:
        return {
            "answer": "I couldn't find that information in this document.",
            "pages": [],
        }

    context = "\n\n".join(
        f"[Page {doc.metadata.get('page', '?')}]\n{doc.page_content}" for doc in results
    )

    response = (PROMPT | get_llm()).invoke({"context": context, "question": question})
    answer = _message_text(response.content).strip()

    pages = sorted({doc.metadata.get("page") for doc in results if doc.metadata.get("page")})
    return {"answer": answer, "pages": pages}