# Chat with Any PDF

A RAG (Retrieval-Augmented Generation) app that lets you upload a PDF and ask natural-language questions about its contents — answers are grounded in the document, with source page citations.

## How it works

1. **Upload** — a PDF is uploaded, text is extracted, split into overlapping chunks, embedded, and stored in a vector index.
2. **Ask** — a question is embedded, the most relevant chunks are retrieved via similarity search, and an LLM generates an answer using only that retrieved context.
3. **Cite** — the answer is returned alongside the source chunks (page number + relevance score) it was grounded in.

Answers are strictly document-grounded — if the answer isn't in the document, the model says so rather than guessing or pulling in outside knowledge.

## Tech Stack

- **Frontend:** Streamlit
- **Backend:** FastAPI
- **Text extraction:** PyMuPDF
- **Text splitting:** LangChain (`RecursiveCharacterTextSplitter`)
- **Embeddings:** HuggingFace `BAAI/bge-small-en-v1.5`
- **Vector database:** Pinecone
- **LLM:** Groq (`openai/gpt-oss-120b`)

## Project Structure

```
RAG/
├── pipeline/
│   ├── __init__.py
│   ├── embedding_model.py     # shared embedding model instance
│   ├── pinecone_setup.py      # index creation/connection
│   ├── Indexing.py            # PDF extraction, chunking, embedding, upsert
│   └── Retreival.py           # query embedding, similarity search, context building
├── Backend/
│   └── fastAPI.py             # /upload_Pdf and /ask endpoints
├── Frontend/
│   └── app.py                 # Streamlit chat interface
└── README.md
```

## Setup

**1. Clone and install dependencies**

```bash
git clone <your-repo-url>
cd RAG
pip install fastapi uvicorn python-multipart streamlit requests pymupdf langchain-text-splitters langchain-huggingface pinecone groq python-dotenv
```

**2. Environment variables**

Create a `.env` file in the project root:

```
PINECONE_API_KEY=your_pinecone_api_key
GROQ_API_KEY=your_groq_api_key
```

**3. Run the backend**

```bash
uvicorn Backend.fastAPI:app --reload
```

Runs at `http://127.0.0.1:8000`. First startup takes a few seconds while the embedding model loads.

**4. Run the frontend**

In a separate terminal:

```bash
streamlit run Frontend/app.py
```

Opens at `http://localhost:8501`.

## API Endpoints

### `POST /upload_Pdf`
Accepts a PDF file (multipart/form-data). Clears the existing index and indexes the new document.

**Returns:**
```json
{ "message": "PDF uploaded and processed successfully", "session_id": "uuid" }
```

### `POST /ask`
Accepts a JSON body with the active `session_id` and a `question`.

**Request:**
```json
{ "session_id": "uuid", "question": "What is this document about?" }
```

**Returns:**
```json
{
  "answer": "...",
  "source_chunks": [
    { "text": "...", "page": 3, "score": 0.87 }
  ]
}
```

If `session_id` doesn't match the currently active document (e.g. a new PDF was uploaded since), the endpoint returns a `400` asking the client to re-upload.

## Design Notes

- **Single active document at a time** — each new upload wipes the previous document's vectors from the index rather than maintaining separate namespaces per session. `session_id` is used purely to validate that a question belongs to the currently active document.
- **Strictly grounded answers** — the LLM is instructed to answer only from retrieved context, and to say so explicitly when the document doesn't contain the answer, rather than falling back to outside knowledge.

## Non-Goals (v1)

- Multi-document / cross-document Q&A
- User authentication or multi-tenancy
- Persistent chat history across sessions
- Non-PDF file types

## Possible Next Steps

- Deployment (Streamlit Community Cloud for frontend, Render/Railway for backend)
- Real tool-calling-based web search fallback