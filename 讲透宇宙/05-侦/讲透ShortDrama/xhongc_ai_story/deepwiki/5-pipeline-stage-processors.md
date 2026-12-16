<!-- source: DeepWiki mcp.deepwiki.com · repo xhongc/ai_story · page 5 Pipeline Stage Processors · fetched 2026-11-12 -->

# Pipeline Stage Processors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- backend/apps/content/processors/image2video_stage.py
- backend/apps/content/processors/llm_stage.py
- backend/apps/content/processors/text2image_stage.py
- frontend/package-lock.json

</details>



## Purpose and Scope

This document describes the **Stage Processor** architecture that implements the five-stage video generation pipeline. Stage processors are the core execution units that handle each transformation step: rewrite, storyboard, image generation, camera movement, and video generation.

For detailed information about specific processors, see:
- [LLM Stage Processor](#5.1) - for rewrite, storyboard, and camera_movement stages
- [Text-to-Image Stage Processor](#5.2) - for image_generation stage
- [Image-to-Video Stage Processor](#5.3) - for video_generation stage

For information about how stages are executed via API endpoints, see [Project API Endpoints](#4.1).

---

## StageProcessor Base Class

All stage processors inherit from `core.pipeline.base.StageProcessor`, which defines the contract for pipeline stage execution. Each processor implements a specific stage type and is responsible for:

1. **Validation** - Verifying prerequisites before execution
2. **Processing** - Executing the AI generation task
3. **Result Persistence** - Saving outputs to `ProjectStage` model
4. **Error Handling** - Managing failures and retry logic

### Core Responsibilities

| Responsibility | Description |
|----------------|-------------|
| **Stage Identification** | Each processor has a `stage_type` attribute (e.g., `'rewrite'`, `'image_generation'`) |
| **Input Resolution** | Reads from `ProjectStage.input_data` or previous stage's `output_data` |
| **AI Client Management** | Resolves and creates appropriate AI client based on `ModelProvider` |
| **Prompt Construction** | Builds prompts from `PromptTemplate` using Jinja2 rendering |
| **Output Persistence** | Saves results to `ProjectStage.output_data` and propagates to downstream stages |
| **Progress Reporting** | Yields progress events for real-time WebSocket/SSE updates |

**Sources:** [backend/apps/content/processors/llm_stage.py:1-547](), [backend/apps/content/processors/text2image_stage.py:1-545](), [backend/apps/content/processors/image2video_stage.py:1-599]()

---

## Processor Implementations

The system provides three concrete processor implementations:

### Class Hierarchy

```mermaid
classDiagram
    class StageProcessor {
        <<abstract>>
        +stage_type: str
        +validate(context) bool
        +process(context) StageResult
        +process_stream(project_id, input_data) Generator
        +on_failure(context, error) void
    }
    
    class LLMStageProcessor {
        +stage_type: str
        -_get_prompt_template(project) PromptTemplate
        -_get_ai_client(project) AIClient
        -_build_prompt(project, input_data) str
        -_save_result(project, stage, text, prompt, metadata) dict
        -_get_input_data(project, stage) dict
        +process_stream(project_id, input_data) Generator
    }
    
    class Text2ImageStageProcessor {
        +stage_type: "image_generation"
        +max_concurrent: int
        -_get_text2image_provider(project) ModelProvider
        -_build_prompt(project, storyboard) str
        -_generate_single_image(project, storyboard, provider) list
        -_save_result(project, stage, storyboard, result) void
        +process_stream(project_id, storyboard_ids) Generator
    }
    
    class Image2VideoStageProcessor {
        +stage_type: "video_generation"
        +max_concurrent: int
        +poll_interval: int
        +max_wait_time: int
        -_get_image2video_provider(project) ModelProvider
        -_build_prompt(project, storyboard) str
        -_generate_single_video_stream(project, storyboard, scene_number, provider) Generator
        +process_stream(project_id, storyboard_ids) Generator
    }
    
    StageProcessor <|-- LLMStageProcessor
    StageProcessor <|-- Text2ImageStageProcessor
    StageProcessor <|-- Image2VideoStageProcessor
```

### Processor-to-Stage Mapping

| Processor Class | Stage Types | AI Service Type | Primary Method |
|-----------------|-------------|-----------------|----------------|
| `LLMStageProcessor` | `rewrite`, `storyboard`, `camera_movement` | OpenAI, Claude, MockLLM | `generate_stream()` |
| `Text2ImageStageProcessor` | `image_generation` | Stable Diffusion, DALL-E, MockText2Image | `generate()` |
| `Image2VideoStageProcessor` | `video_generation` | Runway, Pika, MockImage2Video | `_generate_video()` |

**Sources:** [backend/apps/content/processors/llm_stage.py:22-46](), [backend/apps/content/processors/text2image_stage.py:24-44](), [backend/apps/content/processors/image2video_stage.py:27-51]()

---

## Lifecycle Methods

Every stage processor follows a standardized execution lifecycle:

### Execution Sequence

```mermaid
sequenceDiagram
    participant API as "ProjectViewSet<br/>execute_stage()"
    participant Processor as "StageProcessor"
    participant DB as "ProjectStage<br/>Model"
    participant AI as "AI Client<br/>(ModelProvider)"
    participant Redis as "Redis Pub/Sub"
    
    API->>Processor: validate(context)
    Processor->>DB: Check previous stages
    Processor->>DB: Check PromptTemplate exists
    DB-->>Processor: validation result
    Processor-->>API: bool (can execute?)
    
    alt Validation Failed
        API-->>API: Return error response
    end
    
    API->>Processor: process_stream(project_id, input_data)
    Processor->>DB: Get/Create ProjectStage
    Processor->>DB: Set status='processing'
    
    Processor->>Redis: Publish 'stage_update' event
    
    loop For each generation task
        Processor->>Processor: _build_prompt(project, input_data)
        Processor->>AI: generate_stream(prompt) / generate(prompt)
        AI-->>Processor: Yield token/progress chunks
        Processor->>Redis: Publish 'token'/'progress' events
        Processor->>Processor: _save_result(...)
        Processor->>DB: Update ProjectStage.output_data
    end
    
    Processor->>DB: Set status='completed'
    Processor->>Redis: Publish 'done' event
    Processor-->>API: Final yield {'type': 'done'}
    
    alt On Error
        Processor->>Processor: on_failure(context, error)
        Processor->>DB: Set status='failed'
        Processor->>Redis: Publish 'error' event
    end
```

**Sources:** [backend/apps/content/processors/llm_stage.py:84-218](), [backend/apps/content/processors/text2image_stage.py:99-263](), [backend/apps/content/processors/image2video_stage.py:203-354]()

### Method Descriptions

#### validate()

Verifies that a stage can execute by checking:
- Project existence
- Completion status of prerequisite stages
- Availability of required `PromptTemplate`
- Availability of required `ModelProvider`
- Presence of input data (from previous stage or project)

```python
# Example from LLMStageProcessor
def validate(self, context: PipelineContext) -> bool:
    project = Project.objects.get(id=context.project_id)
    template = self._get_prompt_template(project)
    if not template:
        return False
    # Check prerequisite stages...
    return True
```

**Sources:** [backend/apps/content/processors/llm_stage.py:47-82](), [backend/apps/content/processors/text2image_stage.py:46-90](), [backend/apps/content/processors/image2video_stage.py:53-112]()

#### process_stream()

Executes the stage with real-time progress updates. This is the primary execution method used by the SSE streaming mode. It:

1. Retrieves or creates the `ProjectStage` record
2. Sets stage status to `'processing'`
3. Yields `stage_update` event
4. Iterates through generation tasks (scenes/storyboards)
5. Yields progress events (`token`, `progress`, `image_generated`, etc.)
6. Saves results via `_save_result()`
7. Updates `ProjectStage.output_data`
8. Yields final `done` event

**Yield Event Types:**

| Event Type | Emitted By | Purpose |
|-----------|------------|---------|
| `stage_update` | All processors | Stage status changed (processing/completed/failed) |
| `token` | LLMStageProcessor | Single token from streaming LLM response |
| `progress` | Text2ImageStageProcessor, Image2VideoStageProcessor | Progress counter (e.g., "3/10 images generated") |
| `image_generated` | Text2ImageStageProcessor | Single image generation completed |
| `video_generated` | Image2VideoStageProcessor | Single video generation completed |
| `done` | All processors | Stage completed successfully |
| `error` | All processors | Stage encountered error |
| `info`, `warning` | All processors | Informational messages |

**Sources:** [backend/apps/content/processors/llm_stage.py:84-218](), [backend/apps/content/processors/text2image_stage.py:99-263](), [backend/apps/content/processors/image2video_stage.py:203-354]()

#### on_failure()

Handles errors by updating the `ProjectStage` record:
- Sets `status='failed'`
- Stores error message in `error_message` field
- Allows for retry via `retry_stage` API endpoint

**Sources:** [backend/apps/content/processors/llm_stage.py:220-235](), [backend/apps/content/processors/text2image_stage.py:264-279](), [backend/apps/content/processors/image2video_stage.py:356-370]()

---

## Stage Data Flow

Stage processors read and write data through the `ProjectStage` model, which acts as a persistent state container for each pipeline stage.

### ProjectStage Data Structure

```mermaid
graph LR
    subgraph "ProjectStage Model"
        ID["id<br/>(UUID)"]
        Type["stage_type<br/>(str)"]
        Status["status<br/>(processing/completed/failed)"]
        Input["input_data<br/>(JSONField)"]
        Output["output_data<br/>(JSONField)"]
        Error["error_message<br/>(TextField)"]
    end
    
    subgraph "Data Flow"
        PrevStage["Previous Stage<br/>output_data"]
        CurrProcessor["Current Processor<br/>process_stream()"]
        NextStage["Next Stage<br/>input_data"]
        
        PrevStage -->|"Read"| Input
        Input -->|"Read"| CurrProcessor
        CurrProcessor -->|"Write"| Output
        Output -->|"Propagate"| NextStage
    end
```

### Input Data Resolution

Each processor resolves input data using a priority hierarchy:

```mermaid
graph TD
    Start["Processor.process_stream()"] --> CheckParam{"input_data<br/>parameter<br/>provided?"}
    CheckParam -->|Yes| UseParam["Use parameter"]
    CheckParam -->|No| CheckStage{"ProjectStage<br/>.input_data<br/>exists?"}
    
    CheckStage -->|Yes| UseStage["Use ProjectStage.input_data"]
    CheckStage -->|No| GetFromPrev["_get_input_data()<br/>Retrieve from previous stage"]
    
    GetFromPrev --> CheckType{"stage_type?"}
    CheckType -->|"rewrite"| UseProject["Use Project.original_topic"]
    CheckType -->|"storyboard"| UseRewrite["Use rewrite stage<br/>.output_data"]
    CheckType -->|"camera_movement"| UseStoryboard["Use storyboard stage<br/>.output_data"]
    CheckType -->|"image_generation"| UseStoryboard2["Use storyboard stage<br/>.output_data"]
    CheckType -->|"video_generation"| UseBoth["Use image_generation<br/>+ camera_movement<br/>.output_data"]
    
    UseParam --> BuildPrompt["Build prompt with data"]
    UseStage --> BuildPrompt
    UseProject --> BuildPrompt
    UseRewrite --> BuildPrompt
    UseStoryboard --> BuildPrompt
    UseStoryboard2 --> BuildPrompt
    UseBoth --> BuildPrompt
```

**Example: LLMStageProcessor Input Resolution**

```python
# Source: backend/apps/content/processors/llm_stage.py:239-280
def _get_input_data(self, project: Project, stage: ProjectStage) -> Dict[str, Any]:
    if stage.input_data:
        return stage.input_data
    
    if self.stage_type == 'rewrite':
        return {'raw_text': project.original_topic, 'human_text': ''}
    elif self.stage_type == 'storyboard':
        rewrite_stage = ProjectStage.objects.filter(
            project=project, stage_type='rewrite', status='completed'
        ).first()
        return {'raw_text': rewrite_stage.output_data.get('raw_text', '')}
    # ...
```

**Sources:** [backend/apps/content/processors/llm_stage.py:239-280](), [backend/apps/content/processors/text2image_stage.py:118-159](), [backend/apps/content/processors/image2video_stage.py:238-249]()

### Output Data Propagation

After processing, each stage saves results to its own `output_data` and propagates necessary data to downstream stages:

| Stage | Saves To | Also Propagates To |
|-------|----------|-------------------|
| `rewrite` | `rewrite.output_data['raw_text']` | `storyboard.input_data['raw_text']` |
| `storyboard` | `storyboard.output_data['human_text']['scenes']` | `image_generation.input_data`, `camera_movement.input_data`, `video_generation.input_data` |
| `image_generation` | `image_generation.output_data['human_text']['scenes'][i]['urls']` | `video_generation.input_data['human_text']['scenes'][i]['urls']` |
| `camera_movement` | `camera_movement.output_data['human_text']['scenes'][i]['camera_movement']` | `video_generation.input_data['human_text']['scenes'][i]['camera_movement']` |
| `video_generation` | `video_generation.output_data['human_text']['scenes'][i]['video_urls']` | (Terminal stage - exported to JianyingPro) |

**Example: Text2ImageStageProcessor Result Propagation**

```python
# Source: backend/apps/content/processors/text2image_stage.py:283-363
def _save_result(self, project, stage, storyboard, result):
    # Save to current stage (image_generation)
    scenes = copy.deepcopy(stage.output_data.get("human_text", {}).get("scenes", []))
    for each in scenes:
        if each["scene_number"] == storyboard["scene_number"]:
            each["urls"] = result
    
    # Propagate to video_generation stage
    video_stage = ProjectStage.objects.filter(
        project=project, stage_type="video_generation"
    ).first()
    if video_stage:
        updated_input = copy.deepcopy(video_stage.input_data or {})
        # Update scene's urls field...
        ProjectStage.objects.filter(id=video_stage.id).update(input_data=updated_input)
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:283-363](), [backend/apps/content/processors/llm_stage.py:424-519](), [backend/apps/content/processors/image2video_stage.py:305-313]()

---

## Configuration Resolution

Stage processors dynamically resolve AI model providers and prompt templates using a three-tier configuration hierarchy.

### ModelProvider Resolution

```mermaid
graph TD
    Start["Processor needs<br/>ModelProvider"] --> CheckProjectConfig{"Project.model_config<br/>exists?"}
    
    CheckProjectConfig -->|Yes| GetStageProviders["Get stage-specific<br/>provider list"]
    GetStageProviders --> CheckProviders{"Providers<br/>list empty?"}
    CheckProviders -->|No| UseFirst["Use first provider<br/>(TODO: Load balancing)"]
    CheckProviders -->|Yes| FallbackTemplate
    
    CheckProjectConfig -->|No| FallbackTemplate["Check PromptTemplate<br/>.model_provider"]
    
    FallbackTemplate --> CheckTemplate{"Template has<br/>provider?"}
    CheckTemplate -->|Yes| UseTemplate["Use template's<br/>model_provider"]
    CheckTemplate -->|No| UseSystem["Query system default<br/>ModelProvider"]
    
    UseSystem --> CheckActive{"is_active=True<br/>exists?"}
    CheckActive -->|Yes| UseSystemProvider["Use default provider"]
    CheckActive -->|No| RaiseError["Raise exception:<br/>'No provider configured'"]
    
    UseFirst --> CreateClient["create_ai_client(provider)"]
    UseTemplate --> CreateClient
    UseSystemProvider --> CreateClient
```

**Configuration Mapping:**

| Stage Type | ProjectModelConfig Field | Provider Type |
|-----------|--------------------------|---------------|
| `rewrite` | `rewrite_providers` | `llm` |
| `storyboard` | `storyboard_providers` | `llm` |
| `camera_movement` | `camera_providers` | `llm` |
| `image_generation` | `image_providers` | `text2image` |
| `video_generation` | `video_providers` | `image2video` |

**Example: LLMStageProcessor Provider Resolution**

```python
# Source: backend/apps/content/processors/llm_stage.py:372-422
def _get_ai_client(self, project: Project):
    config = getattr(project, 'model_config', None)
    provider = None
    
    if config:
        provider_field_map = {
            'rewrite': 'rewrite_providers',
            'storyboard': 'storyboard_providers',
            'camera_movement': 'camera_providers',
        }
        field_name = provider_field_map.get(self.stage_type)
        if field_name:
            providers = list(getattr(config, field_name).all())
            if providers:
                provider = providers[0]  # TODO: Load balancing
    
    if not provider:
        template = self._get_prompt_template(project)
        if template and template.model_provider:
            provider = template.model_provider
    
    if not provider:
        provider = self._get_default_provider()
    
    return create_ai_client(provider)
```

**Sources:** [backend/apps/content/processors/llm_stage.py:372-422](), [backend/apps/content/processors/text2image_stage.py:365-387](), [backend/apps/content/processors/image2video_stage.py:374-397]()

### PromptTemplate Resolution

All processors follow this pattern for prompt template retrieval:

1. Check if `Project.prompt_template_set` is set
2. If not, get default `PromptTemplateSet` where `is_default=True`
3. Query `PromptTemplate.objects.filter(template_set=template_set, stage_type=self.stage_type, is_active=True)`
4. Use Jinja2 to render template with context variables

**Example: Prompt Building with Variable Hierarchy**

```python
# Source: backend/apps/content/processors/llm_stage.py:336-370
def _build_prompt(self, project: Project, input_data: Dict[str, Any]) -> str:
    template = self._get_prompt_template(project)
    
    # Get global variables
    global_vars = self._get_global_variables(project)
    
    # Prepare variables with priority: input_data > project > global_vars
    template_vars = {
        **global_vars,  # Lowest priority
        'project': {
            'name': project.name,
            'description': project.description,
            'original_topic': project.original_topic,
        },
        **input_data  # Highest priority
    }
    
    # Render Jinja2 template
    jinja_template = Template(template.template_content)
    rendered_prompt = jinja_template.render(**template_vars)
    
    return rendered_prompt
```

**Variable Priority:** `input_data` > `project` > `global_vars`

**Sources:** [backend/apps/content/processors/llm_stage.py:336-370](), [backend/apps/content/processors/text2image_stage.py:432-467](), [backend/apps/content/processors/image2video_stage.py:561-599]()

---

## Result Saving Patterns

Each processor implements stage-specific logic for persisting generation results:

### LLMStageProcessor Result Saving

Saves structured text output and propagates to downstream stages based on `stage_type`:

```python
# Source: backend/apps/content/processors/llm_stage.py:424-519
def _save_result(self, project, stage, generated_text, prompt_used, metadata):
    if self.stage_type == 'rewrite':
        output_data = {'raw_text': generated_text, 'human_text': ''}
        # Propagate to storyboard stage
        ProjectStage.objects.filter(
            project=project, stage_type="storyboard"
        ).update(input_data=output_data)
        return output_data
    
    elif self.stage_type == 'storyboard':
        # Parse JSON structure from text
        human_text = parse_storyboard_json(generated_text)
        output_data = {'human_text': human_text, 'raw_text': ''}
        # Propagate to image_generation, camera_movement, video_generation
        ProjectStage.objects.filter(
            project=project,
            stage_type__in=["image_generation", "camera_movement", "video_generation"]
        ).update(input_data=output_data, output_data=output_data)
        return output_data
    
    elif self.stage_type == 'camera_movement':
        # Update specific scene with camera movement parameters
        index = metadata["index"]
        scenes = stage.output_data.get("human_text", {}).get("scenes", [])
        for each in scenes:
            if each["scene_number"] == index:
                each["camera_movement"] = generated_text
        # Propagate to video_generation stage
        # ...
```

**Sources:** [backend/apps/content/processors/llm_stage.py:424-519]()

### Text2ImageStageProcessor Result Saving

Saves image URLs to scene data and propagates to `video_generation` stage:

```python
# Source: backend/apps/content/processors/text2image_stage.py:283-363
def _save_result(self, project, stage, storyboard, result):
    # result is List[Dict] with format: [{"url": "http://..."}]
    
    # Save to current stage
    scenes = copy.deepcopy(stage.output_data.get("human_text", {}).get("scenes", []))
    for each in scenes:
        if each["scene_number"] == storyboard["scene_number"]:
            each["urls"] = result
    
    # Save to video_generation stage (both input_data and output_data)
    video_stage = ProjectStage.objects.filter(
        project=project, stage_type="video_generation"
    ).first()
    if video_stage:
        updated_input = copy.deepcopy(video_stage.input_data or {})
        # Ensure structure exists
        if "human_text" not in updated_input:
            updated_input["human_text"] = {}
        if "scenes" not in updated_input["human_text"]:
            updated_input["human_text"]["scenes"] = []
        
        # Update scene's urls
        for scene in updated_input["human_text"]["scenes"]:
            if scene.get("scene_number") == storyboard["scene_number"]:
                scene["urls"] = result
                break
        
        ProjectStage.objects.filter(id=video_stage.id).update(
            input_data=updated_input, output_data=updated_output
        )
```

**Sources:** [backend/apps/content/processors/text2image_stage.py:283-363]()

### Image2VideoStageProcessor Result Saving

Updates scene data with video URLs directly in the stage's `output_data`:

```python
# Source: backend/apps/content/processors/image2video_stage.py:305-313
# Inside process_stream loop:
if video_urls:
    generated_videos.append({
        "scene_number": storyboard["scene_number"],
        "video_urls": video_urls
    })
    # Update storyboard data
    storyboard["video_urls"] = video_urls
    
    # Save to current stage
    scenes = stage.output_data.get("human_text", {}).get("scenes", [])
    for each in scenes:
        if each["scene_number"] == storyboard["scene_number"]:
            each["video_urls"] = video_urls
    
    output_data = {"human_text": {"scenes": scenes}}
    ProjectStage.objects.filter(id=stage.id).update(
        output_data=output_data,
        status="completed",
        completed_at=timezone.now()
    )
```

**Sources:** [backend/apps/content/processors/image2video_stage.py:297-313]()

---

## Batch Processing and Concurrency

### Text2ImageStageProcessor Batch Processing

Generates images sequentially for each scene:

```python
# Source: backend/apps/content/processors/text2image_stage.py:174-225
for index, storyboard in enumerate(storyboards, 1):
    yield {
        'type': 'progress',
        'current': index,
        'total': total,
        'message': f'正在生成第 {index}/{total} 张图片...',
        'storyboard': storyboard
    }
    
    result = self._generate_single_image(
        project=project,
        storyboard=storyboard,
        provider=provider
    )
    
    if result:
        generated_images.append(result)
        self._save_result(project, stage, storyboard, result)
        yield {'type': 'image_generated', 'storyboard_id': storyboard["scene_number"]}
```

**Configuration:**
- `max_concurrent = 3` (defined but not currently used)
- Sequential processing to avoid rate limits

**Sources:** [backend/apps/content/processors/text2image_stage.py:40-44, 174-225]()

### Image2VideoStageProcessor Batch Processing

Generates videos sequentially with streaming status updates:

```python
# Source: backend/apps/content/processors/image2video_stage.py:261-329
for index, storyboard in enumerate(storyboards, 1):
    yield {'type': 'progress', 'current': index, 'total': total}
    
    # Stream video generation events
    video_url = None
    for event in self._generate_single_video_stream(
        project=project,
        storyboard=storyboard,
        scene_number=storyboard["scene_number"],
        provider=provider
    ):
        yield event  # Forward all events
        
        if event["type"] == "video_generated":
            video_urls = event.get("video_urls", {}).get("data", [])
    
    if video_urls:
        generated_videos.append({
            "scene_number": storyboard["scene_number"],
            "video_urls": video_urls
        })
```

**Configuration:**
- `max_concurrent = 2` (defined but not currently used)
- `poll_interval = 10` seconds
- `max_wait_time = 600` seconds (10 minutes)

**Sources:** [backend/apps/content/processors/image2video_stage.py:45-51, 261-329]()

---

## Error Handling and Retry

All processors implement consistent error handling:

### Failure States

| Failure Type | Handling | Recovery |
|--------------|----------|----------|
| **Validation Failure** | Return `False` from `validate()`, prevent execution | Fix prerequisites (e.g., complete previous stage) |
| **Processing Error** | Call `on_failure()`, set `status='failed'`, store `error_message` | Use `retry_stage` API endpoint |
| **Partial Failure** | Continue processing remaining items, count failures | Status may be `'partially_completed'` |
| **Timeout** | Specific to `Image2VideoStageProcessor` with `max_wait_time` | Retry with adjusted parameters |

### Retry Logic

The `retry_stage` endpoint (see [Project API Endpoints](#4.1)) allows re-execution by:
1. Incrementing `ProjectStage.retry_count`
2. Resetting `status` to `'pending'`
3. Clearing `error_message`
4. Re-executing the processor's `process_stream()` method

**Example Error Handling:**

```python
# Source: backend/apps/content/processors/llm_stage.py:203-218
except Exception as e:
    logger.error(f"流式{self.stage_type}处理失败: {str(e)}", exc_info=True)
    
    if stage:
        try:
            stage.status = 'failed'
            stage.error_message = str(e)
            stage.save()
        except:
            pass
    
    yield {
        'type': 'error',
        'error': str(e)
    }
```

**Sources:** [backend/apps/content/processors/llm_stage.py:203-218, 220-235](), [backend/apps/content/processors/text2image_stage.py:247-262, 264-279](), [backend/apps/content/processors/image2video_stage.py:342-354, 356-370]()

---

## Integration Summary

### How Processors Fit in the System

```mermaid
graph TB
    subgraph "API Layer"
        API["ProjectViewSet<br/>execute_stage()"]
    end
    
    subgraph "Processor Layer"
        LLM["LLMStageProcessor<br/>(rewrite, storyboard, camera)"]
        T2I["Text2ImageStageProcessor<br/>(image_generation)"]
        I2V["Image2VideoStageProcessor<br/>(video_generation)"]
    end
    
    subgraph "Data Layer"
        PS["ProjectStage Model<br/>(input_data, output_data)"]
    end
    
    subgraph "Configuration Layer"
        PMC["ProjectModelConfig"]
        PTS["PromptTemplateSet"]
        PT["PromptTemplate"]
        MP["ModelProvider"]
        GV["GlobalVariable"]
    end
    
    subgraph "AI Layer"
        Factory["create_ai_client()"]
        LLMClient["LLMClient"]
        T2IClient["Text2ImageClient"]
        I2VClient["Image2VideoClient"]
    end
    
    API -->|"Instantiate & call"| LLM
    API -->|"Instantiate & call"| T2I
    API -->|"Instantiate & call"| I2V
    
    LLM --> PS
    T2I --> PS
    I2V --> PS
    
    LLM --> PMC
    LLM --> PTS
    LLM --> PT
    LLM --> GV
    
    T2I --> PMC
    T2I --> PT
    
    I2V --> PMC
    I2V --> PT
    
    PT --> MP
    
    LLM --> Factory
    T2I --> Factory
    I2V --> Factory
    
    Factory --> LLMClient
    Factory --> T2IClient
    Factory --> I2VClient
```

**Sources:** All processor files, see detailed citations throughout document

---

