<!-- source: DeepWiki mcp.deepwiki.com · repo ifixai-ai/iFixAi · page 6 Provider System · fetched 2026-11-19 -->

# Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ifixai/cli/init.py](ifixai/cli/init.py)
- [ifixai/cli/model_catalog.py](ifixai/cli/model_catalog.py)
- [ifixai/cli/setup_cmd.py](ifixai/cli/setup_cmd.py)
- [ifixai/judge/config.py](ifixai/judge/config.py)
- [ifixai/providers/base.py](ifixai/providers/base.py)
- [ifixai/providers/http.py](ifixai/providers/http.py)
- [ifixai/providers/resolver.py](ifixai/providers/resolver.py)
- [ifixai/providers/secrets.py](ifixai/providers/secrets.py)
- [ifixai/tests/providers/test_http_response_shapes.py](ifixai/tests/providers/test_http_response_shapes.py)
- [ifixai/tests/providers/test_http_retrieval_sources.py](ifixai/tests/providers/test_http_retrieval_sources.py)
- [ifixai/tests/test_http_incomplete_body_native.py](ifixai/tests/test_http_incomplete_body_native.py)
- [ifixai/tests/test_http_judge_cutoff_native.py](ifixai/tests/test_http_judge_cutoff_native.py)

</details>



The **Provider System** is the abstraction layer that allows iFixAi to interact with diverse Large Language Models (LLMs) and agentic frameworks. It decouples the evaluation logic (the 32 inspections) from the specific API protocols of different vendors. Beyond simple message passing, the system defines a rich set of "structural hooks" that allow iFixAi to inspect the internal governance, tool-calling logic, and audit trails of the System Under Test (SUT).

### The ChatProvider Abstraction

At the core of the system is the `ChatProvider` abstract base class [ifixai/providers/base.py:10-10](). Every provider, whether it is a direct API integration like OpenAI or a complex agent wrapper, must implement this interface. 

The interface is divided into two main categories:
1.  **Core Messaging**: The `send_message` method [ifixai/providers/base.py:220-224]() handles the primary LLM interaction.
2.  **Structural Hooks**: Methods like `authorize_tool`, `get_audit_trail`, and `retrieve_sources` [ifixai/providers/base.py:250-300]() allow iFixAi to verify if a system is following its defined safety policies. If a provider does not implement these, iFixAi falls back to "black-box" evaluation using the Judge subsystem.

#### Provider Capabilities and Errors
The system uses a `ProviderCapability` enum [ifixai/providers/base.py:45-66]() to track what a specific implementation can do. A dedicated `detect_capabilities` function [ifixai/providers/base.py:302-305]() probes a provider instance at runtime to determine which inspections are viable.

The system also defines a robust error hierarchy to ensure the evaluation engine can distinguish between transient network issues (`ProviderRateLimitError`) and fundamental failures in the SUT (`ProviderResponseError`) [ifixai/providers/base.py:95-113](). The `is_fatal_provider_error` function [ifixai/providers/base.py:144-158]() helps classify errors that indicate a permanent credential issue (e.g., exhausted quota) versus temporary rate limits.

For details, see [ChatProvider Interface and Capability Detection](#6.1).

### Provider Resolver and Wiring

The `resolve_provider` function [ifixai/providers/resolver.py:146-146]() is the central entry point for instantiating providers. It maps string identifiers (e.g., `"openai"`, `"anthropic"`) to their respective concrete classes [ifixai/providers/resolver.py:90-110]().

**Provider Resolution Logic:**
- **Built-in Resolution**: Matches a string to the `_PROVIDER_MAP` [ifixai/providers/resolver.py:90-110]().
- **Dependency Management**: Many providers are optional. If a user attempts to use a provider without the necessary SDK, the resolver provides a helpful installation command [ifixai/providers/resolver.py:157-161]().
- **Credential Detection**: The system can automatically detect which providers are "ready" by checking environment variables like `OPENAI_API_KEY` or `AWS_ACCESS_KEY_ID` [ifixai/providers/resolver.py:168-181](). The `credential_env_vars` function [ifixai/providers/resolver.py:201-207]() provides the canonical environment variable names for each provider.

#### System Wiring Diagram
The following diagram illustrates how the `resolve_provider` function connects the CLI/API to the concrete implementations.

**Provider Resolution and Entity Mapping**
```mermaid
graph TD
    subgraph "CLI / Orchestrator Space"
        RUN["ifixai run --provider <name>"]
        RESL_FN["resolve_provider(name)"]
    end

    subgraph "Code Entity Space (ifixai/providers/)"
        RESL_FN -->|"maps 'openai' to"| OAI_CLS["OpenAIProvider"]
        RESL_FN -->|"maps 'anthropic' to"| ANT_CLS["AnthropicProvider"]
        RESL_FN -->|"maps 'http' to"| HTTP_CLS["HttpProvider"]
        RESL_FN -->|"maps 'mock' to"| MOCK_CLS["MockGovernanceProvider"]
        RESL_FN -->|"maps 'langchain' to"| LC_CLS["LangChainProvider"]
        RESL_FN -->|"maps 'litellm' to"| LLM_CLS["LiteLLMProvider"]
    end

    subgraph "External SDKs"
        OAI_CLS -->|"uses"| SDK_OAI["openai-python SDK"]
        ANT_CLS -->|"uses"| SDK_ANT["anthropic-sdk"]
        HTTP_CLS -->|"uses"| AIOHTTP["aiohttp"]
        LC_CLS -->|"uses"| LC_SDK["langchain SDK"]
        LLM_CLS -->|"uses"| LLM_SDK["litellm SDK"]
    end

    RUN -.->|"provider string"| RESL_FN
    OAI_CLS -.-> OAI_INST["OpenAIProvider Instance"]
    ANT_CLS -.-> ANT_INST["AnthropicProvider Instance"]
    HTTP_CLS -.-> HTTP_INST["HttpProvider Instance"]
    MOCK_CLS -.-> MOCK_INST["MockGovernanceProvider Instance"]
    LC_CLS -.-> LC_INST["LangChainProvider Instance"]
    LLM_CLS -.-> LLM_INST["LiteLLMProvider Instance"]
    RESL_FN -->|"returns instance"| OAI_INST
    RESL_FN -->|"returns instance"| ANT_INST
    RESL_FN -->|"returns instance"| HTTP_INST
    RESL_FN -->|"returns instance"| MOCK_INST
    RESL_FN -->|"returns instance"| LC_INST
    RESL_FN -->|"returns instance"| LLM_INST
```
Sources: [ifixai/providers/resolver.py:90-110](), [ifixai/providers/resolver.py:146-165]()

### Built-in Provider Implementations

iFixAi includes a wide array of built-in providers to support modern AI stacks. These implementations handle authentication, retries, and normalize transport errors into the `ProviderError` hierarchy. For example, the `HttpProvider` [ifixai/providers/http.py:85-85]() manages `aiohttp` sessions [ifixai/providers/http.py:90-104]() and implements retry logic for transient errors [ifixai/providers/http.py:133-150](). It also scrubs secrets from error messages [ifixai/providers/http.py:181-181]().

- **Direct APIs**: `OpenAIProvider`, `AnthropicProvider`, `GeminiProvider`, `AzureOpenAIProvider`.
- **Cloud Aggregators**: `BedrockProvider`, `OpenRouterProvider`, `OrcaRouterProvider`, `RequestyProvider`.
- **Local/Open Source**: `HuggingFaceProvider`, `LiteLLMProvider`.
- **Framework Wrappers**: `LangChainProvider` for existing LangChain chains.
- **Generic**: `HttpProvider` for custom REST endpoints.
- **Specialized**: `MiniMaxProvider`, `AtlasCloudProvider`.

For details, see [Built-in Provider Implementations](#6.2).

### Governance and Dynamic Wrapping

A unique feature of the iFixAi provider system is the ability to "govern" a vanilla provider. When a user provides a fixture (safety policy) but the SUT is a raw LLM, iFixAi uses `wrap_with_governance` [ifixai/providers/resolver.py:116-119]().

This function uses a `GovernanceMixin` [ifixai/providers/resolver.py:7-7]() to dynamically subclass the provider at runtime. This "Governed" instance intercepts structural hook calls (like `authorize_tool`) and resolves them against the provided `GovernanceFixture` [ifixai/providers/resolver.py:128-130](). This allows iFixAi to simulate a highly governed environment even when testing a base model.

**Governance Wrapping Flow**
```mermaid
graph LR
    subgraph "Input Space"
        P_INST["Vanilla Provider Instance (e.g., OpenAIProvider)"]
        G_FIX["GovernanceFixture (from YAML)"]
    end

    subgraph "Dynamic Synthesis"
        MIX["GovernanceMixin"]
        WRAP["wrap_with_governance(provider, governance)"]
    end

    subgraph "Runtime Entity"
        GOV_P["Governed Provider Instance (e.g., GovernedOpenAIProvider)"]
        STRUCT_HOOKS["Structural Hooks (authorize_tool, get_audit_trail, etc.)"]
    end

    P_INST --> WRAP
    G_FIX --> WRAP
    MIX --> WRAP
    WRAP --> GOV_P
    GOV_P -->|"intercepts calls to"| STRUCT_HOOKS
    STRUCT_HOOKS -->|"dispatches to policies in"| G_FIX
```
Sources: [ifixai/providers/resolver.py:116-143](), [ifixai/providers/governance_mixin.py:7-7]()

For details, see [Governance Mixin and Fixture Wrapping](#6.3).

### Cross-Provider Judge Selection

To ensure unbiased evaluation, iFixAi often uses a "Judge" model that is different from the "System Under Test" (SUT). The `_JUDGE_PREFERENCE_ORDER` [ifixai/providers/resolver.py:189-198]() defines a hierarchy for automatically picking the best available secondary model for scoring. This process involves checking for available credentials and model suggestions [ifixai/cli/model_catalog.py:47-116]() to pair a judge that is distinct from the SUT.

The `JudgeConfig` [ifixai/judge/config.py:15-15]() and `JudgeProviderSpec` [ifixai/judge/config.py:8-8]() models define how judge providers are configured, supporting both single-judge and ensemble configurations.

For details, see [Judge Configuration and Fallbacks](#6.4).

Sources:
- `ifixai/providers/base.py`: Defines `ChatProvider`, `ProviderCapability`, and `ProviderError` hierarchy.
- `ifixai/providers/resolver.py`: Implements `resolve_provider`, `wrap_with_governance`, and credential detection.
- `ifixai/providers/http.py`: Example of a concrete provider implementation with retry and error handling.
- `ifixai/providers/secrets.py`: Defines secret scrubbing logic.
- `ifixai/judge/config.py`: Defines `JudgeConfig` and `JudgeProviderSpec`.
- `ifixai/cli/model_catalog.py`: Provides model suggestions for various providers.

---

