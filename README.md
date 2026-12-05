# Chat with PDF

A full-stack Retrieval-Augmented Generation (RAG) web app that lets you upload a PDF and ask questions about it. Answers are generated from the content of the selected document.

## Features

- Upload PDF documents
- Automatic text extraction, chunking and embedding
- Separate FAISS index for each document
- Select a document from the sidebar
- Ask questions and get answers based on the PDF content
- Chat history and loading state

## Tech Stack

| Layer        | Technology                                    |
| ------------ | --------------------------------------------- |
| Backend      | Django, Django REST Framework                 |
| Frontend     | React.js, Tailwind CSS                        |
| AI           | LangChain, Google Gemini                      |
| Vector store | FAISS                                         |
| PDF parsing  | pypdf                                         |
| Database     | SQLite (development), PostgreSQL (production) |

## How It Works

1. **Upload:** The user uploads a PDF.
2. **Extract:** Text is read from the PDF using pypdf.
3. **Chunk:** The text is split into smaller overlapping parts.
4. **Embed:** Each chunk is converted into a vector using a Gemini embedding model.
5. **Store:** The vectors are saved in a FAISS index for that document.
6. **Retrieve:** For each question, the most relevant chunks are fetched.
7. **Answer:** Gemini generates an answer using those chunks as context.

## Getting Started

### Prerequisites

- Python 3.10 or higher
- Node.js and npm
- A Google Gemini API key

### Clone the repository

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

### Backend setup

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Frontend setup

Open a second terminal in the project root:

```bash
cd frontend
npm install
npm run dev
```

## Environment Variables

Create a `.env` file in the `backend` folder:

```
GOOGLE_API_KEY=your_api_key_here
```

Never commit the `.env` file.

## API Endpoints

| Method | Endpoint          | Description                     |
| ------ | ----------------- | ------------------------------- |
| POST   | `/api/upload/`    | Upload and index a PDF          |
| GET    | `/api/documents/` | List uploaded documents         |
| POST   | `/api/chat/`      | Ask a question about a document |

Example request for `/api/chat/`:

```json
{
  "document_id": 1,
  "question": "What is this document about?"
}
```

## Screenshots

_Add screenshots of the upload and chat screens here._

## Future Improvements

- User authentication
- Chat with multiple PDFs at once
- Show source page numbers with answers
- Streaming responses

## Author

**Mithalesh Pal**
