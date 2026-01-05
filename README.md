
# Text Processing Service

This project implements a simplified text processing service for the Remote Python Engineer assessment.

## Features

- Manage multiple concurrent text streams.
- Accept text in chunks and tokenize correctly across chunk boundaries.
- Track statistics per stream:
  - total word count
  - number of unique words
  - average word length
- Basic content filtering:
  - rule-based wordlist and regex rules
- Token-bucket rate limiting:
  - per-stream word-based limits
  - separate limits for normal and high priority
- REST API using FastAPI:
  - `POST /streams` – create stream
  - `POST /streams/{id}/chunks` – submit text chunk
  - `GET /streams/{id}/stats` – retrieve statistics
  - `DELETE /streams/{id}` – clean up stream
- Health endpoint: `GET /health`
- Basic structured logging with request IDs.

## Project Structure

```text
text-processing-service/
├── src/
│   ├── api.py
│   ├── filter.py
│   ├── processor.py
│   └── rate_limiter.py
├── tests/
│   ├── test_integration.py
│   ├── test_processor.py
│   └── test_rate_limiter.py
├── requirements.txt
└── README.md
```

## Getting Started

### 1. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the API

```bash
uvicorn src.api:app --reload
```

Then open http://127.0.0.1:8000/docs to interact with the API.

## Running Tests

```bash
pytest
```

## Design Decisions

- The `TextStreamProcessor` keeps per-stream state and uses Python locks for thread safety.
- A simple regex-based tokenizer is used to handle chunk boundaries.
- Content filtering is intentionally minimal but structured to allow future expansion.
- The token-bucket rate limiter is approximate and based on word counts per minute.
- FastAPI is chosen for its async support and simple OpenAPI integration.

## Future Improvements

- More robust content filtering with configurable rule loading.
- Persistent storage for stream states (e.g., SQLite or Redis).
- More advanced observability (metrics, traces).
- Horizontal scaling with shared state and distributed rate limiting.
