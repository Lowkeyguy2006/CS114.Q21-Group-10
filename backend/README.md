# Suicidal Detection — Response API

FastAPI backend that takes your Detection Module's output (level + tag) and generates safe, empathetic responses using **Gemini 2.0 Flash**.

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get a Gemini API key
- Go to https://aistudio.google.com/app/apikey
- Create a free API key (Gemini Flash is free tier)

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env and paste your key:
# GEMINI_API_KEY=AIza...
```

### 4. Run the server
```bash
python run.py
```
Server starts at `http://localhost:8000`

---

## API Reference

### `POST /session/new`
Create a new conversation session.

**Response:**
```json
{ "session_id": "abc-123-..." }
```

---

### `POST /chat`
Send a message and get an empathetic AI response.

**Request body:**
```json
{
  "session_id": "abc-123-...",   // optional — auto-created if omitted
  "message": "I just feel like there is nothing for me...",
  "detection": {
    "level": "Moderate",
    "tag": "Depression"
  }
}
```

**Response:**
```json
{
  "session_id": "abc-123-...",
  "response": "It sounds like you're carrying something really heavy right now...",
  "hotline_included": false,
  "risk_level": "Moderate"
}
```

**Risk levels:** `Low` | `Moderate` | `High` | `Crisis`

---

### `DELETE /session/{session_id}`
Clear a session's history (e.g., when user starts over).

---

### `GET /health`
Health check.

---

## How the pipeline works

```
User message + Detection output
        ↓
  build_system_prompt()
  → selects guidelines based on risk level
  → adds hotline block for High/Crisis
        ↓
  Gemini Flash API call
  → system prompt + last 5 turns of history
        ↓
  Empathetic response returned
```

---

## Connecting your Frontend

Typical flow:
```javascript
// 1. On conversation start
const { session_id } = await fetch('/session/new', { method: 'POST' }).then(r => r.json());

// 2. On each user message (after your detection module runs)
const res = await fetch('/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    session_id,
    message: userText,
    detection: { level: "Moderate", tag: "Loneliness" }
  })
}).then(r => r.json());

console.log(res.response);           // AI reply
console.log(res.hotline_included);   // true if crisis resources were appended
```

---

## Notes
- Session history is stored **in memory** — it resets if the server restarts.
- Sessions auto-expire after 2 hours of inactivity.
- For production, replace in-memory store with Redis.
