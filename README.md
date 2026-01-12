# AI-Agents for Medical Diagnostics

A multi-agent AI diagnostic assistant system where multiple specialist AI agents analyze patient medical reports in parallel, similar to how multiple doctors collaborate in a hospital.

⚠️ **Medical Disclaimer**: This is a Clinical Decision Support System (CDSS). It does NOT replace professional medical advice, diagnosis, or treatment. Always consult with a qualified healthcare provider.

## Features

- **5 Specialist AI Agents**: Cardiology, Neurology, Gastroenterology, General Medicine, Emergency
- **Parallel Analysis**: All agents analyze the report simultaneously for faster results
- **Weighted Consensus**: Intelligent voting system combining opinions based on specialty relevance
- **Top 3 Diagnoses**: Returns the most likely diagnoses with confidence scores and reasoning
- **PDF Reports**: Downloadable professional diagnostic reports
- **Session History**: Track and review past diagnostic sessions

## Tech Stack

- **Frontend**: Next.js 14+, TypeScript, TailwindCSS
- **Backend**: Python 3.11+, FastAPI
- **Database**: SQLite with SQLAlchemy ORM
- **AI Provider**: Groq (LLaMA 3.3 70B)

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Groq API Key ([Get one here](https://console.groq.com))

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# Run the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

Access the application at http://localhost:3000

## System Architecture

```
User → Input Module → Preprocessing → Agent Dispatcher
     → Parallel Specialist Agents (5 agents)
     → Output Normalization
     → Aggregation & Ranking
     → Final Diagnosis Generation
     → Presentation & PDF Report
```

### Specialist Agents

| Agent | Focus Area |
|-------|-----------|
| Cardiology | Heart, blood vessels, cardiovascular conditions |
| Neurology | Brain, spinal cord, nervous system disorders |
| Gastroenterology | Digestive system, liver, pancreas conditions |
| General Medicine | Broad differential diagnosis, systemic diseases |
| Emergency | Life-threatening conditions, critical findings |

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/diagnose` | POST | Submit medical report for analysis |
| `/api/v1/diagnose/{id}` | GET | Get diagnosis results |
| `/api/v1/diagnose/{id}/report` | GET | Download PDF report |
| `/api/v1/diagnose/{id}/status` | GET | Check processing status |
| `/api/v1/history` | GET | List past sessions |

## License

MIT License

## Disclaimer

This system is designed for educational and research purposes. It should not be used as the sole basis for medical decisions. Always consult with qualified healthcare professionals.
