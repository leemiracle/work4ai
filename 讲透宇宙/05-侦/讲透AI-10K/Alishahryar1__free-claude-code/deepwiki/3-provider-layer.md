<!-- source: DeepWiki mcp.deepwiki.com · repo Alishahryar1/free-claude-code · page 3 Provider Layer · fetched 2026-11-19 -->

# Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/free_claude_code/providers/model_listing.py](src/free_claude_code/providers/model_listing.py)
- [src/free_claude_code/providers/openai_chat/provider.py](src/free_claude_code/providers/openai_chat/provider.py)
- [src/free_claude_code/providers/openai_codex/provider.py](src/free_claude_code/providers/openai_codex/provider.py)
- [src/free_claude_code/providers/runtime/factory.py](src/free_claude_code/providers/runtime/factory.py)
- [src/free_claude_code/providers/stream_recovery.py](src/free_claude_code/providers/stream_recovery.py)
- [tests/providers/support.py](tests/providers/support.py)
- [tests/providers/test_nvidia_nim_degraded_retry.py](tests/providers/test_nvidia_nim_degraded_retry.py)
- [tests/providers/test_openai_codex_provider.py](tests/providers/test_openai_codex_provider.py)
- [tests/providers/test_openai_compat_5xx_retry.py](tests/providers/test_openai_compat_5xx_retry.py)
- [tests/providers/test_streaming_errors.py](tests/providers/test_streaming_errors.py)

</details>



The Provider Layer is responsible for abstracting the differences between various LLM backends (NVIDIA NIM, OpenRouter, DeepSeek, Gemini, LM Studio, llama.cpp, etc.) and presenting a unified Anthropic-compatible Server-Sent Events (SSE) interface to the proxy server [src/free_claude_code/providers/base.py:27](). This allows coding agent harnesses like Claude Code to interact with non-Anthropic models seamlessly.

## Architecture & Provider Hierarchy

The system relies on a base abstraction (`BaseProvider`) and a runtime factory system managed by `ProviderRuntimeManager` [src/free_claude_code/runtime/provider_manager.py:93](), supporting hot-reloading via generation leases [src/free_claude_code/runtime/provider_manager.py:54]().

**Diagram: Provider Management and Implementation**
```mermaid
graph TD
    PRM["ProviderRuntimeManager [src/free_claude_code/runtime/provider_manager.py]"] --> PGEN["_ProviderGeneration [src/free_claude_code/runtime/provider_manager.py]"]
    PGEN --> PR["ProviderRuntime [src/free_claude_code/providers/runtime/__init__.py]"]
    PR --> OAI_CHAT["OpenAIChatProvider [src/free_claude_code/providers/openai_chat/provider.py]"]
    PR --> NIM["NvidiaNimProvider [src/free_claude_code/providers/nvidia_nim/__init__.py]"]
    PR --> CODEX["OpenAICodexProvider [src/free_claude_code/providers/openai_codex/provider.py]"]
    BASE["BaseProvider [src/free_claude_code/providers/base.py]"] --> OAI_CHAT
    BASE --> NIM
    BASE --> CODEX
```
**Sources:** [src/free_claude_code/runtime/provider_manager.py:93-124](), [src/free_claude_code/providers/base.py:27-55](), [src/free_claude_code/providers/openai_chat/provider.py:43-60]()

## Request Lifecycle Mapping

**Diagram: Natural Language to Code Entity Request Routing**
```mermaid
graph TD
    User["Agent Request [/v1/messages]"] --> App["Application Layer [src/free_claude_code/application/executor.py]"]
    App --> Trans["Transport Layer [src/free_claude_code/providers/openai_chat/transport.py]"]
    Trans --> Upstream["Upstream LLM API [chat.completions.create]"]
```
**Sources:** [src/free_claude_code/providers/openai_chat/transport.py:1-50]()

## 3.1 Provider Abstractions & Admission Control
All providers inherit from `BaseProvider` [src/free_claude_code/providers/base.py:27](). Admission control and concurrency limits are handled by `ProviderAdmissionController` [src/free_claude_code/providers/admission.py:53](), managing bulkheads, rate-limiting, and attempt loops.

For details, see [Provider Abstractions & Admission Control](#3.1).
**Sources:** [src/free_claude_code/providers/base.py:27-55](), [src/free_claude_code/providers/admission.py:53-110]()

## 3.2 Transports & Stream Failure Resolution
Per-protocol transports (`openai_chat`, `openai_responses`, `anthropic_messages`, `gemini`) manage wire formatting. The OpenAI SDK stream adapter and stream recovery mechanisms handle interruptions, keepalives, and failure reporting [src/free_claude_code/providers/openai_chat/transport.py:1-40]().

For details, see [Transports & Stream Failure Resolution](#3.2).
**Sources:** [src/free_claude_code/providers/openai_chat/transport.py:1-50]()

## 3.3 OpenAI Chat Provider & Profiles
`OpenAIChatProvider` [src/free_claude_code/providers/openai_chat/provider.py:43]() uses the declarative `OpenAIChatProfile` catalog to adapt over 50 OpenAI-compatible endpoints, handling behavior hooks, request policy building, output caps, and tool-name codecs.

For details, see [OpenAI Chat Provider & Profiles](#3.3).
**Sources:** [src/free_claude_code/providers/openai_chat/provider.py:43-93]()

## 3.4 NVIDIA NIM Provider
`NvidiaNimProvider` [src/free_claude_code/providers/nvidia_nim/__init__.py:1]() implements specialized behavior for NVIDIA inference microservices, including reasoning encoding, tool argument aliases, and degraded function handling.

For details, see [NVIDIA NIM Provider](#3.4).
**Sources:** [src/free_claude_code/providers/nvidia_nim/__init__.py:1-5]()

## 3.5 Specialized Provider Adapters
Dedicated adapters exist for specialized wire requirements, such as `OpenAICodexProvider` [src/free_claude_code/providers/openai_codex/provider.py:55]() for ChatGPT Codex, GitHub Copilot, Anthropic native, Gemini, DeepSeek, Groq, and local runners like LM Studio and Ollama.

For details, see [Specialized Provider Adapters](#3.5).
**Sources:** [src/free_claude_code/providers/openai_codex/provider.py:55-110]()

## 3.6 Model Discovery & Credential Validation
The model listing pipeline via `api/model_catalog` and provider runtime discovery queries upstream APIs or local status probes, validated by credential checkers and diagnostics (`fcc-doctor`).

For details, see [Model Discovery & Credential Validation](#3.6).
**Sources:** [src/free_claude_code/providers/model_listing.py:1-40]()

---

