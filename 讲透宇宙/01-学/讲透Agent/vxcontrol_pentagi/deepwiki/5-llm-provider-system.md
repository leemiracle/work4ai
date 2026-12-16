<!-- source: DeepWiki mcp.deepwiki.com · repo vxcontrol/pentagi · page 5 LLM Provider System · fetched 2026-11-13 -->

# LLM Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/cmd/ctester/main.go](backend/cmd/ctester/main.go)
- [backend/cmd/ctester/report.go](backend/cmd/ctester/report.go)
- [backend/docs/llms_how_to.md](backend/docs/llms_how_to.md)
- [backend/pkg/cast/chain_ast.go](backend/pkg/cast/chain_ast.go)
- [backend/pkg/cast/chain_ast_test.go](backend/pkg/cast/chain_ast_test.go)
- [backend/pkg/controller/context.go](backend/pkg/controller/context.go)
- [backend/pkg/database/converter/converter_test.go](backend/pkg/database/converter/converter_test.go)
- [backend/pkg/providers/anthropic/anthropic.go](backend/pkg/providers/anthropic/anthropic.go)
- [backend/pkg/providers/bedrock/bedrock.go](backend/pkg/providers/bedrock/bedrock.go)
- [backend/pkg/providers/helpers.go](backend/pkg/providers/helpers.go)
- [backend/pkg/providers/helpers_test.go](backend/pkg/providers/helpers_test.go)
- [backend/pkg/providers/pconfig/config.go](backend/pkg/providers/pconfig/config.go)
- [backend/pkg/providers/pconfig/config_test.go](backend/pkg/providers/pconfig/config_test.go)
- [backend/pkg/providers/performer.go](backend/pkg/providers/performer.go)
- [backend/pkg/providers/providers.go](backend/pkg/providers/providers.go)

</details>



## Purpose and Scope

The LLM Provider System implements a unified abstraction layer for integrating multiple Large Language Model (LLM) providers into PentAGI. This system manages provider lifecycle, configuration, model selection, and API calls to external LLM services. It supports eleven provider types including OpenAI, Anthropic, Gemini, Bedrock, Ollama, Custom, DeepSeek, GLM, Kimi, Qwen, and MiniMax, with both default and user-defined provider instances.

As a parent page, this document provides a high-level architectural overview of the LLM integration layer. For deep technical details, consult the child pages linked throughout this document.

For information about how agents use providers to execute tasks, see [AI Agent System](#7). For details on how providers are configured through the UI, see [Provider & Settings Management](#3.3).

Sources: [backend/pkg/providers/providers.go:51-141](), [backend/cmd/ctester/main.go:38-51]()

---

## Provider Controller & Factory

The `ProviderController` interface serves as the central orchestrator for all LLM interactions in PentAGI, handling provider registration, initialization, factory methods for flow and assistant providers, and default configuration loading [backend/pkg/providers/providers.go:51-141]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        [PC]["ProviderController (Interface)<br/>[backend/pkg/providers/providers.go:54]"]
        [PCImpl]["providerController (Struct)<br/>[backend/pkg/providers/providers.go:143]"]
        [BDC]["buildDefaultConfigs()<br/>[backend/pkg/providers/providers.go:168]"]
        [NPC]["NewProviderController()<br/>[backend/pkg/providers/providers.go:189]"]
    end

    subgraph "Natural Language Space"
        [REG]["Provider Registry"]
        [CFG]["Environment & YAML Configs"]
        [LIFECYCLE]["Provider Lifecycle Management"]
    end

    [CFG] --> [BDC]
    [REG] --> [BDC]
    [BDC] --> [NPC]
    [NPC] --> [PCImpl]
    [PCImpl] -.->|Implements| [PC]
    [PC] -.->|Manages| [LIFECYCLE]
```

For details on the `ProviderController` interface, registry, failover mechanisms, and lifecycle management, see [Provider Controller & Factory](#5.1).

Sources: [backend/pkg/providers/providers.go:51-187]()

---

## Provider Implementations

PentAGI integrates with a wide variety of LLM backends. Each provider implementation wraps a specific vendor SDK or API format via `langchaingo`, handling model parameters, token usage tracking, and tool-calling peculiarities.

The system registers default configurations for multiple provider types using `providerRegistry` [backend/pkg/providers/registry.go:46-141] (referenced via [backend/pkg/providers/providers.go:173]()). Supported providers include OpenAI, Anthropic, Gemini, Bedrock, Ollama, Custom, DeepSeek, GLM, Kimi, Qwen, MiniMax, xAI, and OpenAI-compatible services.

```mermaid
graph LR
    subgraph "Provider Implementations"
        [OpenAI]["OpenAI / Compatible"]
        [Anthropic]["Anthropic (Claude)"]
        [Bedrock]["AWS Bedrock"]
        [Ollama]["Ollama (Local)"]
        [Other]["DeepSeek, Gemini, Qwen, etc."]
    end

    subgraph "Code Entity Space"
        [Prov]["provider.Provider (Interface)"]
        [Conf]["pconfig.ProviderConfig"]
    end

    [OpenAI] --> [Prov]
    [Anthropic] --> [Prov]
    [Bedrock] --> [Prov]
    [Ollama] --> [Prov]
    [Other] --> [Prov]
    [Prov] --> [Conf]
```

For details on individual provider types, their YAML configurations (`config.yml`, `models.yml`), and API integration details, see [Provider Implementations](#5.2).

Sources: [backend/pkg/providers/providers.go:173-185](), [backend/pkg/providers/bedrock/bedrock.go:27-48](), [backend/pkg/providers/anthropic/anthropic.go:21-42]()

---

## Agent Configuration Matrix

PentAGI defines specialized agent types, each mapped to specific `ProviderOptionsType` roles (such as primary agent, coder, pentester, searcher, and reflector) [backend/pkg/providers/pconfig/config.go:141-173](). These configurations control parameters like temperature, maximum tokens, reasoning effort levels, and cost tracking structures (`CallUsage`) [backend/pkg/providers/pconfig/config.go:19-26]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        [AgentRole]["Agent Roles (Coder, Pentester, Assistant, etc.)"]
        [ModelSel]["Per-Agent Model & Reasoning Selection"]
    end

    subgraph "Code Entity Space"
        [PAT]["pconfig.ProviderOptionsType<br/>[backend/pkg/providers/pconfig/config.go:141]"]
        [AC]["pconfig.AgentConfig"]
        [PC]["pconfig.ProviderConfig"]
    end

    [AgentRole] --> [PAT]
    [ModelSel] --> [AC]
    [AC] --> [PC]
    [PAT] -.->|Identifies slots in| [PC]
```

For details on agent types, per-agent model selection, reasoning effort modes, and pricing structures, see [Agent Configuration Matrix](#5.3).

Sources: [backend/pkg/providers/pconfig/config.go:19-173]()

---

## Provider Testing & Validation

The codebase includes utility binaries and test frameworks such as `ctester` to validate provider configurations, verify routing rules, measure latency benchmarks, and run test suites across all agent roles [backend/cmd/ctester/main.go:38-51]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        [Main]["ctester main()<br/>[backend/cmd/ctester/main.go:38]"]
        [TestPrv]["tester.TestProvider()<br/>[backend/cmd/ctester/main.go:1200]"]
        [Cases]["cases.TestGroup"]
    end

    subgraph "Natural Language Space"
        [CLI]["CLI Flags (-type, -config, -workers)"]
        [Report]["Provider Test Report & Success Rates"]
    end

    [CLI] --> [Main]
    [Main] --> [TestPrv]
    [TestPrv] --> [Cases]
    [TestPrv] --> [Report]
```

For information on using `ctester`, test suites, success rates, and latency benchmarks, see [Provider Testing & Validation](#5.4).

Sources: [backend/cmd/ctester/main.go:38-51](), [backend/cmd/ctester/main.go:120-135]()

---

## Chain Summarization System

To manage context windows effectively and prevent token overflow during long-running agent loops, PentAGI incorporates a message chain summarization system. This is built around the `ChainAST` parser [backend/pkg/cast/chain_ast.go:39-42](), which organizes conversations into headers, sections, and body pairs.

```mermaid
graph TB
    subgraph "Code Entity Space"
        [AST]["cast.ChainAST<br/>[backend/pkg/cast/chain_ast.go:39]"]
        [Sec]["cast.ChainSection<br/>[backend/pkg/cast/chain_ast.go:46]"]
        [BP]["cast.BodyPair<br/>[backend/pkg/cast/chain_ast.go:61]"]
        [Sum]["csum.Summarizer"]
    end

    subgraph "Natural Language Space"
        [MsgChain]["Raw Message Chain"]
        [CompWindow]["Context Window Management"]
    end

    [MsgChain] --> [AST]
    [AST] --> [Sec]
    [Sec] --> [BP]
    [AST] --> [CompWindow]
    [CompWindow] --> [Sum]
```

For details on summarization strategies (Section, QA, BodyPair), `ChainAST` parsing, and context window management, see [Chain Summarization System](#5.5).

Sources: [backend/pkg/cast/chain_ast.go:39-67](), [backend/pkg/providers/providers.go:231-239]()

---

## Child Pages

- [Provider Controller & Factory](#5.1) — Explain the `ProviderController` interface, registry, failover, provider initialization, model selection, and provider lifecycle management.
- [Provider Implementations](#5.2) — Document the provider types (OpenAI, Anthropic, Gemini, Bedrock, Ollama, Custom, DeepSeek, GLM, Kimi, Qwen, MiniMax, xAI, OpenAI-compatible), their config/models YAML, and API integration.
- [Agent Configuration Matrix](#5.3) — Detail the agent types, per-agent model selection, reasoning effort levels, temperature/token parameters, and pricing structure.
- [Provider Testing & Validation](#5.4) — Explain `ctester` tool, provider test suites, success rates, latency benchmarks, example provider configs, and report files.
- [Chain Summarization System](#5.5) — Document the message chain summarization strategies (Section, QA, BodyPair), `ChainAST` parsing, and context window management.

---

