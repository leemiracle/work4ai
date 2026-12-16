<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/agent-governance-toolkit · page 7 Framework Integrations · fetched 2026-11-16 -->

# Framework Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py](agent-governance-python/agent-os/src/agent_os/integrations/__init__.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/base.py](agent-governance-python/agent-os/src/agent_os/integrations/base.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py)
- [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py](agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py)
- [agent-governance-python/agent-os/tests/nexus/test_client.py](agent-governance-python/agent-os/tests/nexus/test_client.py)
- [agent-governance-python/agent-os/tests/nexus/test_escrow.py](agent-governance-python/agent-os/tests/nexus/test_escrow.py)
- [agent-governance-python/agent-os/tests/nexus/test_registry.py](agent-governance-python/agent-os/tests/nexus/test_registry.py)
- [agent-governance-python/agent-os/tests/test_async_adapters.py](agent-governance-python/agent-os/tests/test_async_adapters.py)
- [agent-governance-python/agent-os/tests/test_base_runtime_module_wiring.py](agent-governance-python/agent-os/tests/test_base_runtime_module_wiring.py)
- [agent-governance-python/agent-os/tests/test_bedrock_adapter.py](agent-governance-python/agent-os/tests/test_bedrock_adapter.py)
- [agent-governance-python/agent-os/tests/test_google_adk_adapter.py](agent-governance-python/agent-os/tests/test_google_adk_adapter.py)
- [agent-governance-python/agent-os/tests/test_langchain_middleware.py](agent-governance-python/agent-os/tests/test_langchain_middleware.py)
- [agent-governance-python/agent-os/tests/test_pii_patterns.py](agent-governance-python/agent-os/tests/test_pii_patterns.py)
- [agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/crewai-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langchain-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/langflow-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/langgraph-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml](agent-governance-python/agentmesh-integrations/openai-agents-trust/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml](agent-governance-python/agentmesh-integrations/pydantic-ai-governance/pyproject.toml)
- [agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml](agent-governance-python/agentmesh-integrations/structural-authz-agentmesh/pyproject.toml)

</details>



The Agent Governance Toolkit is designed to be framework-agnostic, providing a unified governance layer that can be injected into multiple AI agent orchestration systems. It realizes this goal through a tiered integration strategy:

- **Adapters** for in-process Python agent frameworks (LangChain, AutoGen, CrewAI, etc.).
- **Bridges** for network-level transport protocols (MCP, A2A, gRPC).
- **Extensions** for embedding governance in IDEs and developer tools (Copilot, Claude Code).
- **Platform Nodes** for visual and low-code orchestration (Haystack, LangGraph, Flowise).
- **RL Training Hooks** for reinforcement learning environments (Agent Lightning).

This page provides a high-level overview of these integration approaches and links to detailed child pages for each category.

---

## Integration Architecture

The core of the integration architecture is the `BaseIntegration` class [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111]() and its specialized implementations. These act as a centralized governance engine enforcing policies specified by a `GovernancePolicy` [agent-governance-python/agent-os/src/agent_os/integrations/base.py:153-177](). 

Modern integrations (v5.0+) route policy decisions through the `AdapterRuntimeBridge` [agent-governance-python/agent-os/src/agent_os/integrations/_v5_runtime_bridge.py:51-54](), which connects framework-specific hooks to the ACS-backed `AgtRuntime` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:10-22](). To avoid significant cold-start penalties from heavy AI SDKs, the toolkit uses a lazy loading mechanism via `_LAZY_ADAPTER_MAP` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:68-115]().

### Framework-to-Kernel Integration

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        User["User Intent & Policies"]
    end

    subgraph "CodeEntitySpace"
        subgraph "PythonFrameworks"
            LC["langchain.agents"]
            AG["autogen_core"]
            CAI["crewai.hooks"]
            GADK["google.adk.agents"]
            SK["semantic_kernel.Kernel"]
            AWSB["boto3.client('bedrock-agent-runtime')"]
        end

        subgraph "GovernanceAdapters"
            LCA["LangChainKernel"]
            AGA["AutoGenKernel"]
            CAIA["CrewAIKernel"]
            GADKA["GoogleADKKernel"]
            SKW["SemanticKernelWrapper"]
            BK["BedrockKernel"]
        end

        BINT["BaseIntegration"]
        AV5B["AdapterRuntimeBridge"]
        PII["PII_PATTERNS"]
        RL["RateLimiter"]
    end

    User --> LC
    User --> AG
    User --> CAI

    LC --> LCA
    AG --> AGA
    CAI --> CAIA
    GADK --> GADKA
    SK --> SKW
    AWSB --> BK

    LCA & AGA & CAIA & GADKA & SKW & BK -- inherits --> BINT
    LCA & AGA & CAIA & GADKA & SKW & BK -- uses --> AV5B
    BINT --> PII
    BINT --> RL
```
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111](), [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-126](), [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189-199](), [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84-109](), [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136-158]()

---

## Python Framework Adapters

The toolkit embeds governance logic into popular Python-based agent frameworks through specialized adapter classes. These adapters perform the following key functions:

- **Intercept and govern tool calls** via `pre_tool_call` and `post_tool_call` hooks.
- **Apply content filtering** on model inputs and outputs using shared `PII_PATTERNS` [agent-governance-python/agent-os/src/agent_os/integrations/base.py:106-111]().
- **Implement budget tracking** for tokens and tool call counts via `TokenBudgetTracker` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:171-171]().
- **Support human-in-the-loop** escalation via an `approval_resolver` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:176-176]().

### Supported Python Frameworks

- **LangChain:** via `LangChainKernel` using `as_middleware()` for native `AgentMiddleware` integration [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-127]().
- **AutoGen:** via `AutoGenKernel` using `as_handler()` for `GovernanceInterventionHandler` hooks (`on_send`, `on_publish`, `on_response`) [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-126]().
- **CrewAI:** via `CrewAIKernel` using `as_hooks()` to register `before_tool_call` and `before_llm_call` decorators [agent-governance-python/agent-os/src/agent_os/integrations/crewai_adapter.py:85-117]().
- **Google ADK:** via `GoogleADKKernel` using `as_plugin()` for the 12 ADK lifecycle hooks or `get_callbacks()` for tool governance [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189-199]().
- **Semantic Kernel:** via `SemanticKernelWrapper` providing governance for function invocations and plugin loading [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84-109]().
- **AWS Bedrock:** via `BedrockKernel` wrapping the `boto3` Bedrock Agent Runtime client to enforce tool allow/block-lists and rate limiting [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136-158]().
- **Pydantic AI:** via `PydanticAIKernel` and `PydanticAIGovernanceCapability` for model-agnostic tool governance [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:108-109]().
- **LlamaIndex:** Integrated via the `llamaindex_agentmesh` package [agent-governance-python/agentmesh-integrations/llamaindex-agentmesh/pyproject.toml:6-8]().

For detailed usage, see [Python Framework Adapters (LangChain, AutoGen, CrewAI, LlamaIndex, Pydantic AI)](#7.1).

---

## Protocol Bridges and Middleware

For cross-agent communication and network-level governance, the toolkit provides bridges that enforce identity and trust at the transport layer.

- **Model Context Protocol (MCP):** Includes `TrustGatedMCPServer` and `TrustGatedMCPClient` for secure tool discovery and execution.
- **A2A Protocol:** `A2AGovernanceAdapter` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:71-71]() implements the Identity and Access Trust Protocol (IATP) for peer-to-peer negotiation.
- **Django Middleware:** `AgentTrustMiddleware` intercepts HTTP requests to verify `X-Agent-DID` and `X-Agent-Signature` headers.

For implementation details, see [Protocol Bridges: MCP, A2A, gRPC, and Django Middleware](#7.2).

---

## IDE and Editor Extensions

The toolkit integrates governance into the developer's environment to provide real-time policy linting and compliance checking.

- **GitHub Copilot:** `@agentos` chat commands for reviewing agent code and validating policies.
- **Claude Code:** MCP-based tools like `agt_policy_status` and `agt_policy_check_text` for in-session governance.
- **CLI Tools:** The `agt-copilot` and `agt-antigravity` packages provide installers and diagnostic tools for editor plugins.

For installation instructions, see [IDE and Editor Extensions (Copilot, Claude Code, VS Code, Cursor, GitHub CLI, Antigravity, OpenCode)](#7.3).

---

## Visual and Low-Code Platform Integrations

Governance is exposed as pluggable components for visual pipeline builders.

- **Haystack:** Components like `GovernancePolicyChecker`, `TrustGate`, and `AuditLogger` enable drag-and-drop governance in Haystack pipelines [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml:1-15]().
- **LangGraph:** `TrustGate` and `PolicyCheckpoint` nodes for stateful graph governance via `LangGraphKernel` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:92-92]().
- **Flowise/Langflow:** Specialized governance and audit nodes for low-code flow orchestration [agent-governance-python/agentmesh-integrations/flowise-agentmesh/pyproject.toml:1-15]().

For detailed usage, see [Visual and Low-Code Platform Integrations (Flowise, Langflow, Haystack, Mastra, LangGraph)](#7.5).

### Visual Component Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        PolicyYAML["governance.yaml"]
    end

    subgraph "CodeEntitySpace"
        subgraph "HaystackIntegration"
            GPC["GovernancePolicyChecker"]
            TG["TrustGate"]
            AL["AuditLogger"]
        end

        subgraph "Models"
            ATR["AgentTrustRecord"]
            AE["AuditEntry"]
        end
    end

    PolicyYAML --> GPC
    GPC --> TG
    TG --> ATR
    TG --> AL
    AL --> AE
```
Sources: [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:68-115](), [agent-governance-python/agentmesh-integrations/haystack-agentmesh/pyproject.toml:1-15]()

---

## RL Training Governance

The `agent-lightning` package provides integration for reinforcement learning workflows, ensuring that agents are trained within safety boundaries.

- **GovernedRunner:** Orchestrates RL training loops with policy checks.
- **PolicyReward:** Converts policy violations into reward penalties to steer agent behavior during training.

For detailed usage, see [RL Training Governance (Agent Lightning)](#7.4).

---

## Summary of Key Integration Entities

| Framework / Protocol | Integration Type | Key Code Entities |
| :--- | :--- | :--- |
| **LangChain** | Adapter | `LangChainKernel` [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98](), `GovernanceMiddleware` |
| **AutoGen** | Adapter | `AutoGenKernel` [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90](), `GovernanceInterventionHandler` |
| **Google ADK** | Adapter | `GoogleADKKernel` [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:189](), `ADKExecutionContext` |
| **Haystack** | Component | `GovernancePolicyChecker`, `TrustGate`, `AuditLogger` |
| **Semantic Kernel** | Adapter | `SemanticKernelWrapper` [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:84](), `SKContext` |
| **AWS Bedrock** | Adapter | `BedrockKernel` [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:136](), `BedrockContext` |
| **Pydantic AI** | Adapter | `PydanticAIKernel` [agent-governance-python/agent-os/src/agent_os/integrations/__init__.py:109](), `GovernanceCapability` |

Sources: [agent-governance-python/agent-os/src/agent_os/integrations/langchain_adapter.py:98-107](), [agent-governance-python/agent-os/src/agent_os/integrations/autogen_adapter.py:90-126](), [agent-governance-python/agent-os/src/agent_os/integrations/google_adk_adapter.py:156-199](), [agent-governance-python/agent-os/src/agent_os/integrations/semantic_kernel_adapter.py:59-84](), [agent-governance-python/agent-os/src/agent_os/integrations/bedrock_adapter.py:120-136]()

---

