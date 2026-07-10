# Clara AI Meeting Assistant

Production-quality AI meeting assistant with a FastAPI backend and Next.js frontend.

## Project Structure

```
clara-ai-meeting-assistant/
├── backend/                    # FastAPI + Python API
│   ├── app/
│   │   ├── api/v1/             # Versioned REST API routes
│   │   ├── core/               # Config, security, shared settings
│   │   ├── db/                 # Database session & base models
│   │   ├── models/             # Domain models & Pydantic schemas
│   │   ├── services/           # Business logic (transcription, LLM, etc.)
│   │   └── workers/            # Background job processing
│   ├── tests/                  # Unit & integration tests
│   └── uploads/                # Local audio file storage
├── frontend/                   # Next.js + TypeScript UI
│   ├── src/
│   │   ├── app/                # App Router pages & layouts
│   │   ├── components/         # Reusable UI components
│   │   ├── hooks/              # Custom React hooks
│   │   ├── lib/                # API client & utilities
│   │   └── types/              # Shared TypeScript types
│   └── public/                 # Static assets
├── docs/                       # Architecture & API documentation
└── scripts/                    # Dev & deployment scripts
```

## Status

Scaffold only — features not yet implemented.
