# 🌍 Country Information AI Agent

An AI-powered agent that answers natural language questions about countries using **LangGraph**, **FastAPI**, and the **REST Countries API**.

## Architecture

```
User Query → [Intent Identifier] → [Tool Invoker] → [Answer Synthesizer] → Response
                   (LLM)           (REST API)            (LLM)
```

The agent is built as a **LangGraph StateGraph** with 3 distinct nodes:

1. **Intent Identifier** — Uses Gemini LLM to extract the country name and requested data fields from the user's natural language query.
2. **Tool Invoker** — Calls the [REST Countries API](https://restcountries.com) to fetch real-time country data.
3. **Answer Synthesizer** — Uses Gemini LLM to compose a grounded, natural language answer from the API data.

### Flow Diagram

```mermaid
graph LR
    A[User Query] --> B[Intent Identifier]
    B -->|country + fields| C[Tool Invoker]
    B -->|error| D[Answer Synthesizer]
    C -->|API data| D
    D --> E[Response]
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Agent Framework | LangGraph |
| LLM | Google Gemini (via langchain-google-genai) |
| API Framework | FastAPI |
| HTTP Client | httpx (async) |
| Data Source | REST Countries API |
| Frontend | Vanilla HTML/CSS/JS |

## Setup

### Prerequisites
- Python 3.10+
- A Google Gemini API key

### Installation

```bash
# Clone the repo
git clone <repo-url>
cd CloudEagle

# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

### Run Locally

```bash
uvicorn main:app --reload --port 8000
```

Visit [http://localhost:8000](http://localhost:8000) to use the chat interface.

### Run with Docker

```bash
docker build -t country-agent .
docker run -p 8000:8000 --env-file .env country-agent
```

## API Endpoints

### POST /api/chat

Send a question about a country.

**Request:**
```json
{
    "query": "What is the population of Germany?"
}
```

**Response:**
```json
{
    "answer": "Germany has a population of approximately 83,491,249 people.",
    "country": "Germany",
    "fields_retrieved": ["population"],
    "error": false
}
```

### GET /api/health

Health check endpoint.

### GET /

Serves the chat frontend.

## Example Queries

- "What is the population of Germany?"
- "What currency does Japan use?"
- "What is the capital and population of Brazil?"
- "Tell me about Switzerland"
- "What languages are spoken in India?"
- "What are the bordering countries of France?"

## Design Decisions

1. **LangGraph over single prompt** — The 3-node architecture separates concerns (understanding, fetching, presenting), making the system more testable and maintainable.
2. **Conditional routing** — If intent identification fails, we skip the API call entirely and route directly to the synthesizer for a helpful error message.
3. **Async throughout** — All I/O (LLM calls, HTTP requests) is async for production-level concurrency.
4. **Retry with backoff** — The REST Countries API client retries failed requests with exponential backoff.
5. **Grounded answers** — The synthesizer is explicitly instructed to ONLY use provided data, preventing hallucination.

## Known Limitations

- The REST Countries API may return multiple matches for ambiguous names (e.g., "Georgia" matches both the country and could be confused with the US state). The agent uses the first match.
- The agent doesn't maintain conversation history — each query is independent.
- Rate limiting is not implemented for the public API (not needed for demo scale).

## Project Structure

```
├── main.py                         # FastAPI entrypoint
├── app/
│   ├── config.py                   # Pydantic settings
│   ├── models.py                   # Request/response schemas
│   ├── api/routes.py               # API endpoints
│   ├── agent/
│   │   ├── state.py                # Agent state definition
│   │   ├── graph.py                # LangGraph graph
│   │   ├── nodes/
│   │   │   ├── intent.py           # Intent identification
│   │   │   ├── tool_invoker.py     # API tool node
│   │   │   └── synthesizer.py      # Answer synthesis
│   │   └── tools/
│   │       └── country_api.py      # REST Countries client
│   └── utils/
│       └── logger.py               # Logging setup
├── frontend/
│   └── index.html                  # Chat UI
├── tests/                          # Test suite
├── Dockerfile
└── requirements.txt
```
