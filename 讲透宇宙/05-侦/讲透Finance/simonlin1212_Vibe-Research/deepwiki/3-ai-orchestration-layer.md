<!-- source: DeepWiki mcp.deepwiki.com · repo simonlin1212/Vibe-Research · page 3 AI Orchestration Layer · fetched 2026-11-12 -->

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

