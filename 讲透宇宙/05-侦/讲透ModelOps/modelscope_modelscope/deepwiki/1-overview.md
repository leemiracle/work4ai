<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/apps/llm_riddles/test_validate_fn.py](examples/apps/llm_riddles/test_validate_fn.py)
- [examples/pytorch/llm/utils/utils.py](examples/pytorch/llm/utils/utils.py)
- [examples/pytorch/llm_agent/_common.py](examples/pytorch/llm_agent/_common.py)
- [modelscope/metrics/ciderD/ciderD_scorer.py](modelscope/metrics/ciderD/ciderD_scorer.py)
- [modelscope/metrics/image_colorization_metric.py](modelscope/metrics/image_colorization_metric.py)
- [modelscope/pipelines/audio/inverse_text_processing_pipeline.py](modelscope/pipelines/audio/inverse_text_processing_pipeline.py)
- [modelscope/pipelines/multi_modal/disco_guided_diffusion_pipeline/utils.py](modelscope/pipelines/multi_modal/disco_guided_diffusion_pipeline/utils.py)
- [modelscope/pipelines/multi_modal/gridvlp_pipeline.py](modelscope/pipelines/multi_modal/gridvlp_pipeline.py)
- [modelscope/pipelines/nlp/canmt_translation_pipeline.py](modelscope/pipelines/nlp/canmt_translation_pipeline.py)

</details>



ModelScope is a Model-as-a-Service (MaaS) platform that brings together advanced machine learning models from the AI community and streamlines the process of leveraging AI models in real-world applications. The platform provides unified interfaces for model inference, training, and evaluation across Computer Vision, Natural Language Processing, Audio, and Multi-modal domains.

The core ModelScope library offers:
1. **Unified Pipeline Interface**: The `pipeline()` function provides single-entry access to 200+ AI tasks across multiple modalities
2. **Registry-Driven Architecture**: Dynamic component discovery through AST scanning and decorator-based registration enables extensible plugin systems  
3. **Hub-Centric Model Management**: Transparent integration between ModelScope Hub and Hugging Face Hub with intelligent caching
4. **Training-Inference Continuum**: Seamless integration between training (`EpochBasedTrainer`) and inference (`Pipeline`) systems
5. **Enterprise-Ready Infrastructure**: Docker containers, distributed training, and production deployment capabilities

With over 700+ publicly available models, ModelScope democratizes access to state-of-the-art AI while maintaining the flexibility to support diverse workloads and deployment scenarios.

Sources: [README.md:37-45](), [README.md:46-48]()

## Overall ModelScope Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        API["pipeline() Function<br/>- Unified task interface<br/>- Dynamic model loading<br/>- Task-based routing"]
        CLI["Command Line Interface<br/>- Model download/upload<br/>- Cache management<br/>- Training orchestration"]
    end
    
    subgraph "Core Framework Layer"
        Registry["Component Registry System<br/>- PIPELINES registry<br/>- MODELS registry<br/>- PREPROCESSORS registry<br/>- Dynamic discovery"]
        
        Pipeline["Pipeline Execution<br/>- preprocess → forward → postprocess<br/>- Multi-modal support<br/>- Streaming output"]
        
        Trainer["Training System<br/>- EpochBasedTrainer<br/>- Hook-based architecture<br/>- Distributed training"]
    end
    
    subgraph "Integration Layer"
        HFPatch["Hugging Face Integration<br/>- Transparent patching<br/>- Model compatibility<br/>- Unified loading"]
        
        DataMgmt["Data Management<br/>- MsDataset<br/>- Multi-source loading<br/>- Caching strategy"]
    end
    
    subgraph "Infrastructure Layer"
        Hub["ModelScope Hub<br/>- Model repository<br/>- Version control<br/>- Authentication"]
        
        Docker["Container Infrastructure<br/>- Multi-environment builds<br/>- GPU resource management<br/>- CI/CD integration"]
        
        Cache["Local Cache<br/>- Model caching<br/>- Data caching<br/>- Dependency management"]
    end
    
    API --> Registry
    API --> Pipeline
    CLI --> Hub
    CLI --> Cache
    
    Registry --> Pipeline
    Registry --> Trainer
    
    Pipeline --> HFPatch
    Pipeline --> DataMgmt
    Trainer --> DataMgmt
    
    HFPatch --> Hub
    DataMgmt --> Hub
    DataMgmt --> Cache
    
    Hub --> Docker
```

ModelScope implements a layered architecture with clear separation of concerns:

**User Interface Layer**: The `pipeline()` function serves as the primary API entry point, supporting 200+ tasks across modalities. The CLI provides additional model management capabilities.

**Core Framework Layer**: The `PIPELINES`, `MODELS`, and `PREPROCESSORS` registries enable dynamic component discovery. The `EpochBasedTrainer` class manages training workflows with a hook-based architecture.

**Integration Layer**: Transparent Hugging Face integration through patching mechanisms and unified data access via `MsDataset` class.

**Infrastructure Layer**: ModelScope Hub handles model storage and versioning, while local caching optimizes performance. Docker containers provide reproducible deployment environments.

Sources: [modelscope/pipelines/builder.py:25-55](), [modelscope/utils/registry.py:14-54](), [modelscope/trainers/builder.py](), [modelscope/msdatasets]()

## Core Pipeline and Task Execution System

```mermaid
graph TD
    subgraph "Task Definition Layer"
        Tasks["Tasks Enumeration<br/>- image_classification<br/>- text_generation<br/>- speaker_verification<br/>- chat<br/>- 200+ defined tasks"]
        
        Fields["Field Organization<br/>- Fields.cv<br/>- Fields.nlp<br/>- Fields.audio<br/>- Fields.multi_modal"]
    end
    
    subgraph "Registry and Discovery"
        MetaInfo["Model Metadata<br/>- DEFAULT_MODEL_FOR_PIPELINE<br/>- Task-to-model mapping<br/>- Configuration templates"]
        
        AST["AST Scanning<br/>- Dynamic module discovery<br/>- Decorator extraction<br/>- Plugin management"]
        
        Builder["Pipeline Builder<br/>- Factory pattern<br/>- Dynamic instantiation<br/>- Configuration merging"]
    end
    
    subgraph "Execution Components"
        PipelineImpl["Pipeline Implementations<br/>- TextGenerationPipeline<br/>- ImageMattingPipeline<br/>- SpeakerVerificationPipeline<br/>- 100+ specialized pipelines"]
        
        Models["Model Loading<br/>- Model.from_pretrained()<br/>- Hub integration<br/>- Local/remote resolution"]
        
        Preprocessors["Data Preprocessing<br/>- TokenClassificationPreprocessor<br/>- AudioPreprocessor<br/>- Multi-modal handling"]
    end
    
    Tasks --> MetaInfo
    Fields --> AST
    MetaInfo --> Builder
    AST --> Builder
    
    Builder --> PipelineImpl
    Builder --> Models
    Builder --> Preprocessors
    
    PipelineImpl --> Models
    PipelineImpl --> Preprocessors
```

The pipeline system implements a three-stage execution pattern:

**Task Definition**: The `Tasks` enumeration in `modelscope.utils.constant` defines 200+ supported tasks organized by `Fields` (cv, nlp, audio, multi_modal). 

**Registry and Discovery**: `DEFAULT_MODEL_FOR_PIPELINE` mappings enable automatic model selection. AST scanning discovers pipeline implementations decorated with `@PIPELINES.register_module()`.

**Execution**: Specialized pipeline classes like `TextGenerationPipeline` and `ImageMattingPipeline` handle task-specific processing. The `Model.from_pretrained()` method provides unified model loading, while preprocessors handle data transformation.

Key pipeline implementations include:
- **TextGenerationPipeline**: LLM text generation with template support
- **ImageMattingPipeline**: Portrait background removal
- **SpeakerVerificationPipeline**: Audio speaker identification
- **LlmPipeline**: Chat interfaces with streaming support

Sources: [modelscope/utils/constant.py:19-191](), [modelscope/pipelines/builder.py:72-120](), [modelscope/pipelines/nlp/text_generation_pipeline.py](), [modelscope/pipelines/cv/image_matting_pipeline.py]()

## Input and Output Handling

ModelScope defines standardized input and output interfaces for different types of tasks, making it easy to use and connect different models and pipelines.

**Input Types**:
```mermaid
graph TD
    subgraph "Input Types"
        Image["Image\n(file path, URL, numpy array, PIL Image)"]
        Text["Text\n(string)"]
        Audio["Audio\n(file path, URL, numpy array)"]
        Video["Video\n(file path, URL, numpy array, cv2.VideoCapture)"]
        Box["Box\n(list or numpy array with coordinates)"]
        Dict["Dict\n(task-specific parameters)"]
        List["List\n(complex inputs)"]
    end
    
    pipeline[/"pipeline() function"/] -->|accepts| Image
    pipeline -->|accepts| Text
    pipeline -->|accepts| Audio
    pipeline -->|accepts| Video
    pipeline -->|accepts| Box
    pipeline -->|accepts| Dict
    pipeline -->|accepts| List
```

**Output Keys**:
```mermaid
graph TD
    subgraph "Common Output Keys"
        Images["output_img, output_imgs\n(processed images)"]
        Scores["scores, score\n(prediction scores)"]
        Labels["labels, label\n(prediction labels)"]
        Boxes["boxes\n(bounding boxes)"]
        Text["text, caption\n(generated text)"]
        Embeddings["img_embedding, text_embedding\n(feature vectors)"]
        Masks["masks\n(segmentation masks)"]
        Others["Other task-specific outputs"]
    end
    
    pipeline[/"pipeline() function"/] -->|returns dict with| Images
    pipeline -->|returns dict with| Scores
    pipeline -->|returns dict with| Labels
    pipeline -->|returns dict with| Boxes
    pipeline -->|returns dict with| Text
    pipeline -->|returns dict with| Embeddings
    pipeline -->|returns dict with| Masks
    pipeline -->|returns dict with| Others
```

The system defines clear input types for different kinds of data and standardized output keys for pipeline results. This makes it easy to chain different pipelines and build more complex applications.

Sources: [modelscope/pipeline_inputs.py:15-36](), [modelscope/outputs/outputs.py:12-140]()

## Key Capabilities Across Domains

ModelScope supports 200+ AI tasks across five major domains with representative model examples:

| Domain | Capabilities | Example Models | Pipeline Classes |
|--------|-------------|----------------|------------------|
| **Computer Vision** | Image classification, object detection, segmentation, image generation, face detection, OCR | `cv_resnet_image-classification`, `cv_ddsar_face-detection`, `cv_unet_image-matting` | `ImageClassificationPipeline`, `ImageMattingPipeline`, `ObjectDetectionPipeline` |
| **Natural Language Processing** | Text generation, classification, translation, summarization, question answering | `nlp_gpt3_text-generation`, `nlp_structbert_word-segmentation`, `qwen/Qwen1.5-110B-Chat` | `TextGenerationPipeline`, `LlmPipeline`, `TokenClassificationPipeline` |
| **Audio Processing** | Speech recognition, synthesis, enhancement, speaker verification, voice conversion | `speech_paraformer-large_asr`, `speech_sambert-hifigan_tts`, `speech_campplus_sv` | `AutomaticSpeechRecognitionPipeline`, `TextToSpeechPipeline`, `SpeakerVerificationPipeline` |
| **Multi-Modal** | Vision-language understanding, text-to-image generation, video generation, cross-modal retrieval | `Qwen-VL-Chat`, `OpenSoraPlan`, `I2VGen-XL` | `MultiModalPipeline`, `TextToImageGenerationPipeline`, `VideoGenerationPipeline` |
| **Science** | Protein structure prediction, molecular modeling, scientific computation | `uni-fold-monomer`, `uni-fold-multimer` | Scientific computation pipelines |

**Unified Task Interface**: All tasks use the same `pipeline(task_name, model_id)` interface regardless of domain. Task definitions in `Tasks` enum provide standardized naming.

**Cross-Modal Support**: Multi-modal models like `Qwen-VL-Chat` and `OpenSoraPlan` demonstrate the platform's capability to handle complex cross-domain tasks seamlessly.

Sources: [modelscope/utils/constant.py:19-191](), [README.md:59-127](), [modelscope/pipelines/cv/__init__.py](), [modelscope/pipelines/nlp/__init__.py]()

## Registry System

```mermaid
graph TD
    subgraph "Registry System"
        Registry["Registry Class"]
        MODELS["MODELS Registry"]
        PIPELINES["PIPELINES Registry"]
        PREPROCESSORS["PREPROCESSORS Registry"]
        TRAINERS["TRAINERS Registry"]
        
        Registry -->|instantiates| MODELS
        Registry -->|instantiates| PIPELINES
        Registry -->|instantiates| PREPROCESSORS
        Registry -->|instantiates| TRAINERS
    end
    
    subgraph "Registration Methods"
        register_module["@REGISTRY.register_module()\ndecorator"]
        build_from_cfg["build_from_cfg()\nfunction"]
        build_model["build_model()"]
        build_pipeline["build_pipeline()"]
        
        register_module -->|registers to| Registry
        build_from_cfg -->|builds from| Registry
        build_model -->|uses| build_from_cfg
        build_pipeline -->|uses| build_from_cfg
    end
    
    Developer[/"Model Developer"/] -->|adds decorator to class| register_module
    User[/"End User"/] -->|calls| build_model
    User -->|calls| build_pipeline
```

The Registry System is a fundamental component of ModelScope that enables dynamic discovery and instantiation of components. It provides a way to register classes and functions to a central registry, which can then be used to create instances based on configuration dictionaries.

Key features of the Registry System:
- **Registration**: Classes and functions are registered with a specific registry using decorators
- **Grouping**: Registered components can be grouped by task type or domain
- **Discovery**: Components can be discovered and instantiated dynamically
- **Configuration-based creation**: Components can be created from configuration dictionaries

The main registries in ModelScope are:
- **MODELS**: For model implementations
- **PIPELINES**: For pipeline implementations
- **PREPROCESSORS**: For data preprocessing components
- **TRAINERS**: For training implementations

This system enables a flexible and extensible architecture where new components can be added without modifying the core code.

Sources: [modelscope/utils/registry.py:14-100](), [modelscope/models/builder.py:12-14](), [modelscope/pipelines/builder.py:21-22]()

## Hub and Data Flow Architecture

```mermaid
graph LR
    subgraph "Data Sources"
        MSHub["ModelScope Hub<br/>- Model repository<br/>- Dataset storage<br/>- Version control"]
        
        HFHub["Hugging Face Hub<br/>- Patched integration<br/>- Transparent access<br/>- Model compatibility"]
        
        Local["Local Storage<br/>- File system<br/>- Directory structure<br/>- User data"]
    end
    
    subgraph "Access Layer"
        HubAPI["Hub API<br/>- Authentication<br/>- Model operations<br/>- File management"]
        
        Download["Download System<br/>- snapshot_download<br/>- model_file_download<br/>- Resumable transfers"]
        
        MsDataset["MsDataset<br/>- Unified data interface<br/>- Multi-source support<br/>- Streaming capability"]
    end
    
    subgraph "Caching and Management"
        CacheSystem["Cache Management<br/>- Local model cache<br/>- File deduplication<br/>- Cache invalidation"]
        
        GitOps["Git Operations<br/>- Repository management<br/>- Version tracking<br/>- LFS support"]
    end
    
    subgraph "Pipeline Integration"
        DataLoader["Data Loading<br/>- Batch processing<br/>- Format conversion<br/>- Preprocessing pipeline"]
        
        ModelLoader["Model Loading<br/>- Cache-first strategy<br/>- Automatic downloads<br/>- Configuration merging"]
    end
    
    MSHub --> HubAPI
    HFHub --> HubAPI
    Local --> MsDataset
    
    HubAPI --> Download
    HubAPI --> GitOps
    Download --> CacheSystem
    
    MsDataset --> DataLoader
    CacheSystem --> ModelLoader
    
    DataLoader --> ModelLoader
```

ModelScope implements a hub-centric architecture with transparent multi-source support:

**Data Sources**: Primary integration with ModelScope Hub, plus transparent Hugging Face Hub compatibility through patching. Local storage provides direct file system access.

**Access Layer**: The `HubAPI` class handles authentication and operations. `snapshot_download()` and `model_file_download()` functions manage resumable transfers. `MsDataset` provides unified dataset access.

**Caching**: Local cache at `~/.cache/modelscope/hub` optimizes repeated access. Git operations support repository management and LFS for large files.

**Integration**: Cache-first model loading strategy minimizes downloads. Automatic configuration merging enables seamless model instantiation.

Key functions:
- `snapshot_download()`: Downloads complete model snapshots
- `model_file_download()`: Downloads individual model files  
- `MsDataset.load()`: Unified dataset loading interface
- `Model.from_pretrained()`: Model instantiation with caching

Sources: [modelscope/hub/snapshot_download.py](), [modelscope/hub/api.py](), [modelscope/msdatasets/__init__.py](), [modelscope/models/base.py]()

## Model System

```mermaid
flowchart TD
    subgraph "Model Base Classes"
        Model["Model (Base Class)"]
        TorchModel["TorchModel\n(PyTorch Implementation)"]
        TFModel["TFModel\n(TensorFlow Implementation)"]
        
        Model --- TorchModel
        Model --- TFModel
    end
    
    subgraph "Domain-Specific Models"
        CVModels["Computer Vision Models"]
        NLPModels["NLP Models"]
        AudioModels["Audio Models"]
        MultiModalModels["Multi-Modal Models"]
        
        TorchModel --- CVModels
        TorchModel --- NLPModels
        TorchModel --- AudioModels
        TorchModel --- MultiModalModels
        TFModel -.-> AudioModels
    end
    
    subgraph "Model Registry"
        MODELS["MODELS Registry"]
        build_model["build_model() function"]
        
        MODELS -->|accessed by| build_model
    end
    
    ModelDeveloper[/"Model Developer"/] -->|registers| MODELS
    User[/"User"/] -->|calls| build_model
    build_model -->|instantiates| Model
```

The Model System in ModelScope provides a structured way to implement, register, and instantiate AI models. It includes base classes for different frameworks and a registry for model discovery.

Key components:
- **Base Model classes**: Abstract classes defining the model interface
  - **Model**: The root base class
  - **TorchModel**: Base class for PyTorch models
  - **TFModel**: Base class for TensorFlow models
  
- **Domain-specific models**: Models implemented for specific tasks
  - Computer Vision models: Image classification, object detection, etc.
  - NLP models: Text generation, classification, etc.
  - Audio models: Speech recognition, synthesis, etc.
  - Multi-Modal models: Text-to-image, VQA, etc.

- **Model instantiation**: Models are instantiated using the `build_model()` function, which uses the model registry to find the appropriate implementation

ModelScope supports a wide range of models across different domains, as defined in the `Models` class in `metainfo.py`.

Sources: [modelscope/metainfo.py:5-142](), [modelscope/metainfo.py:143-262](), [modelscope/models/cv/__init__.py:1-37](), [modelscope/models/nlp/__init__.py:1-195]()

## Training and Inference Integration

```mermaid
graph TB
    subgraph "Training Infrastructure"
        Trainer["EpochBasedTrainer<br/>- Hook-based architecture<br/>- Distributed support<br/>- Configuration-driven"]
        
        Hooks["Training Hooks<br/>- CheckpointHook<br/>- EvaluationHook<br/>- LoggerHook<br/>- Custom extensions"]
        
        DistTrain["Distributed Training<br/>- Multi-GPU support<br/>- Gradient synchronization<br/>- Resource management"]
    end
    
    subgraph "Model Lifecycle"
        ModelDef["Model Definition<br/>- TorchModel base class<br/>- Task-specific models<br/>- Multi-modal architectures"]
        
        Checkpoint["Checkpointing<br/>- State preservation<br/>- Resume capability<br/>- Model versioning"]
        
        Export["Model Export<br/>- Hub upload<br/>- Format conversion<br/>- Deployment preparation"]
    end
    
    subgraph "Inference System"
        PipelineInf["Pipeline Inference<br/>- Real-time processing<br/>- Batch inference<br/>- Streaming support"]
        
        Optimization["Runtime Optimization<br/>- Model compilation<br/>- Device placement<br/>- Memory management"]
    end
    
    subgraph "Specialized Training"
        CustomDiff["Custom Diffusion<br/>- LoRA training<br/>- DreamBooth<br/>- Fine-tuning strategies"]
        
        MultiModal["Multi-Modal Training<br/>- OFA models<br/>- MPlug architecture<br/>- Cross-modal learning"]
    end
    
    Trainer --> Hooks
    Trainer --> DistTrain
    Trainer --> ModelDef
    
    ModelDef --> Checkpoint
    Checkpoint --> Export
    Export --> PipelineInf
    
    PipelineInf --> Optimization
    
    Trainer --> CustomDiff
    Trainer --> MultiModal
    
    CustomDiff --> ModelDef
    MultiModal --> ModelDef
```

ModelScope provides seamless integration between training and inference systems:

**Training Infrastructure**: `EpochBasedTrainer` supports distributed training with a hook-based architecture. Key hooks include `CheckpointHook`, `EvaluationHook`, and `LoggerHook` for training lifecycle management.

**Model Lifecycle**: Models inherit from `TorchModel` base class. `CheckpointHook` handles state preservation and resume capabilities. Models can be exported to ModelScope Hub for deployment.

**Inference System**: Trained models integrate directly with the pipeline system for real-time processing, batch inference, and streaming support.

**Specialized Training**: Support for advanced training techniques like Custom Diffusion with LoRA, DreamBooth fine-tuning, and multi-modal architectures (OFA, MPlug).

Key training classes:
- `EpochBasedTrainer`: Core training implementation
- `CheckpointHook`: Model state management  
- `EvaluationHook`: Validation during training
- `LoggerHook`: Training metrics and visualization
- Custom trainers for specific domains (LLM, diffusion, multi-modal)

Sources: [modelscope/trainers/trainer.py](), [modelscope/trainers/hooks/](), [modelscope/trainers/cv/diffusion_trainer.py](), [examples/pytorch/llm_agent/_common.py:28-35]()

## Example Usage

Below are examples of how to use ModelScope for common tasks:

### Cross-Domain Pipeline Usage

```python
from modelscope.pipelines import pipeline

# Computer Vision: Portrait matting with automatic background removal
portrait_matting = pipeline('portrait-matting')
result = portrait_matting('https://modelscope.oss-cn-beijing.aliyuncs.com/test/images/image_matting.png')
# Returns: {'output_img': <processed_image_array>}

# Natural Language Processing: Chinese word segmentation  
word_segmentation = pipeline('word-segmentation', 
                           model='damo/nlp_structbert_word-segmentation_chinese-base')
result = word_segmentation('今天天气不错，适合出去游玩')
# Returns: {'output': '今天 天气 不错 ， 适合 出去 游玩'}

# Multi-Modal: Visual question answering
vqa_pipeline = pipeline('visual-question-answering', 
                       model='damo/multi-modal_convnext-roberta-base_vqa')
result = vqa_pipeline({'image': 'image.jpg', 'question': 'What is in this image?'})
# Returns: {'text': 'answer to the question'}
```

### Training with EpochBasedTrainer

```python
from modelscope.metainfo import Trainers
from modelscope.msdatasets import MsDataset  
from modelscope.trainers import build_trainer

# Load datasets using MsDataset
train_dataset = MsDataset.load('chinese-poetry-collection', split='train')
train_dataset = train_dataset.remap_columns({'text1': 'src_txt'})
eval_dataset = MsDataset.load('chinese-poetry-collection', split='test')
eval_dataset = eval_dataset.remap_columns({'text1': 'src_txt'})

# Build trainer using registry system
trainer = build_trainer(
    name=Trainers.gpt3_trainer,
    default_args={
        'model': 'damo/nlp_gpt3_text-generation_1.3B',
        'train_dataset': train_dataset,
        'eval_dataset': eval_dataset, 
        'max_epochs': 10,
        'work_dir': './gpt3_poetry'
    })

# Start training with hook system
trainer.train()
```

These examples showcase ModelScope's unified interface across domains and the seamless integration between the pipeline system and training infrastructure.

Sources: [README.md:137-155](), [README.md:166-185](), [examples/pytorch/llm_agent/_common.py:167-183]()

## Conclusion

ModelScope provides a unified framework for working with AI models across multiple domains. Its key features include:

1. A unified API through the `pipeline` interface for simple model inference
2. Support for multiple domains including Computer Vision, NLP, Audio, and Multi-Modal tasks
3. Integration with ModelScope Hub for easy access to pre-trained models
4. A comprehensive training system for fine-tuning models
5. A flexible registry system for model and component discovery

This overview has covered the core components and architecture of ModelScope. For more detailed information on specific components, please refer to the other pages in this wiki.

Sources: [README.md:189-197]()

---

