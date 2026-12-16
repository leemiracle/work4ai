<!-- source: DeepWiki mcp.deepwiki.com · repo shinnytech/tqsdk-python · page 9 AI Tools Integration · fetched 2026-11-12 -->

# AI Tools Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/advanced/tq_trading_unit.rst](doc/advanced/tq_trading_unit.rst)
- [doc/ai_editor/index.rst](doc/ai_editor/index.rst)
- [doc/ai_editor/nl_research.rst](doc/ai_editor/nl_research.rst)
- [doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md](doc/ai_editor/skills/tianqin-edb-api/references/api-reference.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md](doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml](doc/ai_editor/skills/tqsdk-trading-and-data/agents/openai.yaml)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md)
- [doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md](doc/ai_editor/skills/tqsdk-trading-and-data/references/accounts-and-trading.md)
- [doc/ai_editor/tqsdk_codex.rst](doc/ai_editor/tqsdk_codex.rst)
- [doc/ai_editor/tqsdk_skills.rst](doc/ai_editor/tqsdk_skills.rst)
- [doc/tqsdk_llm.rst](doc/tqsdk_llm.rst)

</details>



The TqSdk ecosystem provides a suite of AI-assisted development tools designed to accelerate strategy authoring, simplify debugging, and enable natural language investment research. These integrations bridge the gap between natural language requirements and the technical execution within the TqSdk framework.

### AI Integration Landscape

The following diagram illustrates how AI tools interact with the core TqSdk components and external data services.

**TqSdk AI Integration Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Requirements"]
        Assistant["TianQin AI Assistant"]
        Coze["Coze (EDB Skill)"]
        Editors["AI Editors (Cursor/Trae/Codex)"]
    end

    subgraph "Code Entity Space"
        TqApi["TqApi (tqsdk/api.py)"]
        TqAuth["TqAuth (tqsdk/auth.py)"]
        EDB["EDB Data Service (HTTP)"]
        Skills["TqSdk Skills Package"]
    end

    User --> Assistant
    User --> Coze
    User --> Editors

    Assistant -- "Generates" --> TqApi
    Editors -- "References" --> Skills
    Skills -- "Context for" --> TqApi
    Coze -- "Calls" --> EDB
    
    TqApi -- "Auth via" --> TqAuth
```
Sources: [doc/tqsdk_llm.rst:20-25](), [doc/ai_editor/nl_research.rst:6-15](), [doc/ai_editor/tqsdk_skills.rst:10-15]()

---

### 9.1 TianQin AI Assistant
The **TianQin AI Assistant** is a built-in intelligent robot designed to help users navigate the TqSdk documentation and solve programming challenges. It is particularly effective for:
*   **Function Reference**: Explaining specific parameters and behaviors of TqSdk functions [doc/tqsdk_llm.rst:22-22]().
*   **Code Generation**: Providing implementation examples for specific trading strategies [doc/tqsdk_llm.rst:23-23]().
*   **Error Resolution**: Suggesting solutions for TqSdk or general Python exceptions [doc/tqsdk_llm.rst:24-24]().

For details on accessing the assistant and optimization tips, see [TianQin AI Assistant](#9.1).

### 9.2 AI Editor Integration
Modern AI-powered code editors like **Cursor**, **Trae**, and **Codex** can be integrated with the TqSdk codebase to provide context-aware development. 
*   **Codex Integration**: Best used as a "code agent" that operates on the entire repository, allowing it to read `tqsdk-python` source code to explain API behavior rather than relying on generalized knowledge [doc/ai_editor/tqsdk_codex.rst:10-18]().
*   **Workflow**: Recommended workflows involve preparing the full repository context and using specific verification commands (e.g., `python -m pytest`) to ensure generated strategies are valid [doc/ai_editor/tqsdk_codex.rst:192-205]().

For setup guides and recommended prompts, see [AI Editor Integration](#9.2).

### 9.3 TqSdk Skills and Natural Language Research
This section covers advanced distribution of TqSdk capabilities to third-party AI agents and research platforms.
*   **TqSdk Skills Package**: A structured directory (including `SKILL.md` and `references/`) that provides AI agents with the necessary context to distinguish between futures and stock workflows, account types, and the `wait_update()` event loop [doc/ai_editor/tqsdk_skills.rst:38-46](), [doc/ai_editor/skills/tqsdk-trading-and-data/SKILL.md:24-41]().
*   **EDB & Coze Integration**: Users can utilize the **EDB (Economic Data Bank)** skill within the Coze platform to perform natural language investment research, such as calculating spread curves or generating backtest reports via simple text prompts [doc/ai_editor/nl_research.rst:6-15]().

**Natural Language to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Prompts"
        P1["'Get 1min K-lines'"]
        P2["'Login to real account'"]
        P3["'Adjust position to 5'"]
    end

    subgraph "TqSdk Code Entities"
        E1["api.get_kline_serial()"]
        E2["TqAccount()"]
        E3["TargetPosTask()"]
    end

    P1 -.-> E1
    P2 -.-> E2
    P3 -.-> E3

    E1 -- "Defined in" --> F1["tqsdk/api.py"]
    E2 -- "Defined in" --> F2["tqsdk/tradeable/mixin.py"]
    E3 -- "Defined in" --> F3["tqsdk/lib/target_pos_task.py"]
```
Sources: [doc/ai_editor/skills/tqsdk-trading-and-data/references/market-data.md:15-15](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/account-type-matrix.md:18-18](), [doc/ai_editor/skills/tqsdk-trading-and-data/references/order-functions-and-position-tools.md:19-19]()

For details on skill distribution and EDB integration, see [TqSdk Skills and Natural Language Research](#9.3).

---

