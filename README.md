# MoneyMate

Personalized AI agent for financial management and advice. Upload bank statement PDFs, chat in natural language over your transactions, and get answers backed by your data.

## Features

- **PDF Upload** (`/pdf-upload`): Upload bank statement PDFs; transactions are extracted, categorized, and stored (CSV + optional PostgreSQL).
- **Chat** (`/chat`): Natural language queries over your transactions with a LangChain/LangGraph agent and conversation memory (same `session_id` for multi-turn).

**Workflow:** User query → relevant data retrieved from CSV/PostgreSQL → query-based answer → final NL response.

## Setup

1. **Clone and install**

   ```bash
   cd MoneyMate
   pip install -r requirements.txt
   ```

2. **Environment**

   Copy `.env.example` to `.env` and set:

   - `OPENROUTER_API_KEY` (required for chat)
   - PostgreSQL: `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_DB`

3. **PostgreSQL and tables**

   Create database `moneymate` (or your `POSTGRES_DB`). Then create tables:

   ```bash
   python -m app.database
   ```

4. **Run the app**

   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

   - API docs: http://localhost:8000/docs  
   - Health: http://localhost:8000/health  

## API

### POST `/pdf-upload`

- **Body:** multipart form with `file` (PDF).
- **Query:** `user_id` (default: `"default"`), `save_to_db` (default: `true`).
- **Response:** `success`, `message`, `csv_path`, `transactions_count`, `user_id`.

### POST `/chat`

- **Body (JSON):** `message` (required), `session_id` (optional, for conversation continuity), `user_id` (optional, default: `"default"`).
- **Response:** `response`, `session_id`.

Use the same `session_id` across requests for multi-turn chat with memory.

## Tech

- **FastAPI** – API server
- **LangChain / LangGraph** – Agent: retrieve (CSV/SQL) → build answer → respond; checkpointer for chat memory
- **PostgreSQL** – Transactions and optional chat persistence; CSV fallback for transaction data
- **Existing app** – Reuses `transactionRetrievalService`, `responseBuilderService`, `pdf_data_extractor`, `transaction_categorizer`

## Project layout

```
app/
  main.py              # FastAPI app
  config/             # Settings, DB config
  models/             # SQLAlchemy: Transaction, ChatSession, ChatMessage
  schemas/             # Pydantic request/response
  api/routes/          # pdf_upload, chat
  agents/              # LangGraph financial agent (retrieve → answer)
  services/            # PDF upload, transaction data, retrieval, response builder
  utils/               # PDF extractor, categorizer, logger
data/
  uploads/             # Uploaded PDFs
  csv/                 # Per-user transaction CSVs (e.g. default_transactions.csv)
```
