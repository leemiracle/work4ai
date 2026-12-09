<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 7 Natural Language Processing · fetched 2026-11-28 -->

# Natural Language Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pre-commit-config_local.yaml](.pre-commit-config_local.yaml)
- [modelscope/pipelines/nlp/document_grounded_dialog_rerank_pipeline.py](modelscope/pipelines/nlp/document_grounded_dialog_rerank_pipeline.py)
- [modelscope/pipelines/nlp/fill_mask_pipeline.py](modelscope/pipelines/nlp/fill_mask_pipeline.py)
- [modelscope/pipelines/nlp/named_entity_recognition_pipeline.py](modelscope/pipelines/nlp/named_entity_recognition_pipeline.py)
- [modelscope/pipelines/nlp/siamese_uie_pipeline.py](modelscope/pipelines/nlp/siamese_uie_pipeline.py)
- [modelscope/pipelines/nlp/text_generation_pipeline.py](modelscope/pipelines/nlp/text_generation_pipeline.py)
- [modelscope/pipelines/nlp/word_segmentation_pipeline.py](modelscope/pipelines/nlp/word_segmentation_pipeline.py)
- [modelscope/pipelines/nlp/zero_shot_classification_pipeline.py](modelscope/pipelines/nlp/zero_shot_classification_pipeline.py)
- [modelscope/preprocessors/templates/__init__.py](modelscope/preprocessors/templates/__init__.py)
- [modelscope/preprocessors/templates/base.py](modelscope/preprocessors/templates/base.py)
- [modelscope/preprocessors/templates/loader.py](modelscope/preprocessors/templates/loader.py)
- [modelscope/preprocessors/templates/loss_scale.py](modelscope/preprocessors/templates/loss_scale.py)
- [modelscope/preprocessors/templates/template.py](modelscope/preprocessors/templates/template.py)
- [modelscope/preprocessors/templates/utils.py](modelscope/preprocessors/templates/utils.py)
- [tests/pipelines/test_fill_mask.py](tests/pipelines/test_fill_mask.py)
- [tests/tools/__init__.py](tests/tools/__init__.py)
- [tests/tools/test_to_ollama.py](tests/tools/test_to_ollama.py)

</details>



This document covers ModelScope's Natural Language Processing (NLP) capabilities, including text generation, language understanding tasks, and model integration. The NLP system provides unified pipeline interfaces for various language tasks while supporting diverse model architectures and prompt templates.

For computer vision tasks, see [Computer Vision](#6). For audio processing, see [Audio Processing](#8). For multi-modal capabilities, see [Multi-Modal Tasks](#9).

## NLP Pipeline Architecture

ModelScope's NLP system is built around a unified pipeline architecture that abstracts different language tasks while providing specialized implementations for specific model families and use cases.

```mermaid
graph TB
    subgraph "Pipeline Registration"
        Registry["PIPELINES Registry"]
        Tasks["Tasks Enum"]
        Metainfo["Pipelines Metainfo"]
    end
    
    subgraph "Core Pipeline Classes"
        BasePipeline["Pipeline Base Class"]
        TextGenPipeline["TextGenerationPipeline"]
        FillMaskPipeline["FillMaskPipeline"]
        ZeroShotPipeline["ZeroShotClassificationPipeline"]
        NERPipeline["NamedEntityRecognitionPipeline"]
        WordSegPipeline["WordSegmentationPipeline"]
        SiameseUiePipeline["SiameseUiePipeline"]
    end
    
    subgraph "Model-Specific Pipelines"
        ChatGLMPipeline["ChatGLM6bTextGenerationPipeline"]
        QwenChatPipeline["QWenChatPipeline"]
        QwenTextPipeline["QWenTextGenerationPipeline"]
        SeqGPTPipeline["SeqGPTPipeline"]
        Llama2Pipeline["Llama2TaskPipeline"]
        T5Pipeline["TextGenerationT5Pipeline"]
    end
    
    subgraph "Template System"
        TemplateLoader["TemplateLoader"]
        TemplateTypes["TemplateType"]
        BaseTemplate["Template"]
    end
    
    Registry --> BasePipeline
    Tasks --> Registry
    Metainfo --> Registry
    
    BasePipeline --> TextGenPipeline
    BasePipeline --> FillMaskPipeline
    BasePipeline --> ZeroShotPipeline
    BasePipeline --> NERPipeline
    BasePipeline --> WordSegPipeline
    BasePipeline --> SiameseUiePipeline
    
    TextGenPipeline --> ChatGLMPipeline
    TextGenPipeline --> QwenChatPipeline
    TextGenPipeline --> QwenTextPipeline
    TextGenPipeline --> SeqGPTPipeline
    TextGenPipeline --> Llama2Pipeline
    TextGenPipeline --> T5Pipeline
    
    TemplateLoader --> TemplateTypes
    TemplateTypes --> BaseTemplate
    BaseTemplate --> ChatGLMPipeline
    BaseTemplate --> QwenChatPipeline
```

**Sources:** [modelscope/pipelines/nlp/text_generation_pipeline.py:1-662](), [modelscope/pipelines/nlp/fill_mask_pipeline.py:1-113](), [modelscope/pipelines/nlp/zero_shot_classification_pipeline.py:1-136](), [modelscope/pipelines/nlp/named_entity_recognition_pipeline.py:1-73]()

## Text Generation Pipeline System

The text generation system forms the core of ModelScope's NLP capabilities, providing both base functionality and specialized implementations for different model families.

```mermaid
graph TB
    subgraph "Base Text Generation"
        TextGenerationPipeline["TextGenerationPipeline<br/>@PIPELINES.register_module<br/>Tasks.text_generation"]
        PipelineStreamingMixin["PipelineStreamingOutputMixin"]
        
        TextGenerationPipeline --> PipelineStreamingMixin
    end
    
    subgraph "T5 Family"
        T5Pipeline["TextGenerationT5Pipeline<br/>@Tasks.text2text_generation<br/>translation_en_to_de/ro/fr"]
    end
    
    subgraph "ChatGLM Family"
        ChatGLMv1["ChatGLM6bTextGenerationPipeline<br/>@Tasks.chat<br/>chatglm6b-text-generation"]
        ChatGLMv2["ChatGLM6bV2TextGenerationPipeline<br/>@Tasks.chat<br/>chatglm2_6b-text-generation"]
    end
    
    subgraph "Qwen Family"
        QwenChat["QWenChatPipeline<br/>@Tasks.chat<br/>qwen-chat"]
        QwenText["QWenTextGenerationPipeline<br/>@Tasks.text_generation<br/>qwen-text-generation"]
    end
    
    subgraph "Llama Family"
        Llama2Task["Llama2TaskPipeline<br/>@Tasks.text_generation<br/>llama2_text_generation_pipeline"]
        Llama2Chat["Llama2chatTaskPipeline<br/>@Tasks.chat<br/>llama2_text_generation_chat_pipeline"]
    end
    
    subgraph "Other Models"
        SeqGPT["SeqGPTPipeline<br/>@Tasks.text_generation<br/>seqgpt"]
    end
    
    TextGenerationPipeline --> T5Pipeline
    TextGenerationPipeline --> Llama2Task
    
    Pipeline --> ChatGLMv1
    Pipeline --> ChatGLMv2
    Pipeline --> QwenChat
    Pipeline --> QwenText
    Pipeline --> Llama2Chat
    Pipeline --> SeqGPT
```

**Sources:** [modelscope/pipelines/nlp/text_generation_pipeline.py:35-141](), [modelscope/pipelines/nlp/text_generation_pipeline.py:143-203](), [modelscope/pipelines/nlp/text_generation_pipeline.py:205-246](), [modelscope/pipelines/nlp/text_generation_pipeline.py:485-568]()

## Core Pipeline Components

### Base Text Generation Pipeline

The `TextGenerationPipeline` class provides the foundation for all text generation tasks:

| Component | Description | Location |
|-----------|-------------|----------|
| `__init__` | Initializes model, preprocessor, and postprocessor | [text_generation_pipeline.py:39-93]() |
| `forward` | Executes model generation with error handling | [text_generation_pipeline.py:97-109]() |
| `postprocess` | Decodes output tokens and formats results | [text_generation_pipeline.py:123-140]() |
| Decoder Methods | `decode`, `sentence_piece`, `roberta` | [text_generation_pipeline.py:111-121]() |

### Model-Specific Implementations

#### ChatGLM Integration
```mermaid
graph LR
    ChatGLMv1["ChatGLM6bTextGenerationPipeline"] --> ChatGLMModel["ChatGLMForConditionalGeneration"]
    ChatGLMv2["ChatGLM6bV2TextGenerationPipeline"] --> AutoModel["Model.from_pretrained"]
    
    ChatGLMv1 --> Quantization["model.quantize(quantization_bit)"]
    ChatGLMv2 --> Quantization
    
    ChatGLMModel --> ChatMethod["model.chat(inputs)"]
    AutoModel --> ChatMethodv2["model.chat(inputs, tokenizer)"]
```

#### Qwen Integration
```mermaid
graph LR
    QwenChat["QWenChatPipeline"] --> AutoCausalLM["AutoModelForCausalLM"]
    QwenText["QWenTextGenerationPipeline"] --> AutoCausalLM
    
    AutoCausalLM --> AutoTokenizer["AutoTokenizer"]
    AutoCausalLM --> GenerationConfig["GenerationConfig.from_pretrained"]
    
    QwenChat --> ChatInterface["model.chat(tokenizer, text, history)"]
    QwenText --> GenerateInterface["model.generate(**inputs)"]
```

**Sources:** [modelscope/pipelines/nlp/text_generation_pipeline.py:207-246](), [modelscope/pipelines/nlp/text_generation_pipeline.py:310-373](), [modelscope/pipelines/nlp/text_generation_pipeline.py:375-436]()

## Other NLP Tasks

### Fill Mask Pipeline

The `FillMaskPipeline` handles masked language modeling tasks with support for different mask tokens:

```mermaid
graph TB
    FillMaskPipeline["FillMaskPipeline<br/>@Tasks.fill_mask"]
    
    subgraph "Mask Token Support"
        BERTMask["[MASK] - BERT family"]
        XLMRMask["&lt;mask&gt; - XLM-R family"]
    end
    
    subgraph "Processing Flow"
        Forward["forward(inputs)<br/>model(**inputs)"]
        PostProcess["postprocess(inputs)<br/>argmax + decode"]
        MaskID["preprocessor.mask_id"]
    end
    
    FillMaskPipeline --> BERTMask
    FillMaskPipeline --> XLMRMask
    FillMaskPipeline --> Forward
    Forward --> PostProcess
    PostProcess --> MaskID
```

**Sources:** [modelscope/pipelines/nlp/fill_mask_pipeline.py:18-113]()

### Token Classification Tasks

Token classification provides the foundation for NER and word segmentation:

| Pipeline | Task | Registration | Postprocessing |
|----------|------|-------------|----------------|
| `NamedEntityRecognitionPipeline` | NER | `Tasks.named_entity_recognition` | Entity extraction with spans |
| `WordSegmentationPipeline` | Segmentation | `Tasks.word_segmentation` | Token boundary detection |
| `WordSegmentationThaiPipeline` | Thai segmentation | `word_segmentation_thai` | Thai-specific processing |

**Sources:** [modelscope/pipelines/nlp/named_entity_recognition_pipeline.py:15-73](), [modelscope/pipelines/nlp/word_segmentation_pipeline.py:23-118]()

## Template System

ModelScope's template system provides automatic model format detection and prompt formatting for different model families.

### Template Architecture

```mermaid
graph TB
    subgraph "Template Loading"
        TemplateLoader["TemplateLoader.to_ollama<br/>TemplateLoader.load_by_model_id"]
        TemplateInfo["TemplateInfo<br/>template_regex<br/>modelfile_prefix"]
        CasesFunction["cases() function<br/>regex generation"]
    end
    
    subgraph "Template Types"
        LlamaTemplates["llama, llama3, llama4"]
        DeepseekTemplates["deepseek, deepseek2, deepseek2_5"]
        QwenTemplates["qwen, qwen2.5, qwen3"]
        GemmaTemplates["gemma, gemma2, gemma3"]
        PhiTemplates["phi3, phi3.5, phi4"]
        MistralTemplates["mistral, mistral-nemo"]
    end
    
    subgraph "Template Processing"
        BaseTemplate["Template base class"]
        TemplateType["TemplateType enum"]
        GetTemplate["get_template() function"]
    end
    
    TemplateLoader --> TemplateInfo
    TemplateInfo --> CasesFunction
    
    TemplateLoader --> LlamaTemplates
    TemplateLoader --> DeepseekTemplates
    TemplateLoader --> QwenTemplates
    TemplateLoader --> GemmaTemplates
    TemplateLoader --> PhiTemplates
    TemplateLoader --> MistralTemplates
    
    GetTemplate --> BaseTemplate
    BaseTemplate --> TemplateType
```

### Template Detection Logic

The template system uses regex patterns to automatically detect appropriate templates:

| Model Family | Regex Pattern | Template Type | Example Models |
|--------------|---------------|---------------|----------------|
| Llama 3 | `.*llama3.*chat.*` | `TemplateType.llama3` | Meta-Llama-3-8B-Instruct |
| DeepSeek | `.*deepseek.*v2\.5.*` | `TemplateType.deepseek2_5` | DeepSeek-V2.5 |
| Qwen | `.*qwen2\.5.*chat.*` | `TemplateType.qwen` | Qwen2.5-7B-Instruct |
| Gemma | `.*gemma2.*instruct.*` | `TemplateType.gemma` | gemma-2-27b-it |
| Phi | `.*phi3.*chat.*` | `TemplateType.phi3` | Phi-3-128k-instruct |

**Sources:** [modelscope/preprocessors/templates/loader.py:55-120](), [modelscope/preprocessors/templates/loader.py:161-196](), [modelscope/preprocessors/templates/template.py:30-139]()

## Integration with Core Framework

### Pipeline Registration and Discovery

```mermaid
graph TB
    subgraph "Registration System"
        PipelineDecorator["@PIPELINES.register_module"]
        TasksEnum["Tasks.text_generation<br/>Tasks.chat<br/>Tasks.fill_mask"]
        ModuleName["module_name parameter"]
    end
    
    subgraph "Pipeline Factory"
        PipelineFunction["pipeline() function"]
        RegistryLookup["Registry lookup by task"]
        ModelLoading["Model.from_pretrained()"]
    end
    
    subgraph "Preprocessor Integration"
        PreprocessorFactory["Preprocessor.from_pretrained()"]
        TemplateSystem["Template system integration"]
        TokenizerLoading["AutoTokenizer loading"]
    end
    
    PipelineDecorator --> TasksEnum
    TasksEnum --> ModuleName
    
    PipelineFunction --> RegistryLookup
    RegistryLookup --> ModelLoading
    ModelLoading --> PreprocessorFactory
    
    PreprocessorFactory --> TemplateSystem
    TemplateSystem --> TokenizerLoading
```

### Model Hub Integration

The NLP pipelines integrate seamlessly with ModelScope Hub for model discovery and loading:

| Integration Point | Functionality | Implementation |
|------------------|---------------|----------------|
| Model Download | `snapshot_download()` | Automatic model fetching |
| Model Loading | `Model.from_pretrained()` | Unified model instantiation |
| Tokenizer Loading | `AutoTokenizer.from_pretrained()` | Automatic tokenizer selection |
| Template Detection | `TemplateLoader.load_by_model_id()` | Regex-based template matching |

**Sources:** [modelscope/pipelines/nlp/text_generation_pipeline.py:10-11](), [modelscope/pipelines/nlp/text_generation_pipeline.py:216-220](), [modelscope/preprocessors/templates/loader.py:21-41]()

---

