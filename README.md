# AlignBot

Data-driven conflict detection tool for early-stage architecture projects. Detects conflicts between stakeholder positions, generates RAG-grounded resolution suggestions, and routes conflicts through agreement or escalation.

## Tech Stack

- **Backend:** Python, FastAPI, SQLAlchemy, SQLite
- **ML:** sentence-transformers (`all-MiniLM-L6-v2`) for semantic detection and RAG retrieval
- **Frontend:** React (Vite)

## Project Structure

```
alignBot/
├── backend/
│   ├── app/
│   │   ├── detection/       # Rule-based + semantic conflict detection
│   │   ├── routers/         # API endpoints
│   │   ├── seed/            # Mock data (clearly labeled)
│   │   │   ├── knowledge_base.json   # 24 KB entries
│   │   │   └── mock_positions.json     # 30 test scenarios
│   │   └── services/        # Embeddings, RAG, conflict logic
│   └── requirements.txt
├── frontend/                # React UI
└── README.md
```

## Setup

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
uvicorn app.main:app --reload --port 8000
```

On first run, the embedding model downloads automatically (~90MB). The SQLite database and knowledge base are seeded automatically.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Roles

Three roles (no authentication):

| Role | Description |
|------|-------------|
| **Architect** (Stakeholder A) | Submits positions, resolves conflicts |
| **Urban Planner** (Stakeholder B) | Submits positions, resolves conflicts |
| **Project Owner** | Reviews escalated conflicts, makes final decisions |

All roles share the same backend — conflicts are visible across roles.

## End-to-End Flow

1. A stakeholder submits a position via AlignBot Chat
2. Backend compares against other stakeholders' positions on the same element
3. If conflict detected: creates Conflict record, runs RAG for AI suggestions
4. Conflict appears in Conflicts list with severity and both positions
5. Stakeholder selects an AI suggestion or proposes their own resolution
6. Other stakeholder clicks **Agree** (resolved) or **Disagree** (escalated to Project Owner)
7. Project Owner issues final decision on escalated conflicts

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/positions` | Submit position (triggers detection) |
| GET | `/conflicts` | List conflicts (filter: `?status=open&role=Architect`) |
| GET | `/conflicts/{id}` | Conflict detail with suggestions |
| POST | `/conflicts/{id}/suggestions` | Stakeholder proposes resolution |
| POST | `/conflicts/{id}/choose` | Select a resolution |
| POST | `/conflicts/{id}/agree` | Agree → resolved |
| POST | `/conflicts/{id}/disagree` | Disagree → escalated |
| GET | `/escalated` | Project Owner's escalated view |
| POST | `/conflicts/{id}/decide` | Project Owner final decision |
| GET | `/knowledge` | Inspect knowledge base |
| GET | `/evaluation/report` | Detection & retrieval evaluation |
| GET | `/evaluation/detection` | Mock dataset confusion matrix |
| GET | `/health` | Health check + embedding status |

## Testing the Flow

1. Start backend and frontend
2. As **Architect**, submit: Foundation Depth / "Foundation depth of 2.5m required..."
3. Switch to **Urban Planner**, submit same element: "Maximum soil disturbance depth of 1.8m..."
4. Conflict detected (rule-based, High severity) — view in Conflicts tab
5. Select an AI suggestion or propose your own
6. Switch to the other role, click Agree or Disagree
7. If escalated, switch to **Project Owner** to decide

## Evaluation

```bash
curl http://localhost:8000/evaluation/detection
curl http://localhost:8000/evaluation/report
```

Reports include:
- Detection confusion counts on mock dataset (TP/FP/TN/FN)
- Per-conflict detection method and divergence score
- Retrieval logs with KB entry source and similarity scores
- Role bias check (flag counts per role)

## Mock Data

All seed data is in `backend/app/seed/`:
- `knowledge_base.json` — 24 resolution entries (marked `is_mock: true/false`)
- `mock_positions.json` — 30 scenarios (25 expected conflicts, 5 non-conflicts)

No hardcoded detection results — all scores are computed at runtime.
