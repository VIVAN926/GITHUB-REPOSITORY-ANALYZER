# Repo Analyzer

Index a public GitHub repository, then ask questions about its code in plain English.

This is a RAG (Retrieval-Augmented Generation) app. The backend reads the files of a repo, splits them into chunks, stores them in a vector database, and answers your questions using only the most relevant chunks.

## How it works

1. **Index:** `/retrivel` fetches the repo files from the GitHub API, splits them into chunks, converts each chunk into an embedding (Jina), and stores them in Chroma.
2. **Ask:** `/chat` finds the 10 chunks most similar to your question and sends them, with your question, to the LLM (Groq).
3. **Answer:** the LLM replies using that context and mentions the relevant source files.

## Tech stack

| Part | Tool |
|---|---|
| API server | FastAPI + Uvicorn |
| LLM | Groq (`openai/gpt-oss-20b`) via LangChain |
| Embeddings | Jina AI (`jina-embeddings-v3`) |
| Vector database | Chroma (saved in `./chroma_db`) |
| Text splitting | LangChain `RecursiveCharacterTextSplitter` (800 characters, 150 overlap) |
| Frontend | Plain `index.html` |

## Project structure

```
PROJECT3/
├── PROJ3.py          # FastAPI backend
├── index.html        # Frontend
├── requirements.txt
├── .env              # API keys (do not commit this)
└── chroma_db/        # Created automatically
```

## Setup

### 1. Install

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

pip install -r requirements.txt
```

### 2. Add your API keys

Create a `.env` file next to `PROJ3.py`:

```
GROQ_API_KEY=your_groq_key
JINA_API_KEY=your_jina_key
```

- Groq key: https://console.groq.com
- Jina key: https://jina.ai/embeddings

### 3. Run the backend

```bash
uvicorn PROJ3:app --port 8000
```

Open http://localhost:8000/docs to test the endpoints.

### 4. Open the frontend

Open `index.html` in your browser. Make sure the backend URL inside it points to `http://localhost:8000`.

## API

### `POST /retrivel`

Index a repository.

| Query parameter | Description |
|---|---|
| `user` | GitHub username |
| `repo` | Repository name |

Example:

```
POST /retrivel?user=octocat&repo=Hello-World
```

Response: `{"message": "success"}`

### `POST /chat`

Ask a question about an indexed repository.

| Query parameter | Description |
|---|---|
| `user` | GitHub username |
| `repo` | Repository name |
| `query` | Your question |

Example:

```
POST /chat?user=octocat&repo=Hello-World&query=Explain the workflow of the project
```

Response: `{"answer": "..."}`

## Deploying on Render

- **Build command:** `pip install -r requirements.txt`
- **Start command:** `uvicorn PROJ3:app --host 0.0.0.0 --port $PORT`
- **Environment variables:** add `GROQ_API_KEY` and `JINA_API_KEY` in Render's Environment tab.
- In `index.html`, change the backend URL from `localhost` to your Render URL.

## Known limitations

- Only files in the **root folder** of the repo are read (not subfolders).
- Only `.ipynb`, `.md`, `.py` and `.txt` files are indexed.
- Only **public** repositories work. GitHub allows 60 unauthenticated API requests per hour.
- The retriever is stored in memory, so after a server restart you must index the repo again.
- On Render's free plan, the disk is wiped on restart and the service sleeps after inactivity.
- Each question is answered on its own, with no chat history.

## Ideas for improvement

- Read files in subfolders (recursive search).
- Parse `.ipynb` files and keep only code and markdown cells.
- Add a GitHub token to raise the rate limit.
- Remember chat history per session.
- Restrict CORS to your frontend URL instead of `*`.
