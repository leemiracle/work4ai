<!-- source: DeepWiki mcp.deepwiki.com · repo OpenByteInc/QuantDinger · page 7 AI and Copilot System · fetched 2026-11-12 -->

# AI and Copilot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend_api_python/app/config/api_keys.py](backend_api_python/app/config/api_keys.py)
- [backend_api_python/app/config/data_sources.py](backend_api_python/app/config/data_sources.py)
- [backend_api_python/app/data_providers/macro_series.py](backend_api_python/app/data_providers/macro_series.py)
- [backend_api_python/app/routes/ai_chat.py](backend_api_python/app/routes/ai_chat.py)
- [backend_api_python/app/services/ai_generation_contracts.py](backend_api_python/app/services/ai_generation_contracts.py)
- [backend_api_python/app/services/ai_skill_registry.py](backend_api_python/app/services/ai_skill_registry.py)
- [backend_api_python/app/services/ai_tool_registry.py](backend_api_python/app/services/ai_tool_registry.py)
- [backend_api_python/app/services/llm.py](backend_api_python/app/services/llm.py)
- [backend_api_python/app/services/search.py](backend_api_python/app/services/search.py)
- [backend_api_python/app/services/strategy_v2/contract.py](backend_api_python/app/services/strategy_v2/contract.py)
- [backend_api_python/app/utils/config_loader.py](backend_api_python/app/utils/config_loader.py)
- [backend_api_python/requirements.txt](backend_api_python/requirements.txt)
- [backend_api_python/tests/test_ai_generation_prompt_contracts.py](backend_api_python/tests/test_ai_generation_prompt_contracts.py)
- [backend_api_python/tests/test_llm_litellm_provider.py](backend_api_python/tests/test_llm_litellm_provider.py)
- [backend_api_python/tests/test_strategy_v2_contract.py](backend_api_python/tests/test_strategy_v2_contract.py)

</details>



QuantDinger's AI subsystem provides a unified framework for LLM-assisted trading, encompassing market analysis, automated strategy generation, and an extensible Copilot interface. The system is designed to be provider-agnostic, supporting a wide range of LLMs while enforcing strict code contracts for financial safety and reliability.

## LLM Service and Provider Abstraction

The `LLMService` class acts as the central gateway for all AI interactions. It abstracts away the differences between various LLM providers, offering a unified interface for both standard chat and structured JSON output.

*   **Supported Providers:** Includes OpenRouter, OpenAI, Google Gemini, DeepSeek, xAI Grok, AtlasCloud, MiniMax, and LiteLLM [backend_api_python/app/services/llm.py:29-40]().
*   **Auto-Detection:** The system automatically selects a provider based on configured API keys with a defined priority order (DeepSeek > AtlasCloud > Grok > ...) [backend_api_python/app/services/llm.py:129-143]().
*   **Failover Logic:** Includes mechanisms for provider failover and model normalization to ensure high availability during API outages [backend_api_python/tests/test_llm_litellm_provider.py:169-205]().

For details on configuration and model routing, see [LLM Service and Provider Abstraction](#7.1).

**Sources:** [backend_api_python/app/services/llm.py:92-146](), [backend_api_python/app/config/api_keys.py:7-104]().

## Copilot Skills, Tools, and AI Chat

The AI Copilot is an interactive interface that combines natural language processing with QuantDinger's internal toolset. It uses a registry-based approach to match user intent with specific system capabilities.

*   **Tool Registry:** Tools like `market_data.lookup`, `watchlist.add`, and `script_strategy.generate` are defined with explicit `risk_level`, `requires`, and `produces` metadata [backend_api_python/app/services/ai_tool_registry.py:66-148]().
*   **Skill Matching:** The system uses heuristics to detect intent (e.g., `market_analysis`, `strategy_build`, `diagnosis`) and routes the request to the appropriate internal workflow [backend_api_python/app/routes/ai_chat.py:135-158]().
*   **Chat Interface:** Supports blocking and SSE streaming responses via the `/api/ai/chat` routes [backend_api_python/app/routes/ai_chat.py:59-130]().

For details on the tool registry and MCP integration, see [Copilot Skills, Tools, and AI Chat](#7.2).

**Sources:** [backend_api_python/app/services/ai_tool_registry.py:14-51](), [backend_api_python/app/routes/ai_chat.py:135-166]().

## AI Strategy Generation and Reflection

QuantDinger leverages LLMs to bridge the gap between natural language descriptions and executable code through strict "Generation Contracts."

*   **Strategy Contracts:** The `SCRIPT_STRATEGY_SYSTEM_PROMPT` enforces the use of **Strategy API V2**, requiring specific structures like `initialize(context)` and source-owned universes [backend_api_python/app/services/ai_generation_contracts.py:3-69]().
*   **Self-Repair Loop:** If a generated strategy fails static validation (e.g., via `compile_strategy_v2`), the system initiates a repair loop, feeding the error back to the LLM to produce valid code [backend_api_python/tests/test_ai_generation_prompt_contracts.py:116-148]().
*   **Analysis Memory:** The system maintains a `qd_analysis_memory` to provide context-aware responses and calibrate confidence based on historical outcomes.

For details on the generation prompts and the reflection worker, see [AI Strategy Generation and Reflection](#7.3).

**Sources:** [backend_api_python/app/services/ai_generation_contracts.py:3-77](), [backend_api_python/app/services/strategy_v2/contract.py:176-216]().

## System Mapping: Language to Code

The following diagrams illustrate how user intents and AI requests are mapped to specific backend entities and code structures.

### Intent Routing to Tool Execution
This diagram shows how natural language intent is resolved to specific `ToolDefinition` objects and their associated API routes.

```mermaid
graph TD
    User["User Natural Language"] -- "Regex/LLM Intent Detection" --> Intent["_detect_intent"]
    
    subgraph "AI Tool Registry"
        Intent -- "strategy_build" --> T1["script_strategy.generate"]
        Intent -- "market_analysis" --> T2["market_data.lookup"]
        Intent -- "diagnosis" --> T3["mcp.check_health"]
    end

    T1 -- "produces" --> C1["StrategyV2 Source"]
    T2 -- "route" --> R1["/api/indicator/kline"]
    T3 -- "route" --> R2["/api/agent/v1/health"]

    style T1 stroke-dasharray: 5 5
    style T2 stroke-dasharray: 5 5
    style T3 stroke-dasharray: 5 5
```
**Sources:** [backend_api_python/app/routes/ai_chat.py:135-158](), [backend_api_python/app/services/ai_tool_registry.py:66-175]().

### Strategy Generation Contract Mapping
This diagram shows how requirements in the `SCRIPT_STRATEGY_SYSTEM_PROMPT` map to the `Strategy API V2` code entities.

```mermaid
graph LR
    subgraph "Natural Language Space (Prompt)"
        P1["'Required structure: initialize'"]
        P2["'Universe ownership'"]
        P3["'Historical-bar signatures'"]
    end

    subgraph "Code Entity Space (API V2)"
        E1["def initialize(context):"]
        E2["context.set_universe()"]
        E3["get_history() / data.history()"]
    end

    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3

    E1 --> Manifest["StrategyManifest"]
    E2 --> Manifest
    E3 --> Runtime["TradingExecutor"]
```
**Sources:** [backend_api_python/app/services/ai_generation_contracts.py:3-69](), [backend_api_python/app/services/strategy_v2/contract.py:87-155]().

## Sub-Component Overview

| Component | Primary File | Responsibility |
| :--- | :--- | :--- |
| **LLM Service** | `llm.py` | Provider abstraction, API key management, and failover. |
| **Tool Registry** | `ai_tool_registry.py` | Metadata for system capabilities available to the AI. |
| **Chat Routes** | `ai_chat.py` | Handling `/api/ai/chat`, intent detection, and credit billing. |
| **Contracts** | `ai_generation_contracts.py` | System prompts for generating Strategy V2 and Indicators. |
| **Strategy V2** | `contract.py` | Static analysis and compilation of AI-generated code. |

**Sources:** [backend_api_python/app/services/llm.py:1-91](), [backend_api_python/app/services/ai_tool_registry.py:1-148](), [backend_api_python/app/services/ai_generation_contracts.py:1-77]().

---

