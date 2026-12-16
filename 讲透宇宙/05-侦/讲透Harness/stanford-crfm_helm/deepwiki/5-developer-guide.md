<!-- source: DeepWiki mcp.deepwiki.com · repo stanford-crfm/helm · page 5 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/estimate_cost_audio.py](scripts/estimate_cost_audio.py)
- [src/helm/benchmark/__init__.py](src/helm/benchmark/__init__.py)
- [src/helm/benchmark/model_metadata_registry.py](src/helm/benchmark/model_metadata_registry.py)
- [src/helm/benchmark/run_expander.py](src/helm/benchmark/run_expander.py)
- [src/helm/benchmark/run_spec_factory.py](src/helm/benchmark/run_spec_factory.py)
- [src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py](src/helm/benchmark/scenarios/anthropic_hh_rlhf_scenario.py)
- [src/helm/benchmark/scenarios/audio_language/covost2_scenario.py](src/helm/benchmark/scenarios/audio_language/covost2_scenario.py)
- [src/helm/benchmark/scenarios/koala_scenario.py](src/helm/benchmark/scenarios/koala_scenario.py)
- [src/helm/benchmark/scenarios/lm_entry_scenario.py](src/helm/benchmark/scenarios/lm_entry_scenario.py)
- [src/helm/benchmark/scenarios/open_assistant_scenario.py](src/helm/benchmark/scenarios/open_assistant_scenario.py)
- [src/helm/benchmark/scenarios/raft_scenario.py](src/helm/benchmark/scenarios/raft_scenario.py)
- [src/helm/benchmark/scenarios/verifiability_judgment_scenario.py](src/helm/benchmark/scenarios/verifiability_judgment_scenario.py)
- [src/helm/benchmark/scenarios/vicuna_scenario.py](src/helm/benchmark/scenarios/vicuna_scenario.py)
- [src/helm/clients/huggingface_client.py](src/helm/clients/huggingface_client.py)
- [src/helm/clients/huggingface_pipeline_client.py](src/helm/clients/huggingface_pipeline_client.py)
- [src/helm/clients/mistral_client.py](src/helm/clients/mistral_client.py)
- [src/helm/clients/openai_client.py](src/helm/clients/openai_client.py)
- [src/helm/clients/openai_responses_client.py](src/helm/clients/openai_responses_client.py)
- [src/helm/clients/test_huggingface_client.py](src/helm/clients/test_huggingface_client.py)
- [src/helm/clients/test_together_client.py](src/helm/clients/test_together_client.py)
- [src/helm/clients/together_client.py](src/helm/clients/together_client.py)
- [src/helm/clients/vertexai_client.py](src/helm/clients/vertexai_client.py)
- [src/helm/config/model_deployments.yaml](src/helm/config/model_deployments.yaml)
- [src/helm/config/model_metadata.yaml](src/helm/config/model_metadata.yaml)
- [src/helm/config/tokenizer_configs.yaml](src/helm/config/tokenizer_configs.yaml)
- [src/helm/tokenizers/auto_tokenizer.py](src/helm/tokenizers/auto_tokenizer.py)
- [src/helm/tokenizers/grok_tokenizer.py](src/helm/tokenizers/grok_tokenizer.py)
- [src/helm/tokenizers/huggingface_tokenizer.py](src/helm/tokenizers/huggingface_tokenizer.py)
- [src/helm/tokenizers/test_grok_tokenizer.py](src/helm/tokenizers/test_grok_tokenizer.py)
- [src/helm/tokenizers/test_huggingface_tokenizer.py](src/helm/tokenizers/test_huggingface_tokenizer.py)

</details>



This guide provides technical documentation for developers who want to extend, modify, or contribute to HELM. It covers the core architecture, extension points, and development workflows for adding new models, scenarios, and evaluation capabilities.

For information about using HELM as an end user, see [User Guide](#3). For details about specific benchmark categories, see [Benchmark Categories](#4).

## Core Architecture Overview

HELM's architecture is built around several key systems that developers can extend:

```mermaid
graph TB
    subgraph "Configuration Layer"
        ModelDeployments["model_deployments.yaml"]
        ModelMetadata["model_metadata.yaml"] 
        TokenizerConfigs["tokenizer_configs.yaml"]
    end
    
    subgraph "Registry Layer"
        ModelDeploymentRegistry["ModelDeploymentRegistry"]
        ModelMetadataRegistry["ModelMetadataRegistry"]
        TokenizerConfigRegistry["TokenizerConfigRegistry"]
    end
    
    subgraph "Execution Layer"
        RunSpecFactory["RunSpecFactory"]
        RunExpanders["RunExpander classes"]
        Runner["Runner"]
        ClientFactory["ClientFactory"]
    end
    
    subgraph "Model Integration"
        OpenAIClient["OpenAIClient"]
        TogetherClient["TogetherClient"] 
        AnthropicClient["AnthropicClient"]
        HuggingFaceClient["HuggingFaceClient"]
    end
    
    ModelDeployments --> ModelDeploymentRegistry
    ModelMetadata --> ModelMetadataRegistry
    TokenizerConfigs --> TokenizerConfigRegistry
    
    ModelDeploymentRegistry --> RunSpecFactory
    ModelMetadataRegistry --> RunSpecFactory
    RunSpecFactory --> RunExpanders
    RunExpanders --> Runner
    
    Runner --> ClientFactory
    ClientFactory --> OpenAIClient
    ClientFactory --> TogetherClient
    ClientFactory --> AnthropicClient
    ClientFactory --> HuggingFaceClient
```

**Model Integration Architecture**

Sources: [src/helm/config/model_deployments.yaml:1-30](), [src/helm/config/model_metadata.yaml:1-21](), [src/helm/benchmark/model_metadata_registry.py:150-180]()

## Model Integration System

The model integration system is the primary extension point for adding new models. It consists of three main components:

### Model Deployments

Model deployments define how to connect to and configure specific model instances. Each deployment specifies:

```mermaid
graph LR
    ModelDeployment["ModelDeployment"] --> ClientSpec["client_spec"]
    ModelDeployment --> TokenizerName["tokenizer_name"]
    ModelDeployment --> MaxSeqLength["max_sequence_length"]
    ModelDeployment --> WindowServiceSpec["window_service_spec"]
    
    ClientSpec --> ClassName["class_name"]
    ClientSpec --> Args["args"]
```

**Model Deployment Structure**

Key fields in `ModelDeployment`:
- `name`: Unique deployment identifier (e.g., `"anthropic/claude-3-5-sonnet-20241022"`)
- `model_name`: References entry in `model_metadata.yaml`
- `client_spec.class_name`: Points to client implementation (e.g., `"helm.clients.anthropic_client.AnthropicMessagesClient"`)
- `tokenizer_name`: References entry in `tokenizer_configs.yaml`
- `max_sequence_length`: Context window size

Sources: [src/helm/config/model_deployments.yaml:22-30](), [src/helm/config/model_deployments.yaml:672-678]()

### Model Metadata

The `ModelMetadata` class provides descriptive information about models:

| Field | Purpose | Example |
|-------|---------|---------|
| `name` | Model identifier | `"openai/gpt-4"` |
| `creator_organization_name` | Model creator | `"OpenAI"` |
| `display_name` | UI display name | `"GPT-4"` |
| `tags` | Model capabilities | `["TEXT_MODEL_TAG", "INSTRUCTION_FOLLOWING_MODEL_TAG"]` |
| `access` | Availability | `"limited"` |

Sources: [src/helm/benchmark/model_metadata_registry.py:88-143]()

### Client Architecture

HELM uses a client pattern to interface with different model providers:

```mermaid
graph TB
    CachingClient["CachingClient"] --> OpenAIClient["OpenAIClient"]
    CachingClient --> TogetherClient["TogetherClient"] 
    CachingClient --> AnthropicClient["AnthropicClient"]
    CachingClient --> VertexAIClient["VertexAIClient"]
    CachingClient --> HuggingFaceClient["HuggingFaceClient"]
    
    OpenAIClient --> _make_chat_request["_make_chat_request()"]
    OpenAIClient --> _get_model_for_request["_get_model_for_request()"]
    TogetherClient --> convert_to_raw_request["convert_to_raw_request()"]
    TogetherClient --> make_request["make_request()"]
    HuggingFaceClient --> HuggingFaceServer["HuggingFaceServer"]
    
    _make_chat_request --> RequestResult["RequestResult"]
    convert_to_raw_request --> RequestResult
    make_request --> RequestResult
```

**Client Class Hierarchy**

All clients inherit from `CachingClient` and implement the `make_request()` method that converts HELM `Request` objects to provider-specific API calls.

Sources: [src/helm/clients/openai_client.py:120-144](), [src/helm/clients/together_client.py:154-184](), [src/helm/clients/huggingface_client.py:56-104]()

## Run Specification System

The run specification system controls how evaluations are configured and executed:

```mermaid
graph LR
    ObjectSpec["ObjectSpec"] --> RunSpecFactory["construct_run_specs()"]
    RunSpecFactory --> RunSpec["RunSpec"]
    RunSpec --> RunExpanders["RunExpander.expand()"]
    RunExpanders --> FinalRunSpecs["Final RunSpec list"]
    
    subgraph "Available Expanders"
        ModelRunExpander["ModelRunExpander"]
        MaxTrainInstancesRunExpander["MaxTrainInstancesRunExpander"] 
        AnthropicClaude2RunExpander["AnthropicClaude2RunExpander"]
        FollowFormatInstructionsRunExpander["FollowFormatInstructionsRunExpander"]
    end
    
    RunExpanders --> ModelRunExpander
    RunExpanders --> MaxTrainInstancesRunExpander
    RunExpanders --> AnthropicClaude2RunExpander
    RunExpanders --> FollowFormatInstructionsRunExpander
```

**Run Specification Flow**

Sources: [src/helm/benchmark/run_spec_factory.py:49-76](), [src/helm/benchmark/run_expander.py:36-46]()

### Run Expanders

`RunExpander` classes modify `RunSpec` objects to handle model-specific requirements:

| Expander Class | Purpose | Target Models |
|---------------|---------|---------------|
| `ModelRunExpander` | Select which models to evaluate | All |
| `AnthropicClaude2RunExpander` | Add required prompt formatting | Claude 1/2 models |
| `AnthropicClaude3RunExpander` | Handle stop sequences | Claude 3 models |
| `FollowFormatInstructionsRunExpander` | Add format instructions | Instruction-following models |

Key methods:
- `expand(run_spec: RunSpec) -> List[RunSpec]`: Transform one RunSpec into multiple

Sources: [src/helm/benchmark/run_expander.py:299-334](), [src/helm/benchmark/run_expander.py:337-354](), [src/helm/benchmark/run_expander.py:520-575]()

## Extension Points

### Adding New Models

To add a new model, developers need to:

1. **Add Model Metadata** in `model_metadata.yaml`:
```yaml
- name: ai21/j2-large
  display_name: Jurassic-2 Large (7.5B)
  description: Jurassic-2 Large (7.5B parameters) ([docs](https://www.ai21.com/blog/introducing-j2))
  creator_organization_name: AI21 Labs
  access: limited
  num_parameters: 7500000000
  release_date: 2023-03-09
  tags: [TEXT_MODEL_TAG, FULL_FUNCTIONALITY_TEXT_MODEL_TAG, INSTRUCTION_FOLLOWING_MODEL_TAG]
```

2. **Add Model Deployment** in `model_deployments.yaml`:
```yaml
- name: ai21/j2-large
  model_name: ai21/j2-large
  tokenizer_name: ai21/j2-tokenizer
  max_sequence_length: 2047
  client_spec:
    class_name: "helm.clients.ai21_client.AI21Client"
```

3. **Add Tokenizer Configuration** in `tokenizer_configs.yaml`:
```yaml
- name: ai21/j2-tokenizer
  tokenizer_spec:
    class_name: "helm.tokenizers.ai21_tokenizer.AI21LocalTokenizer"
  end_of_text_token: "<|endoftext|>"
  prefix_token: "<|startoftext|>"
```

4. **Implement Client Class** (if needed):
```python
class ProviderClient(CachingClient):
    def make_request(self, request: Request) -> RequestResult:
        # Convert Request to provider API format
        # Make API call  
        # Convert response to RequestResult
```

Sources: [src/helm/config/model_metadata.yaml:70-77](), [src/helm/config/model_deployments.yaml:398-404](), [src/helm/config/tokenizer_configs.yaml:20-24]()

### Model-Specific Customizations

HELM automatically applies model-specific customizations based on model tags:

```mermaid
graph TB
    ModelMetadata["ModelMetadata.tags"] --> TagCheck{"Tag Check"}
    TagCheck -->|"ANTHROPIC_CLAUDE_2_MODEL_TAG"| AnthropicExpander["AnthropicClaude2RunExpander"]
    TagCheck -->|"ANTHROPIC_CLAUDE_3_MODEL_TAG"| Claude3Expander["AnthropicClaude3RunExpander"]  
    TagCheck -->|"NO_NEWLINES_TAG"| StopExpander["StopRunExpander('hash')"]
    TagCheck -->|"CHATML_MODEL_TAG"| ChatMLExpander["ChatMLRunExpander"]
    TagCheck -->|"BUGGY_TEMP_0_TAG"| TempExpander["IncreaseTemperatureRunExpander"]
```

**Automatic Model Customization Logic**

The customization logic in `construct_run_specs()` checks model tags and applies appropriate expanders:

- Models with `NO_NEWLINES_TAG` get `StopRunExpander("hash")`
- Models with `ANTHROPIC_CLAUDE_2_MODEL_TAG` get `AnthropicClaude2RunExpander`
- Models with `BUGGY_TEMP_0_TAG` and `temperature=0` get `IncreaseTemperatureRunExpander`

Sources: [src/helm/benchmark/run_spec_factory.py:115-175]()

### Creating Custom Run Expanders

To create a custom run expander:

```python
class CustomRunExpander(RunExpander):
    name = "custom_expander"
    
    def __init__(self, value):
        self.value = value
    
    def expand(self, run_spec: RunSpec) -> List[RunSpec]:
        # Example: modify adapter_spec based on self.value
        adapter_spec = replace(
            run_spec.adapter_spec,
            global_prefix=f"Custom prefix: {self.value}\n\n"
        )
        return [replace(
            run_spec,
            name=f"{run_spec.name},{self.name}={self.value}",
            adapter_spec=adapter_spec
        )]
```

Register the expander in `RUN_EXPANDERS` dictionary in `run_expander.py` to make it available in run entries. The `construct_run_specs()` function in `RunSpecFactory` automatically applies registered expanders.

Sources: [src/helm/benchmark/run_expander.py:36-46](), [src/helm/benchmark/run_spec_factory.py:62-75]()

## Client Development

### OpenAI-Compatible Clients

Many clients extend the OpenAI client pattern:

```mermaid
graph TB
    OpenAIClient["OpenAIClient"] --> StanfordHealthCareClient["StanfordHealthCareAzureOpenAIClient"]
    OpenAIClient --> OpenAIResponseClient["OpenAIResponseClient"]
    
    OpenAIClient --> _make_chat_raw_request["_make_chat_raw_request()"]
    OpenAIClient --> _make_chat_request["_make_chat_request()"]
    
    _make_chat_raw_request --> RawRequest["Raw API Request Dict"]
    _make_chat_request --> RequestResult["RequestResult"]
```

**OpenAI Client Pattern**

Key methods to override:
- `_get_model_for_request()`: Map HELM model names to API model names
- `_make_chat_raw_request()`: Build provider-specific request format  
- `_get_cache_key()`: Customize caching behavior
- `make_request()`: Main entry point for processing requests

Example from `OpenAIClient`:
```python
def _get_model_for_request(self, request: Request) -> str:
    return self.openai_model_name or request.model_engine
```

Sources: [src/helm/clients/openai_client.py:146-147](), [src/helm/clients/openai_client.py:194-339]()

### Handling Special Model Requirements

Different model types require specific handling:

| Model Type | Special Handling | Implementation |
|------------|------------------|----------------|
| O-series reasoning models | Remove unsupported parameters | `OpenAIClientUtils.is_reasoning_model()` |
| Vision-language models | Convert images to base64 | Multimodal prompt processing |
| Audio models | Add modalities parameter | Audio-specific request formatting |

The `OpenAIClient` includes extensive logic for handling these variations:

```python
if OpenAIClientUtils.is_reasoning_model(model_engine):
    # Remove unsupported parameters for o-series models
    raw_request.pop("temperature", None)
    raw_request.pop("top_p", None)
    raw_request.pop("frequency_penalty", None)
    raw_request.pop("presence_penalty", None)
    
if model_engine.startswith("gpt-4o-audio-preview"):
    raw_request["modalities"] = ["text"]
```

The `OpenAIClientUtils.is_reasoning_model()` method uses regex to identify reasoning models:
```python
def is_reasoning_model(cls, model_engine: str) -> bool:
    return bool(re.match(r"^o\d+", model_engine)) or bool(re.match(r"^gpt-5", model_engine))
```

Sources: [src/helm/clients/openai_client.py:298-337](), [src/helm/clients/openai_client.py:34-36]()

## Development Workflow

### Testing New Models

1. **Add configuration entries** in the three YAML files
2. **Test model deployment** with a simple request:
```bash
helm-run --run-entries run_entries.conf --models your-model --scenarios simple_scenarios_v1 --max-eval-instances 5
```

3. **Verify client implementation** handles edge cases:
   - Long prompts  
   - Multiple completions
   - Error conditions
   - Multimodal prompts (if applicable)

4. **Add model-specific tests** following patterns in existing test files:
```python
def test_gpt2(self):
    tokenizer = HuggingFaceTokenizer(
        BlackHoleCacheConfig(), "huggingface/gpt2", 
        pretrained_model_name_or_path="openai-community/gpt2"
    )
    client = HuggingFaceClient(
        cache_config=BlackHoleCacheConfig(),
        tokenizer=tokenizer,
        pretrained_model_name_or_path="openai-community/gpt2",
    )
```

Sources: [src/helm/clients/test_huggingface_client.py:10-30](), [src/helm/clients/test_together_client.py:1-25]()

### Configuration Management

HELM supports private configuration files for proprietary models:

```
prod_env/
├── model_deployments.yaml    # Private deployments
├── model_metadata.yaml       # Private metadata  
├── tokenizer_configs.yaml    # Private tokenizers
```

These files follow the same format as the public configurations but are not committed to the repository.

Sources: [src/helm/config/model_deployments.yaml:4-9]()

The developer guide provides the technical foundation for extending HELM's model support, evaluation capabilities, and integration with new providers. The modular architecture makes it straightforward to add new models while leveraging existing evaluation infrastructure.

---

