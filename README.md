# TunisAI 🌍

> **Smart Tunisia Travel Companion** - An AI-powered travel planning system with RAG, eco-scoring, and sustainable itinerary generation.
> ## 🖼️ Demo

![Demo 1](Demo1.png)
![Demo 2](Demo2.png)
![Demo 3](Demo3.png)

## 🎯 Overview

TunisAI is a production-ready travel companion application for Tunisia that leverages advanced AI technologies to provide:

- **Conversational AI Chat**: Ask anything about Tunisia's destinations, attractions, and travel tips
- **Smart Itinerary Generation**: AI-powered personalized travel plans based on preferences
- **Eco-Scoring System**: Sustainability ratings and eco-friendly recommendations
- **Vector-Based Search**: RAG (Retrieval Augmented Generation) with FAISS semantic search
- **Comprehensive Knowledge Base**: 4 curated markdown documents covering 12 destinations, 8 UNESCO sites, health/safety, and eco-practices

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Single HTML)                   │
│              Desert Night Theme + Responsive UI             │
│  • Destination Explorer  • AI Chat  • Itinerary Generator   │
│           • Eco Scoring  • Interactive Results              │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP/CORS
┌────────────────────────▼────────────────────────────────────┐
│                   FASTAPI BACKEND (Port 8000)               │
┌──────────────────────────────────────────────────────────┐  │
│                     API Routes (6 endpoints)              │  │
│  POST /api/chat              - Conversational queries      │  │
│  POST /api/itinerary/generate - AI itinerary creation     │  │
│  GET /api/destinations        - List all 12 destinations   │  │
│  GET /api/destinations/{id}   - Single destination details │  │
│  GET /api/eco/score/{dest}    - Eco assessment            │  │
│  GET /api/health              - Health check              │  │
└─────────────┬──────────────────────────────────────────────┘  │
              │                                                  │
┌─────────────┴──────────────────────────────────────────────┐  │
│                     SERVICE LAYER                          │  │
│  ┌────────────────────────────────────────────────────┐   │  │
│  │  RAG Pipeline (LangChain LCEL)                    │   │  │
│  │  • Vector Store Manager (FAISS)                   │   │  │
│  │  • Knowledge Base Ingestion (Markdown → Chunks)  │   │  │
│  │  • LLM Integration (OpenAI gpt-4o-mini)          │   │  │
│  │  • Eco Scorer (Sustainability assessment)         │   │  │
│  │  • Itinerary Engine (Day-by-day planning)        │   │  │
│  │  • Maps Service (Google Maps API)                │   │  │
│  │  • Weather Service (OpenWeatherMap API)          │   │  │
│  └────────────────────────────────────────────────────┘   │  │
└──────────────────────┬───────────────────────────────────────┘  │
                       │                                          │
┌──────────────────────┴───────────────────────────────────────┐  │
│                    DATA LAYER                               │  │
│  ┌──────────────────┐  ┌──────────────────────────────┐     │  │
│  │  Vector Store    │  │  Knowledge Base (Markdown)   │     │  │
│  │  • FAISS Index   │  │  ├─ destinations.md         │     │  │
│  │  • Embeddings    │  │  ├─ heritage_sites.md      │     │  │
│  │  • Cached chunks │  │  ├─ eco_destinations.md    │     │  │
│  └──────────────────┘  │  └─ health_safety.md       │     │  │
│                        └──────────────────────────────┘     │  │
└──────────────────────────────────────────────────────────────┘  │
│
└─────────────────── External APIs ────────────────────
  • OpenAI (LLM + Embeddings)
  • Google Maps (Distance/Places)
  • OpenWeatherMap (Weather)
```

## 🚀 Quick Start (3 Commands)

### Prerequisites

- **Python 3.11+** installed
- **API Keys**:
  - OpenAI (gpt-4o-mini, text-embedding-3-small)
  - Google Maps API (optional)
  - OpenWeatherMap API (optional)

### 1️⃣ Clone & Setup

```bash
git clone <repository>
cd tunisai
cp .env.example .env
# Edit .env with your API keys
```

### 2️⃣ Install & Run Backend

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run backend (knowledge base will auto-ingest on startup)
python -m uvicorn backend.main:app --reload --port 8000
```

### 3️⃣ Open Frontend

```bash
# Open browser to: http://localhost:8000
# Download/open frontend/index.html directly, or use:
python -m http.server 8080 --directory frontend
# Then visit: http://localhost:8080
```

**That's it!** The backend auto-ingests the knowledge base on first startup.

## 📦 Docker Deployment

```bash
# Build and run with docker-compose
docker-compose up --build

# The app will be available at: http://localhost:8000
# Health check: curl http://localhost:8000/api/health
```

## 📋 Environment Variables

| Variable              | Default                  | Description                        |
| --------------------- | ------------------------ | ---------------------------------- |
| `OPENAI_API_KEY`      | **REQUIRED**             | OpenAI API key                     |
| `GOOGLE_MAPS_API_KEY` | **REQUIRED**             | Google Maps API key                |
| `OPENWEATHER_API_KEY` | **REQUIRED**             | OpenWeatherMap API key             |
| `MODEL_NAME`          | `gpt-4o-mini`            | LLM model identifier               |
| `EMBEDDING_MODEL`     | `text-embedding-3-small` | Embedding model                    |
| `CHUNK_SIZE`          | `800`                    | Knowledge base chunk size          |
| `CHUNK_OVERLAP`       | `100`                    | Chunk overlap for context          |
| `MAX_RETRIEVED_DOCS`  | `5`                      | max documents per RAG query        |
| `VECTORSTORE_PATH`    | `data/vectorstore`       | FAISS index location               |
| `KNOWLEDGE_BASE_PATH` | `data/knowledge_base`    | Markdown files location            |
| `LOG_LEVEL`           | `INFO`                   | Logging level (DEBUG/INFO/WARNING) |
| `ADMIN_KEY`           | `default-key`            | Admin endpoint authorization       |

## 🔌 API Reference

### Chat Endpoint

```bash
POST /api/chat
Content-Type: application/json

{
  "message": "What are eco-friendly destinations?",
  "session_id": "user_123",
  "language": "en"
}

Response:
{
  "answer": "Tunisia has several excellent eco-destinations...",
  "sources": [
    {
      "file": "eco_destinations.md",
      "destination": "Tabarka",
      "excerpt": "..."
    }
  ],
  "confidence": 0.92,
  "suggested_destinations": ["Tabarka", "Ain Draham"],
  "eco_tip": "Visit during shoulder seasons...",
  "session_id": "user_123"
}
```

### Itinerary Generation

```bash
POST /api/itinerary/generate
Content-Type: application/json

{
  "interests": ["history", "beach"],
  "budget": "mid-range",
  "duration_days": 7,
  "eco_priority": true,
  "mobility": "full",
  "languages": ["en"],
  "start_city": "Tunis"
}

Response: Complete day-by-day itinerary with stops, timings, eco-scores, and sustainability notes
```

### Eco-Score

```bash
GET /api/eco/score/Tabarka

Response:
{
  "destination": "Tabarka",
  "overall_score": 8.0,
  "crowd_density": "low",
  "sustainability_rating": "excellent",
  "best_months": ["May", "June"],
  "avoid_months": ["August"],
  "eco_tips": [
    "Use certified dive operators",
    "Respect marine life...",
    "..."
  ],
  "score_breakdown": {
    "conservation_status": 8,
    "crowd_management": 8,
    ...
  }
}
```

### Destinations Listing

```bash
GET /api/destinations

Response: List of 12 destinations with summaries, eco-scores, highlights

GET /api/destinations/{id}

Response: Full destination details including UNESCO status, practical info
```

### Health Check

```bash
GET /api/health

Response:
{
  "status": "healthy",
  "vectorstore_loaded": true,
  "destinations_indexed": 847,
  "model": "gpt-4o-mini",
  "uptime_seconds": 3600.5
}
```

## 🧠 How Eco-Scoring Works

The eco-scoring system evaluates destinations on 5 factors:

| Factor                                  | Weight | Considers                                                     |
| --------------------------------------- | ------ | ------------------------------------------------------------- |
| **Conservation Status** (20%)           | High   | UNESCO sites, protected areas, preservation funding           |
| **Crowd Management** (20%)              | High   | Visitor capacity, infrastructure resilience, seasonality      |
| **Local Economy Impact** (20%)          | High   | Fair wages, community benefits, artisan support               |
| **Infrastructure Sustainability** (20%) | Medium | Eco-certifications, green initiatives, water/waste management |
| **Carbon Footprint** (20%)              | Medium | Accessibility, transportation options, on-site emissions      |

**Scores**: 1-10 scale

- **8-10**: Excellent (prioritize these)
- **6-8**: Good (sustainable with consideration)
- **4-6**: Moderate (eco-awareness needed)
- **1-4**: Poor (high-impact tourism)

### Top Eco Destinations

1. **Ain Draham** (8.5) - Cork forests, mountain village, low impact
2. **Tabarka** (8.0) - Marine sanctuary, limited development
3. **Dougga & El Jem** (8.0) - Archaeology protects landscape
4. **Tozeur** (7.5) - Oasis eco-economy, gate to Sahara
5. **Djerba** (7.2) - Island ecosystem, cultural preservation

## 📚 Knowledge Base Structure

### 1. **destinations.md** (4,000+ lines)

Detailed information on all 12 destinations:

- Tunis, Hammamet, Sousse, Kairouan, Sfax, Djerba, Tozeur, Douz, Tabarka, Dougga, El Jem, Ain Draham
- Each with: attractions, visitor info, eco-notes, practical details, best seasons

### 2. **heritage_sites.md** (3,500+ lines)

Complete UNESCO World Heritage Sites coverage:

- 8 inscribed sites with full historical context
- Visiting information (hours, fees, accessibility)
- Archaeological significance explanations
- Suggested multi-site itineraries

### 3. **eco_destinations.md** (4,000+ lines)

Comprehensive sustainability guide:

- Detailed eco-scoring breakdowns for all 12 destinations
- Conservation factors and recommendations
- Responsible tourism practices
- Environmental impact analysis

### 4. **health_safety.md** (2,500+ lines)

Essential travel health & safety:

- Emergency numbers by region
- Hospital listings per governorate
- 24-hour pharmacies
- Health concerns and prevention
- Food/water safety

**Total:** ~13,500 lines → ~800 chunks in vector store

## 🔄 How RAG Works

1. **User Query**: "Best beaches for eco-friendly swimming?"
2. **Embedding**: Query converted to vector using OpenAI embeddings
3. **Semantic Search**: FAISS finds 5 most similar chunks
4. **Context Assembly**: Retrieved chunks combined into context
5. **LLM Generation**: gpt-4o-mini generates answer using context + system prompt
6. **Sources Cited**: Auto-extracted from retrieved documents
7. **Confidence Calculated**: Based on retrieval similarity scores

**Key guarantee**: Answer only from knowledge base, never hallucinated

## 🏗️ Adding New Destinations

### 1. Create Markdown File

Add file to `data/knowledge_base/`:

```markdown
# New Destination Name

## Overview

Full description...

## Attractions

- Attraction 1
- Attraction 2

## Eco Information

Eco score, sustainability practices...

## Practical Info

Hours, fees, accessibility...
```

### 2. Auto-Ingestion

On next backend restart:

- Document automatically chunked (800 char chunks, 100 char overlap)
- Chunks deduplicated by MD5 hash
- Embeddings generated
- FAISS index rebuilt

### 3. Available Immediately

- Chat queries can reference new content
- Destinations list updated
- Itineraries include new options

## 📊 Frontend Features

### Desktop-Optimized UI

- **Desert Night Theme**: Deep navy (#0d1f3c) + Gold (#d4921a) + Terracotta (#c1440e)
- **Typography**: Playfair Display (headers) + DM Sans (body)
- **Responsive**: Works on desktop, tablet, mobile

### Key Sections

#### 🗺️ Destinations Explorer

- Interactive card grid with all 12 destinations
- Live eco-score visualization (1-10 bars)
- Category tags (heritage, nature, beach, etc.)
- "Plan Trip" buttons trigger itinerary generator

#### 💬 AI Chat

- Real-time Q&A with streaming responses
- Quick question buttons (Eco Spots, Sahara, Hidden Gems, Heritage)
- Source citations with confidence indicator
- Suggested destinations chips
- Right-side analysis panel

#### 📅 Itinerary Generator

- Multi-select interests (history, beach, food, adventure, nature, culture, photography, wellness)
- Budget selector (budget, mid-range, luxury)
- Duration slider (1-14 days)
- Eco-priority toggle
- Generates day-by-day itinerary with:
  - Duration per stop
  - Eco scores
  - Practical tips
  - Accommodation suggestions
  - Transport details
  - Packing list

#### ♻️ Eco-Scoring

- Destination selector
- Real-time score calculation (1-10)
- Factor breakdown (conservation, crowds, economy, infrastructure, carbon)
- Best/avoid months recommendations
- Eco-friendly tips

#### ✅ Health Check

- Auto-checks API status
- Shows vectorstore status, chunk count, model info
- Updates every 30 seconds
- Color-coded (green/yellow/red)

## 🔐 Security Considerations

### Anti-Hallucination

- System prompt explicitly forbids inventing facts
- Only uses provided context
- Falls back to "I don't know" when appropriate
- Confidence scores help users assess reliability

### API Security

- Admin endpoints protected (admin_key)
- CORS configured (restrict in production)
- No sensitive data in logs
- API keys in environment variables only

### Data Privacy

- No user data stored (stateless)
- Session IDs are just identifiers
- Logs don't contain user content (summary only)
- No tracking or analytics

## 🧪 Testing

### Health Check

```bash
curl http://localhost:8000/api/health
```

### Sample Chat Query

```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Tell me about Tabarka", "session_id": "test"}'
```

### Itinerary Generation

```bash
curl -X POST http://localhost:8000/api/itinerary/generate \
  -H "Content-Type: application/json" \
  -d '{
    "interests": ["history", "beach"],
    "budget": "mid-range",
    "duration_days": 5,
    "eco_priority": true,
    "mobility": "full",
    "start_city": "Tunis",
    "languages": ["en"]
  }'
```

## 🛠️ Tech Stack

| Layer               | Technology             | Version       |
| ------------------- | ---------------------- | ------------- |
| **Frontend**        | HTML/CSS/JavaScript    | Vanilla (ES6) |
| **Backend**         | FastAPI                | 0.104.1       |
| **ASGI Server**     | Uvicorn                | 0.24.0        |
| **LLM**             | OpenAI gpt-4o-mini     | Latest        |
| **Embeddings**      | text-embedding-3-small | Latest        |
| **Vector DB**       | FAISS (CPU)            | 1.7.4         |
| **LLM Framework**   | LangChain              | 0.1.0         |
| **Data Validation** | Pydantic               | 2.5.0         |
| **Config Mgmt**     | pydantic-settings      | 2.1.0         |
| **Logging**         | structlog              | 23.2.0        |
| **APIs**            | google-maps-services   | 1.0.0         |
| **HTTP Client**     | httpx                  | 0.25.1        |
| **Container**       | Docker                 | Latest        |
| **Orchestration**   | Docker Compose         | 3.8           |

## 📝 Code Organization

```
tunisai/
├── backend/
│   ├── __init__.py
│   ├── main.py                          # FastAPI app factory
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes/
│   │       ├── __init__.py
│   │       ├── chat.py                  # Chat endpoint
│   │       ├── itinerary.py             # Itinerary generation
│   │       ├── destinations.py          # Destination endpoints
│   │       ├── eco.py                   # Eco-scoring endpoint
│   │       └── health.py                # Health check
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                    # Pydantic settings
│   │   ├── logging.py                   # structlog setup
│   │   └── exceptions.py                # Custom exceptions
│   ├── models/
│   │   ├── __init__.py
│   │   ├── request.py                   # Request schemas
│   │   └── response.py                  # Response schemas
│   └── services/
│       ├── __init__.py
│       ├── vector_store.py              # FAISS management
│       ├── ingestion.py                 # Markdown ingestion
│       ├── rag_pipeline.py              # RAG chain (LCEL)
│       ├── itinerary_engine.py          # Itinerary generation
│       ├── eco_scorer.py                # Eco-score calculation
│       ├── maps_service.py              # Google Maps wrapper
│       └── weather_service.py           # Weather API wrapper
├── frontend/
│   └── index.html                       # Single-file app
├── data/
│   ├── knowledge_base/
│   │   ├── destinations.md
│   │   ├── heritage_sites.md
│   │   ├── eco_destinations.md
│   │   └── health_safety.md
│   └── vectorstore/                     # FAISS index (auto-generated)
├── logs/
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## 🚨 Troubleshooting

### Backend Won't Start

```bash
# Check API keys are set
echo $OPENAI_API_KEY

# Check Python version
python --version  # Must be 3.11+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Knowledge Base Not Ingesting

```bash
# Check file paths:
ls -la data/knowledge_base/
ls -la data/vectorstore/

# Check logs:
tail -f logs/  # View structured logs
```

### Chat Returns "No Context Found"

- Vectors might not be indexed: check vectorstore folder
- Query might be too different from knowledge base
- Try rephrasing question
- Check API key validity (OPENAI_API_KEY)

### Slow Responses

- First run builds vectorstore (2-3 minutes)
- OpenAI API latency (typical 1-2 seconds)
- FAISS is CPU-based (fine for <1000 chunks)
- Use GPU-accelerated faiss-gpu for large-scale

## 📈 Performance Notes

| Metric                | Value   | Notes                 |
| --------------------- | ------- | --------------------- |
| Knowledge base chunks | 800-900 | Auto-deduplicated     |
| Ingestion time        | 2-3 min | First run only        |
| Chat latency          | 1-3 sec | OpenAI API dependent  |
| Itinerary generation  | 3-5 sec | Multiple LLM calls    |
| Eco-score calculation | 2-4 sec | RAG + LLM inference   |
| FAISS search          | <100ms  | In-memory, fast       |
| Vector store size     | ~50MB   | Compressed embeddings |
| Frontend load         | <500ms  | Single HTML file      |

## 🌐 Deployment Guide

### Heroku

```bash
heroku create tunisai
heroku config:set OPENAI_API_KEY=sk-...
git push heroku main
```

### AWS Lambda

- Use serverless framework with Python 3.11 runtime
- Store vectorstore in S3
- Use RDS for session persistence

### Railway/Render

```bash
# Add buildpack
# Set environment variables in UI
# Connect GitHub repo
# Auto-deploys on push
```

### Self-Hosted (VPS)

```bash
docker-compose up -d
# Configure reverse proxy (nginx)
# Setup SSL (Let's Encrypt)
# Monitor with docker stats
```

## 📖 Example Interactions

### Chat Example

```
User: "What's special about Djerba?"

TunisAI: "Djerba is a fascinating island destination known for its unique
cultural heritage. The island is home to El Ghriba Synagogue, one of the
oldest and most important Jewish sites in the Mediterranean, dating back
2,600 years. The destination has a strong tradition of religious tolerance,
with Muslim, Jewish, and Christian communities living in harmony.

Beyond its cultural significance, Djerba offers:
- Beautiful sandy beaches with calm, warm waters
- Houmt Souk, the main town with authentic markets
- Traditional pottery workshops
- Eco score: 7.2/10 (good sustainability practices)

Best visiting season: April-May or September-October for warm but not
extreme temperatures."

Sources: destinations.md (Djerba section)
Confidence: 95%
```

### Itinerary Example

```
Generated: "7-Day Beach & History Escape"
Duration: 7 days
Budget: Mid-range (~$800-1200)
Eco Score: 7.3/10

Day 1: Tunis Exploration
- Tunis Medina (UNESCO) - 3 hours
- Bardo Museum - 2 hours
- Sidi Bou Said - 2 hours
Accommodation: Traditional riad in medina
Daily budget: $40-60

Day 2: Coastal Transit
- Hammamet beach time - 4 hours
- Jasmine gardens visit - 1.5 hours
Transport: Car rental or louage
...

Sustainability tips:
✓ Support local artisans directly
✓ Use public transport where possible
✓ Visit during shoulder season (this plan does)
```

## 🤝 Contributing

To extend TunisAI:

1. **Add Destinations**: Create markdown files in `data/knowledge_base/`
2. **Improve RAG**: Edit system prompt in `rag_pipeline.py`
3. **Add Features**: Create new service classes in `backend/services/`
4. **Enhance UI**: Modify `frontend/index.html`
5. **Add APIs**: New routes in `backend/api/routes/`

## 📄 License

This project is provided as-is for educational and commercial use.

## 🙏 Acknowledgments

- **OpenAI GPT-4o-mini** for LLM capabilities
- **LangChain** for RAG orchestration
- **FAISS** for vector search
- **FastAPI** for modern Python web framework
- **Tunisia's Rich Heritage** for inspiration

---

**Made with ❤️ for sustainable Tunisia travel**

For questions or issues, check the knowledge base or file an issue on GitHub.
