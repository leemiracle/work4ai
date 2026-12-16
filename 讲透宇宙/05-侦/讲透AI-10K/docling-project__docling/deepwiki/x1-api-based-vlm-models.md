<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · extra page API-Based VLM Models · fetched 2026-11-19 -->

# API-Based VLM Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/models/inference_engines/vlm/api_openai_compatible_engine.py](docling/models/inference_engines/vlm/api_openai_compatible_engine.py)
- [docling/models/inference_engines/vlm/factory.py](docling/models/inference_engines/vlm/factory.py)
- [docling/models/stages/picture_description/picture_description_api_model.py](docling/models/stages/picture_description/picture_description_api_model.py)
- [docling/models/stages/picture_description/picture_description_vlm_engine_model.py](docling/models/stages/picture_description/picture_description_vlm_engine_model.py)
- [docling/models/stages/vlm_convert/vlm_convert_model.py](docling/models/stages/vlm_convert/vlm_convert_model.py)
- [docling/models/vlm_pipeline_models/api_vlm_model.py](docling/models/vlm_pipeline_models/api_vlm_model.py)
- [docling/utils/api_image_request.py](docling/utils/api_image_request.py)
- [docs/examples/advanced_chunking_and_serialization.ipynb](docs/examples/advanced_chunking_and_serialization.ipynb)
- [docs/examples/compare_vlm_models.py](docs/examples/compare_vlm_models.py)
- [docs/examples/enrich_doclingdocument.py](docs/examples/enrich_doclingdocument.py)
- [docs/examples/picture_description_api_usage.py](docs/examples/picture_description_api_usage.py)
- [docs/examples/pictures_description_api.py](docs/examples/pictures_description_api.py)
- [docs/examples/serialization.ipynb](docs/examples/serialization.ipynb)
- [docs/examples/vlm_pipeline_api_model.py](docs/examples/vlm_pipeline_api_model.py)
- [tests/fakes/openai_compatible.py](tests/fakes/openai_compatible.py)
- [tests/test_api_image_request.py](tests/test_api_image_request.py)
- [tests/test_api_openai_compatible_fake.py](tests/test_api_openai_compatible_fake.py)
- [tests/test_api_usage_propagation.py](tests/test_api_usage_propagation.py)
- [tests/test_picture_description_vlm_engine_model.py](tests/test_picture_description_vlm_engine_model.py)
- [tests/test_vlm_pipeline_status.py](tests/test_vlm_pipeline_status.py)

</details>



API-based Vision Language Model (VLM) infrastructure in Docling enables remote inference through OpenAI-compatible API endpoints. This approach allows offloading model execution to external inference servers such as **vLLM**, **LM Studio**, or **Ollama**, facilitating distributed processing and high-throughput GPU utilization without loading heavy models into local memory. The architecture supports concurrency control, robust API request handling, and usage propagation. This enables Docling to integrate seamlessly with various remote VLM runtimes while maintaining consistent data flow and response formats [docling/models/vlm_pipeline_models/api_vlm_model.py:24-174]().

---

## Configuration with ApiVlmEngineOptions

The `ApiVlmEngineOptions` class configures connectivity and request behavior for remote VLM services. It extends from a base engine options class and adds specific settings related to OpenAI-compatible API endpoints, such as the API URL, authentication headers, arbitrary custom request parameters (like model name, temperature), concurrency limits, and timeout [docling/datamodel/vlm_engine_options.py:14-14]().

```mermaid
graph TB
    BaseVlmEngineOptions["BaseVlmEngineOptions"]
    ApiVlmEngineOptions["ApiVlmEngineOptions [docling/datamodel/vlm_engine_options.py:14]"]

    BaseVlmEngineOptions --> ApiVlmEngineOptions

    subgraph "API Configuration Parameters"
        url["url: AnyUrl [docling/datamodel/vlm_engine_options.py:14]"]
        headers["headers: Dict[str, str] [docling/datamodel/vlm_engine_options.py:14]"]
        params["params: Dict[str, Any] [docling/datamodel/vlm_engine_options.py:64]"]
        timeout["timeout: float = 20.0 [docling/datamodel/vlm_engine_options.py:14]"]
        concurrency["concurrency: int = 1 [docling/datamodel/vlm_engine_options.py:14]"]
    end

    ApiVlmEngineOptions --> url
    ApiVlmEngineOptions --> headers
    ApiVlmEngineOptions --> params
    ApiVlmEngineOptions --> timeout
    ApiVlmEngineOptions --> concurrency
```

Sources: [docling/datamodel/vlm_engine_options.py:14-14](), [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:14-64]()

### Key Configuration Parameters

| Parameter   | Type                | Default | Description                                                                                                   |
|-------------|---------------------|---------|---------------------------------------------------------------------------------------------------------------|
| `url`       | `AnyUrl`            | —       | The OpenAI-compatible API URL endpoint to send chat completion requests                                      |
| `headers`   | `dict[str, str]`    | None    | Optional HTTP headers for authentication or other purposes (e.g., Bearer token authorization)                 |
| `params`    | `dict[str, Any]`    | `{}`    | Extra parameters merged into each API request such as `model`, `temperature`, `max_tokens`, etc. User params override defaults |
| `timeout`   | `float`             | `20.0`  | Request timeout in seconds to handle server latency or hangs                                                  |
| `concurrency`| `int`              | `1`     | Maximum number of concurrent API requests for throughput control                                             |

Sources: [docling/datamodel/vlm_engine_options.py:14-14]()

---

## ApiVlmEngine Implementation Details

`ApiVlmEngine` is a VLM inference engine implementation that communicates with remote OpenAI-compatible API endpoints, including LM Studio, Ollama, vLLM servers, and generic OpenAI-compatible providers. Explicit enabling of remote services via `pipeline_options.enable_remote_services=True` is required for security [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-70]().

### Concurrency and Batch Request Flow

`ApiVlmEngine` supports batched prediction of multiple images, executing concurrent remote API requests to reduce latency. Internally, it uses a thread pool structure to parallelize request dispatches, improving throughput without blocking the main pipeline thread [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103-174]().

The core per-image request processing steps are:

```mermaid
graph TD
    subgraph "ApiVlmEngine Execution"
        BatchInput["input_batch: List[VlmEngineInput] [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103-114]"]
        ParallelWorker["_process_single_input(input_data: VlmEngineInput) [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:121-122]"]
        BatchInput --> ParallelWorker
    end

    subgraph "Request Preparation and Dispatch"
        Preprocess["preprocess_image_batch([input_data.image]) [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:124-124]"]
        DetectStopStrings{"input_data.stop_strings present?"}
        RequestStandard["api_image_request(...) [docling/utils/api_image_request.py:201-211]"]
        RequestStreaming["api_image_request_streaming(...) [docling/utils/api_image_request.py:201-211]"]
    end

    ParallelWorker --> Preprocess
    Preprocess --> DetectStopStrings
    DetectStopStrings -- No --> RequestStandard
    DetectStopStrings -- Yes --> RequestStreaming

    RequestStandard --> RemoteAPI["Remote VLM Server (vLLM, Ollama, LM Studio)"]
    RequestStreaming --> RemoteAPI
```

Sources: [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103-180](), [docling/utils/api_image_request.py:201-211]()

### Request Parameter Merging

`ApiVlmEngine` merges parameters from three levels to build the request payload for each API call:

1. **Model specification defaults** from the `model_config.extra_config["api_params"]`, serving as baseline options (lowest priority).
2. **Per-request overrides** from the `VlmEngineInput` object settings for `temperature` and `max_new_tokens`.
3. **User configured params** from `ApiVlmEngineOptions.params`, taking highest priority and overriding previously merged keys [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:75-145]().

Special handling is included to remove `max_tokens` when `max_completion_tokens` is specified to ensure compatibility with certain Azure OpenAI settings [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:146-149]().

Sources: [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:75-155]()

---

## Response Processing and Extraction in `api_image_request`

`api_image_request` is a utility function in `docling.utils.api_image_request` that encapsulates sending an OpenAI-compatible chat completion request with an image payload encoded as a Base64 PNG inline via a data URL. It robustly handles retries, JSON parsing, and extraction of text, token counts, and stop reasons from API responses [docling/utils/api_image_request.py:201-219]().

### Key functionalities:

- **Image Encoding**: Converts the PIL image to a PNG byte stream and base64 encodes it for inline embedding into the chat message payload [docling/utils/api_image_request.py:212-219]().
- **Retry Session**: Uses a `requests.Session` managed by `_make_retry_session()` configured with exponential backoff retry logic on status codes like 429 or server errors [docling/utils/api_image_request.py:34-51]().
- **Text Extraction**: Extracts textual completion from the standard message content, or from nested `tool_calls` arguments or `reasoning_content` if applicable (some APIs embed output there) [docling/utils/api_image_request.py:80-124]().
- **Stop Reason Mapping**: Converts API finish reasons such as `"content_filter"`, `"length"`, or `"stop"` into Docling's internal `VlmStopReason` [docling/utils/api_image_request.py:127-135]().
- **Usage Extraction**: Optionally extracts usage/token counts from the response payload using configurable keys to support various provider schemas [docling/utils/api_image_request.py:149-161]().

| API Finish Reason | Mapped Docling VlmStopReason              |
|-------------------|----------------------------------------|
| `content_filter`   | `CONTENT_FILTERED`                      |
| `length`           | `LENGTH`                               |
| others (e.g. `stop`) | `END_OF_SEQUENCE`                    |

Error responses or timeouts are wrapped into a result carrying `VlmStopReason.INFERENCE_ERROR` and an error message via `_failed_request()`, so they do not cause exceptions but report partial failures gracefully in the document pipeline [docling/utils/api_image_request.py:54-63]().

Sources: [docling/utils/api_image_request.py:34-161]()

---

## Supported API Flavors and Usage

Docling's OpenAI-compatible API engine supports the following VLM runtimes via the same interface:

- **API_OPENAI**: The official OpenAI chat completions endpoints [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().
- **API_LMSTUDIO**: LM Studio's OpenAI-compatible backend [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().
- **API_OLLAMA**: Ollama OpenAI-compatible server [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().
- **API**: A generic endpoint variant, typically used for private or custom vLLM servers or cloud platforms like watsonx.ai [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().

This unified API interface allows users to target any compliant remote VLM runtime with consistent configuration and usage tracking [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-45]().

### Streaming and Early Stopping Support

If the request indicates custom stopping criteria (a list of `GenerationStopper` objects), the engine activates a streaming request mode via `api_image_request_streaming`. This method processes token delta streams incrementally and aborts early when a stop condition is met, reducing latency and token waste [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:153-179]().

Sources: [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37-179]()

---

## Usage Propagation and Testing

Tests verify that usage metadata, token counts, and stop reasons are preserved correctly from remote API responses through `ApiVlmModel` predictions. This supports accurate billing, throttling policies, and diagnostic capabilities [tests/test_api_usage_propagation.py:41-124]().

The tests cover:
- Correct stop reason mapping for API finish reasons including content filtering and truncation [tests/test_api_image_request.py:69-123]().
- Proper extraction and forwarding of token usage counts from API responses [tests/test_api_usage_propagation.py:41-81]().
- Streaming versus non-streaming invocation correctness [tests/test_api_usage_propagation.py:41-81]().
- Respect for usage propagation keys configured in API options [tests/test_api_usage_propagation.py:148-172]().
- Handling of API failures as inference errors without raising exceptions [tests/test_api_openai_compatible_fake.py:161-174]().

Sources: [tests/test_api_usage_propagation.py:41-124](), [tests/test_api_image_request.py:69-123](), [tests/test_api_openai_compatible_fake.py:161-174]()

---

## Example: Integration with `ApiVlmModel` in the VLM Pipeline

`ApiVlmModel` is a `BaseVlmPageModel` implementation that uses `ApiVlmEngine` or direct `api_image_request` helpers to perform API-based VLM inference on page images. It handles batching, validates pipeline options for security, and attaches the results as `VlmPrediction` objects to pages [docling/models/vlm_pipeline_models/api_vlm_model.py:24-95]().

```mermaid
graph TD
    A["ConversionResult [docling/models/vlm_pipeline_models/api_vlm_model.py:51]"]
    B["ApiVlmModel::__call__ [docling/models/vlm_pipeline_models/api_vlm_model.py:51]"]
    C["filter valid pages [docling/models/vlm_pipeline_models/api_vlm_model.py:61]"]
    D["extract images and prompts [docling/models/vlm_pipeline_models/api_vlm_model.py:74]"]
    E["ApiVlmModel::process_images [docling/models/vlm_pipeline_models/api_vlm_model.py:100]"]
    F["api_image_request / api_image_request_streaming [docling/utils/api_image_request.py:201]"]
    G["Remote VLM Server"]
    H["Attach VlmPrediction to page [docling/models/vlm_pipeline_models/api_vlm_model.py:93]"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

Sources: [docling/models/vlm_pipeline_models/api_vlm_model.py:24-95](), [docling/utils/api_image_request.py:201-219]()

---

## Relationships: Natural Language to Code Entities

```mermaid
graph LR
    "LM_Studio_Ollama_vLLM" --- "ApiVlmEngineOptions [docling/datamodel/vlm_engine_options.py:14]"
    "ApiVlmEngineOptions [docling/datamodel/vlm_engine_options.py:14]" --- "api_image_request [docling/utils/api_image_request.py:201]" 
    "api_image_request [docling/utils/api_image_request.py:201]" --- "_make_retry_session [docling/utils/api_image_request.py:34]"
    "api_image_request [docling/utils/api_image_request.py:201]" --- "Base64_encoded_PIL_Image [docling/utils/api_image_request.py:212]"
    "ApiVlmEngine [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:37]" --- "predict_batch [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103]"
    "predict_batch [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103]" --- "ThreadPoolExecutor [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:9]"
    "predict_batch [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:103]" --- "api_image_request_streaming [docling/utils/api_image_request.py:201]"
    "ApiVlmModel [docling/models/vlm_pipeline_models/api_vlm_model.py:24]" --- "process_images [docling/models/vlm_pipeline_models/api_vlm_model.py:100]"
```

Sources: [docling/datamodel/vlm_engine_options.py:14](), [docling/models/inference_engines/vlm/api_openai_compatible_engine.py:9-103](), [docling/models/vlm_pipeline_models/api_vlm_model.py:24-100](), [docling/utils/api_image_request.py:34-212]()

---

# Summary

Docling’s API-based VLM model integration enables remote, OpenAI-compatible vision-language inference with configurable concurrency, advanced request merging, and robust response parsing. Through `ApiVlmEngine` and the `api_image_request` utility, multiple remote providers including LM Studio, Ollama, vLLM, or custom endpoints can be easily targeted while preserving token usage and stop reason information for cost control and postprocessing. Streaming support allows low-latency early stop, and comprehensive testing ensures consistent end-to-end behavior.

---

# References

- `docling/models/vlm_pipeline_models/api_vlm_model.py` [24-174]()
- `docling/datamodel/vlm_engine_options.py` [14]()
- `docling/models/inference_engines/vlm/api_openai_compatible_engine.py` [37-180]()
- `docling/utils/api_image_request.py` [34-219]()
- `tests/test_api_usage_propagation.py` [41-124]()
- `tests/test_api_openai_compatible_fake.py` [161-174]()
- `tests/test_api_vlm_engine.py` [35-180]()

---

