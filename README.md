# 📚 Classwork Generator — Full AI Product

> Upload a chapter PDF or paste text → get a structured worksheet with MCQ, Short Answer, Fill in the Blanks, True/False, and Long Answer questions — powered by OpenRouter AI.

---

## ✨ Features

| Feature | Details |
|---|---|
| 📄 Input | PDF upload, TXT upload, or paste text directly |
| 🤖 AI Generation | Powered by OpenRouter (free Gemma model) |
| 🧩 Question Types | MCQ · Short Answer · Fill in Blanks · True/False · Long Answer · Mixed |
| 🎯 Difficulty | Easy / Medium / Hard (Bloom's Taxonomy aligned) |
| 💾 History | SQLite database stores every generation automatically |
| 📊 Dashboard | Charts showing usage by subject and difficulty |
| ⬇️ Exports | Download as JSON, PDF (printable worksheet), or TXT |
| 🌐 REST API | Original FastAPI backend still available at `/docs` |

---

## 🗂️ Project Structure

```
classwork_generation/
├── backend/
│   └── app/
│       ├── api/classwork.py        # FastAPI router
│       ├── services/
│       │   ├── classwork_service.py  # Orchestration
│       │   ├── llm_service.py        # OpenRouter API calls
│       │   ├── pdf_service.py        # PDF extraction + OCR
│       │   └── prompt_service.py     # Prompt builder
│       ├── config.py               # Centralised settings
│       └── main.py                 # FastAPI entry point
├── frontend/
│   └── streamlit_app.py            # ✅ Main UI (START HERE)
├── database/
│   └── db.py                       # SQLite helper
├── utils/
│   ├── export.py                   # JSON / PDF / TXT exports
│   └── generator.py                # Frontend ↔ backend bridge
├── .env.example                    # Copy to .env and fill in
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone / Download

```bash
git clone https://github.com/MdAshrafhussain889/classwork_generation
cd classwork_generation
```

### 2. Create a virtual environment (recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and add your OpenRouter API key:

```
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

Get a free key at → https://openrouter.ai/keys

### 5. (Windows only) Install system tools

- **Tesseract OCR** → https://github.com/UB-Mannheim/tesseract/wiki
- **Poppler** → https://github.com/oschwartz10612/poppler-windows/releases

After installing, update `.env`:
```
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
POPPLER_PATH=C:\poppler-25.12.0\Library\bin
```

---

## ▶️ Running the App

### Streamlit Frontend (recommended)

```bash
streamlit run frontend/streamlit_app.py
```

Opens at → http://localhost:8501

### FastAPI Backend (optional — API only)

```bash
cd backend
uvicorn app.main:app --reload --port 8000
```

API docs → http://localhost:8000/docs

---

## 📦 Export Formats

| Format | Contents |
|---|---|
| **JSON** | Full structured data with metadata, settings, questions & answers |
| **PDF** | Printable professional worksheet with header, questions, answers |
| **TXT** | Clean plain-text worksheet, easy to copy-paste |

---

## 🛠️ Configuration (`.env`)

| Variable | Default | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | *(required)* | Your OpenRouter API key |
| `MODEL_NAME` | `google/gemma-4-26b-a4b-it:free` | LLM model to use |
| `MAX_WORDS` | `800` | Max words extracted from PDF |
| `TIMEOUT` | `90` | API call timeout (seconds) |
| `TEMPERATURE` | `0.1` | LLM temperature (lower = more focused) |

---

## 🔌 API Reference (FastAPI)

```
POST /generate/classwork
  file          : PDF file (multipart)
  num_questions : int (1–15)
  difficulty    : easy | medium | hard
```

Response:
```json
{
  "chapter_summary": "...",
  "questions": [...],
  "counts": { "mcq": 5, ... },
  "total_questions": 25
}
```

---

## 🐛 Troubleshooting

| Issue | Fix |
|---|---|
| `OPENROUTER_API_KEY not set` | Add key to `.env` and restart |
| PDF extraction returns empty | Ensure PDF is not password-protected; try a text-based PDF |
| Windows OCR fails | Check `TESSERACT_CMD` and `POPPLER_PATH` in `.env` |
| Rate limit error | Wait 30s and retry; or upgrade OpenRouter plan |

---

## 🔮 Suggested Next Upgrades

1. **Image upload support** — extract text from scanned images via OCR
2. **Custom prompt templates** — let teachers define their own question formats
3. **Batch generation** — upload multiple PDFs at once
4. **Student mode** — hide answers for printable exam sheets
5. **Question bank** — tag and reuse questions across worksheets
6. **Google Classroom integration** — push worksheets directly

---

## 📄 License

MIT License — free to use, modify and distribute.

---

*Built with FastAPI · Streamlit · OpenRouter · SQLite · ReportLab*
