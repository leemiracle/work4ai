<!-- source: DeepWiki mcp.deepwiki.com · repo unopim/unopim · page 9 Magic AI · fetched 2026-11-17 -->

# Magic AI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/Webkul/Admin/src/Config/system.php](packages/Webkul/Admin/src/Config/system.php)
- [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php)
- [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php](packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php)
- [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php](packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/edit.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/field-type.blade.php)
- [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php](packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php)
- [packages/Webkul/Admin/src/Routes/rest-routes.php](packages/Webkul/Admin/src/Routes/rest-routes.php)
- [packages/Webkul/Core/src/Traits/CoreConfigField.php](packages/Webkul/Core/src/Traits/CoreConfigField.php)
- [packages/Webkul/MagicAI/src/MagicAI.php](packages/Webkul/MagicAI/src/MagicAI.php)
- [packages/Webkul/MagicAI/src/Services/AIModel.php](packages/Webkul/MagicAI/src/Services/AIModel.php)

</details>



Magic AI is an integrated feature in UnoPim that provides AI-powered content and image generation capabilities to enhance product information management. This system leverages various AI providers (OpenAI, Groq, and Ollama) to automatically generate product descriptions, category content, and product images based on user prompts.

For information about specific implementations of content generation, see [Content Generation](#9.1). For details on image generation capabilities, see [Image Generation](#9.2).

## Architecture Overview

The Magic AI system integrates with the Admin UI and Product/Category Management systems to provide AI generation capabilities throughout the UnoPim platform.

```mermaid
graph TD
    subgraph "Admin UI"
        TinyMCE["TinyMCE Editor"]
        MediaUpload["Media Upload"]
        AIButton["AI Generation Button"]
    end

    subgraph "Magic AI System"
        AIController["MagicAIController"]
        MagicAIService["MagicAI Service"]
        PromptService["Prompt Service"]
        ModelService["AIModel Service"]
        
        subgraph "AI Provider Adapters"
            OpenAIAdapter["OpenAI Service"]
            GroqAdapter["Groq Service"]
            OllamaAdapter["Ollama Service"]
        end
    end

    subgraph "External AI APIs"
        OpenAIAPI["OpenAI API"]
        GroqAPI["Groq API"]
        OllamaAPI["Ollama API"]
    end

    subgraph "UnoPim Core"
        ProductMgmt["Product Management"]
        CategoryMgmt["Category Management"]
        AttributeMgmt["Attribute Management"]
    end

    TinyMCE -- "Text generation" --> AIButton
    MediaUpload -- "Image generation" --> AIButton
    AIButton --> AIController
    
    AIController --> MagicAIService
    AIController --> PromptService
    AIController --> ModelService
    
    PromptService --> ProductMgmt
    PromptService --> CategoryMgmt
    PromptService --> AttributeMgmt
    
    MagicAIService --> OpenAIAdapter
    MagicAIService --> GroqAdapter
    MagicAIService --> OllamaAdapter
    
    OpenAIAdapter --> OpenAIAPI
    GroqAdapter --> GroqAPI
    OllamaAdapter --> OllamaAPI
```

Sources: [packages/Webkul/MagicAI/src/MagicAI.php](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php](), [packages/Webkul/MagicAI/src/Services/AIModel.php]()

## Components and Services

### MagicAI Service

The core service responsible for interacting with AI providers. It provides a unified interface for making requests to different AI platforms.

Key capabilities:
- Set AI platform (OpenAI, Groq, Ollama)
- Set model for generation
- Set prompts for content or image generation
- Generate text content through the `ask()` method
- Generate images through the `images()` method

```mermaid
classDiagram
    class MagicAI {
        +MAGIC_OPEN_AI: "openai"
        +MAGIC_GROQ_AI: "groq"
        +MAGIC_OLLAMA_AI: "ollama"
        +setPlatForm(platform): self
        +setModel(model): self
        +setPrompt(prompt, fieldType): self
        +setTemperature(temperature): self
        +ask(): string
        +images(options): array
        -getModelInstance(): Provider
    }
    
    class OpenAI {
        +ask(): string
        +images(options): array
    }
    
    class Groq {
        +ask(): string
    }
    
    class Ollama {
        +ask(): string
    }
    
    MagicAI --> OpenAI: creates
    MagicAI --> Groq: creates
    MagicAI --> Ollama: creates
```

Sources: [packages/Webkul/MagicAI/src/MagicAI.php:10-183]()

### AIModel Service

This service is responsible for retrieving and managing AI model information. Key capabilities include:

- Fetching available AI models from providers
- Validating API credentials
- Formatting model information for the UI
- Providing default models when API access is unavailable

Sources: [packages/Webkul/MagicAI/src/Services/AIModel.php:1-202]()

### Magic AI Controller

Handles HTTP requests for AI operations through a set of RESTful API endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/magic-ai/model` | GET | Retrieve all supported AI models |
| `/magic-ai/validate-credential` | GET | Validate API credentials |
| `/magic-ai/available-model` | GET | Get models available for current platform |
| `/magic-ai/suggestion-values` | GET | Get attribute suggestions for prompts |
| `/magic-ai/content` | POST | Generate AI content |
| `/magic-ai/image` | POST | Generate AI images |
| `/magic-ai/default-prompt` | GET | Get default prompts |

Sources: [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:1-194](), [packages/Webkul/Admin/src/Routes/rest-routes.php:38-52]()

## Content Generation Flow

The content generation process involves several components working together to produce AI-generated text:

```mermaid
sequenceDiagram
    participant User
    participant TinyMCE as "TinyMCE Editor"
    participant AIModal as "Magic AI Modal"
    participant Controller as "MagicAIController"
    participant PromptSvc as "Prompt Service"
    participant MagicAI as "MagicAI Service"
    participant AIProvider as "AI Provider API"

    User->>TinyMCE: Click Magic AI button
    TinyMCE->>AIModal: Open modal
    User->>AIModal: Select model
    User->>AIModal: Enter prompt
    User->>AIModal: Submit
    AIModal->>Controller: POST /magic-ai/content
    Controller->>PromptSvc: getPrompt(prompt, resourceId, resourceType)
    PromptSvc->>Controller: Enhanced prompt with context
    Controller->>MagicAI: setModel(model)
    Controller->>MagicAI: setPlatForm(platform)
    Controller->>MagicAI: setPrompt(prompt)
    MagicAI->>AIProvider: Request content generation
    AIProvider->>MagicAI: Return generated content
    MagicAI->>Controller: Return formatted content
    Controller->>AIModal: Display generated content
    User->>AIModal: Review and click Apply
    AIModal->>TinyMCE: Insert content into editor
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:1-517](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:94-124]()

## Image Generation Flow

The image generation process specifically leverages OpenAI's DALL-E models:

```mermaid
sequenceDiagram
    participant User
    participant MediaUpload as "Media Upload"
    participant AIModal as "Magic AI Image Modal"
    participant Controller as "MagicAIController"
    participant PromptSvc as "Prompt Service"
    participant MagicAI as "MagicAI Service"
    participant OpenAI as "OpenAI API"

    User->>MediaUpload: Click Generate with AI
    MediaUpload->>AIModal: Open modal
    User->>AIModal: Select DALL-E model (2 or 3)
    User->>AIModal: Configure parameters (size, quality, count)
    User->>AIModal: Enter prompt
    User->>AIModal: Submit
    AIModal->>Controller: POST /magic-ai/image
    Controller->>PromptSvc: getPrompt(prompt, resourceId, resourceType)
    PromptSvc->>Controller: Enhanced prompt
    Controller->>MagicAI: setModel(model)
    Controller->>MagicAI: setPlatForm("openai")
    Controller->>MagicAI: setPrompt(prompt)
    MagicAI->>OpenAI: Request image generation with options
    OpenAI->>MagicAI: Return generated images
    MagicAI->>Controller: Return image data
    Controller->>AIModal: Display generated images
    User->>AIModal: Select desired image(s)
    User->>AIModal: Click Apply
    AIModal->>MediaUpload: Add selected images to upload
```

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:1-760](), [packages/Webkul/Admin/src/Http/Controllers/MagicAIController.php:126-176]()

## Configuration and Setup

Magic AI requires configuration before use. Settings are available in the Admin UI under Configuration > General > Magic AI.

### Configuration Options

| Section | Field | Description |
|---------|-------|-------------|
| Settings | Enabled | Enable/disable Magic AI functionality |
| Settings | AI Platform | Select AI provider (OpenAI, Groq, Ollama) |
| Settings | API Key | API key for the selected platform |
| Settings | Organization | Organization ID (for OpenAI) |
| Settings | API Domain | API domain endpoint |
| Settings | API Model | Select available models for use |
| Image Generation | Enabled | Enable/disable AI image generation |

### Model Configuration

The system supports different models based on the selected AI platform:

1. **OpenAI Models**: GPT models for text (gpt-4o, gpt-3.5-turbo, etc.) and DALL-E models for images
2. **Groq Models**: Various LLM models including Llama, Mistral, etc.
3. **Ollama Models**: Open-source models for local deployment

Model validation occurs through the `/magic-ai/validate-credential` API endpoint, which tests the provided credentials against the platform's API.

Sources: [packages/Webkul/Admin/src/Config/system.php:15-77](), [packages/Webkul/Admin/src/Resources/views/configuration/magic-ai/field/model.blade.php:1-145]()

## UI Integration

### TinyMCE Integration

Magic AI integrates with the TinyMCE editor through a custom button in the toolbar that opens the AI generation modal:

1. A "Magic" button is added to the TinyMCE toolbar
2. Clicking the button opens a modal for AI content generation
3. The modal provides model selection, default prompts, and custom prompt input
4. Generated content can be reviewed and applied to the editor

Sources: [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:1-517]()

### Media Upload Integration

Image generation is integrated into the media upload component:

1. The upload button shows an option to "Generate with AI"
2. Selecting this opens the AI image generation modal
3. The modal allows selection of DALL-E models and configuration options
4. Generated images can be previewed, selected, and applied to the product

Sources: [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:1-760]()

## Enhanced Prompting

Magic AI includes features to enhance prompts with contextual information:

1. **Attribute Suggestions**: Users can insert product or category attributes into prompts using the `@` symbol
2. **Default Prompts**: Predefined prompts for common content generation needs
3. **Context-Aware Prompting**: The prompt service enhances user input with product or category context

This creates more relevant generated content by including specific product or category information in the prompts.

Sources: [packages/Webkul/Admin/src/Resources/views/components/tinymce/index.blade.php:77-103](), [packages/Webkul/Admin/src/Resources/views/components/media/images.blade.php:238-264]()

## AI Provider Support

### OpenAI Integration

Full support for:
- Text generation with GPT models
- Image generation with DALL-E 2 and DALL-E 3
- Model selection and validation

### Groq Integration

Support for:
- Text generation with various LLM models
- Model selection and validation

### Ollama Integration

Support for:
- Text generation with open-source models
- Local deployment options

Each provider is implemented through a dedicated service class that handles the specific API requirements of that platform.

Sources: [packages/Webkul/MagicAI/src/MagicAI.php:146-174]()

## Usage in UnoPim

Magic AI is primarily used in the following contexts within UnoPim:

1. **Product Management**: Generate product descriptions, features, specifications, and images
2. **Category Management**: Generate category descriptions and promotional content
3. **Marketing Content**: Generate SEO descriptions, meta tags, and promotional copy

The integration with both product and category management allows for consistent AI-enhanced content across the product information management system.

---

