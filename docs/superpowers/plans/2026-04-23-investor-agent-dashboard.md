# Investor AI Agent Dashboard — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a full-stack web app where real estate investors log in with Google and interact with 10 AI agents (chat + form interfaces), with all sessions persisted to PostgreSQL.

**Architecture:** React SPA (Vite + TailwindCSS) calls a FastAPI backend that loads `.md` skill files as Claude system prompts and streams responses via SSE. Google OAuth issues JWTs stored in httpOnly cookies. PostgreSQL stores users, conversations, messages, and form results.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy 2, Alembic, `anthropic` SDK, `authlib`, `python-jose`, PostgreSQL 15+; React 18, TypeScript, Vite, TailwindCSS, React Router 6.

---

## File Map

```
Investor Agent/
├── skills/                          # .md agent skill files (moved from root)
│   ├── 01-deal-sourcer.md
│   ├── 02-financial-analyst.md
│   └── ...
├── backend/
│   ├── main.py                      # FastAPI app + router mounts + CORS
│   ├── config.py                    # Pydantic Settings (env vars)
│   ├── database.py                  # SQLAlchemy engine + session factory
│   ├── models.py                    # ORM models: User, Conversation, Message, FormResult
│   ├── schemas.py                   # Pydantic request/response models
│   ├── dependencies.py              # get_db, get_current_user FastAPI deps
│   ├── agents/
│   │   ├── loader.py                # Load .md skill files by agent slug
│   │   └── claude.py                # Anthropic SDK streaming generator
│   ├── routers/
│   │   ├── auth.py                  # GET /auth/google, GET /auth/google/callback
│   │   ├── chat.py                  # POST /chat/{agent}, GET /conversations/...
│   │   └── analyze.py               # POST /analyze/{agent}, GET /form-results/...
│   ├── alembic/
│   │   ├── env.py
│   │   └── versions/001_initial.py
│   ├── tests/
│   │   ├── conftest.py              # Test DB setup + fixtures
│   │   ├── test_loader.py
│   │   ├── test_claude.py
│   │   ├── test_auth.py
│   │   ├── test_chat.py
│   │   └── test_analyze.py
│   ├── requirements.txt
│   ├── alembic.ini
│   └── .env.example
├── frontend/
│   ├── index.html
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   ├── package.json
│   └── src/
│       ├── main.tsx
│       ├── App.tsx                  # Router + auth guard
│       ├── types/index.ts           # TypeScript interfaces
│       ├── constants/agents.ts      # Agent metadata (slug, name, type, icon, desc)
│       ├── api/
│       │   ├── client.ts            # fetch wrapper with base URL + credentials
│       │   ├── auth.ts              # /auth/google redirect, GET /auth/me
│       │   ├── chat.ts              # POST /chat/{agent}, GET /conversations/...
│       │   └── analyze.ts           # POST /analyze/{agent}, GET /form-results/...
│       ├── hooks/
│       │   ├── useAuth.ts           # Auth state (user, loading, login, logout)
│       │   └── useSSE.ts            # SSE streaming hook
│       ├── components/
│       │   ├── Sidebar.tsx          # Persistent nav sidebar
│       │   ├── AgentHub.tsx         # Home grid of 10 agent cards
│       │   ├── ChatAgent.tsx        # Chat interface (messages + input)
│       │   ├── StreamingMessage.tsx # Renders streaming assistant text
│       │   ├── FormAgent.tsx        # Structured form + output panel
│       │   └── HistoryPanel.tsx     # Past conversations/results list
│       └── pages/
│           ├── LoginPage.tsx        # Google sign-in page
│           └── AgentPage.tsx        # Dispatches to ChatAgent or FormAgent
└── docs/
    └── superpowers/
        ├── specs/2026-04-23-investor-agent-dashboard-design.md
        └── plans/2026-04-23-investor-agent-dashboard.md
```

---

## Task 1: Monorepo Scaffolding

**Files:**
- Create: `skills/` directory (move .md files from root)
- Create: `backend/requirements.txt`
- Create: `backend/.env.example`
- Create: `.gitignore`

- [ ] **Step 1: Move skill files into `/skills/`**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
mkdir -p skills
mv 0*.md skills/
ls skills/
```

Expected output: 10 `.md` files listed.

- [ ] **Step 2: Create `backend/requirements.txt`**

```
fastapi==0.115.0
uvicorn[standard]==0.30.6
sqlalchemy==2.0.35
alembic==1.13.2
psycopg2-binary==2.9.9
python-jose[cryptography]==3.3.0
authlib==1.3.1
httpx==0.27.2
anthropic==0.34.2
python-dotenv==1.0.1
pydantic-settings==2.5.2
pytest==8.3.3
pytest-asyncio==0.24.0
```

- [ ] **Step 3: Create `backend/.env.example`**

```bash
DATABASE_URL=postgresql://postgres:password@localhost:5432/investor_agent
TEST_DATABASE_URL=postgresql://postgres:password@localhost:5432/investor_agent_test
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-google-client-secret
JWT_SECRET=your-random-32-char-secret-here
FRONTEND_URL=http://localhost:5173
SKILLS_DIR=../skills
```

- [ ] **Step 4: Install backend dependencies**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
pip3 install -r requirements.txt
```

Expected: all packages install without error.

- [ ] **Step 5: Create `.gitignore` in repo root**

```
# Python
__pycache__/
*.pyc
.venv/
backend/.env

# Node
frontend/node_modules/
frontend/dist/

# Misc
.DS_Store
.superpowers/
```

- [ ] **Step 6: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git init
git add skills/ backend/requirements.txt backend/.env.example .gitignore
git commit -m "chore: scaffold monorepo, move skills to /skills"
```

---

## Task 2: Backend Config, Database, and Models

**Files:**
- Create: `backend/config.py`
- Create: `backend/database.py`
- Create: `backend/models.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_models.py`

- [ ] **Step 1: Write `backend/tests/test_models.py`**

```python
# backend/tests/test_models.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from models import Base, User, Conversation, Message, FormResult
import uuid

@pytest.fixture
def db(tmp_path):
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    Base.metadata.drop_all(engine)

def test_create_user(db):
    user = User(email="test@example.com", name="Test User", google_id="g123", avatar_url=None)
    db.add(user)
    db.commit()
    db.refresh(user)
    assert user.id is not None
    assert user.email == "test@example.com"

def test_create_conversation_with_messages(db):
    user = User(email="a@b.com", name="A", google_id="g1", avatar_url=None)
    db.add(user)
    db.commit()

    conv = Conversation(user_id=user.id, agent_name="deal-sourcer", title="Test run")
    db.add(conv)
    db.commit()

    msg = Message(conversation_id=conv.id, role="user", content="Hello")
    db.add(msg)
    db.commit()

    db.refresh(conv)
    assert len(conv.messages) == 1
    assert conv.messages[0].content == "Hello"

def test_create_form_result(db):
    user = User(email="c@d.com", name="C", google_id="g2", avatar_url=None)
    db.add(user)
    db.commit()

    result = FormResult(
        user_id=user.id,
        agent_name="financial-analyst",
        input_data={"purchase_price": 1000000},
        output_data={"cap_rate": "8.8%"},
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    assert result.input_data["purchase_price"] == 1000000
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_models.py -v
```

Expected: `ImportError: No module named 'models'`

- [ ] **Step 3: Create `backend/config.py`**

```python
# backend/config.py
from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    database_url: str
    test_database_url: str = ""
    anthropic_api_key: str
    google_client_id: str
    google_client_secret: str
    jwt_secret: str
    frontend_url: str = "http://localhost:5173"
    skills_dir: str = "../skills"

    model_config = {"env_file": ".env"}

settings = Settings()

SKILLS_PATH = Path(__file__).parent / settings.skills_dir
```

- [ ] **Step 4: Create `backend/database.py`**

```python
# backend/database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from config import settings

engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
    pass
```

- [ ] **Step 5: Create `backend/models.py`**

```python
# backend/models.py
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    google_id = Column(String, unique=True, nullable=False)
    avatar_url = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    form_results = relationship("FormResult", back_populates="user", cascade="all, delete-orphan")

class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    title = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", order_by="Message.created_at", cascade="all, delete-orphan")

class Message(Base):
    __tablename__ = "messages"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    role = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    conversation = relationship("Conversation", back_populates="messages")

class FormResult(Base):
    __tablename__ = "form_results"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    agent_name = Column(String, nullable=False)
    input_data = Column(JSONB, nullable=False)
    output_data = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="form_results")
```

- [ ] **Step 6: Update `backend/tests/test_models.py` to import from local models**

The test already imports `from models import Base, User, ...` — no change needed. But because the test uses SQLite (not PostgreSQL), swap `UUID` and `JSONB` to work with SQLite in the test fixture. Update `conftest.py` instead:

Create `backend/tests/conftest.py`:

```python
# backend/tests/conftest.py
import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

@pytest.fixture(scope="function")
def engine():
    eng = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    # SQLite doesn't know UUID/JSONB — import models AFTER patching engine
    from database import Base
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)

@pytest.fixture(scope="function")
def db(engine):
    with Session(engine) as session:
        yield session
```

And update `test_models.py` to remove its local engine fixture (use the one from conftest):

```python
# backend/tests/test_models.py
from models import User, Conversation, Message, FormResult

def test_create_user(db):
    user = User(email="test@example.com", name="Test User", google_id="g123", avatar_url=None)
    db.add(user)
    db.commit()
    db.refresh(user)
    assert user.id is not None
    assert user.email == "test@example.com"

def test_create_conversation_with_messages(db):
    user = User(email="a@b.com", name="A", google_id="g1", avatar_url=None)
    db.add(user)
    db.commit()
    conv = Conversation(user_id=user.id, agent_name="deal-sourcer", title="Test run")
    db.add(conv)
    db.commit()
    msg = Message(conversation_id=conv.id, role="user", content="Hello")
    db.add(msg)
    db.commit()
    db.refresh(conv)
    assert len(conv.messages) == 1
    assert conv.messages[0].content == "Hello"

def test_create_form_result(db):
    user = User(email="c@d.com", name="C", google_id="g2", avatar_url=None)
    db.add(user)
    db.commit()
    result = FormResult(
        user_id=user.id,
        agent_name="financial-analyst",
        input_data={"purchase_price": 1000000},
        output_data={"cap_rate": "8.8%"},
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    assert result.input_data["purchase_price"] == 1000000
```

- [ ] **Step 7: Create `.env` for backend (copy from `.env.example` and fill in values)**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
cp .env.example .env
# Edit .env: set DATABASE_URL, ANTHROPIC_API_KEY, GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, JWT_SECRET
```

Note: `DATABASE_URL` needs a running PostgreSQL instance. For tests, SQLite is used.

- [ ] **Step 8: Run tests to verify they pass**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_models.py -v
```

Expected:
```
PASSED tests/test_models.py::test_create_user
PASSED tests/test_models.py::test_create_conversation_with_messages
PASSED tests/test_models.py::test_create_form_result
```

- [ ] **Step 9: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/
git commit -m "feat: add database models and config"
```

---

## Task 3: Alembic Migrations

**Files:**
- Create: `backend/alembic.ini`
- Create: `backend/alembic/env.py`
- Create: `backend/alembic/versions/001_initial.py`

- [ ] **Step 1: Initialize Alembic**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
alembic init alembic
```

- [ ] **Step 2: Update `backend/alembic/env.py`** to point at our models

Replace the content of `alembic/env.py` with:

```python
# backend/alembic/env.py
import os
import sys
from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from database import Base
import models  # noqa: F401 — registers all models with Base.metadata

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online():
    connectable = engine_from_config(
        config.get_section(config.config_ini_section),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 3: Update `backend/alembic.ini`** — set the database URL placeholder

In `alembic.ini`, find the line `sqlalchemy.url = driver://user:pass@localhost/dbname` and replace with:

```ini
sqlalchemy.url = %(DATABASE_URL)s
```

Then in `alembic/env.py`, before `run_migrations_online()`, add:

```python
from dotenv import load_dotenv
load_dotenv()
config.set_main_option("sqlalchemy.url", os.environ["DATABASE_URL"])
```

Add `python-dotenv` import at the top of `env.py`.

- [ ] **Step 4: Auto-generate initial migration**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
alembic revision --autogenerate -m "initial"
```

Expected: creates `alembic/versions/<hash>_initial.py` with `create_table` ops for all 4 tables.

- [ ] **Step 5: Run migration against your local PostgreSQL database**

```bash
alembic upgrade head
```

Expected output ends with: `Running upgrade  -> <hash>, initial`

Verify in psql:
```bash
psql $DATABASE_URL -c "\dt"
```

Expected: `users`, `conversations`, `messages`, `form_results`, `alembic_version` tables listed.

- [ ] **Step 6: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/alembic/ backend/alembic.ini
git commit -m "feat: add alembic migrations, create initial schema"
```

---

## Task 4: Skill Loader

**Files:**
- Create: `backend/agents/loader.py`
- Create: `backend/agents/__init__.py`
- Create: `backend/tests/test_loader.py`

- [ ] **Step 1: Write `backend/tests/test_loader.py`**

```python
# backend/tests/test_loader.py
import pytest
from pathlib import Path
from agents.loader import load_skill, AGENT_SKILLS

def test_all_agent_slugs_have_skill_files():
    skills_path = Path(__file__).parent.parent.parent / "skills"
    for slug, filename in AGENT_SKILLS.items():
        path = skills_path / filename
        assert path.exists(), f"Missing skill file for {slug}: {filename}"

def test_load_skill_returns_string():
    content = load_skill("deal-sourcer")
    assert isinstance(content, str)
    assert len(content) > 100

def test_load_skill_contains_agent_name():
    content = load_skill("financial-analyst")
    assert "Financial Analyst" in content

def test_load_skill_raises_for_unknown_agent():
    with pytest.raises(ValueError, match="Unknown agent"):
        load_skill("nonexistent-agent")
```

- [ ] **Step 2: Run to verify failure**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
python3 -m pytest tests/test_loader.py -v
```

Expected: `ImportError: No module named 'agents'`

- [ ] **Step 3: Create `backend/agents/__init__.py`**

```python
# backend/agents/__init__.py
```

- [ ] **Step 4: Create `backend/agents/loader.py`**

```python
# backend/agents/loader.py
from pathlib import Path
from config import SKILLS_PATH

AGENT_SKILLS: dict[str, str] = {
    "deal-sourcer": "01-deal-sourcer.md",
    "financial-analyst": "02-financial-analyst.md",
    "feasibility-analyst": "03-feasibility-analyst.md",
    "market-analyst": "04-market-analyst.md",
    "deal-memo-writer": "05-deal-memo-writer.md",
    "asset-manager": "06-asset-manager.md",
    "strategy-ops": "07-strategy-ops-lead.md",
    "lp-communications": "08-lp-communications.md",
    "acquisitions-coordinator": "09-acquisitions-coordinator.md",
    "tax-1031-watchdog": "10-tax-1031-watchdog.md",
}

def load_skill(agent_slug: str) -> str:
    if agent_slug not in AGENT_SKILLS:
        raise ValueError(f"Unknown agent: {agent_slug}. Valid agents: {list(AGENT_SKILLS)}")
    path = SKILLS_PATH / AGENT_SKILLS[agent_slug]
    return path.read_text(encoding="utf-8")
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
python3 -m pytest tests/test_loader.py -v
```

Expected: 4 tests PASSED.

- [ ] **Step 6: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/agents/ backend/tests/test_loader.py
git commit -m "feat: add skill file loader"
```

---

## Task 5: Claude Streaming Generator

**Files:**
- Create: `backend/agents/claude.py`
- Create: `backend/tests/test_claude.py`

- [ ] **Step 1: Write `backend/tests/test_claude.py`**

```python
# backend/tests/test_claude.py
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from agents.claude import stream_agent_response

@pytest.mark.asyncio
async def test_stream_agent_response_yields_text():
    mock_stream = AsyncMock()
    mock_stream.__aenter__ = AsyncMock(return_value=mock_stream)
    mock_stream.__aexit__ = AsyncMock(return_value=False)
    mock_stream.text_stream = aiter(["Hello", " world", "!"])

    with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
        chunks = []
        async for chunk in stream_agent_response(
            system_prompt="You are a test agent.",
            messages=[{"role": "user", "content": "hi"}],
        ):
            chunks.append(chunk)

    assert "".join(chunks) == "Hello world!"

async def aiter(items):
    for item in items:
        yield item
```

- [ ] **Step 2: Run to verify failure**

```bash
python3 -m pytest tests/test_claude.py -v
```

Expected: `ImportError: No module named 'agents.claude'`

- [ ] **Step 3: Create `backend/agents/claude.py`**

```python
# backend/agents/claude.py
from typing import AsyncGenerator
import anthropic
from config import settings

anthropic_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

async def stream_agent_response(
    system_prompt: str,
    messages: list[dict],
    model: str = "claude-opus-4-7",
    max_tokens: int = 4096,
) -> AsyncGenerator[str, None]:
    with anthropic_client.messages.stream(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=messages,
    ) as stream:
        for text in stream.text_stream:
            yield text
```

Note: The Anthropic SDK's `.stream()` is synchronous in this version. The `for text in stream.text_stream` loop yields tokens. We run this in an async context — for high concurrency, wrap in `asyncio.to_thread`. For now, single-threaded streaming is fine.

- [ ] **Step 4: Update test to match synchronous streaming pattern**

```python
# backend/tests/test_claude.py
import pytest
from unittest.mock import patch, MagicMock
from agents.claude import stream_agent_response

def make_mock_stream(tokens):
    mock = MagicMock()
    mock.__enter__ = MagicMock(return_value=mock)
    mock.__exit__ = MagicMock(return_value=False)
    mock.text_stream = iter(tokens)
    return mock

@pytest.mark.asyncio
async def test_stream_agent_response_yields_text():
    mock_stream = make_mock_stream(["Hello", " world", "!"])
    with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
        chunks = []
        async for chunk in stream_agent_response(
            system_prompt="You are a test agent.",
            messages=[{"role": "user", "content": "hi"}],
        ):
            chunks.append(chunk)
    assert "".join(chunks) == "Hello world!"

@pytest.mark.asyncio
async def test_stream_agent_response_empty_messages():
    mock_stream = make_mock_stream(["ok"])
    with patch("agents.claude.anthropic_client.messages.stream", return_value=mock_stream):
        chunks = [c async for c in stream_agent_response(system_prompt="s", messages=[])]
    assert chunks == ["ok"]
```

- [ ] **Step 5: Run tests**

```bash
python3 -m pytest tests/test_claude.py -v
```

Expected: 2 tests PASSED.

- [ ] **Step 6: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/agents/claude.py backend/tests/test_claude.py
git commit -m "feat: add Claude SSE streaming generator"
```

---

## Task 6: Auth — Google OAuth + JWT

**Files:**
- Create: `backend/schemas.py` (partial — UserOut schema)
- Create: `backend/dependencies.py`
- Create: `backend/routers/__init__.py`
- Create: `backend/routers/auth.py`
- Create: `backend/tests/test_auth.py`

- [ ] **Step 1: Write `backend/tests/test_auth.py`**

```python
# backend/tests/test_auth.py
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    from main import app
    return TestClient(app, follow_redirects=False)

def test_google_redirect(client):
    response = client.get("/auth/google")
    assert response.status_code == 302
    assert "accounts.google.com" in response.headers["location"]

def test_me_unauthenticated(client):
    response = client.get("/auth/me")
    assert response.status_code == 401

def test_me_with_valid_token(client, db):
    from models import User
    from routers.auth import create_jwt
    user = User(email="u@test.com", name="U", google_id="g99", avatar_url=None)
    db.add(user)
    db.commit()
    token = create_jwt(str(user.id))
    response = client.get("/auth/me", cookies={"access_token": token})
    assert response.status_code == 200
    assert response.json()["email"] == "u@test.com"
```

- [ ] **Step 2: Run to verify failure**

```bash
python3 -m pytest tests/test_auth.py -v
```

Expected: `ImportError: No module named 'main'`

- [ ] **Step 3: Create `backend/schemas.py`**

```python
# backend/schemas.py
from pydantic import BaseModel
from uuid import UUID
from datetime import datetime

class UserOut(BaseModel):
    id: UUID
    email: str
    name: str
    avatar_url: str | None

    model_config = {"from_attributes": True}

class MessageOut(BaseModel):
    id: UUID
    role: str
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}

class ConversationOut(BaseModel):
    id: UUID
    agent_name: str
    title: str
    created_at: datetime

    model_config = {"from_attributes": True}

class FormResultOut(BaseModel):
    id: UUID
    agent_name: str
    input_data: dict
    output_data: dict | None
    created_at: datetime

    model_config = {"from_attributes": True}
```

- [ ] **Step 4: Create `backend/dependencies.py`**

```python
# backend/dependencies.py
from fastapi import Cookie, HTTPException, Depends
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from database import SessionLocal
from models import User
from config import settings

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(
    access_token: str | None = Cookie(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(access_token, settings.jwt_secret, algorithms=["HS256"])
        user_id: str = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user
```

- [ ] **Step 5: Create `backend/routers/__init__.py`**

```python
# backend/routers/__init__.py
```

- [ ] **Step 6: Create `backend/routers/auth.py`**

```python
# backend/routers/auth.py
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from authlib.integrations.requests_client import OAuth2Session
from jose import jwt
from config import settings
from dependencies import get_db, get_current_user
from models import User
from schemas import UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v3/userinfo"
REDIRECT_URI = "http://localhost:8000/auth/google/callback"

def create_jwt(user_id: str) -> str:
    payload = {
        "sub": user_id,
        "exp": datetime.utcnow() + timedelta(days=30),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")

@router.get("/google")
def google_login():
    client = OAuth2Session(settings.google_client_id, redirect_uri=REDIRECT_URI)
    uri, _ = client.create_authorization_url(
        GOOGLE_AUTH_URL,
        scope="openid email profile",
    )
    return RedirectResponse(uri)

@router.get("/google/callback")
def google_callback(code: str, db: Session = Depends(get_db)):
    client = OAuth2Session(settings.google_client_id, settings.google_client_secret, redirect_uri=REDIRECT_URI)
    token = client.fetch_token(GOOGLE_TOKEN_URL, code=code)
    resp = client.get(GOOGLE_USERINFO_URL)
    info = resp.json()

    user = db.query(User).filter(User.google_id == info["sub"]).first()
    if not user:
        user = User(
            email=info["email"],
            name=info["name"],
            google_id=info["sub"],
            avatar_url=info.get("picture"),
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    token_str = create_jwt(str(user.id))
    response = RedirectResponse(url=f"{settings.frontend_url}/")
    response.set_cookie("access_token", token_str, httponly=True, samesite="lax")
    return response

@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.post("/logout")
def logout():
    response = RedirectResponse(url=f"{settings.frontend_url}/login")
    response.delete_cookie("access_token")
    return response
```

- [ ] **Step 7: Create `backend/main.py`**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from routers import auth

app = FastAPI(title="Investor AI Agent Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
```

- [ ] **Step 8: Update `conftest.py` to support test client with DB override**

```python
# backend/tests/conftest.py
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient

@pytest.fixture(scope="function")
def engine():
    eng = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    from database import Base
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)

@pytest.fixture(scope="function")
def db(engine):
    with Session(engine) as session:
        yield session

@pytest.fixture(scope="function")
def client(engine):
    from main import app
    from dependencies import get_db
    from sqlalchemy.orm import Session

    def override_get_db():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app, follow_redirects=False)
    app.dependency_overrides.clear()
```

Update `test_auth.py` to remove its local `client` fixture (the conftest one now provides both `client` and `db`):

```python
# backend/tests/test_auth.py
from models import User
from routers.auth import create_jwt

def test_google_redirect(client):
    response = client.get("/auth/google")
    assert response.status_code == 302
    assert "accounts.google.com" in response.headers["location"]

def test_me_unauthenticated(client):
    response = client.get("/auth/me")
    assert response.status_code == 401

def test_me_with_valid_token(client, db):
    user = User(email="u@test.com", name="U", google_id="g99", avatar_url=None)
    db.add(user)
    db.commit()
    token = create_jwt(str(user.id))
    response = client.get("/auth/me", cookies={"access_token": token})
    assert response.status_code == 200
    assert response.json()["email"] == "u@test.com"
```

- [ ] **Step 9: Run auth tests**

```bash
python3 -m pytest tests/test_auth.py -v
```

Expected: 3 tests PASSED.

- [ ] **Step 10: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/
git commit -m "feat: add Google OAuth + JWT auth"
```

---

## Task 7: Chat Router

**Files:**
- Create: `backend/routers/chat.py`
- Create: `backend/tests/test_chat.py`
- Modify: `backend/main.py`

- [ ] **Step 1: Write `backend/tests/test_chat.py`**

```python
# backend/tests/test_chat.py
import pytest
from unittest.mock import patch, MagicMock
from models import User
from routers.auth import create_jwt

@pytest.fixture
def authed_client(client, db):
    user = User(email="investor@test.com", name="Investor", google_id="ggg1", avatar_url=None)
    db.add(user)
    db.commit()
    token = create_jwt(str(user.id))
    client.cookies.set("access_token", token)
    return client, user

def test_chat_unauthenticated(client):
    response = client.post("/chat/deal-sourcer", json={"message": "hello"})
    assert response.status_code == 401

def test_chat_unknown_agent(authed_client):
    client, _ = authed_client
    with patch("routers.chat.stream_agent_response", return_value=iter([])):
        response = client.post("/chat/nonexistent-agent", json={"message": "hi"})
    assert response.status_code == 422

def test_list_conversations_empty(authed_client):
    client, _ = authed_client
    response = client.get("/chat/deal-sourcer/conversations")
    assert response.status_code == 200
    assert response.json() == []

def test_chat_creates_conversation(authed_client, db):
    client, user = authed_client
    def fake_stream(*args, **kwargs):
        yield "Hello from agent"
    with patch("routers.chat.stream_agent_response", side_effect=fake_stream):
        with patch("routers.chat.load_skill", return_value="system prompt"):
            response = client.post(
                "/chat/deal-sourcer",
                json={"message": "find me deals"},
            )
    assert response.status_code == 200
    from models import Conversation
    convs = db.query(Conversation).filter_by(user_id=user.id).all()
    assert len(convs) == 1
    assert convs[0].agent_name == "deal-sourcer"
```

- [ ] **Step 2: Run to verify failure**

```bash
python3 -m pytest tests/test_chat.py -v
```

Expected: `ImportError` or 404 errors.

- [ ] **Step 3: Create `backend/routers/chat.py`**

```python
# backend/routers/chat.py
import json
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from dependencies import get_db, get_current_user
from models import User, Conversation, Message
from schemas import ConversationOut, MessageOut
from agents.loader import load_skill, AGENT_SKILLS
from agents.claude import stream_agent_response

router = APIRouter(prefix="/chat", tags=["chat"])

class ChatRequest(BaseModel):
    message: str
    conversation_id: UUID | None = None

def _get_or_create_conversation(
    db: Session, user: User, agent_name: str, first_message: str, conversation_id: UUID | None
) -> Conversation:
    if conversation_id:
        conv = db.get(Conversation, conversation_id)
        if not conv or conv.user_id != user.id:
            raise HTTPException(status_code=404, detail="Conversation not found")
        return conv
    title = first_message[:60] + ("..." if len(first_message) > 60 else "")
    conv = Conversation(user_id=user.id, agent_name=agent_name, title=title)
    db.add(conv)
    db.commit()
    db.refresh(conv)
    return conv

@router.post("/{agent_name}")
def chat(
    agent_name: str,
    body: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if agent_name not in AGENT_SKILLS:
        raise HTTPException(status_code=422, detail=f"Unknown agent: {agent_name}")

    system_prompt = load_skill(agent_name)
    conv = _get_or_create_conversation(db, current_user, agent_name, body.message, body.conversation_id)

    user_msg = Message(conversation_id=conv.id, role="user", content=body.message)
    db.add(user_msg)
    db.commit()

    history = db.query(Message).filter_by(conversation_id=conv.id).order_by(Message.created_at).all()
    messages = [{"role": m.role, "content": m.content} for m in history[-20:]]

    def event_stream():
        full_response = []
        yield f"data: {json.dumps({'conversation_id': str(conv.id)})}\n\n"
        for chunk in stream_agent_response(system_prompt=system_prompt, messages=messages):
            full_response.append(chunk)
            yield f"data: {json.dumps({'text': chunk})}\n\n"
        yield "data: [DONE]\n\n"
        assistant_msg = Message(conversation_id=conv.id, role="assistant", content="".join(full_response))
        db.add(assistant_msg)
        db.commit()

    return StreamingResponse(event_stream(), media_type="text/event-stream")

@router.get("/{agent_name}/conversations", response_model=list[ConversationOut])
def list_conversations(
    agent_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Conversation)
        .filter_by(user_id=current_user.id, agent_name=agent_name)
        .order_by(Conversation.created_at.desc())
        .all()
    )

@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageOut])
def get_messages(
    conversation_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    conv = db.get(Conversation, conversation_id)
    if not conv or conv.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv.messages
```

- [ ] **Step 4: Add chat router to `backend/main.py`**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from routers import auth, chat

app = FastAPI(title="Investor AI Agent Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(chat.router)
```

- [ ] **Step 5: Run chat tests**

```bash
python3 -m pytest tests/test_chat.py -v
```

Expected: 4 tests PASSED.

- [ ] **Step 6: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/routers/chat.py backend/tests/test_chat.py backend/main.py
git commit -m "feat: add chat router with SSE streaming"
```

---

## Task 8: Analyze Router (Form Agents)

**Files:**
- Create: `backend/routers/analyze.py`
- Create: `backend/tests/test_analyze.py`
- Modify: `backend/main.py`

- [ ] **Step 1: Write `backend/tests/test_analyze.py`**

```python
# backend/tests/test_analyze.py
from unittest.mock import patch
from models import User
from routers.auth import create_jwt

FINANCIAL_INPUT = {
    "purchase_price": 2400000,
    "gross_income": 312000,
    "operating_expenses": 98400,
    "vacancy_rate": 7.0,
    "ltv": 70.0,
    "interest_rate": 7.25,
    "amortization_years": 30,
    "hold_period_years": 5,
}

def authed(client, db):
    user = User(email="form@test.com", name="Form", google_id="ggg2", avatar_url=None)
    db.add(user)
    db.commit()
    token = create_jwt(str(user.id))
    client.cookies.set("access_token", token)
    return client, user

def test_analyze_unauthenticated(client):
    response = client.post("/analyze/financial-analyst", json=FINANCIAL_INPUT)
    assert response.status_code == 401

def test_analyze_unknown_agent(client, db):
    c, _ = authed(client, db)
    response = c.post("/analyze/nonexistent-agent", json={})
    assert response.status_code == 422

def test_analyze_saves_form_result(client, db):
    c, user = authed(client, db)
    def fake_stream(*args, **kwargs):
        yield "Cap Rate: 8.8%"
    with patch("routers.analyze.stream_agent_response", side_effect=fake_stream):
        with patch("routers.analyze.load_skill", return_value="system"):
            response = c.post("/analyze/financial-analyst", json=FINANCIAL_INPUT)
    assert response.status_code == 200
    from models import FormResult
    results = db.query(FormResult).filter_by(user_id=user.id).all()
    assert len(results) == 1
    assert results[0].input_data["purchase_price"] == 2400000

def test_list_form_results(client, db):
    c, _ = authed(client, db)
    response = c.get("/analyze/financial-analyst/results")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
```

- [ ] **Step 2: Run to verify failure**

```bash
python3 -m pytest tests/test_analyze.py -v
```

Expected: 404 errors (routes not yet defined).

- [ ] **Step 3: Create `backend/routers/analyze.py`**

```python
# backend/routers/analyze.py
import json
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from dependencies import get_db, get_current_user
from models import User, FormResult
from schemas import FormResultOut
from agents.loader import load_skill, AGENT_SKILLS
from agents.claude import stream_agent_response

router = APIRouter(prefix="/analyze", tags=["analyze"])

FORM_AGENTS = {"financial-analyst", "feasibility-analyst", "tax-1031-watchdog"}

def _build_form_prompt(agent_name: str, input_data: dict) -> str:
    lines = [f"Please analyze the following inputs for {agent_name.replace('-', ' ').title()}:", ""]
    for key, value in input_data.items():
        lines.append(f"- {key.replace('_', ' ').title()}: {value}")
    return "\n".join(lines)

@router.post("/{agent_name}")
def analyze(
    agent_name: str,
    body: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if agent_name not in AGENT_SKILLS:
        raise HTTPException(status_code=422, detail=f"Unknown agent: {agent_name}")

    system_prompt = load_skill(agent_name)
    user_message = _build_form_prompt(agent_name, body)

    result = FormResult(user_id=current_user.id, agent_name=agent_name, input_data=body)
    db.add(result)
    db.commit()
    db.refresh(result)

    def event_stream():
        full_response = []
        yield f"data: {json.dumps({'result_id': str(result.id)})}\n\n"
        for chunk in stream_agent_response(
            system_prompt=system_prompt,
            messages=[{"role": "user", "content": user_message}],
        ):
            full_response.append(chunk)
            yield f"data: {json.dumps({'text': chunk})}\n\n"
        yield "data: [DONE]\n\n"
        result.output_data = {"raw": "".join(full_response)}
        db.commit()

    return StreamingResponse(event_stream(), media_type="text/event-stream")

@router.get("/{agent_name}/results", response_model=list[FormResultOut])
def list_form_results(
    agent_name: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(FormResult)
        .filter_by(user_id=current_user.id, agent_name=agent_name)
        .order_by(FormResult.created_at.desc())
        .all()
    )
```

- [ ] **Step 4: Add analyze router to `backend/main.py`**

```python
# backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import settings
from routers import auth, chat, analyze

app = FastAPI(title="Investor AI Agent Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(chat.router)
app.include_router(analyze.router)
```

- [ ] **Step 5: Run all backend tests**

```bash
python3 -m pytest tests/ -v
```

Expected: All tests PASSED. Count should be 13+.

- [ ] **Step 6: Start backend to verify it runs**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
uvicorn main:app --reload --port 8000
```

Visit `http://localhost:8000/docs` — should see FastAPI Swagger UI with all routes.

- [ ] **Step 7: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add backend/routers/analyze.py backend/tests/test_analyze.py backend/main.py
git commit -m "feat: add analyze router for form agents"
```

---

## ✅ Backend Checkpoint

All backend routes are implemented and tested. The backend runs independently. Now build the frontend.

---

## Task 9: Frontend Scaffolding

**Files:**
- Create: `frontend/` (Vite + React + TypeScript + Tailwind)

- [ ] **Step 1: Scaffold Vite + React + TypeScript project**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
```

- [ ] **Step 2: Install Tailwind CSS and React Router**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/frontend"
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
npm install react-router-dom
```

- [ ] **Step 3: Configure Tailwind — update `frontend/tailwind.config.js`**

```js
/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        surface: "#1e293b",
        border: "#334155",
      },
    },
  },
  plugins: [],
}
```

- [ ] **Step 4: Replace `frontend/src/index.css`**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  background-color: #0f172a;
  color: #e2e8f0;
}
```

- [ ] **Step 5: Configure Vite proxy — update `frontend/vite.config.ts`**

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/auth': 'http://localhost:8000',
      '/chat': 'http://localhost:8000',
      '/analyze': 'http://localhost:8000',
    },
  },
})
```

- [ ] **Step 6: Verify dev server starts**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/frontend"
npm run dev
```

Visit `http://localhost:5173` — should see default Vite + React page.

- [ ] **Step 7: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/
git commit -m "feat: scaffold React + Vite + Tailwind frontend"
```

---

## Task 10: Types, Constants, and API Client

**Files:**
- Create: `frontend/src/types/index.ts`
- Create: `frontend/src/constants/agents.ts`
- Create: `frontend/src/api/client.ts`
- Create: `frontend/src/api/auth.ts`
- Create: `frontend/src/api/chat.ts`
- Create: `frontend/src/api/analyze.ts`

- [ ] **Step 1: Create `frontend/src/types/index.ts`**

```typescript
export interface User {
  id: string
  email: string
  name: string
  avatar_url: string | null
}

export interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  created_at: string
}

export interface Conversation {
  id: string
  agent_name: string
  title: string
  created_at: string
}

export interface FormResult {
  id: string
  agent_name: string
  input_data: Record<string, unknown>
  output_data: Record<string, unknown> | null
  created_at: string
}
```

- [ ] **Step 2: Create `frontend/src/constants/agents.ts`**

```typescript
export type AgentType = 'chat' | 'form'

export interface AgentMeta {
  slug: string
  name: string
  type: AgentType
  icon: string
  description: string
  category: 'sourcing' | 'underwriting' | 'portfolio'
}

export const AGENTS: AgentMeta[] = [
  { slug: 'deal-sourcer', name: 'Deal Sourcer', type: 'chat', icon: '🔍', description: 'Filter 100 leads to 3 deals/week', category: 'sourcing' },
  { slug: 'market-analyst', name: 'Market Analyst', type: 'chat', icon: '📈', description: 'Rent trends, cap rates, submarket data', category: 'sourcing' },
  { slug: 'financial-analyst', name: 'Financial Analyst', type: 'form', icon: '📊', description: 'CoC, DSCR, IRR in 90 seconds', category: 'underwriting' },
  { slug: 'feasibility-analyst', name: 'Feasibility Analyst', type: 'form', icon: '🏗️', description: 'Zoning, entitlement, envelope math', category: 'underwriting' },
  { slug: 'deal-memo-writer', name: 'Deal Memo Writer', type: 'chat', icon: '📝', description: 'IC-ready memo in one click', category: 'underwriting' },
  { slug: 'asset-manager', name: 'Asset Manager', type: 'chat', icon: '🏢', description: 'Weekly portfolio scorecard + anomaly flags', category: 'portfolio' },
  { slug: 'strategy-ops', name: 'Strategy & Ops', type: 'chat', icon: '🎯', description: 'Weekly executive brief, priorities', category: 'portfolio' },
  { slug: 'lp-communications', name: 'LP Communications', type: 'chat', icon: '💼', description: 'Quarterly updates, distribution letters', category: 'portfolio' },
  { slug: 'acquisitions-coordinator', name: 'Acquisitions Coord.', type: 'chat', icon: '🤝', description: 'Diligence checklist, closing tracker', category: 'portfolio' },
  { slug: 'tax-1031-watchdog', name: 'Tax / 1031 Watchdog', type: 'form', icon: '🔢', description: '1031 deadlines, cost seg, depreciation', category: 'portfolio' },
]

export const AGENT_BY_SLUG = Object.fromEntries(AGENTS.map(a => [a.slug, a]))

export const AGENTS_BY_CATEGORY = {
  sourcing: AGENTS.filter(a => a.category === 'sourcing'),
  underwriting: AGENTS.filter(a => a.category === 'underwriting'),
  portfolio: AGENTS.filter(a => a.category === 'portfolio'),
}
```

- [ ] **Step 3: Create `frontend/src/api/client.ts`**

```typescript
export async function apiFetch(path: string, init?: RequestInit) {
  const res = await fetch(path, { credentials: 'include', ...init })
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`)
  return res
}

export async function apiJson<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await apiFetch(path, init)
  return res.json()
}
```

- [ ] **Step 4: Create `frontend/src/api/auth.ts`**

```typescript
import { apiJson } from './client'
import type { User } from '../types'

export const getMe = () => apiJson<User>('/auth/me')
export const logout = () => fetch('/auth/logout', { method: 'POST', credentials: 'include' })
export const loginWithGoogle = () => { window.location.href = '/auth/google' }
```

- [ ] **Step 5: Create `frontend/src/api/chat.ts`**

```typescript
import { apiJson } from './client'
import type { Conversation, Message } from '../types'

export const listConversations = (agentSlug: string) =>
  apiJson<Conversation[]>(`/chat/${agentSlug}/conversations`)

export const getMessages = (conversationId: string) =>
  apiJson<Message[]>(`/chat/conversations/${conversationId}/messages`)

export function streamChat(agentSlug: string, message: string, conversationId?: string): EventSource {
  const body = JSON.stringify({ message, conversation_id: conversationId ?? null })
  // EventSource doesn't support POST — use fetch with ReadableStream instead
  throw new Error('Use streamChatFetch instead')
}

export async function* streamChatFetch(
  agentSlug: string,
  message: string,
  conversationId?: string,
): AsyncGenerator<{ text?: string; conversation_id?: string }> {
  const res = await fetch(`/chat/${agentSlug}`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message, conversation_id: conversationId ?? null }),
  })
  if (!res.ok) throw new Error(`Chat failed: ${res.status}`)
  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''
    for (const line of lines) {
      if (line.startsWith('data: ') && line !== 'data: [DONE]') {
        yield JSON.parse(line.slice(6))
      }
    }
  }
}
```

- [ ] **Step 6: Create `frontend/src/api/analyze.ts`**

```typescript
import { apiJson } from './client'
import type { FormResult } from '../types'

export const listFormResults = (agentSlug: string) =>
  apiJson<FormResult[]>(`/analyze/${agentSlug}/results`)

export async function* streamAnalyzeFetch(
  agentSlug: string,
  inputData: Record<string, unknown>,
): AsyncGenerator<{ text?: string; result_id?: string }> {
  const res = await fetch(`/analyze/${agentSlug}`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(inputData),
  })
  if (!res.ok) throw new Error(`Analyze failed: ${res.status}`)
  const reader = res.body!.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() ?? ''
    for (const line of lines) {
      if (line.startsWith('data: ') && line !== 'data: [DONE]') {
        yield JSON.parse(line.slice(6))
      }
    }
  }
}
```

- [ ] **Step 7: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/src/types/ frontend/src/constants/ frontend/src/api/
git commit -m "feat: add frontend types, agent constants, and API client"
```

---

## Task 11: Auth Hook, Login Page, and App Router

**Files:**
- Create: `frontend/src/hooks/useAuth.ts`
- Create: `frontend/src/pages/LoginPage.tsx`
- Modify: `frontend/src/App.tsx`
- Modify: `frontend/src/main.tsx`

- [ ] **Step 1: Create `frontend/src/hooks/useAuth.ts`**

```typescript
import { useState, useEffect } from 'react'
import { getMe, logout as apiLogout, loginWithGoogle } from '../api/auth'
import type { User } from '../types'

export function useAuth() {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    getMe()
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setLoading(false))
  }, [])

  const login = loginWithGoogle

  const logout = async () => {
    await apiLogout()
    setUser(null)
    window.location.href = '/login'
  }

  return { user, loading, login, logout }
}
```

- [ ] **Step 2: Create `frontend/src/pages/LoginPage.tsx`**

```tsx
import { loginWithGoogle } from '../api/auth'

export default function LoginPage() {
  return (
    <div className="min-h-screen bg-slate-900 flex items-center justify-center">
      <div className="bg-slate-800 border border-slate-700 rounded-xl p-10 text-center max-w-sm w-full">
        <div className="text-3xl mb-3">🏢</div>
        <h1 className="text-xl font-bold text-white mb-1">Investor AI</h1>
        <p className="text-slate-400 text-sm mb-8">10 AI agents for real estate investors</p>
        <button
          onClick={loginWithGoogle}
          className="w-full bg-blue-600 hover:bg-blue-700 text-white font-semibold py-3 px-6 rounded-lg transition-colors flex items-center justify-center gap-3"
        >
          <svg className="w-5 h-5" viewBox="0 0 24 24">
            <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
            <path fill="currentColor" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
            <path fill="currentColor" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
            <path fill="currentColor" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
          </svg>
          Sign in with Google
        </button>
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Create `frontend/src/App.tsx`**

```tsx
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './hooks/useAuth'
import LoginPage from './pages/LoginPage'
import Home from './pages/Home'
import AgentPage from './pages/AgentPage'
import Sidebar from './components/Sidebar'

function AuthGuard({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="min-h-screen bg-slate-900 flex items-center justify-center text-slate-400">Loading...</div>
  if (!user) return <Navigate to="/login" replace />
  return <>{children}</>
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/*"
          element={
            <AuthGuard>
              <div className="flex h-screen bg-slate-900">
                <Sidebar />
                <main className="flex-1 overflow-y-auto">
                  <Routes>
                    <Route path="/" element={<Home />} />
                    <Route path="/agent/:slug" element={<AgentPage />} />
                  </Routes>
                </main>
              </div>
            </AuthGuard>
          }
        />
      </Routes>
    </BrowserRouter>
  )
}
```

- [ ] **Step 4: Update `frontend/src/main.tsx`**

```tsx
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
```

- [ ] **Step 5: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/src/
git commit -m "feat: add auth hook, login page, and app router"
```

---

## Task 12: Sidebar and Agent Hub

**Files:**
- Create: `frontend/src/components/Sidebar.tsx`
- Create: `frontend/src/pages/Home.tsx`

- [ ] **Step 1: Create `frontend/src/components/Sidebar.tsx`**

```tsx
import { NavLink } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { AGENTS_BY_CATEGORY } from '../constants/agents'

const CATEGORY_LABELS = {
  sourcing: 'Sourcing',
  underwriting: 'Underwriting',
  portfolio: 'Portfolio & Ops',
}

export default function Sidebar() {
  const { user, logout } = useAuth()

  return (
    <aside className="w-52 bg-slate-900 border-r border-slate-800 flex flex-col py-4 flex-shrink-0">
      <div className="px-4 pb-4 border-b border-slate-800 mb-2">
        <div className="text-blue-400 font-bold text-sm">Investor AI</div>
        <div className="text-slate-500 text-xs mt-0.5 truncate">{user?.email}</div>
      </div>

      <NavLink
        to="/"
        end
        className={({ isActive }) =>
          `mx-2 px-3 py-2 rounded-md text-sm font-semibold mb-2 ${isActive ? 'bg-blue-900 text-blue-300' : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800'}`
        }
      >
        🏠 Agent Hub
      </NavLink>

      {(Object.entries(AGENTS_BY_CATEGORY) as [keyof typeof AGENTS_BY_CATEGORY, typeof AGENTS_BY_CATEGORY['sourcing']][]).map(([cat, agents]) => (
        <div key={cat} className="mb-2">
          <div className="px-5 py-1 text-slate-600 text-xs font-bold uppercase tracking-widest">
            {CATEGORY_LABELS[cat]}
          </div>
          {agents.map(agent => (
            <NavLink
              key={agent.slug}
              to={`/agent/${agent.slug}`}
              className={({ isActive }) =>
                `mx-2 px-3 py-1.5 rounded-md text-xs block ${isActive ? 'bg-blue-900 text-blue-300' : 'text-slate-500 hover:text-slate-300 hover:bg-slate-800'}`
              }
            >
              {agent.icon} {agent.name}
            </NavLink>
          ))}
        </div>
      ))}

      <div className="mt-auto px-4">
        <button
          onClick={logout}
          className="text-slate-600 hover:text-slate-400 text-xs"
        >
          Sign out
        </button>
      </div>
    </aside>
  )
}
```

- [ ] **Step 2: Create `frontend/src/pages/Home.tsx`**

```tsx
import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { AGENTS, AGENTS_BY_CATEGORY } from '../constants/agents'

const CATEGORY_LABELS = {
  sourcing: 'Sourcing & Research',
  underwriting: 'Underwriting',
  portfolio: 'Portfolio & Ops',
}

export default function Home() {
  const { user } = useAuth()
  const firstName = user?.name.split(' ')[0] ?? 'there'

  return (
    <div className="p-8">
      <h1 className="text-2xl font-bold text-white mb-1">Good morning, {firstName}</h1>
      <p className="text-slate-500 text-sm mb-8">Select an agent to get started.</p>

      {(Object.entries(AGENTS_BY_CATEGORY) as [keyof typeof AGENTS_BY_CATEGORY, typeof AGENTS_BY_CATEGORY['sourcing']][]).map(([cat, agents]) => (
        <div key={cat} className="mb-8">
          <h2 className="text-slate-500 text-xs font-bold uppercase tracking-widest mb-3">
            {CATEGORY_LABELS[cat]}
          </h2>
          <div className={`grid gap-4 ${cat === 'portfolio' ? 'grid-cols-5' : cat === 'underwriting' ? 'grid-cols-3' : 'grid-cols-2'}`}>
            {agents.map(agent => (
              <Link
                key={agent.slug}
                to={`/agent/${agent.slug}`}
                className="bg-slate-800 border border-slate-700 rounded-xl p-4 hover:border-blue-600 hover:bg-slate-750 transition-colors group"
              >
                <div className="text-2xl mb-2">{agent.icon}</div>
                <div className="text-white font-semibold text-sm mb-1">{agent.name}</div>
                <div className="text-slate-500 text-xs leading-relaxed">{agent.description}</div>
                <div className="mt-3">
                  <span className={`text-xs px-2 py-0.5 rounded ${agent.type === 'form' ? 'bg-blue-950 text-blue-400' : 'bg-green-950 text-green-400'}`}>
                    {agent.type === 'form' ? 'Form' : 'Chat'}
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </div>
      ))}
    </div>
  )
}
```

- [ ] **Step 3: Create placeholder `frontend/src/pages/AgentPage.tsx`** (needed for App.tsx to compile)

```tsx
import { useParams } from 'react-router-dom'
import { AGENT_BY_SLUG } from '../constants/agents'

export default function AgentPage() {
  const { slug } = useParams<{ slug: string }>()
  const agent = slug ? AGENT_BY_SLUG[slug] : null
  if (!agent) return <div className="p-8 text-slate-400">Agent not found.</div>
  return <div className="p-8 text-slate-300">{agent.icon} {agent.name} — coming in next task</div>
}
```

- [ ] **Step 4: Start both servers and verify the hub renders**

Terminal 1:
```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
uvicorn main:app --reload --port 8000
```

Terminal 2:
```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/frontend"
npm run dev
```

Visit `http://localhost:5173`. You should be redirected to `/login`. After clicking "Sign in with Google" (requires real Google credentials in `.env`), you should land on the hub showing all 10 agent cards with the sidebar.

- [ ] **Step 5: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/src/
git commit -m "feat: add sidebar navigation and agent hub home page"
```

---

## Task 13: SSE Hook + Chat Agent

**Files:**
- Create: `frontend/src/hooks/useSSE.ts`
- Create: `frontend/src/components/StreamingMessage.tsx`
- Create: `frontend/src/components/ChatAgent.tsx`
- Create: `frontend/src/components/HistoryPanel.tsx`

- [ ] **Step 1: Create `frontend/src/hooks/useSSE.ts`**

```typescript
import { useState, useCallback } from 'react'
import { streamChatFetch } from '../api/chat'

export function useChatStream(agentSlug: string) {
  const [streaming, setStreaming] = useState(false)
  const [streamingText, setStreamingText] = useState('')

  const sendMessage = useCallback(async (
    message: string,
    conversationId: string | undefined,
    onConversationId: (id: string) => void,
    onComplete: (fullText: string) => void,
  ) => {
    setStreaming(true)
    setStreamingText('')
    let full = ''
    try {
      for await (const chunk of streamChatFetch(agentSlug, message, conversationId)) {
        if (chunk.conversation_id) onConversationId(chunk.conversation_id)
        if (chunk.text) {
          full += chunk.text
          setStreamingText(full)
        }
      }
      onComplete(full)
    } finally {
      setStreaming(false)
      setStreamingText('')
    }
  }, [agentSlug])

  return { streaming, streamingText, sendMessage }
}
```

- [ ] **Step 2: Create `frontend/src/components/StreamingMessage.tsx`**

```tsx
export default function StreamingMessage({ text }: { text: string }) {
  return (
    <div className="bg-slate-800 rounded-xl px-4 py-3 max-w-[85%]">
      <div className="text-blue-400 text-xs font-bold mb-1">AGENT</div>
      <div className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap">
        {text}
        <span className="inline-block w-1.5 h-4 bg-blue-400 ml-0.5 animate-pulse align-middle" />
      </div>
    </div>
  )
}
```

- [ ] **Step 3: Create `frontend/src/components/HistoryPanel.tsx`**

```tsx
import { useEffect, useState } from 'react'
import { listConversations } from '../api/chat'
import type { Conversation } from '../types'

interface Props {
  agentSlug: string
  activeId: string | undefined
  onSelect: (conv: Conversation) => void
  onNew: () => void
}

export default function HistoryPanel({ agentSlug, activeId, onSelect, onNew }: Props) {
  const [conversations, setConversations] = useState<Conversation[]>([])

  useEffect(() => {
    listConversations(agentSlug).then(setConversations).catch(console.error)
  }, [agentSlug])

  return (
    <div className="w-56 border-r border-slate-800 flex flex-col py-4 flex-shrink-0">
      <button
        onClick={onNew}
        className="mx-3 mb-4 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold py-2 px-3 rounded-lg"
      >
        + New Chat
      </button>
      <div className="text-slate-600 text-xs font-bold uppercase tracking-widest px-4 mb-2">History</div>
      <div className="flex-1 overflow-y-auto">
        {conversations.length === 0 && (
          <div className="px-4 text-slate-600 text-xs">No past sessions</div>
        )}
        {conversations.map(conv => (
          <button
            key={conv.id}
            onClick={() => onSelect(conv)}
            className={`w-full text-left px-4 py-2.5 text-xs truncate ${conv.id === activeId ? 'bg-slate-800 text-slate-200' : 'text-slate-500 hover:text-slate-300 hover:bg-slate-800'}`}
          >
            {conv.title}
          </button>
        ))}
      </div>
    </div>
  )
}
```

- [ ] **Step 4: Create `frontend/src/components/ChatAgent.tsx`**

```tsx
import { useState, useRef, useEffect } from 'react'
import { getMessages } from '../api/chat'
import { useChatStream } from '../hooks/useSSE'
import StreamingMessage from './StreamingMessage'
import HistoryPanel from './HistoryPanel'
import type { AgentMeta } from '../constants/agents'
import type { Message, Conversation } from '../types'

export default function ChatAgent({ agent }: { agent: AgentMeta }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [conversationId, setConversationId] = useState<string | undefined>()
  const [input, setInput] = useState('')
  const bottomRef = useRef<HTMLDivElement>(null)
  const { streaming, streamingText, sendMessage } = useChatStream(agent.slug)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingText])

  const loadConversation = async (conv: Conversation) => {
    setConversationId(conv.id)
    const msgs = await getMessages(conv.id)
    setMessages(msgs)
  }

  const startNew = () => {
    setConversationId(undefined)
    setMessages([])
  }

  const send = async () => {
    if (!input.trim() || streaming) return
    const text = input.trim()
    setInput('')
    const userMsg: Message = { id: crypto.randomUUID(), role: 'user', content: text, created_at: new Date().toISOString() }
    setMessages(prev => [...prev, userMsg])

    await sendMessage(
      text,
      conversationId,
      (id) => setConversationId(id),
      (fullText) => {
        const assistantMsg: Message = { id: crypto.randomUUID(), role: 'assistant', content: fullText, created_at: new Date().toISOString() }
        setMessages(prev => [...prev, assistantMsg])
      },
    )
  }

  return (
    <div className="flex h-full">
      <HistoryPanel agentSlug={agent.slug} activeId={conversationId} onSelect={loadConversation} onNew={startNew} />

      <div className="flex-1 flex flex-col">
        <div className="px-6 py-3 border-b border-slate-800">
          <div className="text-white font-semibold text-sm">{agent.icon} {agent.name}</div>
          <div className="text-slate-500 text-xs">{agent.description}</div>
        </div>

        <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-3">
          {messages.length === 0 && !streaming && (
            <div className="bg-slate-800 rounded-xl px-4 py-3 max-w-[85%]">
              <div className="text-blue-400 text-xs font-bold mb-1">AGENT</div>
              <div className="text-slate-400 text-sm">{agent.name} ready. How can I help?</div>
            </div>
          )}
          {messages.map(msg => (
            <div key={msg.id} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div className={`rounded-xl px-4 py-3 max-w-[85%] ${msg.role === 'user' ? 'bg-blue-900 text-blue-100' : 'bg-slate-800 text-slate-300'}`}>
                {msg.role === 'user' && <div className="text-blue-400 text-xs font-bold mb-1">YOU</div>}
                {msg.role === 'assistant' && <div className="text-blue-400 text-xs font-bold mb-1">AGENT</div>}
                <div className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</div>
              </div>
            </div>
          ))}
          {streaming && (
            <div className="flex justify-start">
              <StreamingMessage text={streamingText} />
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <div className="p-4 border-t border-slate-800">
          <div className="flex gap-3">
            <textarea
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); send() } }}
              placeholder="Type your message… (Enter to send, Shift+Enter for newline)"
              className="flex-1 bg-slate-800 border border-slate-700 rounded-lg px-4 py-3 text-sm text-slate-200 placeholder-slate-500 resize-none focus:outline-none focus:border-blue-600"
              rows={2}
              disabled={streaming}
            />
            <button
              onClick={send}
              disabled={streaming || !input.trim()}
              className="bg-blue-600 hover:bg-blue-700 disabled:opacity-40 text-white text-sm font-semibold px-5 rounded-lg"
            >
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}
```

- [ ] **Step 5: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/src/
git commit -m "feat: add chat agent interface with SSE streaming"
```

---

## Task 14: Form Agent Components

**Files:**
- Create: `frontend/src/components/FormAgent.tsx`
- Create form field configs inside `FormAgent.tsx`

- [ ] **Step 1: Create `frontend/src/components/FormAgent.tsx`**

```tsx
import { useState, useEffect } from 'react'
import { streamAnalyzeFetch } from '../api/analyze'
import { listFormResults } from '../api/analyze'
import type { AgentMeta } from '../constants/agents'
import type { FormResult } from '../types'

interface FieldDef {
  key: string
  label: string
  type: 'number' | 'text' | 'select'
  required: boolean
  options?: string[]
  placeholder?: string
}

const FORM_FIELDS: Record<string, FieldDef[]> = {
  'financial-analyst': [
    { key: 'purchase_price', label: 'Purchase Price ($)', type: 'number', required: true, placeholder: '2400000' },
    { key: 'gross_income', label: 'Gross Income T12 ($)', type: 'number', required: true, placeholder: '312000' },
    { key: 'operating_expenses', label: 'Operating Expenses ($)', type: 'number', required: true, placeholder: '98400' },
    { key: 'vacancy_rate', label: 'Vacancy Rate (%)', type: 'number', required: false, placeholder: '7' },
    { key: 'ltv', label: 'LTV (%)', type: 'number', required: true, placeholder: '70' },
    { key: 'interest_rate', label: 'Interest Rate (%)', type: 'number', required: true, placeholder: '7.25' },
    { key: 'amortization_years', label: 'Amortization (yrs)', type: 'number', required: false, placeholder: '30' },
    { key: 'hold_period_years', label: 'Hold Period (yrs)', type: 'number', required: false, placeholder: '5' },
  ],
  'feasibility-analyst': [
    { key: 'address', label: 'Full Property Address', type: 'text', required: true, placeholder: '742 Evergreen Terrace, Springfield IL 62704' },
    { key: 'parcel_id', label: 'Parcel ID / APN', type: 'text', required: false, placeholder: 'Optional' },
    { key: 'intended_use', label: 'Intended Use', type: 'select', required: true, options: ['As-is hold', 'Value-add', 'Change-of-use', 'Ground-up'] },
    { key: 'asset_class', label: 'Asset Class', type: 'select', required: true, options: ['SFR', 'Multi', 'Mixed-use', 'Retail', 'Industrial', 'Land'] },
    { key: 'proposed_unit_count', label: 'Proposed Units', type: 'number', required: false, placeholder: 'Optional' },
    { key: 'proposed_height', label: 'Proposed Height (ft)', type: 'number', required: false, placeholder: 'Optional' },
  ],
  'tax-1031-watchdog': [
    { key: 'properties_count', label: 'Number of Properties', type: 'number', required: true, placeholder: '3' },
    { key: 'active_1031_count', label: 'Active 1031 Exchanges', type: 'number', required: false, placeholder: '0' },
    { key: 'entity_structure', label: 'Entity Structure', type: 'text', required: true, placeholder: 'e.g. 2 LLCs, 1 S-corp' },
    { key: 'recent_sales', label: 'Recent Sales (last 180 days)', type: 'text', required: false, placeholder: 'Describe any recent sales' },
    { key: 'portfolio_notes', label: 'Portfolio Notes', type: 'text', required: false, placeholder: 'Any additional context for the watchdog' },
  ],
}

export default function FormAgent({ agent }: { agent: AgentMeta }) {
  const fields = FORM_FIELDS[agent.slug] ?? []
  const [values, setValues] = useState<Record<string, string>>({})
  const [streaming, setStreaming] = useState(false)
  const [output, setOutput] = useState('')
  const [history, setHistory] = useState<FormResult[]>([])
  const [activeResultId, setActiveResultId] = useState<string | undefined>()

  useEffect(() => {
    listFormResults(agent.slug).then(setHistory).catch(console.error)
  }, [agent.slug])

  const set = (key: string, val: string) => setValues(prev => ({ ...prev, [key]: val }))

  const runAnalysis = async () => {
    const inputData: Record<string, unknown> = {}
    for (const f of fields) {
      const val = values[f.key]
      if (!val && f.required) {
        alert(`${f.label} is required`)
        return
      }
      if (val) inputData[f.key] = f.type === 'number' ? Number(val) : val
    }
    setStreaming(true)
    setOutput('')
    let full = ''
    try {
      for await (const chunk of streamAnalyzeFetch(agent.slug, inputData)) {
        if (chunk.result_id) setActiveResultId(chunk.result_id)
        if (chunk.text) {
          full += chunk.text
          setOutput(full)
        }
      }
      const updated = await listFormResults(agent.slug)
      setHistory(updated)
    } finally {
      setStreaming(false)
    }
  }

  const loadResult = (result: FormResult) => {
    setActiveResultId(result.id)
    const raw = result.output_data?.raw
    if (typeof raw === 'string') setOutput(raw)
    for (const f of fields) {
      const val = result.input_data[f.key]
      if (val !== undefined) set(f.key, String(val))
    }
  }

  return (
    <div className="flex h-full">
      {/* History sidebar */}
      <div className="w-56 border-r border-slate-800 flex flex-col py-4 flex-shrink-0">
        <div className="text-slate-600 text-xs font-bold uppercase tracking-widest px-4 mb-3">Past Analyses</div>
        {history.length === 0 && <div className="px-4 text-slate-600 text-xs">No past runs</div>}
        {history.map(r => (
          <button
            key={r.id}
            onClick={() => loadResult(r)}
            className={`w-full text-left px-4 py-2.5 text-xs ${r.id === activeResultId ? 'bg-slate-800 text-slate-200' : 'text-slate-500 hover:text-slate-300 hover:bg-slate-800'}`}
          >
            {new Date(r.created_at).toLocaleDateString()}
          </button>
        ))}
      </div>

      {/* Form + output */}
      <div className="flex-1 overflow-y-auto p-6">
        <div className="mb-4">
          <div className="text-white font-semibold text-sm">{agent.icon} {agent.name}</div>
          <div className="text-slate-500 text-xs">{agent.description}</div>
        </div>

        <div className="grid grid-cols-2 gap-4 mb-6">
          {fields.map(f => (
            <div key={f.key}>
              <label className="text-slate-500 text-xs font-semibold uppercase tracking-wide block mb-1.5">
                {f.label}{f.required && ' *'}
              </label>
              {f.type === 'select' ? (
                <select
                  value={values[f.key] ?? ''}
                  onChange={e => set(f.key, e.target.value)}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2.5 text-sm text-slate-200 focus:outline-none focus:border-blue-600"
                >
                  <option value="">Select...</option>
                  {f.options!.map(o => <option key={o} value={o}>{o}</option>)}
                </select>
              ) : (
                <input
                  type={f.type}
                  value={values[f.key] ?? ''}
                  onChange={e => set(f.key, e.target.value)}
                  placeholder={f.placeholder}
                  className="w-full bg-slate-800 border border-slate-700 rounded-lg px-3 py-2.5 text-sm text-slate-200 placeholder-slate-600 focus:outline-none focus:border-blue-600"
                />
              )}
            </div>
          ))}
        </div>

        <button
          onClick={runAnalysis}
          disabled={streaming}
          className="bg-blue-600 hover:bg-blue-700 disabled:opacity-40 text-white text-sm font-semibold py-3 px-8 rounded-lg mb-6"
        >
          {streaming ? 'Analyzing…' : 'Run Analysis →'}
        </button>

        {(output || streaming) && (
          <div className="bg-slate-900 border border-slate-700 rounded-xl p-5">
            <div className="text-blue-400 text-xs font-bold mb-3">ANALYSIS OUTPUT</div>
            <div className="text-slate-300 text-sm leading-relaxed whitespace-pre-wrap font-mono">
              {output}
              {streaming && <span className="inline-block w-1.5 h-4 bg-blue-400 ml-0.5 animate-pulse align-middle" />}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
```

- [ ] **Step 2: Commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/src/components/FormAgent.tsx
git commit -m "feat: add form agent interface for financial, feasibility, tax agents"
```

---

## Task 15: Agent Page + Final Wiring

**Files:**
- Modify: `frontend/src/pages/AgentPage.tsx`

- [ ] **Step 1: Update `frontend/src/pages/AgentPage.tsx`**

```tsx
import { useParams, Navigate } from 'react-router-dom'
import { AGENT_BY_SLUG } from '../constants/agents'
import ChatAgent from '../components/ChatAgent'
import FormAgent from '../components/FormAgent'

export default function AgentPage() {
  const { slug } = useParams<{ slug: string }>()
  if (!slug || !AGENT_BY_SLUG[slug]) return <Navigate to="/" replace />
  const agent = AGENT_BY_SLUG[slug]
  return agent.type === 'chat' ? <ChatAgent agent={agent} /> : <FormAgent agent={agent} />
}
```

- [ ] **Step 2: Verify TypeScript compiles cleanly**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/frontend"
npx tsc --noEmit
```

Expected: no errors.

- [ ] **Step 3: End-to-end smoke test**

With both servers running (`uvicorn` on :8000, `vite` on :5173):

1. Visit `http://localhost:5173` → redirects to `/login`
2. Click "Sign in with Google" → Google OAuth flow → redirects back to hub
3. Hub shows 10 agent cards grouped by category
4. Click "Deal Sourcer" in sidebar or hub → chat interface loads
5. Type a message, click Send → streaming response appears token by token
6. Click "Financial Analyst" → form interface loads with all fields
7. Fill in fields, click "Run Analysis →" → streaming output appears
8. Click "Deal Sourcer" again → History panel shows previous conversation
9. Click past conversation → messages reload

- [ ] **Step 4: Final commit**

```bash
cd "/Users/nareshkukkala/Documents/claude/Investor Agent"
git add frontend/src/pages/AgentPage.tsx
git commit -m "feat: wire agent page to chat/form components — dashboard complete"
```

---

## Running the App

```bash
# Terminal 1 — Backend
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/backend"
uvicorn main:app --reload --port 8000

# Terminal 2 — Frontend
cd "/Users/nareshkukkala/Documents/claude/Investor Agent/frontend"
npm run dev
```

Open `http://localhost:5173`.

**Required environment variables in `backend/.env`:**
- `DATABASE_URL` — PostgreSQL connection string
- `ANTHROPIC_API_KEY` — from console.anthropic.com
- `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` — from Google Cloud Console (OAuth 2.0 credentials, redirect URI: `http://localhost:8000/auth/google/callback`)
- `JWT_SECRET` — any random 32+ character string
