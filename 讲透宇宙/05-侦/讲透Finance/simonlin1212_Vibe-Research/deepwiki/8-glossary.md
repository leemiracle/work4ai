<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 8 Glossary · fetched 2026-11-12 -->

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