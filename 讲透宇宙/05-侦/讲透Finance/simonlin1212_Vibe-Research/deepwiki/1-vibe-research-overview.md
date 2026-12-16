<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 1 Vibe-Research Overview · fetched 2026-11-12 -->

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

