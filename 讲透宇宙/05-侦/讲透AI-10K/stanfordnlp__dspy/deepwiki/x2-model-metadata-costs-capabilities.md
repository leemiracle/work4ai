<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · extra page Model Metadata, Costs & Capabilities · fetched 2026-11-19 -->

# Model Metadata, Costs & Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/community/normalized-lm-api-migration.md](docs/docs/community/normalized-lm-api-migration.md)
- [docs/docs/learn/programming/tools.md](docs/docs/learn/programming/tools.md)
- [docs/docs/tutorials/custom_lm_engines/index.md](docs/docs/tutorials/custom_lm_engines/index.md)
- [dspy/clients/call_result.py](dspy/clients/call_result.py)
- [dspy/clients/capabilities.py](dspy/clients/capabilities.py)
- [dspy/clients/costs.py](dspy/clients/costs.py)
- [dspy/clients/engines/litellm_engine.py](dspy/clients/engines/litellm_engine.py)
- [dspy/clients/engines/lm15_engine.py](dspy/clients/engines/lm15_engine.py)
- [dspy/clients/execution.py](dspy/clients/execution.py)
- [dspy/clients/model_metadata/__init__.py](dspy/clients/model_metadata/__init__.py)
- [dspy/clients/model_metadata/provenance.json](dspy/clients/model_metadata/provenance.json)
- [dspy/clients/model_metadata/snapshot.json.gz](dspy/clients/model_metadata/snapshot.json.gz)
- [dspy/lm15.py](dspy/lm15.py)
- [dspy/utils/pickle_by_value.py](dspy/utils/pickle_by_value.py)
- [tests/adapters/conftest.py](tests/adapters/conftest.py)
- [tests/clients/test_backend_capabilities.py](tests/clients/test_backend_capabilities.py)
- [tests/clients/test_custom_engine_contract.py](tests/clients/test_custom_engine_contract.py)
- [tests/clients/test_engine_errors.py](tests/clients/test_engine_errors.py)
- [tests/clients/test_engine_failure_lifecycle.py](tests/clients/test_engine_failure_lifecycle.py)
- [tests/clients/test_gauntlet_followups.py](tests/clients/test_gauntlet_followups.py)
- [tests/clients/test_lm15_adaptations_and_timeouts.py](tests/clients/test_lm15_adaptations_and_timeouts.py)
- [tests/clients/test_lm_async_execution.py](tests/clients/test_lm_async_execution.py)
- [tests/clients/test_lm_call_contract.py](tests/clients/test_lm_call_contract.py)
- [tests/clients/test_lm_engine_execution.py](tests/clients/test_lm_engine_execution.py)
- [tests/clients/test_native_metadata.py](tests/clients/test_native_metadata.py)
- [tests/clients/test_prompt_cache.py](tests/clients/test_prompt_cache.py)
- [tests/test_vendored_lm15.py](tests/test_vendored_lm15.py)

</details>



This page documents DSPy’s subsystem for model metadata management, token-cost estimation, capability detection, and backend selection. DSPy bundles static provenance and metadata snapshots derived from upstream package releases without requiring external package dependencies at runtime, handles fine-grained cost accounting across usage tiers, evaluates model feature capabilities (`ModelSupport`), and drives engine selection via `select_backend`.

---

## 1. Bundled Model Metadata Snapshot & Provenance

DSPy includes a static metadata snapshot to provide capability flags and pricing rates without forcing network requests or heavy runtime dependencies like LiteLLM. The provenance of this snapshot is tracked via `dspy/clients/model_metadata/provenance.json` [dspy/clients/model_metadata/provenance.json:1-6]().

The provenance record details the source wheel, version, wheel SHA-256 hash, and snapshot SHA-256 hash:
```json
{
  "source": "https://files.pythonhosted.org/packages/2a/8e/45520278f600465f8e3d155e604ba17b4a10688e7be45260f8c0f673591b/litellm-1.108.3-cp310-abi3-macosx_10_12_x86_64.whl",
  "version": "1.108.3",
  "wheel_sha256": "8267641fce3803bb7a56bd6ff046d4919bbd079c96c9d9c1c4c43fdf96d5244c",
  "snapshot_sha256": "88c7b1aca7842e08f2e38b29b90b735c753c82b159ef946b1788066fd596eb49"
}
```
[dspy/clients/model_metadata/provenance.json:1-6]()

The compressed snapshot payload is stored in `dspy/clients/model_metadata/snapshot.json.gz` [dspy/clients/model_metadata/snapshot.json.gz:1-6](). At runtime, `metadata.model_info()` queries the catalog, attempting a remote fetch if enabled or falling back to the bundled snapshot when `LITELLM_LOCAL_MODEL_COST_MAP=True` is set [tests/clients/test_native_metadata.py:64-70, tests/clients/test_native_metadata.py:130-147]().

### Diagram: Metadata Snapshot and Provenance Architecture

```mermaid
graph TD
    UserQuery["User metadata query"] --> ModelInfo["metadata.model_info() in dspy/clients/model_metadata/__init__.py"]
    ModelInfo --> CheckEnv{{"Env LITELLM_LOCAL_MODEL_COST_MAP"}}
    CheckEnv -->|True| LoadSnapshot["_snapshot() loads dspy/clients/model_metadata/snapshot.json.gz"]
    CheckEnv -->|False| TryRemote["urllib.request.urlopen() upstream catalog"]
    TryRemote -->|Success| ReturnRemote["Adopt remote catalog data"]
    TryRemote -->|OSError / Fallback| LoadSnapshot
    LoadSnapshot --> Provenance["dspy/clients/model_metadata/provenance.json"]
```
Sources: `dspy/clients/model_metadata/provenance.json:1-7`, `dspy/clients/model_metadata/snapshot.json.gz:1-6`, `tests/clients/test_native_metadata.py:64-70`, `tests/clients/test_native_metadata.py:130-147`

---

## 2. Cost Accounting & Cost Estimation

Cost estimation is handled by `dspy.clients.costs.estimate_cost()` [dspy/clients/costs.py:12-26](). It accepts an lm15 `Response` object along with provider, model, and optional request context, returning either a calculated USD cost and provenance dictionary or `None` with an error reason [dspy/clients/costs.py:12-26]().

### Key Accounting Rules
- **Reported Costs:** If the response provider data contains hidden response costs (`_hidden_params.response_cost`), those are returned directly when namespaces are unconstrained [dspy/clients/costs.py:38-42]().
- **Exclusions:** Generated media (images, audio, video, documents), subscription-based billing (e.g., `claude-code`, `openai-codex`), and hosted tool fees return unknown pricing rather than claiming an incomplete bill from token counts alone [dspy/clients/costs.py:43-50]().
- **Tiered Pricing & Long Context:** Token rates factor in service tiers (`flex`, `priority`) and long-context thresholds (e.g., `_above_...k_tokens`) [dspy/clients/costs.py:76-97]().
- **Dimension Separation:** Input tokens are separated into base text, cached read tokens (`cache_read_tokens`), cache write tokens (`cache_write_tokens`), and audio tokens. Output tokens account for reasoning and audio tokens [dspy/clients/costs.py:61-72]().

```python
# Example cost estimation pattern in tests
cost, provenance = estimate_cost(response, provider="openai", requested_model="gpt-4o")
```
[dspy/clients/costs.py:12-26]()

Sources: `dspy/clients/costs.py:1-118`, `tests/clients/test_native_metadata.py:21-31`

---

## 3. Capability Detection & Model Support

Capability resolution determines whether a given model supports function calling, response schemas, reasoning efforts, and specific tool result media types [tests/clients/test_native_metadata.py:34-85](). 

### `ModelSupport` and `RegisteredProvider`
Declared custom providers or built-in routes configure capability overrides via `ModelSupport` [dspy/lm15.py:50-79]() and bind them using `RegisteredProvider` [dspy/lm15.py:81-105]() via `dspy.lm15.register_provider()` [dspy/lm15.py:111-143]().

```python
@_dataclass(frozen=True)
class ModelSupport:
    function_calling: bool | None = None
    reasoning: bool | None = None
    response_schema: bool | None = None
```
[dspy/lm15.py:50-62]()

If a field is `None`, DSPy falls back to querying the metadata snapshot via the provider's `metadata_namespaces` [dspy/lm15.py:54-58]().

### Diagram: Capability and Provider Support Resolution

```mermaid
graph TD
    LMInit["dspy.LM() Construction"] --> RegCheck["dspy.lm15.registered_providers()"]
    RegCheck --> RegProvider["RegisteredProvider in dspy/lm15.py"]
    RegProvider --> ModelSupp["ModelSupport.over() in dspy/lm15.py"]
    ModelSupp --> Capabilities["Capability Flags: supports_function_calling, supports_reasoning, supports_response_schema"]
    Capabilities --> ToolMedia["supported_tool_result_media validation"]
```
Sources: `dspy/lm15.py:50-105`, `tests/clients/test_native_metadata.py:34-114`

---

## 4. Backend Selection & Route Policy

Backend selection manages how requests are routed between native lm15 execution, optional LiteLLM compatibility layers, or custom engines [dspy/clients/execution.py:17]().

The engine choice is governed by the `engine=` parameter on `dspy.LM`:
- `engine="auto"`: Prefers native lm15 for supported routes and representable inputs. If unsupported routes or provider-specific client settings require compatibility, it selects LiteLLM compatibility **before provider I/O** (requires `dspy[litellm]`) [docs/docs/community/normalized-lm-api-migration.md:34-38]().
- `engine="lm15"`: Strict native execution. Unsupported client settings or unrepresentable features raise validation errors rather than falling back [docs/docs/community/normalized-lm-api-migration.md:36]().
- `engine="litellm"`: Explicitly selects the LiteLLM compatibility engine [docs/docs/community/normalized-lm-api-migration.md:36]().
- **Custom Engines:** Borrowed engines (e.g., custom HTTP or in-process implementations) own their connection and refuse client-settings dictionaries (`api_key`, `api_base`, `timeout`, etc.) if passed at call time [tests/clients/test_custom_engine_contract.py:90-125]().

Sources: `dspy/clients/execution.py:1-32`, `docs/docs/community/normalized-lm-api-migration.md:34-45`, `tests/clients/test_custom_engine_contract.py:90-125`

---

