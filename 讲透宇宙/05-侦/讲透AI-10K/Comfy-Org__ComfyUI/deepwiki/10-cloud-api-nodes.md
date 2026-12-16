<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 10 Cloud API Nodes · fetched 2026-11-19 -->

# Cloud API Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [comfy_api_nodes/apis/__init__.py](comfy_api_nodes/apis/__init__.py)
- [comfy_api_nodes/apis/gemini.py](comfy_api_nodes/apis/gemini.py)
- [comfy_api_nodes/apis/ideogram.py](comfy_api_nodes/apis/ideogram.py)
- [comfy_api_nodes/apis/kling.py](comfy_api_nodes/apis/kling.py)
- [comfy_api_nodes/apis/luma.py](comfy_api_nodes/apis/luma.py)
- [comfy_api_nodes/apis/openai.py](comfy_api_nodes/apis/openai.py)
- [comfy_api_nodes/apis/recraft.py](comfy_api_nodes/apis/recraft.py)
- [comfy_api_nodes/nodes_gemini.py](comfy_api_nodes/nodes_gemini.py)
- [comfy_api_nodes/nodes_ideogram.py](comfy_api_nodes/nodes_ideogram.py)
- [comfy_api_nodes/nodes_kling.py](comfy_api_nodes/nodes_kling.py)
- [comfy_api_nodes/nodes_openai.py](comfy_api_nodes/nodes_openai.py)
- [comfy_api_nodes/nodes_recraft.py](comfy_api_nodes/nodes_recraft.py)

</details>



## Purpose and scope

`comfy_api_nodes` contains built-in nodes that connect ComfyUI workflows to external AI services. This parent page summarizes the provider areas and shared integration patterns; provider-specific behavior is covered in the child pages. The supplied code shows integrations using the V3 node API, provider request/response models, proxy endpoints, and shared helpers for operations such as polling and media transfer. [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_kling.py:13-79]()

Sources: [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_kling.py:13-79]()

---

## Architecture overview

Provider node modules connect ComfyUI node inputs to provider-specific API models and endpoints. For example, the Kling integration declares proxy route paths and imports request and response types, while Gemini imports `IO`, `ComfyExtension`, and shared helpers such as `sync_op`, `poll_op`, and media upload/download functions. The OpenAI and Ideogram modules similarly pair node definitions with provider request and response types. [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_openai.py:13-38](), [comfy_api_nodes/nodes_ideogram.py:10-33]()

The details vary by service: some operations are expressed as request/response models, and some use asynchronous polling. The shared utility names indicate common support for these patterns, but this overview does not prescribe a single provider-independent request lifecycle. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79](), [comfy_api_nodes/nodes_openai.py:28-38]()

Sources: [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_openai.py:13-38](), [comfy_api_nodes/nodes_ideogram.py:10-33]()

### Provider request path

This diagram maps user-facing provider integrations to code entities visible in the supplied files.

```mermaid
graph LR
    User["Workflow inputs"]
    Kling["Kling API Nodes"]
    KlingPath["PATH_TEXT_TO_VIDEO"]
    Gemini["Gemini multimodal API nodes"]
    GeminiEndpoint["GEMINI_BASE_ENDPOINT"]
    OpenAI["OpenAI image and response nodes"]
    OpenAIEndpoint["RESPONSES_ENDPOINT"]
    User --> Kling
    Kling --> KlingPath
    User --> Gemini
    Gemini --> GeminiEndpoint
    User --> OpenAI
    OpenAI --> OpenAIEndpoint
```

Sources: [comfy_api_nodes/nodes_kling.py:1-4](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:1-4](), [comfy_api_nodes/nodes_gemini.py:64-69](), [comfy_api_nodes/nodes_openai.py:40-41]()

### Inputs, provider models, and shared helpers

Provider-specific API models describe request and response shapes. Node modules import these models alongside shared utilities; for example, Gemini includes upload, conversion, polling, and download helpers, while OpenAI imports response and image-generation types plus polling and conversion helpers. [comfy_api_nodes/nodes_gemini.py:18-62](), [comfy_api_nodes/nodes_openai.py:14-38]()

```mermaid
graph LR
    Workflow["ComfyUI workflow"]
    Node["IO.ComfyNode"]
    Models["Provider request and response models"]
    Helpers["comfy_api_nodes.util helpers"]
    ProxyRoute["Provider proxy endpoint"]
    Result["Workflow output"]
    Workflow --> Node
    Node --> Models
    Node --> Helpers
    Models --> ProxyRoute
    ProxyRoute --> Helpers
    Helpers --> Result
```

Sources: [comfy_api_nodes/nodes_gemini.py:16-62](), [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_openai.py:13-38]()

---

## Core functionality areas

### 1. Image and video generation providers

The image and video provider group includes integrations for services such as Kling, OpenAI, Recraft, Ideogram, and Gemini, alongside the additional providers listed in the child-page scope. The supplied examples show differing capabilities: Kling declares video-generation endpoints, OpenAI defines image-generation and response-related types, Ideogram includes image generation and editing node schemas, and Gemini supports multimodal request models. [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:14-26](), [comfy_api_nodes/nodes_ideogram.py:206-236](), [comfy_api_nodes/nodes_gemini.py:18-42]()

These integrations may accept prompts and media inputs and return media or other model responses. For example, Gemini’s helpers include image, video, and audio upload and conversion functions; Kling imports image, video, and audio helpers. Provider details and supported node variants belong on the child page. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79]()

For details, see [Image and Video Generation Providers](#10.1).

Sources: [comfy_api_nodes/nodes_kling.py:60-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:14-26](), [comfy_api_nodes/nodes_ideogram.py:206-236](), [comfy_api_nodes/nodes_gemini.py:18-62]()

### 2. 3D generation and specialized providers

The second child page covers integrations for Hunyuan3D, Meshy, Rodin, Tripo, and Topaz video upscaling, including their specialized outputs and workflows. Those provider implementations are outside the supplied file excerpts, so this parent page does not describe their node classes, data formats, or execution behavior.

For details, see [3D Generation and Specialized Providers](#10.2).

Sources: [comfy_api_nodes/nodes_gemini.py:1-4]()

---

## Provider entities at a glance

The diagram associates provider names with concrete node classes, endpoint constants, and request model names present in the supplied files.

```mermaid
graph LR
    KlingName["Kling"]
    KlingClass["Kling API Nodes"]
    KlingRoute["PATH_IMAGE_TO_VIDEO"]
    GeminiName["Gemini"]
    GeminiClass["nodes_gemini.py"]
    GeminiRoute["GEMINI_INTERACTIONS_ENDPOINT"]
    OpenAIName["OpenAI"]
    OpenAIClass["OpenAIGPTImage1"]
    OpenAIRoute["RESPONSES_ENDPOINT"]
    IdeogramName["Ideogram"]
    IdeogramClass["IdeogramV3"]
    IdeogramRoute["IDEOGRAM_45_GENERATE_PATH"]
    KlingName --> KlingClass --> KlingRoute
    GeminiName --> GeminiClass --> GeminiRoute
    OpenAIName --> OpenAIClass --> OpenAIRoute
    IdeogramName --> IdeogramClass --> IdeogramRoute
```

Sources: [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_gemini.py:64-65](), [comfy_api_nodes/nodes_openai.py:40-41](), [comfy_api_nodes/nodes_openai.py:141-150](), [comfy_api_nodes/nodes_ideogram.py:128-130](), [comfy_api_nodes/nodes_ideogram.py:206-215]()

---

## Shared code entities

| Area | Example code entities | Role in the integration |
|---|---|---|
| Node API | `IO`, `ComfyExtension`, `Input` | Imported by provider node modules for node definitions. [comfy_api_nodes/nodes_gemini.py:16-17](), [comfy_api_nodes/nodes_kling.py:13-13]() |
| API models | `GeminiGenerateContentRequest`, `OpenAIImageGenerationRequest`, `IdeogramV3Request` | Provider-specific request and response types. [comfy_api_nodes/nodes_gemini.py:18-42](), [comfy_api_nodes/nodes_openai.py:14-27](), [comfy_api_nodes/nodes_ideogram.py:10-21]() |
| Operation helpers | `sync_op`, `poll_op` | Imported for request and polling workflows. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79]() |
| Media helpers | `upload_image_to_comfyapi`, `download_url_to_image_tensor`, `download_url_to_video_output` | Imported by provider modules for media transfer and conversion. [comfy_api_nodes/nodes_gemini.py:43-62](), [comfy_api_nodes/nodes_kling.py:60-79]() |
| Endpoint declarations | `GEMINI_BASE_ENDPOINT`, `PATH_TEXT_TO_VIDEO`, `RESPONSES_ENDPOINT` | Provider proxy route constants declared in node modules. [comfy_api_nodes/nodes_gemini.py:64-65](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:40-41]() |

Sources: [comfy_api_nodes/nodes_gemini.py:16-65](), [comfy_api_nodes/nodes_kling.py:13-79](), [comfy_api_nodes/nodes_kling.py:106-110](), [comfy_api_nodes/nodes_openai.py:13-41](), [comfy_api_nodes/nodes_ideogram.py:10-21]()

---

## Child pages

- **[Image and Video Generation Providers](#10.1)** — Provider-specific documentation for image, video, audio, and multimodal integrations, including Kling, OpenAI, Recraft, Ideogram, Gemini, and the other providers in scope.
- **[3D Generation and Specialized Providers](#10.2)** — Documentation for Hunyuan3D, Meshy, Rodin, Tripo, Topaz video upscaling, and related specialized workflows.

Sources: [comfy_api_nodes/nodes_kling.py:1-4](), [comfy_api_nodes/nodes_openai.py:14-26](), [comfy_api_nodes/nodes_recraft.py:12-42](), [comfy_api_nodes/nodes_ideogram.py:10-21](), [comfy_api_nodes/nodes_gemini.py:18-42]()

---

