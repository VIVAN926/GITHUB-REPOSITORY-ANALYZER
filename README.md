# GitHub Repo Chat (RAG Codebase Assistant)

A FastAPI backend that lets you chat with any public GitHub repository. It fetches the repo's files, splits them into chunks, embeds them into a Chroma vector store, and answers questions using retrieval-augmented generation (RAG) powered by a Groq-hosted LLM.

## How It Works

1. **Ingest** – `POST /retrivel` pulls the top-level files of a GitHub repo (`.py`, `.md`, `.txt`, `.ipynb`) through the GitHub API.
2. **Chunk** – Files are split with `RecursiveCharacterTextSplitter` (800 chars, 150 overlap).
3. **Embed & Store** – Chunks are embedded with `sentence-transformers/all-MiniLM-L6-v2` and stored in a persistent Chroma collection named `{user}-{repo}`.
4. **Ask** – `POST /chat` retrieves the top 10 relevant chunks and sends them, along with your question, to `openai/gpt-oss-20b` on Groq. The model answers using only that context and cites relevant files.

## Tech Stack

- FastAPI + Uvicorn
- LangChain (`langchain-groq`, `langchain-huggingface`, `langchain-chroma`)
- ChromaDB (local persistence in `./chroma_db`)
- Hugging Face Sentence Transformers
- Groq API (`openai/gpt-oss-20b`)

## Setup

### 1. Clone and enter the project

```bash
git clone <your-repo-url>
cd <your-repo-folder>
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get a key from the [Groq Console](https://console.groq.com/).

### 5. Run the server

```bash
uvicorn PROJ3:app --reload
```

The API runs at `http://127.0.0.1:8000`. Interactive docs are available at `http://127.0.0.1:8000/docs`.

> The first run downloads the embedding model, so it may take a moment.

## API Reference

### `POST /retrivel`

Indexes a GitHub repository.

| Query Param | Type   | Description                |
|-------------|--------|----------------------------|
| `user`      | string | GitHub username / org      |
| `repo`      | string | Repository name            |

```bash
curl -X POST "http://127.0.0.1:8000/retrivel?user=octocat&repo=Hello-World"
```

Response:

```json
{ "message": "success" }
```

### `POST /chat`

Asks a question about an already-indexed repository.

| Query Param | Type   | Description                  |
|-------------|--------|------------------------------|
| `user`      | string | GitHub username / org        |
| `repo`      | string | Repository name              |
| `query`     | string | Your question                |

```bash
curl -X POST "http://127.0.0.1:8000/chat?user=octocat&repo=Hello-World&query=What does this repo do?"
```

Response:

```json
{ "answer": "..." }
```

> You must call `/retrivel` for a repo before calling `/chat` on it.

## Project Structure

```
.
├── PROJ3.py            # FastAPI app (ingestion + chat endpoints)
├── requirements.txt    # Python dependencies
├── .env                # API keys (not committed)
└── chroma_db/          # Persistent vector store (auto-created)
```

## Known Limitations

- **Top-level files only** – Subdirectories are not crawled.
- **Limited file types** – Only `.py`, `.md`, `.txt`, and `.ipynb` files are indexed.
- **GitHub rate limits** – Unauthenticated requests are limited to 60/hour. Add a `GITHUB_TOKEN` header to raise this.
- **Retrievers are in-memory** – After a server restart, call `/retrivel` again before chatting (the Chroma data persists on disk, but the `retrivers` dict does not).
- **No chat history** – Each `/chat` call is stateless.
- **Open CORS** – `allow_origins=["*"]` is convenient for development; restrict it in production.
- **Public repos only** – Private repos require authentication.

## Ideas for Improvement

- Recursively crawl the full repo tree via the Git Trees API
- Reload existing Chroma collections on startup
- Add conversation memory
- Stream responses
- Support GitHub tokens for private repos and higher rate limits

## License

MIT (or your preferred license)
