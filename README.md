# Enterprise Private AI Assistant

A complete local-first Enterprise AI Assistant prototype with Retrieval Augmented Generation (RAG), hybrid search, document ingestion, website scraping, image extraction, analytics, and a React chat interface.

## System Architecture

### High-Level Components

- Frontend: React.js + Tailwind CSS
- Backend API: FastAPI
- Relational database: SQLite
- Vector database: ChromaDB
- Local LLM runtime: Ollama
- Embeddings: sentence-transformers (`all-MiniLM-L6-v2`)
- Keyword search: `rank-bm25`
- File monitoring: `watchdog`
- Website scraping: BeautifulSoup + httpx

### Request Flow

1. User sends a query from the React chat UI.
2. FastAPI stores the user message in SQLite.
3. Backend runs hybrid retrieval:
   - Semantic vector search in ChromaDB
   - BM25 keyword search over ingested chunks
4. Backend merges and re-ranks results.
5. Retrieved chunks are assembled into a grounded prompt.
6. Ollama generates the final answer locally.
7. Response, citations, images, and query telemetry are returned to the UI.
8. Assistant response and analytics are stored in SQLite.

### Ingestion Flow

1. A document arrives from one of three sources:
   - `backend/data/company_docs/`
   - Uploaded document pending approval
   - Website documentation scrape
2. Text is extracted.
3. Document is chunked into roughly 500-word chunks with overlap.
4. Embeddings are generated using `all-MiniLM-L6-v2`.
5. Chunks and metadata are stored in ChromaDB.
6. Metadata includes:
   - `document_name`
   - `page_number`
   - `section_title`
   - `image_path`

### Storage Design

#### SQLite Tables

- `conversations`
- `messages`
- `query_logs`
- `document_records`

#### ChromaDB Collection

- `enterprise_docs`

## Directory Structure

```text
project_root/
├── README.md
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── run_backend.bat
│   ├── run_backend.sh
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── chat_router.py
│   │   ├── conversation_router.py
│   │   ├── ingestion_router.py
│   │   ├── models.py
│   │   ├── database.py
│   │   ├── vector_store.py
│   │   ├── rag_pipeline.py
│   │   ├── embeddings.py
│   │   ├── llm_interface.py
│   │   ├── website_scraper.py
│   │   ├── folder_watcher.py
│   │   ├── document_loader.py
│   │   ├── chunking.py
│   │   ├── image_handler.py
│   │   └── auto_title_generator.py
│   ├── chroma_db/
│   └── data/
│       ├── company_docs/
│       │   ├── axle_manual.txt
│       │   ├── gearbox_design.txt
│       │   └── product_specifications.txt
│       ├── uploaded_docs/
│       ├── pending_docs/
│       └── images/
└── frontend/
    ├── package.json
    ├── postcss.config.js
    ├── tailwind.config.js
    ├── run_frontend.bat
    ├── run_frontend.sh
    ├── public/
    │   └── index.html
    └── src/
        ├── App.js
        ├── index.js
        ├── index.css
        ├── components/
        │   ├── AnalyticsDashboard.jsx
        │   ├── ChatSidebar.jsx
        │   ├── ChatWindow.jsx
        │   ├── MessageBubble.jsx
        │   ├── SettingsPanel.jsx
        │   ├── SourceCitation.jsx
        │   └── UploadDocument.jsx
        ├── pages/
        │   ├── ChatPage.jsx
        │   └── SettingsPage.jsx
        ├── services/
        │   ├── api.js
        │   ├── chatService.js
        │   └── documentService.js
        └── styles/
```

## Backend API Endpoints

### Chat

- `POST /chat`
- `GET /conversations`
- `POST /conversations`
- `GET /conversations/{conversation_id}`
- `DELETE /conversations/{conversation_id}`
- `GET /messages/{conversation_id}`

### Ingestion

- `POST /upload_document`
- `POST /approve_document`
- `GET /documents`
- `POST /fetch_website_docs`
- `POST /generate_embeddings`
- `GET /vector_store_stats`

### Monitoring

- `GET /analytics`
- `GET /health`

## Local Model Installation Instructions

### 1. Install Ollama

Windows:

1. Download Ollama from https://ollama.com/download
2. Install it normally.
3. Open a terminal and confirm installation:

```powershell
ollama --version
```

### 2. Pull Local Models

Recommended:

```powershell
ollama pull mistral
ollama pull llama3
```

The project defaults to `mistral` for generation.

### 3. Start Ollama

Ollama usually runs as a background service on Windows. Confirm with:

```powershell
ollama list
```

Expected API endpoint:

- `http://localhost:11434`

## Vector Database Setup

This project uses embedded persistent ChromaDB. No separate server is required.

- Chroma persistence folder: `backend/chroma_db/`
- Collection name: `enterprise_docs`

Once you ingest documents, the embeddings are stored automatically.

## Backend Setup Instructions

From the project root:

```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Alternative Windows helper script:

```powershell
cd backend
.\run_backend.bat
```

Backend will run at:

- `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`

## Frontend Setup Instructions

From the project root:

```powershell
cd frontend
npm install
npm start
```

Alternative Windows helper script:

```powershell
cd frontend
.\run_frontend.bat
```

Frontend will run at:

- `http://localhost:3000`

## Full Local Run Sequence

Start components in this order:

1. Start Ollama.
2. Start backend with `python main.py` inside `backend`.
3. Start frontend with `npm start` inside `frontend`.
4. Open `http://localhost:3000`.

## Initial Data Load

The folder `backend/data/company_docs/` already contains example engineering documents:

- `axle_manual.txt`
- `gearbox_design.txt`
- `product_specifications.txt`

After the backend starts, generate embeddings for them.

Option 1: Use the Settings page in the UI and click `Generate Embeddings`.

Option 2: Call the endpoint manually:

```powershell
Invoke-RestMethod -Method Post -Uri http://localhost:8000/generate_embeddings -ContentType "application/json" -Body "{}"
```

## Example Prompts

Use these to test the assistant:

- `What are the torque specifications for the AX-7500 axle ring gear bolts?`
- `Compare the operating temperatures of BRK-9000 and TC-2200.`
- `Which lubricant is recommended for the GB-3200 gearbox?`
- `List the part numbers for the TC-2200 turbocharger.`
- `What is the maximum braking torque of BRK-9000?`
- `Compare AX-7500 and GB-3200 service intervals.`
- `Which product is suitable for hybrid vehicles?`
- `What are the DTC codes supported by EPS-4500?`

## Example Website Ingestion Test

In the Settings page:

1. Open `Settings`.
2. Use `Fetch Website Documentation`.
3. Enter a documentation URL.
4. Choose `max pages`.
5. Click `Fetch`.

The scraper will:

- Download same-domain pages
- Extract text
- Chunk content
- Generate embeddings
- Store them in ChromaDB

## Document Upload and Approval Flow

1. Upload a document in Settings.
2. The file is stored in `backend/data/pending_docs/`.
3. Approve it from the document list.
4. It is moved into `backend/data/uploaded_docs/`.
5. The backend ingests and indexes the document.

## Folder Monitoring

The backend automatically watches:

- `backend/data/company_docs/`

When a new supported file is added, ingestion runs automatically.

Supported extensions:

- `.txt`
- `.pdf`
- `.docx`
- `.md`
- `.html`

## Analytics Dashboard

The Settings page includes analytics backed by `/analytics`.

It displays:

- Total queries processed
- Average response time
- Most frequent queries
- Most accessed documents

Each query log stores:

- `conversation_id`
- `user_query`
- `retrieved_documents`
- `retrieval_scores`
- `response_time_ms`
- `timestamp`

## Notes on Image Retrieval

PDF ingestion extracts page images into:

- `backend/data/images/`

When a retrieved chunk has an associated `image_path`, the frontend displays the image under the assistant response.

## Troubleshooting

### Ollama not connected

Check:

```powershell
ollama list
```

Then open:

- `http://localhost:8000/health`

### No search results

Make sure embeddings have been generated.

Use:

- Settings page -> `Generate Embeddings`
- Or `POST /generate_embeddings`

### Frontend cannot reach backend

Confirm backend is running on port `8000` and CORS is enabled for `http://localhost:3000`.

### PDF or DOCX parsing issues

Install optional parsers from `requirements.txt`:

- `PyMuPDF`
- `python-docx`

## Local Development Commands

### Backend

```powershell
cd backend
venv\Scripts\activate
python main.py
```

### Frontend

```powershell
cd frontend
npm start
```

## Testing the System End-to-End

1. Start Ollama.
2. Start the backend.
3. Start the frontend.
4. Open the app.
5. Go to Settings.
6. Generate embeddings for the sample docs.
7. Return to chat.
8. Ask one of the example prompts.
9. Verify that:
   - You receive an answer.
   - Citations appear.
   - Analytics count increases.
10. Upload a new document and approve it.
11. Ask a question about the newly uploaded document.

## Tech Stack Constraints Used

- Frontend: React.js + Tailwind CSS
- Backend: Python + FastAPI
- Vector Database: ChromaDB
- Embeddings: sentence-transformers
- Local LLM Runtime: Ollama
- Keyword Search: rank-bm25
- Database: SQLite
- Charts: Recharts

This implementation is fully local and does not require external LLM APIs.
