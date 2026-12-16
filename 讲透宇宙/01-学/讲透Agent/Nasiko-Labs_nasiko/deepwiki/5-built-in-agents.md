<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 5 Built-in Agents · fetched 2026-11-13 -->

# Built-in Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [agents/a2a-github-agent/src/__main__.py](agents/a2a-github-agent/src/__main__.py)
- [agents/a2a-translator/src/__main__.py](agents/a2a-translator/src/__main__.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)
- [app/utils/templates/a2a-webhook-agent/src/__main__.py](app/utils/templates/a2a-webhook-agent/src/__main__.py)

</details>



Nasiko ships with a set of reference agents designed to demonstrate the capabilities of the Agent-to-Agent (A2A) protocol. These agents serve as both functional tools for the platform and as architectural blueprints for developers building new integrations.

### Shared A2A Agent Pattern

All built-in agents follow a standardized structural pattern. They are built using the `a2a` library, which provides the necessary primitives to communicate with the Nasiko Router and Gateway. 

Each agent defines an `AgentCard` [agents/a2a-translator/src/__main__.py:59-68]() and one or more `AgentSkill` objects [agents/a2a-translator/src/__main__.py:45-56](). These metadata structures are used by the Nasiko Router to perform semantic discovery and routing. At runtime, these agents utilize an `OpenAIAgentExecutor` [agents/a2a-translator/src/__main__.py:73-80]() to manage the LLM interaction loop and a `DefaultRequestHandler` [agents/a2a-translator/src/__main__.py:82-84]() to process incoming JSON-RPC requests.

The following diagram illustrates how the code entities within an agent map to the A2A communication flow:

**Agent Internal Architecture**
```mermaid
graph TD
    subgraph "A2A Agent Runtime"
        direction TB
        A["A2AStarletteApplication"] -- "mounts" --> B["DefaultRequestHandler"]
        B -- "uses" --> C["OpenAIAgentExecutor"]
        B -- "persists" --> D["InMemoryTaskStore"]
        C -- "references" --> E["AgentCard"]
        C -- "executes" --> F["Tools / Skills"]
    end

    subgraph "Code Entity Space"
        A_Code["A2AStarletteApplication [a2a.server.apps]"]
        B_Code["DefaultRequestHandler [a2a.server.request_handlers]"]
        C_Code["OpenAIAgentExecutor [openai_agent_executor]"]
        D_Code["InMemoryTaskStore [a2a.server.tasks]"]
    end

    A --- A_Code
    B --- B_Code
    C --- C_Code
    D --- D_Code
```
Sources: [agents/a2a-translator/src/__main__.py:7-19](), [agents/a2a-translator/src/__main__.py:82-91]()

For a deep dive into the underlying library components, see **[A2A Agent Pattern](#5.1)**.

---

### Reference Agents

Nasiko includes three primary reference agents that utilize external APIs and toolsets to perform complex tasks:

| Agent | Purpose | Key Skills |
| :--- | :--- | :--- |
| **Translator** | Multi-language translation | `translator_agent`: Translates text and web content [agents/a2a-translator/src/__main__.py:46-56]() |
| **Compliance Checker** | Document & Policy analysis | `compliance_checking`: Analyzes docs for policy violations [agents/a2a-compliance-checker/src/__main__.py:48-59]() |
| **GitHub Agent** | Repository & Commit querying | `github_repositories`: Queries updates and activity [agents/a2a-github-agent/src/__main__.py:49-58]() |

These agents support multi-provider LLM logic, defaulting to OpenAI (`gpt-4o`) but capable of falling back to MiniMax (`MiniMax-M2.7`) if specific environment variables are set [agents/a2a-translator/src/__main__.py:32-42](). They also integrate with Nasiko's observability stack via `bootstrap_tracing` [agents/a2a-github-agent/src/__main__.py:21-23]().

**Agent Data Flow to External Services**
```mermaid
graph LR
    subgraph "Nasiko Agents"
        T["Translator Agent"]
        C["Compliance Checker"]
        G["GitHub Agent"]
    end

    subgraph "External Providers"
        OpenAI["OpenAI / MiniMax API"]
        GTrans["Google Translate"]
        GH_API["GitHub API"]
    end

    T -- "LMM Logic" --> OpenAI
    T -- "Translation Tool" --> GTrans
    C -- "Analysis" --> OpenAI
    G -- "Data Fetching" --> GH_API
```
Sources: [agents/a2a-translator/src/__main__.py:32-42](), [agents/a2a-github-agent/src/__main__.py:49-58]()

For details on the specific tools and prompts used by these agents, see **[Reference Agents: Translator, Compliance Checker, and GitHub Agent](#5.2)**.

---

### Webhook Agent Template

Beyond the reference agents, Nasiko provides a specialized template for bridging the A2A protocol to legacy systems or external automation platforms (like n8n or Make.com).

The **Webhook Agent** does not run a local LLM loop. Instead, it uses a `WebhookAgentExecutor` [app/utils/templates/a2a-webhook-agent/src/__main__.py:17-19]() to forward incoming messages directly to a configured `WEBHOOK_URL` [app/utils/templates/a2a-webhook-agent/src/__main__.py:32-34](). This allows developers to wrap any existing HTTP endpoint in an A2A-compliant interface without writing custom agent logic.

For instructions on configuring and deploying this template, see **[Webhook Agent Template](#5.3)**.

---

### Observability Integration

All built-in agents are pre-instrumented with OpenTelemetry. By calling `bootstrap_tracing` during startup [agents/a2a-github-agent/src/__main__.py:23](), agents automatically:
1. Register with the Phoenix collector [app/utils/observability/tracing_utils.py:53-55]().
2. Apply framework-specific instrumentors (e.g., OpenAI, LangChain) [app/utils/observability/tracing_utils.py:100-134]().
3. Propagate `session_id` across spans using `ContextSessionIdProcessor` [app/utils/observability/tracing_utils.py:170-173]().

Sources: [app/utils/observability/tracing_utils.py:19-77](), [agents/a2a-github-agent/src/__main__.py:21-23]()

---

