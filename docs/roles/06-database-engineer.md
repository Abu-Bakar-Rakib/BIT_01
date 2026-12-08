# 🗄️ Role 06: Database Engineer Specification

## 1. Storage Architecture Overview
BIT 01 utilizes a tier-based data storage strategy optimized for low latency, zero external setup friction, and local privacy.

```
┌────────────────────────────────────────────────────────┐
│                      BIT 01 STORAGE                    │
├────────────────────────────┬───────────────────────────┤
│ Tier 1: In-Memory / LRU    │ Inflight drafts, lock     │
│                            │ states, audio queues      │
├────────────────────────────┼───────────────────────────┤
│ Tier 2: File System Store  │ data/history.json         │
│                            │ notebooks/*.ipynb         │
├────────────────────────────┼───────────────────────────┤
│ Tier 3 (Roadmap): RAG/DB   │ SQLite / pgvector / Redis │
└────────────────────────────┴───────────────────────────┘
```

---

## 2. Current Implementation: JSON Document Persistence
Conversation history is maintained at `data/history.json`.

### 2.1 Schema Definition
```json
[
  {
    "role": "user",
    "content": "What is the capital of Bangladesh?"
  },
  {
    "role": "assistant",
    "content": "The capital of Bangladesh is Dhaka."
  }
]
```

### 2.2 Memory Windowing (Sliding Window Context)
To prevent context overflow and unbounded token cost growth, `bit_01/brain.py` applies a sliding window:
- Retains up to `HISTORY_KEEP = 24` conversation turns.
- Atomic file writes prevent history corruption during abrupt shutdowns.

---

## 3. Production Database Migration Blueprint (PostgreSQL / SQLite)

For multi-user deployments or persistent long-term memory across sessions, the following relational schema is established:

```sql
-- Conversations Table
CREATE TABLE sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_name VARCHAR(128) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Message Ledger Table
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    role VARCHAR(32) NOT NULL CHECK (role IN ('system', 'user', 'assistant', 'tool')),
    content TEXT NOT NULL,
    raw_payload JSONB,
    token_count INT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Tool Execution Telemetry Table
CREATE TABLE tool_executions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    message_id UUID REFERENCES messages(id) ON DELETE SET NULL,
    tool_name VARCHAR(64) NOT NULL,
    arguments JSONB NOT NULL,
    result JSONB,
    duration_ms INT NOT NULL,
    success BOOLEAN NOT NULL DEFAULT TRUE,
    executed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Vector Memory Table for Semantic Retrieval (pgvector)
CREATE TABLE semantic_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID REFERENCES sessions(id) ON DELETE CASCADE,
    document_chunk TEXT NOT NULL,
    embedding vector(1536), -- e.g. text-embedding-3-small or Gemini text-embedding-004
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_semantic_memory_vector ON semantic_memory USING ivfflat (embedding vector_cosine_ops);
```

---

## 4. Cache & Data Lifecycle Policy
1. **Quranic Ayah Audio Cache**: Proxied audio streams are cached on disk and delivered with HTTP `max-age=86400` headers.
2. **Notebook Artifacts**: Automatically stored in `notebooks/` with ISO timestamps, cleaned up via retention cron after 30 days.
3. **Data Privacy**: Local-first storage guarantees no session telemetry or audio leaves the host machine unless explicitly routed to the user's chosen LLM provider.
