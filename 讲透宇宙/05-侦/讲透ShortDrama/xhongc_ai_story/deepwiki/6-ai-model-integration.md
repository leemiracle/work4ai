<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 6 AI Model Integration · fetched 2026-11-12 -->

# AI Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- backend/apps/models/migrations/0004_create_mock_providers.py
- backend/apps/models/models.py
- backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py
- backend/core/ai_client/mock_image2video_client.py
- backend/core/ai_client/mock_llm_client.py
- backend/core/ai_client/mock_text2image_client.py

</details>



## Purpose and Scope

This document describes how the AI Story platform integrates with external AI services to power the five-stage video generation pipeline. The integration layer implements the Dependency Inversion Principle (DIP), allowing the system to depend on abstract interfaces rather than concrete AI service implementations. This architecture enables flexible provider selection, A/B testing, cost optimization, and seamless development workflows using mock services.

For detailed information about specific subsystems:
- Model provider configuration and the `create_ai_client` factory pattern: see [Model Provider System](#6.1)
- Prompt template management and variable resolution: see [Prompt Template System](#6.2)
- Mock API infrastructure for development: see [Mock API System](#6.3)
- Technical implementation of mock clients: see [Mock Client Implementations](#6.4)

For information about how stage processors use these AI clients: see [Pipeline Stage Processors](#5)

---

## Integration Architecture Overview

The AI integration layer sits between pipeline stage processors and external AI services, providing a unified interface for all AI operations regardless of the underlying provider.

```mermaid
graph TB
    subgraph "Pipeline Layer"
        LLMProc["LLMStageProcessor<br/>(rewrite, storyboard, camera_movement)"]
        T2IProc["Text2ImageStageProcessor<br/>(image_generation)"]
        I2VProc["Image2VideoStageProcessor<br/>(video_generation)"]
    end
    
    subgraph "Integration Layer"
        Factory["create_ai_client()<br/>Factory Function"]
        
        Factory --> LLMBase["LLMClient<br/>(base class)"]
        Factory --> T2IBase["Text2ImageClient<br/>(base class)"]
        Factory --> I2VBase["Image2VideoClient<br/>(base class)"]
    end
    
    subgraph "Configuration"
        MPModel["ModelProvider Model"]
        MPModel --> ProviderType["provider_type:<br/>llm/text2image/image2video"]
        MPModel --> ExecClass["executor_class:<br/>Python class path"]
        MPModel --> APIConfig["API credentials:<br/>api_url, api_key, model_name"]
    end
    
    subgraph "Concrete Implementations"
        LLMBase --> OpenAI["OpenAIClient"]
        LLMBase --> MockLLM["MockLLMClient"]
        
        T2IBase --> T2IClient["Text2ImageClient<br/>(Stable Diffusion)"]
        T2IBase --> ComfyUI1["ComfyUIClient"]
        T2IBase --> MockT2I["MockText2ImageClient"]
        
        I2VBase --> I2VClient["Image2VideoClient<br/>(Runway/Pika)"]
        I2VBase --> ComfyUI2["ComfyUIClient"]
        I2VBase --> MockI2V["MockImage2VideoClient"]
    end
    
    LLMProc --> Factory
    T2IProc --> Factory
    I2VProc --> Factory
    
    Factory --> MPModel
    
    OpenAI --> ExtAPI1["OpenAI API"]
    T2IClient --> ExtAPI2["Stable Diffusion API"]
    I2VClient --> ExtAPI3["Runway/Pika API"]
    
    MockLLM --> LocalMock["Local Mock Responses"]
    MockT2I --> LocalMock
    MockI2V --> LocalMock
```

**Sources:** [backend/apps/models/models.py:10-126](), [backend/core/ai_client/mock_llm_client.py:1-216](), [backend/core/ai_client/mock_text2image_client.py:1-113](), [backend/core/ai_client/mock_image2video_client.py:1-105]()

---

## ModelProvider Configuration Model

The `ModelProvider` model is the central configuration entity that defines AI service connections. Each provider instance represents a specific AI service endpoint with its credentials and parameters.

### Provider Type System

The platform supports three types of AI providers, each serving specific pipeline stages:

| Provider Type | Database Value | Pipeline Stages | Executor Classes Available |
|--------------|----------------|-----------------|---------------------------|
| **LLM** | `llm` | rewrite, storyboard, camera_movement | `OpenAIClient`, `MockLLMClient` |
| **Text-to-Image** | `text2image` | image_generation | `Text2ImageClient`, `ComfyUIClient`, `MockText2ImageClient` |
| **Image-to-Video** | `image2video` | video_generation | `Image2VideoClient`, `ComfyUIClient`, `MockImage2VideoClient` |

**Sources:** [backend/apps/models/models.py:16-20](), [backend/apps/models/models.py:23-38]()

### ModelProvider Schema

```mermaid
erDiagram
    ModelProvider {
        uuid id PK
        string name
        string provider_type "llm/text2image/image2video"
        string executor_class "Python class path"
        string api_url
        string api_key "encrypted storage planned"
        string model_name
        int max_tokens "LLM only"
        float temperature "LLM only"
        float top_p "LLM only"
        int timeout
        boolean is_active
        int priority "load balancing weight"
        int rate_limit_rpm
        int rate_limit_rpd
        json extra_config
        datetime created_at
        datetime updated_at
    }
    
    ModelUsageLog {
        uuid id PK
        uuid model_provider_id FK
        json request_data
        json response_data
        int tokens_used
        int latency_ms
        string status
        string error_message
        uuid project_id
        string stage_type
        datetime created_at
    }
    
    ModelProvider ||--o{ ModelUsageLog : "tracks usage"
```

**Sources:** [backend/apps/models/models.py:40-86](), [backend/apps/models/models.py:128-169]()

### Key ModelProvider Fields

**Identity and Type:**
- `id`: UUID primary key
- `name`: Human-readable identifier (e.g., "Mock LLM API", "OpenAI GPT-4")
- `provider_type`: One of `llm`, `text2image`, `image2video`

**Executor Configuration:**
- `executor_class`: Full Python class path implementing the provider type interface (e.g., `core.ai_client.mock_llm_client.MockLLMClient`)
- The `get_executor_choices()` method returns valid executor classes for the provider type
- The `validate_executor_class()` method ensures the configured executor matches the provider type

**API Connection:**
- `api_url`: Service endpoint (e.g., "https://api.openai.com/v1" or "http://localhost:8010/api/mock/llm/")
- `api_key`: Authentication credentials
- `model_name`: Specific model identifier (e.g., "gpt-4", "mock-llm-v1")

**Parameters:**
- `max_tokens`, `temperature`, `top_p`: LLM generation parameters
- `timeout`: Request timeout in seconds
- `extra_config`: JSON field for provider-specific configuration

**Management:**
- `is_active`: Enable/disable without deletion
- `priority`: Higher values preferred for load balancing (default: 0)
- `rate_limit_rpm`, `rate_limit_rpd`: Rate limiting thresholds

**Sources:** [backend/apps/models/models.py:40-74]()

---

## Configuration Resolution Flow

The system resolves which AI provider to use through a three-tier hierarchy, allowing fine-grained control at project, template, and system levels.

```mermaid
flowchart TD
    Start["Stage Processor Executes<br/>(e.g., LLMStageProcessor)"]
    
    Start --> CheckProject{"Project has<br/>model_config?"}
    
    CheckProject -->|Yes| GetStageProviders["Get stage-specific providers<br/>from project.model_config"]
    GetStageProviders --> StageKey{"Stage key exists?<br/>(e.g., 'rewrite_providers')"}
    
    StageKey -->|Yes| ProviderList["Get providers list:<br/>project.model_config['rewrite_providers']"]
    ProviderList --> SelectFirst["Select first active provider<br/>TODO: Implement load balancing"]
    
    StageKey -->|No| CheckTemplate
    CheckProject -->|No| CheckTemplate{"Project has<br/>prompt_template_set?"}
    
    CheckTemplate -->|Yes| GetTemplate["Get PromptTemplate<br/>for current stage_type"]
    GetTemplate --> TemplateProvider{"Template has<br/>model_provider?"}
    
    TemplateProvider -->|Yes| UseTemplate["Use template.model_provider"]
    TemplateProvider -->|No| SystemDefault
    
    CheckTemplate -->|No| SystemDefault["Query ModelProvider.objects<br/>filter(provider_type=X, is_active=True)<br/>order_by('-priority')"]
    
    SystemDefault --> UseSystem["Use first provider<br/>from system query"]
    
    SelectFirst --> CreateClient["create_ai_client(provider)"]
    UseTemplate --> CreateClient
    UseSystem --> CreateClient
    
    CreateClient --> LoadExecutor["Dynamic import:<br/>executor_class path"]
    LoadExecutor --> Instantiate["Instantiate executor<br/>with provider config"]
    Instantiate --> Execute["Execute AI operation"]
```

**Sources:** [backend/apps/models/models.py:1-126](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-125]()

### Configuration Hierarchy Details

**Tier 1: Project-Level Configuration (Highest Priority)**

Projects can specify different providers for each stage via the `model_config` JSON field:

```python
project.model_config = {
    "rewrite_providers": [provider_uuid_1, provider_uuid_2],
    "storyboard_providers": [provider_uuid_3],
    "image_providers": [provider_uuid_4],
    "camera_providers": [provider_uuid_5],
    "video_providers": [provider_uuid_6]
}
```

This enables:
- A/B testing different LLMs for the same stage
- Cost optimization by routing stages to cheaper providers
- Fallback providers if the primary fails
- Custom workflows per project

**Tier 2: Template-Level Configuration**

Each `PromptTemplate` can specify a default `model_provider` foreign key. When a project uses a template set without project-level overrides, the template's provider is used.

**Tier 3: System-Level Default**

If no project or template configuration exists, the system queries for active providers of the required type, ordered by priority:

```python
ModelProvider.objects.filter(
    provider_type='llm',  # or 'text2image' or 'image2video'
    is_active=True
).order_by('-priority').first()
```

**Sources:** [backend/apps/models/models.py:76-86]()

---

## Mock Provider System

Mock providers are first-class AI service implementations designed for development, testing, and demonstration purposes. They return predefined responses without external API calls, enabling rapid development and cost-free testing.

### Mock Provider Configuration

The migration [backend/apps/models/migrations/0004_create_mock_providers.py]() creates three mock providers during database setup:

```mermaid
graph LR
    Migration["0004_create_mock_providers.py"]
    
    Migration --> MockLLM["Mock LLM API<br/>ModelProvider"]
    Migration --> MockT2I["Mock Text2Image API<br/>ModelProvider"]
    Migration --> MockI2V["Mock Image2Video API<br/>ModelProvider"]
    
    MockLLM --> LLMConfig["provider_type: 'llm'<br/>executor_class:<br/>'core.ai_client.mock_llm_client.MockLLMClient'<br/>api_url: 'http://localhost:8010/api/mock/llm/'<br/>model_name: 'mock-llm-v1'<br/>priority: 100"]
    
    MockT2I --> T2IConfig["provider_type: 'text2image'<br/>executor_class:<br/>'core.ai_client.mock_text2image_client.MockText2ImageClient'<br/>api_url: 'http://localhost:8010/api/mock'<br/>model_name: 'mock-text2image-v1'<br/>priority: 100"]
    
    MockI2V --> I2VConfig["provider_type: 'image2video'<br/>executor_class:<br/>'core.ai_client.mock_image2video_client.MockImage2VideoClient'<br/>api_url: 'http://localhost:8010/api/mock'<br/>model_name: 'mock-image2video-v1'<br/>priority: 100"]
```

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:7-124]()

### Mock Provider Characteristics

All mock providers share these configuration patterns:

| Field | Value Pattern | Purpose |
|-------|---------------|---------|
| `priority` | 100 (high) | Ensures mock providers are selected by default in development |
| `api_key` | "mock-api-key-not-required" | Placeholder value, not validated |
| `is_active` | True | Enabled by default after migration |
| `extra_config['is_mock']` | True | Metadata flag identifying mock providers |
| `rate_limit_rpm` | High (100-1000) | No real API to protect |

**Sources:** [backend/apps/models/migrations/0004_create_mock_providers.py:15-91]()

---

## Executor Class System

The `executor_class` field implements the Dependency Inversion Principle by storing a string path to the Python class that handles AI operations. The factory function dynamically imports and instantiates the appropriate class at runtime.

### Executor Class Mapping

```mermaid
graph TB
    subgraph "LLM Executors"
        LLMChoice1["'core.ai_client.openai_client.OpenAIClient'"]
        LLMChoice2["'core.ai_client.mock_llm_client.MockLLMClient'"]
    end
    
    subgraph "Text2Image Executors"
        T2IChoice1["'core.ai_client.text2image_client.Text2ImageClient'"]
        T2IChoice2["'core.ai_client.comfyui_client.ComfyUIClient'"]
        T2IChoice3["'core.ai_client.mock_text2image_client.MockText2ImageClient'"]
    end
    
    subgraph "Image2Video Executors"
        I2VChoice1["'core.ai_client.image2video_client.Image2VideoClient'"]
        I2VChoice2["'core.ai_client.comfyui_client.ComfyUIClient'"]
        I2VChoice3["'core.ai_client.mock_image2video_client.MockImage2VideoClient'"]
    end
    
    ProviderType["ModelProvider.provider_type"]
    
    ProviderType -->|"'llm'"| LLMChoice1
    ProviderType -->|"'llm'"| LLMChoice2
    
    ProviderType -->|"'text2image'"| T2IChoice1
    ProviderType -->|"'text2image'"| T2IChoice2
    ProviderType -->|"'text2image'"| T2IChoice3
    
    ProviderType -->|"'image2video'"| I2VChoice1
    ProviderType -->|"'image2video'"| I2VChoice2
    ProviderType -->|"'image2video'"| I2VChoice3
```

**Sources:** [backend/apps/models/models.py:23-38]()

### Executor Class Validation

The `ModelProvider` model provides methods to ensure executor class validity:

**`get_executor_choices()`** - Returns valid executor options for the provider type:
```python
executor_map = {
    'llm': self.LLM_EXECUTORS,
    'text2image': self.TEXT2IMAGE_EXECUTORS,
    'image2video': self.IMAGE2VIDEO_EXECUTORS,
}
return executor_map.get(self.provider_type, [])
```

**`get_default_executor()`** - Returns the first (default) executor for the provider type

**`validate_executor_class()`** - Checks if the configured executor is in the allowed list for the provider type

**Sources:** [backend/apps/models/models.py:88-125]()

---

## Mock Client Response Patterns

Mock clients return predefined, realistic responses that enable end-to-end testing of the video generation pipeline without external dependencies.

### MockLLMClient Response Templates

The `MockLLMClient` maintains a dictionary of stage-specific response templates:

```mermaid
graph TD
    Prompt["Input Prompt<br/>(from stage processor)"]
    
    Prompt --> Analyze["Analyze prompt keywords:<br/>prompt.lower()"]
    
    Analyze --> Rewrite{"Contains:<br/>'改写'/'rewrite'?"}
    Analyze --> Storyboard{"Contains:<br/>'分镜'/'storyboard'?"}
    Analyze --> Camera{"Contains:<br/>'运镜'/'camera'?"}
    
    Rewrite -->|Yes| RewriteResp["MOCK_RESPONSES['rewrite']<br/>Optimized story text"]
    Storyboard -->|Yes| StoryResp["MOCK_RESPONSES['storyboard']<br/>JSON array of 3 scenes"]
    Camera -->|Yes| CameraResp["MOCK_RESPONSES['camera_movement']<br/>JSON camera parameters"]
    
    Rewrite -->|No| Default
    Storyboard -->|No| Default
    Camera -->|No| Default["MOCK_RESPONSES['default']<br/>Generic response"]
    
    RewriteResp --> Response["AIResponse object<br/>with metadata"]
    StoryResp --> Response
    CameraResp --> Response
    Default --> Response
```

**Sources:** [backend/core/ai_client/mock_llm_client.py:18-75](), [backend/core/ai_client/mock_llm_client.py:177-197]()

### MockText2ImageClient URL Generation

The `MockText2ImageClient` uses deterministic hash-based selection to ensure consistent images for the same prompt:

```python
# From MOCK_IMAGE_URLS list
MOCK_IMAGE_URLS = [
    "https://picsum.photos/1024/1024?random=1",
    "https://picsum.photos/1024/1024?random=2",
    # ... 5 URLs total
]

# Select based on prompt hash
prompt_hash = hash(prompt) % len(MOCK_IMAGE_URLS)
base_url = MOCK_IMAGE_URLS[prompt_hash]

# Add seed for multiple samples
url = f"{base_url}&seed={prompt_hash + i}"
```

This ensures the same prompt always returns the same placeholder image, making UI behavior predictable during development.

**Sources:** [backend/core/ai_client/mock_text2image_client.py:18-76]()

### MockImage2VideoClient Video Selection

The `MockImage2VideoClient` uses a similar hash-based approach with sample video URLs:

```python
MOCK_VIDEO_URLS = [
    "https://sample-videos.com/video123/mp4/720/big_buck_bunny_720p_1mb.mp4",
    "https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4",
    "https://test-videos.co.uk/vids/bigbuckbunny/mp4/h264/360/Big_Buck_Bunny_360_10s_1MB.mp4",
]

# Hash-based selection from image URL
image_hash = hash(image_url) % len(MOCK_VIDEO_URLS)
video_url = MOCK_VIDEO_URLS[image_hash]
```

**Sources:** [backend/core/ai_client/mock_image2video_client.py:17-69]()

---

## Model Usage Tracking

The `ModelUsageLog` model records every AI API call for analytics, cost tracking, and debugging.

### Usage Log Schema

Each log entry captures:

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Primary key |
| `model_provider` | ForeignKey | Reference to the ModelProvider used |
| `request_data` | JSON | Full request payload sent to AI service |
| `response_data` | JSON | Complete response from AI service |
| `tokens_used` | Integer | Token consumption (LLM only) |
| `latency_ms` | Integer | Request duration in milliseconds |
| `status` | String | "success" or error status |
| `error_message` | Text | Error details if failed |
| `project_id` | UUID | Associated project (nullable) |
| `stage_type` | String | Pipeline stage (e.g., "rewrite") |
| `created_at` | DateTime | Timestamp |

**Sources:** [backend/apps/models/models.py:128-169]()

### Usage Log Indexing

The model defines composite indexes for common query patterns:

```python
indexes = [
    models.Index(fields=['model_provider', '-created_at']),  # Provider usage over time
    models.Index(fields=['project_id', 'stage_type']),       # Project-specific analytics
]
```

**Sources:** [backend/apps/models/models.py:163-166]()

---

## Integration with Prompt Templates

Mock providers are pre-configured as default providers for mock prompt templates created by migration [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py]().

### Template-Provider Binding

```mermaid
graph LR
    TemplateSet["PromptTemplateSet:<br/>'Mock API 测试模板集'"]
    
    TemplateSet --> T1["PromptTemplate<br/>stage_type: 'rewrite'"]
    TemplateSet --> T2["PromptTemplate<br/>stage_type: 'storyboard'"]
    TemplateSet --> T3["PromptTemplate<br/>stage_type: 'image_generation'"]
    TemplateSet --> T4["PromptTemplate<br/>stage_type: 'camera_movement'"]
    TemplateSet --> T5["PromptTemplate<br/>stage_type: 'video_generation'"]
    
    T1 --> P1["model_provider:<br/>Mock LLM API"]
    T2 --> P1
    T4 --> P1
    
    T3 --> P2["model_provider:<br/>Mock Text2Image API"]
    
    T5 --> P3["model_provider:<br/>Mock Image2Video API"]
```

**Sources:** [backend/apps/prompts/migrations/0005_create_mock_prompt_templates.py:54-202]()

This binding ensures that projects using the mock template set automatically use mock providers for all stages, creating a complete mock workflow for development.

---

## Summary

The AI Model Integration layer provides:

1. **Abstraction**: Stage processors depend on interfaces (`LLMClient`, `Text2ImageClient`, `Image2VideoClient`), not concrete implementations
2. **Flexibility**: Three-tier configuration hierarchy (project > template > system) enables fine-grained control
3. **Extensibility**: New AI services can be added by implementing the base client interface and adding an executor class entry
4. **Development Support**: Mock clients provide complete offline development and testing capabilities
5. **Observability**: Usage logs track all AI operations for analytics and debugging
6. **Type Safety**: Provider types and executor classes are validated to prevent configuration errors

For implementation details of specific subsystems, see:
- [Model Provider System](#6.1) - Configuration management and client factory
- [Prompt Template System](#6.2) - Template rendering and variable resolution
- [Mock API System](#6.3) - Development infrastructure
- [Mock Client Implementations](#6.4) - Technical details of mock responses

**Sources:** [backend/apps/models/models.py:1-170](), [backend/apps/models/migrations/0004_create_mock_providers.py:1-125](), [backend/core/ai_client/mock_llm_client.py:1-216](), [backend/core/ai_client/mock_text2image_client.py:1-113](), [backend/core/ai_client/mock_image2video_client.py:1-105]()

---

