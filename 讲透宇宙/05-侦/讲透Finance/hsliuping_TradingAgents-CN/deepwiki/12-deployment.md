<!-- source: DeepWiki mcp.deepwiki.com · repo hsliuping/TradingAgents-CN · page 12 Deployment · fetched 2026-11-12 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [app/core/config.py](app/core/config.py)
- [app/main.py](app/main.py)

</details>



This page provides a high-level overview of deployment topologies, environment configuration, database management, and operational maintenance for the `TradingAgents-CN` multi-agent LLM financial analysis platform. The system is designed for containerized production and local development using a multi-service architecture encompassing a FastAPI backend (`[app/main.py:16-32]()`), a Vue 3 frontend application, background worker services, MongoDB storage, and Redis caching.

For detailed operational guides, see the child pages:
- [Docker Compose Deployment](#12.1)
- [Environment Configuration](#12.2)
- [Database Setup and Migrations](#12.3)
- [System Monitoring and Maintenance](#12.4)

---

## 12.1 Docker Compose Deployment

The primary production deployment strategy relies on containerized microservices managed via Docker Compose. The environment isolates the backend API, frontend static server (Nginx), database, and caching instances within a dedicated bridge network. Configuration parameters, API keys, and connection strings are injected into the containers at runtime from environment files.

For full instructions on multi-service orchestration, port mappings, scaling workers, and container health configurations, see [Docker Compose Deployment](#12.1).

**Deployment Topology and Code Entity Mapping**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Browser[""User Web Browser""]
        APIClient[""External API Client""]
    end

    subgraph "CodeEntitySpace"
        Frontend[""Vue 3 Frontend<br/>(frontend/src)""]
        FastAPIApp[""FastAPI Application<br/>app/main.py""]
        SettingsMod[""Pydantic Settings<br/>app/core/config.py""]
        MongoConn[""Database Engine<br/>app/core/database.py""]
        RedisCache[""Redis Cache Service""]
    end

    Browser -->|"HTTP"| Frontend
    APIClient -->|"REST/SSE"| FastAPIApp
    Frontend -->|"API Calls"| FastAPIApp
    FastAPIApp -->|"Loads Config"| SettingsMod
    FastAPIApp -->|"Connects DB"| MongoConn
    FastAPIApp -->|"Caches State"| RedisCache
```

Sources: `[app/main.py:16-67]`, `[app/core/config.py:23-80]`

---

## 12.2 Environment Configuration

System configuration is managed through a multi-tier structure prioritizing environment variables, `.env` files, and fallback defaults defined in `[app/core/config.py:23-183]()`. The `Settings` class handles loading database URIs, security tokens, API keys for LLM providers (such as DeepSeek and DashScope), and proxy options (`[app/core/config.py:117-123]()`).

Essential parameters include `MONGODB_CONNECTION_STRING` `[.env.example:19]`, `REDIS_HOST` `[.env.example:30]`, `JWT_SECRET` `[.env.example:41]`, and various model integration keys.

For a comprehensive variable catalog and validation rules, see [Environment Configuration](#12.2).

**Configuration Resolution Flow**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        EnvFile[""Environment File (.env)""]
        SysEnv[""OS Environment Variables""]
    end

    subgraph "CodeEntitySpace"
        ConfigModel[""Settings Class<br/>app/core/config.py""]
        AppMain[""App Startup<br/>app/main.py""]
    end

    EnvFile -->|"Parsed by"| ConfigModel
    SysEnv -->|"Overrides"| ConfigModel
    ConfigModel -->|"Injected into"| AppMain
```

Sources: `[.env.example:1-76]`, `[app/core/config.py:23-58]`

---

## 12.3 Database Setup and Migrations

Persistence relies on MongoDB for structured storage (including user accounts, analysis reports, stock fundamentals, and operational logs) and Redis for fast state caching, queues, and session management (`[app/core/config.py:38-80]()`). Database initialization and collection indexing are triggered automatically upon backend startup via `[app/main.py:30]()`.

Versioned migration scripts and runner utilities under the migration packages manage schema evolution across updates.

For collection schemas, index strategies, and migration execution steps, see [Database Setup and Migrations](#12.3).

**Database & Cache Integration**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DataStore[""Persistent Data Store""]
    end

    subgraph "CodeEntitySpace"
        InitDb[""init_db()<br/>app/core/database.py""]
        ConfigSettings[""Settings<br/>app/core/config.py""]
        MainApp[""Main Application Entry<br/>app/main.py""]
    end

    MainApp -->|"Calls"| InitDb
    InitDb -->|"Reads Connection URIs"| ConfigSettings
    ConfigSettings -->|"Supplies MONGO_URI & REDIS_URL"| DataStore
```

Sources: `[app/main.py:29-30]`, `[app/core/config.py:38-80]`

---

## 12.4 System Monitoring and Maintenance

Production reliability is maintained through built-in health check endpoints, structured logging managers (`[app/core/logging_config.py]()`), scheduled background workers managed by APScheduler (`[app/main.py:63-66]()`), and operation audit middlewares (`[app/middleware/operation_log_middleware.py:62]()`). Periodic cleanup jobs clear expired cache entries and stale task states.

For log rotation configurations, health check probes, and administrative maintenance procedures, see [System Monitoring and Maintenance](#12.4).

Sources: `[app/main.py:21-67]`, `[app/core/config.py:107-111]`

---

