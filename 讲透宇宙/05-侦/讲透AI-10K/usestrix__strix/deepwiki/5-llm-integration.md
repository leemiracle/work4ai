<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 5 LLM Integration · fetched 2026-11-19 -->

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/llm/__init__.py](strix/llm/__init__.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how Strix integrates with Large Language Models (LLMs) to power its autonomous penetration-testing agents. The LLM integration layer handles provider configuration via `LlmSettings`, model routing through `StrixProvider`, prompt and input construction, and context management across various backends [strix/config/models.py:21-23](), [strix/config/settings.py:29-97](). 

As a parent page, this document summarizes the key architectural pillars. For deep technical details, implementation specifics, and configuration guides, refer to the child pages:
- [Model Providers and Routing](#5.1) — Details on `StrixProvider`, guard model wrappers (`_TurnGuardModel`, `_NonStreamingModel`, `_CodexResponsesModel`), retry policies, tool-call ID handling, and stream idle timeouts [strix/config/models.py:71-178](), [strix/config/settings.py:79-84]().
- [Inputs, Prompts and Model Settings](#5.2) — Details on `build_root_task`, `build_scope_context`, `child_initial_input`, `make_model_settings`, and prompt caching injection points [strix/core/inputs.py:108](), [tests/test_inputs.py:11-16]().
- [Context Budget and Compaction](#5.3) — Details on context window accounting, auto-compaction, history truncation, summarization, and tool output limits [strix/config/settings.py:120-138]().
- [Provider Setup Guides](#5.4) — Provider-specific configuration instructions under `docs/llm-providers` for OpenAI, Anthropic, Azure, Bedrock, Vertex, OpenRouter, Novita, local models, and ChatGPT subscription auth [tests/test_models.py:21-86]().

Sources: [strix/config/models.py:21-43](), [strix/config/settings.py:29-138](), [tests/test_models.py:21-86]()

---

## Architecture Overview

Strix bridges high-level security agent logic and low-level provider APIs using a modular provider architecture [strix/config/models.py:21-22](). The subsystem translates user targets into structured tasks, configures model settings like reasoning effort and prompt caching, and wraps responses to handle provider quirks, timeouts, or streaming limitations [strix/config/models.py:82-178](), [strix/config/settings.py:58-90]().

Title: "LLM Integration and Routing Architecture"
```mermaid
graph TB
    subgraph "strix/config/settings.py"
        LlmSettings["LlmSettings"]
        ContextSettings["ContextSettings"]
    end

    subgraph "strix/core/inputs.py"
        build_root_task["build_root_task"]
        make_model_settings["make_model_settings"]
        child_initial_input["child_initial_input"]
    end

    subgraph "strix/config/models.py"
        StrixProvider["StrixProvider"]
        MultiProvider["MultiProvider"]
        CodexModel["_CodexResponsesModel"]
        NonStreamingModel["_NonStreamingModel"]
        TurnGuardModel["_TurnGuardModel"]
    end

    LlmSettings --> StrixProvider
    build_root_task --> MultiProvider
    make_model_settings --> MultiProvider
    StrixProvider --> MultiProvider
    MultiProvider --> CodexModel
    MultiProvider --> NonStreamingModel
    MultiProvider --> TurnGuardModel
    ContextSettings --> StrixProvider
```

Sources: [strix/config/models.py:21-178](), [strix/config/settings.py:29-138](), [strix/core/inputs.py:108-172]()

---

## 5.1. Model Providers and Routing

Strix uses `StrixProvider` and `MultiProvider` to interface with different LLM vendors [strix/config/models.py:21-22](). To handle provider-specific edge cases, the system wraps models in specialized classes such as `_TurnGuardModel`, `_NonStreamingModel` (for gateways lacking Server-Sent Events), and `_CodexResponsesModel` (for ChatGPT subscription backends) [strix/config/models.py:82-178](), [tests/test_models.py:176-178](). Robust error handling, including statusless mid-stream error retries and configurable timeout thresholds (`LLM_TIMEOUT`, `LLM_STREAM_IDLE_TIMEOUT`), ensures resilience against transient quota or connection failures [strix/config/models.py:72-80](), [strix/config/settings.py:79-84]().

For details, see [Model Providers and Routing](#5.1).

Sources: [strix/config/models.py:21-178](), [strix/config/settings.py:79-84](), [tests/test_models.py:176-178]()

---

## 5.2. Inputs, Prompts and Model Settings

Scan configuration and targets are translated into execution prompts via pure input builders like `build_root_task`, `build_scope_context`, and `child_initial_input` [strix/core/inputs.py:108-172](), [tests/test_inputs.py:11-16](). Model parameters—including reasoning efforts (`STRIX_REASONING_EFFORT`) and prompt caching injection points for providers—are assembled dynamically using `make_model_settings` [strix/config/settings.py:58-66](), [tests/test_inputs.py:65-90]().

For details, see [Inputs, Prompts and Model Settings](#5.2).

Sources: [strix/config/settings.py:58-66](), [strix/core/inputs.py:108-172](), [tests/test_inputs.py:11-90]()

---

## 5.3. Context Budget and Compaction

To prevent agent memory overflow during extensive penetration-testing workflows, Strix monitors context window utilization through `ContextSettings` [strix/config/settings.py:120-138](). It applies auto-compaction, history truncation, summarization, and strict token/line limits on tool outputs via helpers like `TurnToolCallLimiter` to keep token usage within model limits [strix/config/models.py:45](), [strix/config/settings.py:125-133]().

For details, see [Context Budget and Compaction](#5.3).

Sources: [strix/config/models.py:45](), [strix/config/settings.py:120-138]()

---

## 5.4. Provider Setup Guides

Strix supports a wide range of upstream providers and local execution models. Configuration schemas and environment variables (`STRIX_LLM`, `LLM_API_KEY`, `LLM_API_BASE`) are documented under `docs/llm-providers` [strix/config/settings.py:32-52](), [tests/test_models.py:21-86](). This includes setup instructions for OpenAI, Anthropic, Azure, Amazon Bedrock, Google Vertex AI, OpenRouter, Novita, local models, and ChatGPT subscription authentication [tests/test_models.py:55-98]().

For details, see [Provider Setup Guides](#5.4).

Sources: [strix/config/settings.py:32-52](), [tests/test_models.py:21-98]()

---

