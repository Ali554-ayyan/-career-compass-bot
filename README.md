# 🧭 CareerCompass — AI Career Guidance Chatbot

A lightweight, full-stack AI chatbot that gives users structured career
guidance: suitable career options, required skills, a step-by-step learning
roadmap, beginner advice, and a motivational note — all generated in real
time using the **Groq API** (free LLM).

```
career-bot/
├── backend/          FastAPI backend (Python)
│   ├── main.py
│   ├── requirements.txt
│   ├── render.yaml
│   └── .env.example
└── frontend/         Static frontend (HTML/CSS/JS)
    └── index.html
```

---

## 1. How it works

1. User types a message in the chat UI (frontend `index.html`).
2. The frontend sends a `POST` request to the backend's `/chat` endpoint
   using `fetch`.
3. The FastAPI backend forwards the message to the **Groq API** along with a
   carefully designed system prompt that instructs the model to respond as
   a structured career advisor.
4. The formatted reply (Markdown-style headings, bullet points, numbered
   steps) is sent back to the frontend and rendered in the chat window.

No database, no sessions, no complex state — perfect for quick demos.

---

## 2. Running locally

### Backend

```bash
cd backend
pip install -r requirements.txt

# Set your Groq API key (get a free one at https://console.groq.com/keys)
export GROQ_API_KEY="your_key_here"      # On Windows (PowerShell): $env:GROQ_API_KEY="your_key_here"

uvicorn main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`.
Test it: `http://localhost:8000/health` should return `{"status": "healthy"}`.

### Frontend

Just open `frontend/index.html` in a browser, OR serve it with a simple
static server:

```bash
cd frontend
python -m http.server 5500
```

Then visit `http://localhost:5500`.

> **Important:** In `frontend/index.html`, find the line:
> ```js
> const API_BASE_URL = "http://localhost:8000";
> ```
> Make sure this points to your running backend (locally it's already
> correct). When you deploy, update this to your live Render backend URL.

---

## 3. Getting a free Groq API key

1. Go to [https://console.groq.com](https://console.groq.com) and sign up
   (free).
2. Navigate to **API Keys** → **Create API Key**.
3. Copy the key — you'll use it as the `GROQ_API_KEY` environment variable.

Groq offers fast, free-tier inference for models like
`llama-3.1-8b-instant` and `llama-3.3-70b-versatile`.

---

## 4. Deploying the backend (Render — free tier)

1. Push the `backend/` folder to a GitHub repository (or the whole
   `career-bot` repo — Render lets you set a root directory).
2. Go to [https://render.com](https://render.com) → **New** → **Web Service**.
3. Connect your repo. If `backend/` isn't the repo root, set the
   **Root Directory** to `backend`.
4. Render should auto-detect `render.yaml`. Otherwise, set manually:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Under **Environment Variables**, add:
   - `GROQ_API_KEY` → your Groq key
   - `GROQ_MODEL` → `llama-3.1-8b-instant` (optional, this is the default)
6. Deploy. Render gives you a live URL like:
   `https://career-guidance-chatbot-backend.onrender.com`

Test it by visiting `https://your-backend.onrender.com/health`.

> Free Render services sleep after inactivity — the first request after a
> period of idleness may take ~30–50 seconds to wake up. This is normal for
> free-tier demos.

---

## 5. Deploying the frontend (Netlify — free tier)

1. Open `frontend/index.html` and update:
   ```js
   const API_BASE_URL = "https://your-backend.onrender.com";
   ```
   (no trailing slash)
2. Go to [https://app.netlify.com](https://app.netlify.com) →
   **Add new site** → **Deploy manually**.
3. Drag and drop the `frontend` folder (or just `index.html`) into the
   upload area.
4. Netlify gives you a live URL like:
   `https://career-compass-demo.netlify.app`

That's it — your chatbot is live and shareable for your presentation!

---

## 6. CORS note

The backend currently allows all origins (`allow_origins=["*"]`) for easy
demo deployment. For a production app, restrict this to your actual Netlify
domain in `backend/main.py`:

```python
allow_origins=["https://your-frontend.netlify.app"]
```

---

## 7. Customization ideas

- Change `GROQ_MODEL` in the backend env vars to try a larger model
  (e.g. `llama-3.3-70b-versatile`) for higher quality answers.
- Edit `SYSTEM_PROMPT` in `backend/main.py` to adjust the tone, sections, or
  language style of responses.
- Edit the color palette in `frontend/index.html` (`:root` CSS variables) to
  match your university branding.
