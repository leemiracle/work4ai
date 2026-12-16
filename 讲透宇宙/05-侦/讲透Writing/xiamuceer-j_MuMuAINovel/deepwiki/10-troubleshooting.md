<!-- source: DeepWiki mcp.deepwiki.com · repo xiamuceer-j/MuMuAINovel · page 10 Troubleshooting · fetched 2026-11-12 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/app/api/mcp_plugins.py
- backend/app/database.py
- backend/app/logger.py
- backend/app/mcp/facade.py
- backend/app/models/__init__.py
- backend/app/schemas/career.py
- backend/app/services/ai_clients/anthropic_client.py
- backend/app/services/ai_clients/gemini_client.py
- backend/app/services/ai_clients/openai_client.py
- backend/app/services/ai_service.py
- backend/app/utils/sse_response.py
- docker-compose.yml
- frontend/src/utils/sseClient.ts

</details>



This page documents common issues encountered when deploying, configuring, and using MuMuAINovel, along with their diagnostic steps and solutions. It covers problems related to deployment, database connections, AI provider integration, Model Context Protocol (MCP) plugins, and streaming operations.

---

## Deployment Issues

### Docker Container Won't Start

**Symptoms:**
- Container exits immediately after starting.
- `docker-compose up` shows error messages.
- Container status shows "Exited (1)".

**Diagnostic Steps:**
```bash
# Check container logs
docker-compose logs mumuainovel

# Check health status of dependencies
docker-compose ps
```

**Common Causes and Solutions:**

| Issue | Cause | Solution |
|-------|-------|----------|
| Database not ready | `mumuainovel` starts before `postgres` is healthy | Ensure `depends_on` with `condition: service_healthy` is in `docker-compose.yml` [docker-compose.yml:58-60](). |
| Missing `.env` file | Configuration file not found or not mounted | Verify `.env` exists in the root directory and is mounted as `:ro` [docker-compose.yml:66](). |
| Port conflict | Port 8000 or 5432 already in use | Change `APP_PORT` or `POSTGRES_PORT` in `.env` [docker-compose.yml:15,62](). |

**Sources:** [docker-compose.yml:1-144]()

---

## AI and SSE Streaming Issues

### Server-Sent Events (SSE) Timeouts

**Symptoms:**
- Generation progress bar freezes.
- Browser console shows "SSE connection failed" or "EventSource error".
- "GeneratorExit" warnings in backend logs.

**SSE Flow and Error Handling:**
The system uses `SSEPostClient` (frontend) and `WizardProgressTracker` (backend) to manage long-running AI tasks. Disconnections often occur due to reverse proxy timeouts (e.g., Nginx) or AI provider latency.

Title: SSE Connection Lifecycle and Failure Points
```mermaid
sequenceDiagram
    participant FE as "SSEPostClient<br/>[frontend/src/utils/sseClient.ts]"
    participant BE as "WizardProgressTracker<br/>[app/utils/sse_response.py]"
    participant DB as "Database Session<br/>[app/database.py]"
    
    FE->>BE: POST Request (JSON)
    BE->>DB: get_db() yield session
    Note over BE: ProgressStage.INIT [app/utils/sse_response.py:101]
    
    loop AI Generation
        BE->>FE: data: {"type": "chunk", "content": "..."}
    end

    alt Client Disconnect
        FE--xBE: Connection Closed
        BE->>DB: raise GeneratorExit
        DB->>DB: session.rollback() [app/database.py:176-185]
        Note over DB: Log "SSE连接断开"
    end
```

**Solutions:**
1. **Increase Proxy Timeouts:** If using Nginx, set `proxy_read_timeout` to at least `300s`.
2. **Check GeneratorExit Logs:** If you see "GeneratorExit回滚成功" [backend/app/database.py:183](), the backend handled the disconnect correctly, but the network path was interrupted.
3. **Retry Logic:** The `WizardProgressTracker` includes built-in retry messaging [backend/app/utils/sse_response.py:200-206]().

**Sources:** [backend/app/utils/sse_response.py:51-210](), [frontend/src/utils/sseClient.ts:125-215](), [backend/app/database.py:176-185]()

---

## Model Context Protocol (MCP) Issues

### MCP Plugin Registration Failures

**Symptoms:**
- Plugin status shows "error" in the UI.
- Backend logs show "后台注册MCP插件最终失败".
- AI generation ignores tools even when plugins are "active".

**MCP Architecture and Registration:**
The `MCPClientFacade` manages connections. Registration is often performed in the background to prevent blocking the UI.

Title: MCP Plugin Registration and Facade Interaction
```mermaid
graph TD
    subgraph "API Layer"
        C["create_plugin<br/>[app/api/mcp_plugins.py:191]"]
    end

    subgraph "Background Processing"
        R["_register_plugin_background<br/>[app/api/mcp_plugins.py:51]"]
    end

    subgraph "Code Entity: MCPClientFacade"
        F["mcp_client.register()<br/>[app/mcp/facade.py:146]"]
        S["_sessions Dict<br/>[app/mcp/facade.py:179]"]
    end

    C -->|"spawn task"| R
    R -->|"retry loop"| F
    F -->|"success"| S
    R -->|"update DB"| DB[("PostgreSQL<br/>MCPPlugin Table")]
```

**Common MCP Fixes:**
1. **URL Validation:** HTTP/SSE plugins must have a valid `server_url` [backend/app/api/mcp_plugins.py:36-41]().
2. **Auto-MCP Logic:** The `AIService` only loads tools if `enable_mcp` is True and plugins are "active" in the database [backend/app/services/ai_service.py:127-138]().
3. **Cache Invalidation:** Use `clear_mcp_cache()` if plugin tools have changed but the AI isn't seeing them [backend/app/services/ai_service.py:139-155]().

**Sources:** [backend/app/api/mcp_plugins.py:51-126](), [backend/app/mcp/facade.py:146-200](), [backend/app/services/ai_service.py:37-155]()

---

## Database and Session Issues

### Connection Pool Exhaustion

**Symptoms:**
- Backend logs show: `PostgreSQL 连接池配置: 核心连接: 30, 溢出连接: 20` [backend/app/database.py:112-118]().
- Error: `sqlalchemy.exc.TimeoutError: QueuePool limit of size 30 overflow 20 reached`.

**Diagnostic Table:**

| Metric | Code Reference | Description |
|--------|----------------|-------------|
| `active` | `_session_stats["active"]` | Current sessions created via `get_db` [backend/app/database.py:39](). |
| `generator_exits` | `_session_stats["generator_exits"]` | Tracks sessions closed due to SSE disconnects [backend/app/database.py:41](). |
| `pool_recycle` | `settings.database_pool_recycle` | Time (1800s) after which a connection is closed and recreated [backend/app/database.py:101](). |

**Solution:**
1. **Check for Leaks:** Ensure every `yield session` in `get_db` is followed by proper cleanup [backend/app/database.py:146-174]().
2. **Adjust Environment Variables:** Increase `DATABASE_POOL_SIZE` in `docker-compose.yml` if serving many concurrent users [docker-compose.yml:87-92]().

**Sources:** [backend/app/database.py:35-119](), [docker-compose.yml:87-92]()

---

## AI Provider Integration Issues

### Provider Specific Errors

**OpenAI / Anthropic / Gemini:**
The `AIService` standardizes these providers, but each has unique client logic.

- **Anthropic:** Uses `AsyncAnthropic` and requires `max_tokens` [backend/app/services/ai_clients/anthropic_client.py:12-47]().
- **Gemini:** Requires a specific `generateContent` URL format with an API key as a query parameter [backend/app/services/ai_clients/gemini_client.py:57]().
- **JSON Parsing:** If the AI returns malformed JSON, the `clean_json_response` and `parse_json` helpers are used to recover data [backend/app/services/ai_service.py:22]().

**Solution:**
- Verify the `DEFAULT_AI_PROVIDER` and `DEFAULT_MODEL` in your `.env` [docker-compose.yml:106-107]().
- If using a proxy, ensure `OPENAI_BASE_URL` or `ANTHROPIC_BASE_URL` is set correctly [docker-compose.yml:101-105]().

**Sources:** [backend/app/services/ai_service.py:74-125](), [backend/app/services/ai_clients/anthropic_client.py:12-47](), [backend/app/services/ai_clients/gemini_client.py:10-75](), [docker-compose.yml:99-110]()

---

