# LexAI — Legal Rights Analyzer

A full-stack NLP system that converts layman legal descriptions into formal legal terminology
and identifies relevant Indian Constitutional Articles and IPC Sections.

---

## Project Structure

```
LexAI/
├── backend/
│   ├── main.py           ← FastAPI backend (all logic here)
│   └── requirements.txt
└── frontend/
    └── index.html        ← Standalone HTML frontend (open in any browser)
```

---

## Setup & Run

### 1. Install Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the FastAPI Server

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Server runs at: http://127.0.0.1:8000

### 3. Open the Frontend

Simply open `frontend/index.html` in your browser.
No build step needed — it's a pure HTML/CSS/JS file.

> The frontend calls `http://127.0.0.1:8000` by default.
> To deploy remotely, update `BACKEND_URL` in the `<script>` section of `index.html`.

---

## API Endpoints

| Method | Endpoint     | Description                          |
|--------|-------------|--------------------------------------|
| POST   | `/analyze`  | Main analysis — accepts `{ "text": "..." }` |
| GET    | `/thesaurus`| Returns all layman-to-legal mappings |
| GET    | `/health`   | Health check                         |
| GET    | `/`         | API info                             |

### Sample Request

```bash
curl -X POST http://127.0.0.1:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "I was arrested without any proof and kept in jail for 3 days"}'
```

### Sample Response

```json
{
  "original_text": "I was arrested without any proof...",
  "processed_text": "i was arrested without any proof...",
  "layman_to_legal_mapping": {
    "arrested without proof": "arbitrary arrest"
  },
  "detected_concepts": ["arbitrary arrest"],
  "constitutional_articles": [
    {
      "article": "Article 21",
      "title": "Right to Life and Personal Liberty",
      "description": "No person shall be deprived of his life or personal liberty...",
      "concept": "arbitrary arrest"
    },
    ...
  ],
  "ipc_sections": [...],
  "confidence_score": 45.0,
  "total_concepts": 1,
  "total_articles": 2,
  "total_sections": 2
}
```

---

## Features

- 500+ layman-to-legal phrase mappings
- 30+ legal concepts detected
- Constitutional Articles (Article 14, 15, 17, 19, 20, 21, 21A, 22, 24, etc.)
- IPC Sections (302, 307, 323, 325, 340, 354, 375, 376, 420, 498A, etc.)
- Special Acts: POSH Act, RTE Act, Dowry Prohibition Act, SC/ST Act, etc.
- Confidence scoring
- Animated, production-grade frontend
- CORS-enabled for cross-origin requests

---

## Future Enhancements (as per paper)

- [ ] Integrate BERT / Legal-BERT for semantic understanding
- [ ] Add Telugu and Hindi language support
- [ ] Case law recommendation system
- [ ] FIR document auto-generation
- [ ] Machine learning classifier for broader coverage

---

## Disclaimer

This tool is for legal awareness and educational purposes only.
For actual legal proceedings, consult a qualified advocate.