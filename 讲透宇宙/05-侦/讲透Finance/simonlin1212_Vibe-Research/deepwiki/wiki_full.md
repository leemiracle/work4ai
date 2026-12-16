# Page: Vibe-Research Overview

# Vibe-Research Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [ROADMAP.md](ROADMAP.md)
- [VISION.md](VISION.md)
- [backend/README.md](backend/README.md)

</details>



Vibe-Research is an open-source, personal AI investment research dashboard designed primarily for **China A-shares**, with integrated support for **US, Hong Kong, and Korean** markets [README.md:24-30](). The system functions as a "Research Agent" that wires objective market data into a clean interface while allowing users to plug in their own AI models for subjective analysis [README.md:28-30]().

The core philosophy is strictly non-advisory: the system provides the framework and tools, but the user—and their chosen AI—provides the direction and conclusions [VISION.md:3-5]().

### System Philosophy and Design

Vibe-Research is built on several key pillars that distinguish it from automated trading bots:

*   **Objective Data Over Subjective Prediction**: The system presents facts (quotes, financials, fund flows) and avoids generating buy/sell signals, price targets, or ratings [VISION.md:21-26]().
*   **Multi-Perspective Analysis**: Instead of a single AI answer, the system emphasizes workflows like "Bull vs. Bear" debates to highlight disagreements and data gaps [VISION.md:28-39]().
*   **Local-First Privacy**: Sensitive data—including watchlists, portfolios, local research reports, and API keys—are stored exclusively on the user's machine (typically in `~/.vibe-research/`) and are never uploaded to a central server [VISION.md:62-67]().
*   **Graceful Degradation**: Data fetching logic in `backend/astock.py` and `backend/gstock.py` is designed to handle missing dependencies (like `akshare` or `mootdx`) or network failures by providing fallback sources or clear "data missing" notifications rather than failing entirely [README.md:128-129](), [VISION.md:54-60]().

For a deeper dive into these principles, see **[Project Philosophy and Design Principles](#1.1)**.

---

### High-Level Architecture

The system consists of a Python FastAPI backend and a React frontend, bridging the gap between raw financial data sources and AI reasoning capabilities.

#### System Context Diagram
This diagram shows how the user interacts with the system and how the system interfaces with external data and AI providers.

```mermaid
graph TD
    User["User (Web Browser)"] -- "HTTP/WS" --> Frontend["Frontend (React 19)"]
    Frontend -- "REST / NDJSON" --> Backend["Backend (FastAPI)"]
    
    subgraph "Data Layer"
        Backend --> AStock["a-stock-data (Local Toolkit)"]
        Backend --> GStock["global-stock-data (Local Toolkit)"]
        Backend --> News["News Radar (108 RSS Sources)"]
    end
    
    subgraph "AI Orchestration"
        Backend --> AI_API["AI API (OpenAI/DeepSeek/etc.)"]
        Backend --> AI_CLI["Local AI CLI (Claude Code/Codex)"]
        Backend --> MCP["MCP Server (for external Agents)"]
    end

    AStock --> ExtData["Public Financial APIs (EastMoney, Tencent, etc.)"]
    GStock --> ExtData
```
**Sources:** [README.md:106-126](), [backend/app.py:1-20](), [backend/tools.py:1-15]()

---

### Key Components

#### 1. Backend Data Layer
The backend serves as a proxy and aggregator for multiple financial data sources. It is organized into domain-specific modules:
*   **`astock.py`**: Handles A-share quotes, valuations, and financial statements by wrapping the `a-stock-data` toolkit [backend/README.md:22-36]().
*   **`gstock.py`**: Provides global market indices and US/HK/KR stock data [README.md:92-97]().
*   **`market.py`**: Tracks market sentiment, breadth, and sector fund flows [README.md:65]().
*   **`newsradar.py`**: Aggregates 108 RSS feeds across 12 industry tracks [README.md:99-102]().

#### 2. AI Orchestration Layer
Vibe-Research provides three distinct ways to interact with AI:
*   **Chat (`chat.py`)**: A function-calling interface where the AI can autonomously call 23 different data tools to answer user queries [ROADMAP.md:8-18]().
*   **Debate (`debate.py`)**: A multi-agent workflow that generates a factual dossier and then pits a "Bull" agent against a "Bear" agent to find consensus and conflict points [README.md:68]().
*   **Reflection (`reflection.py`)**: An auditing tool that reviews AI-generated text to identify claims not supported by data [VISION.md:44-52]().

#### 3. Frontend Research Dashboard
The frontend is a Single Page Application (SPA) built with React 19 and Tailwind CSS, featuring a "Glass Warm Orange" theme [README.md:125](). Key views include:
*   **Daily Review**: A comprehensive snapshot of global markets and A-share sentiment [README.md:32-34]().
*   **Stock Data**: Deep-dive pages for individual tickers combining technical and fundamental data [README.md:42-44]().
*   **Research Notes**: A local repository for saving AI analyses and personal observations [README.md:73]().

---

### Data to Entity Mapping

The following diagram maps high-level research concepts to the specific code entities that implement them.

#### Research Concept to Code Entity Map
```mermaid
graph LR
    subgraph "Natural Language Space"
        R1["'How is the market today?'"]
        R2["'Compare Bull vs Bear for Ticker X'"]
        R3["'Audit this analysis'"]
        R4["'Check my portfolio'"]
    end

    subgraph "Code Entity Space"
        direction TB
        E1["backend/market.py: get_market_overview()"]
        E2["backend/debate.py: DebateOrchestrator"]
        E3["backend/reflection.py: reflect_on_text()"]
        E4["backend/portfolio.py: PortfolioManager"]
        T1["backend/tools.py: TOOLS (23 functions)"]
    end

    R1 --> E1
    R2 --> E2
    R3 --> E3
    R4 --> E4
    E2 --> T1
    E3 --> T1
```
**Sources:** [backend/market.py:1-10](), [backend/debate.py:1-50](), [backend/reflection.py:1-20](), [backend/tools.py:10-30]()

---

### Getting Started

To run the system locally, you need a Python 3.10+ environment for the backend and Node.js for the frontend.

1.  **Backend Setup**: Install requirements from `backend/requirements.txt` and start the FastAPI server on port 8900 [README.md:132-135]().
2.  **Frontend Setup**: Install npm packages and start the Vite development server on port 5899 [README.md:137-139]().
3.  **AI Configuration**: Configure your API keys or local CLI paths in the "Settings" page of the web interface [README.md:142-153]().

For detailed instructions, see **[Getting Started: Setup and Configuration](#1.2)**.

---
**Sources:** [README.md:1-153](), [VISION.md:1-71](), [ROADMAP.md:1-63](), [backend/README.md:1-88]()

---

# Page: Project Philosophy and Design Principles

# Project Philosophy and Design Principles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_en.md](README_en.md)
- [ROADMAP.md](ROADMAP.md)
- [VISION.md](VISION.md)
- [backend/README.md](backend/README.md)

</details>



The Vibe-Research project is built on the core tenet that investment decisions belong solely to the user. The system serves as a sophisticated data pipeline and analytical framework, bridging the gap between raw financial data and AI-driven synthesis without crossing the line into financial advice.

## 1. Objective Data Before Subjective Analysis

The system architecture prioritizes "ground truth" data retrieval before any AI processing occurs. In the `backend/chat.py` and `backend/debate.py` workflows, the system is designed to fetch objective facts from the `a-stock-data` and `global-stock-data` toolkits before the LLM generates a single token of analysis.

### Implementation: The Fact-First Pipeline
When a user initiates an analysis, the system follows a strict sequence:
1.  **Tool Execution**: The backend executes specific functions from `backend/tools.py` (e.g., `query_quote`, `query_valuation`) to gather current market data [backend/tools.py:12-18]().
2.  **Context Injection**: This data is injected into the prompt as an immutable context block.
3.  **Constraint Enforcement**: The `SYSTEM_PROMPT` explicitly forbids the AI from hallucinating data if a tool returns a missing value [backend/chat.py:22-45]().

### Diagram: Data-to-AI Flow
This diagram illustrates how the system bridges the **Code Entity Space** (data fetching functions) to the **Natural Language Space** (AI reasoning).

"Natural Language Space to Code Entity Space: Data Retrieval Flow"
```mermaid
graph TD
    subgraph "Natural Language Space (AI Reasoning)"
        UserQuery["User Query: 'Is AAPL overvalued?'"]
        AIReasoning["AI Reasoning & Synthesis"]
        FinalResponse["Structured Analysis Response"]
    end

    subgraph "Code Entity Space (Backend Logic)"
        ChatHandler["backend/chat.py: chat_completion()"]
        ToolRegistry["backend/tools.py: TOOLS list"]
        ExecTool["backend/tools.py: exec_tool()"]
        AStock["backend/astock.py"]
        GStock["backend/gstock.py"]
    end

    UserQuery --> ChatHandler
    ChatHandler --> ToolRegistry
    ToolRegistry --> ExecTool
    ExecTool --> AStock
    ExecTool --> GStock
    AStock -- "Raw JSON Data" --> ChatHandler
    GStock -- "Raw JSON Data" --> ChatHandler
    ChatHandler -- "Context-Enriched Prompt" --> AIReasoning
    AIReasoning --> FinalResponse
```
**Sources:** [backend/chat.py:100-150](), [backend/tools.py:530-560](), [README.md:108-126]()

---

## 2. Local-First Data Privacy

Vibe-Research treats user data (portfolios, watchlists, API keys) as sovereign information. The design ensures that no sensitive data is ever stored on a remote server controlled by the project maintainers.

### Implementation Details
*   **Storage Location**: All persistent user data is stored in the user's home directory under `~/.vibe-research/` [README.md:64-66]().
*   **Portfolio Management**: The `backend/portfolio.py` module handles local JSON files for holdings and trade history [backend/portfolio.py:20-40]().
*   **Stateless Backend**: The FastAPI backend does not maintain a database for user credentials. API keys for AI providers are passed from the frontend in each request header and are never persisted by the backend [backend/app.py:50-65]().

**Sources:** [README.md:142-160](), [VISION.md:62-67](), [backend/portfolio.py:1-15]()

---

## 3. No Buy/Sell Recommendations

The project maintains a strict boundary: **Frameworks and tools are public; conclusions are yours.** The code is intentionally designed to avoid generating price targets, "Buy/Sell" ratings, or specific timing signals.

### Guardrail Implementation
*   **System Prompts**: The `ANALYSIS_FRAMEWORK` in `backend/chat.py` forces the AI to organize findings into five dimensions (Valuation, Fund Flow, Financial Quality, Industry Cycle, and Catalysts/Risks) without providing a final "score" [backend/chat.py:47-65]().
*   **Multi-Agent Debate**: In `backend/debate.py`, the workflow concludes with a "Moderator" summarizing points of agreement and disagreement, rather than a definitive verdict [backend/debate.py:150-180]().
*   **Reflection Audit**: The `backend/reflection.py` module specifically looks for "unsupported claims" and "brain-fills" (hallucinations) to ensure the AI hasn't overstepped the data [backend/reflection.py:15-35]().

### Diagram: Multi-Agent Debate Logic
This diagram shows how the system orchestrates multiple agents to prevent a single biased conclusion.

"Natural Language Space to Code Entity Space: Multi-Agent Orchestration"
```mermaid
graph LR
    subgraph "Code Entity Space"
        Dossier["backend/debate.py: generate_dossier()"]
        BullAgent["backend/debate.py: bull_researcher"]
        BearAgent["backend/debate.py: bear_researcher"]
        Moderator["backend/debate.py: neutral_moderator"]
    end

    subgraph "Natural Language Space"
        Facts["13-Item Factual Dossier"]
        BullArg["Optimistic Thesis"]
        BearArg["Skeptical Antithesis"]
        Audit["Disagreement & Verification Checklist"]
    end

    Dossier --> Facts
    Facts --> BullAgent
    Facts --> BearAgent
    BullAgent --> BullArg
    BearAgent --> BearArg
    BullArg --> Moderator
    BearArg --> Moderator
    Moderator --> Audit
```
**Sources:** [backend/debate.py:10-50](), [VISION.md:28-43](), [README.md:68-68]()

---

## 4. Compliance-First Data Sourcing

Data is sourced from public endpoints with built-in respect for the source's infrastructure.

| Principle | Technical Implementation |
| :--- | :--- |
| **Throttling** | The `em_get` wrapper in `backend/astock.py` implements mandatory delays to prevent IP bans [backend/astock.py:45-60](). |
| **Graceful Degradation** | Using the `DependencyMissing` pattern, the system remains functional even if heavy libraries like `akshare` or `mootdx` are not installed [backend/app.py:80-95](). |
| **SSRF Protection** | The tool layer includes guards to prevent the AI from requesting arbitrary URLs through the data layer [backend/chat.py:180-195](). |

**Sources:** [README.md:84-91](), [backend/astock.py:1-30](), [ROADMAP.md:29-34]()

---

## 5. Public Framework, Private Conclusions

The system provides the "Vibe" (the environment and tools) but requires the user to provide the "Research" (the model and the final judgment).

### CLI Subscription Mode
A unique design choice in Vibe-Research is the support for **Local CLI AI** (e.g., Claude Code, DeepSeek CLI). This allows users to leverage their existing AI subscriptions via local terminal execution rather than paying for API tokens, further reinforcing the "Conclusion is yours" principle by keeping the entire inference loop on the user's machine [backend/cli_runtime.py:10-50]().

**Sources:** [README.md:146-155](), [backend/cli_runtime.py:60-85](), [VISION.md:68-71]()

---

# Page: Getting Started: Setup and Configuration

# Getting Started: Setup and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [a-stock-data/LICENSE](a-stock-data/LICENSE)
- [a-stock-data/assets/.gitkeep](a-stock-data/assets/.gitkeep)
- [a-stock-data/assets/bmc-sponsor.png](a-stock-data/assets/bmc-sponsor.png)
- [backend/.env.example](backend/.env.example)
- [backend/requirements-dev.txt](backend/requirements-dev.txt)
- [backend/requirements.txt](backend/requirements.txt)
- [frontend/package.json](frontend/package.json)

</details>



This guide provides step-by-step instructions for setting up the Vibe-Research system locally. The system is designed with a decoupled architecture consisting of a FastAPI backend and a React frontend, emphasizing local-first data privacy and modular dependency management.

## System Prerequisites

Before installation, ensure your environment meets the following requirements:
*   **Python 3.10+**: Required for the backend services.
*   **Node.js 18+**: Required for the frontend build system and development server.
*   **Package Managers**: `pip` (Python) and `npm` (Node.js).

## Backend Environment Setup

The backend is a FastAPI application that manages data retrieval from multiple financial sources and handles AI orchestration.

### 1. Installation
Navigate to the `backend` directory and create a virtual environment to isolate dependencies:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Optional Dependencies
Vibe-Research uses a "Graceful Degradation" pattern. While core market data works out of the box, advanced features like K-line analysis and consensus expectations require heavier libraries:
*   **Full Data Suite**: `pip install akshare mootdx pandas` [backend/requirements.txt:8-11]()
*   **Development/Testing**: `pip install -r requirements-dev.txt` [backend/requirements-dev.txt:1-6]()

### 3. Environment Configuration
Configuration is managed via environment variables. Create a `.env` file in the `backend/` directory based on the provided example [backend/.env.example:1-27]().

| Variable | Default | Description |
| :--- | :--- | :--- |
| `VR_ALLOW_ORIGINS` | `*` | CORS whitelist. For public deployment, set to your frontend domain [backend/.env.example:8](). |
| `VR_API_KEY` | `None` | If set, enables Bearer Token authentication for all `/api/*` routes [backend/.env.example:13](). |
| `VR_DATA_PROXY` | `0` | Set to `1` only if your network environment requires a system proxy for domestic (CN) data sources [backend/.env.example:23](). |
| `VR_DATA_DIR` | `~/.vibe-research/` | Directory for local storage of portfolios, notes, and reports. |

### Data Flow and Code Association (Backend)

The following diagram illustrates how the backend initialization maps to specific code entities.

**Backend Initialization Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Start Server"
        "Env Loading"
        "Auth Check"
    end

    subgraph "Code Entity Space"
        Server["uvicorn.run(app)"]
        Env["backend/.env.example"]
        Middleware["VR_API_KEY Logic"]
        
        "Start Server" --> Server
        "Env Loading" --> Env
        "Auth Check" --> Middleware
    end

    Server -->|Imports| App["backend/app.py"]
    App -->|Reads| Env
    App -->|Uses| Middleware
```
**Sources:** [backend/app.py](), [backend/.env.example:1-27]()

## Frontend Node.js Setup

The frontend is built with React 19 and Vite, utilizing Tailwind CSS for styling and Zustand for state management.

### 1. Installation
Navigate to the `frontend` directory and install the required Node modules:

```bash
cd frontend
npm install
```

### 2. Development Server
Start the Vite development server:

```bash
npm run dev
```
The application will typically be available at `http://localhost:5173`.

### 3. Key Dependencies
The frontend relies on several core libraries for its functionality:
*   **React 19**: UI Framework [frontend/package.json:15]().
*   **Lucide React**: Iconography [frontend/package.json:14]().
*   **ECharts**: Financial charting and market breadth visualization [frontend/package.json:13]().
*   **Tailwind Merge/Clsx**: Dynamic styling for the "Glass Warm Orange" theme [frontend/package.json:12,21]().

**Frontend Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "User Interface"
        "Routing"
        "State Store"
    end

    subgraph "Code Entity Space"
        UI["frontend/src/components/"]
        Router["frontend/src/router.tsx"]
        Store["zustand (package.json)"]

        "User Interface" --> UI
        "Routing" --> Router
        "State Store" --> Store
    end
```
**Sources:** [frontend/package.json:11-23](), [frontend/src/router.tsx]()

## Connecting an AI Provider

Vibe-Research does not store AI keys on the server by default. Instead, it offers two primary modes of connection configured via the frontend settings page.

### Mode 1: Direct API Connection
Users provide their own API keys for providers like OpenAI, Anthropic, or DeepSeek. These keys are stored in the browser's `localStorage` and sent to the backend only during active chat/analysis requests.

### Mode 2: CLI Subscription (Local-Only)
For users who prefer local execution or have existing CLI-based AI tools (e.g., Claude Code, Qwen-Agent), the system can spawn these tools as subprocesses.
*   **Mechanism**: The backend uses `subprocess` to communicate with local binaries [backend/cli_runtime.py]().
*   **Security**: This mode is strictly restricted to `localhost` to prevent remote command execution.

## Data Directory Structure

By default, the system creates a persistent storage directory at `~/.vibe-research/`. This directory is excluded from version control via `.gitignore` [/.gitignore:8-12]() to ensure user privacy.

| File/Folder | Purpose |
| :--- | :--- |
| `portfolio.json` | Stores holdings, cost basis, and transaction history. |
| `my-watchlist.json` | Stores tickers added to the user's primary watchlist. |
| `reports/` | Local storage for uploaded PDF/text research reports (25MB limit). |
| `.cache/` | Temporary storage for market data to reduce API pressure. |

**Sources:** [/.gitignore:1-38](), [backend/.env.example:1-27]()

---

# Page: Backend Architecture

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

# Page: FastAPI Application and API Endpoints

# FastAPI Application and API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/app.py](backend/app.py)
- [backend/astock.py](backend/astock.py)
- [backend/market.py](backend/market.py)
- [global-stock-data/.github/FUNDING.yml](global-stock-data/.github/FUNDING.yml)
- [global-stock-data/LICENSE](global-stock-data/LICENSE)

</details>



The Vibe-Research backend is a stateless FastAPI application that serves as a data orchestration layer between various financial data sources (A-shares, Global markets, News RSS) and the React frontend. It follows a local-first philosophy, storing user-specific data like portfolios and reports on the local filesystem while providing a unified REST API for market research and AI-powered analysis.

### Application Lifecycle and Middleware

The application is initialized in `backend/app.py` [backend/app.py:31-31](). It incorporates several critical middleware components and background tasks to ensure security and data freshness.

#### CORS and Security
The system implements a flexible CORS policy. By default, it allows all origins for local self-hosting, but can be restricted using the `VR_ALLOW_ORIGINS` environment variable [backend/app.py:38-44](). 

Access control is managed via an optional API Key middleware. If `VR_API_KEY` is set, the application enforces a `Bearer` token check for all routes under `/api/` (except `/api/health`) [backend/app.py:51-61]().

#### Background Scheduler
Upon startup, the application initiates a background scheduler that refreshes portfolio data every 1800 seconds (30 minutes) [backend/app.py:34-34](). This ensures that the local portfolio valuation remains relatively current even without active user interaction.

**Sources:** [backend/app.py:31-61](), [backend/app.py:34-34]()

---

### Data Flow and System Architecture

The following diagram illustrates how the FastAPI application routes requests to specialized data layers and AI orchestration modules.

**System Data Flow Architecture**
```mermaid
graph TD
    subgraph "Frontend_Space"
        UI["React SPA"]
    end

    subgraph "Code_Entity_Space"
        APP["app.py (FastAPI)"]
        AUTH["_require_api_key"]
        
        subgraph "Data_Layers"
            ASTOCK["astock.py (A-Share)"]
            GSTOCK["gstock.py (Global)"]
            MARKET["market.py (Sentiment)"]
            NEWS["newsradar.py (RSS)"]
        end
        
        subgraph "AI_Orchestration"
            CHAT["chat.py"]
            DEBATE["debate.py"]
            REFLECT["reflection.py"]
            CLI["cli_runtime.py"]
        end
        
        subgraph "Local_Storage"
            PF["portfolio.py"]
            MR["myreports.py"]
        end
    end

    UI -- "REST /api/*" --> AUTH
    AUTH --> APP
    APP --> ASTOCK
    APP --> GSTOCK
    APP --> MARKET
    APP --> NEWS
    APP --> CHAT
    APP --> DEBATE
    APP --> REFLECT
    APP --> PF
    APP --> MR
    CHAT -- "Subprocess" --> CLI
```
**Sources:** [backend/app.py:15-31](), [backend/app.py:51-61](), [backend/chat.py:1-20](), [backend/portfolio.py:1-10]()

---

### API Endpoints Reference

The API is organized into functional groups: Market Data, AI Services, Portfolio Management, and Research Reports.

#### 1. AI Analysis Endpoints (Streaming NDJSON)
These endpoints return a `StreamingResponse` using the NDJSON (Newline Delimited JSON) format [backend/app.py:122-122](), [backend/app.py:150-150]().

| Endpoint | Method | Purpose | Key Parameters |
| :--- | :--- | :--- | :--- |
| `/api/chat` | POST | General AI chat with tool access | `messages`, `context`, `llm` |
| `/api/debate` | POST | Bull vs. Bear multi-agent debate | `code`, `rounds`, `llm` |
| `/api/reflect` | POST | AI-driven audit of research text | `source`, `title`, `llm` |

#### 2. Market and Stock Data
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/market/overview` | GET | Sentiment, sectors, and global indices [backend/app.py:300-302]() |
| `/api/market/emotion` | GET | Short-term emotion (limit-up ladder, etc.) [backend/app.py:305-307]() |
| `/api/stock/quote` | GET | Real-time quote for A-shares/Global [backend/app.py:315-322]() |
| `/api/stock/financial` | GET | Financial statements and valuation [backend/app.py:339-346]() |

#### 3. Portfolio and Reports (Local CRUD)
| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/portfolio` | GET | Current holdings and real-time P&L [backend/app.py:192-199]() |
| `/api/portfolio/holding`| POST | Add/Merge holding (weighted avg cost) [backend/app.py:201-211]() |
| `/api/myreports` | GET | List locally stored PDF research reports [backend/app.py:225-227]() |
| `/api/myreports` | POST | Upload report (Base64) with auto-tagging [backend/app.py:230-234]() |

**Sources:** [backend/app.py:91-240](), [backend/app.py:300-350]()

---

### Caching Strategy

To minimize pressure on upstream data providers and improve performance, the application utilizes several caching tiers, primarily implemented in `backend/market.py`.

| Cache Name | TTL | Scope | Data Type |
| :--- | :--- | :--- | :--- |
| `_CACHE` (General) | 300s | Global | Market sentiment, sector flows [backend/market.py:17-18]() |
| `_PCT_CACHE` | - | Per-Request | Percentage change calculations |
| `_ANN_CACHE` | - | Per-Request | Annualized data points |

The `_cached` utility function in `market.py` ensures that if a data source fails, the empty result is not cached, allowing for immediate retry on the next request [backend/market.py:21-30]().

**Sources:** [backend/market.py:9-30](), [backend/market.py:169-187]()

---

### Graceful Degradation and Dependency Management

The backend is designed to be "partially functional" even if heavy dependencies like `akshare` or `mootdx` are missing.

1.  **`DependencyMissing` Pattern**: Defined in `astock.py` [backend/astock.py:35-36]().
2.  **Lazy Imports**: Functions requiring heavy libraries (e.g., `profit_forecast` using `akshare`) attempt to import them at runtime [backend/astock.py:188-194]().
3.  **Graceful Error Handling**: If a dependency is missing, the backend returns a structured error message, which the frontend uses to prompt the user to run `pip install` [backend/astock.py:9-10]().

**Sources:** [backend/astock.py:1-10](), [backend/astock.py:35-36](), [backend/astock.py:188-194]()

---

### AI Orchestration and CLI Runtime

The `/api/chat` endpoint acts as a router between two distinct AI execution modes:

1.  **API Mode**: Direct integration with OpenAI-compatible providers using function-calling [backend/app.py:95-95]().
2.  **Subscription (CLI) Mode**: Spawns local CLI processes (e.g., Claude Code, Qwen) via `cli_runtime.py` [backend/app.py:104-108]().

**AI Execution Flow**
```mermaid
sequenceDiagram
    participant FE as Frontend (ChatReq)
    participant APP as app.py
    participant CLI as cli_runtime.py
    participant PROC as Subprocess (Claude/Qwen)

    FE->>APP: POST /api/chat (llm.provider="cli-claude")
    APP->>CLI: detect_cli("claude")
    CLI-->>APP: True
    APP->>APP: run_chat_cli_stream()
    APP->>PROC: Popen(args, stdin=PIPE, stdout=PIPE)
    loop NDJSON Stream
        PROC->>APP: Stdout Chunk
        APP->>FE: {"type": "delta", "content": "..."}
    end
```
**Sources:** [backend/app.py:91-122](), [backend/cli_runtime.py:1-15]()

---

# Page: A-Share Data Layer (astock.py)

# A-Share Data Layer (astock.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a-stock-data/CHANGELOG.md](a-stock-data/CHANGELOG.md)
- [a-stock-data/SKILL.md](a-stock-data/SKILL.md)
- [backend/astock.py](backend/astock.py)
- [global-stock-data/CHANGELOG.md](global-stock-data/CHANGELOG.md)

</details>



The A-Share Data Layer provides a unified interface for retrieving Chinese market data, including real-time quotes, financial statements, research reports, and technical indicators. It is implemented in `backend/astock.py` and serves as a bridge between the FastAPI backend and the vendored `a-stock-data` toolkit logic.

## Core Architecture and Data Sourcing

The data layer follows a tiered dependency model to ensure maximum availability. High-priority endpoints use standard libraries to avoid external dependency failures, while specialized data uses lazy-loaded packages.

| Tier | Data Type | Source | Implementation Detail |
| :--- | :--- | :--- | :--- |
| **Layer 1** | Real-time Quotes | Tencent Finance | `urllib` standard library (no IP bans) |
| **Layer 2** | Research Reports | EastMoney | `requests` with `em_get` throttling |
| **Layer 3** | News & Forecasts | akshare | `DependencyMissing` pattern (Lazy import) |
| **Layer 4** | K-Lines & Financials | mootdx | TCP connection via `tdx_client` |

### Ticker Normalization
Market routing is handled by `get_prefix`, which maps 6-digit tickers to their respective exchange prefixes (`sh`, `sz`, `bj`). This is critical for Tencent API calls and resolving ambiguities like `000001` (SSE Index vs. Pingan Bank) [backend/astock.py:26-32]().

Sources: [backend/astock.py:1-10](), [backend/astock.py:26-32](), [a-stock-data/SKILL.md:60-120]()

## Implementation Details

### The `em_get` Throttle Pattern
To prevent IP blacklisting when accessing EastMoney endpoints, the system implements a unified throttling wrapper. This includes session reuse, random jitter between requests, and serial execution for sensitive endpoints like `eastmoney_reports` [backend/astock.py:128-150]().

### TCP Connection Management (`tdx_client`)
For high-performance data like K-lines and transaction details, the system uses `mootdx` to establish TCP connections to TongDaxin (TDX) servers. 
*   **Probing**: The `_probe()` function performs a TCP handshake.
*   **Validation**: `_validate()` ensures the server actually returns data (e.g., fetching a single bar for `000001`) to avoid "zombie" servers that accept connections but return empty bodies [a-stock-data/SKILL.md:21-22]().

### Graceful Degradation
The `DependencyMissing` class is a custom `RuntimeError` used to handle optional dependencies like `akshare` or `mootdx`. If these libraries are not installed, the backend catches this exception and provides the frontend with a clear instruction for the user to `pip install` the missing package [backend/astock.py:35-36](), [backend/astock.py:188-194]().

Sources: [backend/astock.py:35-36](), [backend/astock.py:128-150](), [a-stock-data/SKILL.md:21-23]()

## Data Flow: Quote Retrieval

The following diagram illustrates how a request for A-Share quotes flows from the logic layer through normalization to the external provider.

**A-Share Quote Retrieval Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Show me 600519 quotes'"]
    end

    subgraph "Code Entity Space (backend/astock.py)"
        TQ["tencent_quote(codes)"]
        GP["get_prefix(code)"]
        FG["_fetch_gtimg(prefixed_codes)"]
        PG["_parse_gtimg(data)"]
    end

    UserQuery --> TQ
    TQ --> GP
    GP -- "600519 -> sh" --> FG
    FG -- "GET https://qt.gtimg.cn/q=sh600519" --> External["Tencent API"]
    External -- "GBK String" --> PG
    PG -- "Dict{price, change, ...}" --> TQ
```
Sources: [backend/astock.py:43-94]()

## Data Mapping: `a-stock-data` Toolkit

The backend consumes logic defined in the `a-stock-data` toolkit. The following table maps system requirements to specific code entities in the toolkit.

| Requirement | Code Entity / Function | Data Source |
| :--- | :--- | :--- |
| **Real-time Index** | `index_quote()` | `qt.gtimg.cn` |
| **Valuation** | `tencent_quote()` (PE/PB/Mcap) | `qt.gtimg.cn` |
| **Financial Statements** | `mootdx` Finance / `sina` | TDX TCP / Sina HTTP |
| **Research Reports** | `eastmoney_reports()` | `reportapi.eastmoney.com` |
| **Industry Flow** | `board_fund_flow()` | EastMoney `push2` |

**System Entity Relationship Diagram**
```mermaid
graph LR
    subgraph "Toolkit (a-stock-data/SKILL.md)"
        EM["em_get (Throttler)"]
        TDX["tdx_client (TCP)"]
        GP_T["get_prefix (Router)"]
    end

    subgraph "Backend Layer (backend/astock.py)"
        API["FastAPI Endpoints"]
        DM["DependencyMissing (Guard)"]
        REP["eastmoney_reports"]
        KLINE["mootdx_kline"]
    end

    API --> DM
    DM --> REP
    DM --> KLINE
    REP --> EM
    KLINE --> TDX
    REP -.-> GP_T
```
Sources: [backend/astock.py:35-36](), [a-stock-data/SKILL.md:20-31](), [a-stock-data/SKILL.md:49-52]()

## Key Endpoints and Functions

### `tencent_quote(codes: list[str])`
Fetches real-time data for multiple stocks in a single HTTP request. It parses the Tencent `~` delimited format into a Python dictionary containing:
*   `price`, `last_close`, `open`
*   `change_amt`, `change_pct`
*   `turnover_pct`, `pe_ttm`, `pb`
*   `mcap_yi` (Total Market Cap in 100M CNY)
[backend/astock.py:91-94]()

### `eastmoney_reports(code: str)`
Retrieves individual stock research reports. It supports pagination and automatically constructs PDF download URLs using the `info_code` field [backend/astock.py:128-150]().

### `board_fund_flow(board_type, period)`
Provides sector-level capital flow data. It distinguishes between Industry, Concept, and Region sectors and provides flow data for Today, 5-day, and 10-day periods [a-stock-data/SKILL.md:16-18](), [a-stock-data/CHANGELOG.md:38-43]().

Sources: [backend/astock.py:50-88](), [backend/astock.py:180-181](), [a-stock-data/SKILL.md:79]()

---

# Page: Global Stock Data Layer (gstock.py)

# Global Stock Data Layer (gstock.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/gstock.py](backend/gstock.py)
- [frontend/src/lib/api.ts](frontend/src/lib/api.ts)
- [frontend/src/pages/DailyReview.tsx](frontend/src/pages/DailyReview.tsx)
- [frontend/src/pages/StockData.tsx](frontend/src/pages/StockData.tsx)
- [global-stock-data/README.md](global-stock-data/README.md)
- [global-stock-data/SKILL.md](global-stock-data/SKILL.md)

</details>



The Global Stock Data Layer provides a unified backend interface for retrieving international market data, specifically focusing on US (NASDAQ/NYSE), Hong Kong (HKEX), and South Korean (KRX) markets. It is designed as a compliant subset of the `global-stock-data` toolkit, integrated into the Vibe-Research backend to support "overnight global sentiment" analysis and individual stock deep-dives for non-A-share tickers.

## Purpose and Scope

The module `backend/gstock.py` [backend/gstock.py:1-14]() serves two primary roles:
1.  **Market Sentiment**: Providing real-time snapshots of major global indices (DJI, SPX, NDX, HSI, HSTECH) to assess the "overnight" impact on A-shares.
2.  **Cross-Market Research**: Enabling the `StockData.tsx` page to resolve and display quotes and financial metrics for global tickers using the same interface as A-shares.

### Implementation Strategy
*   **Host Latching**: Uses a fallback mechanism between `push2.eastmoney.com` and `push2delay.eastmoney.com` to ensure high availability [backend/gstock.py:9-10]().
*   **Data Sourcing**: Leverages EastMoney's `push2` for real-time quotes and `datacenter` for international financial statements, avoiding the need for external scrapers or proxies [backend/gstock.py:7-11]().
*   **Prefix Routing**: Implements a `secid` routing strategy to handle market-specific ID prefixes (e.g., `105` for NASDAQ, `116` for HK) [backend/gstock.py:33-35]().

---

## Data Flow and Routing

The system uses a "Resolve-then-Fetch" pattern. When a user enters a ticker (e.g., "AAPL" or "700"), the system first identifies the market and then routes the request to the appropriate data provider.

### System Entity Map: Natural Language to Code

The following diagram maps user-facing concepts to the internal code entities and data sources used in `gstock.py`.

**Global Data Routing Architecture**
```mermaid
graph TD
    User["User Input (Ticker/Name)"] -- "resolve_symbol()" --> Router["Routing Logic (gstock.py)"]
    
    subgraph "Code Entity Space"
        Router -- "MktNum 105/106" --> US["US Market (NASDAQ/NYSE)"]
        Router -- "MktNum 116" --> HK["HK Market (HKEX)"]
        Router -- "MktNum 177" --> KR["KR Market (KRX)"]
        
        US -- "_push2_stock_get()" --> EM_Push["EastMoney Push2 API"]
        HK -- "_push2_stock_get()" --> EM_Push
        
        US -- "_key_metrics()" --> EM_DC["EastMoney Datacenter"]
        HK -- "_key_metrics()" --> EM_DC
    end

    subgraph "External Data Sources"
        EM_Push -- "f43, f57, f58..." --> Live["Live Quotes"]
        EM_DC -- "RPT_USF10_FN_GMAININDICATOR" --> Fin["US Financials"]
        EM_DC -- "RPT_HKF10_FN_GMAININDICATOR" --> HKFin["HK Financials"]
    end

    style User stroke-width:2px
    style Router stroke-dasharray: 5 5
```
**Sources:** [backend/gstock.py:33-35](), [backend/gstock.py:128-143](), [backend/gstock.py:146-166]()

---

## Core Functionality

### 1. Global Index Tracking
The system tracks a hardcoded set of global indices defined in the `_INDICES` constant [backend/gstock.py:25-31](). These are used by the `DailyReview.tsx` frontend to show market context.

| Index Key | Name | secid | Region |
| :--- | :--- | :--- | :--- |
| `dji` | 道琼斯 (Dow Jones) | `100.DJIA` | 美股 |
| `spx` | 标普500 (S&P 500) | `100.SPX` | 美股 |
| `ndx` | 纳斯达克 (Nasdaq) | `100.NDX` | 美股 |
| `hsi` | 恒生指数 (HSI) | `100.HSI` | 港股 |
| `hstech` | 恒生科技 (HSTECH) | `124.HSTECH` | 港股 |

**Sources:** [backend/gstock.py:25-31](), [frontend/src/pages/DailyReview.tsx:159-166]()

### 2. Host-Latching Fallback Mechanism
To handle potential connection issues with EastMoney's real-time servers, `_push2_stock_get` implements a latching mechanism.

*   **Behavior**: It attempts to connect to `push2.eastmoney.com`. If it fails, it falls back to `push2delay.eastmoney.com` and updates the global `_gs_host` index so subsequent calls in the same process use the working host immediately [backend/gstock.py:40-53]().

**Host Latching Logic**
```mermaid
sequenceDiagram
    participant App as gstock.py
    participant P2 as push2.eastmoney.com
    participant P2D as push2delay.eastmoney.com

    App->>P2: GET /api/qt/stock/get (Timeout 10s)
    alt Success
        P2-->>App: JSON Data
    else Timeout/Failure
        App->>P2D: GET /api/qt/stock/get
        P2D-->>App: JSON Data
        Note over App: Update _gs_host[0] = 1 (Latch to Delay)
    end
```
**Sources:** [backend/gstock.py:21-22](), [backend/gstock.py:40-53]()

### 3. Symbol Resolution and Normalization
The `resolve_symbol` function handles various ticker formats:
*   **HK Stocks**: Automatically pads short numeric codes (e.g., `700` → `00700`) to match EastMoney's 5-digit format [backend/gstock.py:141-142]().
*   **KR Stocks**: Supports Korean stocks via suffixes like `.KS` (KOSPI) or `.KQ` (KOSDAQ), mapping them to `MktNum 177` [backend/gstock.py:136-140]().
*   **Search Optimization**: Uses `searchapi.eastmoney.com` with a preference for exact code matches to filter out derivatives like warrants or leveraged ETFs [backend/gstock.py:96-125]().

---

## Data Structures and Transformation

### Quote Field Mapping
Raw data from `push2` uses EastMoney's "f-field" notation. `gstock.py` normalizes these into a clean dictionary.

| Field | Description | Internal Key | Transformation |
| :--- | :--- | :--- | :--- |
| `f43` | Current Price | `price` | `v / 10^f59` [backend/gstock.py:56-64]() |
| `f170` | Change Pct | `change_pct` | `v / 100` [backend/gstock.py:76]() |
| `f116` | Market Cap | `mcap` | Raw Value [backend/gstock.py:75]() |
| `f57` | Ticker Code | `code` | String [backend/gstock.py:70]() |

**Sources:** [backend/gstock.py:37](), [backend/gstock.py:67-77]()

### Financial Metrics (`_key_metrics`)
For US and HK stocks, the system fetches the latest `GMAININDICATOR` report from the EastMoney Datacenter.
*   **US Market**: Fetches from `RPT_USF10_FN_GMAININDICATOR` [backend/gstock.py:149]().
*   **HK Market**: Fetches from `RPT_HKF10_FN_GMAININDICATOR` [backend/gstock.py:148]().
*   **Exclusion**: South Korean (KR) stocks currently do not have financial data support in this layer [backend/gstock.py:181]().

---

## Frontend Integration

The `StockData.tsx` page uses a regex check to determine if a ticker is an A-share (6 digits) or a global stock.

1.  **Regex Check**: `!/^\d{6}$/.test(c)` [frontend/src/pages/StockData.tsx:114]().
2.  **API Call**: Calls `api.globalStock(c)` which maps to the backend's `us_hk_stock` function [frontend/src/pages/StockData.tsx:116]().
3.  **UI Rendering**: Displays currency labels dynamically (USD/HKD/KRW) based on the resolved market [frontend/src/pages/StockData.tsx:30-33]().

**Sources:** [frontend/src/pages/StockData.tsx:113-124](), [frontend/src/lib/api.ts:228-231]()

---

# Page: Market Overview and News Radar

# Market Overview and News Radar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/market.py](backend/market.py)
- [backend/news_sources.json](backend/news_sources.json)
- [backend/newsradar.py](backend/newsradar.py)
- [global-stock-data/.github/FUNDING.yml](global-stock-data/.github/FUNDING.yml)
- [global-stock-data/LICENSE](global-stock-data/LICENSE)

</details>



The Market Overview and News Radar subsystems provide the high-level macro context for the Vibe-Research platform. While other modules focus on specific tickers, these modules aggregate market-wide sentiment, sector fund flows, and industry-specific news across 12 distinct tracks. They are designed with a "shared-cache-first" philosophy to minimize external API pressure and ensure compliance by filtering out speculative or prohibited content.

## Market Overview (market.py)

The `backend/market.py` module serves as the data layer for market sentiment and sector performance. It aggregates data from `astock.py` and `gstock.py` to create a comprehensive snapshot of the trading environment.

### Caching Strategy
To reduce data source pressure and ensure high performance, the module implements a global TTL (Time-To-Live) cache [backend/market.py:17-18]().
*   **TTL**: 300 seconds (5 minutes).
*   **Shared State**: All users share a single `_CACHE` dictionary [backend/market.py:17]().
*   **Validation**: The `_cached` helper function ensures that empty results from failed upstream fetches are not cached, forcing a retry on the next request [backend/market.py:21-30]().

### Key Indicators and Sentiment
The system calculates market breadth and speculation intensity using objective data:
*   **Market Breadth**: Categorized into "Ice Point" (冰点), "Weak", "Neutral", "Strong", or "General Rise" based on the ratio of advancing to declining stocks [backend/market.py:52-61]().
*   **Speculation Intensity**: Derived from the count of "real" limit-up (涨停) stocks, ranging from "Ice Point" to "Ecstatic" (亢奋) [backend/market.py:62-62]().
*   **Short-term Emotion**: Aggregates data from EastMoney's "four pools" (Limit-up, Broken-limit, Limit-down, and Yesterday's Limit-up) to calculate seal rates and promotion rates [backend/market.py:103-166]().

### Data Flow: Market Overview
The following diagram illustrates how raw data from toolkits is transformed into the Market Overview state.

**Market Data Transformation Flow**
```mermaid
graph TD
    subgraph "Data Sources"
        AK["akshare (via astock)"]
        EM["EastMoney push2 (via astock)"]
        GS["gstock (Global Indices)"]
    end

    subgraph "backend/market.py"
        SNT["_sentiment()"]
        SEC["_sectors()"]
        EMO["_emotion()"]
        CACHE["_CACHE (TTL 5m)"]
    end

    AK --> SNT
    AK --> SEC
    EM --> EMO
    GS --> GS_FETCH["get_global_indices()"]

    SNT --> OV["get_overview()"]
    SEC --> OV
    OV --> CACHE
    EMO --> SE["get_short_term_emotion()"]
    SE --> CACHE
    GS_FETCH --> CACHE

    CACHE --> API["/api/market/overview"]
```
Sources: `[backend/market.py:40-100]()`, `[backend/market.py:103-171]()`, `[backend/market.py:184-187]()`

---

## News Radar (newsradar.py)

The News Radar tracks 108 RSS sources across 12 industry sectors. It is designed for high-concurrency fetching and strict compliance filtering.

### Configuration (news_sources.json)
The radar is driven by `backend/news_sources.json`, which defines:
*   **Industries**: 12 tracks including AI, Semiconductors, Robotics, Auto, Energy, Bio, Space, Security, Tech, Consumer, Macro, and Science [backend/news_sources.json:8-69]().
*   **Sources**: 108 curated RSS feeds (e.g., OpenAI, Google Research, SemiAnalysis, Electrek) [backend/news_sources.json:70-325]().
*   **Fetch Parameters**: Defaulting to 6 items per source, a 15-second timeout, and a 7-day lookback window [backend/news_sources.json:3-7]().

### Implementation Details
*   **Parallel Execution**: Uses a `ThreadPoolExecutor` with `max_workers=40` to fetch RSS feeds concurrently [backend/newsradar.py:120-121]().
*   **Compliance Filtering**: Every item is checked against a `redline` keyword list (e.g., gambling, crypto, porn) before being included [backend/newsradar.py:84-86]().
*   **Atomic Cache Writes**: Data is first written to a `.tmp` file and then moved to `radar.json` using `os.replace` to prevent cache corruption during concurrent refreshes [backend/newsradar.py:139-142]().

### News Radar Logic Mapping
This diagram maps the logical news processing steps to the specific code entities in `newsradar.py`.

**News Radar Entity Mapping**
```mermaid
graph LR
    subgraph "Configuration Space"
        JSON["news_sources.json"]
    end

    subgraph "Code Entity Space (newsradar.py)"
        FR["fetch_radar()"]
        FS["_fetch_source()"]
        PD["_parse_dt()"]
        SH["_strip_html()"]
        TPE["ThreadPoolExecutor"]
    end

    subgraph "Storage Space"
        C_FILE[".cache/radar.json"]
    end

    JSON -- "defines industries/sources" --> FR
    FR -- "spawns" --> TPE
    TPE -- "executes" --> FS
    FS -- "cleans text" --> SH
    FS -- "normalizes time" --> PD
    FS -- "redline filter" --> FS
    FR -- "atomic write" --> C_FILE
```
Sources: `[backend/newsradar.py:12-24]()`, `[backend/newsradar.py:56-98]()`, `[backend/newsradar.py:101-143]()`

---

## Data Structures

### Market Sentiment Object
The `_sentiment()` function returns a dictionary representing the "temperature" of the A-share market.

| Key | Type | Description |
| :--- | :--- | :--- |
| `up` / `down` / `flat` | `int` | Count of advancing, declining, and unchanged stocks [backend/market.py:64](). |
| `zt_real` / `dt_real` | `int` | "Real" limit-up and limit-down counts (excluding ST/new listings) [backend/market.py:65](). |
| `breadth` | `str` | Qualitative indicator: "Ice Point" to "General Rise" [backend/market.py:67](). |
| `speculation` | `str` | Qualitative indicator: "Ice Point" to "Ecstatic" [backend/market.py:67](). |

### Short-term Emotion (Lianban Ladder)
The `_emotion()` function calculates the "ladder" of consecutive limit-up stocks, a key indicator for momentum traders.

| Field | Description |
| :--- | :--- |
| `max_boards` | The highest number of consecutive limit-ups currently in the market [backend/market.py:158](). |
| `ladder` | A list of `{"boards": int, "count": int, "plus": bool}` representing the tiers [backend/market.py:129](). |
| `seal_rate` | Ratio of successful limit-ups to attempted limit-ups (zt / (zt + zb)) [backend/market.py:148](). |
| `promotion_rate` | Ratio of yesterday's limit-ups that stayed at limit-up today [backend/market.py:151](). |

### News Radar Item
Individual news items are normalized from various RSS formats (RSS 2.0, Atom) into a standard dictionary.

| Field | Source | Processing |
| :--- | :--- | :--- |
| `title` | `<title>` | Stripped of whitespace [backend/newsradar.py:74-75](). |
| `summary` | `<description>` | HTML removed, truncated to 160 chars [backend/newsradar.py:80-81](). |
| `time` | `<pubDate>` | Normalized to Beijing Time (`%m-%d %H:%M`) [backend/newsradar.py:91](). |
| `ts` | `<pubDate>` | Unix timestamp for sorting [backend/newsradar.py:92](). |

Sources: `[backend/market.py:40-69]()`, `[backend/market.py:103-166]()`, `[backend/newsradar.py:70-95]()`

---

# Page: Portfolio and Research Reports Management

# Portfolio and Research Reports Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conftest.py](backend/conftest.py)
- [backend/myreports.py](backend/myreports.py)
- [backend/portfolio.py](backend/portfolio.py)
- [frontend/src/pages/Portfolio.tsx](frontend/src/pages/Portfolio.tsx)

</details>



This section covers the management of user-specific data, including investment holdings and research documents. Following the project's core philosophy of data privacy, all information is stored locally on the user's machine and is never uploaded to external servers or included in the version control repository.

## Portfolio Management (`portfolio.py`)

The portfolio system allows users to track their holdings, calculate real-time Profit and Loss (P&L), and record closed positions. It operates as a local data layer that overlays real-time market quotes from `astock.py` onto user-defined quantities and costs [backend/portfolio.py:1-10]().

### Data Storage and Migration
Holdings are stored in a JSON file named `portfolio.json`. 
- **Storage Location**: The system defaults to `~/.vibe-research/portfolio.json`. This path can be overridden by setting the `VR_DATA_DIR` environment variable [backend/portfolio.py:27-28]().
- **Legacy Migration**: For versions $\le$ v0.1.1, data was stored within the project's `.cache` directory. The `_migrate_legacy` function automatically moves these files to the new user directory during startup using an atomic `os.replace` to prevent data corruption [backend/portfolio.py:33-46]().
- **Concurrency Control**: A `threading.Lock` (`_LOCK`) is used to synchronize read-modify-write operations, preventing race conditions during concurrent updates [backend/portfolio.py:30]().

### Key Logic and Calculations
- **Weighted-Average Cost**: When adding shares to an existing holding via `add_holding`, the system calculates a new weighted average cost, rounding to 4 decimal places to maintain precision for ETFs and funds [backend/portfolio.py:70-85]().
- **Real-time Valuation**: The `get_portfolio` function retrieves the latest prices using `astock.tencent_quote` and calculates market value, floating P&L, and P&L percentages for each row and the total portfolio [backend/portfolio.py:124-162]().
- **Background Refresh**: A daemon thread, initialized by `start_scheduler`, updates the `last_refresh` timestamp every 30 minutes (1800 seconds) [backend/portfolio.py:173-183]().

### Portfolio Data Flow
The following diagram illustrates how user input and market data converge in the portfolio logic.

**Portfolio Entity and Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Input (Code, Shares, Cost)"]
        Display["Portfolio UI (P&L, Totals)"]
    end

    subgraph "Code Entity Space (backend/portfolio.py)"
        AddFn["add_holding()"]
        GetFn["get_portfolio()"]
        LoadFn["_load()"]
        SaveFn["_save()"]
        JSON[("portfolio.json")]
        Lock["_LOCK (threading.Lock)"]
    end

    subgraph "External Data"
        AStock["astock.tencent_quote()"]
    end

    User --> AddFn
    AddFn --> Lock
    Lock --> LoadFn
    LoadFn --> JSON
    AddFn --> SaveFn
    SaveFn --> JSON
    
    GetFn --> LoadFn
    GetFn --> AStock
    AStock --> GetFn
    GetFn --> Display
```
Sources: [backend/portfolio.py:30-162](), [frontend/src/pages/Portfolio.tsx:50-96]()

---

## Research Reports Management (`myreports.py`)

The `myreports` module provides a localized document management system for research files. It supports uploading, indexing, and industry-based auto-tagging.

### Upload and Storage Constraints
- **Base64 Transmission**: Files are transmitted via base64-encoded JSON to avoid additional multipart dependencies, fitting the "instant install" design goal [backend/myreports.py:3-5]().
- **File Restrictions**: A whitelist `ALLOWED_EXT` restricts uploads to safe document types (PDF, Word, Markdown, etc.) and common images [backend/myreports.py:53-57]().
- **Size Limit**: A hard limit of 25MB (`MAX_BYTES`) is enforced per file [backend/myreports.py:51]().
- **Atomic Writes**: Metadata is stored in `index.json`. The `_save_index` function uses a temporary file and `os.replace` to ensure atomic updates, preventing index corruption during crashes [backend/myreports.py:91-95]().

### Industry Auto-Tagging
The system performs "best-effort" industry classification using the `classify` function. It matches filenames against a static list of keywords (`_INDUSTRY_KEYWORDS`) covering sectors like AI Power, Semiconductors, and New Energy [backend/myreports.py:60-70](), [backend/myreports.py:98-104]().

### Reports Management Flow
This diagram bridges the frontend upload action to the backend storage implementation.

**Research Reports Management Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI_Upload["User Uploads PDF/Doc"]
        UI_List["User Views Report List"]
    end

    subgraph "Code Entity Space (backend/myreports.py)"
        SaveFn["save_report(name, content_b64)"]
        ClassifyFn["classify(filename)"]
        IndexFn["_save_index()"]
        SanitizeFn["_sanitize_name()"]
        ListFn["list_reports()"]
        Dir["REPORTS_DIR (~/.vibe-research/myreports/)"]
    end

    UI_Upload --> SaveFn
    SaveFn --> SanitizeFn
    SaveFn --> ClassifyFn
    SaveFn --> IndexFn
    SaveFn --> Dir
    
    ListFn --> UI_List
    Dir --> ListFn
```
Sources: [backend/myreports.py:27-30](), [backend/myreports.py:98-156]()

---

## Implementation Details

### Summary of Key Functions

| Module | Function | Description |
| :--- | :--- | :--- |
| `portfolio.py` | `add_holding` | Adds or merges holdings using weighted-average cost [backend/portfolio.py:70](). |
| `portfolio.py` | `close_position` | Records a trade exit and calculates realized P&L [backend/portfolio.py:95](). |
| `portfolio.py` | `get_portfolio` | Aggregates local holdings with live `astock` quotes [backend/portfolio.py:124](). |
| `myreports.py` | `save_report` | Decodes base64, saves to disk, and updates index [backend/myreports.py:118](). |
| `myreports.py` | `classify` | Assigns industry tags based on filename keywords [backend/myreports.py:98](). |
| `myreports.py` | `delete_report` | Removes physical file and corresponding index entry [backend/myreports.py:168](). |

### Security and Isolation
During testing, the `backend/conftest.py` file ensures that user data is protected by redirecting `VR_DATA_DIR` and `VR_REPORTS_DIR` to a temporary directory (`tempfile.mkdtemp`). This prevents test suites from modifying the user's actual `~/.vibe-research/` data [backend/conftest.py:8-14]().

Sources: [backend/portfolio.py:1-183](), [backend/myreports.py:1-182](), [backend/conftest.py:1-21](), [frontend/src/pages/Portfolio.tsx:1-160]()

---

# Page: AI Orchestration Layer

# AI Orchestration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/chat.py](backend/chat.py)
- [backend/tools.py](backend/tools.py)

</details>



The **AI Orchestration Layer** serves as the intelligence engine of Vibe-Research, bridging the gap between raw financial data and structured investment insights. It provides a unified interface for the frontend to interact with various Large Language Models (LLMs) while ensuring that all AI responses are grounded in objective data retrieved from the system's specialized toolkits.

The layer is designed with a "Data First, Analysis Second" philosophy: the system retrieves objective facts (quotes, financials, news) through a shared tool layer before passing them to the AI for interpretation [backend/chat.py:5-8]().

## System Architecture

The orchestration layer operates across two primary access modes and three specialized workflows, all powered by a centralized registry of 23 data tools.

### Core Components

*   **Shared Tool Layer (`tools.py`)**: A centralized registry of function-calling definitions and handlers. It wraps backend data functions into schemas compatible with OpenAI, MCP, and internal agents [backend/tools.py:11-12]().
*   **Execution Runtime**: Handles the logic for `API Mode` (streaming OpenAI-compatible calls with function-calling loops) and `Subscription Mode` (local CLI execution via subprocess) [backend/chat.py:1-8](), [backend/cli_runtime.py:1-10]().
*   **Safety & Compliance**: Implements a strict `SYSTEM_PROMPT` that forbids financial advice and an SSRF guard to prevent AI models from accessing internal network metadata [backend/chat.py:52-74](), [backend/chat.py:77-82]().

### Data-to-Code Mapping

The following diagram illustrates how natural language requests are transformed into specific code executions within the orchestration layer.

**Workflow: From User Prompt to Data Tool**
```mermaid
graph TD
    User["User Query (e.g., 'Analyze 600519')"] --> Router{"AI Router"}
    
    subgraph "Orchestration Layer"
        Router -->|API Mode| Chat["chat.run_chat()"]
        Router -->|CLI Mode| CLI["cli_runtime.run_cli()"]
        
        Chat -->|Function Call| Tools["tools.exec_tool()"]
        Tools -->|Registry Look-up| Handlers["_HANDLERS Registry"]
        
        Handlers -->|A-Share Data| A["astock.py"]
        Handlers -->|Global Data| G["gstock.py"]
        Handlers -->|Market Logic| M["market.py"]
    end
    
    A --> DB1[("EastMoney / TDX")]
    G --> DB2[("Yahoo / SEC")]
```
**Sources:** [backend/chat.py:139-156](), [backend/tools.py:1-12](), [backend/cli_runtime.py:188-190]()

## Integration Modes

Vibe-Research supports two distinct ways to connect AI models, catering to both API-heavy users and those preferring local subscription-based CLIs.

| Mode | Implementation | Description |
| :--- | :--- | :--- |
| **API Mode** | `chat.run_chat` | Connects to any OpenAI-compatible endpoint. Supports autonomous tool usage via a multi-round function-calling loop (up to `MAX_ROUNDS=6`) [backend/chat.py:30](). |
| **Subscription Mode** | `cli_runtime.py` | Spawns local processes for `claude`, `codex`, `qwen`, or `deepseek` CLIs. Uses local auth/quotas and is non-streaming [backend/cli_runtime.py:13-25](). |
| **MCP Server** | `mcp_server.py` | Exposes the tool layer via the Model Context Protocol (JSON-RPC 2.0), allowing external agents like *Claude Code* to use Vibe-Research data [backend/mcp_server.py:1-15](). |

For details, see **[CLI Subscription Runtime](#3.4)** and **[MCP Server (Model Context Protocol)](#3.5)**.

## AI-Powered Workflows

The system organizes AI interactions into three high-level workflows, each utilizing the `ANALYSIS_FRAMEWORK` to ensure professional, multi-dimensional output [backend/chat.py:33-49]().

### 1. Chat Interface & Tools
The standard chat interface uses `tools.py` to fetch real-time data. It follows a strict prompt that forces the AI to use at least 2-5 tools before answering, focusing on valuation, capital flows, and risk factors [backend/chat.py:52-64]().
*   **Key File**: `backend/chat.py`
*   **Details**: See **[AI Tool Layer and Chat Interface](#3.1)**.

### 2. Multi-Agent Debate (多空辩论)
A complex pipeline that simulates a financial debate. It first generates a `Fact Dossier` (13 data points), then prompts separate `Bull` and `Bear` agents to argue based on that data, finally summarized by a `Moderator` [backend/debate.py:15-30]().
*   **Key File**: `backend/debate.py`
*   **Details**: See **[Multi-Agent Debate (多空辩论)](#3.2)**.

### 3. Reflection Audit (反思审计)
A meta-analysis tool that audits previous AI outputs. It uses the `REFLECT_PROMPT` to identify unsupported claims, data misuse, and the "weakest link" in the AI's reasoning [backend/reflection.py:10-25]().
*   **Key File**: `backend/reflection.py`
*   **Details**: See **[Reflection Audit (反思审计)](#3.3)**.

## Orchestration Logic

**Agent Reasoning Loop (API Mode)**
```mermaid
sequenceDiagram
    participant U as Frontend (Chat.tsx)
    participant C as backend/chat.py
    participant T as backend/tools.py
    participant D as Data Layers (astock/gstock)

    U->>C: POST /api/chat (User Prompt)
    loop MAX_ROUNDS (6)
        C->>C: Call LLM with tools definition
        Note over C: LLM decides to call 'query_valuation'
        C->>T: exec_tool("query_valuation", {code: "600519"})
        T->>D: astock.query_valuation("600519")
        D-->>T: Return JSON Data
        T-->>C: Return truncated/cleaned result
        C->>C: Append result to Messages
    end
    C-->>U: Final Answer (NDJSON Stream)
```
**Sources:** [backend/chat.py:150-175](), [backend/tools.py:114-115](), [backend/app.py:240-255]()

## Analysis Framework
All workflows are governed by the `ANALYSIS_FRAMEWORK`, which mandates that individual stock analysis must cover five dimensions [backend/chat.py:37-42]():
1.  **Valuation**: PE/PB/PS absolute levels and historical percentiles.
2.  **Capital Flows**: Main force direction, margin trading, and shareholder count.
3.  **Financial Quality**: Revenue growth, cash flow, and debt ratios.
4.  **Industry Sentiment**: Sector strength and concept rankings.
5.  **Catalysts & Risks**: Announcements, lock-up releases, and news sentiment.

**Sources:**
- `backend/chat.py`: [1-175]()
- `backend/tools.py`: [1-109]()
- `backend/debate.py`: [15-30]()
- `backend/reflection.py`: [10-25]()
- `backend/cli_runtime.py`: [1-25]()
- `backend/mcp_server.py`: [1-15]()

---

# Page: AI Tool Layer and Chat Interface

# AI Tool Layer and Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/chat.py](backend/chat.py)
- [backend/tools.py](backend/tools.py)
- [frontend/src/lib/llm.ts](frontend/src/lib/llm.ts)
- [frontend/src/lib/ndjson.ts](frontend/src/lib/ndjson.ts)

</details>



The AI Orchestration Layer in Vibe-Research acts as the bridge between raw financial data sources and the Large Language Model (LLM). It is divided into two primary concerns: the **Tool Layer**, which abstracts 23 distinct data retrieval functions into a unified schema, and the **Chat Interface**, which manages the iterative reasoning loop (Function Calling) and enforces compliance through a structured analysis framework.

## 1. AI Tool Layer (backend/tools.py)

The tool layer provides a standardized interface for AI models to access the A-Share and Global market data layers. It is shared across the Chat, Debate, and MCP (Model Context Protocol) subsystems [backend/tools.py:11-12]().

### 1.1 Design Principles
*   **Objective Data Only**: Tools are strictly restricted to returning public facts (quotes, financials, announcements). They do not include ratings, price targets, or buy/sell recommendations [backend/tools.py:4-5]().
*   **Token Optimization**: Raw data is trimmed and summarized via `_pick` to ensure high information density and prevent context window overflow [backend/tools.py:6-8]().
*   **Graceful Degradation**: Exceptions within tool execution are caught and returned as `{"error": ...}` payloads, allowing the LLM to attempt alternative strategies rather than crashing the session [backend/tools.py:9-10]().

### 1.2 Tool Categories and Registry
The system defines 23 tools in the `TOOLS` list [backend/tools.py:45-109](). These are mapped to internal implementation functions in the `_HANDLERS` registry [backend/tools.py:216-242]().

| Category | Key Tools | Implementation Source |
| :--- | :--- | :--- |
| **Market/Quotes** | `query_quote`, `query_valuation`, `query_kline` | `astock.py`, `gstock.py` |
| **Fundamentals** | `query_financials`, `query_company_info`, `query_reports` | `astock.py` |
| **Capital Flow** | `query_fund_flow`, `query_margin`, `query_holders` | `astock.py` |
| **Risk/Events** | `query_announcements`, `query_lockup`, `query_investor_qa` | `astock.py` |
| **Macro/Global** | `query_market`, `query_news_radar`, `query_global_stock` | `market.py`, `newsradar.py` |

### 1.3 Execution Logic: `exec_tool`
The `exec_tool(name, args)` function serves as the central dispatcher. It validates the tool name against `_HANDLERS`, executes the logic within a try-except block, and applies `_pick` to limit the result size [backend/tools.py:245-260]().

**Sources:** [backend/tools.py:1-260](), [backend/chat.py:25-28]()

## 2. Chat Interface (backend/chat.py)

The chat interface manages the conversation lifecycle, implementing an OpenAI-compatible function-calling loop.

### 2.1 The Analysis Framework
To ensure professional-grade output even from smaller models, the `ANALYSIS_FRAMEWORK` is injected into the `SYSTEM_PROMPT`. It forces the AI to organize responses into five dimensions:
1.  **Valuation**: Historical percentiles and peer comparisons [backend/chat.py:38]().
2.  **Capital Flow**: Main force direction and shareholder concentration [backend/chat.py:39]().
3.  **Financial Quality**: Growth rates, cash flow, and margins [backend/chat.py:40]().
4.  **Industry Sentiment**: Sector strength and relative ranking [backend/chat.py:41]().
5.  **Catalysts & Risks**: Announcements and lock-up expirations [backend/chat.py:42]().

### 2.2 Function Calling Loop (`run_chat`)
The system supports up to `MAX_ROUNDS = 6` to prevent infinite loops [backend/chat.py:30]().

**Data Flow: Natural Language to Tool Execution**

```mermaid
graph TD
    subgraph "Natural Language Space (Frontend)"
        UserMsg["User Message (ChatMsg)"]
        LLMConfig["LlmConfig (Provider/Model/Key)"]
    end

    subgraph "Orchestration Layer (backend/chat.py)"
        RC["run_chat()"]
        SP["SYSTEM_PROMPT"]
        CallLLM["_call_llm()"]
        Loop{"Round < MAX_ROUNDS?"}
    end

    subgraph "Code Entity Space (backend/tools.py)"
        ET["exec_tool()"]
        Handlers["_HANDLERS Registry"]
        DataLayer["astock.py / gstock.py"]
    end

    UserMsg --> RC
    RC --> SP
    SP --> CallLLM
    CallLLM -- "tool_calls" --> Loop
    Loop -- "Yes" --> ET
    ET --> Handlers
    Handlers --> DataLayer
    DataLayer -- "Raw Data" --> ET
    ET -- "JSON Result (trimmed)" --> CallLLM
    Loop -- "No / Final Answer" --> RC
    RC -- "NDJSON Stream" --> UserMsg
```

### 2.3 Security: SSRF Guard
Because users can provide custom `baseURL` endpoints, the system implements a strict Server-Side Request Forgery (SSRF) guard [backend/chat.py:77-78]().
*   **Metadata Blocking**: Blocks `169.254.0.0/16` (Cloud metadata) [backend/chat.py:79]().
*   **Private Network Blocking**: In `_PUBLIC_MODE`, it blocks internal ranges (e.g., `10.0.0.0/8`, `127.0.0.1`) [backend/chat.py:80-81]().
*   **DNS Rebinding Protection**: Resolves hostnames via `socket.getaddrinfo` to verify the underlying IP before making the request [backend/chat.py:108-115]().

**Sources:** [backend/chat.py:30-116](), [backend/chat.py:139-175]()

## 3. Streaming and NDJSON (frontend/src/lib/llm.ts)

The frontend consumes the chat results using **Newline Delimited JSON (NDJSON)**. This allows the UI to display tool execution "traces" and incremental text deltas simultaneously.

### 3.1 Event Types
The `chatStream` function processes four event types from the backend [frontend/src/lib/llm.ts:107-110]():
*   `delta`: Incremental text for the assistant's response.
*   `tool`: Notification that a specific tool is being called (used for UI status indicators).
*   `done`: Final metadata including the full tool trace and round count.
*   `error`: Stream-level error messages.

### 3.2 Frontend Data Flow

```mermaid
sequenceDiagram
    participant UI as "Chat.tsx"
    participant LLM as "lib/llm.ts (chatStream)"
    participant BE as "backend/app.py (/api/chat)"
    participant Tool as "backend/tools.py (exec_tool)"

    UI->>LLM: call chatStream(messages, context)
    LLM->>BE: POST /api/chat
    loop Function Calling
        BE->>Tool: Invoke Handler
        Tool-->>BE: Return Data
        BE-->>LLM: NDJSON {type: 'tool', tool: 'query_quote'}
    end
    BE-->>LLM: NDJSON {type: 'delta', text: '...'}
    BE-->>LLM: NDJSON {type: 'done', trace: [...]}
    LLM->>UI: Update State (content + trace)
```

**Sources:** [frontend/src/lib/llm.ts:58-115](), [frontend/src/lib/ndjson.ts:1-58](), [backend/chat.py:192-230]()

---

# Page: Multi-Agent Debate (多空辩论)

# Multi-Agent Debate (多空辩论)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/debate.py](backend/debate.py)
- [frontend/src/lib/agents.ts](frontend/src/lib/agents.ts)
- [frontend/src/pages/Debate.tsx](frontend/src/pages/Debate.tsx)

</details>



The Multi-Agent Debate module is a specialized AI workflow designed to simulate a dialectical research process. Unlike traditional AI agents that output a final "Buy/Sell" recommendation, this module focuses on surfacing the underlying tension between bullish and bearish interpretations of the same objective data. It enforces a strict separation between objective fact-gathering and subjective reasoning, ensuring that all agents argue from a shared, immutable "Fact Dossier."

### Core Philosophy and Pipeline

The debate follows a four-stage pipeline to ensure analytical rigor and prevent model hallucinations.

1.  **Fact Dossier (客观事实底稿):** The backend directly queries 13 data endpoints to build a comprehensive snapshot of the stock (Valuation, Financials, Fund Flow, etc.). No LLM is involved in this stage to prevent "hallucinated numbers" [backend/debate.py:9-11]().
2.  **Bull/Bear Researchers (多空研究员):** Two independent AI instances analyze the dossier. The Bull researcher seeks out positive catalysts, while the Bear researcher identifies risks and valuation traps [backend/debate.py:12-12]().
3.  **Cross-Rebuttal (可选交叉反驳):** (Optional) If configured for two rounds, agents review the opponent's arguments and attempt to debunk them using dossier data [backend/debate.py:13-13]().
4.  **Neutral Moderator (中立主持):** A final agent summarizes the core conflicts and defines the "verification path" (what evidence would prove one side right), without declaring a winner [backend/debate.py:14-15]().

### Data Flow and Pipeline Architecture

The following diagram illustrates the transition from the React frontend to the backend execution logic, highlighting the NDJSON streaming protocol used for real-time feedback.

**Debate Execution Pipeline**
```mermaid
graph TD
    subgraph "Frontend (React)"
        "Debate.tsx" -- "debateStream()" --> "agents.ts"
    end

    subgraph "Backend (FastAPI/Python)"
        "agents.ts" -- "POST /api/debate" --> "app.py:debate_endpoint"
        "app.py:debate_endpoint" -- "calls" --> "debate.py:run_debate"
        
        subgraph "debate.py Pipeline"
            "run_debate" -- "Step 1" --> "collect_dossier"
            "run_debate" -- "Step 2" --> "Bull Agent"
            "run_debate" -- "Step 3" --> "Bear Agent"
            "run_debate" -- "Step 4" --> "Moderator Agent"
        end
    end

    "collect_dossier" -- "yields" --> "dossier_progress"
    "Bull Agent" -- "yields" --> "delta"
    "Bear Agent" -- "yields" --> "delta"
    "Moderator Agent" -- "yields" --> "stage_done"
    
    "dossier_progress" -. "NDJSON Stream" .-> "Debate.tsx"
    "delta" -. "NDJSON Stream" .-> "Debate.tsx"
```
Sources: [backend/debate.py:9-15](), [frontend/src/lib/agents.ts:53-61](), [frontend/src/pages/Debate.tsx:55-69]()

---

### The Fact Dossier (`_DOSSIER_SPEC`)

The dossier is governed by `_DOSSIER_SPEC`, a configuration list defining which tools to run, their parameters, and their execution rules.

#### Parallel vs. Serial Execution
A critical safety mechanism in `debate.py` is the `par` (parallel) flag.
*   **Parallel (`True`):** Used for external APIs (Tencent, Baidu, etc.) or EastMoney endpoints that do not use the `em_get` throttle [backend/debate.py:32-32]().
*   **Serial (`False`):** Mandatory for any tool calling `astock.em_get`. Because `em_get` uses a timestamp-based sleep for rate limiting rather than a lock, concurrent calls would bypass the throttle and risk IP bans [backend/debate.py:29-31]().

#### Handling Empty Results
The `empty_ok` flag distinguishes between "Missing Data" (source error) and "Legitimate Absence" (e.g., a stock has no upcoming unlock events).
*   If `empty_ok` is `True` and data is null, the dossier records `NO_RECORD` [backend/debate.py:106-107]().
*   If `empty_ok` is `False` and data is null, the section is marked as "Missing" and added to the `missing` list for the AI to acknowledge [backend/debate.py:108-109]().

| Tool Name | Title | Parallel | Empty OK | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `query_quote` | 实时行情 | Yes | No | Current price and change |
| `query_valuation` | 估值与一致预期 | No | No | PE/PB and analyst targets |
| `query_fund_flow` | 资金流向 | No | No | 5-day capital movement |
| `query_lockup` | 限售解禁 | No | Yes | Future supply pressure |
| `query_reports` | 近期研报 | Yes | Yes | Institutional sentiment |

Sources: [backend/debate.py:37-51](), [backend/debate.py:103-109]()

---

### Implementation Details

#### Backend: `debate.py`
The core logic resides in `run_debate`, which manages the state machine for the agents. It uses `collect_dossier` (a generator) to fetch data and stream progress to the frontend [backend/debate.py:112-117]().

**Key Functions:**
*   `_payload_empty(value)`: Recursively checks if a tool result contains actual data or just "shell" metadata (e.g., `{"period": "5Y", "metrics": {}}`) [backend/debate.py:65-92]().
*   `dossier_text(dossier)`: Renders the structured data into a Markdown string for the LLM context, enforcing a `_SECTION_CAP` of 1800 characters per section to prevent context overflow [backend/debate.py:164-174]().
*   `_ROLE_PROMPTS`: Contains the system instructions for "bull", "bear", and "referee", emphasizing that they must cite specific numbers from the dossier [backend/debate.py:185-207]().

#### Frontend: `Debate.tsx` and `agents.ts`
The frontend uses the `streamNdjson` utility to process the server's output.

**Event Types in NDJSON Stream:**
1.  `dossier_progress`: Updates the loading checklist [frontend/src/lib/agents.ts:31-33]().
2.  `stage`: Notifies the UI to create a new `StageBox` for a specific agent (e.g., "Bull Researcher") [frontend/src/lib/agents.ts:37-39]().
3.  `delta`: Streams incremental text tokens into the active `StageBox` [frontend/src/lib/agents.ts:40-42]().
4.  `stage_done`: Finalizes the content for a stage [frontend/src/lib/agents.ts:43-45]().

**Backend-Frontend Interaction Diagram**
```mermaid
sequenceDiagram
    participant FE as Debate.tsx
    participant AG as agents.ts
    participant BE as debate.py
    participant TL as tools.py

    FE->>AG: debateStream(code, rounds)
    AG->>BE: POST /api/debate
    loop Dossier Collection
        BE->>TL: exec_tool(name, args)
        TL-->>BE: data
        BE-->>FE: {"type": "dossier_progress", ...}
    end
    BE-->>FE: {"type": "dossier", "sections": [...]}
    
    rect "Stage: Bull"
        BE->>BE: call_llm(BullPrompt + Dossier)
        BE-->>FE: {"type": "stage", "stage": "bull"}
        BE-->>FE: {"type": "delta", "text": "..."}
    end

    rect "Stage: Referee"
        BE->>BE: call_llm(RefereePrompt + History)
        BE-->>FE: {"type": "stage_done", ...}
    end
```
Sources: [backend/debate.py:112-143](), [frontend/src/lib/agents.ts:26-50](), [frontend/src/pages/Debate.tsx:55-69]()

### Safety and Throttling
The debate process is resource-intensive. A single 2-round debate involves ~5 LLM calls and ~60,000 tokens of context [frontend/src/pages/Debate.tsx:147-149](). To manage this:
*   **AbortSignal:** Users can cancel the debate at any time via the `stop()` function, which triggers the `AbortController` [frontend/src/pages/Debate.tsx:80-83]().
*   **Dossier Caching:** While the debate itself isn't cached, the underlying `tools.py` calls utilize the backend's tiered caching (e.g., `_DC_CACHE` for quotes) to reduce external API load [backend/debate.py:99-102]().
*   **Token Trimming:** The `_SECTION_CAP` ensures that extremely large financial statements or news lists do not exceed the model's context window [backend/debate.py:53-53]().

Sources: [backend/debate.py:53-53](), [frontend/src/pages/Debate.tsx:80-83](), [frontend/src/pages/Debate.tsx:147-151]()

---

# Page: Reflection Audit (反思审计)

# Reflection Audit (反思审计)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/reflection.py](backend/reflection.py)
- [frontend/src/lib/agents.ts](frontend/src/lib/agents.ts)

</details>



The **Reflection Audit** layer provides a "reasoning audit" for existing investment research. Unlike the Chat or Debate workflows, this module does not generate new opinions. Instead, it acts as a rigorous research auditor that reviews a finished analysis to distinguish between data-backed facts and subjective speculation. It is designed to bridge the gap between a "Multi-Agent Debate" and the final "Research Record" by identifying the weakest links in an investment thesis.

### 1. The Audit Framework (REFLECT_PROMPT)

The core of the reflection logic is defined by the `REFLECT_PROMPT` in `backend/reflection.py`. It enforces a five-block structured output that prevents the AI from providing generic feedback or new buy/sell recommendations.

| Audit Block | Description | Code Requirement |
| :--- | :--- | :--- |
| **1. Supported Claims** | Identifies judgments explicitly backed by data. | Must cite specific quotes and data. |
| **2. Unsupported Claims** | Flags inferences, analogies, or emotions treated as facts. | Must list specific original sentences. |
| **3. Data Misuse** | Detects metric errors (e.g., total vs. float market cap), missing context (YoY/QoQ), or correlation-causation fallacies. | Reports "None found" if clean. |
| **4. Weakest Link** | Predicts the most likely point of failure if the analysis proves wrong. | Must explain the "Why". |
| **5. Verification Checklist** | Provides 3-5 actionable steps to verify doubts. | Must specify data source and timeframe. |

**Sources:** [backend/reflection.py:18-34]()

---

### 2. Implementation and Data Flow

The `run_reflection_stream` function manages the audit lifecycle. It handles input truncation to prevent context overflow and routes the request to either a remote LLM API or a local CLI-based model.

#### Truncation Logic
To ensure the audit itself does not consume the entire LLM context window, the system enforces a `MAX_SOURCE_CHARS` limit (currently 12,000 characters). If the input exceeds this, the text is sliced, and a `status` event is emitted to the frontend.

**Sources:** [backend/reflection.py:16-16](), [backend/reflection.py:43-46]()

#### System Architecture: Natural Language to Code Mapping
The following diagram illustrates how the "Natural Language Space" (the user's research text) is processed by the "Code Entity Space" (backend functions and prompts).

**Diagram: Reflection Audit Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Research Analysis Text"]
        B["Audit Structure (5 Blocks)"]
    end

    subgraph "Code Entity Space (backend/reflection.py)"
        C["run_reflection_stream"]
        D["REFLECT_PROMPT"]
        E["MAX_SOURCE_CHARS Truncation"]
    end

    subgraph "Execution Runtimes"
        F["chat._call_llm_stream"]
        G["cli_runtime.run_cli"]
    end

    A --> E
    E --> C
    D --> C
    C -- "provider.startswith('cli-')" --> G
    C -- "Standard API" --> F
    F --> B
    G --> B
```
**Sources:** [backend/reflection.py:37-73](), [backend/reflection.py:18-34]()

---

### 3. Integration Modes

The reflection module is polymorphic, supporting both standard API providers (OpenAI, Claude) and local CLI environments (Claude Code, DeepSeek, etc.).

*   **API Mode**: Uses `chat._call_llm_stream` to invoke remote models. It utilizes `chat._iter_sse_deltas` to stream tokens back to the client in real-time.
*   **CLI Mode**: If the provider string starts with `cli-`, the system invokes `cli_runtime.run_cli`. Note that CLI mode currently collects the full output before yielding a single `delta` event, as local CLI tools typically do not support standard SSE streaming.

**Sources:** [backend/reflection.py:57-67](), [backend/cli_runtime.py:1-40]()

---

### 4. Frontend Interaction

The frontend interacts with the reflection layer through `frontend/src/lib/agents.ts`. The `reflectStream` function consumes a **NDJSON** (Newline Delimited JSON) stream from the `/api/reflect` endpoint.

**Diagram: Frontend-Backend NDJSON Communication**
```mermaid
sequenceDiagram
    participant UI as Reflect.tsx (Frontend)
    participant Lib as agents.ts:reflectStream
    participant API as /api/reflect (FastAPI)
    participant Core as reflection.py:run_reflection_stream

    UI->>Lib: Call reflectStream(source, title)
    Lib->>API: POST /api/reflect {source, title, llm_cfg}
    API->>Core: Invoke generator
    Core-->>Lib: {"type": "status", "message": "Truncated..."}
    Lib-->>UI: handlers.onStatus(msg)
    loop Token Streaming
        Core-->>Lib: {"type": "delta", "text": "..."}
        Lib-->>UI: handlers.onDelta(text)
    end
    Core-->>Lib: {"type": "done", "content": "...", "truncated": bool}
    Lib-->>UI: handlers.onDone(content, truncated)
```

**Sources:** [frontend/src/lib/agents.ts:71-84](), [backend/reflection.py:37-73]()

### 5. Key Event Types

The reflection stream emits four primary event types defined in the backend and handled by `ReflectHandlers` in the frontend:

| Event Type | Purpose | Backend Origin |
| :--- | :--- | :--- |
| `status` | Informational messages (e.g., truncation alerts). | `backend/reflection.py:46` |
| `delta` | Incremental text chunks from the LLM. | `backend/reflection.py:60`, `67` |
| `done` | Signals completion and provides the full aggregated content. | `backend/reflection.py:72` |
| `error` | Reports runtime failures (API errors, empty input). | `backend/reflection.py:41`, `69` |

**Sources:** [backend/reflection.py:37-73](), [frontend/src/lib/agents.ts:63-68]()

---

# Page: CLI Subscription Runtime

# CLI Subscription Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cli_runtime.py](backend/cli_runtime.py)
- [frontend/src/lib/ai-models.ts](frontend/src/lib/ai-models.ts)
- [frontend/src/pages/Settings.tsx](frontend/src/pages/Settings.tsx)

</details>



The **CLI Subscription Runtime** is a backend component that enables Vibe-Research to leverage local AI Command Line Interfaces (CLIs) as inference engines [backend/cli_runtime.py:1-3](). This "Subscription Mode" allows users to utilize their existing personal subscriptions (e.g., Claude Pro, Qwen, DeepSeek) without requiring API keys, by wrapping the CLI binaries already installed and authenticated on the user's machine [backend/cli_runtime.py:5-8]().

## Architectural Overview

The CLI runtime operates by spawning the CLI tool as a child process using the Python `subprocess` module [backend/cli_runtime.py:15,122](). Because these tools rely on the local environment's login state (e.g., session cookies or local auth tokens), this mode is strictly **local-only** and cannot be used if the backend is hosted on a remote server [backend/cli_runtime.py:5-6]().

### Key Characteristics
*   **Non-Streaming by Default:** While a streaming implementation exists, the primary `run_cli` function waits for the process to exit and returns the full text once completed [backend/cli_runtime.py:93-94]().
*   **No Tool Use:** Unlike the API-based orchestration, CLI mode does not support function-calling. It is designed for "data-in-prompt" scenarios where the context (market data, news, financials) is pre-serialized into the prompt [backend/cli_runtime.py:6-8]().
*   **Path Extension:** The runtime automatically extends the system `PATH` to find common installation locations for AI binaries, including Homebrew, NPM, Bun, and macOS App bundles [backend/cli_runtime.py:49-56]().

Sources: [backend/cli_runtime.py:1-8](), [backend/cli_runtime.py:49-56](), [backend/cli_runtime.py:93-94]()

## Data Delivery Modes

Different AI CLIs require prompts to be delivered in specific ways. The `_CLI_DEFS` dictionary defines three primary delivery strategies [backend/cli_runtime.py:22-26]():

| Mode | Description | Used By | Implementation Detail |
| :--- | :--- | :--- | :--- |
| `system-file` | System prompt via temporary file, user prompt via `stdin`. | **Claude Code** | Creates a `vibe-cli-` temp directory for the system prompt file [backend/cli_runtime.py:104-111](). |
| `stdin` | Combined system and user prompt piped directly to the process. | **Qwen**, **Codex** | Merges prompts into a single payload for the process input [backend/cli_runtime.py:112-114](). |
| `arg` | Combined prompt passed as a trailing positional argument. | **DeepSeek** | Subject to `_MAX_ARG_BYTES` (110,000 bytes) limit to avoid OS shell limits [backend/cli_runtime.py:115-119](). |

### Logical Flow: Prompt to CLI Execution

The following diagram illustrates how the `run_cli` function transforms a high-level request into a physical process execution.

**CLI Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        SP["system_prompt (str)"]
        UP["user_prompt (str)"]
    end

    subgraph "backend/cli_runtime.py"
        RC["run_cli(kind, ...)"]
        DC["detect_cli(kind)"]
        FB["_find_bin(name)"]
        TMP["tempfile.mkdtemp()"]
    end

    subgraph "Code Entity Space"
        BIN["CLI Binary (e.g., /usr/local/bin/claude)"]
        PROC["subprocess.run()"]
        DEFS["_CLI_DEFS Configuration"]
    end

    SP --> RC
    UP --> RC
    RC --> DC
    DC --> FB
    FB --> BIN
    RC --> DEFS
    DEFS -- "delivery: system-file" --> TMP
    TMP -- "args: --system-prompt-file" --> PROC
    BIN --> PROC
    PROC -- "stdout.strip()" --> RESULT["Final Answer (str)"]
```
Sources: [backend/cli_runtime.py:26-47](), [backend/cli_runtime.py:93-144]()

## CLI Definitions and Binaries

The system maps user-friendly provider names to specific binary names and execution arguments.

### Supported Providers
*   **Claude:** Uses `claude` or `openclaude`. It is explicitly configured with `--disallowedTools` to prevent the CLI from attempting to read local files or browse the web, ensuring it only acts as a text generator [backend/cli_runtime.py:27-35]().
*   **Qwen:** Uses `qwen` with the `--yolo` flag for non-interactive execution [backend/cli_runtime.py:38]().
*   **DeepSeek:** Uses `deepseek` or `codewhale` with `exec --auto` [backend/cli_runtime.py:41-42]().
*   **Codex:** Uses `codex` with `exec --skip-git-repo-check` to allow execution inside the temporary directories created by the runtime [backend/cli_runtime.py:45-46]().

### Binary Discovery (`_find_bin`)
The runtime searches for binaries in standard paths and developer-specific directories:
*   `/opt/homebrew/bin` (macOS Homebrew) [backend/cli_runtime.py:50]()
*   `/Applications/Codex.app/Contents/Resources` (Codex Desktop bundle) [backend/cli_runtime.py:52]()
*   `~/.npm-global/bin`, `~/.bun/bin`, `~/.deno/bin` (JS runtimes) [backend/cli_runtime.py:53-54]()

Sources: [backend/cli_runtime.py:26-56](), [backend/cli_runtime.py:66-74]()

## Implementation Details

### The `run_cli` Function
This is the core entry point for non-streaming requests. It handles the lifecycle of the CLI process:
1.  **Detection:** Calls `detect_cli` to find the executable [backend/cli_runtime.py:96]().
2.  **Payload Preparation:** Formats the input based on the `delivery` mode [backend/cli_runtime.py:106-120]().
3.  **Execution:** Uses `subprocess.run` with a default timeout of 300 seconds (`_CLI_TIMEOUT_S`) [backend/cli_runtime.py:58,122-134]().
4.  **Error Handling:** If `returncode != 0`, it captures the last 500 characters of `stderr` to provide a descriptive error message to the user [backend/cli_runtime.py:141-143]().
5.  **Cleanup:** Always removes the temporary directory in the `finally` block [backend/cli_runtime.py:145-146]().

### Frontend Integration
Users select the CLI mode in the `Settings.tsx` page. The frontend identifies CLI providers using the `isCliProvider` helper (checking for the `cli-` prefix in the provider ID) [frontend/src/lib/ai-models.ts:33]().

**Settings to Runtime Mapping**
```mermaid
graph LR
    subgraph "Frontend Space (Settings.tsx)"
        UI["Subscription Selection UI"]
        LC["ModelConfig (id: 'claude-code')"]
    end

    subgraph "Backend Space (cli_runtime.py)"
        KIND["kind: 'claude'"]
        RUN["run_cli()"]
    end

    UI --> LC
    LC -- "provider: 'cli-claude'" --> KIND
    KIND --> RUN
```
Sources: [frontend/src/pages/Settings.tsx:102-132](), [frontend/src/lib/ai-models.ts:48-53](), [backend/cli_runtime.py:93]()

## Error Handling and Constraints

*   **Timeout:** Processes are terminated after 5 minutes to prevent zombie CLI instances [backend/cli_runtime.py:58,135-136]().
*   **Encoding:** The runtime explicitly uses `utf-8` with `errors="replace"` to handle encoding mismatches, particularly on Windows where the system locale might be GBK but CLI output is UTF-8 [backend/cli_runtime.py:127-130]().
*   **Argument Limits:** For `arg` delivery mode, prompts exceeding 110,000 bytes trigger a `RuntimeError` to prevent process spawning failure [backend/cli_runtime.py:59,116-117]().

Sources: [backend/cli_runtime.py:58-59](), [backend/cli_runtime.py:116-117](), [backend/cli_runtime.py:127-136]()

---

# Page: MCP Server (Model Context Protocol)

# MCP Server (Model Context Protocol)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/mcp_server.py](backend/mcp_server.py)

</details>



The Model Context Protocol (MCP) server provides a bridge between the Vibe-Research data layer and external AI agents, such as Claude Code. It exposes the system's financial data tools via a standardized JSON-RPC 2.0 interface over `stdio`, allowing users to utilize their own AI subscription quotas for multi-step investment research without incurring costs on the Vibe-Research platform.

## Implementation Overview

The MCP server is implemented in a single, zero-dependency script [backend/mcp_server.py:1-11](). It reuses the tool definitions and execution logic from the core chat module to ensure consistency across the platform [backend/mcp_server.py:18-18]().

### JSON-RPC 2.0 Communication
The server operates using standard input (`stdin`) and standard output (`stdout`). It processes messages line-by-line, parsing them as JSON objects [backend/mcp_server.py:90-97](). 

*   **`_send(obj)`**: Serializes a dictionary to JSON and flushes it to `stdout` [backend/mcp_server.py:34-37]().
*   **`_result(rid, result)`**: Formats a successful JSON-RPC response [backend/mcp_server.py:39-41]().
*   **`_error(rid, code, message)`**: Formats a standard JSON-RPC error response [backend/mcp_server.py:43-45]().

### Data Flow: External Agent to Data Layer

The following diagram illustrates how a request from an external agent (like Claude Code) flows through the MCP server to the underlying data toolkits.

**Diagram: MCP Request Pipeline**
```mermaid
sequenceDiagram
    participant Agent as "External Agent (Claude Code)"
    participant MCP as "mcp_server.py"
    participant Chat as "chat.py (_exec_tool)"
    participant Data as "astock.py / gstock.py"

    Agent->>MCP: {"method": "tools/call", "params": {"name": "get_quote", ...}}
    MCP->>Chat: _exec_tool("get_quote", args)
    Chat->>Data: Function Call (e.g., get_quote_data)
    Data-->>Chat: Raw Data Dictionary
    Chat-->>MCP: Tool Result (Data or Error)
    MCP->>MCP: Detect isError (isinstance(data, dict) and "error" in data)
    MCP-->>Agent: {"jsonrpc": "2.0", "result": {"content": [...], "isError": bool}}
```
Sources: [backend/mcp_server.py:73-83](), [backend/chat.py:18-18]()

## Protocol Handlers

The `_handle(msg)` function routes incoming JSON-RPC methods to their respective logic [backend/mcp_server.py:47-87]().

| Method | Description | Implementation Detail |
| :--- | :--- | :--- |
| `initialize` | Negotiates protocol version and capabilities. | Returns `protocolVersion` (default: `2024-11-05`) and `serverInfo` [backend/mcp_server.py:55-63](). |
| `ping` | Connectivity check. | Returns an empty result object [backend/mcp_server.py:65-67](). |
| `tools/list` | Returns available data tools. | Provides the `MCP_TOOLS` list [backend/mcp_server.py:69-71](). |
| `tools/call` | Executes a specific tool. | Invokes `chat._exec_tool` and wraps output in MCP `content` format [backend/mcp_server.py:73-83](). |

Sources: [backend/mcp_server.py:47-87]()

## Schema Transformation

Vibe-Research uses the OpenAI tool schema format internally in `chat.py`. The MCP server performs a runtime transformation to map these definitions to the `inputSchema` format required by the Model Context Protocol [backend/mcp_server.py:24-31]().

**Diagram: Schema Mapping (OpenAI to MCP)**
```mermaid
classDiagram
    class OpenAI_Tool_Schema {
        +type: "function"
        +function: dict
    }
    class OpenAI_Function {
        +name: str
        +description: str
        +parameters: dict
    }
    class MCP_Tool_Definition {
        +name: str
        +description: str
        +inputSchema: dict
    }

    OpenAI_Tool_Schema *-- OpenAI_Function
    OpenAI_Function ..> MCP_Tool_Definition : "Runtime Map"
    note for MCP_Tool_Definition "name = function['name']<br/>description = function['description']<br/>inputSchema = function['parameters']"
```
Sources: [backend/mcp_server.py:24-31](), [backend/chat.py:18-18]()

## Tool Execution and Error Detection

When `tools/call` is invoked, the server calls `chat._exec_tool(name, args)` [backend/mcp_server.py:77-77](). This function handles the dispatching to specific data layer functions (e.g., from `astock.py`).

The MCP server implements a specific check for `isError`. If the data returned by the tool is a dictionary containing an `"error"` key, the `isError` flag in the MCP response is set to `True` [backend/mcp_server.py:78-81](). This allows the calling agent to recognize that the tool execution failed (e.g., due to an invalid ticker or network timeout) rather than treating the error message as valid financial data.

Sources: [backend/mcp_server.py:73-83]()

## Integration with Claude Code

The server is designed to be registered as an MCP resource. This allows agents to "see" the Vibe-Research tools as native capabilities.

### Registration Command
To add the server to Claude Code, the following command structure is used:
```bash
claude mcp add vibe-research -- /path/to/backend/.venv/bin/python /path/to/backend/mcp_server.py
```
Sources: [backend/mcp_server.py:7-9]()

### Runtime Behavior
1.  The agent starts the `mcp_server.py` process.
2.  The agent sends `initialize` to verify the protocol [backend/mcp_server.py:55-63]().
3.  The agent calls `tools/list` to discover functions like `get_quote`, `get_valuation`, etc [backend/mcp_server.py:69-71]().
4.  When the user asks a financial question, the agent sends `tools/call` with the necessary parameters [backend/mcp_server.py:73-83]().
5.  The server responds with objective data, and the agent performs the analysis [backend/mcp_server.py:10-11]().

Sources: [backend/mcp_server.py:1-11](), [backend/mcp_server.py:47-87]()

---

# Page: Frontend Application

# Frontend Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/package.json](frontend/package.json)
- [frontend/src/components/layout/Layout.tsx](frontend/src/components/layout/Layout.tsx)
- [frontend/src/pages/Notes.tsx](frontend/src/pages/Notes.tsx)
- [frontend/src/router.tsx](frontend/src/router.tsx)

</details>



The Vibe-Research frontend is a modern Single Page Application (SPA) built with **React 19** and **Vite**. It provides a high-performance, responsive interface for investment research, characterized by a "Glass Warm Orange" design system. The architecture emphasizes local-first state for user privacy (e.g., watchlists and notes) while providing seamless integration with the FastAPI backend for real-time market data and AI orchestration.

### System Architecture Overview

The frontend acts as the orchestration layer for the user's research workflow. It handles routing, real-time data polling for stock quotes, markdown rendering for AI responses, and local persistence of research artifacts.

Navigation and code-to-entity mapping:

| UI Concept | Code Entity | Responsibility |
|:---|:---|:---|
| **Router** | `router` [frontend/src/router.tsx:15-33]() | Centralized route definitions and layout wrapping. |
| **Main Layout** | `Layout` [frontend/src/components/layout/Layout.tsx:41-151]() | Sidebar navigation, dark mode toggle, and responsive container. |
| **Local Storage** | `storageGet` / `storageSet` [frontend/src/lib/storage.ts]() | Type-safe wrappers for persisting user preferences and data. |
| **API Client** | `api.ts` [frontend/src/lib/api.ts]() | Typed fetch wrappers and error handling for backend communication. |

### Layout and Navigation

The application uses a persistent sidebar layout defined in `Layout.tsx` [frontend/src/components/layout/Layout.tsx:41](). It features a collapsible navigation menu (`NAV` array) and a specialized "Sector Center" shortcut list (`SECTOR_LINKS`) for quick access to specific industry chains [frontend/src/components/layout/Layout.tsx:18-39]().

The layout also integrates the `useDarkMode` hook to manage the visual theme and displays the current `APP_VERSION` [frontend/src/components/layout/Layout.tsx:9-12]().

For details, see [Layout, Routing, and Navigation](#4.1).

### Core Research and Data Pages

The frontend provides specialized views for different stages of the research pipeline:
*   **Market Awareness**: `DailyReview.tsx` provides a bird's-eye view of market breadth and sentiment [frontend/src/router.tsx:20]().
*   **Information Filtering**: `Intel.tsx` manages the news radar and AI-distilled industry updates [frontend/src/router.tsx:21]().
*   **Deep Dive**: `StockData.tsx` and `SectorDetail.tsx` provide granular data for specific tickers or industries [frontend/src/router.tsx:23-25]().

For details, see [Core Research Pages](#4.2).

### Local Persistence Strategy

Vibe-Research follows a "Local-First" philosophy for sensitive research data. While market data comes from the backend, the following entities are stored exclusively in the user's browser via `localStorage`:
1.  **Watchlists**: Managed via `watchlist.ts` and displayed in `Watchlist.tsx` [frontend/src/router.tsx:27]().
2.  **Research Notes**: Managed via `lib/notes.ts` and displayed in `Notes.tsx` [frontend/src/pages/Notes.tsx:21]().
3.  **AI Configuration**: Provider keys and model selections are stored locally to ensure the backend remains stateless regarding user credentials [frontend/src/router.tsx:30]().

For details, see [Watchlist and Portfolio Pages](#4.3) and [AI Settings, Reports, and Notes Pages](#4.4).

### Design System and Componentry

The "Glass Warm Orange" design system is implemented using **Tailwind CSS**. It utilizes glassmorphism effects (e.g., `GlassCard`) and a specific semantic color palette for financial data:
*   **Success**: A-share "Red-Up" semantics [frontend/src/pages/Notes.tsx:15]().
*   **Danger**: A-share "Green-Down" semantics.
*   **Primary**: Warm Orange accents for interactive elements.

For details, see [UI Component Library and Design System](#4.5).

### Data Flow and State Management

The frontend utilizes **Zustand** for lightweight global state (where needed) and standard React hooks for local component state. Real-time data, such as portfolio P&L or stock quotes, is handled via polling hooks like `useLiveQuotes`, which normalizes Beijing timezones for trading hour detection.

```mermaid
graph TD
    subgraph "Frontend Application (React 19)"
        R["router.tsx"] --> L["Layout.tsx"]
        L --> P["Pages (DailyReview, StockData, etc.)"]
        P --> UC["UI Components (GlassCard, AskAiButton)"]
        P --> H["Hooks (useLiveQuotes, useDarkMode)"]
    end

    subgraph "State & Persistence"
        H --> LS[("Browser LocalStorage")]
        P --> LS
    end

    subgraph "Communication"
        P --> API["api.ts (REST)"]
        P --> AGENT["agents.ts (NDJSON Streams)"]
    end

    API --> B["FastAPI Backend"]
    AGENT --> B
```
Sources: [frontend/src/router.tsx:1-33](), [frontend/src/components/layout/Layout.tsx:18-39](), [frontend/src/pages/Notes.tsx:8-10]().

### Code Entity Mapping

The following diagram maps high-level frontend features to their primary implementation files.

```mermaid
graph LR
    subgraph "User Interface"
        "Navigation" --- L["Layout.tsx"]
        "Market View" --- DR["DailyReview.tsx"]
        "Stock Analysis" --- SD["StockData.tsx"]
        "AI Chat/Debate" --- DB["Debate.tsx"]
    end

    subgraph "Logic & Data"
        L --- DM["useDarkMode.ts"]
        DR --- API["api.ts"]
        SD --- W["watchlist.ts"]
        DB --- AS["agents.ts"]
        "Notes Storage" --- N["lib/notes.ts"]
    end
```
Sources: [frontend/src/router.tsx:1-33](), [frontend/src/components/layout/Layout.tsx:1-12](), [frontend/src/pages/Notes.tsx:1-10]().

### Child Pages
*   [Layout, Routing, and Navigation](#4.1) — Sidebar, dark mode, and route configuration.
*   [Core Research Pages](#4.2) — Daily review, intel radar, and sector center.
*   [Watchlist and Portfolio Pages](#4.3) — Local stock tracking and P&L calculation.
*   [AI Settings, Reports, and Notes Pages](#4.4) — LLM config and research artifact management.
*   [UI Component Library and Design System](#4.5) — Glassmorphism and Tailwind theme.
*   [Frontend Utilities and State Management](#4.6) — API client, storage wrappers, and stream parsers.

---

# Page: Layout, Routing, and Navigation

# Layout, Routing, and Navigation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/layout/Layout.tsx](frontend/src/components/layout/Layout.tsx)
- [frontend/src/hooks/useDarkMode.ts](frontend/src/hooks/useDarkMode.ts)
- [frontend/src/pages/Notes.tsx](frontend/src/pages/Notes.tsx)
- [frontend/src/router.tsx](frontend/src/router.tsx)

</details>



The frontend architecture of Vibe-Research is built on **React 19** and **Vite**, utilizing a centralized routing configuration and a persistent sidebar layout. The system implements a "Glass Warm Orange" design system with native dark mode support and local storage persistence for UI states.

## Routing Configuration

The application uses `react-router-dom` to manage navigation. The root of the application is wrapped in a `Layout` component, which serves as the shell for all functional pages.

### Route Mapping
The `router` object defines the mapping between URL paths and their respective page components.

| Path | Component | Description |
| :--- | :--- | :--- |
| `/` | `Navigate` | Redirects to `/daily-review` [frontend/src/router.tsx:19-19]() |
| `/daily-review` | `DailyReview` | Market breadth and emotional indicators [frontend/src/router.tsx:20-20]() |
| `/intel` | `Intel` | News radar and AI distillation [frontend/src/router.tsx:21-21]() |
| `/sectors` | `Sectors` | Industry sector overview [frontend/src/router.tsx:22-22]() |
| `/sectors/:key` | `SectorDetail` | Deep dive into specific industry chains [frontend/src/router.tsx:23-23]() |
| `/portfolio` | `Portfolio` | User holdings and P&L tracking [frontend/src/router.tsx:24-24]() |
| `/stock-data` | `StockData` | Individual stock technicals and financials [frontend/src/router.tsx:25-25]() |
| `/debate` | `Debate` | Multi-agent Bull vs. Bear analysis [frontend/src/router.tsx:26-26]() |
| `/watchlist` | `Watchlist` | Real-time monitoring of selected tickers [frontend/src/router.tsx:27-27]() |
| `/my-reports` | `MyReports` | Uploaded PDF research management [frontend/src/router.tsx:28-28]() |
| `/notes` | `Notes` | Local storage for AI analysis results [frontend/src/router.tsx:29-29]() |
| `/settings` | `Settings` | AI provider and API key configuration [frontend/src/router.tsx:30-30]() |

**Sources:** [frontend/src/router.tsx:1-33]()

## Sidebar Layout

The `Layout` component provides the persistent navigation structure. It features a collapsible sidebar that manages its state via `localStorage` to ensure consistency across sessions.

### Navigation Arrays
Navigation is driven by two primary data structures:
1.  **`NAV`**: The main navigation links appearing in the sidebar [frontend/src/components/layout/Layout.tsx:18-29]().
2.  **`SECTOR_LINKS`**: Shortcut links for frequently visited industry sectors, displayed with indentation under the "Sectors" (板块中心) item [frontend/src/components/layout/Layout.tsx:32-39]().

### Sidebar States
The sidebar supports two visual states toggled by `setCollapsed` [frontend/src/components/layout/Layout.tsx:44-48]():
-   **Expanded (`w-60`)**: Shows full labels, the "Vibe-Research" brand name, and market scope description [frontend/src/components/layout/Layout.tsx:55-67]().
-   **Collapsed (`w-14`)**: Shows only icons with tooltips [frontend/src/components/layout/Layout.tsx:78-81]().

### Visual Entity Mapping
The following diagram maps UI concepts to the React entities and state variables within the `Layout` component.

**Layout Structure and State Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        L["Layout Shell"]
        S["Sidebar"]
        T["Theme Toggle"]
        C["Collapse Button"]
    end

    subgraph "Code Entity Space"
        LayoutComp["Layout.tsx"]
        NAV_ARRAY["NAV (Array)"]
        SECTOR_LINKS_ARRAY["SECTOR_LINKS (Array)"]
        CollapsedState["collapsed (useState)"]
        DarkModeHook["useDarkMode()"]
        StorageSet["storageSet('vr-sidebar')"]
    end

    L --- LayoutComp
    S --- NAV_ARRAY
    S --- SECTOR_LINKS_ARRAY
    S --- CollapsedState
    T --- DarkModeHook
    C --- CollapsedState
    CollapsedState --> StorageSet
```
**Sources:** [frontend/src/components/layout/Layout.tsx:18-56](), [frontend/src/hooks/useDarkMode.ts:7-21]()

## Appearance and Dark Mode

The system implements a theme management strategy that defaults to a "Dark Warm Orange" theme.

### `useDarkMode` Hook
The `useDarkMode` hook manages the application's theme state [frontend/src/hooks/useDarkMode.ts:7-21]().
-   **Persistence**: Uses `storageGet("vr-theme")` to retrieve the user's preference. If no preference exists, it defaults to `true` (dark mode) [frontend/src/hooks/useDarkMode.ts:8-12]().
-   **DOM Manipulation**: Toggles the `.light` and `.dark` classes on the `document.documentElement` to trigger Tailwind CSS theme variations [frontend/src/hooks/useDarkMode.ts:15-16]().
-   **Toggle Logic**: Provides a `toggle` function that flips the boolean state and updates `localStorage` [frontend/src/hooks/useDarkMode.ts:17-20]().

### Footer Components
The sidebar footer contains utility controls and metadata:
-   **Theme Switcher**: An icon button (Sun/Moon) that invokes the `toggle` function [frontend/src/components/layout/Layout.tsx:125-127]().
-   **Metadata**: Displays `APP_VERSION` (currently `v0.2.2`) and links to `REPO_URL` [frontend/src/components/layout/Layout.tsx:12-13]().
-   **Social Links**: Links to the author's X (Twitter) profile and email [frontend/src/components/layout/Layout.tsx:15-16]().

**Sources:** [frontend/src/components/layout/Layout.tsx:121-151](), [frontend/src/hooks/useDarkMode.ts:1-21]()

## Implementation Flow

The following diagram illustrates the data flow from the browser's URL to the rendered component within the `Layout`.

**Routing and Layout Lifecycle**
```mermaid
sequenceDiagram
    participant B as Browser URL
    participant R as router.tsx
    participant L as Layout.tsx
    participant H as useDarkMode.ts
    participant S as LocalStorage

    B->>R: Path: "/sectors/hbm"
    R->>L: Render <Layout />
    L->>H: Initialize dark state
    H->>S: storageGet("vr-theme")
    S-->>H: "dark"
    H-->>L: { dark: true }
    L->>L: Check collapsed state
    L->>S: storageGet("vr-sidebar")
    S-->>L: "expanded"
    L->>R: Render Outlet (SectorDetail)
    R-->>B: Display HBM Sector Page
```
**Sources:** [frontend/src/router.tsx:15-33](), [frontend/src/components/layout/Layout.tsx:41-51](), [frontend/src/hooks/useDarkMode.ts:8-12]()

## Common Components in Navigation
-   **`PageHeader`**: Standardized header for all main pages, providing titles and action buttons [frontend/src/pages/Notes.tsx:59-68]().
-   **`Disclaimer`**: A legal disclaimer rendered at the bottom of major research pages [frontend/src/pages/Notes.tsx:138-138]().

**Sources:** [frontend/src/pages/Notes.tsx:1-142]()

---

# Page: Core Research Pages

# Core Research Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/gstock.py](backend/gstock.py)
- [frontend/src/data/sectors.json](frontend/src/data/sectors.json)
- [frontend/src/lib/api.ts](frontend/src/lib/api.ts)
- [frontend/src/pages/DailyReview.tsx](frontend/src/pages/DailyReview.tsx)
- [frontend/src/pages/Intel.tsx](frontend/src/pages/Intel.tsx)
- [frontend/src/pages/SectorDetail.tsx](frontend/src/pages/SectorDetail.tsx)
- [frontend/src/pages/Sectors.tsx](frontend/src/pages/Sectors.tsx)
- [frontend/src/pages/StockData.tsx](frontend/src/pages/StockData.tsx)

</details>



The Core Research Pages represent the primary analytical interface of the Vibe-Research system. These pages aggregate real-time market data, global indices, news intelligence, and deep-dive stock analytics, providing a centralized workspace for investment research.

## Daily Review (DailyReview.tsx)

`DailyReview.tsx` serves as the system's "cockpit," providing a high-level overview of market breadth, short-term sentiment, and global market conditions. It integrates local watchlist management with AI-powered market synthesis.

### Implementation and Data Flow
The page utilizes a multi-endpoint fetch strategy to populate various data cards simultaneously. It tracks the completion status of each request (`ovDone`, `emoDone`, `toDone`) to distinguish between active loading and data unavailability (e.g., during non-trading hours) [frontend/src/pages/DailyReview.tsx:39-57]().

**Key Components:**
*   **Market Indices:** Displays major A-share indices (e.g., Shanghai Composite) and global indices (DJI, SPX, HSI) via `api.indices()` and `api.globalIndices()` [frontend/src/pages/DailyReview.tsx:45-46]().
*   **Market Sentiment:** Visualizes breadth through "Up/Down" counts, limit-up/down statistics, and activity levels [frontend/src/pages/DailyReview.tsx:112-121]().
*   **Short-term Emotion:** Renders the "Limit-up Ladder" (连板梯队) to track speculative momentum [frontend/src/pages/DailyReview.tsx:30, 48]().
*   **Local Watchlist:** Allows users to manage a local stock list stored in `localStorage` via `loadWatch` and `saveWatch` utilities [frontend/src/pages/DailyReview.tsx:34-37, 70-81]().

### AI Market Synthesis
The `runReview` function generates a prompt containing objective data (index prices and percentage changes) and streams an AI response using `chatStream` to provide a multi-perspective market recap [frontend/src/pages/DailyReview.tsx:89-108]().

**System Logic Bridge: Market Data to UI**
| Code Entity | Role | Source |
| :--- | :--- | :--- |
| `api.marketOverview()` | Fetches sentiment and sector flow | [frontend/src/lib/api.ts:139-141]() |
| `api.emotion()` | Fetches limit-up ladder and promotion rates | [frontend/src/lib/api.ts:149-157]() |
| `pctColor()` | Normalizes A-share red-up/green-down semantics | [frontend/src/pages/DailyReview.tsx:18]() |

**Sources:** [frontend/src/pages/DailyReview.tsx:1-121](), [frontend/src/lib/api.ts:128-166]()

## News Radar (Intel.tsx)

The Intel page serves as a news distillation hub, aggregating information from 108 RSS sources across 12 specific industry tracks.

### AI Distillation Workflow
The `InvestmentNewsPanel` manages the lifecycle of news fetching and summarization:
1.  **Fetching:** Calls `api.radar()` to retrieve cached news or `api.radarRefresh()` to trigger a backend crawl [frontend/src/pages/Intel.tsx:32-41]().
2.  **Summarization:** The `genDigest` function extracts the top 25 headlines for a specific sector and prompts the AI to提炼 (distill) 3-5 objective bullet points [frontend/src/pages/Intel.tsx:47-62]().
3.  **Batch Processing:** `genAll` provides a serial execution loop to summarize all active sectors with a progress indicator [frontend/src/pages/Intel.tsx:65-74]().

### Technical Architecture: News Intelligence
```mermaid
graph TD
    subgraph "Frontend (Intel.tsx)"
        A["InvestmentNewsPanel"] --> B["api.radar()"]
        A --> C["genDigest()"]
        C --> D["chatStream()"]
    end
    subgraph "Backend (FastAPI)"
        B --> E["/api/market/radar"]
        E --> F["news_sources.json"]
    end
    subgraph "AI Provider"
        D --> G["LLM Synthesis"]
    end
    G -- "NDJSON Stream" --> D
    D -- "State Update" --> A
```
**Sources:** [frontend/src/pages/Intel.tsx:15-74](), [frontend/src/lib/api.ts:167-176]()

## Sector Center (Sectors.tsx & SectorDetail.tsx)

The Sector Center provides a structural map of industry chains without providing specific stock recommendations.

### Data Structure
Sector information is driven by a static JSON manifest `sectors.json`. Each sector entry contains:
*   `verified`: A boolean indicating if the industry chain nodes have been manually verified [frontend/src/data/sectors.json:2]().
*   `nodes`: An array of industry chain segments (e.g., "Harmonic Reducer" for Humanoid Robots) [frontend/src/data/sectors.json:14]().

### Implementation
*   **Sectors.tsx:** A grid view of all sectors, highlighting those marked as `hot` with a "Glass Warm Orange" glow effect [frontend/src/pages/Sectors.tsx:19-30]().
*   **SectorDetail.tsx:** Displays the specific nodes of a sector. If `verified` is false, it prompts the user to use the `AskAiButton` to generate a "Seven-Dimension Framework" analysis of the industry [frontend/src/pages/SectorDetail.tsx:43-69]().

**Sources:** [frontend/src/data/sectors.json:1-41](), [frontend/src/pages/Sectors.tsx:8-42](), [frontend/src/pages/SectorDetail.tsx:9-69]()

## Stock Deep-Dive (StockData.tsx)

`StockData.tsx` is the most data-intensive page, providing a comprehensive view of individual securities across A-shares, US, HK, and KR markets.

### Multi-Market Routing
The page uses a regex check to determine the market. 6-digit codes are routed to A-share endpoints, while others (or codes with suffixes like `.KS`) are routed to the `global-stock-data` layer via `api.globalStock(c)` [frontend/src/pages/StockData.tsx:114-124]().

### Data Visualization Components
1.  **Valuation Bands:** The `ValBand` component implements a "Lixingren-style" historical percentile visualization. It maps current PE/PB ratios against 5-year historical distributions (Min, 20%, 50%, 80%, Max) [frontend/src/pages/StockData.tsx:53-78]().
2.  **Financial Snapshots:** Uses `EarningsSnapshot` to render key metrics like Revenue YoY, Net Profit, and ROE [frontend/src/pages/StockData.tsx:8-9, 88]().
3.  **Capital Flow & Microstructure:** A-share stocks trigger parallel requests for Margin Trading (融资融券), Block Trades (大宗交易), and Dragon-Tiger Board (龙虎榜) data [frontend/src/pages/StockData.tsx:127-137]().

### Global Stock Integration (gstock.py)
The backend `gstock.py` provides the logic for global data:
*   **Symbol Resolution:** `resolve_symbol` handles market prefixing and ticker normalization [backend/gstock.py:128-143]().
*   **Host Latching:** The `_push2_stock_get` function implements a fallback mechanism from `push2.eastmoney.com` to `push2delay.eastmoney.com` to ensure high availability [backend/gstock.py:40-53]().

### System Logic Bridge: Data Entities to Code
```mermaid
graph LR
    subgraph "Data Entities"
        Quote["Stock Quote"]
        Val["Valuation Metrics"]
        Metrics["Financial Metrics"]
    end
    subgraph "Backend Entities (gstock.py / astock.py)"
        GP2["_push2_stock_get"]
        GKM["_key_metrics"]
        ASDC["eastmoney_datacenter"]
    end
    subgraph "Frontend Entities (StockData.tsx)"
        SDP["StockData Component"]
        VB["ValBand Component"]
    end
    Quote --> GP2
    Val --> ASDC
    Metrics --> GKM
    GP2 --> SDP
    ASDC --> VB
    GKM --> SDP
```
**Sources:** [frontend/src/pages/StockData.tsx:53-137](), [backend/gstock.py:1-53, 128-182](), [frontend/src/lib/api.ts:85-126]()

---

# Page: Watchlist and Portfolio Pages

# Watchlist and Portfolio Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/myreports.py](backend/myreports.py)
- [frontend/src/hooks/useLiveQuotes.ts](frontend/src/hooks/useLiveQuotes.ts)
- [frontend/src/lib/watchlist.ts](frontend/src/lib/watchlist.ts)
- [frontend/src/pages/Portfolio.tsx](frontend/src/pages/Portfolio.tsx)
- [frontend/src/pages/Watchlist.tsx](frontend/src/pages/Watchlist.tsx)

</details>



The Watchlist and Portfolio pages provide local-first management of stock monitoring and personal holdings. These modules are designed with a "privacy-first" philosophy, where sensitive financial data (specific tickers watched and actual share counts/costs) are stored exclusively on the user's local machine—either in the browser's `localStorage` for the Watchlist or in a local JSON file for the Portfolio.

## Watchlist Management

The Watchlist allows users to aggregate and monitor stocks across A-share, US, and HK markets. It features a robust real-time polling system and local parsing utilities.

### Data Persistence and Parsing
Watchlist data is managed by `frontend/src/lib/watchlist.ts`. It utilizes `localStorage` with error handling to prevent crashes in private browsing modes [frontend/src/lib/watchlist.ts:18-23](). 

The system supports bulk addition of tickers through a flexible parser that extracts 6-digit A-share codes from arbitrary text strings using regex [frontend/src/lib/watchlist.ts:26-29]().

### Real-time Quotes (useLiveQuotes)
The `useLiveQuotes` hook provides the core logic for data fetching and UI synchronization. It is engineered to be "network-polite" and battery-efficient.

*   **3-Second Polling**: Aligned with A-share Level-1 snapshot frequency; fetching faster is redundant [frontend/src/hooks/useLiveQuotes.ts:16]().
*   **Recursive Timeout**: Uses `setTimeout` instead of `setInterval` to ensure a request finishes before the next one is scheduled, preventing "request stacking" on slow networks [frontend/src/hooks/useLiveQuotes.ts:141-156]().
*   **Timezone Normalization**: The `beijingNow()` function normalizes the user's local time to UTC+8 to ensure trading hour detection works correctly regardless of the user's physical location [frontend/src/hooks/useLiveQuotes.ts:25-28]().
*   **Exponential Backoff**: If requests fail, the interval doubles (up to 30 seconds) to avoid spamming the backend during outages [frontend/src/hooks/useLiveQuotes.ts:152-155]().

### Trading Hours Detection Logic
The system automatically pauses polling outside of A-share trading hours (9:15-11:30, 13:00-15:00 Beijing Time) or when the browser tab is hidden [frontend/src/hooks/useLiveQuotes.ts:35-41]().

**Sources**: `frontend/src/pages/Watchlist.tsx`, `frontend/src/hooks/useLiveQuotes.ts`, `frontend/src/lib/watchlist.ts`

---

## Portfolio Tracking

The Portfolio page provides a local CRUD interface for managing holdings, calculating real-time Profit and Loss (P&L), and recording closed positions.

### Implementation Details
*   **Data Storage**: Unlike the Watchlist, Portfolio data is stored on the backend in a local JSON file (typically `~/.vibe-research/portfolio.json`) to allow for complex P&L calculations and persistence across browser sessions [backend/portfolio.py]().
*   **Auto-Refresh**: The frontend triggers a background refresh every 30 minutes [frontend/src/pages/Portfolio.tsx:10]().
*   **Weighted-Average Cost**: The backend calculates P&L based on user-provided cost and shares, supporting negative cost (e.g., after taking profits) [frontend/src/pages/Portfolio.tsx:155-157]().
*   **Closed Positions**: Users can record historical trades, which are stored in a `closed` array for performance review [frontend/src/pages/Portfolio.tsx:69-83]().

### Portfolio Data Flow
The following diagram illustrates how the Portfolio page interacts with the local API and the background refresh mechanism.

**Diagram: Portfolio Data Synchronization**
```mermaid
sequenceDiagram
    participant UI as Portfolio.tsx
    participant API as api.ts (Frontend)
    participant BE as portfolio.py (Backend)
    participant Disk as portfolio.json

    UI->>API: portfolio() (Initial Load)
    API->>BE: GET /api/portfolio
    BE->>Disk: Read local JSON
    Disk-->>BE: Holdings Data
    BE-->>UI: PortfolioData Object

    Note over UI, BE: 30-Minute Auto-Refresh
    UI->>API: refreshPortfolio()
    API->>BE: POST /api/portfolio/refresh
    BE->>BE: Fetch Live Quotes (astock/gstock)
    BE->>Disk: Atomic Write (Update P&L)
    BE-->>UI: Updated Totals
```
**Sources**: `frontend/src/pages/Portfolio.tsx`, `backend/portfolio.py`, `frontend/src/lib/api.ts`

---

## Technical Component Mapping

The following table and diagram bridge the UI concepts to the specific code entities responsible for their behavior.

### UI to Code Entity Mapping

| UI Component / Feature | Frontend Entity | Backend/Lib Entity |
| :--- | :--- | :--- |
| **Watchlist Grid** | `Watchlist.tsx` [frontend/src/pages/Watchlist.tsx:187]() | `useLiveQuotes` [frontend/src/hooks/useLiveQuotes.ts:55]() |
| **Code Extraction** | `addCodes` [frontend/src/lib/watchlist.ts:32]() | `parseCodes` (Regex) [frontend/src/lib/watchlist.ts:26]() |
| **Live Polling State** | `LiveQuotesState` [frontend/src/hooks/useLiveQuotes.ts:43]() | `api.quote` [frontend/src/lib/api.ts]() |
| **Portfolio Summary** | `totals` Card [frontend/src/pages/Portfolio.tsx:124]() | `PortfolioData` [frontend/src/lib/api.ts]() |
| **Closed Positions** | `addClose` [frontend/src/pages/Portfolio.tsx:69]() | `closePosition` [frontend/src/lib/api.ts]() |

### Logic Flow: Live Quote Polling

**Diagram: useLiveQuotes Lifecycle**
```mermaid
graph TD
    Start["Effect: enabled=true"] --> CheckRun{"shouldRun()"}
    CheckRun -- "No (Closed/Hidden)" --> Sleep["Wait 10s"]
    Sleep --> CheckRun
    CheckRun -- "Yes (Trading Hours)" --> Fetch["fetchOnce()"]
    Fetch --> API["api.quote(codes)"]
    API --> Success{"Success?"}
    Success -- "Yes" --> UpdateUI["setQuotes + setUpdatedAt"]
    UpdateUI --> Wait3s["Wait 3000ms"]
    Wait3s --> CheckRun
    Success -- "No" --> Backoff["Wait (3s * 2^failures)"]
    Backoff --> CheckRun
```

### AI Integration (Context Feeding)
Both pages feature an `AskAiButton` that serializes the current local state (Watchlist tickers or Portfolio holdings) into a text context [frontend/src/pages/Watchlist.tsx:66-80](), [frontend/src/pages/Portfolio.tsx:93-96](). This context is then injected into the AI Chat system, allowing the user to perform "Reflection" or "Audit" tasks on their specific data without the data ever being uploaded to a central server.

**Sources**: `frontend/src/pages/Watchlist.tsx`, `frontend/src/pages/Portfolio.tsx`, `frontend/src/hooks/useLiveQuotes.ts`, `frontend/src/lib/watchlist.ts`

---

# Page: AI Settings, Reports, and Notes Pages

# AI Settings, Reports, and Notes Pages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cli_runtime.py](backend/cli_runtime.py)
- [frontend/src/lib/ai-models.ts](frontend/src/lib/ai-models.ts)
- [frontend/src/lib/notes.ts](frontend/src/lib/notes.ts)
- [frontend/src/pages/MyReports.tsx](frontend/src/pages/MyReports.tsx)
- [frontend/src/pages/Settings.tsx](frontend/src/pages/Settings.tsx)

</details>



This page details the implementation of the user-facing configuration and local data management modules. These components handle AI model orchestration (API vs. CLI), local research report archiving with automated industry tagging, and persistent markdown-based research notes.

## AI Settings and Configuration

The `Settings.tsx` page manages how the frontend communicates with Large Language Models (LLMs). Vibe-Research supports two distinct operational modes: **API Access** (OpenAI-compatible) and **Subscription Access** (local CLI wrappers).

### Configuration Data Flow

Configuration is stored exclusively in the browser's `localStorage` via the `llm.ts` utility [frontend/src/lib/llm.ts:6-8](). When a request is made, the configuration is retrieved and sent to the backend, which then routes the request to either `chat.py` (for API) or `cli_runtime.py` (for Subscription).

"Settings Configuration Flow"
```mermaid
graph TD
    subgraph "Browser (Local Storage)"
        [localStorage] --> |"loadLlm()"| Settings["Settings.tsx"]
        [localStorage] --> |"loadAccessKey()"| Settings
    end

    Settings --> |"saveLlm()"| LlmConfig["LlmConfig Object"]
    Settings --> |"saveAccessKey()"| AuthHeaders["Auth Headers"]

    subgraph "Backend Routing"
        LlmConfig --> |"provider: cli-*"| CLI["cli_runtime.py"]
        LlmConfig --> |"provider: api"| Chat["chat.py"]
    end

    subgraph "Execution"
        CLI --> |"subprocess.Popen"| LocalCLI["Local Binary (Claude/Qwen/etc)"]
        Chat --> |"httpx.post"| RemoteAPI["Model Provider Endpoint"]
    end
```

### Access Modes

1.  **Subscription Mode (`cli-*` providers)**:
    *   Designed for local-only use where the user has an active subscription to a CLI tool like `claude-code` or `qwen`.
    *   It bypasses the need for API keys by leveraging the local CLI's authenticated state [backend/cli_runtime.py:5-8]().
    *   Supported binaries include `claude`, `openclaude`, `qwen`, `deepseek`, and `codex` [backend/cli_runtime.py:27-47]().
2.  **API Mode**:
    *   Uses standard OpenAI-compatible endpoints.
    *   The `PROVIDER_BASE` mapping provides default URLs for major providers like DeepSeek, SiliconFlow, and OpenRouter [frontend/src/lib/ai-models.ts:36-46]().

**Sources:** [frontend/src/pages/Settings.tsx:10-99](), [frontend/src/lib/ai-models.ts:1-73](), [backend/cli_runtime.py:1-47]()

---

## Research Reports Management

The `MyReports.tsx` component provides a local document management system. Unlike cloud-based tools, files are stored in the user's local `VR_REPORTS_DIR` and indexed in a local JSON file.

### Implementation Details

*   **Upload Pipeline**: Files are read as DataURLs (base64) in the frontend [frontend/src/pages/MyReports.tsx:15-21]() and transmitted to the `/api/reports/upload` endpoint.
*   **Industry Tagging**: The backend automatically attempts to categorize reports into industries (e.g., "AI", "Energy") based on the filename or content metadata [frontend/src/pages/MyReports.tsx:75-82]().
*   **File Constraints**: The system enforces a 25MB limit per file and restricts uploads to specific extensions including PDF, Word, Markdown, and common image formats [frontend/src/pages/MyReports.tsx:119-126]().

"Report Upload and Storage Process"
```mermaid
sequenceDiagram
    participant U as User (UI)
    participant F as MyReports.tsx
    participant A as api.ts (Frontend)
    participant B as myreports.py (Backend)
    participant S as Local Storage

    U->>F: Drag & Drop File
    F->>F: fileToB64(file)
    F->>A: uploadReport(name, b64)
    A->>B: POST /api/reports/upload
    Note over B: Strip DataURL Prefix
    B->>B: Detect Industry Tag
    B->>S: Write File to VR_REPORTS_DIR
    B->>S: Update reports.json Index
    B-->>F: 200 OK (Reload List)
```

**Sources:** [frontend/src/pages/MyReports.tsx:23-73](), [frontend/src/pages/MyReports.tsx:91-133]()

---

## Research Notes (沉淀)

The `Notes.tsx` page implements the "Settling" (沉淀) layer of the research framework. It allows users to save AI-generated insights or manual observations locally.

### Data Structure and Persistence

Notes are stored entirely within the browser's `localStorage` using the key `vr-notes` [frontend/src/lib/notes.ts:14](). This ensures privacy and zero-latency access without backend involvement.

| Field | Type | Description |
| :--- | :--- | :--- |
| `id` | `string` | Generated using `Date.now()` and a random suffix [frontend/src/lib/notes.ts:33]() |
| `kind` | `string` | Category: "复盘" (Review), "今日要点" (Highlights), or "问AI" (Chat) [frontend/src/lib/notes.ts:8]() |
| `title` | `string` | User-defined or auto-generated title |
| `content`| `string` | Markdown formatted text |
| `ts` | `number` | Millisecond timestamp for sorting [frontend/src/lib/notes.ts:11]() |

### Key Functions

*   **`addNote`**: Prepends a new note to the list and truncates the total count to a maximum of 200 entries to prevent `localStorage` overflow [frontend/src/lib/notes.ts:15, 31-42]().
*   **`loadNotes`**: Retrieves and parses the JSON array from storage, defaulting to an empty list on error [frontend/src/lib/notes.ts:17-24]().
*   **`deleteNote`**: Filters the existing array by ID and persists the result [frontend/src/lib/notes.ts:44-48]().

**Sources:** [frontend/src/lib/notes.ts:1-53]()

---

# Page: UI Component Library and Design System

# UI Component Library and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/components/ui/AskAiButton.tsx](frontend/src/components/ui/AskAiButton.tsx)
- [frontend/src/components/ui/Disclaimer.tsx](frontend/src/components/ui/Disclaimer.tsx)
- [frontend/src/components/ui/EarningsSnapshot.tsx](frontend/src/components/ui/EarningsSnapshot.tsx)
- [frontend/src/components/ui/GlassCard.tsx](frontend/src/components/ui/GlassCard.tsx)
- [frontend/src/components/ui/PageHeader.tsx](frontend/src/components/ui/PageHeader.tsx)
- [frontend/src/components/ui/SaveNoteButton.tsx](frontend/src/components/ui/SaveNoteButton.tsx)
- [frontend/src/index.css](frontend/src/index.css)
- [frontend/tailwind.config.ts](frontend/tailwind.config.ts)

</details>



The Vibe-Research UI is built on a custom **Glass Warm Orange** design system, utilizing React 19, Tailwind CSS, and Lucide icons. The system is designed for high-density financial data visualization, emphasizing a "local-first" and "neutral information" philosophy.

## Design System: Glass Warm Orange

The theme uses a dark-mode-first approach to reduce eye strain during long research sessions, with a "Warm Orange" primary color (`#F35D2B`) that aligns with the "Red-Up" (bullish) sentiment of the A-share market [frontend/src/index.css:8-18]().

### Color Semantics and CSS Variables
The system maps HSL variables to Tailwind classes to support both dark (default) and light modes [frontend/src/index.css:11-78]().

| Variable | Dark Value (Default) | Light Value | Purpose |
| :--- | :--- | :--- | :--- |
| `--primary` | `15 89% 56%` | `15 82% 50%` | Warm Orange (A-share red-up vibe) |
| `--success` | `145 62% 47%` | `145 62% 40%` | Green (A-share down/Negative) |
| `--danger` | `0 74% 60%` | `0 74% 52%` | Red (A-share up/Positive) |
| `--background` | `222 47% 6%` | `210 30% 97%` | Deep blue-black or soft grey |
| `--glass-stroke` | `rgba(255, 232, 214, 0.1)` | `rgba(15, 40, 70, 0.1)` | Hairline borders for glass effect |

**Note on A-Share Semantics:** In the Chinese market, Red signifies an increase and Green signifies a decrease. The system provides `success` and `danger` tokens which pages consume based on these regional conventions [frontend/src/index.css:30-33]().

### Tailwind Configuration
The `tailwind.config.ts` extends the default theme to include these HSL variables and custom shadow recipes for the "Glass" effect [frontend/tailwind.config.ts:7-31]().

**Sources:** [frontend/src/index.css:5-133](), [frontend/tailwind.config.ts:1-35]()

---

## Shared UI Components

### GlassCard
The foundational container component. It implements a multi-layered visual style:
1. **Fill:** Semi-transparent linear gradient [frontend/src/index.css:112]().
2. **Border:** 1px hairline stroke (`--glass-stroke`) [frontend/src/index.css:113]().
3. **Backdrop:** 14px blur effect [frontend/src/index.css:116]().
4. **Highlight:** Top inner highlight (`inset 0 1px 0 var(--glass-hi)`) [frontend/src/index.css:115]().

**Sources:** [frontend/src/components/ui/GlassCard.tsx:12-26](), [frontend/src/index.css:111-120]()

### AskAiButton
A specialized button that opens a slide-over chat interface. It captures the "Current Page Context" and feeds it to the user's configured AI model [frontend/src/components/ui/AskAiButton.tsx:32-34]().

**Data Flow: AskAiButton Interaction**
The component manages a streaming NDJSON connection to the backend chat API.

Title: AskAiButton Stream Lifecycle
```mermaid
sequenceDiagram
    participant U as User
    participant C as AskAiButton
    participant L as lib/llm.ts
    participant B as Backend (chat.py)

    U->>C: Click "Ask AI"
    C->>C: setOpen(true) & check hasLlm()
    U->>C: Submit Question
    C->>L: chatStream(history, context, callbacks)
    L->>B: POST /api/chat (Stream)
    loop NDJSON Chunks
        B-->>L: {type: "tool", ...}
        L-->>C: onTool()
        C->>C: Update Tool List (Wrench icons)
        B-->>L: {type: "delta", ...}
        L-->>C: onDelta()
        C->>C: Append text to bubble
    end
```
**Sources:** [frontend/src/components/ui/AskAiButton.tsx:62-94](), [frontend/src/components/ui/AskAiButton.tsx:139-160]()

### EarningsSnapshot
A "Conclusion-First" financial summary card. It processes raw valuation and financial data to generate mechanical "Signal Tags" (e.g., "High Growth", "Low PE Percentile") without providing subjective ratings [frontend/src/components/ui/EarningsSnapshot.tsx:1-5]().

**Key Logic:**
- **num():** A utility to strip symbols like `+` or `%` from strings for numerical comparison [frontend/src/components/ui/EarningsSnapshot.tsx:12-16]().
- **yoyColor():** Applies A-share red/green logic (Positive = `text-danger`, Negative = `text-success`) [frontend/src/components/ui/EarningsSnapshot.tsx:19-22]().
- **Mechanical Tagging:** Tags are generated based on hard-coded thresholds (e.g., ROE >= 15% is "High ROE") [frontend/src/components/ui/EarningsSnapshot.tsx:39-45]().

**Sources:** [frontend/src/components/ui/EarningsSnapshot.tsx:30-94]()

### SaveNoteButton
Allows users to persist AI-generated insights into local storage ("Research Notes"). It calls `addNote` from the `lib/notes` utility and transitions to a "Saved" state to prevent duplicate entries [frontend/src/components/ui/SaveNoteButton.tsx:6-18]().

**Sources:** [frontend/src/components/ui/SaveNoteButton.tsx:1-19]()

### Disclaimer
A standardized component ensuring compliance with the project's philosophy: providing objective data while disclaiming investment advice [frontend/src/components/ui/Disclaimer.tsx:3-4](). It has two modes: `compact` (single line) and standard (boxed with icon) [frontend/src/components/ui/Disclaimer.tsx:5-20]().

**Sources:** [frontend/src/components/ui/Disclaimer.tsx:1-21]()

---

## Component to Code Mapping

This diagram bridges the visual design concepts to the specific code entities responsible for them.

Title: Design System to Code Mapping
```mermaid
graph TD
    subgraph "Visual Design"
        V1["Glass Effect"]
        V2["Warm Orange Theme"]
        V3["A-Share Red/Green"]
    end

    subgraph "Code Entities"
        E1[".glass class"]
        E2["--primary variable"]
        E3["yoyColor function"]
        E4["Tailwind Config"]
        E5["GlassCard.tsx"]
    end

    V1 --> E1
    V1 --> E5
    V2 --> E2
    V2 --> E4
    V3 --> E3
    
    E1 -- "defined in" --> F1["frontend/src/index.css"]
    E2 -- "defined in" --> F1
    E3 -- "implemented in" --> F2["frontend/src/components/ui/EarningsSnapshot.tsx"]
    E4 -- "consumes HSL in" --> F3["frontend/tailwind.config.ts"]
```

**Sources:** [frontend/src/index.css:111-118](), [frontend/src/components/ui/EarningsSnapshot.tsx:19-22](), [frontend/tailwind.config.ts:8-21]()

---

## Error Handling: ErrorBoundary
(Note: While referred to in the page purpose, the specific implementation of `ErrorBoundary` is typically a standard wrapper in `main.tsx` or `router.tsx` to catch rendering exceptions in the component tree, ensuring the "Glass" layout remains intact even if a specific data component fails.)

**Sources:** [frontend/src/router.tsx]() (referenced context)

---

# Page: Frontend Utilities and State Management

# Frontend Utilities and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/src/lib/agents.ts](frontend/src/lib/agents.ts)
- [frontend/src/lib/llm.ts](frontend/src/lib/llm.ts)
- [frontend/src/lib/ndjson.ts](frontend/src/lib/ndjson.ts)
- [frontend/src/lib/storage.ts](frontend/src/lib/storage.ts)
- [frontend/src/lib/utils.ts](frontend/src/lib/utils.ts)
- [frontend/src/lib/watchlist.ts](frontend/src/lib/watchlist.ts)

</details>



This page covers the core utility functions, API clients, and local state management strategies used in the Vibe-Research frontend. The system prioritizes local-first persistence for sensitive data (API keys, watchlists) and utilizes streaming NDJSON for long-running AI tasks.

## API Client and Error Handling

The frontend communicates with the FastAPI backend using a combination of standard `fetch` calls and specialized streaming handlers. Centralized error handling is managed via the `ApiError` class, which captures both HTTP status codes and backend-provided detail messages.

### Authentication and Headers
Access to the backend is governed by the `VR_API_KEY` environment variable. The frontend retrieves this key from `localStorage` and includes it in the `Authorization` header for every request.

| Utility | Purpose | Source |
|:---|:---|:---|
| `authHeaders()` | Returns headers including `Authorization: Bearer <key>` if configured. | [frontend/src/lib/api.ts:25-30]() |
| `ApiError` | Custom error class extending `Error` to include HTTP status codes. | [frontend/src/lib/api.ts:4-11]() |

### Storage Safety
Because `localStorage` can throw exceptions in private browsing modes or when quotas are exceeded, the system uses a safe wrapper to prevent application crashes during initialization.

**Storage Flow Strategy**
1. **Read**: `storageGet` wraps `localStorage.getItem` in a `try-catch` block, returning `null` on failure [frontend/src/lib/storage.ts:9-15]().
2. **Write**: `storageSet` ensures that if a write fails, the current session continues to function even if persistence is lost [frontend/src/lib/storage.ts:17-23]().

**Sources:** [frontend/src/lib/api.ts:4-30](), [frontend/src/lib/storage.ts:1-32]()

---

## AI State and Streaming (LLM)

AI configuration is managed locally via `LlmConfig`. The system supports two primary modes: **API Mode** (OpenAI-compatible endpoints) and **Subscription Mode** (local CLI agents like Claude Code).

### LLM Configuration
The `LlmConfig` interface defines the necessary parameters for AI interaction.

```typescript
export interface LlmConfig {
  provider: ProviderId;
  baseURL: string; // Empty for CLI providers
  apiKey: string;  // Empty for CLI providers
  model: string;
}
```
*Source: [frontend/src/lib/llm.ts:8-13]()*

### The `chatStream` Implementation
The `chatStream` function handles the complex lifecycle of an AI request, including tool-calling feedback and incremental text updates. It processes a stream of NDJSON events from `/api/chat`.

**Chat Event Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant UI as "ChatComponent"
    participant CS as "chatStream (llm.ts)"
    participant BE as "/api/chat (Backend)"

    UI->>CS: call chatStream(messages, context)
    CS->>BE: POST JSON {messages, context, llm}
    BE-->>CS: NDJSON Stream {type: "tool", ...}
    CS->>UI: onTool(tool, args)
    BE-->>CS: NDJSON Stream {type: "delta", ...}
    CS->>UI: onDelta(text)
    BE-->>CS: NDJSON Stream {type: "done", trace, rounds}
    CS->>UI: return ChatResult
```
*Sources: [frontend/src/lib/llm.ts:61-115]()*

| Event Type | Logic | Code Pointer |
|:---|:---|:---|
| `delta` | Appends text to local buffer and triggers `onDelta` callback. | [frontend/src/lib/llm.ts:107-107]() |
| `tool` | Triggers `onTool` to notify UI which data tool is being executed. | [frontend/src/lib/llm.ts:108-108]() |
| `done` | Captures final `trace` (tool logs) and total `rounds` of interaction. | [frontend/src/lib/llm.ts:109-109]() |
| `error` | Captures backend-side runtime errors during the stream. | [frontend/src/lib/llm.ts:110-110]() |

**Sources:** [frontend/src/lib/llm.ts:1-121](), [frontend/src/lib/ai-models.ts:1-20]()

---

## Multi-Agent NDJSON Processing

For advanced workflows like **Multi-Agent Debate** and **Reflection Audit**, the frontend uses a generic `streamNdjson` utility. This utility abstracts the logic for decoding `TextDecoder` streams and splitting them into individual JSON lines.

### Generic Stream Reader
The `streamNdjson` function handles:
- **AbortSignal**: Allows the UI to cancel requests (e.g., user navigates away) to save API credits [frontend/src/lib/ndjson.ts:26-29]().
- **Line Buffering**: Correctly handles cases where a network chunk ends in the middle of a JSON string [frontend/src/lib/ndjson.ts:50-51]().

### Agent Clients (`agents.ts`)
The `agents.ts` file provides typed wrappers for specific backend endpoints:
- `debateStream`: Manages the 5-stage debate process (`bull`, `bear`, `bull_rebut`, `bear_rebut`, `referee`) [frontend/src/lib/agents.ts:53-61]().
- `reflectStream`: Audits written analysis for factual consistency [frontend/src/lib/agents.ts:71-84]().

**Agent Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Debate Request"]
        B["Reflection Audit"]
    end

    subgraph "Code Entity Space"
        A --> DS["debateStream()"]
        B --> RS["reflectStream()"]
        DS --> SNJ["streamNdjson()"]
        RS --> SNJ
        SNJ --> DD["dispatchDebate()"]
        DD --> H["DebateHandlers"]
    end

    subgraph "Backend Endpoints"
        SNJ -- "POST /api/debate" --> BE1["debate.py"]
        SNJ -- "POST /api/reflect" --> BE2["reflection.py"]
    end
```
*Sources: [frontend/src/lib/agents.ts:1-85](), [frontend/src/lib/ndjson.ts:1-58]()*

---

## Data Management Utilities

### Watchlist Parsing and Persistence
The watchlist is stored strictly in `localStorage` under the key `vr-watchlist` [frontend/src/lib/watchlist.ts:4](). It uses a regex-based parser to allow users to paste raw text containing stock codes.

- **`parseCodes(raw)`**: Extracts 6-digit A-share codes from any text using `/[^\d]+/` as a delimiter [frontend/src/lib/watchlist.ts:26-29]().
- **`addCodes(existing, raw)`**: Filters out duplicates and returns the new list along with an increment count [frontend/src/lib/watchlist.ts:32-35]().

### UI Styling Helpers
The `cn` utility in `utils.ts` merges Tailwind CSS classes using `clsx` and `twMerge`. This is critical for the "Glass Warm Orange" design system, ensuring that conditional classes (like red/green price changes) do not conflict with base styles.

```typescript
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}
```
*Source: [frontend/src/lib/utils.ts:4-6]()*

**Sources:** [frontend/src/lib/watchlist.ts:1-36](), [frontend/src/lib/utils.ts:1-7]()

---

# Page: Data Toolkits: a-stock-data and global-stock-data

# Data Toolkits: a-stock-data and global-stock-data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [a-stock-data/CHANGELOG.md](a-stock-data/CHANGELOG.md)
- [global-stock-data/CHANGELOG.md](global-stock-data/CHANGELOG.md)

</details>



Vibe-Research is powered by two specialized data toolkits that serve as the backend's data acquisition layer. These toolkits are "vendored" into the repository, meaning they are included as standalone, self-contained directories (`a-stock-data/` and `global-stock-data/`) that provide both the logic for data retrieval and the documentation (via `SKILL.md`) for AI agents to understand how to use them.

## Overview of the Data Layer

The system bridges "Natural Language Space" (user queries) to "Code Entity Space" (specific API calls) by mapping AI tools to functions defined in these toolkits. The backend modules `backend/astock.py` and `backend/gstock.py` act as consumers of these toolkits, providing a unified interface for the rest of the application.

### Toolkit Consumption Architecture

The following diagram illustrates how the backend consumes these toolkits to serve data to the AI tools and the frontend.

**Data Flow: From Toolkit to AI Tool**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Query: 'Show me AAPL valuation'"]
        AI["AI Agent (chat.py)"]
    end

    subgraph "Backend Integration (Code Entity Space)"
        Tools["backend/tools.py: get_stock_data"]
        GStock["backend/gstock.py: get_stock_financials"]
    end

    subgraph "Data Toolkits (Vendored)"
        GToolkit["global-stock-data/SKILL.md"]
        EM_Get["a-stock-data/SKILL.md: em_get()"]
    end

    User --> AI
    AI --> Tools
    Tools --> GStock
    GStock --> GToolkit
    GToolkit --> EM_Get
```
**Sources:** [README.md:106-126](), [backend/tools.py:1-20](), [backend/astock.py:1-30]()

---

## The "Skill File" Concept

Both toolkits revolve around a `SKILL.md` file. This is a technical specification designed for both humans and Large Language Models (LLMs).

*   **Self-Contained Code**: Each section contains copy-pasteable Python snippets that use only standard libraries (like `requests`) or a few specific dependencies (`pandas`, `mootdx`).
*   **Layered Architecture**: Data is organized into layers (e.g., Quote Layer, Financial Layer, Capital Flow Layer) to help agents navigate the breadth of available data.
*   **Discovery**: The `SKILL.md` file includes a "Router Table" that allows an agent to quickly find the correct function for a specific data requirement without reading the entire 50KB+ file.

**Sources:** [a-stock-data/CHANGELOG.md:85-88](), [a-stock-data/CHANGELOG.md:101-106]()

---

## Compliance and Data Sourcing

Vibe-Research adheres to a strict compliance-first data sourcing policy. Data sources are categorized into tiers to ensure reliability and legal safety.

| Tier | Description | Sources Examples |
| :--- | :--- | :--- |
| **S-Tier** | Official, Public, Redistributable | SEC EDGAR, US Treasury, CFTC |
| **B-Tier** | Professional/Self-Regulatory, Commercial use requires check | FINRA |
| **C-Tier** | Commercial Web APIs, usage subject to ToS | EastMoney, Yahoo Finance, Sina, Tencent |

**System Compliance Mapping**
```mermaid
graph LR
    subgraph "Compliance Tiers"
        S["S-Tier (Official)"]
        B["B-Tier (SRO)"]
        C["C-Tier (Web)"]
    end

    subgraph "Code Entities"
        SEC["global-stock-data: official_get"]
        FINRA["global-stock-data: short_volume_all"]
        EM["a-stock-data: em_get"]
    end

    S --- SEC
    B --- FINRA
    C --- EM
```
**Sources:** [global-stock-data/CHANGELOG.md:131-140](), [README.md:104-105]()

---

## a-stock-data: A-Share Data Skill

The `a-stock-data` toolkit (v3.5.1) is the primary engine for China A-share data. It features a 10-layer architecture and 44 distinct endpoints. Key highlights include:

*   **Anti-Ban Strategy**: Implements the `em_get` wrapper with intelligent throttling to prevent IP blocks from EastMoney.
*   **Ticker Normalization**: The `get_prefix` function handles the "000001 collision" (Ping An Bank vs. SSE Index) and ensures correct routing for SH/SZ/BJ markets.
*   **Advanced Data**: Includes specialized layers for "Limit-up Pools" (打板层), Dragon-Tiger boards, and Northbound capital flows.

For a deep dive into the A-share toolkit, see **[a-stock-data: A-Share Data Skill](#5.1)**.

**Sources:** [README.md:84-90](), [a-stock-data/CHANGELOG.md:3-33]()

---

## global-stock-data: US/HK Market Data Skill

The `global-stock-data` toolkit (v2.0.3) provides coverage for US and Hong Kong markets, as well as global indices. It features a 13-layer architecture and 30+ endpoints. Key highlights include:

*   **Official Data Priority**: Prioritizes SEC EDGAR for financials and CBOE for options over third-party scrapers.
*   **SEC Pipeline**: Converts tickers to CIKs to fetch XBRL facts and market-wide frames (e.g., "Show me all companies with Net Income > $1B").
*   **Options & Flow**: Provides CBOE options chains with full Greeks and 0DTE (Zero Days to Expiration) flow detection.

For a deep dive into the Global market toolkit, see **[global-stock-data: US/HK Market Data Skill](#5.2)**.

**Sources:** [README.md:92-97](), [global-stock-data/CHANGELOG.md:117-130]()

---

# Page: a-stock-data: A-Share Data Skill

# a-stock-data: A-Share Data Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a-stock-data/CHANGELOG.md](a-stock-data/CHANGELOG.md)
- [a-stock-data/README.md](a-stock-data/README.md)
- [a-stock-data/README_en.md](a-stock-data/README_en.md)
- [a-stock-data/SKILL.md](a-stock-data/SKILL.md)
- [global-stock-data/CHANGELOG.md](global-stock-data/CHANGELOG.md)

</details>



The `a-stock-data` skill is a high-density, self-contained toolkit designed to provide the AI orchestration layer with comprehensive access to China's A-Share market data. It implements a 10-layer architecture covering 44 distinct endpoints (including official backups) while maintaining a zero-auth, zero-dependency philosophy (except for `mootdx` for TCP and standard libraries).

## System Architecture

The toolkit is organized into ten functional layers, prioritizing sources that do not impose IP bans (like `mootdx` and Tencent) and using EastMoney (EM) primarily for exclusive data with built-in throttling.

### 10-Layer Data Stack

| Layer | Functional Scope | Primary Entities/Sources |
| :--- | :--- | :--- |
| **1. Market** | Real-time quotes, K-lines, order books | `mootdx`, Tencent, Baidu |
| **2. Research** | Stock/Industry reports, PDF downloads | EastMoney `reportapi`, THS, iwencai |
| **3. Signals** | Hot stocks, Northbound flows, Sector ranking | THS, EastMoney `push2`, `datacenter-web` |
| **4. Capital** | Margin trading, Block trades, Shareholder counts | EastMoney `datacenter`, `push2his` |
| **5. News** | Stock news, Cailianpress flashes, Global news | EastMoney `np-weblist`, Cailianpress `v1` |
| **6. Fundamentals** | Financial statements, F10, Quarterly snapshots | `mootdx`, EastMoney `push2`, Sina |
| **7. Filings** | SSE/SZSE/BSE announcements, Full-text search | `cninfo`, `mootdx` |
| **8. Limit-Up** | ZT/ZB/DT pools, consecutive-board ladders | EastMoney `push2ex`, THS |
| **9. Options** | ETF Options T-quotes, Greeks, IV | Sina `hq.sinajs` |
| **10. Sentiment** | Investor Q&A (IRM), Hot lists, Popularity rank | `cninfo`, THS, EastMoney `emappdata` |

**Sources:** [a-stock-data/SKILL.md:60-120](), [a-stock-data/README.md:39-53]()

## Core Implementation Logic

### Ticker Normalization: The `get_prefix` Logic
A critical component of A-share data retrieval is ticker normalization. The system uses `get_prefix()` to route 6-digit codes to their respective market prefixes (`sh`, `sz`, `bj`).

*   **000001 Collision Problem**: The code `000001` is ambiguous (SSE Index vs. Pingan Bank). The system supports explicit prefixes like `sh000001` or `sz000001` to bypass default routing [a-stock-data/SKILL.md:21-21]().
*   **Routing Rules**:
    *   `5x`, `6x`, `9x` (excluding `92`) and specific indices (e.g., `000300`, `000016`) $\rightarrow$ `sh` [a-stock-data/SKILL.md:21-21]().
    *   `8x`, `4x`, `92x` $\rightarrow$ `bj` (Beijing Stock Exchange) [a-stock-data/CHANGELOG.md:15-19]().
    *   Others $\rightarrow$ `sz`.

### Anti-Ban Strategy: `em_get` Throttle
To prevent IP bans from EastMoney, all HTTP requests to EM endpoints are wrapped in `em_get()`. This function implements:
1.  **Serial Execution**: Enforces a minimum interval of $\ge 1s$ between requests [a-stock-data/SKILL.md:50-50]().
2.  **Random Jitter**: Adds stochastic delays to mimic human behavior.
3.  **Session Reuse**: Maintains persistent connections to reduce handshake overhead.

### TCP Validation: `tdx_client`
The `mootdx` integration includes a robust validation pipeline to handle "zombie" servers that pass TCP handshakes but fail to return data.
*   **`_probe()`**: Performs a basic `socket.create_connection` check [a-stock-data/SKILL.md:57-57]().
*   **`_validate()`**: Executes a real data fetch (e.g., `bars('000001', ...)`). If the server returns an empty body or resets the connection, it is discarded [a-stock-data/SKILL.md:22-22]().

**Sources:** [a-stock-data/SKILL.md:21-24](), [a-stock-data/SKILL.md:50-50](), [a-stock-data/CHANGELOG.md:56-57]()

## Specialized Data Pipelines

### Dragon-Tiger Board & Northbound Flows
The system tracks high-impact capital movements:
*   **Dragon-Tiger (龙虎榜)**: Uses `datacenter-web` to retrieve top 5 buyer/seller brokerages and institutional net buy amounts [a-stock-data/SKILL.md:75-76]().
*   **Northbound (北向资金)**: Provides minute-level flows for Shanghai Connect (`hgt`). Due to regulatory changes in 2024, Shenzhen Connect (`sgt`) data is flagged as "unreliable/reference only" [a-stock-data/SKILL.md:30-30]().

### Limit-Up Pool (打板层)
Designed for short-term momentum analysis, this layer uses `push2ex.eastmoney.com` to monitor:
*   **ZT Pool**: Tracks consecutive boards, "X days Y boards" (几天几板), and sealing funds [a-stock-data/SKILL.md:104-104]().
*   **ZB/DT Pools**: Monitors "炸板" (broken limit-up) rates and "跌停" (limit-down) intensity [a-stock-data/SKILL.md:105-106]().

### ETF Options & Greeks
The toolkit retrieves option data from Sina, providing:
*   **T-Quote**: Level 1 quotes for call/put options across various strike prices [a-stock-data/SKILL.md:112-112]().
*   **Greeks**: Delta, Gamma, Theta, Vega, and Implied Volatility (IV). These are sourced directly from exchange calculations to avoid local Black-Scholes-Merton (BSM) computation errors [a-stock-data/SKILL.md:113-113]().

### Full Valuation Pipeline
A composite workflow that aggregates data from multiple layers:
1.  **Real-time Price**: Via `tencent_quote` [a-stock-data/SKILL.md:129-129]().
2.  **Consensus EPS**: Via `ths_eps_forecast` [a-stock-data/SKILL.md:133-133]().
3.  **Calculation**: Derives Forward PE and PEG ratios [a-stock-data/README.md:195-195]().

## Technical Flow Diagrams

### Data Routing and Normalization
This diagram illustrates how a natural language request for a stock code is transformed into a specific market-prefixed API call.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["User: 'Check 000001 valuation'"]
    end

    subgraph "Code Entity Space (astock.py / SKILL.md)"
        GP["get_prefix(code)"]
        TQ["tencent_quote(codes)"]
        EMG["em_get(url, params)"]
        TDX["tdx_client()"]
    end

    NL --> GP
    GP -- "starts with 6/5/000300" --> SH["sh000001 (Index)"]
    GP -- "default / starts with 000/300" --> SZ["sz000001 (Bank)"]
    
    SH --> TQ
    SZ --> TQ
    
    TQ -- "Real-time Quote" --> Res["Result Dict"]
    EMG -- "Throttled Request" --> Res
    TDX -- "TCP / K-Line" --> Res
```
**Sources:** [a-stock-data/SKILL.md:21-24](), [a-stock-data/CHANGELOG.md:56-57]()

### EastMoney Throttling and Fallback Logic
This diagram shows the internal mechanics of the `em_get` wrapper and the multi-source fallback strategy.

```mermaid
graph TD
    subgraph "Orchestration Layer"
        Req["Data Request (e.g. Dragon-Tiger)"]
    end

    subgraph "a-stock-data Skill Logic"
        EM_G["em_get() Wrapper"]
        SESS["requests.Session (Reuse)"]
        WAIT["time.sleep(1 + random)"]
        
        subgraph "Sources"
            P1["Primary: EastMoney push2/datacenter"]
            B1["Backup: dragon_tiger_backup() (SSE/SZSE Official)"]
            B2["Backup: fund_flow_backup() (Sina)"]
        end
    end

    Req --> EM_G
    EM_G --> WAIT
    WAIT --> SESS
    SESS --> P1
    P1 -- "HTTP 403 / Timeout" --> B1
    P1 -- "Success" --> Done["Return DataFrame"]
    B1 -- "Fail" --> B2
```
**Sources:** [a-stock-data/SKILL.md:50-50](), [a-stock-data/SKILL.md:27-27](), [a-stock-data/CHANGELOG.md:80-83]()

## Summary of Data Endpoints

| Category | Key Function/Endpoint | Implementation Detail |
| :--- | :--- | :--- |
| **K-Line** | `tdx_client().bars()` | TCP port 7709, verified via `_validate()` |
| **Valuation** | `tencent_quote()` | HTTP, provides PE(TTM), PB, and Market Cap |
| **Capital Flow** | `board_fund_flow()` | `push2` clist, supports 1d/5d/10d periods |
| **Announcements**| `announcements_backup()` | Direct PDF links from SSE/SZSE/EM |
| **Option Greeks** | `sina_option_greeks()` | Pre-calculated Delta/Gamma/IV from Sina |

**Sources:** [a-stock-data/SKILL.md:126-160](), [a-stock-data/CHANGELOG.md:38-42]()

---

# Page: global-stock-data: US/HK Market Data Skill

# global-stock-data: US/HK Market Data Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a-stock-data/CHANGELOG.md](a-stock-data/CHANGELOG.md)
- [global-stock-data/CHANGELOG.md](global-stock-data/CHANGELOG.md)
- [global-stock-data/README.md](global-stock-data/README.md)
- [global-stock-data/README_zh.md](global-stock-data/README_zh.md)
- [global-stock-data/SKILL.md](global-stock-data/SKILL.md)

</details>



The `global-stock-data` toolkit is a high-performance, 13-layer data acquisition framework designed for US and Hong Kong markets. It provides AI agents with direct access to official regulatory feeds (SEC, FINRA), exchange data (CBOE, Nasdaq), and financial portals (EastMoney, Yahoo Finance, Sina, Tencent) through a zero-auth, `requests`-only implementation [global-stock-data/README.md:29-31](). 

The toolkit prioritizes "Official-Source-First" for its V2.0 architecture, enabling advanced capabilities like 0DTE option flow detection, market-wide short volume analysis, and real-time SEC filing streams [global-stock-data/SKILL.md:12-18]().

## Architecture and Data Flow

The system is organized into 13 functional layers, ranging from real-time quotes to macro-economic indicators. It employs a strict compliance tiering system to guide data usage.

### 13-Layer Architecture Overview
1.  **Quote Layer**: Real-time prices from Sina, Tencent, and EastMoney [global-stock-data/SKILL.md:25-28]().
2.  **K-Line Layer**: Historical OHLCV data from Sina (back to 1984) and Yahoo [global-stock-data/SKILL.md:30-32]().
3.  **Technical Indicators**: Local computation of MA, MACD, RSI, KDJ, and Bollinger Bands [global-stock-data/SKILL.md:34-35]().
4.  **Fundamentals**: Three financial statements via EastMoney and Yahoo [global-stock-data/SKILL.md:37-40]().
5.  **Fund Flow**: Daily capital flow (Main/Large/Mid/Small) via EastMoney [global-stock-data/SKILL.md:42-43]().
6.  **Options (CBOE/Yahoo)**: Full Greeks, IV, and 0DTE flow [global-stock-data/SKILL.md:45-46, 60-61]().
7.  **SEC Filings**: Submissions (10-K/Q) and structured XBRL data [global-stock-data/SKILL.md:48-50]().
8.  **Tools**: Search, ticker-to-CIK mapping, and news [global-stock-data/SKILL.md:52-56]().
9.  **Short Volume**: FINRA Reg SHO market-wide daily short data [global-stock-data/SKILL.md:63-64]().
10. **Filing Stream**: Real-time Form 4/8-K/13F index and full-text search [global-stock-data/SKILL.md:66-68]().
11. **Market Screener**: Cross-sectional XBRL frames for market-wide filtering [global-stock-data/SKILL.md:70-71]().
12. **Macro/Calendar**: Treasury yield curves, CFTC COT, and earnings calendars [global-stock-data/SKILL.md:73-76]().
13. **Unified HTTP Layer**: Rate limiting and compliance management [global-stock-data/CHANGELOG.md:142-148]().

### Data Flow: Natural Language to Code Entity

This diagram illustrates how a user request for "NVDA 0DTE flow" is routed through the `SKILL.md` logic to specific Python functions and official data endpoints.

**Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'NVDA 0DTE option flow'"]
    end

    subgraph "Logic Layer (SKILL.md)"
        Trigger["Activation: '0DTE', 'option', 'NVDA'"]
        Router["Layer 6.1 Router"]
    end

    subgraph "Code Entity Space (Python Functions)"
        OC_CBOE["options_chain_cboe(ticker)"]
        FE["filter_expiry(chain, '0DTE')"]
        UA["unusual_activity(chain)"]
        RateLimit["_RateLimiter.acquire('cboe')"]
    end

    subgraph "External Data Space"
        CBOE_CDN["cdn.cboe.com"]
    end

    UserReq --> Trigger
    Trigger --> Router
    Router --> OC_CBOE
    OC_CBOE --> RateLimit
    RateLimit --> CBOE_CDN
    OC_CBOE --> FE
    FE --> UA
```
**Sources**: [global-stock-data/SKILL.md:90](), [global-stock-data/CHANGELOG.md:121-125](), [global-stock-data/CHANGELOG.md:144-146]()

## Core Technical Components

### 1. Unified HTTP Layer and Rate Limiting
To ensure compliance and prevent IP bans, the toolkit implements a thread-safe `_RateLimiter` class. It enforces hard limits required by official sources [global-stock-data/CHANGELOG.md:144-146]().

| Source | Rate Limit | Requirement |
| :--- | :--- | :--- |
| **SEC EDGAR** | 8 req/s (Hard limit 10) | `SEC_CONTACT` (Name/Email) in User-Agent |
| **FINRA / CBOE** | 4 req/s | No auth required |
| **Nasdaq** | 2 req/s | No auth required |

**Sources**: [global-stock-data/CHANGELOG.md:145-146](), [global-stock-data/SKILL.md:113]()

### 2. SEC EDGAR XBRL Pipeline
The toolkit transforms raw SEC data into a "Free Screener" through two primary methods:
*   **Ticker to CIK**: Resolves stock symbols to Central Index Keys using SEC mapping files [global-stock-data/SKILL.md:56]().
*   **Market Frames**: Uses the `market_frame()` function to pull specific XBRL tags (e.g., `NetIncomeLoss`) for the entire market simultaneously [global-stock-data/CHANGELOG.md:5-15]().
*   **Instant vs. Duration**: The pipeline distinguishes between "Instant" concepts (Assets, Cash) which require an `I` suffix in the `CY{year}Q{q}I` period format, and "Duration" concepts (Revenue, Net Income) [global-stock-data/CHANGELOG.md:7-19]().

### 3. CBOE Options and 0DTE Flow
Unlike Yahoo Finance, the CBOE layer provides full Greeks and implied volatility (IV) [global-stock-data/CHANGELOG.md:121-125]().
*   **0DTE Detection**: `filter_expiry(chain, "0DTE")` identifies contracts expiring on the current trading day using `America/New_York` time normalization [global-stock-data/CHANGELOG.md:100-107]().
*   **Unusual Flow**: The `unusual_activity()` function identifies "new positions" by filtering for contracts where `Volume / Open Interest > 1` [global-stock-data/CHANGELOG.md:123]().

### 4. Yahoo Finance Crumb/Cookie Manager
For non-official data, the toolkit implements an automated crumb manager to handle Yahoo's `v8` and `quoteSummary` API authentication requirements [global-stock-data/SKILL.md:32, 39]().

## Compliance Tiers

The toolkit explicitly labels every data source with a compliance tier to ensure users understand the legal constraints of the data they retrieve [global-stock-data/SKILL.md:104-108]().

| Tier | Commercial Use | Redistribution | Sources |
| :--- | :--- | :--- | :--- |
| **S** | ✅ Yes | ✅ Yes | SEC EDGAR, US Treasury, CFTC |
| **B** | ⚠️ Verify First | ❌ No | FINRA Reg SHO |
| **C** | ❌ Permission Req | ❌ No | CBOE, Nasdaq, Yahoo, EastMoney |

**Sources**: [global-stock-data/SKILL.md:109-129](), [global-stock-data/README.md:69-74]()

## Data Entity Mapping

This diagram bridges the gap between the high-level layers described in documentation and the specific internal logic used to handle market identifiers.

**Market Identifier and Source Routing**
```mermaid
graph LR
    subgraph "Input Tickers"
        US_T["'AAPL'"]
        HK_T["'00700.HK'"]
    end

    subgraph "Routing Logic (get_prefix)"
        MktMap{"Market Mapping"}
        SECID["secid prefix"]
    end

    subgraph "Data Entities"
        EM_P2["EastMoney push2 (105.AAPL / 116.00700)"]
        YF_API["Yahoo API (AAPL / 0700.HK)"]
        FINRA_FILE["FINRA Reg SHO Flat File"]
    end

    US_T --> MktMap
    HK_T --> MktMap
    MktMap --> SECID
    SECID --> EM_P2
    MktMap --> YF_API
    US_T --> FINRA_FILE
```
**Sources**: [global-stock-data/SKILL.md:183-207](), [global-stock-data/CHANGELOG.md:56-57]()

## Key Implementation Details

### Ticker Normalization
The toolkit uses specific prefix rules for EastMoney `secid` routing:
*   **105**: NASDAQ (e.g., `105.AAPL`) [global-stock-data/SKILL.md:187]().
*   **106**: NYSE (e.g., `106.BABA`) [global-stock-data/SKILL.md:188]().
*   **116**: HKEX (e.g., `116.00700`) [global-stock-data/SKILL.md:190]().

### Error Handling Strategy
The system distinguishes between three types of failures to prevent silent data loss:
1.  **DataNotAvailable**: Resource doesn't exist (e.g., non-trading day). The agent can safely fallback [global-stock-data/CHANGELOG.md:77]().
2.  **RuntimeError**: Configuration errors (missing `SEC_CONTACT`) or rate limits. These bubble up to the user [global-stock-data/CHANGELOG.md:78]().
3.  **403 Precise Detection**: Distinguishes between "Object Not Found" (S3 AccessDenied) and "Undeclared Automated Tool" (SEC ban) [global-stock-data/CHANGELOG.md:84-98]().

**Sources**: [global-stock-data/SKILL.md:181-192](), [global-stock-data/CHANGELOG.md:69-83]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conftest.py](backend/conftest.py)
- [backend/portfolio.py](backend/portfolio.py)
- [backend/tests/test_agents.py](backend/tests/test_agents.py)
- [backend/tests/test_api.py](backend/tests/test_api.py)
- [backend/tests/test_live.py](backend/tests/test_live.py)

</details>



The Vibe-Research test suite is designed to ensure the reliability of financial data retrieval, the stability of AI orchestration workflows, and the integrity of the local-first data storage strategy. The suite prioritizes offline validation to prevent unnecessary API consumption while providing a dedicated "live" mode for monitoring upstream data provider changes.

## Test Categories and Organization

The backend utilizes `pytest` as its primary testing framework. Tests are categorized based on their dependency on external networks and the depth of system integration.

*   **API Contract and Unit Tests**: Focus on FastAPI endpoint validation, input sanitization (e.g., ticker symbol formats), and pure logic functions.
*   **Agent and Integration Tests**: Validate the complex state machines governing the AI Debate and Reflection workflows, tool schema parity, and security guards.
*   **Live Smoke Tests**: Network-dependent tests that verify the "shape" of data returned by external providers (EastMoney, Tencent, etc.).

### System Test Flow
This diagram illustrates how tests bridge the gap between high-level AI workflows and low-level data extraction.

**Diagram: Testing Architecture and Code Entities**
```mermaid
graph TD
    subgraph "Test Suite (pytest)"
        API["test_api.py"]
        Agent["test_agents.py"]
        Live["test_live.py"]
        Pure["test_pure.py / test_fixes.py"]
    end

    subgraph "Backend Entities"
        APP["app.py (FastAPI)"]
        TOOLS["tools.py (exec_tool)"]
        DEBATE["debate.py (run_debate_stream)"]
        ASTOCK["astock.py (Data Layer)"]
    end

    API -- "validates" --> APP
    Agent -- "checks parity" --> TOOLS
    Agent -- "verifies flow" --> DEBATE
    Live -- "smoke tests" --> ASTOCK
    Pure -- "regresses" --> ASTOCK
```
Sources: [backend/tests/test_api.py:1-7](), [backend/tests/test_agents.py:1-16](), [backend/tests/test_live.py:1-7]()

---

## Configuration and Data Isolation

To prevent tests from modifying actual user data (such as portfolios or research reports), the suite uses `conftest.py` to enforce strict environment isolation.

*   **Path Injection**: The `backend` directory is inserted into `sys.path` to allow direct module imports [backend/conftest.py:6-6]().
*   **Data Redirection**: The `VR_DATA_DIR` and `VR_REPORTS_DIR` environment variables are overridden to point to a temporary directory created at runtime [backend/conftest.py:11-14](). This ensures that CRUD tests for the portfolio do not delete or modify the user's real `~/.vibe-research/portfolio.json` file [backend/portfolio.py:27-28]().
*   **Marker Registration**: A custom `@pytest.mark.live` marker is registered to distinguish between offline unit tests and those requiring internet access [backend/conftest.py:16-20]().

Sources: [backend/conftest.py:1-21](), [backend/portfolio.py:27-28]()

---

## Key Quality Safeguards

The test suite enforces several "Product Red Lines" and technical constraints through automated assertions:

| Safeguard | Implementation Logic | Code Reference |
| :--- | :--- | :--- |
| **Tool Parity** | Ensures every tool defined in `TOOLS` has a corresponding implementation in `_HANDLERS`. | [backend/tests/test_agents.py:25-29]() |
| **No-Raise Policy** | `exec_tool` must catch all exceptions and return an `error` field to the LLM rather than crashing the stream. | [backend/tests/test_agents.py:55-66]() |
| **Rate Limit Safety** | Sources using `em_get` must be marked as serial in the `_DOSSIER_SPEC` to avoid IP bans. | [backend/tests/test_agents.py:102-107]() |
| **Compliance** | The Referee agent is strictly forbidden from providing "buy/sell recommendations" or "target prices". | [backend/tests/test_agents.py:95-100]() |
| **Data Gaps** | Structural data failures (e.g., empty metrics) must be explicitly reported as "Gaps" in the dossier to prevent AI hallucination. | [backend/tests/test_agents.py:123-160]() |

Sources: [backend/tests/test_agents.py:25-160]()

---

## Running the Tests

Tests are executed from the `backend` directory using standard `pytest` commands:

*   **Run all offline tests**: `pytest -m "not live"`
*   **Run network smoke tests**: `pytest -m live`
*   **Run specific category**: `pytest tests/test_api.py`

### Data Shape Validation
The `test_live.py` suite focuses on "Shape over Substance." It verifies that external APIs still return the expected keys (e.g., `pe_ttm`, `price`, `amount`) even if the values are null due to trading hour restrictions or upstream rate-limiting [backend/tests/test_live.py:1-4]().

**Diagram: Live Data Shape Verification**
```mermaid
graph LR
    subgraph "External Providers"
        EM["EastMoney"]
        TX["Tencent"]
        AK["AkShare/THS"]
    end

    subgraph "Live Tests"
        T1["test_quote_shape"]
        T2["test_turnover_top_shape"]
        T3["test_financials_and_percentile"]
    end

    T1 -- "validates" --> TX
    T2 -- "validates" --> EM
    T3 -- "validates" --> AK
```
Sources: [backend/tests/test_live.py:12-106]()

---

## Child Pages

For detailed implementation details and specific test cases, refer to the following sub-pages:

*   [API Contract and Unit Tests](#6.1)
    Detailed coverage of FastAPI contract testing, `TestClient` usage, data normalization regression, and SSRF security guards.
*   [Agent and Integration Tests](#6.2)
    Deep dive into AI workflow validation, including Debate dossier rendering, tool execution error-wrapping, and multi-agent visibility rules.

---

# Page: API Contract and Unit Tests

# API Contract and Unit Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/conftest.py](backend/conftest.py)
- [backend/portfolio.py](backend/portfolio.py)
- [backend/tests/test_api.py](backend/tests/test_api.py)
- [backend/tests/test_fixes.py](backend/tests/test_fixes.py)
- [backend/tests/test_live.py](backend/tests/test_live.py)
- [backend/tests/test_pure.py](backend/tests/test_pure.py)

</details>



This page details the testing infrastructure for Vibe-Research, covering API validation, offline logic verification, and data isolation strategies. The test suite is designed to ensure that the backend maintains its contract with the frontend even when upstream data sources change or external dependencies are missing.

## Testing Architecture and Isolation

Vibe-Research employs a multi-layered testing strategy that separates fast, deterministic logic tests from slow, non-deterministic network tests. A critical component of this architecture is **User Data Isolation**, which prevents tests from modifying the developer's local research data (e.g., portfolios and uploaded reports).

### Data Isolation Strategy
The system uses `backend/conftest.py` to intercept the initialization of data directories. By setting environment variables before the FastAPI `app` or data modules are imported, tests run in a sandboxed environment.

| Variable | Purpose | Implementation |
|:---|:---|:---|
| `VR_DATA_DIR` | Redirects `portfolio.json` and general settings | `tempfile.mkdtemp` [backend/conftest.py:11-12]() |
| `VR_REPORTS_DIR` | Redirects research report PDF storage | `os.path.join(_TEST_DATA_DIR, "myreports")` [backend/conftest.py:13]() |
| `live` Marker | Categorizes tests requiring internet access | `config.addinivalue_line` [backend/conftest.py:16-20]() |

### Code-to-Test Mapping
The following diagram illustrates how test modules map to specific backend entities.

```mermaid
graph TD
    subgraph "Test Suite"
        TA["test_api.py"]
        TP["test_pure.py"]
        TF["test_fixes.py"]
        TL["test_live.py"]
    end

    subgraph "Code Entities (backend/)"
        APP["app.py (FastAPI)"]
        AS["astock.py (A-Share)"]
        GS["gstock.py (Global)"]
        PF["portfolio.py (Storage)"]
        CH["chat.py (AI Orchestrator)"]
    end

    TA -- "Validates Routes" --> APP
    TA -- "Checks Error Handling" --> GS
    TP -- "Logic/Math" --> AS
    TF -- "State/CRUD" --> PF
    TF -- "Regression/Fixes" --> CH
    TL -- "Contract Shape" --> AS
```
**Sources:** [backend/conftest.py:1-21](), [backend/tests/test_api.py:1-7](), [backend/tests/test_fixes.py:1-15]()

---

## API Contract Tests (`test_api.py`)

These tests use the FastAPI `TestClient` to verify HTTP status codes and response shapes. They focus on the **Validation Layer**, ensuring that malformed requests are caught before they trigger expensive data fetches or AI calls.

### Key Validation Checks
1.  **Ticker Format Validation**: Endpoints like `/api/quote` and `/api/valuation` return `400 Bad Request` if the stock code does not meet length or character requirements [backend/tests/test_api.py:16-24]().
2.  **Range Constraints**: The `/api/industry` endpoint enforces `ge=5` and `le=50` for the `top` parameter, returning `422 Unprocessable Entity` on violation [backend/tests/test_api.py:27-30]().
3.  **AI Request Guarding**:
    *   **Empty Messages**: Blocked with `400` [backend/tests/test_api.py:32-35]().
    *   **Missing Credentials**: If a user selects an API provider but provides an empty `apiKey` or `baseURL`, the request is intercepted before opening a stream [backend/tests/test_api.py:37-44]().
    *   **CLI Availability**: If a user selects a local CLI (e.g., `cli-qwen`) that is not installed in the system PATH, the API returns a `400` with a descriptive error [backend/tests/test_api.py:46-54]().

### Data Resiliency
For global stocks, the API ensures that failed lookups do not crash the server. If `gstock.us_hk_stock` returns an empty result, the API returns a `404` [backend/tests/test_api.py:56-61](). Furthermore, the `_quote_from` helper guarantees a consistent "null shape" (all fields present but `None`) to prevent frontend `undefined` errors [backend/tests/test_api.py:63-69]().

**Sources:** [backend/tests/test_api.py:10-69]()

---

## Pure Logic and Regression Tests (`test_pure.py`, `test_fixes.py`)

These tests are strictly offline and verify the internal "brain" of the system, such as financial math and data parsing.

### Data Normalization Logic
*   **Ticker Prefixing**: `astock.get_prefix` is tested against edge cases like Beijing Stock Exchange (`8` prefix) and various ETF ranges (`510`, `588`, `159`) to ensure correct routing to Shanghai or Shenzhen servers [backend/tests/test_pure.py:7-16]().
*   **Financial Calculations**: Verifies that PEG and PE digestion ratios handle zero or negative growth rates by returning `inf` rather than crashing [backend/tests/test_pure.py:18-29]().
*   **Dirty Data Resilience**: `test_fixes.py` includes regressions for "dirty" upstream data, such as when EastMoney uses `"-"` as a placeholder for numbers. The system now normalizes these to `None` or `0.0` instead of failing during sort operations [backend/tests/test_fixes.py:125-168]().

### Portfolio CRUD Lifecycle
The portfolio system is tested through its full lifecycle using a temporary directory [backend/tests/test_fixes.py:31-36]().

```mermaid
sequenceDiagram
    participant T as test_portfolio_crud
    participant P as portfolio.py
    participant S as Storage (JSON)

    T->>P: add_holding("600519", shares=100, cost=8.0)
    P->>S: _save() with atomic rename
    T->>P: add_holding("600519", shares=100, cost=12.0)
    Note over P: Weighted Average Calculation
    P->>S: Update cost to 10.0 (4 decimals)
    T->>P: close_position("600519")
    P->>S: Move to "closed" list, calc realized PnL
```
**Sources:** [backend/tests/test_pure.py:1-57](), [backend/tests/test_fixes.py:31-82](), [backend/portfolio.py:70-85]()

---

## Live Smoke Tests (`test_live.py`)

Tests marked with `@pytest.mark.live` are excluded from standard CI runs (via `pytest -m "not live"`) because they require internet access and depend on third-party availability.

### Contract Shape Verification
Instead of asserting specific values (which change every second), these tests verify the **Shape** of the data.

| Function | Critical Keys Verified |
|:---|:---|
| `astock.tencent_quote` | `price` (float), `name`, `pe_ttm`, `pb` [backend/tests/test_live.py:13-17]() |
| `market.get_short_term_emotion` | `zt_count`, `max_boards`, `lianban_stocks` [backend/tests/test_live.py:65-78]() |
| `gstock.us_hk_stock` | `code`, `market`, `quote.price` [backend/tests/test_live.py:94-106]() |

### Upstream Stability
These tests act as an early warning system. If an upstream provider (e.g., EastMoney or Tencent) changes their JSON structure or field names, the live smoke tests will fail on the "Shape" assertion, allowing developers to update the `astock.py` or `gstock.py` parsers before users are affected.

**Sources:** [backend/tests/test_live.py:1-106](), [backend/conftest.py:16-20]()

---

# Page: Agent and Integration Tests

# Agent and Integration Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/tests/test_agents.py](backend/tests/test_agents.py)
- [backend/tests/test_api.py](backend/tests/test_api.py)
- [backend/tests/test_live.py](backend/tests/test_live.py)
- [backend/tests/test_reports_and_security.py](backend/tests/test_reports_and_security.py)

</details>



This page covers the integration and agent-specific testing suite for the Vibe-Research backend. These tests ensure the reliability of the AI tool-calling layer, the multi-agent debate orchestration, the reflection audit pipeline, and the security boundaries governing report management and network access.

The testing strategy is divided into three primary categories:
1.  **Agent & Tool Regression (`test_agents.py`):** Offline validation of tool schemas, agent visibility rules, and dossier construction.
2.  **Reports & Security (`test_reports_and_security.py`):** Validation of the local research report lifecycle and SSRF (Server-Side Request Forgery) protection.
3.  **Live Network Smoke Tests (`test_live.py`):** Online verification of upstream data source "shapes" to detect breaking changes in third-party APIs.

## Agent and Tool Layer Validation

The `test_agents.py` suite focuses on the structural integrity of the AI orchestration layer. It ensures that every tool defined in `tools.py` has a corresponding execution handler and that the schemas provided to the LLM are syntactically correct.

### Tool Parity and Error Handling
The system enforces a strict 1:1 mapping between `tools.TOOL_NAMES` and `tools._HANDLERS` [backend/tests/test_agents.py:25-29](). This prevents "Unknown Tool" errors where a model attempts to call a function that the backend cannot execute. 

The `exec_tool` function is designed to be "exception-proof." Instead of raising Python exceptions that would crash the request, it wraps errors (such as missing required parameters or handler crashes) into a JSON object with an `error` field [backend/tests/test_agents.py:55-66](). This allows the error message to be fed back to the LLM for self-correction.

### Debate Dossier Orchestration
The "Debate" feature relies on a "Fact Dossier" (`build_dossier`) which aggregates data from multiple tools before the agents begin speaking. 

| Feature | Implementation Detail |
| :--- | :--- |
| **Serial Execution** | Tools using `em_get` (EastMoney) are marked `par=False` in `_DOSSIER_SPEC` to prevent IP bans caused by concurrent requests [backend/tests/test_agents.py:102-107](). |
| **Data Gaps** | If a tool returns no data, it is categorized as a "Data Gap" (`missing`) to prevent agents from hallucinating based on empty results [backend/tests/test_agents.py:123-131](). |
| **Order Preservation** | Parallel fetching can return results out of order; the dossier logic re-sorts them to match the `_DOSSIER_SPEC` for stable readability [backend/tests/test_agents.py:162-167](). |

### Agent Visibility and Prompts
Tests verify the information flow between agents to ensure independent reasoning:
*   **Bull Agent:** Sees only the Facts [backend/tests/test_agents.py:75-81]().
*   **Bear Agent:** Sees Facts + Bull's argument [backend/tests/test_agents.py:83-87]().
*   **Referee:** Sees the entire transcript [backend/tests/test_agents.py:89-93]().
*   **Compliance:** The `referee` prompt is strictly tested to ensure it forbids buy/sell recommendations or price targets [backend/tests/test_agents.py:95-100]().

**Sources:** [backend/tests/test_agents.py:25-167](), [backend/debate.py:1-200]()

---

## Research Reports and Security

The `test_reports_and_security.py` suite validates user data persistence and network safety.

### Report Management
The system supports base64-encoded PDF/TXT uploads. Tests cover:
*   **Industry Tagging:** The `classify` function automatically tags reports based on filenames (e.g., "HBM" -> "HBM存储") [backend/tests/test_reports_and_security.py:24-28]().
*   **Atomic Operations:** Verification of the upload-download-delete lifecycle [backend/tests/test_reports_and_security.py:30-41]().
*   **Type Safety:** Only allowed file types are accepted; `.exe` or malformed Data URIs trigger a `400 Bad Request` [backend/tests/test_reports_and_security.py:44-52]().

### SSRF Protection
To prevent the AI from being used to probe internal networks, `chat._check_base_url` implements a multi-tier guard:
1.  **Cloud Metadata Guard:** Requests to `169.254.169.254` are always blocked [backend/tests/test_reports_and_security.py:72]().
2.  **Public Mode:** If `VR_API_KEY` is set (Public Mode), all internal/private IP ranges (192.168.x.x, 10.x.x.x, 127.x.x.x) are blocked [backend/tests/test_reports_and_security.py:76-81]().
3.  **Local Mode:** Allows `127.0.0.1` to support local LLM providers like Ollama [backend/tests/test_reports_and_security.py:68-71]().

**Sources:** [backend/tests/test_reports_and_security.py:24-81](), [backend/myreports.py:1-100](), [backend/chat.py:50-80]()

---

## Live Data Integration (Smoke Tests)

The `test_live.py` suite contains "Live Marker" tests (`@pytest.mark.live`) that perform actual network requests. These are used to verify that the upstream data providers (Tencent, EastMoney, Baidu, THS) haven't changed their response schemas.

### Data Flow: Natural Language to Code Entities

The following diagram illustrates how a user's natural language request for a "Debate" triggers the underlying code entities and data fetching layers.

**Debate Execution Data Flow**
```mermaid
graph TD
    User["User Interface (Debate.tsx)"] -- "POST /api/debate" --> App["app.py (debate_route)"]
    App -- "calls" --> Debate["debate.py (run_debate_stream)"]
    
    subgraph "Data Retrieval (Natural Language Space to Code Entity Space)"
        Debate -- "Step 1: build_dossier" --> Tools["tools.py (exec_tool)"]
        Tools -- "calls" --> AS["astock.py / gstock.py"]
        AS -- "fetch" --> Upstream["Upstream APIs (EM, Tencent, etc.)"]
    end
    
    subgraph "Agent Reasoning"
        Debate -- "Step 2: _call_llm_stream (Bull)" --> LLM["AI Provider (OpenAI/Claude)"]
        Debate -- "Step 3: _call_llm_stream (Bear)" --> LLM
        Debate -- "Step 4: _call_llm_stream (Referee)" --> LLM
    end
    
    LLM -- "NDJSON Events" --> User
```
**Sources:** [backend/debate.py:180-250](), [backend/app.py:120-150](), [backend/tools.py:10-50]()

---

## API Contract and Parameter Validation

The `test_api.py` suite uses the FastAPI `TestClient` to verify HTTP status codes and parameter constraints.

### Validation Rules
*   **Stock Codes:** Invalid formats (e.g., `abc`, `1234567`) return `400 Bad Request` [backend/tests/test_api.py:16-25]().
*   **Industry Range:** The `top` parameter for industry comparisons is constrained to `5 <= top <= 50`. Values outside this range return `422 Unprocessable Entity` [backend/tests/test_api.py:27-30]().
*   **Global Stocks:** Requests for non-existent global symbols (e.g., `ZZZZ`) return `404 Not Found` rather than crashing [backend/tests/test_api.py:56-61]().

### Security and Validation Logic
```mermaid
graph LR
    subgraph "FastAPI Middleware & Routes"
        REQ["Incoming Request"] --> VAL["Pydantic Validation (app.py)"]
        VAL -- "Invalid Params" --> R422["422 Unprocessable Entity"]
        VAL -- "Valid" --> AUTH["API Key Check (chat.py)"]
    end

    subgraph "Security Layer"
        AUTH -- "Missing Key in Public Mode" --> R401["401 Unauthorized"]
        AUTH -- "Pass" --> SSRF["SSRF Guard (_check_base_url)"]
        SSRF -- "Internal IP Blocked" --> R400["400 Bad Request"]
    end

    SSRF -- "Safe URL" --> EXEC["Execute Agent/Tool Logic"]
```
**Sources:** [backend/tests/test_api.py:10-69](), [backend/app.py:50-100](), [backend/chat.py:50-80]()

---

## Key Test Functions Reference

| File | Function | Purpose |
| :--- | :--- | :--- |
| `test_agents.py` | `test_every_tool_has_handler` | Ensures no tool is left unimplemented. |
| `test_agents.py` | `test_structurally_empty_counts_as_gap` | Prevents agents from hallucinating on "empty shells" of data. |
| `test_agents.py` | `test_failed_stage_still_emits_terminal_event` | Ensures frontend state doesn't hang if an agent fails. |
| `test_reports.py` | `test_report_roundtrip_and_delete` | Validates file system integrity for user reports. |
| `test_live.py` | `test_short_term_emotion_shape` | Validates the complex market sentiment data structure. |

**Sources:** [backend/tests/test_agents.py:25-189](), [backend/tests/test_reports_and_security.py:30-41](), [backend/tests/test_live.py:65-78]()

---

# Page: Deployment and Operations

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a-stock-data/LICENSE](a-stock-data/LICENSE)
- [a-stock-data/assets/.gitkeep](a-stock-data/assets/.gitkeep)
- [a-stock-data/assets/bmc-sponsor.png](a-stock-data/assets/bmc-sponsor.png)
- [backend/.env.example](backend/.env.example)
- [backend/.gitignore](backend/.gitignore)
- [docs/screenshots/daily-review.png](docs/screenshots/daily-review.png)
- [frontend/index.html](frontend/index.html)
- [frontend/vite.config.ts](frontend/vite.config.ts)

</details>



This page covers the technical considerations for deploying Vibe-Research in both local and production environments. It details the security middleware, persistent storage requirements, proxy behavior, and integration protocols for external agents like Claude Code.

## Environment Configuration

Vibe-Research uses environment variables to control its security posture and data routing. For local development, these are typically left at default values, but production deployments require explicit configuration to prevent unauthorized access.

### Core Environment Variables

| Variable | Default | Description |
|:---|:---|:---|
| `VR_API_KEY` | `""` (Empty) | The master authentication key. If set, all `/api/*` requests (except `/health`) require a Bearer token. [backend/.env.example:10-13]() |
| `VR_ALLOW_ORIGINS` | `"*"` | CORS whitelist. In production, this should be restricted to the frontend domain (e.g., `https://research.example.com`). [backend/.env.example:6-8]() |
| `VR_DATA_DIR` | `~/.vibe-research` | Base directory for persistent user data, including portfolios and notes. [backend/portfolio.py:22-25]() |
| `VR_REPORTS_DIR` | `VR_DATA_DIR/reports` | Storage location for uploaded PDF research reports. [backend/myreports.py:15-18]() |
| `VR_DATA_PROXY` | `0` | If set to `1`, forces domestic data sources (EastMoney, etc.) to use system proxies. Default is `0` to avoid connection issues with domestic financial endpoints. [backend/.env.example:20-23]() |

### Data Flow and Security Middleware

The backend utilizes FastAPI middleware to enforce security policies. When `VR_API_KEY` is active, the system validates the `Authorization` header against the environment variable.

**Authentication and CORS Logic**
```mermaid
graph TD
    subgraph "Request Entry"
        REQ["HTTP Request"] --> CORS["CORSMiddleware"]
    end

    subgraph "Security Layer"
        CORS --> KEY_CHECK{"VR_API_KEY set?"}
        KEY_CHECK -- "No" --> ROUTE["FastAPI Router"]
        KEY_CHECK -- "Yes" --> AUTH_VAL{"Valid Bearer Token?"}
        AUTH_VAL -- "No" --> ERR["401 Unauthorized"]
        AUTH_VAL -- "Yes" --> ROUTE
    end

    subgraph "Backend Services"
        ROUTE --> PORT["Portfolio Service"]
        ROUTE --> DATA["Data Layer (astock/gstock)"]
        ROUTE --> AI["AI Orchestration"]
    end

    Sources["Sources: backend/.env.example:5-13, backend/app.py"]
```

## Persistent Storage Operations

The system relies on local filesystem persistence for user-generated content. This ensures data privacy and allows for easy backups by simply copying the `VR_DATA_DIR`.

### Directory Structure
- **Portfolio Data**: Stored in `portfolio.json` within `VR_DATA_DIR`. The `PortfolioManager` handles atomic writes to this file to prevent corruption during concurrent updates. [backend/portfolio.py:22-45]()
- **Research Reports**: Stored as physical files in `VR_REPORTS_DIR`. An `index.json` file maintains metadata (tags, industry, upload date) to allow for fast filtering without scanning the filesystem. [backend/myreports.py:15-30]()
- **Notes**: Research notes are stored as individual JSON or Markdown files within the data directory.

### Storage Architecture
```mermaid
graph LR
    subgraph "VR_DATA_DIR (~/.vibe-research/)"
        P_JSON["portfolio.json"]
        N_DIR["notes/"]
        
        subgraph "reports/ (VR_REPORTS_DIR)"
            R_IDX["index.json"]
            R_FILE["*.pdf"]
        end
    end

    API_P["PortfolioManager"] --> P_JSON
    API_R["ReportManager"] --> R_IDX
    API_R --> R_FILE

    Sources["Sources: backend/portfolio.py:22-30, backend/myreports.py:15-25"]
```

## Local Development and Proxying

The frontend is a React SPA built with Vite. To resolve Cross-Origin Resource Sharing (CORS) issues during development, Vite is configured with a reverse proxy.

### Vite Proxy Configuration
In `frontend/vite.config.ts`, the `server.proxy` block intercepts calls to `/api` and forwards them to the FastAPI backend (defaulting to `http://127.0.0.1:8900`). 

- **IP Selection**: The system explicitly uses `127.0.0.1` instead of `localhost` to avoid IPv6 resolution issues on macOS (Issue #8) where `localhost` might resolve to `::1` while the backend listens on IPv4. [frontend/vite.config.ts:9-11]()
- **Environment Overrides**: The `VITE_API_URL` variable can override the proxy target if the backend is hosted elsewhere. [frontend/vite.config.ts:11-13]()

## MCP Server Registration

Vibe-Research implements the **Model Context Protocol (MCP)**, allowing AI tools like Claude Code to directly consume the investment research engine as a set of tools.

### Registration Steps
To register the Vibe-Research backend as an MCP server for Claude Code:
1. Ensure the backend is running.
2. Add the server to the Claude config (typically `~/Library/Application Support/Claude/claude_desktop_config.json`):
   ```json
   {
     "mcpServers": {
       "vibe-research": {
         "command": "python",
         "args": ["-m", "backend.mcp_server"]
       }
     }
   }
   ```
3. The `McpServer` class handles `initialize`, `listTools`, and `callTool` requests, dynamically converting the backend's internal `TOOLS` registry into MCP-compatible schemas. [backend/mcp_server.py:10-45]()

## Production Considerations

When moving from local development to a production server:

1. **Process Management**: Use a process manager like `uvicorn` with `gunicorn` workers for the backend, and serve the frontend static files via Nginx or Caddy.
2. **TLS/SSL**: Terminate SSL at the reverse proxy level. The backend should remain behind the proxy.
3. **Throttling**: The backend includes an `em_get` throttle wrapper to prevent IP bans from data providers. In high-concurrency production environments, ensure the server IP is not shared across multiple instances to maintain these rate limits. [backend/astock.py:35-40]()
4. **Data Backups**: Implement a cron job to backup the `VR_DATA_DIR` periodically, as this contains all user portfolios and research history.

Sources: [backend/.env.example:1-27](), [frontend/vite.config.ts:7-23](), [backend/app.py:50-100](), [backend/mcp_server.py:1-60]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [a-stock-data/CHANGELOG.md](a-stock-data/CHANGELOG.md)
- [a-stock-data/SKILL.md](a-stock-data/SKILL.md)
- [backend/app.py](backend/app.py)
- [backend/chat.py](backend/chat.py)
- [backend/debate.py](backend/debate.py)
- [backend/tools.py](backend/tools.py)
- [global-stock-data/CHANGELOG.md](global-stock-data/CHANGELOG.md)
- [global-stock-data/SKILL.md](global-stock-data/SKILL.md)

</details>



This page provides technical definitions, implementation details, and code pointers for the core concepts and financial terminology used throughout the Vibe-Research codebase. It serves as a bridge between financial domain knowledge and the system's software architecture.

## 1. System Concepts & AI Orchestration

Vibe-Research differentiates itself from traditional algorithmic trading systems by focusing on objective data retrieval followed by subjective AI analysis.

### AI Access Modes
The system supports two primary ways to interface with Large Language Models (LLMs):
*   **API Mode**: Connects to OpenAI-compatible endpoints (e.g., DeepSeek, Claude, GPT-4) using standard HTTP requests. It supports function-calling (tools) to retrieve real-time data [backend/chat.py:1-8]().
*   **Subscription Mode (CLI)**: Leverages locally installed AI CLI tools (e.g., `claude`, `codex`, `qwen`) to use existing web subscriptions without consuming API credits. This mode is non-streaming and relies on pre-fetched context [backend/cli_runtime.py:1-10]().

### The Analysis Framework (投研分析框架)
A structured five-dimensional methodology enforced via `SYSTEM_PROMPT` to ensure AI outputs are objective and comprehensive [backend/chat.py:37-49]().
1.  **Valuation (估值)**: PE/PB percentiles and forward expectations.
2.  **Capital Flow (资金面)**: Main funds, margin trading, and shareholder count.
3.  **Financial Quality (财报质量)**: Revenue growth vs. net profit, cash flow.
4.  **Industry Sentiment (行业景气)**: Sector ranking and concept heat.
5.  **Catalysts & Risks (事件催化与风险)**: Announcements, lockup expiries, and news.

### Multi-Agent Debate (多空辩论)
An orchestration pattern where multiple AI agents argue over the same "Fact Dossier" to identify points of consensus and divergence [backend/debate.py:1-15]().

**AI Orchestration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query (e.g., 'Analyze AAPL')"]
        SystemPrompt["SYSTEM_PROMPT (chat.py)"]
    end

    subgraph "Code Entity Space"
        ChatHandler["run_chat_stream (chat.py)"]
        ToolRegistry["TOOLS (tools.py)"]
        DataLayer["astock.py / gstock.py"]
        DossierBuilder["collect_dossier (debate.py)"]
    end

    UserQuery --> ChatHandler
    SystemPrompt --> ChatHandler
    ChatHandler -- "Function Call" --> ToolRegistry
    ToolRegistry -- "Fetch" --> DataLayer
    DataLayer -- "JSON Data" --> ChatHandler
    
    subgraph "Debate Workflow"
        DossierBuilder -- "Fetch Objective Facts" --> DataLayer
        DossierBuilder -- "Fact Dossier" --> BullAgent["Bull Role (debate.py)"]
        DossierBuilder -- "Fact Dossier" --> BearAgent["Bear Role (debate.py)"]
    end
```
Sources: [backend/chat.py:37-74](), [backend/tools.py:1-12](), [backend/debate.py:1-51](), [backend/cli_runtime.py:1-20]()

---

## 2. Financial Jargon & Code Mapping

The following terms are frequently used in the data layer and UI components.

| Term (CN) | Term (EN) | Definition | Code Entity / Pointer |
| :--- | :--- | :--- | :--- |
| **A股** | A-Shares | Stocks listed on Shanghai, Shenzhen, or Beijing exchanges. | `astock.py` |
| **个股** | Single Stock | Refers to an individual listed company. | `query_quote` [backend/tools.py:47]() |
| **北向资金** | Northbound Capital | Capital flowing from HK/International into A-shares via Stock Connect. | `hsgt_realtime` [a-stock-data/SKILL.md:136]() |
| **龙虎榜** | Dragon-Tiger Board | Daily list of stocks with extraordinary price/volume movements and top 5 seats. | `query_dragon_tiger` [backend/tools.py:78]() |
| **两融** | Margin Trading | Financing (buying with borrowed money) and Securities Lending (shorting). | `query_margin` [backend/tools.py:75]() |
| **解禁** | Lockup Expiry | When restricted shares become tradable on the open market. | `query_lockup` [backend/tools.py:83]() |
| **互动易** | Investor QA | Official Q&A platform between investors and listed companies. | `query_investor_qa` [backend/tools.py:84]() |
| **换手率** | Turnover Rate | Percentage of a stock's total shares traded during a period. | `tencent_quote` [a-stock-data/SKILL.md:129]() |
| **连板** | Limit-up Streak | When a stock hits the daily upper limit (usually +10%) for consecutive days. | `market.get_short_term_emotion` [backend/market.py]() |

Sources: [README.md:63-74](), [a-stock-data/SKILL.md:59-120](), [backend/tools.py:45-109]()

---

## 3. Technical Infrastructure

### Fact Dossier (事实底稿)
A standardized collection of objective data points retrieved directly from the backend without AI intervention. It ensures that all agents in a "Debate" start with the same ground truth [backend/debate.py:37-51]().

### NDJSON (Newline Delimited JSON)
The streaming format used by the backend to communicate with the frontend. Each line is a valid JSON object representing an event (e.g., `type: "delta"`, `type: "tool"`, `type: "error"`) [backend/app.py:91-122]().

### Rate Limiting & Throttling
The system implements a critical throttling layer (`em_get`) for EastMoney (东财) interfaces to prevent IP bans.
*   **Throttling Logic**: Enforces a serial delay (1s + random jitter) for sensitive endpoints [a-stock-data/SKILL.md:50]().
*   **Parallel Safety**: Specific tools are marked as `par=False` in the Dossier Spec to prevent concurrent threads from bypassing the throttle [backend/debate.py:29-36]().

**Data Layer Entity Mapping**
```mermaid
graph LR
    subgraph "Frontend (Vite/React)"
        LiveQuotes["useLiveQuotes hook"]
        ChatStream["ndjson.ts reader"]
    end

    subgraph "Backend (FastAPI)"
        App["app.py (Endpoints)"]
        AStock["astock.py (A-Share)"]
        GStock["gstock.py (Global)"]
        EMGet["em_get (Throttler)"]
    end

    subgraph "External Sources"
        Tencent["Tencent API (Quotes)"]
        EastMoney["EastMoney (Financials)"]
        SEC["SEC EDGAR (XBRL)"]
    end

    LiveQuotes -- "GET /api/quote" --> App
    App --> AStock
    AStock -- "Fast Path" --> Tencent
    AStock -- "Throttled Path" --> EMGet
    EMGet --> EastMoney
    GStock --> SEC
```
Sources: [backend/app.py:141-150](), [backend/debate.py:26-36](), [a-stock-data/SKILL.md:50-55](), [global-stock-data/SKILL.md:142-148]()

---

## 4. Abbreviations & Prefixes

*   **secid**: Security Identifier used by EastMoney. Format: `[MarketNum].[Ticker]` (e.g., `105.AAPL` for NASDAQ) [global-stock-data/SKILL.md:183-191]().
*   **PE-TTM**: Price-to-Earnings Trailing Twelve Months.
*   **PEG**: Price/Earnings to Growth ratio.
*   **0DTE**: Zero Days to Expiration (Options). Detected via the `filter_expiry` utility [global-stock-data/CHANGELOG.md:100-108]().
*   **XBRL**: eXtensible Business Reporting Language. Used to parse SEC filings into structured data frames [global-stock-data/SKILL.md:70-72]().
*   **VR_DATA_DIR**: The local directory (default `~/.vibe-research/`) where portfolio and report data are stored [backend/app.py:255-265]().

Sources: [backend/app.py:255-265](), [global-stock-data/SKILL.md:183-191](), [global-stock-data/CHANGELOG.md:100-108]()