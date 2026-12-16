<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · extra page Engine Layer & Vendored lm15 · fetched 2026-11-19 -->

# Engine Layer & Vendored lm15

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dspy/_vendor/lm15-provenance.txt](dspy/_vendor/lm15-provenance.txt)
- [dspy/_vendor/lm15/__init__.py](dspy/_vendor/lm15/__init__.py)
- [dspy/_vendor/lm15/_version.py](dspy/_vendor/lm15/_version.py)
- [dspy/_vendor/lm15/_vet_managed.py](dspy/_vendor/lm15/_vet_managed.py)
- [dspy/_vendor/lm15/compat.py](dspy/_vendor/lm15/compat.py)
- [dspy/_vendor/lm15/doctor.py](dspy/_vendor/lm15/doctor.py)
- [dspy/_vendor/lm15/judgments.py](dspy/_vendor/lm15/judgments.py)
- [dspy/_vendor/lm15/providers/anthropic.py](dspy/_vendor/lm15/providers/anthropic.py)
- [dspy/_vendor/lm15/providers/async_base.py](dspy/_vendor/lm15/providers/async_base.py)
- [dspy/_vendor/lm15/providers/base.py](dspy/_vendor/lm15/providers/base.py)
- [dspy/_vendor/lm15/providers/common.py](dspy/_vendor/lm15/providers/common.py)
- [dspy/_vendor/lm15/providers/gemini.py](dspy/_vendor/lm15/providers/gemini.py)
- [dspy/_vendor/lm15/providers/openai.py](dspy/_vendor/lm15/providers/openai.py)
- [dspy/_vendor/lm15/providers/openai_chat.py](dspy/_vendor/lm15/providers/openai_chat.py)
- [dspy/_vendor/lm15/providers/typesafe.py](dspy/_vendor/lm15/providers/typesafe.py)
- [dspy/_vendor/lm15/registry.py](dspy/_vendor/lm15/registry.py)
- [dspy/_vendor/lm15/router.py](dspy/_vendor/lm15/router.py)
- [dspy/_vendor/lm15/serde.py](dspy/_vendor/lm15/serde.py)
- [dspy/_vendor/lm15/types.py](dspy/_vendor/lm15/types.py)
- [dspy/_vendor/lm15/vet.py](dspy/_vendor/lm15/vet.py)
- [dspy/clients/backend_selection.py](dspy/clients/backend_selection.py)
- [dspy/clients/lm15_boundary.py](dspy/clients/lm15_boundary.py)
- [dspy/clients/requests.py](dspy/clients/requests.py)
- [tests/clients/test_lm15_boundary.py](tests/clients/test_lm15_boundary.py)
- [tests/clients/test_lm15_rc3_integration.py](tests/clients/test_lm15_rc3_integration.py)
- [tests/clients/test_lm_schema_conversion.py](tests/clients/test_lm_schema_conversion.py)
- [tests/clients/test_registered_providers.py](tests/clients/test_registered_providers.py)

</details>



The Engine Layer sits directly beneath DSPy's high-level client abstractions (`dspy.LM`), handling the translation of canonical requests into provider-specific wire payloads, transport execution, streaming normalization, and error handling. The core of this subsystem is powered by `dspy/clients/engines` and the vendored high-performance provider stack `dspy/_vendor/lm15` (version 2.2.0) [dspy/_vendor/lm15-provenance.txt:1-8]().

---

## 1. Engine Layer Architecture (`dspy/clients/engines`)

The engine layer provides a unified execution interface through which all model calls flow. Engines decouple the execution logic from the provider-specific SDKs by adopting a standardized request-response contract: `complete(request) -> Response`.

### Key Engine Implementations
- **`lm15_engine`**: The primary engine adapter interfacing with the vendored `lm15` library. It maps DSPy requests into canonical `lm15.Request` objects, handling native structured outputs, tool calls, and robust error mapping.
- **`litellm_engine`**: A compatibility engine routing requests through LiteLLM for broad multi-provider coverage where native `lm15` adapters are bypassed or unavailable.
- **`dummy_engine`**: A deterministic mock engine used for unit testing, offline execution, and dry-run tracing.
- **`lifecycle`**: Manages engine initialization, resource cleanup, and execution context boundaries across synchronous and asynchronous calls.

```mermaid
graph TD
    subcode ["Natural Language Space & Client Code"]
        A["dspy.LM('openai/gpt-4o')"] --> B["dspy.clients.execution.prepare()"]
    end
    
    subcode2 ["Engine Layer Code Entity Space"]
        B --> C["dspy.clients.engines.lifecycle"]
        C --> D{"Engine Selection"}
        D -->|"engine='lm15'"| E["dspy.clients.engines.lm15_engine"]
        D -->|"engine='litellm'"| F["dspy.clients.engines.litellm_engine"]
        D -->|"engine='dummy'"| G["dspy.clients.engines.dummy_engine"]
        E --> H["dspy._vendor.lm15.router.LMRouter"]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 1: Engine Layer Routing and Dispatch Flow.*

Sources: `tests/clients/test_registered_providers.py:19-33](), [dspy/_vendor/lm15/router.py:100-110]()`

---

## 2. Vendored `lm15` Core Subsystems (`dspy/_vendor/lm15`)

The vendored `lm15` library is structured as a minimalist, zero-dependency-overhead provider stack. It avoids heavyweight client SDKs in favor of direct HTTP/WebSocket transports and clean structural mapping.

### Core Modules
- **`types.py`**: Declares immutable data structures representing the canonical wire model: `Request`, `Response`, `Message`, `Config`, `Usage`, `StreamEvent`, and content parts (`TextPart`, `ImagePart`, `ToolCallPart`).
- **`router.py`**: Implements `LMRouter` and `AsyncLMRouter`, resolving model strings via a strict four-rung lookup hierarchy [dspy/_vendor/lm15/router.py:2-22]().
- **`registry.py`**: Registers native providers, provider definitions, and compatibility configurations (`PROVIDERS`, `register_provider`) [tests/clients/test_registered_providers.py:21-33]().
- **`serde.py`**: Provides serialization and deserialization utilities for request/response auditing and state persistence.

| Module / Component | Responsibility | Key Classes / Functions |
| :--- | :--- | :--- |
| `dspy/_vendor/lm15/types.py` | Canonical request/response data contracts | `Request`, `Response`, `Message`, `Config`, `Usage` |
| `dspy/_vendor/lm15/router.py` | Four-rung model string resolution and routing | `LMRouter`, `AsyncLMRouter`, `RouteRule`, `DEFAULT_RULES` |
| `dspy/_vendor/lm15/registry.py` | Provider definition and capability mapping | `ProviderDefinition`, `RegisteredProvider`, `register_provider` |
| `dspy/_vendor/lm15/serde.py` | Call result and payload serialization | `dump`, `load`, serialization helpers |

Sources: `dspy/_vendor/lm15/router.py:73-110](), [tests/clients/test_registered_providers.py:1-33]()`

---

## 3. Provider Implementation Stack

The provider implementations translate canonical requests into specific vendor API schemas (OpenAI, Anthropic, Gemini, etc.) and parse their responses back into `lm15` structures.

### Provider Adapters & Async Mirroring
- **`openai.py` & `openai_chat.py`**: Handle OpenAI Responses API and legacy Chat Completions dialects, managing structured json schemas, strict mode requirements, and cache breakpoints [tests/clients/test_lm_schema_conversion.py:1-77](), [dspy/_vendor/lm15/providers/openai.py:1-40](), [dspy/_vendor/lm15/providers/openai_chat.py:1-35]().
- **`anthropic.py`**: Implements the Anthropic Messages API dialect, supporting prompt caching, thinking blocks, and strict schema output configurations [dspy/_vendor/lm15/providers/anthropic.py:1-68]().
- **`gemini.py`**: Manages Google Gemini content generation, OpenAPI schema translation, and logprobs handling [dspy/_vendor/lm15/providers/gemini.py:1-36]().
- **`async_base.py`**: Provides `AsyncBaseProviderLM` and asynchronous mirrors for all provider classes via composition, separating transport execution from pure request building and response parsing [dspy/_vendor/lm15/providers/async_base.py:1-15]().

```mermaid
graph TD
    subcode ["Natural Language Execution Call"]
        req ["dspy.LM.complete(request)"] --> prep ["dspy.clients.execution.prepare()"]
    end

    subcode2 ["Vendored lm15 Code Entity Space"]
        prep --> router ["dspy._vendor.lm15.router.LMRouter.resolve()"]
        router -->|"OpenAI"| openailm ["dspy._vendor.lm15.providers.openai.OpenAILM"]
        router -->|"Anthropic"| anthropiclm ["dspy._vendor.lm15.providers.anthropic.AnthropicLM"]
        router -->|"Gemini"| geminilm ["dspy._vendor.lm15.providers.gemini.GeminiLM"]
        
        openailm --> trans ["dspy._vendor.lm15.transports.StdlibTransport"]
        anthropiclm --> trans
        geminilm --> trans
        
        trans --> net [HTTP Wire Transmission]
    end

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Diagram 2: Canonical Request Routing and Provider Dispatch.*

Sources: `dspy/_vendor/lm15/router.py:2-55](), [dspy/_vendor/lm15/providers/async_base.py:100-112]()`

---

## 4. Error Handling & Boundary Translation

Errors raised during remote model execution (such as `UnsupportedFeatureError`, `CollectionLimitError`, or rate-limit failures) are caught by the engine layer and wrapped into DSPy-specific exceptions via `dspy.clients.errors` [tests/clients/test_lm15_rc3_integration.py:10-78]().

```python
# Example error translation flow in lm15 boundary
try:
    response = engine.complete(request)
except lm15.UnsupportedFeatureError as e:
    raise wrap_error(e, model=lm.model)
```

Sources: `tests/clients/test_lm15_rc3_integration.py:10-116](), [dspy/clients/errors.py]()`

---

