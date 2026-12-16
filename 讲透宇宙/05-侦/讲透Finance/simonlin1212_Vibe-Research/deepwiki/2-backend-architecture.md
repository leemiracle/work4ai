<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 2 Backend Architecture · fetched 2026-11-12 -->

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [VISION.md](VISION.md)
- [backend/README.md](backend/README.md)
- [backend/app.py](backend/app.py)

</details>



The Vibe-Research backend is a high-performance, stateless FastAPI application designed to serve as a bridge between raw financial data sources and AI orchestration layers. It adheres to a "Data First" philosophy, ensuring that AI agents operate on objective facts retrieved in real-time rather than training data.

The backend is organized into specialized modules for A-share data, global markets, news aggregation, and portfolio management. It features a robust dependency management system that allows the server to remain functional even when certain third-party libraries (like `akshare` or `mootdx`) are missing.

### System Overview Diagram

This diagram illustrates the request flow from the Frontend through the FastAPI middleware to the specialized data layers and AI orchestration.

```mermaid
graph TD
    subgraph "Frontend Space"
        UI["React 19 App"]
    end

    subgraph "Backend Entity Space (backend/app.py)"
        direction TB
        CORS["CORSMiddleware"]
        Auth["_require_api_key"]
        Router["FastAPI Router"]
        
        subgraph "Data Layers"
            AS["astock.py (A-Shares)"]
            GS["gstock.py (Global)"]
            MK["market.py (Sentiment)"]
            NR["newsradar.py (RSS)"]
        end

        subgraph "AI Orchestration"
            Chat["chat.py"]
            Debate["debate.py"]
            Reflect["reflection.py"]
            Tools["tools.py (Shared Tools)"]
        end

        subgraph "Storage & Tasks"
            PF["portfolio.py"]
            MR["myreports.py"]
            Sched["Background Scheduler"]
        end
    end

    UI -->|"HTTP Request"| CORS
    CORS --> Auth
    Auth --> Router
    Router --> AS
    Router --> GS
    Router --> Chat
    Router --> PF
    Chat --> Tools
    Tools --> AS
    Tools --> GS
    Sched -->|"Every 30m"| PF
```
**Sources:** [backend/app.py:15-31](), [backend/app.py:34-44](), [backend/app.py:51-61](), [backend/ROADMAP.md:8-18]()

---

### Core Components and Lifecycle

#### 1. FastAPI Application and API Endpoints
The entry point is `backend/app.py`, which defines all REST endpoints under the `/api` prefix. It handles the request lifecycle, including CORS validation and optional API Key authentication via the `_require_api_key` middleware. The backend is designed to be stateless, with user configurations (like LLM keys) passed per-request rather than stored on the server.

For details, see [FastAPI Application and API Endpoints](#2.1).

#### 2. Data Retrieval Layers
The backend splits data acquisition into two primary modules:
*   **A-Share Layer (`astock.py`):** Utilizes the `a-stock-data` toolkit to fetch China-specific market data, including valuation, capital flows, and financials. It employs a "Graceful Degradation" pattern where optional dependencies like `mootdx` are checked at runtime.
*   **Global Layer (`gstock.py`):** Manages data for US, HK, and other global markets using EastMoney's `push2` protocol and SEC EDGAR XBRL pipelines.

For details, see [A-Share Data Layer (astock.py)](#2.2) and [Global Stock Data Layer (gstock.py)](#2.3).

#### 3. Market Sentiment and News Radar
The system tracks broad market "vibes" through:
*   **Market Overview (`market.py`):** Calculates breadth indicators and short-term emotional heatmaps.
*   **News Radar (`newsradar.py`):** Aggregates over 100 RSS sources across 12 industry tracks to provide real-time intelligence.

For details, see [Market Overview and News Radar](#2.4).

#### 4. Local Persistence (Portfolio & Reports)
User-specific data such as stock holdings and uploaded research reports are stored locally in `~/.vibe-research/`.
*   **Portfolio (`portfolio.py`):** Manages holdings with weighted-average cost calculations and background price refreshes.
*   **Reports (`myreports.py`):** Handles local PDF/text storage with automatic industry tagging.

For details, see [Portfolio and Research Reports Management](#2.5).

---

### Request Lifecycle and Security

The backend enforces security and stability through a series of middlewares and validation steps before any data tool is executed.

| Component | Logic Entity | Description |
| :--- | :--- | :--- |
| **CORS** | `_ORIGINS` | Controlled via `VR_ALLOW_ORIGINS` environment variable. |
| **Auth** | `_require_api_key` | Validates `Authorization: Bearer <key>` if `VR_API_KEY` is set. |
| **Validation** | `_validate(code)` | Ensures stock tickers are 6-digit strings to prevent injection. |
| **Streaming** | `_ndjson(events)` | Wraps AI responses in NDJSON for real-time frontend rendering. |

**Sources:** [backend/app.py:38-44](), [backend/app.py:51-61](), [backend/app.py:66-70](), [backend/app.py:141-150]()

### AI Tool Integration Architecture

The backend bridges the "Natural Language Space" of LLMs with the "Code Entity Space" of data functions through `backend/tools.py`.

```mermaid
graph LR
    subgraph "AI Request"
        LLM["LLM (DeepSeek/GPT)"]
    end

    subgraph "Tool Dispatcher (backend/tools.py)"
        Registry["_HANDLERS Registry"]
        Exec["exec_tool()"]
    end

    subgraph "Data Entities"
        Q["query_quote (astock.py)"]
        V["query_valuation (astock.py)"]
        N["query_news (newsradar.py)"]
        K["query_kline (astock.py)"]
    end

    LLM -->|"Function Call"| Registry
    Registry --> Exec
    Exec --> Q
    Exec --> V
    Exec --> N
    Exec --> K
```
**Sources:** [backend/ROADMAP.md:8-20](), [backend/app.py:91-122]()

### Dependency Management Strategy
The backend uses a "DependencyMissing" pattern to ensure high availability. Core functions (Quotes/Reports) rely on standard libraries (`requests`), while heavy-duty data (K-lines/Financials) use `mootdx` or `akshare`. If these are not installed, the system returns a `501 Not Implemented` status with an installation hint instead of crashing.

**Sources:** [backend/README.md:13-15](), [backend/VISION.md:57-58]()

---

