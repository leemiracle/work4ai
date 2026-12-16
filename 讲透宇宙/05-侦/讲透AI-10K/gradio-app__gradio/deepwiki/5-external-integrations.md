<!-- source: DeepWiki mcp.deepwiki.com · repo gradio-app/gradio · page 5 External Integrations · fetched 2026-11-19 -->

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [gradio/__init__.py](gradio/__init__.py)
- [gradio/blocks.py](gradio/blocks.py)
- [gradio/chat_interface.py](gradio/chat_interface.py)
- [gradio/data_classes.py](gradio/data_classes.py)
- [gradio/events.py](gradio/events.py)
- [gradio/external.py](gradio/external.py)
- [gradio/helpers.py](gradio/helpers.py)
- [gradio/processing_utils.py](gradio/processing_utils.py)
- [gradio/queueing.py](gradio/queueing.py)
- [gradio/route_utils.py](gradio/route_utils.py)
- [gradio/routes.py](gradio/routes.py)
- [gradio/test_data/blocks_configs.py](gradio/test_data/blocks_configs.py)
- [gradio/utils.py](gradio/utils.py)
- [js/spa/test/test_chatinterface_streaming_echo.spec.ts](js/spa/test/test_chatinterface_streaming_echo.spec.ts)
- [test/test_blocks.py](test/test_blocks.py)
- [test/test_chat_interface.py](test/test_chat_interface.py)
- [test/test_components.py](test/test_components.py)
- [test/test_external.py](test/test_external.py)
- [test/test_helpers.py](test/test_helpers.py)
- [test/test_interfaces.py](test/test_interfaces.py)
- [test/test_processing_utils.py](test/test_processing_utils.py)
- [test/test_queueing.py](test/test_queueing.py)
- [test/test_routes.py](test/test_routes.py)
- [test/test_utils.py](test/test_utils.py)

</details>



This document describes the systems for loading and integrating external models, APIs, and applications into Gradio. The external integration layer provides three primary functions: `gr.load()` for HuggingFace models and Spaces, `gr.load_chat()` for OpenAI-compatible chat endpoints, and `gr.load_openapi()` for REST APIs. These functions automatically generate Gradio interfaces from external resources, requiring minimal configuration.

For information about the client libraries used by these integrations, see [Client Libraries](#4).

---

## System Overview

The external integrations system enables rapid Gradio app creation from existing resources without manually building interfaces. All integration functions return ready-to-launch `Blocks` or `ChatInterface` instances.

### Core Integration Functions

| Function | Purpose | Output |
|----------|---------|--------|
| `gr.load()` | Load HuggingFace models or Spaces | `Interface`, `ChatInterface`, or `Blocks` |
| `gr.load_chat()` | Load OpenAI-compatible chat endpoints | `ChatInterface` |
| `gr.load_openapi()` | Load REST APIs from OpenAPI specs | `Blocks` |

Sources: [gradio/external.py:43-166](), [gradio/external.py:817-923](), [gradio/external.py:926-1029]()

---

## gr.load() System Architecture

The `gr.load()` function provides a unified entry point for loading HuggingFace resources. It dispatches to specialized loaders based on the `src` parameter.

### Load Function Flow

```mermaid
graph TB
    LoadCall["gr.load(name, src, token)"]
    ParseSrc["Parse src parameter"]
    SrcModels["src='models'"]
    SrcSpaces["src='spaces'"]
    SrcCallable["src=callable"]
    AcceptToken{"accept_token?"}
    
    FromModel["from_model()"]
    FromSpaces["from_spaces()"]
    CallableFn["Custom src function"]
    
    TokenUI["Create token input UI"]
    DirectLoad["load_blocks_from_huggingface()"]
    
    Output["Blocks/Interface/ChatInterface"]
    
    LoadCall --> ParseSrc
    ParseSrc --> SrcModels
    ParseSrc --> SrcSpaces
    ParseSrc --> SrcCallable
    
    SrcModels --> AcceptToken
    SrcSpaces --> AcceptToken
    SrcCallable --> CallableFn
    
    AcceptToken -->|False| DirectLoad
    AcceptToken -->|True| TokenUI
    TokenUI --> DirectLoad
    
    DirectLoad --> FromModel
    DirectLoad --> FromSpaces
    
    FromModel --> Output
    FromSpaces --> Output
    CallableFn --> Output
```

Sources: [gradio/external.py:43-166](), [gradio/external.py:169-191]()

---

## HuggingFace Model Integration

The `from_model()` function creates interfaces for HuggingFace models using the Inference API. It detects the pipeline type and generates appropriate components.

### Pipeline Detection and Component Mapping

The system uses `external_utils.get_model_info()` to fetch model metadata and determine the pipeline type. Each pipeline type maps to specific input/output components:

```mermaid
graph LR
    ModelName["Model Name"]
    HfApi["HfApi.model_info()"]
    Pipeline["Pipeline Tag"]
    
    AudioClass["audio-classification"]
    TextGen["text-generation"]
    ImageClass["image-classification"]
    QA["question-answering"]
    
    AudioClassComp["Audio → Label"]
    TextGenComp["Textbox → Textbox"]
    ImageClassComp["Image → Label"]
    QAComp["Textbox + Textbox → Textbox + Label"]
    
    Interface["gr.Interface"]
    
    ModelName --> HfApi
    HfApi --> Pipeline
    
    Pipeline --> AudioClass
    Pipeline --> TextGen
    Pipeline --> ImageClass
    Pipeline --> QA
    
    AudioClass --> AudioClassComp
    TextGen --> TextGenComp
    ImageClass --> ImageClassComp
    QA --> QAComp
    
    AudioClassComp --> Interface
    TextGenComp --> Interface
    ImageClassComp --> Interface
    QAComp --> Interface
```

### Supported Pipeline Types

| Pipeline Type | Input Component(s) | Output Component(s) | Client Method |
|--------------|-------------------|---------------------|---------------|
| `audio-classification` | `Audio(type="filepath")` | `Label` | `client.audio_classification` |
| `audio-to-audio` | `Audio(type="filepath")` | `Audio` | Custom POST |
| `automatic-speech-recognition` | `Audio(type="filepath")` | `Textbox` | `client.automatic_speech_recognition` |
| `feature-extraction` | `Textbox` | `Dataframe` | `client.feature_extraction` |
| `fill-mask` | `Textbox` | `Label` | `client.fill_mask` |
| `image-classification` | `Image(type="filepath")` | `Label` | `client.image_classification` |
| `question-answering` | `Textbox`, `Textbox` | `Textbox`, `Label` | `client.question_answering` |
| `summarization` | `Textbox` | `Textbox` | `client.summarization` |
| `text-classification` | `Textbox` | `Label` | `client.text_classification` |
| `text-generation` | `Textbox` | `Textbox` | Custom wrapper |
| `text2text-generation` | `Textbox` | `Textbox` | `client.text_generation` |
| `translation` | `Textbox` | `Textbox` | `client.translation` |
| `zero-shot-classification` | `Textbox`, `Textbox`, `Checkbox` | `Label` | Custom wrapper |
| `sentence-similarity` | `Textbox`, `Textbox` | `JSON` | Custom wrapper |
| `text-to-speech` | `Textbox` | `Audio` | `client.text_to_speech` |
| `text-to-image` | `Textbox` | `Image` | `client.text_to_image` |
| `token-classification` | `Textbox` | `HighlightedText` | Custom wrapper |
| `document-question-answering` | `Image`, `Textbox` | `Label` | `client.document_question_answering` |
| `visual-question-answering` | `Image`, `Textbox` | `Label` | `client.visual_question_answering` |
| `image-to-text` | `Image(type="filepath")` | `Textbox` | `client.image_to_text` |
| `tabular-classification` | `Dataframe` | `Dataframe` | Custom wrapper |
| `tabular-regression` | `Dataframe` | `Dataframe` | Custom wrapper |
| `object-detection` | `Image(type="filepath")` | `AnnotatedImage` | Custom wrapper |
| `image-to-image` | `Image`, `Textbox` | `Image` | `client.image_to_image` |
| `image-text-to-text` | `Image`, `Textbox` | `Textbox` | Custom wrapper |

Sources: [gradio/external.py:194-509]()

### Conversational Models

For text-generation models with a `conversational` tag, the system creates a `ChatInterface` instead of an `Interface`:

```python
# Detection at external.py:313-329
if tags and "conversational" in tags:
    from gradio import ChatInterface
    fn = external_utils.conversational_wrapper(client)
    return ChatInterface(fn, chatbot=chatbot, **kwargs)
```

The `conversational_wrapper()` uses `InferenceClient.chat_completion()` with streaming support.

Sources: [gradio/external.py:311-329](), [gradio/external_utils.py:135-148]()

### Inference API Integration

The generated interface function `query_huggingface_inference_endpoints()` wraps the Inference API calls with preprocessing and postprocessing:

```mermaid
graph TB
    UserInput["User Input"]
    Preprocess["preprocess(*data)"]
    ClientFn["client.{method}(*data)"]
    ErrorHandle["external_utils.handle_hf_error(e)"]
    Postprocess["postprocess(data)"]
    Output["Output"]
    
    UserInput --> Preprocess
    Preprocess --> ClientFn
    ClientFn -->|Success| Postprocess
    ClientFn -->|Error| ErrorHandle
    Postprocess --> Output
```

Sources: [gradio/external.py:479-509]()

---

## HuggingFace Space Integration

The `from_spaces()` function loads existing Gradio Spaces by reconstructing their interfaces from configuration.

### Space Version Detection

```mermaid
graph TB
    SpaceName["Space Name"]
    FetchHost["GET /api/spaces/{name}/host"]
    IframeURL["iframe_url"]
    FetchConfig["GET {iframe_url}/config"]
    
    Status404["404 Response"]
    Status200["200 Response"]
    
    ExtractJS["Extract from window.gradio_config"]
    ParseJSON["Parse JSON config"]
    
    CheckVersion{"'allow_flagging' in config?"}
    
    Gradio2x["from_spaces_interface()"]
    Gradio3x["from_spaces_blocks()"]
    
    SpaceName --> FetchHost
    FetchHost --> IframeURL
    IframeURL --> FetchConfig
    
    FetchConfig --> Status404
    FetchConfig --> Status200
    
    Status404 --> ExtractJS
    Status200 --> ParseJSON
    
    ExtractJS --> CheckVersion
    ParseJSON --> CheckVersion
    
    CheckVersion -->|Yes| Gradio2x
    CheckVersion -->|No| Gradio3x
```

Sources: [gradio/external.py:512-574]()

### Gradio 2.x Space Loading

For legacy Spaces, `from_spaces_interface()` creates a direct API wrapper:

1. **Fetch config** from Space HTML or `/config` endpoint
2. **Extract component definitions** using `external_utils.streamline_spaces_interface()`
3. **Create API function** that POSTs to `/api/predict/`
4. **Build Interface** with the components and API function

Sources: [gradio/external.py:637-685](), [gradio/external_utils.py:295-314]()

### Gradio 3.x/4.x Space Loading

For modern Spaces, `from_spaces_blocks()` uses `gradio_client.Client` to reconstruct the full Blocks interface:

```mermaid
graph TB
    Client["Client(space, token)"]
    Config["client.config"]
    Endpoints["client.endpoints"]
    
    CreateFns["Create predict functions"]
    EventData{"collects_event_data?"}
    
    EndToEndFn["endpoint.make_end_to_end_fn()"]
    EventDataFn["make_event_data_fn()"]
    
    FromConfig["Blocks.from_config()"]
    ResetSession["blocks.load() → reset_session()"]
    
    Client --> Config
    Client --> Endpoints
    
    Endpoints --> CreateFns
    CreateFns --> EventData
    
    EventData -->|No| EndToEndFn
    EventData -->|Yes| EventDataFn
    
    EndToEndFn --> FromConfig
    EventDataFn --> FromConfig
    
    FromConfig --> ResetSession
```

The system checks for version compatibility and raises `GradioVersionIncompatibleError` for Spaces older than 4.0.0b14.

Sources: [gradio/external.py:589-634](), [gradio/external.py:576-586]()

### Event Data Handling

For endpoints that collect event data (clicks, selections, etc.), the system creates a wrapper function that passes `EventData._data` to the Space's endpoint:

```python
# At external.py:576-586
def make_event_data_fn(client, endpoint):
    helper = client.new_helper(endpoint.fn_index)
    
    def event_data_fn(event_data: gr.EventData, *args):
        fn = endpoint.make_end_to_end_fn(helper)
        return fn(*args, event_data=event_data._data)
    
    return event_data_fn
```

Sources: [gradio/external.py:576-586]()

---

## Token Management and Authentication

The external integration system handles HuggingFace tokens for accessing private models and Spaces.

### Token Flow

```mermaid
graph TB
    LoadCall["gr.load(name, src, token, accept_token)"]
    
    TokenParam{"token parameter?"}
    EnvVar{"HF_TOKEN env var?"}
    AcceptToken{"accept_token?"}
    
    UseToken["Use provided token"]
    UseEnv["Use HF_TOKEN"]
    NoToken["No token"]
    
    LoginButton{"LoginButton instance?"}
    CreateAccordion["Create token input accordion"]
    CreateLoginUI["Use LoginButton for OAuth"]
    
    ContextToken["Context.token = token"]
    RenderBlock["@gr.render() with token"]
    
    LoadCall --> TokenParam
    TokenParam -->|Yes| UseToken
    TokenParam -->|No| EnvVar
    
    EnvVar -->|Yes| UseEnv
    EnvVar -->|No| NoToken
    
    UseToken --> AcceptToken
    UseEnv --> AcceptToken
    NoToken --> AcceptToken
    
    AcceptToken -->|False| ContextToken
    AcceptToken -->|LoginButton| CreateLoginUI
    AcceptToken -->|True| CreateAccordion
    
    CreateAccordion --> RenderBlock
    CreateLoginUI --> RenderBlock
    ContextToken --> RenderBlock
```

The `Context.token` global state stores the token for all subsequent API calls. A warning is issued if multiple models/Spaces are loaded with different tokens.

Sources: [gradio/external.py:84-166](), [gradio/external.py:169-191]()

### Accept Token UI

When `accept_token=True`, a UI is created for users to enter their token:

- **Textbox** with `type="password"` for token input
- **Checkbox** for "Remember me on this device"
- **BrowserState** to persist token across sessions
- **@gr.render()** decorator to dynamically load the Space/model after token submission

Sources: [gradio/external.py:119-166]()

---

## gr.load_chat() System

The `load_chat()` function creates a `ChatInterface` for OpenAI-compatible chat endpoints, supporting services like Ollama, vLLM, and OpenRouter.

### Load Chat Architecture

```mermaid
graph TB
    LoadChat["gr.load_chat(base_url, model, token)"]
    OpenAIClient["OpenAI(api_key, base_url)"]
    
    FileTypes{"file_types parameter"}
    TextEncoded["text_encoded: TEXT_FILE_EXTENSIONS"]
    Image["image: IMAGE_FILE_EXTENSIONS"]
    
    MultimodalTextbox["gr.MultimodalTextbox"]
    NoTextbox["textbox=None"]
    
    StreamingMode{"streaming?"}
    StreamFn["open_api_stream()"]
    NonStreamFn["open_api()"]
    
    FormatConv["format_conversation()"]
    ChatCompletion["client.chat.completions.create()"]
    
    ChatInterface["gr.ChatInterface"]
    
    LoadChat --> OpenAIClient
    LoadChat --> FileTypes
    
    FileTypes --> TextEncoded
    FileTypes --> Image
    
    TextEncoded --> MultimodalTextbox
    Image --> MultimodalTextbox
    FileTypes -->|None| NoTextbox
    
    LoadChat --> StreamingMode
    StreamingMode -->|True| StreamFn
    StreamingMode -->|False| NonStreamFn
    
    StreamFn --> FormatConv
    NonStreamFn --> FormatConv
    FormatConv --> ChatCompletion
    
    MultimodalTextbox --> ChatInterface
    NoTextbox --> ChatInterface
    ChatCompletion --> ChatInterface
```

Sources: [gradio/external.py:817-923]()

### Message Formatting

The `format_conversation()` function converts Gradio's message format to OpenAI's format:

1. **Process history messages**: Convert file content to `image_url` objects with base64 encoding
2. **Handle new message**:
   - If string: Simple text message
   - If `MultimodalValue`: Extract text and files
3. **Separate file types**:
   - Text files (matching `TEXT_FILE_EXTENSIONS`): Read and append to message text
   - Image files (matching `IMAGE_FILE_EXTENSIONS`): Convert to `image_url` objects
4. **Build conversation array**: Create OpenAI-compatible message objects with role and content

```python
# Text file extensions at external.py:688-750
TEXT_FILE_EXTENSIONS = (
    ".doc", ".docx", ".rtf", ".epub", ".odt", ".odp", ".pptx",
    ".txt", ".md", ".py", ".ipynb", ".js", ".jsx", ".html", ".css",
    ".java", ".cs", ".php", ".c", ".cc", ".cpp", # ... more
)

# Image file extensions at external.py:751
IMAGE_FILE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".gif", ".webp")
```

Sources: [gradio/external.py:754-814](), [gradio/external.py:688-751]()

### Streaming Support

For streaming responses, the function yields cumulative text:

```python
# At external.py:876-890
def open_api_stream(message, history):
    conversation = format_conversation(history, message)
    stream = client.chat.completions.create(
        model=model,
        messages=conversation,
        stream=True,
    )
    response = ""
    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content is not None:
            response += chunk.choices[0].delta.content
            yield response
```

Sources: [gradio/external.py:876-890]()

---

## gr.load_openapi() System

The `load_openapi()` function generates a Gradio interface from an OpenAPI v3 specification, creating interactive forms for API endpoints.

### OpenAPI Loading Flow

```mermaid
graph TB
    LoadAPI["gr.load_openapi(spec, base_url)"]
    
    SpecType{"spec type?"}
    URL["HTTP URL"]
    File["File path"]
    Dict["Python dict"]
    
    FetchSpec["httpx.get(url)"]
    ReadFile["json.load(file)"]
    UseDict["Use dict directly"]
    
    ParseSpec["Parse OpenAPI JSON"]
    FilterPaths["Filter by paths/exclude_paths"]
    FilterMethods["Filter by methods"]
    
    CreateBlocks["gr.Blocks()"]
    Sidebar["Create sidebar"]
    
    ForEachPath["For each endpoint"]
    CreateAccordion["gr.Accordion(path)"]
    CreateForm["Create input components"]
    
    CreateEndpointFn["create_endpoint_fn()"]
    ClickEvent["btn.click(endpoint_fn)"]
    
    Output["Blocks instance"]
    
    LoadAPI --> SpecType
    
    SpecType --> URL
    SpecType --> File
    SpecType --> Dict
    
    URL --> FetchSpec
    File --> ReadFile
    Dict --> UseDict
    
    FetchSpec --> ParseSpec
    ReadFile --> ParseSpec
    UseDict --> ParseSpec
    
    ParseSpec --> FilterPaths
    FilterPaths --> FilterMethods
    FilterMethods --> CreateBlocks
    
    CreateBlocks --> Sidebar
    Sidebar --> ForEachPath
    
    ForEachPath --> CreateAccordion
    CreateAccordion --> CreateForm
    CreateForm --> CreateEndpointFn
    CreateEndpointFn --> ClickEvent
    
    ClickEvent --> Output
```

Sources: [gradio/external.py:926-1029]()

### Path and Method Filtering

The function supports regex patterns for including/excluding endpoints:

```python
# At external.py:976-1002
for path, path_item in spec["paths"].items():
    if paths and not any(re.match(p, path) for p in paths):
        continue
    if exclude_paths and any(re.match(p, path) for p in exclude_paths):
        continue
    
    for method, operation in path_item.items():
        if methods and method.lower() not in methods:
            continue
```

Sources: [gradio/external.py:976-1002]()

### Component Generation from Schemas

The system generates Gradio components based on OpenAPI parameter and request body schemas.

#### Parameter Components

The `component_from_parameter_schema()` function maps OpenAPI types to Gradio components:

| OpenAPI Type | Component | Special Handling |
|--------------|-----------|------------------|
| `enum` values | `Dropdown(choices=enum)` | Fixed choices, no custom values |
| `number`, `integer` | `Number` | - |
| `boolean` | `Checkbox` | - |
| `array` | `Textbox` (JSON array) | Requires JSON input |
| `string` or other | `Textbox` | Default fallback |

Sources: [gradio/external_utils.py:468-512]()

#### Request Body Components

The `component_from_request_body_schema()` function handles request bodies:

1. **File uploads**: Detects `application/octet-stream` or `multipart/form-data` with binary format → `gr.File()`
2. **JSON bodies**: Creates `Textbox` with pre-populated JSON example from schema
3. **Schema resolution**: Uses `resolve_schema_ref()` to follow `$ref` pointers

```mermaid
graph TB
    RequestBody["requestBody schema"]
    ContentType{"content-type?"}
    
    OctetStream["application/octet-stream"]
    MultipartForm["multipart/form-data"]
    AppJSON["application/json"]
    
    CheckBinary{"format: binary?"}
    FileComp["gr.File(label='File')"]
    
    ExtractSchema["Extract schema"]
    ResolveRefs["resolve_schema_ref()"]
    BuildExample["Build example from properties"]
    TextboxComp["gr.Textbox(value=json.dumps(example))"]
    
    RequestBody --> ContentType
    
    ContentType --> OctetStream
    ContentType --> MultipartForm
    ContentType --> AppJSON
    
    OctetStream --> CheckBinary
    MultipartForm --> CheckBinary
    
    CheckBinary -->|Yes| FileComp
    
    AppJSON --> ExtractSchema
    ExtractSchema --> ResolveRefs
    ResolveRefs --> BuildExample
    BuildExample --> TextboxComp
```

Sources: [gradio/external_utils.py:531-586]()

### Endpoint Function Creation

The `create_endpoint_fn()` function generates a callable that makes HTTP requests:

1. **Parse parameters**: Separate query params, path params, and request body
2. **Build URL**: Replace path parameter placeholders
3. **Set headers**: Include authentication token if provided
4. **Make request**: Use appropriate HTTP method (GET, POST, PUT, PATCH, DELETE)
5. **Handle response**: Return JSON for success, error dict for failures

The function also generates:
- **Docstring** with endpoint description and parameter documentation
- **Function signature** with named parameters matching the OpenAPI spec

Sources: [gradio/external_utils.py:326-465]()

### UI Layout

The generated interface includes:

1. **Sidebar** (25% width):
   - List of available endpoints
   - Method badges (colored boxes showing HTTP method)
   - Endpoint paths
2. **Main area** (75% width):
   - Accordion for each endpoint
   - Input components for parameters
   - Submit button
   - JSON output display

```python
# Method badge generation at external_utils.py:588-604
def method_box(method: str) -> str:
    color_map = {
        "GET": "#61affe",
        "POST": "#49cc90",
        "PUT": "#fca130",
        "DELETE": "#f93e3e",
        "PATCH": "#50e3c2",
    }
    # Returns HTML span with styled method badge
```

Sources: [gradio/external.py:1003-1029](), [gradio/external_utils.py:588-604]()

---

## Helper Functions and Utilities

The `external_utils.py` module provides specialized helper functions for data processing and API interaction.

### Postprocessing Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `postprocess_label()` | Convert classification scores | `List[ImageClassificationOutputElement]` | `Dict[str, float]` |
| `postprocess_mask_tokens()` | Format fill-mask results | `List[Dict]` | `Dict[str, float]` |
| `postprocess_question_answering()` | Extract QA results | `Dict` | `Tuple[str, Dict]` |
| `postprocess_visual_question_answering()` | Format VQA scores | `List[Dict]` | `Dict[str, float]` |

Sources: [gradio/external_utils.py:96-109]()

### Wrapper Functions

Several pipeline types require custom wrappers around the Inference API:

```mermaid
graph TB
    ZeroShot["zero_shot_classification_wrapper()"]
    SentSim["sentence_similarity_wrapper()"]
    TextGen["text_generation_wrapper()"]
    Conv["conversational_wrapper()"]
    Token["token_classification_wrapper()"]
    ObjDet["object_detection_wrapper()"]
    ImgText["image_text_to_text_wrapper()"]
    Tabular["tabular_wrapper()"]
    
    Client["InferenceClient"]
    
    ZeroShot --> |"Split comma-separated labels"| Client
    SentSim --> |"Split newline-separated sentences"| Client
    TextGen --> |"Prepend input to output"| Client
    Conv --> |"Build message history"| Client
    Token --> |"Format NER list"| Client
    ObjDet --> |"Format bounding boxes"| Client
    ImgText --> |"Build multimodal messages"| Client
    Tabular --> |"Add model parameter"| Client
```

Sources: [gradio/external_utils.py:112-287]()

### Tabular Data Processing

For tabular models, the system reads example data from the model's README:

1. **Fetch README**: GET `https://huggingface.co/{model}/resolve/main/README.md`
2. **Parse YAML frontmatter**: Extract `widget.structuredData`
3. **Replace NaN values**: Convert `float('nan')` to `"NaN"` string
4. **Convert columns to rows**: Use `cols_to_rows()` to restructure data

```python
# At external_utils.py:66-82
def cols_to_rows(example_data: dict) -> tuple[list[str], list[list]]:
    headers = list(example_data.keys())
    n_rows = max(len(example_data[header] or []) for header in headers)
    data = []
    for row_index in range(n_rows):
        row_data = []
        for header in headers:
            col = example_data[header] or []
            if row_index >= len(col):
                row_data.append("NaN")
            else:
                row_data.append(col[row_index])
        data.append(row_data)
    return headers, data
```

Sources: [gradio/external_utils.py:36-82]()

### Error Handling

The `handle_hf_error()` function provides user-friendly error messages:

- **429 errors**: Raise `TooManyRequestsError` for rate limiting
- **401 errors**: Raise `Error` with "Unauthorized, please make sure you are signed in"
- **Other errors**: Re-raise with original message

Sources: [gradio/external_utils.py:317-323]()

---

## Integration with Core Systems

### Relationship to Client Libraries

All Space loading uses `gradio_client.Client` internally:

```mermaid
graph TB
    FromSpaces["from_spaces_blocks()"]
    Client["Client(space, token)"]
    Config["client.config"]
    Endpoints["client.endpoints"]
    
    FromConfig["Blocks.from_config()"]
    PredictFns["endpoint.make_end_to_end_fn()"]
    
    FromSpaces --> Client
    Client --> Config
    Client --> Endpoints
    
    Endpoints --> PredictFns
    Config --> FromConfig
    PredictFns --> FromConfig
```

Sources: [gradio/external.py:589-634]()

### Relationship to Interface and Blocks

External integrations return standard Gradio constructs:

- **HuggingFace models** → `gr.Interface` (most cases) or `gr.ChatInterface` (conversational)
- **HuggingFace Spaces** → `gr.Interface` (Gradio 2.x) or `gr.Blocks` (Gradio 3.x/4.x)
- **OpenAI chat** → `gr.ChatInterface`
- **OpenAPI endpoints** → `gr.Blocks`

All outputs can be launched, shared, or embedded like any Gradio app.

Sources: [gradio/external.py:508](), [gradio/external.py:630](), [gradio/external.py:684](), [gradio/external.py:918](), [gradio/external.py:1029]()

---

## Example Integrations

### Loading a HuggingFace Model

```python
# Load an image classification model
demo = gr.load("models/google/vit-base-patch16-224")
demo.launch()

# Load with custom parameters
demo = gr.load(
    "models/gpt2",
    alias="my_gpt2",
    description="GPT-2 text generation",
    examples=["Once upon a time"]
)
```

Sources: [test/test_external.py:136-156]()

### Loading a HuggingFace Space

```python
# Load a public Space
demo = gr.load("spaces/gradio/hello_worldv4-sse")
output = demo("Hello")

# Load a private Space with token
demo = gr.load(
    "spaces/username/private-space",
    token="hf_..."
)
```

Sources: [test/test_external.py:343-351]()

### Loading an OpenAI-Compatible Chat

```python
# Load Ollama model
demo = gr.load_chat(
    "http://localhost:11434/v1/",
    model="llama3.2",
    token="ollama",
    file_types=["text_encoded", "image"],
    system_message="You are a helpful assistant.",
    streaming=True
)
demo.launch()
```

Sources: [gradio/external.py:840-848]()

### Loading from OpenAPI Spec

```python
# Load Pet Store API
demo = gr.load_openapi(
    openapi_spec="https://petstore3.swagger.io/api/v3/openapi.json",
    base_url="https://petstore3.swagger.io/api/v3",
    paths=["/pet.*"],  # Only pet-related endpoints
    methods=["get", "post"],  # Only GET and POST
)
demo.launch()
```

Sources: [demo/load_openapi_spec/run.py:1-11]()

---

