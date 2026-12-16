<!-- source: DeepWiki mcp.deepwiki.com · repo presenton/presenton · page 9 Image Generation · fetched 2026-11-19 -->

# Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/workflows/test-all.yml](.github/workflows/test-all.yml)

</details>



This document provides a complete guide to Presenton's multi-provider image generation system. It covers the `ImageGenerationService` architecture, supported providers (AI, stock photos, and custom workflows), configuration management, and integration with the presentation generation pipeline.

For information about how image generation fits into the overall presentation creation process, see [Presentation Generation](#5). For details on asset management APIs, see [Asset Management API](#10.4).

---

## Overview

The image generation system provides a unified interface for generating or retrieving images from multiple providers through a strategy pattern implementation. The system supports seven providers across three categories:

| Category | Providers | Description |
|----------|-----------|-------------|
| **AI Generation** | DALL-E 3, GPT Image 1.5, Gemini Flash, NanoBanana Pro | Generate images using AI models based on text prompts |
| **Stock Photos** | Pexels, Pixabay | Retrieve existing stock photos matching search queries |
| **Custom Workflows** | ComfyUI | Execute custom ComfyUI workflows on local/remote servers |

The system is designed to:
- Abstract provider differences behind a common interface.
- Support both synchronous generation and asynchronous workflows.
- Handle configuration dynamically via `UserConfig` [servers/fastapi/models/user_config.py:5-51]().
- Provide fallback to placeholder images on failure [servers/fastapi/services/image_generation_service.py:104-105]().
- Allow quality/model selection where supported (e.g., DALL-E 3 quality) [servers/fastapi/utils/get_env.py:113-119]().

**Sources:** [servers/fastapi/services/image_generation_service.py:32-56](), [servers/fastapi/utils/get_env.py:113-119]()

---

## ImageGenerationService Architecture

### Class Structure

The `ImageGenerationService` class implements the strategy pattern to route image generation requests to the appropriate provider based on the environment state.

**Natural Language to Code Entity Space: Service Routing**
```mermaid
graph TB
    subgraph "ImageGenerationService [servers/fastapi/services/image_generation_service.py]"
        Constructor["__init__(output_directory)"]
        GetFunc["get_image_gen_func()"]
        Generate["generate_image(prompt: ImagePrompt)"]
        
        subgraph "AI Providers"
            DALLE3["generate_image_openai_dalle3()"]
            GPT15["generate_image_openai_gpt_image_1_5()"]
            GeminiFlash["generate_image_gemini_flash()"]
            NanoBanana["generate_image_nanobanana_pro()"]
        end
        
        subgraph "Stock Providers"
            Pexels["get_image_from_pexels()"]
            Pixabay["get_image_from_pixabay()"]
        end
        
        subgraph "Custom Providers"
            ComfyUI["generate_image_comfyui()"]
        end
    end
    
    subgraph "Configuration Utils [servers/fastapi/utils/image_provider.py]"
        CheckFuncs["is_xxx_selected() functions"]
    end
    
    Constructor --> GetFunc
    GetFunc --> CheckFuncs
    
    Generate --> DALLE3
    Generate --> GPT15
    Generate --> GeminiFlash
    Generate --> NanoBanana
    Generate --> Pexels
    Generate --> Pixabay
    Generate --> ComfyUI
```

The service initializes by selecting the appropriate provider function at construction time [servers/fastapi/services/image_generation_service.py:32-56](). For details, see [Image Provider Architecture](#9.1).

**Sources:** [servers/fastapi/services/image_generation_service.py:32-56](), [servers/fastapi/utils/image_provider.py:19-28]()

### Provider Selection Logic

Provider selection is determined by checking environment variables through utility functions. The backend routing logic uses these checks to assign the internal `image_gen_func`.

| Provider | Check Function |
|----------|----------------|
| OpenAI DALL-E 3 | `is_dalle3_selected()` |
| OpenAI GPT Image 1.5 | `is_gpt_image_1_5_selected()` |
| Google Gemini Flash | `is_gemini_flash_selected()` |
| Google NanoBanana Pro | `is_nanobanana_pro_selected()` |
| Pexels Stock | `is_pixels_selected()` |
| Pixabay Stock | `is_pixabay_selected()` |
| ComfyUI | `is_comfyui_selected()` |

**Sources:** [servers/fastapi/utils/image_provider.py:19-28](), [servers/fastapi/services/image_generation_service.py:38-56]()

---

## Image Generation Workflow

The main `generate_image()` method orchestrates the complete generation workflow.

```mermaid
flowchart TB
    Start["generate_image(prompt: ImagePrompt)"]
    
    CheckDisabled{"is_image_generation_disabled() [Line 69]"}
    CheckFunc{"self.image_gen_func exists? [Line 73]"}
    
    IsStock{"is_stock_provider_selected() [Line 83]"}
    
    BuildPrompt["prompt.get_image_prompt(with_theme) [Line 77]"]
    
    CallProvider["await self.image_gen_func(image_prompt, output_directory)"]
    CallStock["await self.image_gen_func(image_prompt)"]
    
    CheckPath{"image_path starts with http? [Line 90]"}
    
    ReturnURL["Return string URL"]
    ReturnAsset["Return ImageAsset object [Line 93]"]
    ReturnPlaceholder["Return '/static/images/placeholder.jpg' [Line 105]"]
    
    Start --> CheckDisabled
    CheckDisabled -->|True| ReturnPlaceholder
    CheckDisabled -->|False| CheckFunc
    CheckFunc -->|None| ReturnPlaceholder
    CheckFunc -->|Exists| BuildPrompt
    
    BuildPrompt --> IsStock
    IsStock -->|True| CallStock
    IsStock -->|False| CallProvider
    
    CallStock --> CheckPath
    CallProvider --> CheckPath
    
    CheckPath -->|Yes| ReturnURL
    CheckPath -->|No| ReturnAsset
```

**Sources:** [servers/fastapi/services/image_generation_service.py:61-105]()

---

## AI Image Providers

AI providers generate images based on text prompts using models from OpenAI or Google.

- **OpenAI**: Supports `dall-e-3` and `gpt-image-1.5`. Implementation uses `AsyncOpenAI` [servers/fastapi/services/image_generation_service.py:107-122]().
- **Google**: Supports `gemini-2.5-flash-image-preview` and `gemini-3-pro-image-preview`. Implementation uses `genai.Client` [servers/fastapi/services/image_generation_service.py:144-167]().

For details, see [AI Image Providers](#9.2).

**Sources:** [servers/fastapi/services/image_generation_service.py:107-183]()

---

## Stock Image Providers

Stock providers retrieve existing photos matching a search query.

- **Pexels**: Uses `https://api.pexels.com/v1/search` with `PEXELS_API_KEY` [servers/fastapi/services/image_generation_service.py:185-193]().
- **Pixabay**: Uses `https://pixabay.com/api/` with `PIXABAY_API_KEY` [servers/fastapi/services/image_generation_service.py:195-202]().

For details, see [Stock Image Providers](#9.3).

**Sources:** [servers/fastapi/services/image_generation_service.py:185-202]()

---

## ComfyUI Integration

ComfyUI integration allows executing custom local/remote workflows.

- **Workflow Injection**: The system searches for a node titled `"Input Prompt"` to inject the prompt.
- **Execution**: Submits via `/prompt` endpoint and polls `/history/{prompt_id}` for completion.

For details, see [ComfyUI Integration](#9.4).

**Sources:** [servers/fastapi/services/image_generation_service.py:54-55](), [servers/fastapi/utils/model_availability.py:147-153]()

---

## Configuration & UI

### Configuration Management

The system manages configuration through environment variables. The backend uses environment getters to retrieve settings like API keys and quality levels [servers/fastapi/utils/get_env.py:72-119](). During CI/CD testing, image generation is typically disabled to save costs [ .github/workflows/test-all.yml:58-58]().

**Natural Language to Code Entity Space: Configuration Mapping**
```mermaid
graph LR
    subgraph "Frontend [servers/nextjs/components/LLMSelection.tsx]"
        UI["LLMProviderSelection component"]
        Validate["getLLMConfigValidationError()"]
    end
    
    subgraph "API [servers/nextjs/app/api/user-config/route.ts]"
        POST["POST /api/user-config"]
    end
    
    subgraph "Backend [servers/fastapi/utils/get_env.py]"
        GetPexels["get_pexels_api_key_env()"]
        GetDalle["get_dall_e_3_quality_env()"]
        GetComfy["get_comfyui_url_env()"]
    end
    
    UI --> Validate
    Validate --> POST
    POST --> GetPexels
    POST --> GetDalle
    POST --> GetComfy
```

**Sources:** [servers/fastapi/utils/get_env.py:72-119](), [.github/workflows/test-all.yml:58-58]()

### Frontend UI

The `LLMProviderSelection` component provides the interface for provider selection.

- **Validation**: `getLLMConfigValidationError` ensures required keys (e.g., `OPENAI_API_KEY` for DALL-E 3) are present before allowing the configuration to be saved.
- **Auto-selection**: Changing the text provider (LLM) triggers an auto-selection of a compatible image provider. For example, selecting OpenAI as an LLM defaults the image provider to `gpt-image-1.5`.

**Sources:** [servers/fastapi/utils/get_env.py:72-119](), [.github/ISSUE_TEMPLATE/bug_report.yml:98-110]()

---

