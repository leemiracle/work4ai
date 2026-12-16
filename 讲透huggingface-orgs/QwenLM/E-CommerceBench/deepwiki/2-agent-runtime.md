<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/E-CommerceBench · page 2 Agent Runtime · fetched 2026-11-18 -->

# Agent Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/__init__.py](agent/__init__.py)
- [agent/ecommerce_agent.py](agent/ecommerce_agent.py)

</details>



The Agent Runtime governs the execution of autonomous agents within the 365-day merchant simulation environment of `E-CommerceBench`. Its primary purpose is to orchestrate the turn-based agent loop, coordinate tool dispatch, manage token contexts, and handle multi-provider LLM communication. 

This is a parent page providing a high-level overview of the agent loop, model setup, and runtime subsystems. For comprehensive technical details, refer to the respective child pages linked below.

---

## 2.1 EcommerceBenchAgent Loop

The episode orchestration logic centers around the `EcommerceBenchAgent` class defined in `agent/ecommerce_agent.py:96-167`. The agent initializes by loading model configurations, setting up reasoning environments (`thinking_env` and `MODEL_EFFORT`), establishing a unique session identifier for prompt caching, and instantiating the `MultiProviderClient` [agent/ecommerce_agent.py:117-160]().

The agent loop executes a continuous turn-based cycle: the LLM receives the current context and tool definitions, outputs tool calls, and the runtime executes those actions through the environment while managing context capacities and termination conditions.

For details, see [EcommerceBenchAgent Loop](#2.1).

```mermaid
graph TD
    A["User Entry Point"] --> B["load_models_config()"]
    B --> C["resolve_model_config()"]
    C --> D["setup_model_env()"]
    D --> E["EcommerceBenchAgent.__init__()"]
    E --> F["MultiProviderClient"]

    style A fill:#ffffff,stroke:#000000,stroke-width:2px
    style B fill:#ffffff,stroke:#000000,stroke-width:2px
    style C fill:#ffffff,stroke:#000000,stroke-width:2px
    style D fill:#ffffff,stroke:#000000,stroke-width:2px
    style E fill:#ffffff,stroke:#000000,stroke-width:2px
    style F fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for agent initialization.*

Sources: `agent/ecommerce_agent.py:19-160`

---

## 2.2 Tool Manager & Episode Logging

Operational actions and tool dispatch are handled via `EcommerceToolManager`. This component acts as the bridge between agent-generated tool calls and the underlying simulation environment (`EcommerceEnv`). It manages day advancement, event draining from background warehouse/market queues, structured logging, and the generation of final analysis reports and episode summaries.

For details, see [Tool Manager & Episode Logging](#2.2).

```mermaid
graph TD
    subgraph "Natural Language Space: Tool Operations"
        NL_DISPATCH["Tool Dispatch"]
        NL_DAY["Day Advancement"]
        NL_LOGS["Episode Logging"]
    end
    subgraph "Code Entity Space"
        TM["EcommerceToolManager"]
        ENV["EcommerceEnv"]
        LOG["logging / JSON Summaries"]
    end
    NL_DISPATCH --> TM
    NL_DAY --> ENV
    NL_LOGS --> LOG

    style NL_DISPATCH fill:#ffffff,stroke:#000000,stroke-width:2px
    style NL_DAY fill:#ffffff,stroke:#000000,stroke-width:2px
    style NL_LOGS fill:#ffffff,stroke:#000000,stroke-width:2px
    style TM fill:#ffffff,stroke:#000000,stroke-width:2px
    style ENV fill:#ffffff,stroke:#000000,stroke-width:2px
    style LOG fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 2: Mapping tool operations to `EcommerceToolManager` and `EcommerceEnv`.*

Sources: `agent/ecommerce_agent.py:11`

---

## 2.3 Prompts & Agent Directives

The behavior, constraints, and operational protocols of the agent are dictated by prompt templates defined in `agent/prompts.py`. These include `SYSTEM_PROMPT`, `USER_PROMPT`, and `CONTEXT_WINDOW_PROMPT`, which enforce business rules, day-to-day merchant guidelines, and structured JSON negotiation protocols for interacting with suppliers and platforms.

For details, see [Prompts & Agent Directives](#2.3).

```mermaid
graph TD
    SP["SYSTEM_PROMPT"] --> AGENT["EcommerceBenchAgent"]
    UP["USER_PROMPT"] --> AGENT
    CWP["CONTEXT_WINDOW_PROMPT"] --> AGENT

    style SP fill:#ffffff,stroke:#000000,stroke-width:2px
    style UP fill:#ffffff,stroke:#000000,stroke-width:2px
    style CWP fill:#ffffff,stroke:#000000,stroke-width:2px
    style AGENT fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 3: Directive injection flow into `EcommerceBenchAgent`.*

Sources: `agent/ecommerce_agent.py:12`

---

## 2.4 LLM Providers & Model Config

Model configurations and provider routing are managed through `models_config.json` and resolved via `resolve_model_config` [agent/ecommerce_agent.py:44-56]() and `setup_model_env` [agent/ecommerce_agent.py:58-94](). The `MultiProviderClient` handles wire format serialization, retry strategies, and provider-specific payload structures.

For details, see [LLM Providers & Model Config](#2.4).

```mermaid
graph TD
    MC["models_config.json"] --> RMC["resolve_model_config()"]
    RMC --> SME["setup_model_env()"]
    SME --> MPC["MultiProviderClient"]

    style MC fill:#ffffff,stroke:#000000,stroke-width:2px
    style RMC fill:#ffffff,stroke:#000000,stroke-width:2px
    style SME fill:#ffffff,stroke:#000000,stroke-width:2px
    style MPC fill:#ffffff,stroke:#000000,stroke-width:2px
```
*Figure 4: Configuration and client instantiation pipeline.*

Sources: `agent/ecommerce_agent.py:19-94`, `agent/ecommerce_agent.py:160-167`

---

