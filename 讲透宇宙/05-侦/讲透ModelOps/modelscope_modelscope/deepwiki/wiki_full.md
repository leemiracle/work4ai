# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [docker/Dockerfile.extra_install](docker/Dockerfile.extra_install)
- [docker/Dockerfile.ubuntu](docker/Dockerfile.ubuntu)
- [docker/Dockerfile.ubuntu_base](docker/Dockerfile.ubuntu_base)
- [docker/build_image.py](docker/build_image.py)
- [docker/install.sh](docker/install.sh)
- [docker/install_cpu.sh](docker/install_cpu.sh)
- [docker/rcfiles/ubuntu2204.aliyun](docker/rcfiles/ubuntu2204.aliyun)
- [docker/scripts/install_apex.sh](docker/scripts/install_apex.sh)
- [docker/scripts/install_colmap.sh](docker/scripts/install_colmap.sh)
- [docker/scripts/install_pytorch3d_nvdiffrast.sh](docker/scripts/install_pytorch3d_nvdiffrast.sh)
- [docker/scripts/install_tiny_cuda_nn.sh](docker/scripts/install_tiny_cuda_nn.sh)
- [docker/scripts/modelscope_env_init.sh](docker/scripts/modelscope_env_init.sh)
- [examples/apps/llm_riddles/test_validate_fn.py](examples/apps/llm_riddles/test_validate_fn.py)
- [examples/pytorch/llm/utils/utils.py](examples/pytorch/llm/utils/utils.py)
- [examples/pytorch/llm_agent/_common.py](examples/pytorch/llm_agent/_common.py)
- [modelscope/metrics/ciderD/ciderD_scorer.py](modelscope/metrics/ciderD/ciderD_scorer.py)
- [modelscope/metrics/image_colorization_metric.py](modelscope/metrics/image_colorization_metric.py)
- [modelscope/models/cv/referring_video_object_segmentation/utils/postprocessing.py](modelscope/models/cv/referring_video_object_segmentation/utils/postprocessing.py)
- [modelscope/pipelines/audio/inverse_text_processing_pipeline.py](modelscope/pipelines/audio/inverse_text_processing_pipeline.py)
- [modelscope/pipelines/multi_modal/disco_guided_diffusion_pipeline/utils.py](modelscope/pipelines/multi_modal/disco_guided_diffusion_pipeline/utils.py)
- [modelscope/pipelines/multi_modal/gridvlp_pipeline.py](modelscope/pipelines/multi_modal/gridvlp_pipeline.py)
- [modelscope/pipelines/nlp/canmt_translation_pipeline.py](modelscope/pipelines/nlp/canmt_translation_pipeline.py)
- [modelscope/utils/pre_compile.py](modelscope/utils/pre_compile.py)
- [requirements/audio/audio_kws.txt](requirements/audio/audio_kws.txt)
- [requirements/audio/audio_signal.txt](requirements/audio/audio_signal.txt)
- [requirements/audio/audio_tts.txt](requirements/audio/audio_tts.txt)

</details>



This document provides comprehensive guidance for installing and setting up ModelScope for development and production environments. It covers both Docker-based deployment (recommended) and local Python environment setup, along with system requirements and troubleshooting guidance.

For information about using ModelScope pipelines after installation, see [Quick Start](#1.2). For details about the Docker container infrastructure and deployment strategies, see [Docker Containers and Deployment](#10.3).

## Installation Methods Overview

ModelScope supports two primary installation approaches, each optimized for different use cases and deployment scenarios.

```mermaid
graph TD
    Start["Installation Decision"] --> Docker{"Use Docker?"}
    Docker -->|Yes| DockerPath["Docker Installation"]
    Docker -->|No| LocalPath["Local Python Setup"]
    
    DockerPath --> DockerType{"Select Image Type"}
    DockerType --> CPU["CPU Image<br/>Basic inference"]
    DockerType --> GPU["GPU Image<br/>Full capabilities"]
    DockerType --> LLM["LLM Image<br/>Large language models"]
    DockerType --> Swift["Swift Image<br/>Training & fine-tuning"]
    
    LocalPath --> CondaSetup["Create conda environment"]
    CondaSetup --> BaseInstall["Install base framework"]
    BaseInstall --> DomainChoice{"Select domains"}
    DomainChoice --> CVInstall["Computer Vision"]
    DomainChoice --> NLPInstall["Natural Language Processing"]
    DomainChoice --> AudioInstall["Audio Processing"]
    DomainChoice --> MultiModalInstall["Multi-Modal"]
    DomainChoice --> ScienceInstall["Scientific Computing"]
```

**Docker Installation Path Benefits:**
- Pre-configured environments with all dependencies
- Consistent behavior across different host systems  
- Immediate access to all ModelScope capabilities
- GPU support with CUDA pre-installed

**Local Installation Path Benefits:**
- Minimal resource footprint for specific use cases
- Integration with existing Python environments
- Selective installation of domain-specific dependencies
- Greater control over package versions

Sources: [README.md:197-286](), [docker/build_image.py:12-434]()

## Docker Installation

Docker provides the most reliable installation method with pre-built images containing all necessary dependencies and optimized configurations.

### Available Docker Images

ModelScope provides several specialized Docker images built through the automated pipeline defined in [docker/build_image.py:12-434]():

| Image Type | Use Case | Key Components |
|------------|----------|----------------|
| **CPU** | Basic inference, development | PyTorch CPU, TensorFlow, core dependencies |
| **GPU** | Full AI workloads | CUDA, GPU-optimized libraries, detectron2 |
| **LLM** | Large language models | VLLM, LMDeploy, AutoGPTQ, Flash Attention |
| **Swift** | Training & fine-tuning | DeepSpeed, Megatron, TransformerEngine |

### Docker Image Hierarchy

```mermaid
graph TD
    BaseUbuntu["ubuntu22.04 base"] --> BaseCPU["BaseCPUImageBuilder<br/>Python + PyTorch CPU"]
    BaseUbuntu --> BaseGPU["BaseGPUImageBuilder<br/>Python + PyTorch GPU + CUDA"]
    
    BaseCPU --> CPUImage["CPUImageBuilder<br/>+ ModelScope + dependencies"]
    BaseGPU --> GPUImage["GPUImageBuilder<br/>+ ModelScope + GPU libraries"]
    BaseGPU --> LLMImage["LLMImageBuilder<br/>+ VLLM + LMDeploy"]
    LLMImage --> SwiftImage["SwiftImageBuilder<br/>+ DeepSpeed + Megatron"]
    
    CPUImage --> FinalCPU["CPU Production Image"]
    GPUImage --> FinalGPU["GPU Production Image"] 
    LLMImage --> FinalLLM["LLM Production Image"]
    SwiftImage --> FinalSwift["Swift Training Image"]
```

### Quick Start with Docker

**CPU Image (Basic Usage):**
```bash
docker pull registry.cn-hangzhou.aliyuncs.com/modelscope-repo/modelscope:ubuntu20.04-py38-torch2.0.1-tf2.13.0-1.9.5

docker run -it --rm registry.cn-hangzhou.aliyuncs.com/modelscope-repo/modelscope:ubuntu20.04-py38-torch2.0.1-tf2.13.0-1.9.5
```

**GPU Image (Full Capabilities):**
```bash
docker pull registry.cn-hangzhou.aliyuncs.com/modelscope-repo/modelscope:ubuntu20.04-cuda11.8.0-py38-torch2.0.1-tf2.13.0-1.9.5

docker run -it --rm --gpus all registry.cn-hangzhou.aliyuncs.com/modelscope-repo/modelscope:ubuntu20.04-cuda11.8.0-py38-torch2.0.1-tf2.13.0-1.9.5
```

### Docker Build Process

The Docker images are built using a sophisticated multi-stage process managed by [docker/build_image.py:12-434](). The build system supports:

- **Configurable Base Images**: NVIDIA CUDA development images as foundation
- **Dependency Management**: Separate requirement files for different domains  
- **Environment Variables**: `MODELSCOPE_CACHE`, `VLLM_USE_MODELSCOPE`, `LMDEPLOY_USE_MODELSCOPE`
- **Multi-Architecture Support**: CUDA architectures from 6.0 to 9.0+PTX

**Key Environment Variables Set:**
- `MODELSCOPE_CACHE=/mnt/workspace/.cache/modelscope/hub` - Model cache location
- `VLLM_USE_MODELSCOPE=True` - Enable ModelScope integration for VLLM
- `LMDEPLOY_USE_MODELSCOPE=True` - Enable ModelScope integration for LMDeploy

Sources: [docker/Dockerfile.ubuntu:1-103](), [docker/build_image.py:203-434](), [README.md:199-221]()

## Local Python Environment Setup

For users preferring local installation or requiring specific environment customization, ModelScope supports installation via pip and conda.

### Environment Prerequisites

**Supported Configurations:**
- **Python**: 3.7+ (3.8+ recommended)
- **PyTorch**: 1.8+ 
- **TensorFlow**: 1.15+ or 2.0+
- **Operating Systems**: Linux, Windows, macOS (x86)

### Step-by-Step Installation

**1. Create Conda Environment:**
```bash
conda create -n modelscope python=3.8
conda activate modelscope
```

**2. Install Deep Learning Framework:**

For PyTorch:
```bash
# CPU version
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# GPU version (CUDA 11.8)  
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

For TensorFlow:
```bash
pip install tensorflow  # GPU support included by default in TF 2.x
```

**3. Install ModelScope Framework:**

**Core Framework Only:**
```bash
pip install modelscope
```

**Domain-Specific Installations:**
```bash
# Multi-modal models
pip install modelscope[multi-modal]

# Natural language processing  
pip install modelscope[nlp] -f https://modelscope.oss-cn-beijing.aliyuncs.com/releases/repo.html

# Computer vision
pip install modelscope[cv] -f https://modelscope.oss-cn-beijing.aliyuncs.com/releases/repo.html

# Audio processing
pip install modelscope[audio] -f https://modelscope.oss-cn-beijing.aliyuncs.com/releases/repo.html

# Scientific computing
pip install modelscope[science] -f https://modelscope.oss-cn-beijing.aliyuncs.com/releases/repo.html
```

### Domain Dependencies Structure

```mermaid
graph TD
    Core["modelscope core"] --> MultiModal["modelscope[multi-modal]"]
    Core --> NLP["modelscope[nlp]"]  
    Core --> CV["modelscope[cv]"]
    Core --> Audio["modelscope[audio]"]
    Core --> Science["modelscope[science]"]
    
    NLP --> NLPDeps["transformers<br/>datasets<br/>tokenizers"]
    CV --> CVDeps["mmcv-full<br/>opencv-python<br/>Pillow"]
    Audio --> AudioDeps["librosa<br/>SoundFile<br/>funasr"]
    MultiModal --> MMDeps["timm<br/>diffusers<br/>clip"]
    Science --> SciDeps["biopython<br/>rdkit<br/>deepmd-kit"]
    
    AudioDeps --> LibSnd["libsndfile1<br/>(system package)"]
    CVDeps --> OpenMIM["openmim<br/>mim install mmcv-full"]
```

Sources: [README.md:223-286](), [requirements/framework.txt](), [requirements/nlp.txt](), [requirements/cv.txt](), [requirements/audio.txt](), [requirements/multi-modal.txt](), [requirements/science.txt]()

## System Requirements and Dependencies

### Platform-Specific Considerations

**Linux (Recommended):**
- Full support for all ModelScope features
- Required for certain audio models with TensorFlow 1.x dependencies
- CUDA support available for GPU acceleration

**Windows:**
- Most models supported except some audio tasks
- Automatic SoundFile installation  
- CUDA support available

**macOS (x86):**
- CPU-only execution for most models
- Some audio processing limitations
- Automatic SoundFile installation

### Critical System Dependencies

**Audio Processing Requirements:**
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install libsndfile1

# CentOS/RHEL  
sudo yum install libsndfile-devel
```

**Computer Vision Requirements:**
```bash
# Install OpenMIM for mmcv-full management
pip uninstall mmcv  # Remove any existing mmcv
pip install -U openmim
mim install mmcv-full
```

**GPU Support Requirements:**
- NVIDIA GPU with compute capability 6.0+
- CUDA 11.3+ or 12.1+ (depending on image)
- cuDNN compatible version
- Sufficient GPU memory (varies by model)

### Dependency Resolution Process

The installation process follows this dependency resolution hierarchy:

```mermaid
graph TD
    Install["pip install modelscope[domain]"] --> Check["Check system dependencies"]
    Check --> Platform{"Platform check"}
    
    Platform -->|Linux| LinuxDeps["Install libsndfile1<br/>CUDA libraries<br/>Build tools"]
    Platform -->|Windows| WinDeps["Auto-install SoundFile<br/>Windows-specific wheels"]
    Platform -->|macOS| MacDeps["Auto-install SoundFile<br/>CPU-only packages"]
    
    LinuxDeps --> Framework["Install ML framework"]
    WinDeps --> Framework
    MacDeps --> Framework
    
    Framework --> PyTorch["PyTorch + torchvision + torchaudio"]
    Framework --> TensorFlow["TensorFlow + tf-keras"]
    
    PyTorch --> Domain["Install domain packages"]
    TensorFlow --> Domain
    
    Domain --> NLPPkg["NLP: transformers, datasets"]
    Domain --> CVPkg["CV: mmcv-full, opencv"]  
    Domain --> AudioPkg["Audio: librosa, funasr"]
    Domain --> MMPkg["Multi-modal: timm, diffusers"]
    
    NLPPkg --> Core["Install ModelScope core"]
    CVPkg --> Core
    AudioPkg --> Core  
    MMPkg --> Core
    
    Core --> Verify["Verify installation"]
```

Sources: [README.md:270-285](), [docker/Dockerfile.ubuntu_base:8-27](), [docker/install.sh:1-29]()

## Troubleshooting Common Issues

### Installation Failures

**Issue: mmcv-full Installation Fails**
```bash
# Solution: Use OpenMIM for proper CUDA version matching
pip uninstall mmcv mmcv-full
pip install -U openmim  
mim install mmcv-full
```

**Issue: Audio Models Not Working**
```bash
# Linux: Install system audio library
sudo apt-get install libsndfile1

# Verify installation
python -c "import soundfile; print('SoundFile working')"
```

**Issue: CUDA Out of Memory**
- Reduce batch size in pipeline calls
- Use CPU inference: `device='cpu'` 
- Enable gradient checkpointing for training
- Use model quantization if available

**Issue: Package Version Conflicts**
```bash
# Create fresh environment
conda create -n modelscope-clean python=3.8
conda activate modelscope-clean

# Install in specific order
pip install torch torchvision torchaudio
pip install modelscope[domain] -f https://modelscope.oss-cn-beijing.aliyuncs.com/releases/repo.html
```

### Environment Validation

**Verify Installation:**
```python
# Test core functionality
from modelscope.pipelines import pipeline

# Test specific domain
word_seg = pipeline('word-segmentation', 
                   model='damo/nlp_structbert_word-segmentation_chinese-base')
result = word_seg('今天天气不错')
print(result)
```

**Check GPU Availability:**
```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"Current device: {torch.cuda.current_device()}")
```

Sources: [README.md:270-285](), [examples/pytorch/llm_agent/_common.py:86-108](), [modelscope/utils/pre_compile.py:19-25]()

---

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)
- [examples/apps/llm_riddles/test_validate_fn.py](examples/apps/llm_riddles/test_validate_fn.py)
- [examples/pytorch/llm/utils/utils.py](examples/pytorch/llm/utils/utils.py)
- [examples/pytorch/llm_agent/_common.py](examples/pytorch/llm_agent/_common.py)
- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/metrics/ciderD/ciderD_scorer.py](modelscope/metrics/ciderD/ciderD_scorer.py)
- [modelscope/metrics/image_colorization_metric.py](modelscope/metrics/image_colorization_metric.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/audio/inverse_text_processing_pipeline.py](modelscope/pipelines/audio/inverse_text_processing_pipeline.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/multi_modal/disco_guided_diffusion_pipeline/utils.py](modelscope/pipelines/multi_modal/disco_guided_diffusion_pipeline/utils.py)
- [modelscope/pipelines/multi_modal/gridvlp_pipeline.py](modelscope/pipelines/multi_modal/gridvlp_pipeline.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/pipelines/nlp/canmt_translation_pipeline.py](modelscope/pipelines/nlp/canmt_translation_pipeline.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/run_config.yaml](tests/run_config.yaml)

</details>



This guide provides a concise introduction to using ModelScope's core functionality. You'll learn how to use pipelines for inference across different AI domains, work with datasets, and train models. For installation instructions, see [Installation and Setup](#1.1).

## Understanding ModelScope Architecture

ModelScope provides a unified interface for AI model inference, training, and management across various domains.

Architecture of the ModelScope Framework:

```mermaid
graph TD
    subgraph "Core Framework"
        Registry["Registry System"]
        Pipeline["Pipeline System"]
        Model["Model System"]
        Preprocessor["Preprocessor System"]
        Builder["Builder Functions"]
        
        Registry -->|"registers"| Pipeline
        Registry -->|"registers"| Model
        Registry -->|"registers"| Preprocessor
        Builder -->|"uses"| Registry
    end
    
    subgraph "Infrastructure"
        Hub["ModelScope Hub"]
        Dataset["Dataset System"]
        Trainer["Trainer System"]
        
        Hub <-->|"model storage"| Model
        Hub <-->|"dataset storage"| Dataset
        Trainer -->|"uses"| Model
        Trainer -->|"uses"| Dataset
        Pipeline -->|"uses"| Model
        Pipeline -->|"uses"| Preprocessor
    end
    
    User(("User")) -->|"uses"| Pipeline
    User -->|"uses"| Trainer
```

Sources: [modelscope/pipelines/builder.py](), [modelscope/utils/registry.py](), [modelscope/utils/constant.py]()

## Model Inference with Pipeline

The `pipeline()` function is the main entry point for model inference:

```mermaid
flowchart TD
    subgraph "Pipeline System"
        pipeline["pipeline() function"]
        BasePipeline["Pipeline Base Class"]
        
        subgraph "Domain-Specific Pipelines"
            CV["Computer Vision"]
            NLP["Natural Language"]
            Audio["Audio Processing"]
            MultiModal["Multi-Modal"]
        end
        
        pipeline -->|"instantiates"| BasePipeline
        BasePipeline -->|"specialized for"| CV
        BasePipeline -->|"specialized for"| NLP
        BasePipeline -->|"specialized for"| Audio
        BasePipeline -->|"specialized for"| MultiModal
        
        CV -->|"includes"| ImageMatting["Image Matting"]
        CV -->|"includes"| OtherCV["Other CV Tasks"]
        
        NLP -->|"includes"| TextGen["Text Generation"]
        NLP -->|"includes"| LLM["LLM Inference"]
        NLP -->|"includes"| FillMask["Fill Mask"]
        NLP -->|"includes"| OtherNLP["Other NLP Tasks"]
        
        Audio -->|"includes"| ASR["Speech Recognition"]
        Audio -->|"includes"| SpeakerV["Speaker Verification"]
        Audio -->|"includes"| OtherAudio["Other Audio Tasks"]
        
        MultiModal -->|"includes"| OFA["OFA Tasks"]
        MultiModal -->|"includes"| Diffusion["Diffusion Models"]
        MultiModal -->|"includes"| OtherMM["Other Multi-Modal Tasks"]
    end
    
    subgraph "Components"
        Model["Model"]
        Preprocessor["Preprocessor"]
        DataLoader["Data Loader"]
    end
    
    BasePipeline -->|"uses"| Components
```

Sources: [modelscope/pipelines/cv/__init__.py](), [modelscope/pipelines/nlp/__init__.py](), [modelscope/pipelines/builder.py]()

### Basic Pipeline Usage

The pipeline API provides a simple way to run inference with models:

```python
from modelscope.pipelines import pipeline

# Create a pipeline for a specific task
nlp_pipeline = pipeline('text-classification')

# Or specify a custom model
nlp_pipeline = pipeline('text-classification', model='damo/bert-base-sst2')

# Run inference
result = nlp_pipeline('I like this movie')
print(result)
```

### Computer Vision Example

```python
import cv2
from modelscope.pipelines import pipeline
from modelscope.outputs import OutputKeys

# Create an image matting pipeline
portrait_matting = pipeline('portrait-matting')

# Run inference with an image URL or local file path
result = portrait_matting('https://modelscope.oss-cn-beijing.aliyuncs.com/test/images/image_matting.png')
cv2.imwrite('result.png', result[OutputKeys.OUTPUT_IMG])
```

Sources: [tests/pipelines/test_image_matting.py]()

### NLP Example

```python
from modelscope.pipelines import pipeline

# Create a word segmentation pipeline
word_segmentation = pipeline('word-segmentation', 
                             model='damo/nlp_structbert_word-segmentation_chinese-base')

# Run inference
result = word_segmentation('今天天气不错，适合出去游玩')
print(result)  # {'output': '今天 天气 不错 ， 适合 出去 游玩'}
```

Sources: [README.md:138-142]()

### Available Output Keys

The output from pipelines is a dictionary containing task-specific results. Common output keys include:

```python
from modelscope.outputs import OutputKeys

# Some commonly used output keys:
OutputKeys.OUTPUT_IMG      # For image output
OutputKeys.SCORES          # For confidence scores
OutputKeys.LABELS          # For classification labels
OutputKeys.TEXT            # For text output
OutputKeys.BOXES           # For bounding boxes
```

Sources: [modelscope/outputs/outputs.py]()

## Working with Datasets

ModelScope provides a unified interface for loading and using datasets:

### Loading Datasets

```python
from modelscope.msdatasets import MsDataset

# Load a dataset from ModelScope Hub
dataset = MsDataset.load('xcopa', namespace='damotest', split='test')

# Load a dataset with specific target column
dataset = MsDataset.load('xcopa', namespace='damotest', split='test', target='premise')
```

### Using Datasets with Pipelines

```python
from modelscope.pipelines import pipeline
from modelscope.msdatasets import MsDataset

# Load a dataset
dataset = MsDataset.load('xcopa', namespace='damotest', split='test')

# Use the dataset with a pipeline (returns a generator)
text_classification = pipeline('text-classification')
results = text_classification(dataset)
for result in results:
    print(result)
```

## Model Training and Fine-tuning

ModelScope makes it easy to train and fine-tune models using the Trainer API:

```python
from modelscope.metainfo import Trainers
from modelscope.msdatasets import MsDataset
from modelscope.trainers import build_trainer

# Load training and evaluation datasets
train_dataset = MsDataset.load('chinese-poetry-collection', split='train').remap_columns({'text1': 'src_txt'})
eval_dataset = MsDataset.load('chinese-poetry-collection', split='test').remap_columns({'text1': 'src_txt'})

# Configure the trainer
kwargs = dict(
    model='damo/nlp_gpt3_text-generation_1.3B',
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    max_epochs=10,
    work_dir='./gpt3_poetry')

# Build and run the trainer
trainer = build_trainer(name=Trainers.gpt3_trainer, default_args=kwargs)
trainer.train()

# Evaluate the model
metrics = trainer.evaluate()
print(metrics)
```

Sources: [README.md:166-185]()

## Common Tasks and Models

ModelScope supports a wide range of tasks across different domains:

### Computer Vision
- Image classification: `pipeline('image-classification')`
- Object detection: `pipeline('image-object-detection')`
- Image matting: `pipeline('portrait-matting')`
- Face detection: `pipeline('face-detection')`

### NLP
- Text classification: `pipeline('text-classification')`
- Named entity recognition: `pipeline('named-entity-recognition')`
- Text generation: `pipeline('text-generation')`
- Machine translation: `pipeline('translation')`

### Audio
- Speech recognition: `pipeline('auto-speech-recognition')`
- Text-to-speech: `pipeline('text-to-speech')`
- Speaker verification: `pipeline('speaker-verification')`

### Multi-Modal
- Image captioning: `pipeline('image-captioning')`
- Text-to-image generation: `pipeline('text-to-image-synthesis')`
- Visual question answering: `pipeline('visual-question-answering')`

For a complete list of supported tasks, refer to the `Tasks` class in `modelscope.utils.constant.py`.

Sources: [modelscope/utils/constant.py:15-317](), [modelscope/metainfo.py:5-256]()

## Next Steps

Now that you're familiar with the basics of ModelScope, you can explore more advanced topics:

- [Core Framework](#2) - Learn more about ModelScope's architecture
- [ModelScope Hub](#3) - Explore the model hub and how to share models
- [Dataset System](#4) - Learn more about working with datasets
- [Training](#5) - Dive deeper into model training and fine-tuning

---

# Page: Core Framework

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/fileio/__init__.py](modelscope/fileio/__init__.py)
- [modelscope/fileio/file.py](modelscope/fileio/file.py)
- [modelscope/hub/deploy.py](modelscope/hub/deploy.py)
- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/metrics/loss_metric.py](modelscope/metrics/loss_metric.py)
- [modelscope/metrics/prediction_saving_wrapper.py](modelscope/metrics/prediction_saving_wrapper.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/models/nlp/heads/token_classification_head.py](modelscope/models/nlp/heads/token_classification_head.py)
- [modelscope/models/nlp/task_models/__init__.py](modelscope/models/nlp/task_models/__init__.py)
- [modelscope/models/nlp/task_models/token_classification.py](modelscope/models/nlp/task_models/token_classification.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/pipelines/nlp/token_classification_pipeline.py](modelscope/pipelines/nlp/token_classification_pipeline.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/preprocessors/nlp/text_classification_preprocessor.py](modelscope/preprocessors/nlp/text_classification_preprocessor.py)
- [modelscope/preprocessors/nlp/token_classification_preprocessor.py](modelscope/preprocessors/nlp/token_classification_preprocessor.py)
- [modelscope/utils/ast_utils.py](modelscope/utils/ast_utils.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [modelscope/utils/plugins.py](modelscope/utils/plugins.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/models/test_model_base.py](tests/models/test_model_base.py)
- [tests/pipelines/plugin_remote_pipelines/__init__.py](tests/pipelines/plugin_remote_pipelines/__init__.py)
- [tests/pipelines/plugin_remote_pipelines/configuration.json](tests/pipelines/plugin_remote_pipelines/configuration.json)
- [tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py](tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py)
- [tests/pipelines/plugin_remote_pipelines/test_plugin_model.py](tests/pipelines/plugin_remote_pipelines/test_plugin_model.py)
- [tests/pipelines/test_multilingual_named_entity_recognition.py](tests/pipelines/test_multilingual_named_entity_recognition.py)
- [tests/pipelines/test_multilingual_word_segmentation.py](tests/pipelines/test_multilingual_word_segmentation.py)
- [tests/pipelines/test_named_entity_recognition.py](tests/pipelines/test_named_entity_recognition.py)
- [tests/pipelines/test_part_of_speech.py](tests/pipelines/test_part_of_speech.py)
- [tests/run_config.yaml](tests/run_config.yaml)
- [tests/trainers/test_finetune_token_classification.py](tests/trainers/test_finetune_token_classification.py)
- [tests/utils/test_ast.py](tests/utils/test_ast.py)
- [tests/utils/test_plugin.py](tests/utils/test_plugin.py)

</details>



The Core Framework provides the foundational architecture that enables ModelScope's unified interface across 200+ AI tasks spanning computer vision, natural language processing, audio processing, and multi-modal applications. This framework implements a registry-based component discovery system, task-driven pipeline abstraction, and extensible plugin architecture that allows dynamic loading and execution of AI models.

For information about specific pipeline implementations, see [Pipeline System](#2.2). For details about training infrastructure, see [Training System](#5). For dataset management, see [Dataset System](#4).

## Task and Field Organization

ModelScope organizes AI capabilities through a hierarchical task taxonomy that maps natural language task descriptions to concrete code implementations. The system defines **Fields** as top-level categories and **Tasks** as specific AI capabilities within those fields.

```mermaid
graph TD
    Fields["Fields Class"] --> CV["Fields.cv"]
    Fields --> NLP["Fields.nlp"] 
    Fields --> Audio["Fields.audio"]
    Fields --> MM["Fields.multi_modal"]
    Fields --> Science["Fields.science"]
    
    CV --> CVTasks["CVTasks Class"]
    NLP --> NLPTasks["NLPTasks Class"]
    Audio --> AudioTasks["AudioTasks Class"]
    MM --> MultiModalTasks["MultiModalTasks Class"]
    Science --> ScienceTasks["ScienceTasks Class"]
    
    CVTasks --> CVTask1["Tasks.image_classification"]
    CVTasks --> CVTask2["Tasks.object_detection"]
    CVTasks --> CVTask3["Tasks.face_detection"]
    
    NLPTasks --> NLPTask1["Tasks.text_generation"]
    NLPTasks --> NLPTask2["Tasks.named_entity_recognition"]
    NLPTasks --> NLPTask3["Tasks.sentiment_classification"]
    
    AudioTasks --> AudioTask1["Tasks.auto_speech_recognition"]
    AudioTasks --> AudioTask2["Tasks.text_to_speech"]
    
    MultiModalTasks --> MMTask1["Tasks.image_captioning"]
    MultiModalTasks --> MMTask2["Tasks.visual_question_answering"]
```

**Sources:** [modelscope/utils/constant.py:6-364]()

The `Tasks` class aggregates all task definitions and provides reverse mapping functionality through `find_field_by_task()` to determine which field a specific task belongs to. This enables the framework to route requests appropriately and apply field-specific processing logic.

## Registry System Architecture

The Core Framework implements a registry-based architecture where components are dynamically discovered and registered through decorators. Four primary registries manage different component types:

```mermaid
graph TB
    subgraph "Registry Infrastructure"
        Registry["Registry Class<br/>utils.registry"]
        BuildCfg["build_from_cfg()"]
    end
    
    subgraph "Component Registries"
        PIPELINES["PIPELINES Registry<br/>pipelines.builder:21"]
        MODELS["MODELS Registry<br/>models.builder"]
        PREPROCESSORS["PREPROCESSORS Registry<br/>preprocessors.builder"]
        HEADS["HEADS Registry<br/>models.builder"]
    end
    
    subgraph "Registration Decorators"
        PipelineReg["@PIPELINES.register_module()"]
        ModelReg["@MODELS.register_module()"]
        PreprocReg["@PREPROCESSORS.register_module()"]
        HeadReg["@HEADS.register_module()"]
    end
    
    subgraph "Component Implementations"
        TokenPipeline["TokenClassificationPipeline"]
        BertModel["BertForSequenceClassification"]
        TokenPreproc["TokenClassificationTransformersPreprocessor"]
        TokenHead["TokenClassificationHead"]
    end
    
    Registry --> PIPELINES
    Registry --> MODELS
    Registry --> PREPROCESSORS
    Registry --> HEADS
    
    PIPELINES --> PipelineReg
    MODELS --> ModelReg
    PREPROCESSORS --> PreprocReg
    HEADS --> HeadReg
    
    PipelineReg --> TokenPipeline
    ModelReg --> BertModel
    PreprocReg --> TokenPreproc
    HeadReg --> TokenHead
    
    BuildCfg --> PIPELINES
    BuildCfg --> MODELS
    BuildCfg --> PREPROCESSORS
    BuildCfg --> HEADS
```

**Sources:** [modelscope/pipelines/builder.py:21](), [modelscope/utils/registry.py](), [modelscope/pipelines/nlp/token_classification_pipeline.py:22-29]()

Components register themselves using task-specific decorators. For example, `TokenClassificationPipeline` registers for multiple tasks:

```python
@PIPELINES.register_module(Tasks.token_classification, module_name=Pipelines.token_classification)
@PIPELINES.register_module(Tasks.named_entity_recognition, module_name=Pipelines.named_entity_recognition)
```

The registry system supports task-specific routing where the same component class can handle multiple related tasks with different configurations.

## Component Discovery Mechanisms

ModelScope employs AST (Abstract Syntax Tree) scanning to automatically discover and index components across the codebase. The `FilesAstScanning` class performs static analysis to extract registration information without importing modules.

```mermaid
graph LR
    subgraph "Discovery Process"
        ASTScan["FilesAstScanning<br/>ast_utils.py"]
        PluginScan["Plugin Discovery<br/>plugins.py"]
        ModuleImport["Dynamic Import<br/>import_module_and_submodules()"]
    end
    
    subgraph "Scan Targets"
        Models["models/"]
        Pipelines["pipelines/"]
        Preprocessors["preprocessors/"]
        Trainers["trainers/"]
        Plugins["External Plugins"]
    end
    
    subgraph "Registration Data"
        Decorators["@register_module decorators"]
        Imports["Import statements"]
        Classes["Class definitions"]
        Requirements["Requirements"]
    end
    
    subgraph "Index Storage"
        IndexFile["ast_indexer cache"]
        Registry["Runtime Registry"]
    end
    
    ASTScan --> Models
    ASTScan --> Pipelines
    ASTScan --> Preprocessors
    ASTScan --> Trainers
    
    PluginScan --> Plugins
    
    Models --> Decorators
    Pipelines --> Decorators
    Preprocessors --> Decorators
    
    Decorators --> IndexFile
    Imports --> IndexFile
    Classes --> IndexFile
    Requirements --> IndexFile
    
    ModuleImport --> Registry
    IndexFile --> Registry
```

**Sources:** [modelscope/utils/ast_utils.py:68-485](), [modelscope/utils/plugins.py:225-258]()

The AST scanner creates a cached index of all components, avoiding the need to import every module during startup. This index includes:
- Decorator metadata with task mappings
- Import dependency graphs  
- Class and function definitions
- Plugin requirements

## Pipeline Factory System

The `pipeline()` factory function serves as the primary entry point, implementing a sophisticated resolution mechanism to instantiate appropriate components based on task and model specifications.

```mermaid
graph TD
    subgraph "Pipeline Factory"
        PipelineFunc["pipeline() function<br/>builder.py:72"]
        BuildPipeline["build_pipeline()<br/>builder.py:57"]
        ConfigDict["ConfigDict"]
    end
    
    subgraph "Resolution Logic"
        TaskCheck{"Task specified?"}
        ModelCheck{"Model specified?"}
        ConfigRead["read_config()<br/>utils.hub"]
        DefaultModel["get_default_pipeline_info()<br/>builder.py:240"]
        NormalizeModel["normalize_model_input()<br/>builder.py:25"]
    end
    
    subgraph "Configuration Sources"
        ModelConfig["Model configuration.json"]
        DefaultMapping["DEFAULT_MODEL_FOR_PIPELINE<br/>metainfo.py:630"]
        UserArgs["User arguments"]
    end
    
    subgraph "Component Loading"
        ModelLoad["Model.from_pretrained()"]
        PreprocLoad["Preprocessor.from_pretrained()"]
        RegistryLookup["Registry lookup"]
    end
    
    PipelineFunc --> TaskCheck
    TaskCheck -->|Yes| ModelCheck
    ModelCheck -->|Yes| ConfigRead
    ModelCheck -->|No| DefaultModel
    ConfigRead --> ModelConfig
    DefaultModel --> DefaultMapping
    
    ConfigRead --> NormalizeModel
    DefaultModel --> NormalizeModel
    NormalizeModel --> ModelLoad
    NormalizeModel --> PreprocLoad
    
    ModelLoad --> BuildPipeline
    PreprocLoad --> BuildPipeline
    UserArgs --> ConfigDict
    BuildPipeline --> ConfigDict
    ConfigDict --> RegistryLookup
```

**Sources:** [modelscope/pipelines/builder.py:72-218](), [modelscope/metainfo.py:630-1120]()

The resolution process follows this priority order:
1. Explicit pipeline configuration from model's `configuration.json`
2. Task-specific defaults from `DEFAULT_MODEL_FOR_PIPELINE` mapping
3. Dynamic model download if model ID is specified
4. Fallback to HuggingFace transformers for unrecognized models

## Input and Output Schema System

ModelScope defines standardized input and output schemas that enable type validation and automatic API generation across all tasks.

| Schema Component | Purpose | Key Classes |
|------------------|---------|-------------|
| **Input Types** | Validate pipeline inputs | `InputType`, `INPUT_TYPE`, `TASK_INPUTS` |
| **Output Keys** | Standardize result formats | `OutputKeys`, `OutputTypes`, `TASK_OUTPUTS` |
| **Type Checking** | Runtime validation | `check_input_type()` |

```mermaid
graph LR
    subgraph "Input Schema"
        InputKeys["InputKeys<br/>IMAGE, TEXT, VIDEO"]
        InputType["InputType<br/>IMAGE, TEXT, AUDIO, etc."]
        TaskInputs["TASK_INPUTS<br/>Task → Input mapping"]
    end
    
    subgraph "Output Schema"
        OutputKeys["OutputKeys<br/>BOXES, LABELS, TEXT, etc."]
        OutputTypes["OutputTypes<br/>Type specifications"]
        TaskOutputs["TASK_OUTPUTS<br/>Task → Output mapping"]
    end
    
    subgraph "Validation"
        CheckInput["check_input_type()"]
        TypeSchema["INPUT_TYPE_SCHEMA"]
        OutputSchema["OutputTypeSchema"]
    end
    
    TaskInputs --> InputType
    InputType --> CheckInput
    TaskInputs --> TypeSchema
    
    TaskOutputs --> OutputKeys
    OutputKeys --> OutputTypes
    OutputTypes --> OutputSchema
```

**Sources:** [modelscope/pipeline_inputs.py:9-553](), [modelscope/outputs/outputs.py:12-444]()

The schema system supports complex input patterns including single values, tuples, dictionaries, and lists of alternatives. For example, `Tasks.text_classification` accepts:
- Single text string
- Tuple of two text strings  
- Dictionary with `text` and `text2` keys

## Plugin Architecture

The plugin system extends ModelScope's capabilities through dynamic module loading and external package integration.

```mermaid
graph TB
    subgraph "Plugin Discovery"
        LocalPlugins[".modelscope_plugins<br/>Local file"]
        GlobalPlugins["~/.modelscope/plugins<br/>Global file"]
        Requirements["requirements.txt"]
    end
    
    subgraph "Plugin Management"
        PluginsManager["PluginsManager"]
        ImportPlugins["import_all_plugins()"]
        DiscoverPlugins["discover_plugins()"]
    end
    
    subgraph "Dynamic Loading"
        ModuleImport["importlib.import_module()"]
        PythonPath["sys.path manipulation"]
        ASTPatch["AST scanning extension"]
    end
    
    subgraph "Integration Points"
        ModelReg["Model registration"]
        PipelineReg["Pipeline registration"]
        PreprocessorReg["Preprocessor registration"]
        TrainerReg["Trainer registration"]
    end
    
    LocalPlugins --> DiscoverPlugins
    GlobalPlugins --> DiscoverPlugins
    Requirements --> DiscoverPlugins
    
    DiscoverPlugins --> ImportPlugins
    ImportPlugins --> ModuleImport
    ModuleImport --> PythonPath
    
    PluginsManager --> ImportPlugins
    ImportPlugins --> ASTPatch
    
    ModuleImport --> ModelReg
    ModuleImport --> PipelineReg
    ModuleImport --> PreprocessorReg
    ModuleImport --> TrainerReg
```

**Sources:** [modelscope/utils/plugins.py:129-224](), [modelscope/utils/plugins.py:35-47]()

The plugin system supports:
- **Local plugins** via `.modelscope_plugins` file in working directory
- **Global plugins** via `~/.modelscope/plugins` configuration
- **Remote model plugins** through `register_modelhub_repo()` for custom components
- **Official plugins** like `adaseq` for specialized NER algorithms

Plugins integrate seamlessly by registering components with the same decorator pattern used by core ModelScope modules, ensuring consistent behavior across internal and external components.

---

# Page: Registry and Component Discovery

# Registry and Component Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/fileio/__init__.py](modelscope/fileio/__init__.py)
- [modelscope/fileio/file.py](modelscope/fileio/file.py)
- [modelscope/hub/deploy.py](modelscope/hub/deploy.py)
- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/metrics/loss_metric.py](modelscope/metrics/loss_metric.py)
- [modelscope/metrics/prediction_saving_wrapper.py](modelscope/metrics/prediction_saving_wrapper.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/models/nlp/heads/token_classification_head.py](modelscope/models/nlp/heads/token_classification_head.py)
- [modelscope/models/nlp/task_models/__init__.py](modelscope/models/nlp/task_models/__init__.py)
- [modelscope/models/nlp/task_models/token_classification.py](modelscope/models/nlp/task_models/token_classification.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/pipelines/nlp/token_classification_pipeline.py](modelscope/pipelines/nlp/token_classification_pipeline.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/preprocessors/nlp/text_classification_preprocessor.py](modelscope/preprocessors/nlp/text_classification_preprocessor.py)
- [modelscope/preprocessors/nlp/token_classification_preprocessor.py](modelscope/preprocessors/nlp/token_classification_preprocessor.py)
- [modelscope/utils/ast_utils.py](modelscope/utils/ast_utils.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [modelscope/utils/plugins.py](modelscope/utils/plugins.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/models/test_model_base.py](tests/models/test_model_base.py)
- [tests/pipelines/plugin_remote_pipelines/__init__.py](tests/pipelines/plugin_remote_pipelines/__init__.py)
- [tests/pipelines/plugin_remote_pipelines/configuration.json](tests/pipelines/plugin_remote_pipelines/configuration.json)
- [tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py](tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py)
- [tests/pipelines/plugin_remote_pipelines/test_plugin_model.py](tests/pipelines/plugin_remote_pipelines/test_plugin_model.py)
- [tests/pipelines/test_multilingual_named_entity_recognition.py](tests/pipelines/test_multilingual_named_entity_recognition.py)
- [tests/pipelines/test_multilingual_word_segmentation.py](tests/pipelines/test_multilingual_word_segmentation.py)
- [tests/pipelines/test_named_entity_recognition.py](tests/pipelines/test_named_entity_recognition.py)
- [tests/pipelines/test_part_of_speech.py](tests/pipelines/test_part_of_speech.py)
- [tests/run_config.yaml](tests/run_config.yaml)
- [tests/trainers/test_finetune_token_classification.py](tests/trainers/test_finetune_token_classification.py)
- [tests/utils/test_ast.py](tests/utils/test_ast.py)
- [tests/utils/test_plugin.py](tests/utils/test_plugin.py)

</details>



This document covers ModelScope's component registry and discovery system, which provides centralized registration and automatic discovery of models, pipelines, preprocessors, trainers, and other framework components. The system enables dynamic loading of components through decorator-based registration, AST scanning, and plugin mechanisms.

For information about the pipeline execution system that uses these registered components, see [Pipeline System](#2.2). For details about model loading and management, see [Models and Backbones](#2.3).

## Registry Architecture

ModelScope uses a centralized registry system built around the `Registry` class that maps component names to their implementations. The system organizes components by type and task, enabling automatic discovery and instantiation.

```mermaid
graph TB
    subgraph "Registry Classes"
        PIPELINES["PIPELINES<br/>Registry"]
        MODELS["MODELS<br/>Registry"] 
        PREPROCESSORS["PREPROCESSORS<br/>Registry"]
        TRAINERS["TRAINERS<br/>Registry"]
        HEADS["HEADS<br/>Registry"]
    end
    
    subgraph "Registration Decorators"
        PipelineReg["@PIPELINES.register_module()"]
        ModelReg["@MODELS.register_module()"]
        PreprocReg["@PREPROCESSORS.register_module()"]
        TrainerReg["@TRAINERS.register_module()"]
    end
    
    subgraph "Component Classes"
        TokenClassPipeline["TokenClassificationPipeline"]
        BertModel["BertForTokenClassification"] 
        TokenPreproc["TokenClassificationTransformersPreprocessor"]
        EpochTrainer["EpochBasedTrainer"]
    end
    
    subgraph "Discovery Mechanisms"
        ASTScanning["FilesAstScanning"]
        PluginLoader["import_all_plugins()"]
        LazyImport["LazyImportModule"]
    end
    
    PipelineReg --> PIPELINES
    ModelReg --> MODELS
    PreprocReg --> PREPROCESSORS
    TrainerReg --> TRAINERS
    
    TokenClassPipeline --> PipelineReg
    BertModel --> ModelReg
    TokenPreproc --> PreprocReg
    EpochTrainer --> TrainerReg
    
    ASTScanning --> PipelineReg
    PluginLoader --> PipelineReg
    LazyImport --> TokenClassPipeline
    
    PIPELINES --> TokenClassPipeline
    MODELS --> BertModel
```

Sources: [modelscope/utils/registry.py](), [modelscope/pipelines/builder.py:21](), [modelscope/models/builder.py](), [modelscope/preprocessors/builder.py]()

## Component Registration Mechanisms

### Decorator-Based Registration

Components register themselves using decorators that associate them with specific tasks and provide metadata for discovery.

```mermaid
graph LR
    subgraph "Registration Pattern"
        Decorator["@PIPELINES.register_module<br/>(Tasks.token_classification,<br/>module_name=Pipelines.token_classification)"]
        Class["class TokenClassificationPipeline(Pipeline)"]
        TaskMap["Tasks.token_classification → TokenClassificationPipeline"]
    end
    
    subgraph "Task Constants"
        TasksClass["Tasks.token_classification = 'token-classification'"]
        PipelinesClass["Pipelines.token_classification = 'token-classification'"]
    end
    
    subgraph "Registry Storage"
        RegistryDict["PIPELINES.modules = {<br/>'token-classification': {<br/>'token-classification': TokenClassificationPipeline<br/>}<br/>}"]
    end
    
    Decorator --> Class
    Class --> TaskMap
    TasksClass --> Decorator
    PipelinesClass --> Decorator
    TaskMap --> RegistryDict
```

Sources: [modelscope/pipelines/nlp/token_classification_pipeline.py:22-29](), [modelscope/utils/constant.py:320-327](), [modelscope/metainfo.py:298-307]()

### Default Model Mappings

The system maintains default model mappings for each task to enable simple pipeline creation without specifying models explicitly.

| Task | Pipeline Name | Default Model |
|------|---------------|---------------|
| `Tasks.token_classification` | `Pipelines.part_of_speech` | `'damo/nlp_structbert_part-of-speech_chinese-base'` |
| `Tasks.named_entity_recognition` | `Pipelines.named_entity_recognition` | `'damo/nlp_raner_named-entity-recognition_chinese-base-news'` |
| `Tasks.text_classification` | `Pipelines.sentiment_classification` | `'damo/nlp_structbert_sentiment-classification_chinese-base'` |

Sources: [modelscope/metainfo.py:630-800]()

## Discovery Processes

### AST-Based Component Scanning

ModelScope uses Abstract Syntax Tree (AST) scanning to automatically discover registered components by analyzing decorator usage across the codebase.

```mermaid
graph TB
    subgraph "AST Scanning Process"
        FileScan["FilesAstScanning.get_module_structures()"]
        ASTParser["AstScanning.scan_ast()"]
        DecoratorExtract["_parse_decorator()"]
        IndexGenerate["generate_ast_indexer()"]
    end
    
    subgraph "Target Directories"
        ModelsDir["modelscope/models/"]
        PipelinesDir["modelscope/pipelines/"]
        PreprocessorsDir["modelscope/preprocessors/"]
        TrainersDir["modelscope/trainers/"]
    end
    
    subgraph "Decorator Detection"
        RegisterModule["@PIPELINES.register_module"]
        TaskMapping["Tasks.token_classification"]
        ModuleName["module_name=Pipelines.token_classification"]
    end
    
    subgraph "Registry Population"
        ComponentMap["task → component class mapping"]
        MetadataStore["requirements, dependencies"]
        LazyLoad["LazyImportModule integration"]
    end
    
    FileScan --> ASTParser
    ASTParser --> DecoratorExtract
    DecoratorExtract --> IndexGenerate
    
    ModelsDir --> FileScan
    PipelinesDir --> FileScan
    PreprocessorsDir --> FileScan
    TrainersDir --> FileScan
    
    RegisterModule --> DecoratorExtract
    TaskMapping --> DecoratorExtract
    ModuleName --> DecoratorExtract
    
    IndexGenerate --> ComponentMap
    IndexGenerate --> MetadataStore
    ComponentMap --> LazyLoad
```

Sources: [modelscope/utils/ast_utils.py:68-390](), [modelscope/utils/ast_utils.py:490-650]()

### Plugin Discovery and Loading

The plugin system enables dynamic loading of external components and third-party extensions.

```mermaid
graph LR
    subgraph "Plugin Discovery"
        LocalPlugins[".modelscope_plugins<br/>local file"]
        GlobalPlugins["~/.modelscope/plugins<br/>global file"]
        RequirementFile["requirements file"]
    end
    
    subgraph "Plugin Loading Functions"
        DiscoverPlugins["discover_plugins()"]
        ImportPlugins["import_plugins()"]
        ImportFilePlugins["import_file_plugins()"]
        ImportAllPlugins["import_all_plugins()"]
    end
    
    subgraph "Import Process"
        ModuleImport["importlib.import_module()"]
        SubmoduleImport["import_module_and_submodules()"]
        RegistryUpdate["component registration"]
    end
    
    LocalPlugins --> DiscoverPlugins
    GlobalPlugins --> DiscoverPlugins
    RequirementFile --> DiscoverPlugins
    
    DiscoverPlugins --> ImportFilePlugins
    ImportFilePlugins --> ImportAllPlugins
    ImportPlugins --> ImportAllPlugins
    
    ImportAllPlugins --> ModuleImport
    ModuleImport --> SubmoduleImport
    SubmoduleImport --> RegistryUpdate
```

Sources: [modelscope/utils/plugins.py:86-127](), [modelscope/utils/plugins.py:129-160](), [modelscope/utils/plugins.py:226-258]()

## Integration with Pipeline Builder

The registry system integrates with the pipeline builder to enable automatic component resolution and instantiation.

```mermaid
sequenceDiagram
    participant User
    participant pipeline as "pipeline()"
    participant PIPELINES as "PIPELINES Registry"
    participant DEFAULT_MODEL as "DEFAULT_MODEL_FOR_PIPELINE"
    participant Component as "Component Class"
    
    User->>pipeline: pipeline(task='token-classification')
    pipeline->>DEFAULT_MODEL: get_default_pipeline_info(task)
    DEFAULT_MODEL-->>pipeline: (pipeline_name, model_repo)
    pipeline->>PIPELINES: modules[task][pipeline_name]
    PIPELINES-->>pipeline: Component Class
    pipeline->>Component: __init__(model, preprocessor, ...)
    Component-->>pipeline: Pipeline instance
    pipeline-->>User: Ready pipeline
```

Sources: [modelscope/pipelines/builder.py:240-257](), [modelscope/pipelines/builder.py:72-219]()

## Lazy Loading and Import Structure

ModelScope uses lazy loading to avoid importing all components at startup, improving performance and reducing memory usage.

```mermaid
graph TB
    subgraph "Module Structure"
        InitFile["__init__.py"]
        ImportStructure["_import_structure = {<br/>'token_classification_pipeline': ['TokenClassificationPipeline'],<br/>'text_generation_pipeline': ['TextGenerationPipeline']<br/>}"]
        LazyModule["LazyImportModule(__name__, __file__, _import_structure)"]
    end
    
    subgraph "Import Process"
        AccessRequest["from modelscope.pipelines.nlp import TokenClassificationPipeline"]
        LazyResolution["LazyImportModule.__getattr__()"]
        ActualImport["importlib.import_module('token_classification_pipeline')"]
        ClassReturn["return TokenClassificationPipeline"]
    end
    
    subgraph "Benefits"
        FastStartup["Faster startup time"]
        ReducedMemory["Reduced memory usage"]
        OnDemandLoading["On-demand component loading"]
    end
    
    InitFile --> ImportStructure
    ImportStructure --> LazyModule
    
    AccessRequest --> LazyResolution
    LazyResolution --> ActualImport
    ActualImport --> ClassReturn
    
    LazyModule --> FastStartup
    LazyModule --> ReducedMemory
    LazyModule --> OnDemandLoading
```

Sources: [modelscope/pipelines/nlp/__init__.py:53-134](), [modelscope/preprocessors/__init__.py:53-129](), [modelscope/utils/import_utils.py]()

## Component Discovery Workflow

The complete component discovery process combines multiple mechanisms to build a comprehensive registry.

```mermaid
graph TB
    subgraph "Initialization Phase"
        StartUp["ModelScope Import"]
        ASTIndex["Load AST Index"]
        PluginScan["Scan Plugin Files"]
    end
    
    subgraph "Registry Building"
        ScanDecorators["Scan @register_module decorators"]
        ParseTasks["Parse task → component mappings"]
        BuildIndex["Build component index"]
        LazySetup["Setup lazy imports"]
    end
    
    subgraph "Runtime Discovery"
        TaskRequest["pipeline(task='token-classification')"]
        RegistryLookup["PIPELINES.modules[task]"]
        ComponentResolve["Resolve component class"]
        LazyImport["Trigger lazy import"]
        Instantiate["Create component instance"]
    end
    
    subgraph "Component Registration"
        DecoratorFound["@PIPELINES.register_module detected"]
        TaskMapping["Map task to component"]
        MetadataStore["Store component metadata"]
        RegistryUpdate["Update PIPELINES registry"]
    end
    
    StartUp --> ASTIndex
    StartUp --> PluginScan
    ASTIndex --> ScanDecorators
    PluginScan --> ScanDecorators
    
    ScanDecorators --> DecoratorFound
    DecoratorFound --> TaskMapping
    TaskMapping --> MetadataStore
    MetadataStore --> RegistryUpdate
    
    ScanDecorators --> ParseTasks
    ParseTasks --> BuildIndex
    BuildIndex --> LazySetup
    
    TaskRequest --> RegistryLookup
    RegistryLookup --> ComponentResolve
    ComponentResolve --> LazyImport
    LazyImport --> Instantiate
```

Sources: [modelscope/utils/ast_utils.py:490-580](), [modelscope/utils/plugins.py:129-160](), [modelscope/pipelines/builder.py:240-257]()

## Registry Class Implementation

The `Registry` class provides the core infrastructure for component registration and lookup with support for hierarchical organization by task and module name.

```python
# Core registry operations
PIPELINES = Registry('pipelines')
MODELS = Registry('models') 
PREPROCESSORS = Registry('preprocessors')

# Component registration
@PIPELINES.register_module(Tasks.token_classification, module_name=Pipelines.token_classification)
class TokenClassificationPipeline(Pipeline):
    pass

# Component lookup  
pipeline_class = PIPELINES.get(Tasks.token_classification, Pipelines.token_classification)
```

Sources: [modelscope/utils/registry.py](), [modelscope/pipelines/builder.py:21](), [modelscope/models/builder.py]()

---

# Page: Pipeline System

# Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/source/develop.md](docs/source/develop.md)
- [docs/source/develop_cn.md](docs/source/develop_cn.md)
- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/cv/image_matting_pipeline.py](modelscope/pipelines/cv/image_matting_pipeline.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/pipelines/test_image_matting.py](tests/pipelines/test_image_matting.py)
- [tests/pipelines/test_text_classification.py](tests/pipelines/test_text_classification.py)
- [tests/preprocessors/test_image.py](tests/preprocessors/test_image.py)
- [tests/run_config.yaml](tests/run_config.yaml)

</details>



The Pipeline System provides ModelScope's unified interface for AI model inference across 200+ tasks spanning computer vision, natural language processing, audio, and multi-modal applications. Through the `pipeline()` function, users access models with a consistent API that handles task mapping, model loading, and the three-stage processing pattern: preprocess → forward → postprocess.

## Unified Pipeline Interface

The `pipeline()` function serves as ModelScope's primary entry point, providing a consistent interface regardless of the underlying task, model, or framework. Users can invoke any of the 200+ supported tasks using the same function signature.

### Core Architecture

```mermaid
flowchart TD
    UserCode["`pipeline('image-classification')`"] -->|calls| PipelineFactory["pipeline() in builder.py"]
    
    PipelineFactory -->|1| TaskMapping["Task → Pipeline Mapping"]
    PipelineFactory -->|2| ModelResolution["Model Resolution"]  
    PipelineFactory -->|3| PipelineInstantiation["Pipeline Instantiation"]
    
    TaskMapping -->|uses| DefaultModelForPipeline["DEFAULT_MODEL_FOR_PIPELINE"]
    TaskMapping -->|uses| PipelinesRegistry["PIPELINES Registry"]
    
    subgraph PipelineExecution["Pipeline Execution Flow"]
        direction LR
        RawInput["Raw Input"] --> PreprocessMethod["preprocess()"]
        PreprocessMethod --> ForwardMethod["forward()"]
        ForwardMethod --> PostprocessMethod["postprocess()"]
        PostprocessMethod --> StructuredOutput["Structured Output"]
    end
    
    PipelineInstantiation --> PipelineExecution
```

The system abstracts away complexity through three key mechanisms:

1. **Task-based routing**: Maps task names to appropriate pipeline implementations
2. **Dynamic model loading**: Automatically downloads and loads models from ModelScope Hub
3. **Standardized processing**: Enforces consistent preprocess → forward → postprocess flow

Sources:
- [modelscope/pipelines/builder.py:72-218]()
- [modelscope/metainfo.py:630-822]()
- [modelscope/pipelines/base.py:43-472]()

## Task Mapping and Pipeline Discovery

The pipeline system uses a multi-layered approach to map tasks to concrete implementations:

### Task Definition System

```mermaid
flowchart TD
    Tasks["Tasks in constant.py"] -->|inherits from| CVTasks["CVTasks"]
    Tasks -->|inherits from| NLPTasks["NLPTasks"] 
    Tasks -->|inherits from| AudioTasks["AudioTasks"]
    Tasks -->|inherits from| MultiModalTasks["MultiModalTasks"]
    
    subgraph TaskExamples["Task Examples"]
        CVTask1["`image_classification = 'image-classification'`"]
        CVTask2["`face_detection = 'face-detection'`"]
        NLPTask1["`text_generation = 'text-generation'`"]
        NLPTask2["`named_entity_recognition = 'named-entity-recognition'`"]
    end
    
    CVTasks --> CVTask1
    CVTasks --> CVTask2
    NLPTasks --> NLPTask1 
    NLPTasks --> NLPTask2
```

### Pipeline Registration and Discovery

```mermaid
flowchart TD
    PipelineFunction["`pipeline(task='text-generation')`"] -->|1| GetDefaultInfo["get_default_pipeline_info(task)"]
    
    GetDefaultInfo -->|looks up| DefaultModelMapping["DEFAULT_MODEL_FOR_PIPELINE"]
    GetDefaultInfo -->|falls back to| PipelinesRegistry["PIPELINES.modules[task]"]
    
    subgraph DefaultMapping["DEFAULT_MODEL_FOR_PIPELINE Examples"]
        TextGen["`Tasks.text_generation: (Pipelines.text_generation, 'damo/nlp_palm2.0...')`"]
        ImageClass["`Tasks.image_classification: (Pipelines.sentiment_classification, 'damo/nlp_structbert...')`"]
    end
    
    DefaultModelMapping --> TextGen
    DefaultModelMapping --> ImageClass
    
    subgraph RegistryComponents["PIPELINES Registry"]
        PipelinesRegistry --> ImageClassificationPipeline["ImageClassificationPipeline"]
        PipelinesRegistry --> TextGenerationPipeline["TextGenerationPipeline"] 
        PipelinesRegistry --> LLMPipeline["LLMPipeline"]
    end
    
    GetDefaultInfo -->|returns| PipelineConfig["(pipeline_name, model_repo)"]
    PipelineConfig -->|used by| BuildPipeline["build_pipeline()"]
```

### Pipeline Instantiation Process

The `pipeline()` function in [modelscope/pipelines/builder.py:72-218]() orchestrates the following steps:

1. **Task Resolution**: Maps task name to pipeline implementation
2. **Model Normalization**: Downloads models via `normalize_model_input()` if needed
3. **Component Assembly**: Combines model, preprocessor, and pipeline class
4. **Configuration**: Merges user parameters with defaults

Sources:
- [modelscope/utils/constant.py:320-364]()
- [modelscope/metainfo.py:630-822]()
- [modelscope/pipelines/builder.py:240-257]()
- [modelscope/utils/registry.py:139-173]()

## Three-Stage Processing Pattern

All ModelScope pipelines implement a standardized three-stage processing pattern enforced by the abstract `Pipeline` base class in [modelscope/pipelines/base.py:43-472]().

### Abstract Pipeline Interface

```mermaid
flowchart TD
    BasePipeline["`Pipeline (Abstract Base Class)`"] -->|requires| PreprocessMethod["`preprocess(input, **kwargs) -> Dict[str, Any]`"]
    BasePipeline -->|requires| ForwardMethod["`forward(input, **kwargs) -> Dict[str, Any]`"]
    BasePipeline -->|requires| PostprocessMethod["`postprocess(inputs, **kwargs) -> Dict[str, Any]`"]
    
    subgraph ConcreteImplementations["Concrete Pipeline Examples"]
        ImageMattingPipeline["`ImageMattingPipeline`"] -->|implements| ImagePreprocess["`preprocess(): LoadImage.convert_to_ndarray()`"]
        ImageMattingPipeline -->|implements| ImageForward["`forward(): self._session.run()`"]
        ImageMattingPipeline -->|implements| ImagePostprocess["`postprocess(): return inputs`"]
        
        TextClassificationPipeline["`TextClassificationPipeline`"] -->|implements| TextPreprocess["`preprocess(): tokenizer.encode()`"]
        TextClassificationPipeline -->|implements| TextForward["`forward(): model(**inputs)`"]
        TextClassificationPipeline -->|implements| TextPostprocess["`postprocess(): format scores/labels`"]
    end
```

### Stage Responsibilities

| Stage | Purpose | Typical Operations | Return Type |
|-------|---------|-------------------|-------------|
| **preprocess()** | Transform raw input to model-ready format | Tokenization, image resizing, normalization | `Dict[str, Any]` |
| **forward()** | Execute model inference | Model computation, tensor operations | `Dict[str, Any]` |
| **postprocess()** | Format outputs for user consumption | Score formatting, label mapping, visualization | `Dict[str, Any]` |

### Execution Flow Control

The `Pipeline.__call__()` method in [modelscope/pipelines/base.py:189-241]() orchestrates stage execution:

```mermaid
flowchart TD
    PipelineCall["`pipeline_instance(input)`"] -->|calls| CallMethod["`__call__()`"]
    
    CallMethod -->|1| SanitizeParams["`_sanitize_parameters()`"]
    CallMethod -->|2| CheckInputType["Check input type"]
    
    CheckInputType -->|single| ProcessSingle["`_process_single()`"]
    CheckInputType -->|list| ProcessList["`process list/batch`"]
    CheckInputType -->|MsDataset| ProcessIterator["`_process_iterator()`"]
    
    subgraph SingleProcessFlow["`_process_single()` Implementation"]
        direction LR
        CallPreprocess["`self.preprocess(input, **preprocess_params)`"] 
        CallForward["`self.forward(preprocessed, **forward_params)`"]
        CallPostprocess["`self.postprocess(forward_output, **postprocess_params)`"]
        
        CallPreprocess --> CallForward
        CallForward --> CallPostprocess
    end
    
    ProcessSingle --> SingleProcessFlow
```

Sources:
- [modelscope/pipelines/base.py:43-472]()
- [modelscope/pipelines/cv/image_matting_pipeline.py:28-69]()
- [modelscope/pipelines/base.py:189-241]()

## Input Processing and Batch Handling

The pipeline system supports multiple input formats and optimizes processing through intelligent batching:

### Input Type Handling

```mermaid
flowchart TD
    PipelineInput["`pipeline(input)`"] -->|calls| CheckInputType["`_check_input_type()`"]
    
    CheckInputType -->|single| SingleInput["Single Input Processing"]
    CheckInputType -->|list| ListInput["List Input Processing"] 
    CheckInputType -->|MsDataset| DatasetInput["Dataset Input Processing"]
    
    subgraph SingleProcessing["Single Input: `_process_single()`"]
        SinglePreprocess["`preprocess(input)`"]
        SingleForward["`forward(preprocessed)`"]
        SinglePostprocess["`postprocess(output)`"]
        
        SinglePreprocess --> SingleForward --> SinglePostprocess
    end
    
    subgraph ListProcessing["List Input Handling"]
        CheckBatchSize["Check batch_size parameter"]
        CheckBatchSize -->|None| MapSingle["`map(_process_single, inputs)`"]
        CheckBatchSize -->|specified| BatchProcess["`_process_batch()`"]
    end
    
    subgraph DatasetProcessing["Dataset Input: `_process_iterator()`"]
        IterateDataset["Iterate through dataset"]
        ApplySingle["Apply `_process_single()` to each"]
        YieldResults["Yield results as generator"]
        
        IterateDataset --> ApplySingle --> YieldResults
    end
    
    SingleInput --> SingleProcessing
    ListInput --> ListProcessing
    DatasetInput --> DatasetProcessing
```

### Batch Processing Optimization

For list inputs with specified `batch_size`, the system in [modelscope/pipelines/base.py:282-327]() implements efficient batching:

1. **Batch Assembly**: Groups inputs into batches
2. **Collective Preprocessing**: Processes entire batch through `preprocess()`
3. **Batched Inference**: Single `forward()` call for entire batch
4. **Individual Postprocessing**: Applies `postprocess()` to each output

### Parameter Distribution

The `_sanitize_parameters()` method distributes pipeline parameters across processing stages:

```mermaid
flowchart LR
    PipelineParams["`**pipeline_parameters`"] -->|input to| SanitizeMethod["`_sanitize_parameters()`"]
    
    SanitizeMethod -->|returns| PreprocessParams["`preprocess_params`"]
    SanitizeMethod -->|returns| ForwardParams["`forward_params`"] 
    SanitizeMethod -->|returns| PostprocessParams["`postprocess_params`"]
    
    PreprocessParams -->|passed to| PreprocessStage["`preprocess(**preprocess_params)`"]
    ForwardParams -->|passed to| ForwardStage["`forward(**forward_params)`"]
    PostprocessParams -->|passed to| PostprocessStage["`postprocess(**postprocess_params)`"]
```

Sources:
- [modelscope/pipelines/base.py:189-327]()
- [modelscope/pipelines/base.py:230-241]()
- [modelscope/pipelines/base.py:282-327]()

## Standardized Input and Output Schemas

ModelScope enforces consistent input and output formats across all pipeline implementations through schema definitions.

### Input Type System

The `TASK_INPUTS` dictionary in [modelscope/pipeline_inputs.py:84-553]() defines expected input formats for each task:

```mermaid
flowchart TD
    TaskInputs["`TASK_INPUTS`"] -->|maps to| InputTypes["Input Type Definitions"]
    
    subgraph InputTypes["Input Type Categories"]
        SimpleTypes["`InputType.IMAGE`<br/>`InputType.TEXT`<br/>`InputType.AUDIO`"]
        TupleTypes["`(InputType.TEXT, InputType.TEXT)`<br/>for sentence pairs"]
        DictTypes["`{'image': InputType.IMAGE, 'text': InputType.TEXT}`<br/>for multi-modal"]
        ListTypes["`[InputType.TEXT, {...}]`<br/>multiple formats"]
    end
    
    subgraph ExampleMappings["Task Input Examples"]
        ImageClass["`Tasks.image_classification: InputType.IMAGE`"]
        TextGen["`Tasks.text_generation: InputType.TEXT`"]
        VQA["`Tasks.visual_question_answering: {'image': InputType.IMAGE, 'text': InputType.TEXT}`"]
        SentSim["`Tasks.sentence_similarity: [(InputType.TEXT, InputType.TEXT), {...}]`"]
    end
    
    InputTypes --> ExampleMappings
```

### Output Schema System

The `TASK_OUTPUTS` system in [modelscope/outputs/outputs.py:446-892]() standardizes output formats:

| Task Category | Output Keys | Example Format |
|---------------|-------------|----------------|
| **Classification** | `SCORES`, `LABELS` | `{"scores": [0.9, 0.1], "labels": ["cat", "dog"]}` |
| **Detection** | `SCORES`, `LABELS`, `BOXES` | `{"scores": [...], "labels": [...], "boxes": [...]}` |
| **Generation** | `TEXT`, `OUTPUT_IMG` | `{"text": "Generated content"}` |
| **Embedding** | `TEXT_EMBEDDING`, `IMG_EMBEDDING` | `{"text_embedding": np.array([...])}` |

### Input Validation

The `check_input_type()` function in [modelscope/pipeline_inputs.py:73-82]() validates inputs against expected schemas:

```mermaid
flowchart LR
    UserInput["User Input"] -->|validated by| CheckInputType["`check_input_type(input_type, input)`"]
    
    CheckInputType -->|uses| InputTypeMapping["`INPUT_TYPE = { InputType.IMAGE: (str, np.ndarray, Image.Image), ... }`"]
    
    CheckInputType -->|success| ValidInput["Valid Input"]
    CheckInputType -->|failure| TypeError["AssertionError with type info"]
```

Sources:
- [modelscope/pipeline_inputs.py:84-553]()
- [modelscope/outputs/outputs.py:446-892]()
- [modelscope/pipeline_inputs.py:26-82]()
- [modelscope/outputs/outputs.py:12-141]()

## Domain-Specific Pipeline Implementations

ModelScope organizes pipeline implementations by domain, with each domain providing specialized processing for its respective tasks.

### Pipeline Organization by Domain

```mermaid
flowchart TD
    PipelineBase["`Pipeline (base class)`"] -->|inherited by| DomainPipelines["Domain-Specific Pipelines"]
    
    subgraph CVPipelines["`modelscope.pipelines.cv`"]
        ImageMattingPipeline["`ImageMattingPipeline`"]
        GeneralImageClassificationPipeline["`GeneralImageClassificationPipeline`"] 
        FaceDetectionPipeline["`FaceDetectionPipeline`"]
        ImageInstanceSegmentationPipeline["`ImageInstanceSegmentationPipeline`"]
    end
    
    subgraph NLPPipelines["`modelscope.pipelines.nlp`"]
        TextClassificationPipeline["`TextClassificationPipeline`"]
        TextGenerationPipeline["`TextGenerationPipeline`"]
        TokenClassificationPipeline["`TokenClassificationPipeline`"]
        LLMPipeline["`LLMPipeline`"]
    end
    
    subgraph AudioPipelines["`modelscope.pipelines.audio`"]
        AutomaticSpeechRecognitionPipeline["`AutomaticSpeechRecognitionPipeline`"]
        TextToSpeechPipeline["`TextToSpeechPipeline`"]
        SpeakerVerificationPipeline["`SpeakerVerificationPipeline`"]
    end
    
    subgraph MultiModalPipelines["`modelscope.pipelines.multi_modal`"]
        TextToImageSynthesisPipeline["`TextToImageSynthesisPipeline`"]
        ImageCaptioningPipeline["`ImageCaptioningPipeline`"]
        VisualQuestionAnsweringPipeline["`VisualQuestionAnsweringPipeline`"]
    end
    
    DomainPipelines --> CVPipelines
    DomainPipelines --> NLPPipelines
    DomainPipelines --> AudioPipelines
    DomainPipelines --> MultiModalPipelines
```

### Pipeline Registration System

Each pipeline implementation registers itself with the `PIPELINES` registry using decorators:

```mermaid
flowchart LR
    PipelineClass["`@PIPELINES.register_module(Tasks.portrait_matting, module_name=Pipelines.portrait_matting)`"] -->|registers| PipelinesRegistry["`PIPELINES Registry`"]
    
    PipelineClass2["`@PIPELINES.register_module(Tasks.text_generation, module_name=Pipelines.text_generation)`"] -->|registers| PipelinesRegistry
    
    subgraph RegistryStructure["Registry Structure"]
        PipelinesRegistry -->|task mapping| TaskKeys["`PIPELINES.modules[task_name]`"]
        TaskKeys -->|contains| ModuleDict["`{module_name: PipelineClass}`"]
    end
    
    RegistryStructure -->|used by| PipelineBuilder["`build_pipeline()`"]
```

### Task Coverage Statistics

| Domain | Pipeline Count | Example Tasks |
|--------|----------------|---------------|
| **Computer Vision** | 100+ | image-classification, face-detection, image-matting, object-detection |
| **NLP** | 50+ | text-generation, named-entity-recognition, sentiment-analysis, translation |
| **Audio** | 20+ | automatic-speech-recognition, text-to-speech, speaker-verification |
| **Multi-Modal** | 25+ | image-captioning, visual-question-answering, text-to-image-synthesis |

Sources:
- [modelscope/pipelines/cv/__init__.py:129-317]()
- [modelscope/pipelines/nlp/__init__.py:54-134]()
- [modelscope/metainfo.py:298-624]()
- [modelscope/pipelines/builder.py:21-22]()

## Framework and Device Management

The pipeline system supports multiple deep learning frameworks and handles device placement automatically.

### Framework Detection and Support

```mermaid
flowchart TD
    PipelineInit["`Pipeline.__init__()`"] -->|calls| GetFramework["`_get_framework()`"]
    
    GetFramework -->|reads| ModelConfig["`ModelFile.CONFIGURATION`"]
    ModelConfig -->|contains| FrameworkInfo["`cfg.framework`"]
    
    FrameworkInfo -->|PyTorch| TorchPath["`Frameworks.torch`"]
    FrameworkInfo -->|TensorFlow| TFPath["`Frameworks.tf`"]
    
    subgraph ExecutionContext["Framework-Specific Execution"]
        TorchPath -->|enables| TorchNoGrad["`with torch.no_grad():`"]
        TorchPath -->|enables| TorchCollate["`self._collate_fn()`"]
        
        TFPath -->|direct| TFForward["`self.forward()`"]
    end
```

### Device Placement Strategy

The `device_placement` context manager in [modelscope/utils/device.py]() handles cross-framework device management:

```mermaid
flowchart LR
    DeviceRequest["`device='gpu'`"] -->|processed by| DevicePlacement["`device_placement(framework, device_name)`"]
    
    DevicePlacement -->|PyTorch| TorchGPU["`torch.cuda.is_available()`"]
    DevicePlacement -->|TensorFlow| TFGPU["`tf.config.list_physical_devices('GPU')`"]
    
    TorchGPU -->|available| TorchCUDA["`model.cuda()`"]
    TorchGPU -->|unavailable| TorchCPU["`model.cpu() + warning`"]
    
    TFGPU -->|available| TFGPUConfig["`tf.config.experimental.set_memory_growth()`"]
    TFGPU -->|unavailable| TFCPUFallback["CPU fallback"]
```

### Memory and Resource Management

The pipeline execution in [modelscope/pipelines/base.py:257-268]() implements resource-aware processing:

- **PyTorch**: Uses `torch.no_grad()` context for inference-only execution
- **TensorFlow**: Configures GPU memory growth to prevent allocation issues  
- **Batch Processing**: Automatically manages memory for variable batch sizes
- **Model Loading**: Lazy loading and caching to minimize memory footprint

Sources:
- [modelscope/pipelines/base.py:171-188]()
- [modelscope/pipelines/base.py:257-268]()
- [modelscope/utils/constant.py:501-505]()

## Pipeline Extension and Customization

The pipeline system supports extensibility through custom implementations and parameter routing.

### Creating Custom Pipelines

To implement a custom pipeline, inherit from the `Pipeline` base class and register with the `PIPELINES` registry:

```mermaid
flowchart TD
    CustomPipeline["`class CustomPipeline(Pipeline)`"] -->|implements| RequiredMethods["Required Methods"]
    
    subgraph RequiredMethods["Required Abstract Methods"]
        PreprocessImpl["`def preprocess(self, input, **kwargs)`"]
        ForwardImpl["`def forward(self, input, **kwargs)`"] 
        PostprocessImpl["`def postprocess(self, inputs, **kwargs)`"]
    end
    
    CustomPipeline -->|decorated with| RegisterDecorator["`@PIPELINES.register_module(Tasks.custom_task, module_name='custom-pipeline')`"]
    
    RegisterDecorator -->|adds to| PipelinesRegistry["`PIPELINES Registry`"]
    
    subgraph OptionalOverrides["Optional Overrides"]
        SanitizeParams["`def _sanitize_parameters(self, **kwargs)`"]
        CheckInputs["`def _check_input(self, input)`"]
        Collate["`def _collate_fn(self, inputs)`"]
    end
    
    CustomPipeline -->|may override| OptionalOverrides
```

### Parameter Routing Mechanism

The `_sanitize_parameters()` method in [modelscope/pipelines/base.py:230-241]() distributes pipeline parameters across processing stages:

```mermaid
flowchart LR
    PipelineCall["`pipeline(input, param1=value1, param2=value2)`"] -->|kwargs| SanitizeMethod["`_sanitize_parameters(**kwargs)`"]
    
    SanitizeMethod -->|returns tuple| ParameterSplit["(preprocess_params, forward_params, postprocess_params)"]
    
    subgraph DefaultBehavior["Default Implementation"]
        DefaultSanitize["`return {}, {}, pipeline_parameters`"]
        DefaultSanitize -->|all params to| PostprocessStage["postprocess() stage"]
    end
    
    subgraph CustomBehavior["Custom Implementation Example"]
        CustomSanitize["`if 'temperature' in kwargs: forward_params['temperature'] = kwargs.pop('temperature')`"]
        CustomSanitize -->|specific routing| StageSpecificParams["Stage-specific parameters"]
    end
    
    SanitizeMethod -->|default| DefaultBehavior
    SanitizeMethod -->|overridden| CustomBehavior
```

### Example Custom Pipeline Implementation

A specialized pipeline might implement custom parameter handling:

| Method | Responsibility | Custom Logic Example |
|--------|----------------|---------------------|
| `preprocess()` | Input transformation | Custom tokenization, image augmentation |
| `forward()` | Model execution | Custom inference logic, ensemble methods |
| `postprocess()` | Output formatting | Custom visualization, filtering, ranking |
| `_sanitize_parameters()` | Parameter routing | Route temperature to forward, filters to postprocess |

Sources:
- [modelscope/pipelines/base.py:230-241]()
- [modelscope/pipelines/builder.py:21-22]()
- [modelscope/utils/registry.py:139-173]()

## Creating Custom Pipelines

To create a custom pipeline, you need to:

1. Define a class that inherits from `Pipeline`
2. Implement the required methods: `preprocess`, `forward`, and `postprocess`
3. Register the pipeline with the `PIPELINES` registry

```python
from modelscope.pipelines.base import Pipeline
from modelscope.pipelines.builder import PIPELINES
from modelscope.utils.constant import Tasks

@PIPELINES.register_module(group_key=Tasks.custom_task, module_name='custom-pipeline')
class CustomPipeline(Pipeline):
    def __init__(self, model, preprocessor=None, **kwargs):
        super().__init__(model=model, preprocessor=preprocessor, **kwargs)
        
    def preprocess(self, input, **kwargs):
        # Transform input
        return processed_input
        
    def forward(self, input, **kwargs):
        # Run model
        return model_output
        
    def postprocess(self, inputs, **kwargs):
        # Format output
        return final_result
```

Sources:
- [modelscope/pipelines/builder.py:25-56](modelscope/pipelines/builder.py)
- [tests/pipelines/test_base.py:22-72](tests/pipelines/test_base.py)

## Advanced Pipeline Features

The pipeline system includes sophisticated features for production deployment and optimization.

### Intelligent Batching System

The batching implementation in [modelscope/pipelines/base.py:282-327]() optimizes throughput while maintaining individual result integrity:

```mermaid
flowchart TD
    ListInput["`pipeline([input1, input2, ...], batch_size=4)`"] -->|triggers| BatchProcess["`_process_batch()`"]
    
    subgraph BatchingSteps["Batching Process"]
        Step1["`1. Individual preprocess(): [preprocessed1, preprocessed2, ...]`"]
        Step2["`2. Batch collation: batch_input = collate_fn(preprocessed_list)`"]
        Step3["`3. Single forward(): batch_output = forward(batch_input)`"]
        Step4["`4. Output unbatching: [output1, output2, ...] = unbatch(batch_output)`"]
        Step5["`5. Individual postprocess(): [result1, result2, ...]`"]
        
        Step1 --> Step2 --> Step3 --> Step4 --> Step5
    end
    
    BatchProcess --> BatchingSteps
    
    subgraph CollationSupport["Collation Support"]
        AutoCollate["`self._auto_collate = True`"]
        CollateFn["`self._collate_fn()`"] 
        TensorStacking["Tensor stacking/padding"]
        
        AutoCollate -->|enables| CollateFn
        CollateFn -->|implements| TensorStacking
    end
```

### Dataset Integration and Streaming

For large-scale processing, pipelines integrate with `MsDataset` for memory-efficient streaming:

```mermaid
flowchart LR
    MsDataset["`MsDataset.load()`"] -->|input to| PipelineCall["`pipeline(dataset)`"]
    
    PipelineCall -->|calls| ProcessIterator["`_process_iterator()`"]
    
    ProcessIterator -->|yields| StreamingResults["Generator[Dict[str, Any]]"]
    
    subgraph StreamingBenefits["Streaming Benefits"]
        MemoryEfficient["Memory-efficient processing"]
        LazyEvaluation["Lazy evaluation"]
        LargeDatasets["Support for datasets > RAM"]
    end
    
    StreamingResults --> StreamingBenefits
```

### Error Handling and Robustness

The pipeline system implements comprehensive error handling:

| Error Category | Handling Strategy | Implementation |
|----------------|------------------|----------------|
| **Invalid Input Types** | Type validation with descriptive errors | `check_input_type()` in pipeline_inputs.py |
| **Model Loading Failures** | Automatic fallback and retry logic | `normalize_model_input()` in builder.py |
| **GPU Memory Issues** | Automatic CPU fallback | `device_placement()` context manager |
| **Framework Incompatibility** | Multi-framework support detection | `_get_framework()` method |

Sources:
- [modelscope/pipelines/base.py:282-327]()
- [modelscope/pipelines/base.py:328-357]()
- [modelscope/msdatasets/__init__.py]()

## Integration with Core ModelScope Systems

The pipeline system serves as the integration point for multiple ModelScope subsystems, orchestrating their interaction for end-to-end inference.

### Component Ecosystem Integration

```mermaid
flowchart TD
    PipelineFactory["`pipeline() function`"] -->|instantiates| PipelineInstance["`Pipeline Instance`"]
    
    subgraph PipelineComponents["Pipeline Dependencies"]
        ModelComponent["`Model (from models subsystem)`"]
        PreprocessorComponent["`Preprocessor (from preprocessors subsystem)`"]
        DeviceManager["`Device Management (utils.device)`"]
        Registry["`Registry System (utils.registry)`"]
    end
    
    PipelineInstance -->|uses| ModelComponent
    PipelineInstance -->|uses| PreprocessorComponent
    PipelineInstance -->|uses| DeviceManager
    
    subgraph ModelSubsystem["Model Subsystem Integration"]
        HubIntegration["`ModelScope Hub (hub.snapshot_download)`"]
        ModelLoader["`Model.from_pretrained()`"]
        ConfigReader["`read_config()`"]
        
        ModelComponent -->|loaded via| ModelLoader
        ModelLoader -->|downloads from| HubIntegration
        ModelLoader -->|configured by| ConfigReader
    end
    
    subgraph PreprocessorSubsystem["Preprocessor Subsystem Integration"]  
        PreprocessorRegistry["`PREPROCESSORS Registry`"]
        TaskPreprocessors["`Task-specific Preprocessors`"]
        BuildPreprocessor["`build_preprocessor()`"]
        
        PreprocessorComponent -->|built via| BuildPreprocessor
        BuildPreprocessor -->|uses| PreprocessorRegistry
        PreprocessorRegistry -->|contains| TaskPreprocessors
    end
    
    Registry -->|manages| PreprocessorRegistry
```

### Unified Configuration System

The pipeline system leverages ModelScope's configuration management for seamless component integration:

```mermaid
flowchart LR
    ModelConfig["`configuration.json`"] -->|read by| ConfigSystem["`Config System`"]
    
    ConfigSystem -->|provides| PipelineConfig["`pipeline: {type: 'custom-pipeline'}`"]
    ConfigSystem -->|provides| ModelConfig2["`model: {type: 'bert'}`"]
    ConfigSystem -->|provides| PreprocessorConfig["`preprocessor: {type: 'bert-tokenizer'}`"]
    
    subgraph AutomaticWiring["Automatic Component Wiring"]
        PipelineConfig -->|used by| PipelineBuilder["`build_pipeline()`"]
        ModelConfig2 -->|used by| ModelBuilder["`Model.from_pretrained()`"]
        PreprocessorConfig -->|used by| PreprocessorBuilder["`build_preprocessor()`"]
    end
    
    AutomaticWiring -->|creates| IntegratedPipeline["`Fully Configured Pipeline`"]
```

### Cross-System Data Flow

The pipeline execution coordinates data flow across ModelScope subsystems:

| Stage | System Integration | Data Flow |
|-------|------------------|-----------|
| **Input Validation** | pipeline_inputs.py → Input type checking | Raw input → Validated input |
| **Preprocessing** | preprocessors → Task-specific transformation | Validated input → Model-ready tensors |
| **Model Inference** | models → Framework-specific execution | Tensors → Raw model outputs |
| **Output Formatting** | outputs → Standardized result schemas | Raw outputs → User-friendly results |
| **Device Management** | utils.device → Cross-framework device handling | Automatic GPU/CPU placement |

Sources:
- [modelscope/pipelines/base.py:97-125]()
- [modelscope/preprocessors/__init__.py:54-129]()
- [modelscope/hub/snapshot_download.py]()
- [modelscope/utils/config.py]()

## Handling Multiple Frameworks

The Pipeline system is framework-agnostic and supports both PyTorch and TensorFlow models:

```python
def _get_framework(self) -> str:
    frameworks = []
    for m in self.models:
        if isinstance(m, str):
            model_dir = m
        else:
            model_dir = m.model_dir
        cfg_file = osp.join(model_dir, ModelFile.CONFIGURATION)
        cfg = Config.from_file(cfg_file)
        frameworks.append(cfg.framework)
    if not all(x == frameworks[0] for x in frameworks):
        logger.warning(
            f'got multiple models, but they are in different frameworks {frameworks}'
        )
        return None

    return frameworks[0]
```

The execution path is adjusted based on the detected framework:

```python
with device_placement(self.framework, self.device_name):
    if self.framework == Frameworks.torch:
        with torch.no_grad():
            if self._auto_collate:
                out = self._collate_fn(out)
            out = self.forward(out, **forward_params)
    else:
        out = self.forward(out, **forward_params)
```

Sources:
- [modelscope/pipelines/base.py:171-188](modelscope/pipelines/base.py)
- [modelscope/pipelines/base.py:257-264](modelscope/pipelines/base.py)

## Relations with Training System

While pipelines are primarily for inference, they relate to the training system:

```mermaid
flowchart LR
    subgraph Training ["Training System"]
        Trainer["EpochBasedTrainer"]
        TrainerHooks["Trainer Hooks"]
        Evaluator["Evaluation"]
    end
    
    subgraph Inference ["Inference System"]
        Pipeline["Pipeline"]
        Model["Model"]
        Preprocessor["Preprocessor"]
    end
    
    Trainer -->|trains| Model
    Pipeline -->|uses| Model
    Pipeline -->|uses| Preprocessor
    Trainer -->|uses| Preprocessor
    Evaluator -->|can use| Pipeline
```

The training system can use pipelines for evaluation, and both systems share models and preprocessors.

Sources:
- [modelscope/trainers/trainer.py:1-594](modelscope/trainers/trainer.py)

## Conclusion

The Pipeline System serves as the primary abstraction for model inference in ModelScope. It provides:

1. A consistent interface for working with different models and tasks
2. End-to-end handling of preprocessing, inference, and postprocessing
3. Support for various input types and batch processing
4. Device management for optimal performance
5. Extensibility through custom pipeline implementations

For information about different task-specific pipeline implementations, see the domain-specific pages for [NLP Pipelines](#6), [Computer Vision Pipelines](#7), [Audio Processing](#8), and [Multi-Modal Tasks](#9).

---

# Page: Models and Backbones

# Models and Backbones

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/metrics/text_generation_metric.py](modelscope/metrics/text_generation_metric.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/multi_modal/__init__.py](modelscope/models/multi_modal/__init__.py)
- [modelscope/models/multi_modal/mplug/__init__.py](modelscope/models/multi_modal/mplug/__init__.py)
- [modelscope/models/multi_modal/mplug/configuration_mplug.py](modelscope/models/multi_modal/mplug/configuration_mplug.py)
- [modelscope/models/multi_modal/mplug/modeling_mplug.py](modelscope/models/multi_modal/mplug/modeling_mplug.py)
- [modelscope/models/multi_modal/mplug/mvit.py](modelscope/models/multi_modal/mplug/mvit.py)
- [modelscope/models/multi_modal/mplug_for_all_tasks.py](modelscope/models/multi_modal/mplug_for_all_tasks.py)
- [modelscope/models/multi_modal/ofa/utils/constant.py](modelscope/models/multi_modal/ofa/utils/constant.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/multi_modal/__init__.py](modelscope/pipelines/multi_modal/__init__.py)
- [modelscope/pipelines/multi_modal/image_captioning_pipeline.py](modelscope/pipelines/multi_modal/image_captioning_pipeline.py)
- [modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py](modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_entailment_pipeline.py](modelscope/pipelines/multi_modal/visual_entailment_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_grounding_pipeline.py](modelscope/pipelines/multi_modal/visual_grounding_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py](modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/pipelines/nlp/summarization_pipeline.py](modelscope/pipelines/nlp/summarization_pipeline.py)
- [modelscope/pipelines/nlp/text_classification_pipeline.py](modelscope/pipelines/nlp/text_classification_pipeline.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/preprocessors/ofa/__init__.py](modelscope/preprocessors/ofa/__init__.py)
- [modelscope/trainers/multi_modal/__init__.py](modelscope/trainers/multi_modal/__init__.py)
- [modelscope/trainers/multi_modal/mplug/__init__.py](modelscope/trainers/multi_modal/mplug/__init__.py)
- [modelscope/trainers/multi_modal/mplug/mplug_trainer.py](modelscope/trainers/multi_modal/mplug/mplug_trainer.py)
- [modelscope/utils/chinese_utils.py](modelscope/utils/chinese_utils.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/run_config.yaml](tests/run_config.yaml)
- [tests/trainers/test_finetune_mplug.py](tests/trainers/test_finetune_mplug.py)
- [tests/trainers/test_finetune_text_generation.py](tests/trainers/test_finetune_text_generation.py)

</details>



This page documents ModelScope's model architecture, loading mechanisms, and the various backbone implementations across computer vision, natural language processing, audio, and multi-modal domains. It covers the base model interfaces, model categorization system, and how models integrate with the pipeline framework.

For information about pipeline execution and task routing, see [Pipeline System](#2.2). For details about model training, see [Training System](#5).

## Model Architecture Overview

ModelScope implements a hierarchical model system with standardized interfaces for loading, inference, and integration across different AI domains. The architecture centers around the `Model` base class and provides specialized implementations for different frameworks and modalities.

```mermaid
graph TB
    subgraph "Base Model Layer"
        Model["Model<br/>(base class)"]
        TorchModel["TorchModel<br/>(PyTorch models)"]
    end
    
    subgraph "Domain-Specific Models"
        CVModels["Computer Vision Models<br/>- image_classification<br/>- object_detection<br/>- image_segmentation"]
        NLPModels["NLP Models<br/>- bert<br/>- gpt<br/>- transformer variants"]
        AudioModels["Audio Models<br/>- speech recognition<br/>- speaker verification<br/>- TTS"]
        MultiModal["Multi-Modal Models<br/>- ofa<br/>- mplug<br/>- clip"]
    end
    
    subgraph "Model Loading System"
        ModelBuilder["build_from_cfg()"]
        Normalize["normalize_model_input()"]
        SnapshotDownload["snapshot_download()"]
    end
    
    subgraph "Integration Layer"
        PipelineBuilder["Pipeline Builder"]
        Registry["MODELS Registry"]
        Config["Configuration"]
    end
    
    Model --> TorchModel
    TorchModel --> CVModels
    TorchModel --> NLPModels
    TorchModel --> AudioModels
    TorchModel --> MultiModal
    
    ModelBuilder --> Model
    Normalize --> SnapshotDownload
    SnapshotDownload --> Config
    
    Registry --> ModelBuilder
    PipelineBuilder --> ModelBuilder
    
    style Model fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style TorchModel fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [modelscope/models/base.py](), [modelscope/pipelines/builder.py:25-54](), [modelscope/metainfo.py:5-261]()

## Model Loading and Initialization

ModelScope provides a unified model loading system that handles both local and remote models through the `Model.from_pretrained()` interface and the pipeline builder's `normalize_model_input()` function.

```mermaid
graph TD
    subgraph "Model Input Sources"
        LocalPath["Local Model Path"]
        ModelID["ModelScope Hub ID"]
        HFModel["HuggingFace Model"]
        ModelObj["Model Object"]
    end
    
    subgraph "Normalization Process"
        NormalizeInput["normalize_model_input()"]
        CheckPath["is_official_hub_path()"]
        SnapshotDL["snapshot_download()"]
        PluginReg["register_plugins_repo()"]
    end
    
    subgraph "Model Instantiation"
        ReadConfig["read_config()"]
        BuildModel["Model.from_pretrained()"]
        LoadWeights["Load Model Weights"]
        SetupDevice["Device Placement"]
    end
    
    subgraph "Pipeline Integration"
        PipelineProps["pipeline_props"]
        ConfigMerge["Configuration Merge"]
        TaskMapping["Task-Model Mapping"]
    end
    
    LocalPath --> NormalizeInput
    ModelID --> NormalizeInput
    HFModel --> NormalizeInput
    ModelObj --> NormalizeInput
    
    NormalizeInput --> CheckPath
    CheckPath --> SnapshotDL
    SnapshotDL --> PluginReg
    PluginReg --> ReadConfig
    
    ReadConfig --> BuildModel
    BuildModel --> LoadWeights
    LoadWeights --> SetupDevice
    
    SetupDevice --> PipelineProps
    PipelineProps --> ConfigMerge
    ConfigMerge --> TaskMapping
    
    style NormalizeInput fill:#fff3e0,stroke:#f57f17,stroke-width:3px
    style BuildModel fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [modelscope/pipelines/builder.py:25-54](), [modelscope/pipelines/builder.py:117-169](), [modelscope/hub/snapshot_download.py]()

## Model Categories and Registry System

ModelScope organizes models into hierarchical categories defined in the `Models` class, with each category containing specific model implementations registered through the `MODELS` registry.

### Model Categories

| Category | Example Models | Purpose |
|----------|----------------|---------|
| **Vision Models** | `detection`, `classification`, `segmentation` | Computer vision tasks |
| **NLP Models** | `bert`, `palm`, `gpt2`, `llama` | Natural language processing |
| **Audio Models** | `sambert_hifigan`, `funasr`, `speaker_verification` | Speech and audio processing |
| **Multi-Modal** | `ofa`, `mplug`, `clip`, `diffusion` | Cross-modal understanding |
| **Science Models** | `unifold` | Scientific computing applications |

The model registry system uses the `@MODELS.register_module()` decorator to associate model implementations with tasks and names:

```python
@MODELS.register_module(Tasks.image_classification, module_name=Models.bert)
class BertForSequenceClassification(TorchModel):
    # Model implementation
```

Sources: [modelscope/metainfo.py:5-261](), [modelscope/models/builder.py](), [modelscope/models/nlp/__init__.py:17-21]()

## Model Output Standardization

ModelScope defines standardized output formats through the `OutputKeys` class, ensuring consistent interfaces across different model types and tasks.

```mermaid
graph LR
    subgraph "Input Processing"
        RawInput["Raw Input Data"]
        Preprocessor["Preprocessor"]
        ProcessedInput["Processed Input"]
    end
    
    subgraph "Model Inference"
        ModelForward["model.forward()"]
        TaskSpecific["Task-Specific Logic"]
        RawOutput["Raw Model Output"]
    end
    
    subgraph "Output Standardization"
        OutputKeys["OutputKeys Mapping"]
        StandardFormat["Standardized Output"]
        TaskOutputs["TASK_OUTPUTS Schema"]
    end
    
    subgraph "Common Output Types"
        LOGITS["LOGITS<br/>(classification scores)"]
        BOXES["BOXES<br/>(bounding boxes)"]
        MASKS["MASKS<br/>(segmentation masks)"]
        TEXT["TEXT<br/>(generated text)"]
        EMBEDDING["EMBEDDING<br/>(feature vectors)"]
    end
    
    RawInput --> Preprocessor
    Preprocessor --> ProcessedInput
    ProcessedInput --> ModelForward
    
    ModelForward --> TaskSpecific
    TaskSpecific --> RawOutput
    RawOutput --> OutputKeys
    
    OutputKeys --> StandardFormat
    StandardFormat --> TaskOutputs
    
    TaskOutputs --> LOGITS
    TaskOutputs --> BOXES
    TaskOutputs --> MASKS
    TaskOutputs --> TEXT
    TaskOutputs --> EMBEDDING
    
    style OutputKeys fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style StandardFormat fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

### Key Output Types

- **`OutputKeys.LOGITS`**: Classification scores and probability distributions
- **`OutputKeys.BOXES`**: Bounding box coordinates for object detection
- **`OutputKeys.MASKS`**: Segmentation masks and spatial annotations  
- **`OutputKeys.TEXT`**: Generated text and captions
- **`OutputKeys.EMBEDDING`**: Feature vectors and representations

Sources: [modelscope/outputs/outputs.py:12-77](), [modelscope/outputs/outputs.py:446-1207]()

## Domain-Specific Model Implementations

### Computer Vision Models

ModelScope provides extensive computer vision model support through the `models/cv/` module hierarchy:

```mermaid
graph TB
    subgraph "CV Model Categories"
        Classification["Image Classification<br/>- ResNet variants<br/>- Vision Transformers<br/>- EfficientNet"]
        Detection["Object Detection<br/>- YOLO series<br/>- DETR<br/>- Faster R-CNN"]
        Segmentation["Segmentation<br/>- Semantic segmentation<br/>- Instance segmentation<br/>- Panoptic segmentation"]
        Generation["Image Generation<br/>- Diffusion models<br/>- GANs<br/>- Style transfer"]
    end
    
    subgraph "Specialized Tasks"
        FaceModels["Face Analysis<br/>- Face detection<br/>- Face recognition<br/>- Expression analysis"]
        OCRModels["OCR Models<br/>- Text detection<br/>- Text recognition<br/>- Document analysis"]
        VideoModels["Video Analysis<br/>- Action recognition<br/>- Object tracking<br/>- Temporal modeling"]
    end
    
    subgraph "3D and Advanced"
        ThreeDModels["3D Models<br/>- NeRF<br/>- 3D reconstruction<br/>- Point clouds"]
        MedicalModels["Medical Imaging<br/>- Specialized analysis<br/>- Domain adaptation"]
    end
    
    Classification --> FaceModels
    Detection --> OCRModels
    Segmentation --> VideoModels
    Generation --> ThreeDModels
    VideoModels --> MedicalModels
```

Sources: [modelscope/models/cv/__init__.py](), [modelscope/pipelines/cv/__init__.py:6-127]()

### Natural Language Processing Models

The NLP model ecosystem spans from traditional transformers to large language models:

| Model Family | Examples | Key Features |
|--------------|----------|--------------|
| **BERT variants** | `bert`, `structbert`, `deberta_v2` | Encoder-only, bidirectional |
| **GPT family** | `gpt2`, `gpt3`, `gpt_moe` | Decoder-only, autoregressive |
| **T5/Encoder-Decoder** | `T5`, `bart` | Sequence-to-sequence tasks |
| **Large Language Models** | `llama`, `llama2`, `chatglm`, `qwen` | Conversational and generation |
| **Specialized Models** | `translation`, `sentiment`, `NER` | Task-specific architectures |

Sources: [modelscope/models/nlp/__init__.py:6-82](), [modelscope/pipelines/nlp/__init__.py:6-51]()

### Multi-Modal Models

Multi-modal models bridge different data modalities with unified architectures:

```mermaid
graph LR
    subgraph "Input Modalities"
        ImageInput["Image Input"]
        TextInput["Text Input"]
        AudioInput["Audio Input"]
        VideoInput["Video Input"]
    end
    
    subgraph "Multi-Modal Architectures"
        OFA["OFA (One For All)<br/>- Unified architecture<br/>- Multiple tasks"]
        MPlug["MPlug<br/>- Vision-language<br/>- Understanding & generation"]
        CLIP["CLIP<br/>- Image-text embedding<br/>- Zero-shot classification"]
        Diffusion["Diffusion Models<br/>- Text-to-image<br/>- Controllable generation"]
    end
    
    subgraph "Output Capabilities"
        VQA["Visual QA"]
        Captioning["Image Captioning"]
        Retrieval["Cross-modal Retrieval"]
        Generation["Content Generation"]
    end
    
    ImageInput --> OFA
    TextInput --> OFA
    ImageInput --> MPlug
    TextInput --> MPlug
    ImageInput --> CLIP
    TextInput --> CLIP
    TextInput --> Diffusion
    
    OFA --> VQA
    MPlug --> Captioning
    CLIP --> Retrieval
    Diffusion --> Generation
    
    style OFA fill:#fff3e0,stroke:#f57f17,stroke-width:2px
    style MPlug fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
```

Sources: [modelscope/models/multi_modal/__init__.py:6-26](), [modelscope/models/multi_modal/mplug_for_all_tasks.py:17-21](), [modelscope/pipelines/multi_modal/__init__.py:6-29]()

## Model-Pipeline Integration

Models integrate seamlessly with the pipeline system through standardized interfaces and automatic configuration:

### Default Model Mapping

The `DEFAULT_MODEL_FOR_PIPELINE` dictionary maps tasks to their default model implementations:

```python
DEFAULT_MODEL_FOR_PIPELINE = {
    Tasks.image_classification: (Pipelines.image_classification, 'default_model_repo'),
    Tasks.text_generation: (Pipelines.text_generation, 'default_text_model'),
    Tasks.speaker_verification: (Pipelines.speaker_verification, 'default_audio_model'),
    # ... more mappings
}
```

### Pipeline Model Loading Flow

1. **Task Resolution**: Map task name to pipeline and default model
2. **Model Normalization**: Download and prepare model files
3. **Configuration Reading**: Parse model configuration and capabilities  
4. **Plugin Registration**: Load any custom extensions or adapters
5. **Model Instantiation**: Create model instance with proper device placement
6. **Pipeline Assembly**: Combine model with preprocessor and postprocessor

Sources: [modelscope/metainfo.py:630-959](), [modelscope/pipelines/builder.py:57-218]()

## Model Device Management and Optimization

ModelScope handles device placement and optimization automatically:

- **Automatic GPU Detection**: Defaults to GPU when available
- **Memory Management**: Efficient tensor operations and caching
- **Batch Processing**: Optimized inference for multiple inputs
- **Mixed Precision**: Support for FP16 inference when beneficial

The framework abstracts device management while providing control for advanced users through configuration parameters.

Sources: [modelscope/pipelines/builder.py:205-207](), [modelscope/models/base.py]()

---

# Page: Preprocessors and Templates

# Preprocessors and Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pre-commit-config_local.yaml](.pre-commit-config_local.yaml)
- [modelscope/metrics/accuracy_metric.py](modelscope/metrics/accuracy_metric.py)
- [modelscope/metrics/ned_metric.py](modelscope/metrics/ned_metric.py)
- [modelscope/models/multi_modal/ofa_for_all_tasks.py](modelscope/models/multi_modal/ofa_for_all_tasks.py)
- [modelscope/preprocessors/multi_modal.py](modelscope/preprocessors/multi_modal.py)
- [modelscope/preprocessors/ofa/asr.py](modelscope/preprocessors/ofa/asr.py)
- [modelscope/preprocessors/ofa/base.py](modelscope/preprocessors/ofa/base.py)
- [modelscope/preprocessors/ofa/image_captioning.py](modelscope/preprocessors/ofa/image_captioning.py)
- [modelscope/preprocessors/ofa/image_classification.py](modelscope/preprocessors/ofa/image_classification.py)
- [modelscope/preprocessors/ofa/ocr_recognition.py](modelscope/preprocessors/ofa/ocr_recognition.py)
- [modelscope/preprocessors/ofa/summarization.py](modelscope/preprocessors/ofa/summarization.py)
- [modelscope/preprocessors/ofa/text_classification.py](modelscope/preprocessors/ofa/text_classification.py)
- [modelscope/preprocessors/ofa/utils/collate.py](modelscope/preprocessors/ofa/utils/collate.py)
- [modelscope/preprocessors/ofa/visual_entailment.py](modelscope/preprocessors/ofa/visual_entailment.py)
- [modelscope/preprocessors/ofa/visual_grounding.py](modelscope/preprocessors/ofa/visual_grounding.py)
- [modelscope/preprocessors/ofa/visual_question_answering.py](modelscope/preprocessors/ofa/visual_question_answering.py)
- [modelscope/preprocessors/templates/__init__.py](modelscope/preprocessors/templates/__init__.py)
- [modelscope/preprocessors/templates/base.py](modelscope/preprocessors/templates/base.py)
- [modelscope/preprocessors/templates/loader.py](modelscope/preprocessors/templates/loader.py)
- [modelscope/preprocessors/templates/loss_scale.py](modelscope/preprocessors/templates/loss_scale.py)
- [modelscope/preprocessors/templates/template.py](modelscope/preprocessors/templates/template.py)
- [modelscope/preprocessors/templates/utils.py](modelscope/preprocessors/templates/utils.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py](modelscope/trainers/multi_modal/ofa/ofa_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py](modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py)
- [requirements/multi-modal.txt](requirements/multi-modal.txt)
- [tests/pipelines/test_ofa_tasks.py](tests/pipelines/test_ofa_tasks.py)
- [tests/tools/__init__.py](tests/tools/__init__.py)
- [tests/tools/test_to_ollama.py](tests/tools/test_to_ollama.py)
- [tests/trainers/test_ofa_trainer.py](tests/trainers/test_ofa_trainer.py)

</details>



This document covers the data preprocessing components and template system in ModelScope, which transform raw input data into model-ready formats and provide standardized prompt formatting for large language models. For information about the overall pipeline execution flow, see [Pipeline System](#2.2). For details about model loading and inference, see [Models and Backbones](#2.3).

## Purpose and Scope

Preprocessors and templates serve two primary functions in ModelScope:

1. **Data Preprocessing**: Transform raw input data (images, text, audio, video) into tensor formats required by specific model architectures
2. **Template System**: Provide standardized prompt formatting and chat interfaces for large language models

The preprocessing system supports multi-modal tasks across computer vision, natural language processing, and audio processing domains, while the template system enables consistent LLM interactions across different model families.

## Preprocessor Architecture

### Base Infrastructure and Registration

The preprocessor system builds on a registry-based architecture that enables dynamic component discovery and instantiation.

```mermaid
graph TB
    subgraph "Registry System"
        PREPROCESSORS["PREPROCESSORS Registry"]
        Fields["Fields Enumeration"]
        Tasks["Tasks Enumeration"]
    end
    
    subgraph "Base Classes"
        Preprocessor["Preprocessor<br/>(base class)"]
        OfaBasePreprocessor["OfaBasePreprocessor"]
    end
    
    subgraph "Multi-Modal Preprocessors"
        DiffusionImageGenerationPreprocessor["DiffusionImageGenerationPreprocessor"]
        OfaPreprocessor["OfaPreprocessor"]
        MPlugPreprocessor["MPlugPreprocessor"]
        HiTeAPreprocessor["HiTeAPreprocessor"]
        CLIPPreprocessor["CLIPPreprocessor"]
    end
    
    subgraph "Task-Specific OFA Preprocessors"
        OfaOcrRecognitionPreprocessor["OfaOcrRecognitionPreprocessor"]
        OfaImageCaptioningPreprocessor["OfaImageCaptioningPreprocessor"]
        OfaVisualQuestionAnsweringPreprocessor["OfaVisualQuestionAnsweringPreprocessor"]
        OfaVisualGroundingPreprocessor["OfaVisualGroundingPreprocessor"]
    end
    
    PREPROCESSORS --> Preprocessor
    Fields --> PREPROCESSORS
    Tasks --> PREPROCESSORS
    
    Preprocessor --> OfaBasePreprocessor
    Preprocessor --> DiffusionImageGenerationPreprocessor
    Preprocessor --> MPlugPreprocessor
    Preprocessor --> HiTeAPreprocessor
    Preprocessor --> CLIPPreprocessor
    
    OfaBasePreprocessor --> OfaPreprocessor
    OfaBasePreprocessor --> OfaOcrRecognitionPreprocessor
    OfaBasePreprocessor --> OfaImageCaptioningPreprocessor
    OfaBasePreprocessor --> OfaVisualQuestionAnsweringPreprocessor
    OfaBasePreprocessor --> OfaVisualGroundingPreprocessor
```

**Sources**: [modelscope/preprocessors/multi_modal.py:28-36](), [modelscope/preprocessors/ofa/base.py:24-28](), [modelscope/preprocessors/base.py]()

### Multi-Modal Preprocessing Components

The system provides specialized preprocessors for different model architectures and modalities:

| Preprocessor Class | Purpose | Key Features |
|---|---|---|
| `DiffusionImageGenerationPreprocessor` | Diffusion models | Image resizing, normalization, text-image pairing |
| `OfaPreprocessor` | OFA unified tasks | Dynamic task routing, tokenization, collation |
| `MPlugPreprocessor` | MPlug vision-language | Image patching, BERT tokenization |
| `HiTeAPreprocessor` | Video understanding | Frame sampling, temporal processing |
| `CLIPPreprocessor` | CLIP models | Dual-encoder preprocessing, custom tokenization |
| `MplugOwlPreprocessor` | LLM chat interface | Multi-modal message formatting, LLaMA tokenization |

**Sources**: [modelscope/preprocessors/multi_modal.py:39-811]()

### OFA Task-Specific Processing

The OFA (One For All) framework provides a unified preprocessing pipeline with task-specific implementations:

```mermaid
graph LR
    subgraph "OFA Task Routing"
        OfaPreprocessor_main["OfaPreprocessor"]
        TaskMapping["OFA_TASK_KEY_MAPPING"]
    end
    
    subgraph "Task Implementations"
        OfaOcrRecognitionPreprocessor_detail["OfaOcrRecognitionPreprocessor<br/>• ocr_resize()<br/>• Chinese text normalization"]
        OfaImageCaptioningPreprocessor_detail["OfaImageCaptioningPreprocessor<br/>• Patch transforms<br/>• Caption preprocessing"]
        OfaVisualQuestionAnsweringPreprocessor_detail["OfaVisualQuestionAnsweringPreprocessor<br/>• Question formatting<br/>• Constraint masks"]
        OfaVisualGroundingPreprocessor_detail["OfaVisualGroundingPreprocessor<br/>• Coordinate binning<br/>• Region encoding"]
    end
    
    subgraph "Core Processing"
        ImageTransforms["Image Transforms<br/>• Resize & normalize<br/>• Patch extraction"]
        TextTokenization["Text Tokenization<br/>• OFATokenizer<br/>• Prompt formatting"]
        DataCollation["Data Collation<br/>• collate_fn()<br/>• Batch assembly"]
    end
    
    OfaPreprocessor_main --> TaskMapping
    TaskMapping --> OfaOcrRecognitionPreprocessor_detail
    TaskMapping --> OfaImageCaptioningPreprocessor_detail
    TaskMapping --> OfaVisualQuestionAnsweringPreprocessor_detail
    TaskMapping --> OfaVisualGroundingPreprocessor_detail
    
    OfaOcrRecognitionPreprocessor_detail --> ImageTransforms
    OfaImageCaptioningPreprocessor_detail --> ImageTransforms
    OfaVisualQuestionAnsweringPreprocessor_detail --> ImageTransforms
    OfaVisualGroundingPreprocessor_detail --> ImageTransforms
    
    OfaOcrRecognitionPreprocessor_detail --> TextTokenization
    OfaImageCaptioningPreprocessor_detail --> TextTokenization
    OfaVisualQuestionAnsweringPreprocessor_detail --> TextTokenization
    OfaVisualGroundingPreprocessor_detail --> TextTokenization
    
    ImageTransforms --> DataCollation
    TextTokenization --> DataCollation
```

**Sources**: [modelscope/preprocessors/multi_modal.py:82-165](), [modelscope/preprocessors/ofa/ocr_recognition.py:59-154](), [modelscope/preprocessors/ofa/image_captioning.py:11-104](), [modelscope/preprocessors/ofa/visual_question_answering.py:13-158]()

## Template System for Large Language Models

### Template Architecture and Loading

The template system provides standardized prompt formatting for LLM chat interfaces through a pattern-matching loader:

```mermaid
graph TB
    subgraph "Template Loading System"
        TemplateLoader["TemplateLoader"]
        TemplateInfo["TemplateInfo<br/>• template_regex<br/>• modelfile_prefix<br/>• allow_general_name"]
        template_info_list["template_info[]<br/>(800+ entries)"]
    end
    
    subgraph "Template Matching Process"
        ModelNameInput["Model Name Input"]
        RegexMatching["Regex Pattern Matching<br/>• cases() function<br/>• no() exclusions<br/>• chat_suffix patterns"]
        TemplateSelection["Template Selection"]
    end
    
    subgraph "Template Types"
        TemplateType_enum["TemplateType<br/>• llama3, llama<br/>• deepseek, deepseek2<br/>• qwen, gemma<br/>• phi3, mistral<br/>• 50+ template types"]
        Template_base["Template (base class)<br/>• encode()<br/>• decode()<br/>• get_generate_ids()"]
    end
    
    subgraph "Model Family Examples"
        LlamaTemplates["Llama Family<br/>• llama3, llama3.1, llama3.2<br/>• codellama, tinyllama"]
        DeepSeekTemplates["DeepSeek Family<br/>• deepseek-v2.5<br/>• deepseek-coder-v2<br/>• deepseek-r1"]
        QwenTemplates["Qwen Family<br/>• qwen2.5, qwen3<br/>• qwen2.5-coder<br/>• qwen2.5vl"]
    end
    
    TemplateLoader --> TemplateInfo
    TemplateInfo --> template_info_list
    
    ModelNameInput --> RegexMatching
    RegexMatching --> template_info_list
    template_info_list --> TemplateSelection
    TemplateSelection --> TemplateType_enum
    TemplateType_enum --> Template_base
    
    Template_base --> LlamaTemplates
    Template_base --> DeepSeekTemplates
    Template_base --> QwenTemplates
```

**Sources**: [modelscope/preprocessors/templates/loader.py:23-890](), [modelscope/preprocessors/templates/base.py:22-31](), [modelscope/preprocessors/templates/template.py:30-54]()

### Template Pattern Matching

The template system uses sophisticated regex patterns to match model names to appropriate templates:

| Pattern Category | Example Regex | Matched Models |
|---|---|---|
| Llama 3.x series | `.*llama3.2.*vision.*` | Llama-3.2-Vision models |
| DeepSeek variants | `.*deepseek.*coder.*v2.*` | DeepSeek-Coder-V2 models |
| Qwen multi-modal | `.*qwen2.5.*vl.*` | Qwen2.5-VL models |
| Phi reasoning | `.*phi-4-reasoning.*` | Phi-4-Reasoning models |
| Code-specific | `.*codegemma.*` | CodeGemma models |

The pattern matching uses helper functions like `cases()` for case-insensitive matching and `no()` for exclusions:

```python
# Example pattern from loader.py
template_regex = f'.*{cases("llama3.2", "llama-3.2")}{no_multi_modal()}.*{chat_suffix}.*'
```

**Sources**: [modelscope/preprocessors/templates/loader.py:56-890]()

### Template Implementation Classes

```mermaid
graph LR
    subgraph "Template Base System"
        Template_base_class["Template<br/>• encode(query, response)<br/>• decode(input_ids)<br/>• get_generate_ids()"]
        TemplateType_constants["TemplateType<br/>• Class constants<br/>• 50+ template definitions"]
    end
    
    subgraph "Core Template Functions"
        encode_method["encode()<br/>• Apply chat format<br/>• Add special tokens<br/>• Handle system prompts"]
        decode_method["decode()<br/>• Remove special tokens<br/>• Extract response<br/>• Format output"]
        generate_ids_method["get_generate_ids()<br/>• Prepare input tensors<br/>• Set generation config<br/>• Handle stopping criteria"]
    end
    
    subgraph "Template Features"
        ChatFormatting["Chat Formatting<br/>• Multi-turn conversations<br/>• Role-based prompts<br/>• System instructions"]
        TokenManagement["Token Management<br/>• BOS/EOS handling<br/>• Padding strategies<br/>• Attention masks"]
        ModelIntegration["Model Integration<br/>• AutoTokenizer support<br/>• Model-specific configs<br/>• Generation parameters"]
    end
    
    Template_base_class --> encode_method
    Template_base_class --> decode_method
    Template_base_class --> generate_ids_method
    
    encode_method --> ChatFormatting
    decode_method --> TokenManagement
    generate_ids_method --> ModelIntegration
    
    TemplateType_constants --> Template_base_class
```

**Sources**: [modelscope/preprocessors/templates/base.py:300-1500](), [modelscope/preprocessors/templates/template.py:30-3000]()

## Integration with Pipeline System

### Preprocessor Registration and Discovery

Preprocessors integrate with ModelScope's pipeline system through the registry mechanism:

```mermaid
graph TB
    subgraph "Pipeline Initialization"
        pipeline_function["pipeline() function"]
        task_input["Task specification"]
        model_input["Model specification"]
    end
    
    subgraph "Component Discovery"
        Registry_lookup["Registry Lookup<br/>PREPROCESSORS.get()"]
        Field_mapping["Field Mapping<br/>Fields.multi_modal<br/>Fields.cv, Fields.nlp"]
        Task_mapping["Task Mapping<br/>Tasks.image_captioning<br/>Tasks.ocr_recognition"]
    end
    
    subgraph "Preprocessor Instantiation"
        PreprocessorBuilder["Preprocessor Builder"]
        ConfigMerging["Config Merging<br/>• Model config<br/>• Task config<br/>• User overrides"]
        TokenizerLoading["Tokenizer Loading<br/>• OFATokenizer<br/>• AutoTokenizer<br/>• Custom tokenizers"]
    end
    
    subgraph "Execution Flow"
        DataInput["Raw Data Input<br/>• Images, text, audio<br/>• File paths, URLs<br/>• PIL images, tensors"]
        PreprocessorCall["Preprocessor.__call__()"]
        ModelReadyData["Model-Ready Data<br/>• Tensors<br/>• Attention masks<br/>• Batch dictionaries"]
    end
    
    pipeline_function --> task_input
    pipeline_function --> model_input
    
    task_input --> Registry_lookup
    model_input --> Registry_lookup
    Registry_lookup --> Field_mapping
    Registry_lookup --> Task_mapping
    
    Field_mapping --> PreprocessorBuilder
    Task_mapping --> PreprocessorBuilder
    PreprocessorBuilder --> ConfigMerging
    PreprocessorBuilder --> TokenizerLoading
    
    DataInput --> PreprocessorCall
    ConfigMerging --> PreprocessorCall
    TokenizerLoading --> PreprocessorCall
    PreprocessorCall --> ModelReadyData
```

**Sources**: [modelscope/preprocessors/multi_modal.py:39-42](), [modelscope/preprocessors/base.py](), [modelscope/preprocessors/ofa/base.py:29-103]()

### Data Flow and Transformation Pipeline

The preprocessing system transforms data through multiple stages before model inference:

| Stage | Input Format | Transformation | Output Format |
|---|---|---|---|
| **Load** | File paths, URLs, raw data | `load_image()`, `load_audio()` | PIL Image, numpy arrays |
| **Transform** | PIL Images, text strings | Resize, normalize, tokenize | Tensors, token IDs |
| **Batch** | Individual samples | Padding, collation | Batched tensors |
| **Device** | CPU tensors | `.to(device)` | GPU-ready tensors |

The `collate_fn` function handles batch assembly across different data types:

```python
# Key collation logic from ofa/utils/collate.py
def collate_fn(samples, pad_idx, eos_idx):
    batch = {'nsentences': len(samples), 'net_input': {}}
    if samples[0].get('patch_image', None) is not None:
        batch['net_input']['patch_images'] = torch.stack([sample['patch_image'] for sample in samples])
    # Additional tensor stacking and padding logic
```

**Sources**: [modelscope/preprocessors/ofa/utils/collate.py:9-100](), [modelscope/preprocessors/multi_modal.py:70-165]()

This preprocessing and template system enables ModelScope to handle diverse input modalities and provide consistent interfaces across hundreds of model architectures while maintaining the flexibility to support task-specific optimizations and model-specific prompt formatting requirements.

---

# Page: ModelScope Hub

# ModelScope Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/command.md](docs/source/command.md)
- [modelscope/cli/cli.py](modelscope/cli/cli.py)
- [modelscope/cli/download.py](modelscope/cli/download.py)
- [modelscope/cli/scancache.py](modelscope/cli/scancache.py)
- [modelscope/cli/upload.py](modelscope/cli/upload.py)
- [modelscope/hub/api.py](modelscope/hub/api.py)
- [modelscope/hub/cache_manager.py](modelscope/hub/cache_manager.py)
- [modelscope/hub/constants.py](modelscope/hub/constants.py)
- [modelscope/hub/errors.py](modelscope/hub/errors.py)
- [modelscope/hub/file_download.py](modelscope/hub/file_download.py)
- [modelscope/hub/git.py](modelscope/hub/git.py)
- [modelscope/hub/repository.py](modelscope/hub/repository.py)
- [modelscope/hub/snapshot_download.py](modelscope/hub/snapshot_download.py)
- [modelscope/hub/utils/caching.py](modelscope/hub/utils/caching.py)
- [modelscope/hub/utils/utils.py](modelscope/hub/utils/utils.py)
- [modelscope/models/cv/image_try_on/__init__.py](modelscope/models/cv/image_try_on/__init__.py)
- [modelscope/models/cv/image_try_on/generator.py](modelscope/models/cv/image_try_on/generator.py)
- [modelscope/models/cv/image_try_on/landmark.py](modelscope/models/cv/image_try_on/landmark.py)
- [modelscope/models/cv/image_try_on/try_on_infer.py](modelscope/models/cv/image_try_on/try_on_infer.py)
- [modelscope/models/cv/video_depth_estimation/utils/load.py](modelscope/models/cv/video_depth_estimation/utils/load.py)
- [modelscope/msdatasets/utils/__init__.py](modelscope/msdatasets/utils/__init__.py)
- [modelscope/pipelines/cv/image_try_on_pipeline.py](modelscope/pipelines/cv/image_try_on_pipeline.py)
- [modelscope/utils/logger.py](modelscope/utils/logger.py)
- [tests/cli/test_download_cmd.py](tests/cli/test_download_cmd.py)
- [tests/cli/test_scancache_cmd.py](tests/cli/test_scancache_cmd.py)
- [tests/fileio/test_file.py](tests/fileio/test_file.py)
- [tests/hub/test_file_exists.py](tests/hub/test_file_exists.py)
- [tests/hub/test_hub_operation.py](tests/hub/test_hub_operation.py)
- [tests/hub/test_hub_private_files.py](tests/hub/test_hub_private_files.py)
- [tests/hub/test_hub_private_repository.py](tests/hub/test_hub_private_repository.py)
- [tests/hub/test_hub_repository.py](tests/hub/test_hub_repository.py)
- [tests/hub/test_hub_retry.py](tests/hub/test_hub_retry.py)
- [tests/hub/test_hub_revision.py](tests/hub/test_hub_revision.py)
- [tests/hub/test_hub_revision_release_mode.py](tests/hub/test_hub_revision_release_mode.py)
- [tests/hub/test_hub_scan_cache.py](tests/hub/test_hub_scan_cache.py)
- [tests/hub/test_hub_upload.py](tests/hub/test_hub_upload.py)
- [tests/pipelines/test_image_try_on.py](tests/pipelines/test_image_try_on.py)

</details>



ModelScope Hub provides a comprehensive system for downloading, uploading, and managing AI models and datasets from both ModelScope and HuggingFace repositories. It implements a unified interface for repository operations, local caching, authentication, and Git-based version control.

For information about the core pipeline system that uses ModelScope Hub, see [Pipeline System](#2.2). For dataset-specific functionality, see [Dataset System](#4).

## Core Architecture

The ModelScope Hub system centers around the `HubApi` class which provides the primary interface for all repository operations. The system supports both models and datasets, with intelligent caching and multi-source compatibility.

```mermaid
graph TB
    subgraph "Public Interface"
        HubAPI["HubApi"]
        SnapshotDownload["snapshot_download()"]
        FileDownload["model_file_download()"]
        CLI["CLI Commands"]
    end
    
    subgraph "Core Components"
        HubAPI --> Authentication["ModelScopeConfig"]
        HubAPI --> RepositoryOps["Repository Operations"]
        HubAPI --> FileOps["File Operations"]
        
        SnapshotDownload --> HubAPI
        FileDownload --> HubAPI
        CLI --> HubAPI
    end
    
    subgraph "Storage Layer"
        LocalCache["ModelFileSystemCache"]
        TempStorage["Temporary Downloads"]
        GitRepo["Git Repositories"]
    end
    
    subgraph "Remote Sources"
        MSHub["ModelScope Hub"]
        HFHub["HuggingFace Hub"]
        LocalFiles["Local Files"]
    end
    
    FileOps --> LocalCache
    FileOps --> TempStorage
    RepositoryOps --> GitRepo
    
    HubAPI --> MSHub
    HubAPI --> HFHub
    FileOps --> LocalFiles
```

Sources: [modelscope/hub/api.py:90-126](), [modelscope/hub/snapshot_download.py:33-50](), [modelscope/hub/file_download.py:42-51]()

## HubApi Class

The `HubApi` class serves as the central orchestrator for all hub operations, providing methods for authentication, model management, and file operations.

```mermaid
graph LR
    subgraph "HubApi Methods"
        Login["login()"]
        CreateModel["create_model()"]
        GetModel["get_model()"]
        DeleteModel["delete_model()"]
        ListModels["list_models()"]
        GetFiles["get_model_files()"]
        RepoExists["repo_exists()"]
        UploadFile["upload_file()"]
        UploadFolder["upload_folder()"]
    end
    
    subgraph "Internal Systems"
        Session["requests.Session"]
        Headers["HTTP Headers"]
        Cookies["Authentication Cookies"]
        Retry["Retry Logic"]
    end
    
    subgraph "Configuration"
        Endpoint["API Endpoints"]
        UserAgent["User Agent"]
        Timeout["HTTP Timeout"]
        MaxRetries["Max Retries"]
    end
    
    Login --> Cookies
    CreateModel --> Session
    GetModel --> Session
    DeleteModel --> Session
    GetFiles --> Session
    
    Session --> Headers
    Session --> Retry
    Headers --> UserAgent
    Retry --> MaxRetries
    Session --> Timeout
```

Sources: [modelscope/hub/api.py:94-126](), [modelscope/hub/api.py:136-182](), [modelscope/hub/api.py:184-241]()

### Authentication System

Authentication in ModelScope Hub uses token-based authentication with persistent cookie storage:

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Token Storage | `ModelScopeConfig.save_token()` | Persists access tokens locally |
| Cookie Management | `ModelScopeConfig.get_cookies()` | Manages session cookies |
| Login Flow | `HubApi.login()` | Exchanges tokens for session cookies |
| Credential Path | `MODELSCOPE_CREDENTIALS_PATH` | Configurable credential storage location |

The authentication flow automatically handles token refresh and supports both environment variables and explicit token passing.

Sources: [modelscope/hub/api.py:136-182](), [modelscope/hub/constants.py:18-21]()

## Download System

The download system provides both single-file and snapshot downloading capabilities with intelligent caching and resumable downloads.

```mermaid
graph TD
    subgraph "Download Entry Points"
        SnapshotFunc["snapshot_download()"]
        FileFunc["model_file_download()"]
        DatasetFunc["dataset_snapshot_download()"]
    end
    
    subgraph "Internal Download Logic"
        SnapshotFunc --> SnapshotInternal["_snapshot_download()"]
        FileFunc --> RepoFileDownload["_repo_file_download()"]
        DatasetFunc --> SnapshotInternal
        
        SnapshotInternal --> FileListDownload["_download_file_lists()"]
        RepoFileDownload --> DownloadFile["download_file()"]
        FileListDownload --> DownloadFile
    end
    
    subgraph "Download Strategies"
        DownloadFile --> ParallelDownload["parallel_download()"]
        DownloadFile --> HttpGetFile["http_get_model_file()"]
        
        ParallelDownload --> PartDownload["download_part_with_retry()"]
        HttpGetFile --> RetryLogic["Retry with backoff"]
    end
    
    subgraph "Storage Management"
        TempCache["create_temporary_directory_and_cache()"]
        CacheSystem["ModelFileSystemCache"]
        FileIntegrity["file_integrity_validation()"]
    end
    
    DownloadFile --> TempCache
    TempCache --> CacheSystem
    DownloadFile --> FileIntegrity
```

Sources: [modelscope/hub/snapshot_download.py:244-415](), [modelscope/hub/file_download.py:158-290](), [modelscope/hub/file_download.py:434-483]()

### Download Configuration

The download system supports extensive configuration through environment variables and parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_workers` | 8 | Concurrent download threads |
| `MODELSCOPE_DOWNLOAD_PARALLELS` | 1 | Parallel download segments |
| `MODELSCOPE_PARALLEL_DOWNLOAD_THRESHOLD_MB` | 500 | Threshold for parallel downloads |
| `API_FILE_DOWNLOAD_RETRY_TIMES` | 5 | Download retry attempts |
| `API_FILE_DOWNLOAD_TIMEOUT` | 60 | HTTP timeout in seconds |

Sources: [modelscope/hub/constants.py:10-27](), [modelscope/hub/file_download.py:434-467]()

## Caching System

ModelScope Hub implements a sophisticated caching system that tracks file metadata, supports integrity validation, and manages storage efficiently.

```mermaid
graph TB
    subgraph "Cache Interface"
        FSCache["FileSystemCache"]
        ModelCache["ModelFileSystemCache"]
    end
    
    subgraph "Cache Metadata"
        KeyFile[".msc - Cached Files Index"]
        MetaFile[".mdl - Model Metadata"]
        VersionFile[".mv - Model Version"]
    end
    
    subgraph "Cache Operations"
        LoadCache["load_cache()"]
        SaveCache["save_cached_files()"]
        ExistsCheck["exists()"]
        PutFile["put_file()"]
        GetFile["get_file_by_path()"]
        RemoveKey["remove_key()"]
    end
    
    subgraph "Integrity Validation"
        HashCheck["Sha256 Validation"]
        FileSize["Size Validation"]
        EnableValidation["MODELSCOPE_ENABLE_DEFAULT_HASH_VALIDATION"]
    end
    
    ModelCache --> KeyFile
    ModelCache --> MetaFile
    ModelCache --> VersionFile
    
    ModelCache --> LoadCache
    ModelCache --> SaveCache
    ModelCache --> ExistsCheck
    ModelCache --> PutFile
    
    ExistsCheck --> HashCheck
    ExistsCheck --> FileSize
    HashCheck --> EnableValidation
```

Sources: [modelscope/hub/utils/caching.py:120-339](), [modelscope/hub/utils/caching.py:260-299]()

### Cache Structure

The local cache follows a hierarchical structure:

```
~/.cache/modelscope/hub/
├── models/
│   └── {owner}/
│       └── {model_name}/
│           ├── .msc          # Cache index
│           ├── .mdl          # Model metadata
│           ├── .mv           # Version info
│           └── {model_files} # Actual files
└── datasets/
    └── {owner}/
        └── {dataset_name}/
            └── {dataset_files}
```

Sources: [modelscope/hub/utils/caching.py:121-149](), [modelscope/utils/file_utils.py:get_model_cache_root]()

## Repository Management

ModelScope Hub provides Git-based repository management for version control and collaboration.

```mermaid
graph LR
    subgraph "Repository Classes"
        Repository["Repository"]
        DatasetRepository["DatasetRepository"]
    end
    
    subgraph "Git Operations"
        GitWrapper["GitCommandWrapper"]
        Clone["clone()"]
        Push["push()"]
        Pull["pull()"]
        Tag["tag_and_push()"]
        AddLFS["add_lfs_type()"]
    end
    
    subgraph "Repository Lifecycle"
        Init["Repository Init"]
        ConfigAuth["config_auth_token()"]
        AddUserInfo["add_user_info()"]
        CommitPush["Commit & Push"]
    end
    
    Repository --> GitWrapper
    DatasetRepository --> GitWrapper
    
    GitWrapper --> Clone
    GitWrapper --> Push
    GitWrapper --> Pull
    GitWrapper --> Tag
    
    Init --> ConfigAuth
    ConfigAuth --> AddUserInfo
    AddUserInfo --> CommitPush
    
    Repository --> AddLFS
```

Sources: [modelscope/hub/repository.py:18-199](), [modelscope/hub/git.py:24-267]()

### Git Integration

The `GitCommandWrapper` class provides a safe interface to Git operations with error handling and authentication:

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `clone()` | Repository cloning | Token injection, branch selection |
| `push()` | Upload changes | Force push support, authentication |
| `add()` | Stage files | Selective or all files |
| `commit()` | Create commits | Message validation |
| `tag()` | Create tags | Annotated tags with messages |
| `config_auth_token()` | Set authentication | OAuth2 token integration |

Sources: [modelscope/hub/git.py:111-140](), [modelscope/hub/git.py:213-230](), [modelscope/hub/git.py:249-266]()

## CLI Interface

The command-line interface provides user-friendly access to all hub operations through structured subcommands.

```mermaid
graph TB
    subgraph "CLI Commands"
        MainCLI["modelscope CLI"]
        DownloadCmd["DownloadCMD"]
        UploadCmd["UploadCMD"]
        LoginCmd["LoginCMD"]
        ScanCacheCmd["ScanCacheCMD"]
        ClearCacheCmd["ClearCacheCMD"]
    end
    
    subgraph "Download Operations"
        DownloadCmd --> SingleFile["Single File Download"]
        DownloadCmd --> MultiFile["Multiple File Download"]
        DownloadCmd --> FullRepo["Full Repository Download"]
        DownloadCmd --> PatternFilter["Pattern Filtering"]
    end
    
    subgraph "Upload Operations"
        UploadCmd --> FileUpload["upload_file()"]
        UploadCmd --> FolderUpload["upload_folder()"]
        UploadCmd --> PatternInclude["Include Patterns"]
        UploadCmd --> PatternExclude["Exclude Patterns"]
    end
    
    subgraph "Cache Management"
        ScanCacheCmd --> CacheInfo["scan_cache_dir()"]
        ClearCacheCmd --> CacheClean["Cache Cleanup"]
    end
    
    MainCLI --> DownloadCmd
    MainCLI --> UploadCmd
    MainCLI --> LoginCmd
    MainCLI --> ScanCacheCmd
```

Sources: [modelscope/cli/cli.py:22-48](), [modelscope/cli/download.py:108-196](), [modelscope/cli/upload.py:98-181]()

### CLI Command Examples

| Command | Syntax | Purpose |
|---------|--------|---------|
| Download Model | `modelscope download --model {model_id}` | Download complete model |
| Download File | `modelscope download --model {model_id} {filename}` | Download single file |
| Upload Folder | `modelscope upload {repo_id} {local_path}` | Upload directory |
| Login | `modelscope login --token {token}` | Authenticate user |
| Scan Cache | `modelscope scan-cache` | Display cache information |

Sources: [modelscope/cli/download.py:28-106](), [modelscope/cli/upload.py:24-96]()

## Error Handling

ModelScope Hub implements comprehensive error handling with specific exception types for different failure scenarios.

```mermaid
graph TB
    subgraph "Base Exceptions"
        NotExistError["NotExistError"]
        RequestError["RequestError"]
        InvalidParameter["InvalidParameter"]
        NotLoginException["NotLoginException"]
    end
    
    subgraph "File Operation Errors"
        FileDownloadError["FileDownloadError"]
        FileIntegrityError["FileIntegrityError"]
        CacheNotFound["CacheNotFound"]
        CorruptedCacheException["CorruptedCacheException"]
    end
    
    subgraph "Git Errors"
        GitError["GitError"]
        NoValidRevisionError["NoValidRevisionError"]
    end
    
    subgraph "HTTP Error Handling"
        HTTPErrorHandler["handle_http_response()"]
        StatusCode404["404 - Not Found"]
        StatusCode403["403 - Forbidden"]
        StatusCode500["500 - Server Error"]
        RetryLogic["Retry with Backoff"]
    end
    
    HTTPErrorHandler --> StatusCode404
    HTTPErrorHandler --> StatusCode403
    HTTPErrorHandler --> StatusCode500
    HTTPErrorHandler --> RetryLogic
```

Sources: [modelscope/hub/errors.py:17-221](), [modelscope/hub/errors.py:105-140]()

### Error Response Patterns

The system provides consistent error handling with automatic retries and user-friendly messages:

| Error Type | Retry Strategy | User Message |
|------------|---------------|--------------|
| Network Timeout | Exponential backoff | "Download failed, retrying..." |
| 404 Not Found | No retry | "Model/dataset does not exist" |
| 403 Forbidden | No retry | "Authentication required" |
| 500 Server Error | Fixed intervals | "Server error, retrying..." |
| File Integrity | Re-download | "File corruption detected" |

Sources: [modelscope/hub/errors.py:105-140](), [modelscope/hub/file_download.py:390-432]()

## Multi-Source Compatibility

ModelScope Hub seamlessly integrates with multiple repository sources while providing a unified interface.

| Feature | ModelScope Hub | HuggingFace Hub | Local Files |
|---------|---------------|-----------------|-------------|
| Authentication | Token-based | Transparent patching | Not required |
| Caching | Full support | Full support | Direct access |
| Git Operations | Native support | Compatible | Manual |
| File Patterns | Glob + regex | Glob patterns | Filesystem |
| Parallel Downloads | Configurable | Configurable | Not applicable |

The system automatically detects the appropriate source and handles protocol differences transparently.

Sources: [modelscope/hub/api.py:317-357](), [modelscope/hub/snapshot_download.py:297-300]()

---

# Page: Model Download and Caching

# Model Download and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/command.md](docs/source/command.md)
- [modelscope/cli/cli.py](modelscope/cli/cli.py)
- [modelscope/cli/download.py](modelscope/cli/download.py)
- [modelscope/cli/scancache.py](modelscope/cli/scancache.py)
- [modelscope/cli/upload.py](modelscope/cli/upload.py)
- [modelscope/hub/api.py](modelscope/hub/api.py)
- [modelscope/hub/cache_manager.py](modelscope/hub/cache_manager.py)
- [modelscope/hub/constants.py](modelscope/hub/constants.py)
- [modelscope/hub/errors.py](modelscope/hub/errors.py)
- [modelscope/hub/file_download.py](modelscope/hub/file_download.py)
- [modelscope/hub/git.py](modelscope/hub/git.py)
- [modelscope/hub/repository.py](modelscope/hub/repository.py)
- [modelscope/hub/snapshot_download.py](modelscope/hub/snapshot_download.py)
- [modelscope/hub/utils/caching.py](modelscope/hub/utils/caching.py)
- [modelscope/hub/utils/utils.py](modelscope/hub/utils/utils.py)
- [modelscope/models/cv/image_try_on/__init__.py](modelscope/models/cv/image_try_on/__init__.py)
- [modelscope/models/cv/image_try_on/generator.py](modelscope/models/cv/image_try_on/generator.py)
- [modelscope/models/cv/image_try_on/landmark.py](modelscope/models/cv/image_try_on/landmark.py)
- [modelscope/models/cv/image_try_on/try_on_infer.py](modelscope/models/cv/image_try_on/try_on_infer.py)
- [modelscope/models/cv/video_depth_estimation/utils/load.py](modelscope/models/cv/video_depth_estimation/utils/load.py)
- [modelscope/msdatasets/utils/__init__.py](modelscope/msdatasets/utils/__init__.py)
- [modelscope/pipelines/cv/image_try_on_pipeline.py](modelscope/pipelines/cv/image_try_on_pipeline.py)
- [modelscope/utils/logger.py](modelscope/utils/logger.py)
- [tests/cli/test_download_cmd.py](tests/cli/test_download_cmd.py)
- [tests/cli/test_scancache_cmd.py](tests/cli/test_scancache_cmd.py)
- [tests/fileio/test_file.py](tests/fileio/test_file.py)
- [tests/hub/test_file_exists.py](tests/hub/test_file_exists.py)
- [tests/hub/test_hub_operation.py](tests/hub/test_hub_operation.py)
- [tests/hub/test_hub_private_files.py](tests/hub/test_hub_private_files.py)
- [tests/hub/test_hub_private_repository.py](tests/hub/test_hub_private_repository.py)
- [tests/hub/test_hub_repository.py](tests/hub/test_hub_repository.py)
- [tests/hub/test_hub_retry.py](tests/hub/test_hub_retry.py)
- [tests/hub/test_hub_revision.py](tests/hub/test_hub_revision.py)
- [tests/hub/test_hub_revision_release_mode.py](tests/hub/test_hub_revision_release_mode.py)
- [tests/hub/test_hub_scan_cache.py](tests/hub/test_hub_scan_cache.py)
- [tests/hub/test_hub_upload.py](tests/hub/test_hub_upload.py)
- [tests/pipelines/test_image_try_on.py](tests/pipelines/test_image_try_on.py)

</details>



This document covers ModelScope's model download and caching infrastructure, including how models and datasets are retrieved from ModelScope Hub, cached locally, and managed efficiently. This system provides both programmatic APIs and command-line tools for downloading model files, complete repositories, and managing the local cache.

For information about model uploading and repository management, see [Model Upload and Repository Management](#3.2). For details about HuggingFace integration, see [HuggingFace Integration](#3.3).

## Overview

ModelScope's download and caching system consists of several key components that work together to provide efficient model access:

- **Download APIs**: Functions like `snapshot_download()` and `model_file_download()` for retrieving models
- **Caching Layer**: Local file system cache that avoids repeated downloads
- **Hub Integration**: Connection to ModelScope Hub for model repository access
- **CLI Tools**: Command-line interface for download operations
- **Cache Management**: Tools for inspecting and managing cached content

```mermaid
graph TB
    User["User Application"]
    CLI["CLI download command"]
    
    subgraph "Download Layer"
        SnapshotDownload["snapshot_download()"]
        FileDownload["model_file_download()"]
        DatasetDownload["dataset_file_download()"]
    end
    
    subgraph "Cache Layer"
        CacheCheck["ModelFileSystemCache.exists()"]
        CacheStore["ModelFileSystemCache.put_file()"]
        CacheGet["ModelFileSystemCache.get_file_by_info()"]
    end
    
    subgraph "Hub Integration"
        HubApi["HubApi"]
        GetFiles["get_model_files()"]
        GetRevision["get_valid_revision()"]
        DownloadURL["get_file_download_url()"]
    end
    
    subgraph "Storage"
        TempDir["Temporary Directory"]
        LocalCache["Local Cache Directory"]
        HubStorage["ModelScope Hub"]
    end
    
    User --> SnapshotDownload
    User --> FileDownload
    CLI --> SnapshotDownload
    CLI --> FileDownload
    
    SnapshotDownload --> CacheCheck
    FileDownload --> CacheCheck
    DatasetDownload --> CacheCheck
    
    CacheCheck --> CacheGet
    CacheCheck --> HubApi
    
    HubApi --> GetFiles
    HubApi --> GetRevision
    HubApi --> DownloadURL
    
    GetFiles --> HubStorage
    DownloadURL --> TempDir
    TempDir --> CacheStore
    CacheStore --> LocalCache
```

Sources: [modelscope/hub/snapshot_download.py:33-416](), [modelscope/hub/file_download.py:42-291](), [modelscope/hub/utils/caching.py:120-339](), [modelscope/hub/api.py:90-1600]()

## Cache Architecture

The caching system uses a hierarchical file system structure with metadata tracking to efficiently store and retrieve downloaded models.

### Cache Directory Structure

```mermaid
graph TB
    CacheRoot["Cache Root Directory<br/>~/.cache/modelscope/hub"]
    
    subgraph "Repository Structure"
        ModelDir["models/{owner}/{name}"]
        DatasetDir["datasets/{owner}/{name}"]
        TempDir["._____temp/"]
        LockDir[".lock/"]
    end
    
    subgraph "Cache Metadata"
        CacheKeys[".msc - Cache Keys"]
        ModelMeta[".mdl - Model Metadata"] 
        ModelVersion[".mv - Model Version"]
    end
    
    subgraph "Model Files"
        ConfigFile["configuration.json"]
        ModelFiles["Model weights, configs, etc."]
        ReadmeFile["README.md"]
    end
    
    CacheRoot --> ModelDir
    CacheRoot --> DatasetDir
    CacheRoot --> TempDir
    CacheRoot --> LockDir
    
    ModelDir --> CacheKeys
    ModelDir --> ModelMeta
    ModelDir --> ModelVersion
    ModelDir --> ConfigFile
    ModelDir --> ModelFiles
    ModelDir --> ReadmeFile
```

Sources: [modelscope/hub/utils/caching.py:24-28](), [modelscope/hub/file_download.py:332-357](), [modelscope/utils/file_utils.py:31-45]()

### Cache Key System

The caching system uses SHA-256 based keys and file metadata to track cached content:

| Metadata File | Purpose | Content |
|---------------|---------|---------|
| `.msc` | Cache keys | Pickled list of cached file information |
| `.mdl` | Model metadata | Model ID and repository information |
| `.mv` | Version info | Revision and creation timestamp |

Sources: [modelscope/hub/utils/caching.py:24-28](), [modelscope/hub/utils/caching.py:151-178]()

## Download Functions

### Snapshot Download

The `snapshot_download()` function downloads complete model repositories, including all files and maintaining directory structure.

```mermaid
graph TD
    SnapshotCall["snapshot_download(model_id, revision, ...)"]
    ValidateParams["Validate parameters and repo type"]
    SetupCache["create_temporary_directory_and_cache()"]
    
    subgraph "Cache Check Phase"
        LocalOnly{"local_files_only?"}
        CheckCache["Check ModelFileSystemCache"]
        ReturnCached["Return cached path"]
    end
    
    subgraph "Download Phase"
        GetEndpoint["HubApi.get_endpoint_for_read()"]
        GetRevision["HubApi.get_valid_revision_detail()"]
        GetFileList["HubApi.get_model_files()"]
        FilterFiles["Filter files by patterns"]
        DownloadFiles["_download_file_lists()"]
    end
    
    subgraph "Storage Phase"
        SaveVersion["cache.save_model_version()"]
        ReturnPath["Return cache root path"]
    end
    
    SnapshotCall --> ValidateParams
    ValidateParams --> SetupCache
    SetupCache --> LocalOnly
    
    LocalOnly -->|Yes| CheckCache
    CheckCache --> ReturnCached
    
    LocalOnly -->|No| GetEndpoint
    GetEndpoint --> GetRevision
    GetRevision --> GetFileList
    GetFileList --> FilterFiles
    FilterFiles --> DownloadFiles
    DownloadFiles --> SaveVersion
    SaveVersion --> ReturnPath
```

Sources: [modelscope/hub/snapshot_download.py:33-146](), [modelscope/hub/snapshot_download.py:244-416]()

### File Download

The `model_file_download()` function retrieves individual files from model repositories with cache checking.

```mermaid
graph TD
    FileCall["model_file_download(model_id, file_path, ...)"]
    RepoCall["_repo_file_download()"]
    CreateCache["create_temporary_directory_and_cache()"]
    
    subgraph "Cache Strategy"
        LocalOnly{"local_files_only?"}
        CacheHit["cache.get_file_by_path()"]
        ReturnCached["Return cached file path"]
        NoCacheError["Raise ValueError"]
    end
    
    subgraph "Remote Fetch"
        GetFileList["HubApi.get_model_files()"]
        FindFile["Search for file in repo"]
        CheckExists["cache.exists(file_info)"]
        AlreadyCached["Return cached file"]
        DownloadNew["download_file()"]
    end
    
    FileCall --> RepoCall
    RepoCall --> CreateCache
    CreateCache --> LocalOnly
    
    LocalOnly -->|Yes| CacheHit
    CacheHit -->|Found| ReturnCached
    CacheHit -->|Not Found| NoCacheError
    
    LocalOnly -->|No| GetFileList
    GetFileList --> FindFile
    FindFile --> CheckExists
    CheckExists -->|Yes| AlreadyCached
    CheckExists -->|No| DownloadNew
```

Sources: [modelscope/hub/file_download.py:42-98](), [modelscope/hub/file_download.py:158-291]()

## Cache Management

### ModelFileSystemCache Class

The `ModelFileSystemCache` class provides the core caching functionality with methods for checking, storing, and retrieving files.

| Method | Purpose |
|--------|---------|
| `exists(model_file_info)` | Check if file exists in cache with hash validation |
| `put_file(model_file_info, location)` | Store downloaded file in cache |
| `get_file_by_info(model_file_info)` | Retrieve cached file by metadata |
| `get_file_by_path(file_path)` | Retrieve cached file by path |
| `remove_if_exists(model_file_info)` | Remove file from cache |

Sources: [modelscope/hub/utils/caching.py:120-339]()

### Cache Validation

The system validates cached files using SHA-256 hashes to ensure integrity:

```mermaid
graph TD
    CheckExists["cache.exists(file_info)"]
    FindCached["Find matching cached file"]
    
    subgraph "Hash Validation"
        HashEnabled{"Hash validation enabled?"}
        ComputeHash["compute_hash(cached_file)"]
        CompareHash{"Expected == Computed?"}
        ValidFile["Return True - file valid"]
        InvalidFile["Log warning, return False"]
        SkipValidation["Return True - skip validation"]
    end
    
    CheckExists --> FindCached
    FindCached --> HashEnabled
    
    HashEnabled -->|Yes| ComputeHash
    ComputeHash --> CompareHash
    CompareHash -->|Match| ValidFile
    CompareHash -->|Mismatch| InvalidFile
    
    HashEnabled -->|No| SkipValidation
```

Sources: [modelscope/hub/utils/caching.py:260-299](), [modelscope/hub/constants.py:37-38]()

## Command Line Interface

### Download Command

The CLI provides a unified interface for downloading models and datasets through the `download` command.

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `--model MODEL_ID` | Specify model to download | `--model damo/nlp_bert` |
| `--dataset DATASET_ID` | Specify dataset to download | `--dataset damo/dataset` |
| `--revision REVISION` | Specify version/revision | `--revision v1.0.0` |
| `--cache_dir PATH` | Set cache directory | `--cache_dir /custom/cache` |
| `--local_dir PATH` | Download to specific location | `--local_dir ./models` |
| `--include PATTERNS` | Include file patterns | `--include "*.json" "*.md"` |
| `--exclude PATTERNS` | Exclude file patterns | `--exclude "*.bin" "*.safetensors"` |

Sources: [modelscope/cli/download.py:29-105]()

### Usage Examples

```bash
# Download complete model repository
modelscope download --model damo/nlp_bert

# Download specific files
modelscope download --model damo/nlp_bert config.json tokenizer.json

# Download with custom cache directory
modelscope download --model damo/nlp_bert --cache_dir /tmp/models

# Download excluding large files
modelscope download --model damo/nlp_bert --exclude "*.bin" "*.safetensors"
```

Sources: [modelscope/cli/download.py:108-196]()

## Hub Integration

### Endpoint Resolution

The system automatically resolves the appropriate ModelScope Hub endpoint based on configuration and repository availability.

```mermaid
graph TD
    GetEndpoint["HubApi.get_endpoint_for_read()"]
    CheckDomain{"MODELSCOPE_DOMAIN set?"}
    UseDomain["Use specified domain"]
    TestRepo["Test repo existence"]
    
    subgraph "Automatic Resolution"
        PreferAI{"MODELSCOPE_PREFER_AI_SITE?"}
        TryCN["Try CN site first"]
        TryAI["Try AI site first"]
        CheckExists["repo_exists()"]
        TryAlternative["Try alternative site"]
        ReturnEndpoint["Return working endpoint"]
    end
    
    GetEndpoint --> CheckDomain
    CheckDomain -->|Yes| UseDomain
    UseDomain --> TestRepo
    TestRepo --> ReturnEndpoint
    
    CheckDomain -->|No| PreferAI
    PreferAI -->|No| TryCN
    PreferAI -->|Yes| TryAI
    
    TryCN --> CheckExists
    TryAI --> CheckExists
    CheckExists -->|Success| ReturnEndpoint
    CheckExists -->|Fail| TryAlternative
    TryAlternative --> ReturnEndpoint
```

Sources: [modelscope/hub/api.py:317-357]()

### Authentication and Cookies

The system handles authentication through cookies and tokens for accessing private repositories:

| Authentication Method | Usage |
|----------------------|-------|
| Access Token | Set via `MODELSCOPE_API_TOKEN` or `HubApi.login()` |
| Cookies | Automatically managed after login |
| Git Token | For repository operations via git |

Sources: [modelscope/hub/api.py:127-182](), [modelscope/hub/api.py:214-219]()

## Error Handling and Retry Logic

### Download Reliability

The download system includes comprehensive retry logic and error handling:

```mermaid
graph TD
    StartDownload["Start download"]
    RetryLoop["Retry loop (max 5 times)"]
    
    subgraph "Error Handling"
        NetworkError["Network error"]
        HTTPError["HTTP error (5xx)"]
        PartialDownload["Partial download"]
        ResumeDownload["Resume from checkpoint"]
        BackoffWait["Exponential backoff"]
    end
    
    subgraph "Success Path"
        CompleteDownload["Download complete"]
        ValidateFile["Validate file integrity"]
        MoveToCache["Move to cache"]
    end
    
    StartDownload --> RetryLoop
    RetryLoop --> NetworkError
    RetryLoop --> HTTPError
    RetryLoop --> PartialDownload
    
    NetworkError --> BackoffWait
    HTTPError --> BackoffWait
    PartialDownload --> ResumeDownload
    
    BackoffWait --> RetryLoop
    ResumeDownload --> RetryLoop
    
    RetryLoop --> CompleteDownload
    CompleteDownload --> ValidateFile
    ValidateFile --> MoveToCache
```

Sources: [modelscope/hub/file_download.py:390-590](), [modelscope/hub/api.py:106-124]()

### Parallel Downloads

For large files, the system supports parallel downloading with chunked transfers:

| Configuration | Default | Environment Variable |
|---------------|---------|---------------------|
| Parallel threshold | 500 MB | `MODELSCOPE_PARALLEL_DOWNLOAD_THRESHOLD_MB` |
| Parallel workers | 1 | `MODELSCOPE_DOWNLOAD_PARALLELS` |
| Chunk size | 160 MB | Hardcoded in parallel_download |

Sources: [modelscope/hub/constants.py:10-13](), [modelscope/hub/file_download.py:434-484]()

## Cache Inspection and Management

### Scan Cache Command

The `scan-cache` command provides detailed information about cached repositories:

```bash
# Scan default cache directory
modelscope scan-cache

# Scan specific directory
modelscope scan-cache --dir /custom/cache
```

The scan provides information about:
- Repository sizes and file counts
- Last access times
- Cache utilization
- Warnings about corrupted or incomplete caches

Sources: [modelscope/cli/scancache.py:24-65](), [modelscope/hub/cache_manager.py:1-500]()

### Cache Data Structures

```mermaid
graph TB
    CacheInfo["CacheInfo"]
    RepoInfo["CachedRepoInfo"]
    FileInfo["CachedFileInfo"]
    
    subgraph "Repository Level"
        RepoID["repo_id"]
        RepoType["repo_type (model/dataset)"]
        RepoSize["size_on_disk"]
        LastAccessed["last_accessed"]
        RefCount["nb_files"]
    end
    
    subgraph "File Level"
        FileName["file_name"]
        FilePath["file_path"]
        BlobPath["blob_path"]
        FileSize["size_on_disk"]
        FileHash["file_revision_hash"]
    end
    
    CacheInfo --> RepoInfo
    RepoInfo --> FileInfo
    
    RepoInfo --> RepoID
    RepoInfo --> RepoType
    RepoInfo --> RepoSize
    RepoInfo --> LastAccessed
    RepoInfo --> RefCount
    
    FileInfo --> FileName
    FileInfo --> FilePath
    FileInfo --> BlobPath
    FileInfo --> FileSize
    FileInfo --> FileHash
```

Sources: [modelscope/hub/cache_manager.py:22-51](), [modelscope/hub/cache_manager.py:72-120]()

---

# Page: Model Upload and Repository Management

# Model Upload and Repository Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/command.md](docs/source/command.md)
- [modelscope/cli/cli.py](modelscope/cli/cli.py)
- [modelscope/cli/download.py](modelscope/cli/download.py)
- [modelscope/cli/scancache.py](modelscope/cli/scancache.py)
- [modelscope/cli/upload.py](modelscope/cli/upload.py)
- [modelscope/hub/api.py](modelscope/hub/api.py)
- [modelscope/hub/cache_manager.py](modelscope/hub/cache_manager.py)
- [modelscope/hub/constants.py](modelscope/hub/constants.py)
- [modelscope/hub/errors.py](modelscope/hub/errors.py)
- [modelscope/hub/file_download.py](modelscope/hub/file_download.py)
- [modelscope/hub/git.py](modelscope/hub/git.py)
- [modelscope/hub/repository.py](modelscope/hub/repository.py)
- [modelscope/hub/snapshot_download.py](modelscope/hub/snapshot_download.py)
- [modelscope/hub/utils/caching.py](modelscope/hub/utils/caching.py)
- [modelscope/hub/utils/utils.py](modelscope/hub/utils/utils.py)
- [modelscope/models/cv/image_try_on/__init__.py](modelscope/models/cv/image_try_on/__init__.py)
- [modelscope/models/cv/image_try_on/generator.py](modelscope/models/cv/image_try_on/generator.py)
- [modelscope/models/cv/image_try_on/landmark.py](modelscope/models/cv/image_try_on/landmark.py)
- [modelscope/models/cv/image_try_on/try_on_infer.py](modelscope/models/cv/image_try_on/try_on_infer.py)
- [modelscope/models/cv/video_depth_estimation/utils/load.py](modelscope/models/cv/video_depth_estimation/utils/load.py)
- [modelscope/msdatasets/utils/__init__.py](modelscope/msdatasets/utils/__init__.py)
- [modelscope/pipelines/cv/image_try_on_pipeline.py](modelscope/pipelines/cv/image_try_on_pipeline.py)
- [modelscope/utils/logger.py](modelscope/utils/logger.py)
- [tests/cli/test_download_cmd.py](tests/cli/test_download_cmd.py)
- [tests/cli/test_scancache_cmd.py](tests/cli/test_scancache_cmd.py)
- [tests/fileio/test_file.py](tests/fileio/test_file.py)
- [tests/hub/test_file_exists.py](tests/hub/test_file_exists.py)
- [tests/hub/test_hub_operation.py](tests/hub/test_hub_operation.py)
- [tests/hub/test_hub_private_files.py](tests/hub/test_hub_private_files.py)
- [tests/hub/test_hub_private_repository.py](tests/hub/test_hub_private_repository.py)
- [tests/hub/test_hub_repository.py](tests/hub/test_hub_repository.py)
- [tests/hub/test_hub_retry.py](tests/hub/test_hub_retry.py)
- [tests/hub/test_hub_revision.py](tests/hub/test_hub_revision.py)
- [tests/hub/test_hub_revision_release_mode.py](tests/hub/test_hub_revision_release_mode.py)
- [tests/hub/test_hub_scan_cache.py](tests/hub/test_hub_scan_cache.py)
- [tests/hub/test_hub_upload.py](tests/hub/test_hub_upload.py)
- [tests/pipelines/test_image_try_on.py](tests/pipelines/test_image_try_on.py)

</details>



This document covers ModelScope's model upload functionality and repository management system. It explains how to upload models, manage repositories, handle version control through Git operations, and configure authentication for model publishing to the ModelScope Hub.

For information about downloading models and caching, see [Model Download and Caching](#3.1). For details about HuggingFace integration during uploads, see [HuggingFace Integration](#3.3).

## Authentication and Access Control

ModelScope requires authentication for all upload and repository management operations. The system uses SDK tokens for API access and Git tokens for repository operations.

### Login Process

The `HubApi` class provides the primary authentication interface through the `login()` method:

```mermaid
sequenceDiagram
    participant User
    participant HubApi
    participant ModelScopeConfig
    participant Hub["ModelScope Hub"]
    
    User->>HubApi: "login(access_token)"
    HubApi->>Hub: "POST /api/v1/login"
    Hub->>HubApi: "git_token + cookies"
    HubApi->>ModelScopeConfig: "save_token(git_token)"
    HubApi->>ModelScopeConfig: "save_cookies(cookies)"
    HubApi->>ModelScopeConfig: "save_user_info(username, email)"
    HubApi->>User: "git_token, cookies"
```

The authentication system stores credentials persistently in the local filesystem at `~/.modelscope/credentials`. The `ModelScopeConfig` class manages credential storage and retrieval across sessions.

Sources: [modelscope/hub/api.py:136-182](), [modelscope/hub/constants.py:18-20]()

### Token Management

Two types of tokens are used in the system:

- **SDK Access Token**: Used for API operations like creating models, listing files, and metadata access
- **Git Access Token**: Used for Git operations like clone, push, and repository management

The `get_cookies()` method converts SDK tokens to session cookies for HTTP API calls, while Git tokens are embedded directly in repository URLs for authentication.

Sources: [modelscope/hub/api.py:127-134](), [modelscope/hub/git.py:82-86]()

## Model Repository Creation

### Repository Creation API

New model repositories are created through the `create_model()` method of `HubApi`:

```mermaid
graph TD
    CreateModel["`create_model()`"]
    ValidateAuth["`Check Authentication`"]
    ParseModelId["`Parse model_id`"]
    BuildRequest["`Build API Request`"]
    SendRequest["`POST /api/v1/models`"]
    HandleResponse["`Process Response`"]
    
    CreateModel --> ValidateAuth
    ValidateAuth --> ParseModelId
    ParseModelId --> BuildRequest
    BuildRequest --> SendRequest
    SendRequest --> HandleResponse
    
    ValidateAuth -->|"No cookies"| TokenError["`Raise ValueError`"]
    SendRequest -->|"HTTP Error"| ErrorHandler["`handle_http_post_error()`"]
```

The creation process requires several parameters:

- `model_id`: Repository identifier in format `{owner}/{name}`
- `visibility`: Public (5), Internal (3), or Private (1)  
- `license`: Model license (defaults to Apache 2.0)
- `chinese_name`: Optional Chinese display name
- `original_model_id`: Base model for derived works

Sources: [modelscope/hub/api.py:184-241](), [modelscope/hub/constants.py:81-103]()

### Repository Structure

Model repositories follow a standardized structure with required configuration files:

- `configuration.json`: Model metadata and framework information
- `README.md`: Documentation (auto-generated during creation)
- Model files: Weights, tokenizers, and other assets
- `.gitattributes`: LFS configuration for large files

The `_create_default_config()` method generates a minimal configuration if none exists.

Sources: [modelscope/hub/api.py:446-454](), [modelscope/utils/constant.py:71-77]()

## File Upload Mechanisms

ModelScope provides multiple approaches for uploading files and folders to repositories:

### Upload API Architecture

```mermaid
graph TB
    subgraph "CLI Interface"
        UploadCMD["`UploadCMD`"]
    end
    
    subgraph "API Layer"
        HubApi["`HubApi`"]
        UploadFile["`upload_file()`"]
        UploadFolder["`upload_folder()`"]
    end
    
    subgraph "Git Operations"
        Repository["`Repository`"]
        GitCommandWrapper["`GitCommandWrapper`"]
    end
    
    subgraph "Upload Validation"
        UploadingCheck["`UploadingCheck`"]
        FileValidation["`File Size/Count Checks`"]
    end
    
    subgraph "Hub Backend"
        ModelScopeHub["`ModelScope Hub`"]
        CommitOperations["`Commit Operations`"]
    end
    
    UploadCMD --> HubApi
    HubApi --> UploadFile
    HubApi --> UploadFolder
    UploadFile --> UploadingCheck
    UploadFolder --> UploadingCheck
    UploadingCheck --> FileValidation
    HubApi --> Repository
    Repository --> GitCommandWrapper
    GitCommandWrapper --> ModelScopeHub
    ModelScopeHub --> CommitOperations
```

Sources: [modelscope/cli/upload.py:17-181](), [modelscope/hub/api.py:125]()

### Upload Validation System

The `UploadingCheck` class enforces upload constraints to prevent abuse and ensure system stability:

| Constraint | Default Limit | Environment Variable |
|------------|---------------|---------------------|
| Maximum file size | 100 GB | `UPLOAD_MAX_FILE_SIZE` |
| LFS threshold | 1 MB | `UPLOAD_SIZE_THRESHOLD_TO_ENFORCE_LFS` |
| Maximum file count | 100,000 | `UPLOAD_MAX_FILE_COUNT` |
| Files per directory | 50,000 | `UPLOAD_MAX_FILE_COUNT_IN_DIR` |
| Total normal file size | 500 MB | `UPLOAD_NORMAL_FILE_SIZE_TOTAL_LIMIT` |

Files exceeding the LFS threshold are automatically configured for Git Large File Storage to optimize repository performance.

Sources: [modelscope/hub/constants.py:46-54]()

### File Pattern Filtering

Upload operations support include/exclude patterns for selective file uploading:

- `allow_patterns`: Glob patterns for files to include
- `ignore_patterns`: Glob patterns for files to exclude  
- Pattern precedence: `allow_patterns` > `ignore_patterns`

The `convert_patterns()` utility function normalizes pattern specifications from strings or lists.

Sources: [modelscope/hub/utils/utils.py:50-66](), [modelscope/cli/upload.py:172-173]()

## Git Operations and Version Control

### Git Command Wrapper

The `GitCommandWrapper` class provides a high-level interface for Git operations with built-in error handling and authentication:

```mermaid
graph TD
    subgraph "Git Operations"
        Clone["`clone()`"]
        Add["`add()`"]
        Commit["`commit()`"]
        Push["`push()`"]
        Tag["`tag()`"]
        PushTag["`push_tag()`"]
    end
    
    subgraph "Authentication"
        ConfigAuth["`config_auth_token()`"]
        AddToken["`_add_token()`"]
        RemoveToken["`remove_token_from_url()`"]
    end
    
    subgraph "LFS Support"
        LfsInstall["`git_lfs_install()`"]
        LfsCheck["`is_lfs_installed()`"]
        ListLfs["`list_lfs_files()`"]
    end
    
    subgraph "Command Execution"
        RunGitCommand["`_run_git_command()`"]
        ErrorHandling["`GitError handling`"]
    end
    
    Clone --> ConfigAuth
    Push --> ConfigAuth
    ConfigAuth --> AddToken
    ConfigAuth --> RunGitCommand
    RunGitCommand --> ErrorHandling
    
    Clone --> LfsCheck
    LfsCheck --> LfsInstall
```

Sources: [modelscope/hub/git.py:24-267]()

### Repository Class Integration

The `Repository` class provides a higher-level abstraction over Git operations, managing the complete lifecycle of repository interactions:

- **Initialization**: Clones repository if not present locally
- **Authentication**: Configures Git credentials automatically  
- **LFS Setup**: Initializes Git LFS if available
- **User Configuration**: Sets up Git user.name and user.email from stored credentials

Sources: [modelscope/hub/repository.py:18-199]()

### Branch and Tag Management

ModelScope supports both branch-based and tag-based versioning:

```mermaid
graph LR
    subgraph "Version Control"
        Master["`master branch`"]
        DevBranch["`development branches`"]
        Tags["`version tags`"]
    end
    
    subgraph "Operations"
        NewBranch["`new_branch()`"]
        Checkout["`checkout()`"]
        TagAndPush["`tag_and_push()`"]
    end
    
    subgraph "Remote Tracking"
        GetRemoteBranches["`get_remote_branches()`"]
        ValidRevision["`get_valid_revision()`"]
    end
    
    Master --> NewBranch
    NewBranch --> DevBranch
    DevBranch --> TagAndPush
    TagAndPush --> Tags
    
    GetRemoteBranches --> ValidRevision
    Tags --> ValidRevision
```

The system automatically handles revision resolution, defaulting to the latest stable tag or master branch depending on release mode configuration.

Sources: [modelscope/hub/git.py:186-266](), [modelscope/hub/api.py:714-791]()

## Repository Management Operations

### Model Deletion

Repository deletion is handled through the `delete_model()` and `delete_repo()` methods:

```mermaid
sequenceDiagram
    participant Client
    participant HubApi
    participant AuthSystem
    participant Hub["ModelScope Hub"]
    
    Client->>HubApi: "delete_model(model_id)"
    HubApi->>AuthSystem: "get_cookies()"
    AuthSystem->>HubApi: "authentication cookies"
    HubApi->>Hub: "DELETE /api/v1/models/{model_id}"
    Hub->>HubApi: "deletion confirmation"
    HubApi->>Client: "success/error response"
```

Sources: [modelscope/hub/api.py:243-267](), [modelscope/hub/api.py:419-444]()

### Repository Information Retrieval

The API provides methods for querying repository metadata and file listings:

- `get_model()`: Retrieves model information and metadata
- `list_models()`: Lists models within an organization or user account
- `get_model_files()`: Retrieves file listings for a specific revision
- `repo_exists()`: Checks repository existence and accessibility

Sources: [modelscope/hub/api.py:274-316](), [modelscope/hub/api.py:600-638]()

### Legacy Upload Methods

The codebase includes deprecated upload methods that are maintained for backward compatibility:

- `push_model()`: Legacy method using direct Git operations (deprecated)
- `Repository.push()`: Direct repository push (deprecated)

These methods issue deprecation warnings directing users to modern upload APIs or direct Git command usage.

Sources: [modelscope/hub/api.py:456-598](), [modelscope/hub/repository.py:112-158]()

## Command Line Interface

### Upload Command Structure

The CLI upload command provides a user-friendly interface for repository operations:

```mermaid
graph TD
    subgraph "Command Parsing"
        RepoId["`repo_id argument`"]
        LocalPath["`local_path argument`"]
        PathInRepo["`path_in_repo argument`"]
    end
    
    subgraph "Path Resolution"
        CheckFile["`Check if file`"]
        CheckDir["`Check if directory`"]
        ResolveTarget["`Resolve target path`"]
    end
    
    subgraph "Upload Execution"
        UploadFile["`api.upload_file()`"]
        UploadFolder["`api.upload_folder()`"]
    end
    
    RepoId --> CheckFile
    LocalPath --> CheckFile
    CheckFile -->|"Single file"| UploadFile
    CheckFile -->|"Directory"| CheckDir
    CheckDir --> UploadFolder
    
    PathInRepo --> ResolveTarget
    ResolveTarget --> UploadFile
    ResolveTarget --> UploadFolder
```

The command automatically infers upload intentions based on argument patterns and local filesystem structure.

Sources: [modelscope/cli/upload.py:98-181]()

### Error Handling and Validation

The upload system implements comprehensive error handling for common failure scenarios:

- **Authentication errors**: Missing or invalid tokens
- **Permission errors**: Insufficient repository access rights
- **Validation errors**: File size, count, or pattern violations
- **Git errors**: Repository conflicts, network issues, or command failures

Sources: [modelscope/hub/errors.py:17-51](), [modelscope/cli/upload.py:146-152]()

---

# Page: HuggingFace Integration

# HuggingFace Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/__init__.py](modelscope/__init__.py)
- [modelscope/hub/check_model.py](modelscope/hub/check_model.py)
- [modelscope/hub/push_to_hub.py](modelscope/hub/push_to_hub.py)
- [modelscope/models/base/base_model.py](modelscope/models/base/base_model.py)
- [modelscope/models/nlp/mglm/requirements.txt](modelscope/models/nlp/mglm/requirements.txt)
- [modelscope/pipelines/accelerate/vllm.py](modelscope/pipelines/accelerate/vllm.py)
- [modelscope/pipelines/multi_modal/ovis_vl_pipeline.py](modelscope/pipelines/multi_modal/ovis_vl_pipeline.py)
- [modelscope/pipelines/nlp/llm_pipeline.py](modelscope/pipelines/nlp/llm_pipeline.py)
- [modelscope/pipelines/util.py](modelscope/pipelines/util.py)
- [modelscope/utils/automodel_utils.py](modelscope/utils/automodel_utils.py)
- [modelscope/utils/error.py](modelscope/utils/error.py)
- [modelscope/utils/hf_util/__init__.py](modelscope/utils/hf_util/__init__.py)
- [modelscope/utils/hf_util/auto_class.py](modelscope/utils/hf_util/auto_class.py)
- [modelscope/utils/hf_util/patcher.py](modelscope/utils/hf_util/patcher.py)
- [modelscope/utils/hf_util/pipeline_builder.py](modelscope/utils/hf_util/pipeline_builder.py)
- [modelscope/utils/import_utils.py](modelscope/utils/import_utils.py)
- [requirements/nlp.txt](requirements/nlp.txt)
- [tests/pipelines/test_llm_pipeline.py](tests/pipelines/test_llm_pipeline.py)
- [tests/utils/test_hf_util.py](tests/utils/test_hf_util.py)

</details>



This document covers ModelScope's comprehensive HuggingFace integration system, which provides transparent compatibility with HuggingFace models, Hub APIs, and pipelines while redirecting operations to use ModelScope's infrastructure. The integration enables users to load HuggingFace models from ModelScope Hub without code changes, and allows ModelScope to leverage the extensive HuggingFace ecosystem.

For information about ModelScope Hub's native functionality, see [3](#3). For details about ModelScope's core pipeline system, see [2.2](#2.2).

## Integration Architecture

ModelScope's HuggingFace integration operates through a sophisticated patching system that intercepts HuggingFace library calls and transparently redirects them to ModelScope's infrastructure. The system consists of three main components: model class patching, Hub API patching, and pipeline integration.

```mermaid
graph TB
    subgraph "User Code"
        UserApp["User Application"]
        HFCalls["HuggingFace API Calls"]
    end
    
    subgraph "ModelScope HF Integration"
        Patcher["_patch_pretrained_class()"]
        HubPatcher["_patch_hub()"]
        ContextMgr["patch_context()"]
        AutoClasses["Auto* Classes"]
    end
    
    subgraph "Patched Components"
        PatchedModels["Patched Model Classes"]
        PatchedHub["Patched Hub APIs"]
        PatchedPipelines["Patched Pipelines"]
    end
    
    subgraph "ModelScope Infrastructure"
        MSHub["ModelScope Hub"]
        MSDownload["snapshot_download()"]
        MSCache["Local Cache"]
    end
    
    UserApp --> HFCalls
    HFCalls --> Patcher
    HFCalls --> HubPatcher
    
    Patcher --> PatchedModels
    HubPatcher --> PatchedHub
    ContextMgr --> Patcher
    ContextMgr --> HubPatcher
    
    PatchedModels --> MSDownload
    PatchedHub --> MSHub
    PatchedPipelines --> MSDownload
    
    MSDownload --> MSHub
    MSDownload --> MSCache
    
    AutoClasses --> PatchedModels
```

Sources: [modelscope/utils/hf_util/patcher.py:797-804](), [modelscope/utils/hf_util/__init__.py:1-4](), [modelscope/__init__.py:112-148]()

## Model Class Patching System

The core of HuggingFace integration is the `_patch_pretrained_class()` function, which dynamically discovers and patches HuggingFace model classes to redirect their `from_pretrained()` calls to ModelScope Hub.

### Dynamic Class Discovery

The system automatically discovers HuggingFace classes across multiple libraries using AST scanning and import structure analysis:

```mermaid
graph LR
    subgraph "Library Discovery"
        GetModules["get_all_imported_modules()"]
        TransformersLib["transformers"]
        PeftLib["peft"] 
        DiffusersLib["diffusers"]
    end
    
    subgraph "Class Filtering"
        IncludePatterns["Include Patterns"]
        AutoModels["Auto.*"]
        LlamaModels["Llama.*"]
        QwenModels["Qwen.*"]
    end
    
    subgraph "Patching Process"
        ClassWrapper["ClassWrapper"]
        MethodPatch["Method Patching"]
        WrapStrategy["Wrap Strategy"]
    end
    
    GetModules --> TransformersLib
    GetModules --> PeftLib
    GetModules --> DiffusersLib
    
    TransformersLib --> IncludePatterns
    IncludePatterns --> AutoModels
    IncludePatterns --> LlamaModels
    IncludePatterns --> QwenModels
    
    AutoModels --> ClassWrapper
    ClassWrapper --> MethodPatch
    MethodPatch --> WrapStrategy
```

Sources: [modelscope/utils/hf_util/patcher.py:32-131](), [modelscope/utils/hf_util/patcher.py:35-49]()

### Method Patching Strategy

The system employs two patching strategies depending on the target class characteristics:

1. **Direct Method Replacement**: For classes where methods can be safely replaced
2. **Class Wrapping**: For pipeline classes and classes requiring `save_pretrained` support

```mermaid
graph TD
    subgraph "Patching Decision"
        HasFromPretrained{"hasattr(cls, 'from_pretrained')"}
        HasSavePretrained{"hasattr(cls, 'save_pretrained')"}
        IsPipeline{"'pipeline' in name.lower()"}
    end
    
    subgraph "Direct Patching"
        PatchMethod["patch_pretrained_model_name_or_path()"]
        PatchConfig["patch_get_config_dict()"]
        PatchPeft["patch_peft_model_id()"]
    end
    
    subgraph "Class Wrapping"
        GetWrapped["get_wrapped_class()"]
        ClassWrapper["ClassWrapper inheritance"]
        FilePattern["file_pattern_context()"]
    end
    
    HasFromPretrained -->|Yes| HasSavePretrained
    HasSavePretrained -->|No| PatchMethod
    HasSavePretrained -->|Yes| IsPipeline
    IsPipeline -->|Yes| GetWrapped
    
    PatchMethod --> PatchConfig
    PatchMethod --> PatchPeft
    
    GetWrapped --> ClassWrapper
    ClassWrapper --> FilePattern
```

Sources: [modelscope/utils/hf_util/patcher.py:395-435](), [modelscope/utils/hf_util/patcher.py:207-371]()

### Model Directory Resolution

The patched classes use `get_model_dir()` to transparently handle both local and remote model paths:

```mermaid
graph LR
    subgraph "Path Resolution"
        ModelPath["pretrained_model_name_or_path"]
        PathExists{"os.path.exists()"}
        SnapshotDownload["snapshot_download()"]
        LocalPath["Local Directory"]
    end
    
    subgraph "File Filtering"
        Subfolder["subfolder parameter"]
        IgnorePattern["ignore_file_pattern"]
        AllowPattern["allow_file_pattern"]
    end
    
    ModelPath --> PathExists
    PathExists -->|No| SnapshotDownload
    PathExists -->|Yes| LocalPath
    
    SnapshotDownload --> Subfolder
    Subfolder --> IgnorePattern
    IgnorePattern --> AllowPattern
```

Sources: [modelscope/utils/hf_util/patcher.py:144-168](), [modelscope/utils/hf_util/patcher.py:18-29]()

## Hub API Integration

ModelScope patches HuggingFace Hub API functions to redirect operations to ModelScope's infrastructure while maintaining API compatibility.

### Core Hub Functions

The system patches key HuggingFace Hub functions to work with ModelScope Hub:

| HuggingFace Function | ModelScope Replacement | Purpose |
|---------------------|------------------------|---------|
| `hf_hub_download` | `_file_download` | File downloading |
| `file_exists` | `_file_exists` | File existence checking |
| `whoami` | `_whoami` | User authentication |
| `create_repo` | `create_repo` | Repository creation |
| `upload_folder` | `upload_folder` | Folder uploading |
| `upload_file` | `upload_file` | File uploading |

Sources: [modelscope/utils/hf_util/patcher.py:460-735]()

### Authentication and Repository Management

The patched Hub API integrates with ModelScope's authentication system and repository management:

```mermaid
graph TB
    subgraph "Authentication Flow"
        HFToken["HuggingFace Token"]
        MSLogin["ModelScope Login"]
        MSConfig["ModelScopeConfig"]
    end
    
    subgraph "Repository Operations"
        CreateRepo["create_repo()"]
        UploadFolder["upload_folder()"]
        UploadFile["upload_file()"]
        CreateCommit["create_commit()"]
    end
    
    subgraph "ModelScope Backend"
        HubApi["HubApi"]
        PushToHub["push_to_hub()"]
        Repository["Repository"]
    end
    
    HFToken --> MSLogin
    MSLogin --> MSConfig
    
    CreateRepo --> HubApi
    UploadFolder --> PushToHub
    UploadFile --> PushToHub
    CreateCommit --> Repository
    
    HubApi --> Repository
    PushToHub --> Repository
```

Sources: [modelscope/utils/hf_util/patcher.py:527-533](), [modelscope/utils/hf_util/patcher.py:534-558](), [modelscope/utils/hf_util/patcher.py:561-593]()

## Auto Classes Integration

ModelScope provides seamless integration with HuggingFace's Auto* classes through type-safe wrappers and automatic patching.

### Available Auto Classes

The integration supports the complete range of HuggingFace Auto classes:

```mermaid
graph TB
    subgraph "Core Auto Classes"
        AutoModel["AutoModel"]
        AutoConfig["AutoConfig"]
        AutoTokenizer["AutoTokenizer"]
        AutoProcessor["AutoProcessor"]
    end
    
    subgraph "Task-Specific Auto Classes"
        AutoModelForCausalLM["AutoModelForCausalLM"]
        AutoModelForSeq2SeqLM["AutoModelForSeq2SeqLM"]
        AutoModelForSequenceClassification["AutoModelForSequenceClassification"]
        AutoModelForTokenClassification["AutoModelForTokenClassification"]
    end
    
    subgraph "Vision Auto Classes"
        AutoModelForImageClassification["AutoModelForImageClassification"]
        AutoModelForObjectDetection["AutoModelForObjectDetection"]
        AutoModelForImageSegmentation["AutoModelForImageSegmentation"]
    end
    
    subgraph "Audio Auto Classes"
        AutoModelForAudioClassification["AutoModelForAudioClassification"]
        AutoModelForSpeechSeq2Seq["AutoModelForSpeechSeq2Seq"]
    end
```

Sources: [modelscope/utils/hf_util/auto_class.py:4-76](), [modelscope/__init__.py:36-60]()

### Model Loading Strategy

The system determines the appropriate loading strategy based on model characteristics and configuration:

```mermaid
graph TD
    subgraph "Loading Decision"
        CanLoadByMS{"can_load_by_ms()"}
        UseHF{"use_hf parameter"}
        AutoModel["HF AutoModel"]
        MSModel["MS Model"]
    end
    
    subgraph "HF AutoModel Selection"
        GetAutoModel["get_hf_automodel_class()"]
        TaskMapping["Task-to-AutoModel mapping"]
        ConfigCheck["_can_load_by_hf_automodel()"]
    end
    
    subgraph "Fallback Logic"
        CausalLM["AutoModelForCausalLM"]
        Seq2SeqLM["AutoModelForSeq2SeqLM"]
        FallbackCheck{"Seq2Seq compatibility"}
    end
    
    CanLoadByMS -->|Yes| UseHF
    UseHF -->|False| MSModel
    UseHF -->|True/None| GetAutoModel
    
    GetAutoModel --> TaskMapping
    TaskMapping --> ConfigCheck
    ConfigCheck -->|Fail| FallbackCheck
    FallbackCheck --> Seq2SeqLM
    ConfigCheck -->|Pass| AutoModel
```

Sources: [modelscope/utils/automodel_utils.py:79-127](), [modelscope/utils/automodel_utils.py:56-76]()

## Pipeline Integration

ModelScope's HuggingFace integration extends to pipeline support, enabling seamless use of HuggingFace pipelines with ModelScope models.

### Pipeline Builder System

The `hf_pipeline()` function provides a patched version of HuggingFace's pipeline constructor:

```mermaid
graph LR
    subgraph "Pipeline Construction"
        HFPipeline["hf_pipeline()"]
        TaskCheck["check_task()"]
        ModelDownload["snapshot_download()"]
        PipelineClass["Pipeline Class"]
    end
    
    subgraph "Model Handling"
        ModelPath["Model Path"]
        DeviceMapping["Device Mapping"]
        FrameworkSelect["Framework Selection"]
    end
    
    subgraph "Pipeline Patching"
        GetPipelineClass["_get_hf_pipeline_class()"]
        PatchClass["_patch_pretrained_class()"]
        PatchedPipeline["Patched Pipeline"]
    end
    
    HFPipeline --> TaskCheck
    TaskCheck --> ModelDownload
    ModelDownload --> ModelPath
    
    ModelPath --> DeviceMapping
    DeviceMapping --> FrameworkSelect
    
    GetPipelineClass --> PatchClass
    PatchClass --> PatchedPipeline
```

Sources: [modelscope/utils/hf_util/pipeline_builder.py:28-54](), [modelscope/utils/hf_util/pipeline_builder.py:18-25]()

### LLM Pipeline Integration

The `LLMPipeline` class demonstrates advanced integration with HuggingFace models for large language model inference:

```mermaid
graph TB
    subgraph "LLM Pipeline Architecture"
        LLMPipeline["LLMPipeline"]
        AutoModelForCausalLM["AutoModelForCausalLM"]
        AutoTokenizer["AutoTokenizer"]
        StreamGenerate["stream_generate()"]
    end
    
    subgraph "Model Loading"
        InitiateModel["initiate_single_model()"]
        SwiftModel["Swift Integration"]
        VLLMFramework["VLLM Framework"]
        TorchModel["PyTorch Model"]
    end
    
    subgraph "Message Formatting"
        FormatMessages["format_messages()"]
        AdapterRegistry["LLMAdapterRegistry"]
        ChatGLM["ChatGLM Format"]
        Llama["Llama Format"]
    end
    
    LLMPipeline --> InitiateModel
    InitiateModel --> SwiftModel
    InitiateModel --> VLLMFramework
    InitiateModel --> TorchModel
    
    LLMPipeline --> FormatMessages
    FormatMessages --> AdapterRegistry
    AdapterRegistry --> ChatGLM
    AdapterRegistry --> Llama
```

Sources: [modelscope/pipelines/nlp/llm_pipeline.py:82-431](), [modelscope/pipelines/nlp/llm_pipeline.py:86-145]()

## Context Management

ModelScope provides flexible context management for controlling when HuggingFace patching is active, allowing fine-grained control over integration behavior.

### Patch Context System

The `patch_context()` function provides a context manager for temporary patching:

```mermaid
graph LR
    subgraph "Context Management"
        PatchContext["patch_context()"]
        PatchHub["patch_hub()"]
        UnpatchHub["unpatch_hub()"]
    end
    
    subgraph "Patch Operations"
        PatchPretrained["_patch_pretrained_class()"]
        PatchHubAPI["_patch_hub()"]
        GetModules["get_all_imported_modules()"]
    end
    
    subgraph "Unpatch Operations"
        UnpatchPretrained["_unpatch_pretrained_class()"]
        UnpatchHubAPI["_unpatch_hub()"]
        RestoreOriginal["Restore Original Methods"]
    end
    
    PatchContext --> PatchHub
    PatchHub --> PatchPretrained
    PatchHub --> PatchHubAPI
    PatchPretrained --> GetModules
    
    PatchContext --> UnpatchHub
    UnpatchHub --> UnpatchPretrained
    UnpatchHub --> UnpatchHubAPI
    UnpatchHubAPI --> RestoreOriginal
```

Sources: [modelscope/utils/hf_util/patcher.py:807-811](), [modelscope/utils/hf_util/patcher.py:797-804]()

### Global Integration

ModelScope also provides automatic patching through the main module import system:

```mermaid
graph TD
    subgraph "Import-Time Integration"
        LazyImport["LazyImportModule"]
        ExtraObjects["extra_objects"]
        TryImportHF["try_import_from_hf()"]
    end
    
    subgraph "Dynamic Discovery"
        HFPackages["['transformers', 'peft', 'diffusers']"]
        ImportModule["importlib.import_module()"]
        PatchWrapped["_patch_pretrained_class(wrap=True)"]
    end
    
    subgraph "Error Handling"
        ImportError["ImportError"]
        FallbackMessage["Cannot import available module"]
    end
    
    LazyImport --> ExtraObjects
    ExtraObjects --> TryImportHF
    TryImportHF --> HFPackages
    
    HFPackages --> ImportModule
    ImportModule --> PatchWrapped
    ImportModule --> ImportError
    ImportError --> FallbackMessage
```

Sources: [modelscope/__init__.py:121-137](), [modelscope/__init__.py:139-148]()

## Usage Patterns

### Basic Model Loading

```python
# Transparent HuggingFace model loading from ModelScope Hub
from modelscope import AutoTokenizer, AutoModelForCausalLM

tokenizer = AutoTokenizer.from_pretrained('baichuan-inc/Baichuan2-7B-Chat')
model = AutoModelForCausalLM.from_pretrained('baichuan-inc/baichuan-7B')
```

### Context-Based Usage

```python
# Temporary patching for specific operations
from modelscope.utils.hf_util import patch_context

with patch_context():
    from transformers import AutoModel
    model = AutoModel.from_pretrained('iic/nlp_structbert_sentiment-classification_chinese-tiny')
```

### Pipeline Integration

```python
# HuggingFace pipeline with ModelScope models
from modelscope.utils.hf_util import hf_pipeline

pipeline = hf_pipeline(
    task='question-answering',
    model='damotestx/distilbert-base-cased-distilled-squad'
)
```

Sources: [tests/utils/test_hf_util.py:106-129](), [tests/utils/test_hf_util.py:261-278]()

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/hub/mcp/__init__.py](modelscope/hub/mcp/__init__.py)
- [modelscope/hub/mcp/api.py](modelscope/hub/mcp/api.py)
- [modelscope/msdatasets/__init__.py](modelscope/msdatasets/__init__.py)
- [modelscope/msdatasets/context/dataset_context_config.py](modelscope/msdatasets/context/dataset_context_config.py)
- [modelscope/msdatasets/data_files/data_files_manager.py](modelscope/msdatasets/data_files/data_files_manager.py)
- [modelscope/msdatasets/data_loader/data_loader.py](modelscope/msdatasets/data_loader/data_loader.py)
- [modelscope/msdatasets/data_loader/data_loader_manager.py](modelscope/msdatasets/data_loader/data_loader_manager.py)
- [modelscope/msdatasets/dataset_cls/__init__.py](modelscope/msdatasets/dataset_cls/__init__.py)
- [modelscope/msdatasets/dataset_cls/dataset.py](modelscope/msdatasets/dataset_cls/dataset.py)
- [modelscope/msdatasets/download/dataset_builder.py](modelscope/msdatasets/download/dataset_builder.py)
- [modelscope/msdatasets/download/download_config.py](modelscope/msdatasets/download/download_config.py)
- [modelscope/msdatasets/download/download_manager.py](modelscope/msdatasets/download/download_manager.py)
- [modelscope/msdatasets/meta/data_meta_manager.py](modelscope/msdatasets/meta/data_meta_manager.py)
- [modelscope/msdatasets/ms_dataset.py](modelscope/msdatasets/ms_dataset.py)
- [modelscope/msdatasets/utils/dataset_utils.py](modelscope/msdatasets/utils/dataset_utils.py)
- [modelscope/msdatasets/utils/hf_datasets_util.py](modelscope/msdatasets/utils/hf_datasets_util.py)
- [modelscope/msdatasets/utils/hf_file_utils.py](modelscope/msdatasets/utils/hf_file_utils.py)
- [modelscope/msdatasets/utils/maxcompute_utils.py](modelscope/msdatasets/utils/maxcompute_utils.py)
- [modelscope/msdatasets/utils/oss_utils.py](modelscope/msdatasets/utils/oss_utils.py)
- [modelscope/msdatasets/utils/upload_utils.py](modelscope/msdatasets/utils/upload_utils.py)
- [requirements/datasets.txt](requirements/datasets.txt)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/hub.txt](requirements/hub.txt)
- [tests/hub/test_ai_site.py](tests/hub/test_ai_site.py)
- [tests/msdatasets/test_general_datasets.py](tests/msdatasets/test_general_datasets.py)
- [tests/msdatasets/test_load_meta_jsonl.py](tests/msdatasets/test_load_meta_jsonl.py)
- [tests/msdatasets/test_ms_dataset.py](tests/msdatasets/test_ms_dataset.py)
- [tests/msdatasets/test_virgo_dataset.py](tests/msdatasets/test_virgo_dataset.py)

</details>



The Dataset System provides unified data access and management capabilities across multiple data sources, formats, and modalities in ModelScope. This system abstracts away the complexities of loading datasets from various hubs (ModelScope Hub, HuggingFace Hub), local storage, and streaming sources through a single `MsDataset` interface. It handles caching, download management, format conversion, and preprocessing pipelines to support both training and inference workflows.

For model loading and management, see [Models and Backbones](#2.3). For data preprocessing components, see [Preprocessors and Templates](#2.4). For training system integration, see [Training System](#5).

## Core Architecture

```mermaid
graph TB
    subgraph "User Interface"
        MsDataset["MsDataset"]
        LoadMethod["MsDataset.load()"]
    end
    
    subgraph "Data Source Layer"
        MSHub["ModelScope Hub"]
        HFHub["HuggingFace Hub"] 
        LocalFS["Local Files"]
        Streaming["Streaming Sources"]
    end
    
    subgraph "Data Loader Management"
        LoaderManager["DataLoaderManager"]
        LocalLoader["LocalDataLoaderManager"]
        RemoteLoader["RemoteDataLoaderManager"]
    end
    
    subgraph "Dataset Context & Config"
        ContextConfig["DatasetContextConfig"]
        MetaConfig["DataMetaConfig"]
        DownloadConfig["DataDownloadConfig"]
    end
    
    subgraph "Data Processing Pipeline"
        MetaManager["DataMetaManager"]
        FilesManager["DataFilesManager"]
        DownloadManager["DataDownloadManager"]
        StreamingManager["DataStreamingDownloadManager"]
    end
    
    subgraph "Dataset Builders"
        CsvBuilder["CsvDatasetBuilder"]
        IterableBuilder["IterableDatasetBuilder"]
        TaskBuilder["TaskSpecificDatasetBuilder"]
    end
    
    subgraph "Dataset Types"
        HFDataset["HuggingFace Dataset"]
        ExternalDataset["ExternalDataset"]
        NativeIterable["NativeIterableDataset"]
    end
    
    MsDataset --> LoadMethod
    LoadMethod --> ContextConfig
    ContextConfig --> LoaderManager
    
    LoaderManager --> LocalLoader
    LoaderManager --> RemoteLoader
    
    LocalLoader --> LocalFS
    RemoteLoader --> MSHub
    RemoteLoader --> HFHub
    
    RemoteLoader --> MetaManager
    MetaManager --> FilesManager
    FilesManager --> DownloadManager
    FilesManager --> StreamingManager
    
    FilesManager --> CsvBuilder
    FilesManager --> IterableBuilder
    FilesManager --> TaskBuilder
    
    CsvBuilder --> HFDataset
    IterableBuilder --> NativeIterable
    TaskBuilder --> ExternalDataset
    
    DownloadManager --> MSHub
    StreamingManager --> Streaming
```

**Sources:** [modelscope/msdatasets/ms_dataset.py:51-368](), [modelscope/msdatasets/data_loader/data_loader_manager.py:32-153](), [modelscope/msdatasets/context/dataset_context_config.py:11-105]()

## MsDataset Interface

The `MsDataset` class serves as the primary interface for dataset operations, providing a unified API for loading datasets from multiple sources.

```mermaid
graph LR
    subgraph "MsDataset Core Methods"
        Load["load()"]
        ToTorch["to_torch_dataset()"]
        ToTF["to_tf_dataset()"]
        ToHF["to_hf_dataset()"]
        ToCustom["to_custom_dataset()"]
    end
    
    subgraph "Dataset Sources"
        MSHubSource["hub=Hubs.modelscope"]
        HFHubSource["hub=Hubs.huggingface"] 
        LocalSource["Local files/directories"]
        ListSource["Python list"]
    end
    
    subgraph "Output Formats"
        TorchDataset["torch.utils.data.Dataset"]
        TFDataset["tf.data.Dataset"]
        HFDataset["datasets.Dataset"]
        CustomDataset["Custom Dataset Classes"]
    end
    
    Load --> MSHubSource
    Load --> HFHubSource
    Load --> LocalSource
    Load --> ListSource
    
    ToTorch --> TorchDataset
    ToTF --> TFDataset
    ToHF --> HFDataset
    ToCustom --> CustomDataset
```

The `MsDataset.load()` method supports extensive configuration options:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dataset_name` | `str` or `list` | Dataset identifier or list of data |
| `namespace` | `str` | Dataset namespace (for ModelScope Hub) |
| `hub` | `Hubs` | Source hub (modelscope, huggingface) |
| `subset_name` | `str` | Dataset subset identifier |
| `split` | `str` | Data split (train, test, validation) |
| `use_streaming` | `bool` | Enable streaming mode for large datasets |
| `cache_dir` | `str` | Local cache directory |
| `trust_remote_code` | `bool` | Allow execution of remote code |

**Sources:** [modelscope/msdatasets/ms_dataset.py:152-368](), [modelscope/msdatasets/ms_dataset.py:541-656]()

## Data Sources and Hub Integration

The system supports multiple data sources through a unified loading mechanism:

```mermaid
graph TB
    subgraph "Hub Integration Flow"
        HubDecision{"Hub Type?"}
        MSHubFlow["ModelScope Hub Flow"]
        HFHubFlow["HuggingFace Hub Flow"]
        LocalFlow["Local File Flow"]
    end
    
    subgraph "ModelScope Hub Processing"
        MSApi["HubApi"]
        DatasetInfo["get_dataset_id_and_type()"]
        GeneralDataset["DatasetFormations.general"]
        CustomDataset["Custom Dataset Types"]
    end
    
    subgraph "HuggingFace Integration"
        HFPatch["HF Integration Patches"]
        HFDatasetLoad["datasets.load_dataset()"]
        HFCompatible["HF Compatible Format"]
    end
    
    subgraph "Local Processing"
        PackagedModules["_PACKAGED_DATASETS_MODULES"]
        LocalLoader["LocalDataLoaderManager"]
        HFLocalLoader["HF_DATA_LOADER"]
    end
    
    HubDecision -->|modelscope| MSHubFlow
    HubDecision -->|huggingface| HFHubFlow  
    HubDecision -->|local| LocalFlow
    
    MSHubFlow --> MSApi
    MSApi --> DatasetInfo
    DatasetInfo --> GeneralDataset
    DatasetInfo --> CustomDataset
    
    HFHubFlow --> HFPatch
    HFPatch --> HFDatasetLoad
    HFDatasetLoad --> HFCompatible
    
    LocalFlow --> PackagedModules
    PackagedModules --> LocalLoader
    LocalLoader --> HFLocalLoader
```

The ModelScope Hub integration uses specialized utilities for handling different dataset formations:

**Sources:** [modelscope/msdatasets/ms_dataset.py:292-341](), [modelscope/msdatasets/utils/hf_datasets_util.py:113-201](), [modelscope/msdatasets/data_loader/data_loader_manager.py:95-153]()

## Dataset Loading Pipeline

The dataset loading process follows a structured pipeline with context management and caching:

```mermaid
graph TD
    subgraph "Loading Pipeline"
        ContextInit["DatasetContextConfig"]
        LoaderSelection["DataLoaderManager Selection"]
        MetaFetch["DataMetaManager.fetch_meta_files()"]
        StructureParse["parse_dataset_structure()"]
        FilesManager["DataFilesManager"]
        BuilderSelection["Builder Selection"]
        DataFetch["Data Download & Processing"]
    end
    
    subgraph "Context Configuration"
        AuthConfig["OssAuthConfig / VirgoAuthConfig"]
        DownloadConfig["DataDownloadConfig"]
        MetaConfig["DataMetaConfig"]
    end
    
    subgraph "Builder Types"
        CsvBuilder["CsvDatasetBuilder"]
        IterableBuilder["IterableDatasetBuilder"] 
        TaskBuilder["TaskSpecificDatasetBuilder"]
        VirgoBuilder["VirgoDataset"]
    end
    
    ContextInit --> AuthConfig
    ContextInit --> DownloadConfig
    ContextInit --> MetaConfig
    
    LoaderSelection --> MetaFetch
    MetaFetch --> StructureParse
    StructureParse --> FilesManager
    
    FilesManager --> BuilderSelection
    BuilderSelection --> CsvBuilder
    BuilderSelection --> IterableBuilder
    BuilderSelection --> TaskBuilder
    BuilderSelection --> VirgoBuilder
    
    BuilderSelection --> DataFetch
```

The pipeline handles different dataset formations and streaming modes:

- **CSV Datasets**: Use `CsvDatasetBuilder` for structured data with metadata files
- **Streaming Datasets**: Use `IterableDatasetBuilder` for large-scale data access
- **Task-Specific**: Use `TaskSpecificDatasetBuilder` for specialized dataset types
- **Virgo Datasets**: Use `VirgoDataset` for Virgo data source integration

**Sources:** [modelscope/msdatasets/data_loader/data_loader.py:65-160](), [modelscope/msdatasets/meta/data_meta_manager.py:20-198](), [modelscope/msdatasets/data_files/data_files_manager.py:20-117]()

## Dataset Types and Builders

The system supports multiple dataset types through specialized builder classes:

```mermaid
graph TB
    subgraph "Dataset Builder Hierarchy"
        BaseBuilder["DatasetBuilder (HF)"]
        CsvBuilder["CsvDatasetBuilder"]
        IterableBuilder["IterableDatasetBuilder"]
        TaskBuilder["TaskSpecificDatasetBuilder"]
    end
    
    subgraph "Dataset Output Types"
        HFDataset["datasets.Dataset"]
        HFDatasetDict["datasets.DatasetDict"]
        IterableDataset["datasets.IterableDataset"]
        ExternalDataset["ExternalDataset"]
        NativeIterable["NativeIterableDataset"]
    end
    
    subgraph "File Format Support"
        CSVFiles["CSV Files"]
        JSONFiles["JSON/JSONL Files"]
        ParquetFiles["Parquet Files"]
        ImageFiles["Image Files"]
        AudioFiles["Audio Files"]
    end
    
    BaseBuilder --> CsvBuilder
    BaseBuilder --> IterableBuilder
    CsvBuilder --> TaskBuilder
    
    CsvBuilder --> HFDataset
    CsvBuilder --> HFDatasetDict
    IterableBuilder --> IterableDataset
    IterableBuilder --> NativeIterable
    TaskBuilder --> ExternalDataset
    
    CsvBuilder --> CSVFiles
    IterableBuilder --> JSONFiles
    TaskBuilder --> ParquetFiles
    TaskBuilder --> ImageFiles
    TaskBuilder --> AudioFiles
```

### ExternalDataset

The `ExternalDataset` class handles custom dataset formats and directory structures:

```python
class ExternalDataset(object):
    def __init__(self, split_path_dict, config_kwargs):
        self.split_path_dict = split_path_dict
        self.config_kwargs = copy.deepcopy(config_kwargs)
        self.spec_extension_dataset = None
```

### NativeIterableDataset

The `NativeIterableDataset` extends HuggingFace's `IterableDataset` for streaming support:

```python
class NativeIterableDataset(IterableDataset):
    def __init__(self, ex_iterable, info, split, stream_batch_size=1):
        super().__init__(ex_iterable=ex_iterable, info=info, split=split)
        self.stream_batch_size = stream_batch_size
```

**Sources:** [modelscope/msdatasets/dataset_cls/dataset.py:23-91](), [modelscope/msdatasets/dataset_cls/dataset.py:93-183](), [modelscope/msdatasets/download/dataset_builder.py:38-253]()

## Caching and Download Management

The dataset system implements sophisticated caching and download management:

```mermaid
graph TB
    subgraph "Cache Management"
        CacheDir["MS_DATASETS_CACHE"]
        VersionCache["namespace/dataset/version/"]
        MetaCache["meta/"]
        DataCache["data_files/"]
    end
    
    subgraph "Download Strategies"
        ReuseMode["REUSE_DATASET_IF_EXISTS"]
        ForceMode["FORCE_REDOWNLOAD"]
        FileLock["FileLock Management"]
    end
    
    subgraph "OSS Integration"
        OssUtils["OssUtilities"]
        StsAuth["STS Authentication"]
        ResumableDownload["Resumable Downloads"]
    end
    
    subgraph "HF File Utils"
        HFCache["get_from_cache_ms()"]
        HttpGet["http_get_ms()"]
        HashFilename["hash_url_to_filename()"]
    end
    
    CacheDir --> VersionCache
    VersionCache --> MetaCache
    VersionCache --> DataCache
    
    ReuseMode --> FileLock
    ForceMode --> FileLock
    
    OssUtils --> StsAuth
    OssUtils --> ResumableDownload
    
    HFCache --> HttpGet
    HFCache --> HashFilename
```

The download configuration supports multiple parameters:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `DataDownloadConfig` | Download settings | Cache dir, force download, num processes |
| `OssUtilities` | OSS file operations | Authentication, resumable transfers |
| `FileLock` | Concurrent access control | Prevents parallel downloads |
| `get_from_cache_ms()` | File caching | ETag validation, resumable downloads |

**Sources:** [modelscope/msdatasets/download/download_config.py:8-24](), [modelscope/msdatasets/utils/oss_utils.py:26-168](), [modelscope/msdatasets/utils/hf_file_utils.py:140-347]()

## Data Processing and Transformation

The dataset system provides multiple transformation and processing options:

```mermaid
graph LR
    subgraph "Input Formats"
        RawData["Raw Data Files"]
        MetaCSV["Metadata CSV"]
        JSONLFiles["JSONL Files"]
        FileReferences["File References (:FILE)"]
    end
    
    subgraph "Processing Pipeline"
        FieldTransform["Field Transformation"]
        FileResolution["File Path Resolution"]
        Preprocessing["Preprocessor Application"]
        FormatConversion["Format Conversion"]
    end
    
    subgraph "Output Frameworks"
        TorchOutput["PyTorch Dataset"]
        TFOutput["TensorFlow Dataset"]
        HFOutput["HuggingFace Dataset"]
        CustomOutput["Custom Dataset"]
    end
    
    RawData --> FieldTransform
    MetaCSV --> FieldTransform
    JSONLFiles --> FieldTransform
    FileReferences --> FileResolution
    
    FieldTransform --> Preprocessing
    FileResolution --> Preprocessing
    Preprocessing --> FormatConversion
    
    FormatConversion --> TorchOutput
    FormatConversion --> TFOutput
    FormatConversion --> HFOutput
    FormatConversion --> CustomOutput
```

### Framework-Specific Conversions

The system provides optimized conversions for different ML frameworks:

**PyTorch Integration:**
- `to_torch_dataset()` creates `torch.utils.data.Dataset` instances
- Supports preprocessor pipelines and tensor conversion
- Handles numeric/non-numeric data type filtering

**TensorFlow Integration:**
- `to_tf_dataset()` creates `tf.data.Dataset` instances  
- Supports batch processing and shuffling
- Includes label column separation

**Sources:** [modelscope/msdatasets/ms_dataset.py:673-753](), [modelscope/msdatasets/ms_dataset.py:754-832](), [modelscope/msdatasets/download/dataset_builder.py:134-160]()

## Streaming and Large Dataset Support

For large-scale datasets, the system provides streaming capabilities:

```mermaid
graph TB
    subgraph "Streaming Architecture"
        StreamConfig["use_streaming=True"]
        StreamManager["DataStreamingDownloadManager"]
        IterableBuilder["IterableDatasetBuilder"]
        NativeIterable["NativeIterableDataset"]
    end
    
    subgraph "Streaming Features"
        ProgressiveDL["Progressive Download"]
        BatchProcessing["Batch Processing"]
        MemoryEfficent["Memory Efficient"]
        OnDemandAccess["On-Demand Access"]
    end
    
    subgraph "Use Cases"
        LargeDatasets["Large Scale Datasets"]
        RemoteData["Remote Data Access"]
        LimitedMemory["Limited Memory Environments"]
        RealTimeProcessing["Real-time Processing"]
    end
    
    StreamConfig --> StreamManager
    StreamManager --> IterableBuilder
    IterableBuilder --> NativeIterable
    
    NativeIterable --> ProgressiveDL
    NativeIterable --> BatchProcessing
    NativeIterable --> MemoryEfficent
    NativeIterable --> OnDemandAccess
    
    ProgressiveDL --> LargeDatasets
    BatchProcessing --> RemoteData
    MemoryEfficent --> LimitedMemory
    OnDemandAccess --> RealTimeProcessing
```

**Sources:** [modelscope/msdatasets/download/dataset_builder.py:303-454](), [modelscope/msdatasets/dataset_cls/dataset.py:93-183](), [modelscope/msdatasets/download/download_manager.py:45-74]()

## Integration with Training and Inference

The Dataset System integrates seamlessly with ModelScope's training and inference pipelines:

```mermaid
graph LR
    subgraph "Dataset Output"
        MsDataset["MsDataset"]
        TorchDataset["torch.utils.data.Dataset"] 
        CustomDataset["Custom Dataset Classes"]
    end
    
    subgraph "Training Integration"
        DataLoader["torch.utils.data.DataLoader"]
        Preprocessor["Preprocessor Pipeline"]
        Trainer["EpochBasedTrainer"]
    end
    
    subgraph "Inference Integration"
        Pipeline["Pipeline Components"]
        BatchInference["Batch Processing"]
        StreamingInference["Streaming Inference"]
    end
    
    MsDataset --> TorchDataset
    MsDataset --> CustomDataset
    
    TorchDataset --> DataLoader
    CustomDataset --> Preprocessor
    DataLoader --> Trainer
    Preprocessor --> Trainer
    
    MsDataset --> Pipeline
    Pipeline --> BatchInference
    Pipeline --> StreamingInference
```

The system supports multiple integration patterns for different use cases:

- **Training Workflows**: Direct integration with `EpochBasedTrainer` through PyTorch DataLoaders
- **Pipeline Processing**: Seamless data feeding to inference pipelines
- **Custom Preprocessing**: Extensible preprocessor system for domain-specific transformations
- **Multi-modal Support**: Unified handling of text, image, audio, and structured data

**Sources:** [modelscope/msdatasets/ms_dataset.py:834-1001](), [tests/msdatasets/test_ms_dataset.py:124-165](), [modelscope/msdatasets/dataset_cls/custom_datasets/builder.py:1-50]()

---

# Page: Using MsDataset

# Using MsDataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/hub/mcp/__init__.py](modelscope/hub/mcp/__init__.py)
- [modelscope/hub/mcp/api.py](modelscope/hub/mcp/api.py)
- [modelscope/msdatasets/__init__.py](modelscope/msdatasets/__init__.py)
- [modelscope/msdatasets/context/dataset_context_config.py](modelscope/msdatasets/context/dataset_context_config.py)
- [modelscope/msdatasets/data_files/data_files_manager.py](modelscope/msdatasets/data_files/data_files_manager.py)
- [modelscope/msdatasets/data_loader/data_loader.py](modelscope/msdatasets/data_loader/data_loader.py)
- [modelscope/msdatasets/data_loader/data_loader_manager.py](modelscope/msdatasets/data_loader/data_loader_manager.py)
- [modelscope/msdatasets/dataset_cls/__init__.py](modelscope/msdatasets/dataset_cls/__init__.py)
- [modelscope/msdatasets/dataset_cls/dataset.py](modelscope/msdatasets/dataset_cls/dataset.py)
- [modelscope/msdatasets/download/dataset_builder.py](modelscope/msdatasets/download/dataset_builder.py)
- [modelscope/msdatasets/download/download_config.py](modelscope/msdatasets/download/download_config.py)
- [modelscope/msdatasets/download/download_manager.py](modelscope/msdatasets/download/download_manager.py)
- [modelscope/msdatasets/meta/data_meta_manager.py](modelscope/msdatasets/meta/data_meta_manager.py)
- [modelscope/msdatasets/ms_dataset.py](modelscope/msdatasets/ms_dataset.py)
- [modelscope/msdatasets/utils/dataset_utils.py](modelscope/msdatasets/utils/dataset_utils.py)
- [modelscope/msdatasets/utils/hf_datasets_util.py](modelscope/msdatasets/utils/hf_datasets_util.py)
- [modelscope/msdatasets/utils/hf_file_utils.py](modelscope/msdatasets/utils/hf_file_utils.py)
- [modelscope/msdatasets/utils/maxcompute_utils.py](modelscope/msdatasets/utils/maxcompute_utils.py)
- [modelscope/msdatasets/utils/oss_utils.py](modelscope/msdatasets/utils/oss_utils.py)
- [modelscope/msdatasets/utils/upload_utils.py](modelscope/msdatasets/utils/upload_utils.py)
- [requirements/datasets.txt](requirements/datasets.txt)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/hub.txt](requirements/hub.txt)
- [tests/hub/test_ai_site.py](tests/hub/test_ai_site.py)
- [tests/msdatasets/test_general_datasets.py](tests/msdatasets/test_general_datasets.py)
- [tests/msdatasets/test_load_meta_jsonl.py](tests/msdatasets/test_load_meta_jsonl.py)
- [tests/msdatasets/test_ms_dataset.py](tests/msdatasets/test_ms_dataset.py)
- [tests/msdatasets/test_virgo_dataset.py](tests/msdatasets/test_virgo_dataset.py)

</details>



This document covers the practical usage of MsDataset, ModelScope's unified dataset interface for loading and managing datasets from multiple sources. MsDataset provides a single API to access datasets from ModelScope Hub, HuggingFace Hub, and local storage while offering seamless integration with PyTorch and TensorFlow.

For information about the broader dataset system architecture, see [Dataset System](#4). For advanced data loading patterns and streaming capabilities, see [Advanced Data Loading](#4.2).

## Overview

MsDataset serves as the primary entry point for dataset operations in ModelScope. It wraps HuggingFace's datasets library while adding ModelScope-specific functionality including OSS integration, custom dataset builders, and multi-hub support.

```mermaid
graph TB
    subgraph "Data Sources"
        MSHub["ModelScope Hub"]
        HFHub["HuggingFace Hub"] 
        Local["Local Files"]
        Custom["Custom Data"]
    end
    
    subgraph "MsDataset Core"
        LoadMethod["MsDataset.load()"]
        CoreDS["MsDataset Instance"]
        HFWrapper["_hf_ds (HuggingFace Dataset)"]
    end
    
    subgraph "Output Formats"
        PyTorch["PyTorch Dataset"]
        TensorFlow["TensorFlow Dataset"]
        HFFormat["HuggingFace Dataset"]
        Native["Native Format"]
    end
    
    MSHub --> LoadMethod
    HFHub --> LoadMethod
    Local --> LoadMethod
    Custom --> LoadMethod
    
    LoadMethod --> CoreDS
    CoreDS --> HFWrapper
    
    CoreDS --> PyTorch
    CoreDS --> TensorFlow
    CoreDS --> HFFormat
    CoreDS --> Native
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:51-210]()

## Basic Dataset Loading

The `MsDataset.load()` method provides the primary interface for loading datasets. It automatically detects the data source and applies the appropriate loading strategy.

### Simple Loading Examples

```python
# Load from ModelScope Hub
dataset = MsDataset.load('your-namespace/dataset-name')

# Load specific split
train_data = MsDataset.load('your-namespace/dataset-name', split='train')

# Load from HuggingFace Hub
hf_dataset = MsDataset.load('dataset-name', hub=Hubs.huggingface)

# Load local CSV file
local_data = MsDataset.load('./data.csv')
```

### Loading with Configuration

```mermaid
graph LR
    subgraph "Load Parameters"
        DN["dataset_name"]
        NS["namespace"]
        SP["split"]
        SS["subset_name"]
        HB["hub"]
        CF["custom_cfg"]
    end
    
    subgraph "Load Process"
        DC["DatasetContextConfig"]
        LM["LocalDataLoaderManager"]
        RM["RemoteDataLoaderManager"]
    end
    
    subgraph "Result"
        MS["MsDataset"]
        DD["Dataset Dict"]
    end
    
    DN --> DC
    NS --> DC
    SP --> DC
    SS --> DC
    HB --> DC
    CF --> DC
    
    DC --> LM
    DC --> RM
    
    LM --> MS
    RM --> MS
    LM --> DD
    RM --> DD
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:152-367](), [modelscope/msdatasets/data_loader/data_loader_manager.py:32-153]()

## Loading from Different Sources

### ModelScope Hub

ModelScope Hub supports two dataset formations: general datasets (CSV-based) and HuggingFace-compatible datasets with Python scripts.

```python
# General dataset with metadata
dataset = MsDataset.load(
    dataset_name='clue',
    namespace='modelscope', 
    subset_name='afqmc',
    split='train',
    version='v1.0.0'
)

# With streaming for large datasets
dataset = MsDataset.load(
    dataset_name='large-dataset',
    use_streaming=True,
    stream_batch_size=100
)
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:292-341]()

### HuggingFace Hub

```python
from modelscope.utils.constant import Hubs

# Load from HuggingFace with explicit hub specification
dataset = MsDataset.load(
    'glue',
    subset_name='sst2',
    hub=Hubs.huggingface,
    split='train'
)
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:281-291]()

### Local Data Sources

MsDataset supports various local data formats through HuggingFace's packaged modules:

```python
# Single CSV file
dataset = MsDataset.load('/path/to/data.csv')

# Directory with multiple files
dataset = MsDataset.load('/path/to/data_directory/')

# Python list as dataset
dataset = MsDataset.load(['item1', 'item2', 'item3'], target='text')
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:266-279](), [modelscope/msdatasets/data_loader/data_loader_manager.py:43-92]()

## Dataset Format Conversions

### PyTorch Integration

```python
# Basic conversion
torch_dataset = dataset.to_torch_dataset(
    columns=['input_text', 'label'],
    to_tensor=True
)

# With preprocessors
from modelscope.preprocessors import TextClassificationTransformersPreprocessor

preprocessor = TextClassificationTransformersPreprocessor(
    model_dir='/path/to/model',
    first_sequence='text'
)

torch_dataset = dataset.to_torch_dataset(
    preprocessors=preprocessor,
    columns=['text', 'label']
)

# Use with PyTorch DataLoader
from torch.utils.data import DataLoader
dataloader = DataLoader(torch_dataset, batch_size=32, shuffle=True)
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:541-589](), [modelscope/msdatasets/ms_dataset.py:673-752]()

### TensorFlow Integration

```python
# Convert to TensorFlow dataset
tf_dataset = dataset.to_tf_dataset(
    batch_size=32,
    shuffle=True,
    preprocessors=preprocessor,
    columns=['text'],
    label_cols=['label'],
    drop_remainder=True
)

# Use with TensorFlow training
model.fit(tf_dataset, epochs=10)
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:591-655](), [modelscope/msdatasets/ms_dataset.py:754-832]()

## Streaming Datasets

For large datasets, MsDataset supports streaming to avoid loading everything into memory:

```mermaid
graph TB
    subgraph "Streaming Architecture"
        SRC["Data Source"]
        ITR["IterableDatasetBuilder"]
        STREAM["NativeIterableDataset"]
        BATCH["Batched Iterator"]
    end
    
    subgraph "Processing"
        DL["DataStreamingDownloadManager"]
        PROC["_download_item()"]
        CACHE["Local Cache"]
    end
    
    SRC --> ITR
    ITR --> STREAM
    STREAM --> BATCH
    
    DL --> PROC
    PROC --> CACHE
    CACHE --> BATCH
```

```python
# Enable streaming mode
dataset = MsDataset.load(
    'large-dataset',
    use_streaming=True,
    stream_batch_size=1000
)

# Iterate through streaming dataset
for batch in dataset:
    # Process batch
    process_batch(batch)
```

**Sources**: [modelscope/msdatasets/dataset_cls/dataset.py:93-183](), [modelscope/msdatasets/download/dataset_builder.py:303-454]()

## Custom Dataset Integration

MsDataset supports custom dataset classes through the `custom_cfg` parameter:

```python
from modelscope.utils.config import Config

# Load with custom configuration
config = Config.from_file('custom_config.json')
dataset = MsDataset.load(
    'custom-dataset',
    custom_cfg=config,
    split='train'
)

# Check if custom dataset was applied
if dataset.is_custom:
    print("Using custom dataset implementation")
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:834-879](), [modelscope/msdatasets/dataset_cls/custom_datasets/builder.py:22]()

## Data Preprocessing Integration

MsDataset integrates with ModelScope's preprocessor system:

```mermaid
graph LR
    subgraph "Dataset Flow"
        RAW["Raw Dataset"]
        PREP["Preprocessor"]
        PROC["Processed Data"]
    end
    
    subgraph "Preprocessor Types"
        TXT["TextClassificationTransformersPreprocessor"]
        IMG["ImagePreprocessor"] 
        AUD["AudioPreprocessor"]
        CUST["Custom Preprocessor"]
    end
    
    RAW --> PREP
    PREP --> PROC
    
    TXT --> PREP
    IMG --> PREP
    AUD --> PREP
    CUST --> PREP
```

```python
# Text preprocessing example
preprocessor = TextClassificationTransformersPreprocessor(
    model_dir='damo/nlp_structbert_sentence-similarity_chinese-tiny',
    first_sequence='premise',
    second_sequence='hypothesis'
)

# Apply to dataset
processed_dataset = dataset.to_torch_dataset(
    preprocessors=preprocessor,
    columns=['premise', 'hypothesis', 'label']
)
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:673-752](), [tests/msdatasets/test_ms_dataset.py:124-142]()

## Dataset Context and Configuration

The loading process uses `DatasetContextConfig` to manage all configuration parameters:

```mermaid
graph TB
    subgraph "Configuration Management"
        CTX["DatasetContextConfig"]
        META["DataMetaConfig"]
        DL["DataDownloadConfig"]
        AUTH["AuthConfig"]
    end
    
    subgraph "Context Properties"
        NAME["dataset_name"]
        NS["namespace"]
        VER["version"]
        SPLIT["split"]
        CACHE["cache_root_dir"]
        MODE["download_mode"]
    end
    
    CTX --> META
    CTX --> DL  
    CTX --> AUTH
    
    NAME --> CTX
    NS --> CTX
    VER --> CTX
    SPLIT --> CTX
    CACHE --> CTX
    MODE --> CTX
```

**Sources**: [modelscope/msdatasets/context/dataset_context_config.py:11-105](), [modelscope/msdatasets/ms_dataset.py:248-265]()

## Error Handling and Edge Cases

Common error scenarios and their handling:

```python
# Handle missing datasets
try:
    dataset = MsDataset.load('non-existent/dataset')
except FileNotFoundError as e:
    print(f"Dataset not found: {e}")

# Handle authentication issues
try:
    dataset = MsDataset.load('private/dataset', token='your-token')
except ConnectionError as e:
    print(f"Authentication failed: {e}")

# Handle format mismatches
if dataset.target not in dataset._hf_ds.features:
    raise TypeError(f"Target column not found in dataset features")
```

**Sources**: [modelscope/msdatasets/ms_dataset.py:69-73](), [modelscope/msdatasets/ms_dataset.py:212-247]()

---

# Page: Advanced Data Loading

# Advanced Data Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/hub/mcp/__init__.py](modelscope/hub/mcp/__init__.py)
- [modelscope/hub/mcp/api.py](modelscope/hub/mcp/api.py)
- [modelscope/msdatasets/__init__.py](modelscope/msdatasets/__init__.py)
- [modelscope/msdatasets/context/dataset_context_config.py](modelscope/msdatasets/context/dataset_context_config.py)
- [modelscope/msdatasets/data_files/data_files_manager.py](modelscope/msdatasets/data_files/data_files_manager.py)
- [modelscope/msdatasets/data_loader/data_loader.py](modelscope/msdatasets/data_loader/data_loader.py)
- [modelscope/msdatasets/data_loader/data_loader_manager.py](modelscope/msdatasets/data_loader/data_loader_manager.py)
- [modelscope/msdatasets/dataset_cls/__init__.py](modelscope/msdatasets/dataset_cls/__init__.py)
- [modelscope/msdatasets/dataset_cls/dataset.py](modelscope/msdatasets/dataset_cls/dataset.py)
- [modelscope/msdatasets/download/dataset_builder.py](modelscope/msdatasets/download/dataset_builder.py)
- [modelscope/msdatasets/download/download_config.py](modelscope/msdatasets/download/download_config.py)
- [modelscope/msdatasets/download/download_manager.py](modelscope/msdatasets/download/download_manager.py)
- [modelscope/msdatasets/meta/data_meta_manager.py](modelscope/msdatasets/meta/data_meta_manager.py)
- [modelscope/msdatasets/ms_dataset.py](modelscope/msdatasets/ms_dataset.py)
- [modelscope/msdatasets/utils/dataset_utils.py](modelscope/msdatasets/utils/dataset_utils.py)
- [modelscope/msdatasets/utils/hf_datasets_util.py](modelscope/msdatasets/utils/hf_datasets_util.py)
- [modelscope/msdatasets/utils/hf_file_utils.py](modelscope/msdatasets/utils/hf_file_utils.py)
- [modelscope/msdatasets/utils/maxcompute_utils.py](modelscope/msdatasets/utils/maxcompute_utils.py)
- [modelscope/msdatasets/utils/oss_utils.py](modelscope/msdatasets/utils/oss_utils.py)
- [modelscope/msdatasets/utils/upload_utils.py](modelscope/msdatasets/utils/upload_utils.py)
- [requirements/datasets.txt](requirements/datasets.txt)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/hub.txt](requirements/hub.txt)
- [tests/hub/test_ai_site.py](tests/hub/test_ai_site.py)
- [tests/msdatasets/test_general_datasets.py](tests/msdatasets/test_general_datasets.py)
- [tests/msdatasets/test_load_meta_jsonl.py](tests/msdatasets/test_load_meta_jsonl.py)
- [tests/msdatasets/test_ms_dataset.py](tests/msdatasets/test_ms_dataset.py)
- [tests/msdatasets/test_virgo_dataset.py](tests/msdatasets/test_virgo_dataset.py)

</details>



This document covers advanced data loading capabilities in ModelScope's dataset system, including streaming datasets, custom data builders, multi-source integration, and optimized caching strategies. For basic dataset loading and usage patterns, see [Using MsDataset](#4.1).

## Streaming Data Processing

ModelScope provides native support for streaming large-scale datasets without loading entire datasets into memory. This is essential for processing datasets that exceed available RAM or for real-time data processing pipelines.

### Streaming Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        MS_Hub["ModelScope Hub"]
        HF_Hub["HuggingFace Hub"] 
        OSS["Object Storage"]
        Local["Local Files"]
    end
    
    subgraph "Streaming Pipeline"
        Stream_DL["DataStreamingDownloadManager"]
        Native_Iterator["NativeIterableDataset"]
        Batch_Processor["Stream Batch Processor"]
    end
    
    subgraph "Processing Layer"
        Preprocessor["Data Preprocessors"]
        Transform["Column Transformations"]
        Cache["Streaming Cache"]
    end
    
    subgraph "Consumer Layer"
        Iterator["Python Iterator"]
        Framework["ML Framework Integration"]
        Pipeline["Processing Pipeline"]
    end
    
    MS_Hub --> Stream_DL
    HF_Hub --> Stream_DL
    OSS --> Stream_DL
    Local --> Stream_DL
    
    Stream_DL --> Native_Iterator
    Native_Iterator --> Batch_Processor
    
    Batch_Processor --> Preprocessor
    Preprocessor --> Transform
    Transform --> Cache
    
    Cache --> Iterator
    Iterator --> Framework
    Iterator --> Pipeline
```

Sources: [modelscope/msdatasets/dataset_cls/dataset.py:93-183](), [modelscope/msdatasets/download/dataset_builder.py:303-504](), [modelscope/msdatasets/download/download_manager.py:45-74]()

### Enabling Streaming Mode

Streaming is enabled by setting `use_streaming=True` in the `MsDataset.load()` method:

```python
# Load large dataset in streaming mode
dataset = MsDataset.load(
    'large-dataset-name',
    use_streaming=True,
    stream_batch_size=10
)

# Process data iteratively
for batch in dataset:
    # Process batch without loading entire dataset
    process_batch(batch)
```

The `NativeIterableDataset` class handles the streaming implementation, providing progress tracking and automatic file downloading on-demand.

Sources: [modelscope/msdatasets/ms_dataset.py:169-199](), [modelscope/msdatasets/dataset_cls/dataset.py:96-182]()

## Custom Data Builders

ModelScope supports extensible data loading through custom dataset builders that can handle specialized data formats and processing requirements.

### Builder Architecture

```mermaid
graph TD
    subgraph "Dataset Builders"
        CSV_Builder["CsvDatasetBuilder"]
        Task_Builder["TaskSpecificDatasetBuilder"] 
        Iterable_Builder["IterableDatasetBuilder"]
        Custom_Builder["Custom Dataset Builders"]
    end
    
    subgraph "Data Sources"
        Meta_Files["Meta CSV Files"]
        ZIP_Files["ZIP Data Files"]
        External_Data["External Data Sources"]
        Stream_Data["Streaming Data"]
    end
    
    subgraph "Processing Components"
        DL_Manager["DataDownloadManager"]
        Stream_Manager["DataStreamingDownloadManager"]
        OSS_Utils["OssUtilities"]
        Transform_Pipeline["Data Transformation Pipeline"]
    end
    
    subgraph "Output Datasets"
        Standard_DS["Dataset/DatasetDict"]
        External_DS["ExternalDataset"]
        Iterable_DS["NativeIterableDataset"]
    end
    
    Meta_Files --> CSV_Builder
    ZIP_Files --> Task_Builder
    Stream_Data --> Iterable_Builder
    External_Data --> Custom_Builder
    
    CSV_Builder --> DL_Manager
    Task_Builder --> DL_Manager
    Iterable_Builder --> Stream_Manager
    Custom_Builder --> OSS_Utils
    
    DL_Manager --> Transform_Pipeline
    Stream_Manager --> Transform_Pipeline
    OSS_Utils --> Transform_Pipeline
    
    Transform_Pipeline --> Standard_DS
    Transform_Pipeline --> External_DS
    Transform_Pipeline --> Iterable_DS
```

Sources: [modelscope/msdatasets/download/dataset_builder.py:38-301](), [modelscope/msdatasets/data_files/data_files_manager.py:66-96]()

### ExternalDataset for Custom Formats

The `ExternalDataset` class enables loading data from custom directory structures and file formats:

```python
# Custom dataset with specific directory structure
custom_dataset = MsDataset.load(
    'custom-data-path',
    custom_cfg=custom_config
)

# Converts to custom dataset internally
if custom_cfg:
    dataset.to_custom_dataset(custom_cfg=custom_cfg)
```

The `ExternalDataset` automatically detects file extensions and creates appropriate loaders for supported formats defined in `EXTENSIONS_TO_LOAD`.

Sources: [modelscope/msdatasets/dataset_cls/dataset.py:23-91](), [modelscope/msdatasets/ms_dataset.py:276-278]()

## Multi-Source Data Integration

ModelScope provides seamless integration across multiple data sources, including transparent switching between hubs and unified caching.

### Multi-Hub Integration Flow

```mermaid
graph LR
    subgraph "Data Request"
        Load_Call["MsDataset.load()"]
        Hub_Detection["Hub Detection Logic"]
        Source_Resolution["Source Resolution"]
    end
    
    subgraph "Hub Sources"
        MS_Hub["ModelScope Hub<br/>hub=Hubs.modelscope"]
        HF_Hub["HuggingFace Hub<br/>hub=Hubs.huggingface"] 
        Local_Path["Local Files<br/>os.path.exists()"]
        Virgo_Hub["Virgo Hub<br/>hub=Hubs.virgo"]
    end
    
    subgraph "Loading Strategies"
        MS_Loader["RemoteDataLoaderManager<br/>MS_DATA_LOADER"]
        HF_Loader["HuggingFace load_dataset<br/>HF_DATA_LOADER"]
        Local_Loader["LocalDataLoaderManager<br/>HF_DATA_LOADER"]
        Virgo_Loader["VirgoDownloader"]
    end
    
    subgraph "Unified Cache"
        Cache_Manager["Cache Management"]
        Download_Config["DataDownloadConfig"]
        File_Utils["get_from_cache_ms"]
    end
    
    Load_Call --> Hub_Detection
    Hub_Detection --> Source_Resolution
    
    Source_Resolution --> MS_Hub
    Source_Resolution --> HF_Hub
    Source_Resolution --> Local_Path
    Source_Resolution --> Virgo_Hub
    
    MS_Hub --> MS_Loader
    HF_Hub --> HF_Loader
    Local_Path --> Local_Loader
    Virgo_Hub --> Virgo_Loader
    
    MS_Loader --> Cache_Manager
    HF_Loader --> Cache_Manager
    Local_Loader --> Download_Config
    Virgo_Loader --> File_Utils
```

Sources: [modelscope/msdatasets/ms_dataset.py:153-367](), [modelscope/msdatasets/data_loader/data_loader_manager.py:95-152]()

### Transparent HuggingFace Integration

ModelScope patches HuggingFace datasets to provide transparent access through ModelScope infrastructure:

The `hf_datasets_util.py` module provides custom implementations for:
- `_download_ms()` - Custom download handling
- `_dataset_info()` - Dataset metadata retrieval  
- `get_module_without_script()` - Script-less dataset loading
- `get_module_with_script()` - Python script-based datasets

Sources: [modelscope/msdatasets/utils/hf_datasets_util.py:92-111](), [modelscope/msdatasets/utils/hf_datasets_util.py:539-661]()

## Advanced Caching Strategies

ModelScope implements sophisticated caching mechanisms to optimize data access patterns and reduce redundant downloads.

### Cache Management Architecture

```mermaid
graph TB
    subgraph "Cache Layers"
        Meta_Cache["Meta File Cache<br/>dataset_name/version/meta/"]
        Data_Cache["Data File Cache<br/>dataset_name/version/data_files/"]
        OSS_Cache["OSS Download Cache"]
        HF_Cache["HuggingFace Cache Integration"]
    end
    
    subgraph "Cache Strategies"
        REUSE["DownloadMode.REUSE_DATASET_IF_EXISTS"]
        FORCE["DownloadMode.FORCE_REDOWNLOAD"]
        File_Lock["FileLock Coordination"]
        ETag_Validation["ETag Validation"]
    end
    
    subgraph "Cache Operations"
        Cache_Check["Cache Existence Check"]
        Download_Manager["Download Coordination"]
        Hash_Utils["URL Hash Utilities"]
        Resume_Download["Resumable Downloads"]
    end
    
    subgraph "Storage Backend"
        Local_FS["Local Filesystem"]
        OSS_Storage["Object Storage Service"]
        Remote_URLs["Remote URLs"]
    end
    
    REUSE --> Cache_Check
    FORCE --> Download_Manager
    File_Lock --> Download_Manager
    ETag_Validation --> Hash_Utils
    
    Cache_Check --> Meta_Cache
    Cache_Check --> Data_Cache
    Download_Manager --> OSS_Cache
    Download_Manager --> HF_Cache
    
    Hash_Utils --> Resume_Download
    Resume_Download --> Local_FS
    Resume_Download --> OSS_Storage
    Resume_Download --> Remote_URLs
```

Sources: [modelscope/msdatasets/meta/data_meta_manager.py:64-89](), [modelscope/msdatasets/utils/hf_file_utils.py:140-346](), [modelscope/msdatasets/utils/oss_utils.py:81-127]()

### Cache Configuration Options

The caching system supports multiple download modes and configurations:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `REUSE_DATASET_IF_EXISTS` | Use cached data if available | Normal operation |
| `FORCE_REDOWNLOAD` | Always download fresh data | Data updates, debugging |
| `use_etag=True` | Validate cache freshness | Ensure data consistency |
| `resume_download=True` | Resume interrupted downloads | Large file handling |

The `DataDownloadConfig` class manages download behavior and cache settings across the system.

Sources: [modelscope/msdatasets/download/download_config.py:8-24](), [modelscope/msdatasets/data_files/data_files_manager.py:39-64]()

## Large-Scale Data Processing

ModelScope provides specialized support for processing large datasets that require distributed access and efficient memory management.

### OSS Integration for Big Data

```mermaid
graph LR
    subgraph "Big Data Sources"
        OSS_Bucket["OSS Bucket Storage"]
        Meta_CSV["Meta CSV Files"]
        Data_Objects["Data Object Lists"]
        Stream_Sources["Streaming Sources"]
    end
    
    subgraph "OSS Utilities"
        Auth_Manager["STS Authentication"]
        Download_Manager["Resumable Downloads"] 
        Upload_Manager["Parallel Uploads"]
        Batch_Processor["Batch Processing"]
    end
    
    subgraph "Processing Pipeline"
        Object_Iterator["Object Iterator"]
        Transform_Pipeline["Data Transformations"]
        Chunk_Processor["Chunk Processing"]
        Progress_Tracker["Progress Tracking"]
    end
    
    subgraph "Output Handling"
        Streaming_Dataset["Streaming Output"]
        Batch_Dataset["Batch Output"]
        Framework_Integration["ML Framework Integration"]
    end
    
    OSS_Bucket --> Auth_Manager
    Meta_CSV --> Download_Manager
    Data_Objects --> Upload_Manager
    Stream_Sources --> Batch_Processor
    
    Auth_Manager --> Object_Iterator
    Download_Manager --> Transform_Pipeline
    Upload_Manager --> Chunk_Processor
    Batch_Processor --> Progress_Tracker
    
    Object_Iterator --> Streaming_Dataset
    Transform_Pipeline --> Batch_Dataset
    Chunk_Processor --> Framework_Integration
    Progress_Tracker --> Framework_Integration
```

Sources: [modelscope/msdatasets/utils/oss_utils.py:26-168](), [modelscope/msdatasets/utils/dataset_utils.py:173-242]()

### Batch Processing Configuration

For large-scale datasets, ModelScope supports batch processing with configurable parameters:

```python
# Configure batch processing for large datasets
dataset = MsDataset.load(
    'large-dataset',
    use_streaming=True,
    stream_batch_size=1000,
    num_proc=8  # Parallel processing
)

# Handle big data flag in meta configuration
args_dict = {
    'big_data': True,
    'batch_size': 1000
}
```

The system automatically detects big data scenarios through the `ARGS_BIG_DATA` flag in meta files and optimizes processing accordingly.

Sources: [modelscope/msdatasets/utils/dataset_utils.py:206-228](), [modelscope/msdatasets/download/dataset_builder.py:88-127]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cv/configuration.json](configs/cv/configuration.json)
- [modelscope/metrics/sequence_classification_metric.py](modelscope/metrics/sequence_classification_metric.py)
- [modelscope/pipelines/base.py](modelscope/pipelines/base.py)
- [modelscope/preprocessors/base.py](modelscope/preprocessors/base.py)
- [modelscope/trainers/default_config.py](modelscope/trainers/default_config.py)
- [modelscope/trainers/hooks/__init__.py](modelscope/trainers/hooks/__init__.py)
- [modelscope/trainers/hooks/distributed/__init__.py](modelscope/trainers/hooks/distributed/__init__.py)
- [modelscope/trainers/hooks/evaluation_hook.py](modelscope/trainers/hooks/evaluation_hook.py)
- [modelscope/trainers/hooks/hook.py](modelscope/trainers/hooks/hook.py)
- [modelscope/trainers/hooks/logger/base.py](modelscope/trainers/hooks/logger/base.py)
- [modelscope/trainers/hooks/logger/text_logger_hook.py](modelscope/trainers/hooks/logger/text_logger_hook.py)
- [modelscope/trainers/hooks/lr_scheduler_hook.py](modelscope/trainers/hooks/lr_scheduler_hook.py)
- [modelscope/trainers/hooks/optimizer/base.py](modelscope/trainers/hooks/optimizer/base.py)
- [modelscope/trainers/lrscheduler/warmup/base.py](modelscope/trainers/lrscheduler/warmup/base.py)
- [modelscope/trainers/nlp_trainer.py](modelscope/trainers/nlp_trainer.py)
- [modelscope/trainers/trainer.py](modelscope/trainers/trainer.py)
- [modelscope/trainers/utils/inference.py](modelscope/trainers/utils/inference.py)
- [modelscope/utils/checkpoint.py](modelscope/utils/checkpoint.py)
- [modelscope/utils/config.py](modelscope/utils/config.py)
- [modelscope/utils/data_utils.py](modelscope/utils/data_utils.py)
- [modelscope/utils/hub.py](modelscope/utils/hub.py)
- [modelscope/utils/json_utils.py](modelscope/utils/json_utils.py)
- [modelscope/utils/torch_utils.py](modelscope/utils/torch_utils.py)
- [tests/hub/test_hub_examples.py](tests/hub/test_hub_examples.py)
- [tests/pipelines/test_base.py](tests/pipelines/test_base.py)
- [tests/trainers/hooks/logger/test_tensorboard_hook.py](tests/trainers/hooks/logger/test_tensorboard_hook.py)
- [tests/trainers/hooks/test_checkpoint_hook.py](tests/trainers/hooks/test_checkpoint_hook.py)
- [tests/trainers/hooks/test_evaluation_hook.py](tests/trainers/hooks/test_evaluation_hook.py)
- [tests/trainers/hooks/test_lr_scheduler_hook.py](tests/trainers/hooks/test_lr_scheduler_hook.py)
- [tests/trainers/hooks/test_optimizer_hook.py](tests/trainers/hooks/test_optimizer_hook.py)
- [tests/trainers/hooks/test_timer_hook.py](tests/trainers/hooks/test_timer_hook.py)
- [tests/trainers/test_finetune_sequence_classification.py](tests/trainers/test_finetune_sequence_classification.py)
- [tests/trainers/test_trainer.py](tests/trainers/test_trainer.py)
- [tests/trainers/test_trainer_gpu.py](tests/trainers/test_trainer_gpu.py)
- [tests/trainers/test_trainer_with_nlp.py](tests/trainers/test_trainer_with_nlp.py)

</details>



The Training System provides ModelScope's core infrastructure for training machine learning models across various domains including computer vision, natural language processing, and audio processing. This system implements an epoch-based training framework with an extensible hook architecture for customizing training behavior, checkpoint management, evaluation, and distributed training scenarios.

For information about model inference and pipeline execution, see [Pipeline System](#2.2). For details about dataset loading and preprocessing, see [Dataset System](#4).

## Core Training Architecture

The training system is built around the `EpochBasedTrainer` class, which orchestrates the complete training lifecycle through a hook-based architecture. The trainer manages model training, evaluation, checkpointing, and logging through configurable hooks that execute at specific stages of the training process.

```mermaid
graph TB
    subgraph "EpochBasedTrainer Core"
        Trainer["EpochBasedTrainer<br/>[trainer.py:61]"]
        BaseTrainer["BaseTrainer<br/>[base.py]"]
        Config["Config<br/>[cfg]"]
        
        Trainer --> BaseTrainer
        Config --> Trainer
    end
    
    subgraph "Training Components"
        Model["model<br/>[TorchModel]"]
        Optimizer["optimizer<br/>[torch.optim]"]
        LRScheduler["lr_scheduler<br/>[torch.optim.lr_scheduler]"]
        DataLoader["train_dataloader<br/>eval_dataloader"]
        
        Trainer --> Model
        Trainer --> Optimizer
        Trainer --> LRScheduler
        Trainer --> DataLoader
    end
    
    subgraph "Hook System"
        HookRegistry["HOOKS<br/>[builder.py]"]
        HookList["_hooks: List[Hook]<br/>[trainer.py:132]"]
        Priority["Priority<br/>[priority.py]"]
        
        Trainer --> HookList
        HookRegistry --> HookList
        Priority --> HookList
    end
    
    subgraph "Training Lifecycle"
        TrainLoop["train_loop()<br/>[trainer.py:711]"]
        EvalLoop["evaluation_loop()<br/>[trainer.py:800]"]
        TrainStep["train_step()<br/>[trainer.py:852]"]
        
        Trainer --> TrainLoop
        Trainer --> EvalLoop
        TrainLoop --> TrainStep
    end
```

**Training System Core Components**

Sources: [modelscope/trainers/trainer.py:61-283](), [modelscope/trainers/base.py](), [modelscope/trainers/builder.py]()

## Hook-Based Architecture

The training system uses a priority-based hook system that allows modular customization of training behavior. Hooks execute at specific stages of the training lifecycle, enabling features like checkpointing, evaluation, logging, and optimization without modifying core trainer code.

```mermaid
graph LR
    subgraph "Hook Types"
        CheckpointHook["CheckpointHook<br/>[checkpoint_hook.py]"]
        EvaluationHook["EvaluationHook<br/>[evaluation_hook.py]"]
        TextLoggerHook["TextLoggerHook<br/>[text_logger_hook.py]"]
        TensorboardHook["TensorboardHook<br/>[tensorboard_hook.py]"]
        OptimizerHook["OptimizerHook<br/>[optimizer/base.py]"]
        LrSchedulerHook["LrSchedulerHook<br/>[lr_scheduler_hook.py]"]
    end
    
    subgraph "Hook Execution Stages"
        AfterInit["after_init<br/>[trainer.py:268]"]
        BeforeRun["before_run"]
        BeforeTrainEpoch["before_train_epoch"]
        BeforeTrainIter["before_train_iter"]
        AfterTrainIter["after_train_iter"]
        AfterTrainEpoch["after_train_epoch"]
        BeforeValEpoch["before_val_epoch"]
        AfterValEpoch["after_val_epoch"]
        AfterRun["after_run"]
    end
    
    subgraph "Priority System"
        VeryHigh["VERY_HIGH<br/>[priority.py]"]
        High["HIGH"]
        Normal["NORMAL"]
        Low["LOW"]
        VeryLow["VERY_LOW"]
    end
    
    subgraph "Hook Registration"
        HooksBuilder["HOOKS.register_module<br/>[builder.py]"]
        RegisterHook["register_hook()<br/>[trainer.py:262]"]
        InvokeHook["invoke_hook()<br/>[base.py]"]
    end
    
    HooksBuilder --> RegisterHook
    RegisterHook --> InvokeHook
    Priority --> InvokeHook
```

**Hook System Components and Execution Flow**

| Hook Type | Priority | Primary Function | Configuration Key |
|-----------|----------|------------------|-------------------|
| `CheckpointHook` | NORMAL | Model checkpoint saving | `train.checkpoint.period` |
| `BestCkptSaverHook` | NORMAL | Best model checkpoint saving | `train.checkpoint.best` |
| `EvaluationHook` | NORMAL | Model evaluation during training | `evaluation.period` |
| `TextLoggerHook` | LOW | Text-based logging | `train.logging` |
| `TensorboardHook` | LOW | TensorBoard visualization | `train.tensorboard` |
| `OptimizerHook` | HIGH | Gradient computation and optimization | Built-in |
| `LrSchedulerHook` | LOW | Learning rate scheduling | Built-in |

Sources: [modelscope/trainers/hooks/](), [modelscope/trainers/hooks/priority.py:8-20](), [modelscope/trainers/default_config.py:7-24]()

## Training Lifecycle Management

The `EpochBasedTrainer` implements a comprehensive training lifecycle with distinct phases for training, evaluation, and checkpointing. The lifecycle is managed through hook invocations at specific training stages.

```mermaid
graph TD
    subgraph "Initialization Phase"
        Init["__init__()<br/>[trainer.py:104]"]
        ConfigMerge["merge_cfg()<br/>[default_config.py:27]"]
        BuildModel["build_model()<br/>[trainer.py:810]"]
        BuildDataset["build_dataset()<br/>[trainer.py:510]"]
        RegisterHooks["register_hook_from_cfg()<br/>[trainer.py:262]"]
        AfterInitHook["invoke_hook(after_init)<br/>[trainer.py:268]"]
        
        Init --> ConfigMerge
        ConfigMerge --> BuildModel
        BuildModel --> BuildDataset
        BuildDataset --> RegisterHooks
        RegisterHooks --> AfterInitHook
    end
    
    subgraph "Training Phase"
        TrainCall["train()<br/>[trainer.py:684]"]
        TrainLoop["train_loop()<br/>[base.py]"]
        EpochLoop["for epoch in range(max_epochs)"]
        IterLoop["for data in train_dataloader"]
        TrainStep["train_step()<br/>[trainer.py:852]"]
        BackwardPass["loss.backward()"]
        OptimizerStep["optimizer.step()"]
        
        TrainCall --> TrainLoop
        TrainLoop --> EpochLoop
        EpochLoop --> IterLoop
        IterLoop --> TrainStep
        TrainStep --> BackwardPass
        BackwardPass --> OptimizerStep
    end
    
    subgraph "Evaluation Phase"
        EvaluationLoop["evaluation_loop()<br/>[trainer.py:800]"]
        EvalStep["evaluation_step()<br/>[base.py]"]
        MetricComputation["metric.evaluate()"]
        
        EvaluationLoop --> EvalStep
        EvalStep --> MetricComputation
    end
    
    subgraph "Hook Invocations"
        BeforeTrainEpoch["before_train_epoch"]
        BeforeTrainIter["before_train_iter"]
        AfterTrainIter["after_train_iter"]
        AfterTrainEpoch["after_train_epoch"]
        BeforeValEpoch["before_val_epoch"]
        AfterValEpoch["after_val_epoch"]
    end
    
    EpochLoop --> BeforeTrainEpoch
    IterLoop --> BeforeTrainIter
    OptimizerStep --> AfterTrainIter
    TrainLoop --> AfterTrainEpoch
    EvaluationLoop --> BeforeValEpoch
    MetricComputation --> AfterValEpoch
```

**Training Execution Flow and Hook Integration**

Sources: [modelscope/trainers/trainer.py:684-711](), [modelscope/trainers/base.py](), [modelscope/trainers/hooks/hook.py:15-21]()

## Configuration System

The training system uses a hierarchical configuration approach that merges default configurations with user-specified settings. Configuration supports both traditional hook-based setup and simplified key-based configuration.

```mermaid
graph TB
    subgraph "Configuration Sources"
        DefaultConfig["DEFAULT_HOOKS_CONFIG<br/>[default_config.py:7]"]
        UserConfig["cfg_file<br/>[JSON/YAML]"]
        CfgModifyFn["cfg_modify_fn<br/>[callable]"]
        KwargsConfig["**kwargs"]
    end
    
    subgraph "Configuration Processing"
        MergeCfg["merge_cfg()<br/>[default_config.py:27]"]
        MergeHooks["merge_hooks()<br/>[default_config.py:38]"]
        UpdateCfg["update_cfg()<br/>[default_config.py:47]"]
        RebuildConfig["rebuild_config()<br/>[trainer.py:402]"]
    end
    
    subgraph "Configuration Structure"
        TrainConfig["train:<br/>- work_dir<br/>- max_epochs<br/>- dataloader<br/>- optimizer<br/>- lr_scheduler<br/>- hooks"]
        EvalConfig["evaluation:<br/>- dataloader<br/>- metrics"]
        ModelConfig["model:<br/>- type<br/>- config"]
        PreprocessorConfig["preprocessor:<br/>- type<br/>- config"]
    end
    
    subgraph "Hook Configuration Mapping"
        KeyChainMap["_HOOK_KEY_CHAIN_MAP<br/>[default_config.py:19]"]
        CheckpointMapping["CheckpointHook -> train.checkpoint.period"]
        BestCkptMapping["BestCkptSaverHook -> train.checkpoint.best"]
        EvalMapping["EvaluationHook -> evaluation.period"]
        LogMapping["TextLoggerHook -> train.logging"]
    end
    
    DefaultConfig --> MergeCfg
    UserConfig --> MergeCfg
    MergeCfg --> MergeHooks
    MergeHooks --> UpdateCfg
    UpdateCfg --> RebuildConfig
    CfgModifyFn --> RebuildConfig
    
    KeyChainMap --> CheckpointMapping
    KeyChainMap --> BestCkptMapping
    KeyChainMap --> EvalMapping
    KeyChainMap --> LogMapping
```

**Configuration Processing and Hook Mapping**

Sources: [modelscope/trainers/default_config.py](), [modelscope/trainers/trainer.py:402-410](), [modelscope/utils/config.py]()

## Distributed Training Support

The training system supports distributed training through multiple backends including PyTorch DDP, DeepSpeed, and Megatron for large-scale model training. Distributed capabilities are managed through specialized hooks and parallel group management.

```mermaid
graph TB
    subgraph "Distributed Training Components"
        DDPHook["DDPHook<br/>[ddp_hook.py]"]
        DeepspeedHook["DeepspeedHook<br/>[deepspeed_hook.py]"]
        MegatronHook["MegatronHook<br/>[megatron_hook.py]"]
        
        ParallelGroups["parallel_groups<br/>[trainer.py:248]"]
        DpGroup["dp_group (Data Parallel)"]
        TpGroup["tp_group (Tensor Parallel)"]
        PpGroup["pp_group (Pipeline Parallel)"]
        
        ParallelGroups --> DpGroup
        ParallelGroups --> TpGroup
        ParallelGroups --> PpGroup
    end
    
    subgraph "Distributed Initialization"
        InitDist["init_dist()<br/>[trainer.py:339]"]
        Launcher["launcher: pytorch|mpi|slurm"]
        TorchUtils["torch_utils.init_dist()<br/>[torch_utils.py:51]"]
        
        Launcher --> InitDist
        InitDist --> TorchUtils
    end
    
    subgraph "Distributed Execution"
        PlaceModel["place_model()<br/>[trainer.py:294]"]
        ToParallel["to_parallel()<br/>[trainer.py:823]"]
        BuildParallel["build_parallel()<br/>[parallel/builder.py]"]
        
        PlaceModel --> ToParallel
        ToParallel --> BuildParallel
    end
    
    subgraph "Multi-GPU Evaluation"
        MultiGpuTest["multi_gpu_test()<br/>[utils/inference.py:80]"]
        CollectResults["collect_results_gpu()<br/>[utils/inference.py:250]"]
        DistReduce["dist.all_reduce()"]
        
        MultiGpuTest --> CollectResults
        CollectResults --> DistReduce
    end
    
    DDPHook --> ParallelGroups
    DeepspeedHook --> ParallelGroups
    MegatronHook --> ParallelGroups
```

**Distributed Training Architecture**

| Parallel Type | Group Property | Hook Class | Purpose |
|---------------|----------------|------------|---------|
| Data Parallel | `dp_group` | `DDPHook` | Distribute batches across GPUs |
| Tensor Parallel | `tp_group` | `MegatronHook` | Split model layers across GPUs |
| Pipeline Parallel | `pp_group` | `MegatronHook` | Split model stages across GPUs |

Sources: [modelscope/trainers/hooks/distributed/](), [modelscope/trainers/trainer.py:294-301](), [modelscope/trainers/utils/inference.py:80-176](), [modelscope/utils/torch_utils.py:51-121]()

## Specialized Trainers

The training system provides specialized trainer implementations for domain-specific requirements, including NLP tasks and efficient fine-tuning scenarios.

```mermaid
graph TB
    subgraph "Trainer Hierarchy"
        BaseTrainer["BaseTrainer<br/>[base.py]"]
        EpochBasedTrainer["EpochBasedTrainer<br/>[trainer.py:61]"]
        NlpTrainer["NlpEpochBasedTrainer<br/>[nlp_trainer.py:20]"]
        
        BaseTrainer --> EpochBasedTrainer
        EpochBasedTrainer --> NlpTrainer
    end
    
    subgraph "NLP Specializations"
        LabelProcessing["prepare_labels()<br/>[nlp_trainer.py:58]"]
        DatasetKeys["build_dataset_keys()<br/>[nlp_trainer.py:67]"]
        Label2Id["label2id mapping"]
        Id2Label["id2label mapping"]
        
        NlpTrainer --> LabelProcessing
        LabelProcessing --> Label2Id
        LabelProcessing --> Id2Label
        NlpTrainer --> DatasetKeys
    end
    
    subgraph "Efficient Tuning"
        SwiftHook["SwiftHook<br/>[swift_hook.py]"]
        TuneModule["tune_module()<br/>[trainer.py:285]"]
        EfficientTuners["efficient_tuners<br/>[LoRA, AdaLoRA, etc.]"]
        
        TuneModule --> SwiftHook
        SwiftHook --> EfficientTuners
    end
    
    subgraph "Trainer Registration"
        TrainersRegistry["TRAINERS<br/>[builder.py]"]
        DefaultTrainer["Trainers.default -> EpochBasedTrainer"]
        NlpBaseTrainer["Trainers.nlp_base_trainer -> NlpEpochBasedTrainer"]
        
        TrainersRegistry --> DefaultTrainer
        TrainersRegistry --> NlpBaseTrainer
    end
```

**Specialized Trainer Components and Registration**

Sources: [modelscope/trainers/nlp_trainer.py:19-56](), [modelscope/trainers/trainer.py:285-293](), [modelscope/trainers/hooks/swift/swift_hook.py](), [modelscope/trainers/builder.py]()

## Checkpointing and Model Persistence

The training system implements comprehensive checkpointing capabilities through dedicated hooks that manage model state persistence, best model tracking, and training resumption.

```mermaid
graph TB
    subgraph "Checkpoint Management"
        CheckpointHook["CheckpointHook<br/>[checkpoint_hook.py]"]
        BestCkptSaverHook["BestCkptSaverHook<br/>[checkpoint_hook.py]"]
        LoadCheckpointHook["LoadCheckpointHook<br/>[checkpoint_hook.py]"]
    end
    
    subgraph "Checkpoint Operations"
        SaveCheckpoint["save_checkpoint()<br/>[checkpoint.py:47]"]
        LoadCheckpoint["load_checkpoint()<br/>[checkpoint.py:118]"]
        SaveConfiguration["save_configuration()<br/>[checkpoint.py]"]
        
        CheckpointHook --> SaveCheckpoint
        LoadCheckpointHook --> LoadCheckpoint
        BestCkptSaverHook --> SaveConfiguration
    end
    
    subgraph "Checkpoint Content"
        StateDict["state_dict<br/>[model weights]"]
        OptimizerState["optimizer<br/>[optimizer state]"]
        LrSchedulerState["lr_scheduler<br/>[scheduler state]"]
        MetaInfo["meta<br/>[epoch, iter, metrics]"]
        
        SaveCheckpoint --> StateDict
        SaveCheckpoint --> OptimizerState
        SaveCheckpoint --> LrSchedulerState
        SaveCheckpoint --> MetaInfo
    end
    
    subgraph "Best Model Tracking"
        MetricKey["metric_key<br/>[accuracy, f1, loss]"]
        MaxCheckpointNum["max_checkpoint_num"]
        RestoreBest["restore_best"]
        
        BestCkptSaverHook --> MetricKey
        BestCkptSaverHook --> MaxCheckpointNum
        BestCkptSaverHook --> RestoreBest
    end
```

**Checkpoint System Architecture**

Sources: [modelscope/trainers/hooks/checkpoint/](), [modelscope/utils/checkpoint.py:47-156]()

## Logging and Monitoring

The training system provides comprehensive logging and monitoring capabilities through specialized hooks that output training metrics, visualizations, and progress tracking.

```mermaid
graph LR
    subgraph "Logging Components"
        TextLogger["TextLoggerHook<br/>[text_logger_hook.py:20]"]
        TensorboardHook["TensorboardHook<br/>[tensorboard_hook.py]"]
        LogBuffer["log_buffer<br/>[base.py]"]
    end
    
    subgraph "Log Output Types"
        ConsoleLog["Console Output<br/>[trainer.logger.info]"]
        JsonLog["JSON Log File<br/>[timestamp.log.json]"]
        TensorboardLog["TensorBoard Events<br/>[tensorboard_output/]"]
        
        TextLogger --> ConsoleLog
        TextLogger --> JsonLog
        TensorboardHook --> TensorboardLog
    end
    
    subgraph "Logged Metrics"
        TrainingMetrics["lr, loss, iter_time, data_load_time"]
        EvaluationMetrics["accuracy, f1, precision, recall"]
        SystemMetrics["memory, eta, epoch, iter"]
        
        LogBuffer --> TrainingMetrics
        LogBuffer --> EvaluationMetrics
        LogBuffer --> SystemMetrics
    end
    
    subgraph "Log Configuration"
        LogInterval["interval<br/>[logging frequency]"]
        LogDir["out_dir<br/>[log output directory]"]
        RoundingDigits["rounding_digits<br/>[float precision]"]
        
        TextLogger --> LogInterval
        TextLogger --> LogDir
        TextLogger --> RoundingDigits
    end
```

**Logging and Monitoring System**

Sources: [modelscope/trainers/hooks/logger/text_logger_hook.py:19-186](), [modelscope/trainers/hooks/logger/base.py](), [modelscope/trainers/base.py]()

---

# Page: EpochBasedTrainer

# EpochBasedTrainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cv/configuration.json](configs/cv/configuration.json)
- [modelscope/metrics/sequence_classification_metric.py](modelscope/metrics/sequence_classification_metric.py)
- [modelscope/pipelines/base.py](modelscope/pipelines/base.py)
- [modelscope/preprocessors/base.py](modelscope/preprocessors/base.py)
- [modelscope/trainers/default_config.py](modelscope/trainers/default_config.py)
- [modelscope/trainers/hooks/__init__.py](modelscope/trainers/hooks/__init__.py)
- [modelscope/trainers/hooks/distributed/__init__.py](modelscope/trainers/hooks/distributed/__init__.py)
- [modelscope/trainers/hooks/evaluation_hook.py](modelscope/trainers/hooks/evaluation_hook.py)
- [modelscope/trainers/hooks/hook.py](modelscope/trainers/hooks/hook.py)
- [modelscope/trainers/hooks/logger/base.py](modelscope/trainers/hooks/logger/base.py)
- [modelscope/trainers/hooks/logger/text_logger_hook.py](modelscope/trainers/hooks/logger/text_logger_hook.py)
- [modelscope/trainers/hooks/lr_scheduler_hook.py](modelscope/trainers/hooks/lr_scheduler_hook.py)
- [modelscope/trainers/hooks/optimizer/base.py](modelscope/trainers/hooks/optimizer/base.py)
- [modelscope/trainers/lrscheduler/warmup/base.py](modelscope/trainers/lrscheduler/warmup/base.py)
- [modelscope/trainers/nlp_trainer.py](modelscope/trainers/nlp_trainer.py)
- [modelscope/trainers/trainer.py](modelscope/trainers/trainer.py)
- [modelscope/trainers/utils/inference.py](modelscope/trainers/utils/inference.py)
- [modelscope/utils/checkpoint.py](modelscope/utils/checkpoint.py)
- [modelscope/utils/config.py](modelscope/utils/config.py)
- [modelscope/utils/data_utils.py](modelscope/utils/data_utils.py)
- [modelscope/utils/hub.py](modelscope/utils/hub.py)
- [modelscope/utils/json_utils.py](modelscope/utils/json_utils.py)
- [modelscope/utils/torch_utils.py](modelscope/utils/torch_utils.py)
- [tests/hub/test_hub_examples.py](tests/hub/test_hub_examples.py)
- [tests/pipelines/test_base.py](tests/pipelines/test_base.py)
- [tests/trainers/hooks/logger/test_tensorboard_hook.py](tests/trainers/hooks/logger/test_tensorboard_hook.py)
- [tests/trainers/hooks/test_checkpoint_hook.py](tests/trainers/hooks/test_checkpoint_hook.py)
- [tests/trainers/hooks/test_evaluation_hook.py](tests/trainers/hooks/test_evaluation_hook.py)
- [tests/trainers/hooks/test_lr_scheduler_hook.py](tests/trainers/hooks/test_lr_scheduler_hook.py)
- [tests/trainers/hooks/test_optimizer_hook.py](tests/trainers/hooks/test_optimizer_hook.py)
- [tests/trainers/hooks/test_timer_hook.py](tests/trainers/hooks/test_timer_hook.py)
- [tests/trainers/test_finetune_sequence_classification.py](tests/trainers/test_finetune_sequence_classification.py)
- [tests/trainers/test_trainer.py](tests/trainers/test_trainer.py)
- [tests/trainers/test_trainer_gpu.py](tests/trainers/test_trainer_gpu.py)
- [tests/trainers/test_trainer_with_nlp.py](tests/trainers/test_trainer_with_nlp.py)

</details>



The `EpochBasedTrainer` is ModelScope's primary training framework for PyTorch models, providing a comprehensive, epoch-based training loop with extensive customization options. This document details how to use the EpochBasedTrainer, its architecture, and how to extend it for custom training scenarios.

For general training concepts, see the [Training](#5) page. For specific hooks information, see the [Hook System](#5.2) page.

## Overview

The `EpochBasedTrainer` is ModelScope's default trainer implementation, registered in the `TRAINERS` registry as `Trainers.default`. It inherits from `BaseTrainer` and implements a standard epoch-based training paradigm where training proceeds through multiple epochs, with each epoch consisting of multiple iterations over batches of data.

The trainer serves as the core orchestrator in ModelScope's training system, providing:

- Hook-based extensible training lifecycle management
- Configuration-driven setup through `Config` objects
- Distributed training support with DDP integration
- Automatic model, optimizer, and scheduler management
- Device placement and data movement handling
- Checkpoint saving/loading with state preservation
- Integration with ModelScope's dataset and preprocessor systems

### EpochBasedTrainer Class Architecture

```mermaid
graph TD
    subgraph "Class Hierarchy"
        BaseTrainer["BaseTrainer"]
        EpochBasedTrainer["EpochBasedTrainer"]
        NlpTrainer["NlpEpochBasedTrainer"]
        
        BaseTrainer --> EpochBasedTrainer
        EpochBasedTrainer --> NlpTrainer
    end
    
    subgraph "Registry System"
        TRAINERS["TRAINERS Registry"]
        TrainersEnum["Trainers.default"]
        
        TRAINERS --> |"registers"| EpochBasedTrainer
        TrainersEnum --> |"identifies"| EpochBasedTrainer
    end
    
    subgraph "Core Methods"
        TrainMethod["train()"]
        EvaluateMethod["evaluate()"]
        PredictMethod["predict()"]
        TrainStepMethod["train_step()"]
        BuildModel["build_model()"]
        BuildDataset["build_dataset()"]
        
        EpochBasedTrainer --> TrainMethod
        EpochBasedTrainer --> EvaluateMethod
        EpochBasedTrainer --> PredictMethod
        EpochBasedTrainer --> TrainStepMethod
        EpochBasedTrainer --> BuildModel
        EpochBasedTrainer --> BuildDataset
    end
    
    subgraph "Hook System Integration"
        HooksList["_hooks: List[Hook]"]
        InvokeHook["invoke_hook()"]
        RegisterHook["register_hook()"]
        
        EpochBasedTrainer --> HooksList
        EpochBasedTrainer --> InvokeHook
        EpochBasedTrainer --> RegisterHook
    end
    
    subgraph "State Management"
        Mode["_mode: ModeKeys"]
        Epoch["_epoch: int"]
        Iter["_iter: int"]
        StopTraining["_stop_training: bool"]
        
        EpochBasedTrainer --> Mode
        EpochBasedTrainer --> Epoch
        EpochBasedTrainer --> Iter
        EpochBasedTrainer --> StopTraining
    end
```

Sources: [modelscope/trainers/trainer.py:60-61](), [modelscope/trainers/base.py](), [modelscope/trainers/nlp_trainer.py:19-20](), [modelscope/metainfo.py]()

## Initialization

The `EpochBasedTrainer` can be initialized with various parameters to customize the training process.

### Basic Initialization

```python
trainer = EpochBasedTrainer(
    model=model,  # PyTorch model, TorchModel, or model ID string
    cfg_file="path/to/config.json",  # Configuration file path
    train_dataset=train_dataset,  # Training dataset
    eval_dataset=eval_dataset,  # Evaluation dataset
    work_dir="./work_dir",  # Directory to save outputs
    max_epochs=10,  # Maximum training epochs
)
```

### Complete Constructor Parameters

The `EpochBasedTrainer` constructor accepts many parameters to configure the training process:

| Parameter | Type | Description |
|---|---|---|
| `model` | Union[TorchModel, nn.Module, str] | Model to train (instance or ID) |
| `cfg_file` | str | Path to configuration file |
| `cfg_modify_fn` | Callable | Function to modify loaded config |
| `data_collator` | Callable | Function to collate data samples |
| `train_dataset` | Union[MsDataset, Dataset] | Training dataset |
| `eval_dataset` | Union[MsDataset, Dataset] | Evaluation dataset |
| `preprocessor` | Preprocessor | Data preprocessor |
| `optimizers` | Tuple[Optimizer, LRScheduler] | Optimizer and scheduler |
| `model_revision` | str | Model revision for downloading |
| `seed` | int | Random seed for reproducibility |
| `callbacks` | List[Hook] | Custom hooks for training |
| `samplers` | Union[Sampler, Dict[str, Sampler]] | Custom data samplers |
| `efficient_tuners` | Dict | Configuration for parameter-efficient tuning |
| `work_dir` | str | Directory to save outputs |
| `max_epochs` | int | Maximum training epochs |
| `train_iters_per_epoch` | int | Iterations per training epoch |
| `val_iters_per_epoch` | int | Iterations per validation epoch |
| `compile` | bool | Whether to compile model with torch 2.0 |
| `compile_options` | dict | Options for torch.compile() |

Sources: [modelscope/trainers/trainer.py:103-125](), [modelscope/trainers/trainer.py:232-244]()

### Configuration File

The trainer uses a configuration file (usually `configuration.json`) to configure aspects of training. The configuration structure includes:

```json
{
  "task": "image_classification",
  "model": {
    "type": "resnet"
  },
  "preprocessor": {
    "type": "image_preprocessor"
  },
  "train": {
    "work_dir": "./work_dir",
    "max_epochs": 10,
    "dataloader": {
      "batch_size_per_gpu": 32,
      "workers_per_gpu": 4
    },
    "optimizer": {
      "type": "SGD",
      "lr": 0.01
    },
    "lr_scheduler": {
      "type": "StepLR",
      "step_size": 30
    },
    "hooks": [
      {"type": "CheckpointHook", "interval": 1},
      {"type": "TextLoggerHook", "interval": 10},
      {"type": "IterTimerHook"},
      {"type": "EvaluationHook", "interval": 1}
    ]
  },
  "evaluation": {
    "dataloader": {
      "batch_size_per_gpu": 32,
      "workers_per_gpu": 4
    },
    "metrics": ["accuracy"]
  }
}
```

Sources: [modelscope/trainers/trainer.py:144-168](), [modelscope/trainers/default_config.py:1-88]()

## Training Workflow

The `train()` method initiates the training process. Here's the typical workflow:

```mermaid
flowchart TD
    Start["Call train()"] --> SetupMode["Set mode to TRAIN"]
    SetupMode --> LoadDataloader["Load train dataloader"]
    LoadDataloader --> RegisterHooks["Register optimizers & hooks"]
    RegisterHooks --> LoadCheckpoint["Load checkpoint (if provided)"]
    LoadCheckpoint --> TrainModel["Set model to train mode"]
    TrainModel --> TrainLoop["Call train_loop"]
    
    subgraph "train_loop"
        BeforeRun["Call before_run hook"] 
        --> BeforeEpoch["Call before_train_epoch hook"]
        --> IterLoop["For each batch in dataloader"]
        
        subgraph "Iteration Loop"
            BeforeIter["Call before_train_iter hook"]
            --> TrainStep["Call train_step (forward + backward)"]
            --> UpdateParams["Update model parameters"]
            --> AfterIter["Call after_train_iter hook"]
        end
        
        IterLoop --> AfterEpoch["Call after_train_epoch hook"]
        --> CheckEval["Call evaluation (if EvaluationHook)"]
        --> NextEpoch["Start next epoch or end"]
        
        NextEpoch --> |"if epochs < max_epochs"| BeforeEpoch
        NextEpoch --> |"if epochs = max_epochs"| AfterRun["Call after_run hook"]
    end
```

Sources: [modelscope/trainers/trainer.py:684-711](), [tests/trainers/test_trainer.py:81-167]()

### Training Behavior

1. The trainer manages the training loop, calling each batch from the dataloader.
2. Each batch is processed by the model to compute forward pass and loss.
3. The `train_step()` method is called for each batch, which calls model forward and returns the loss.
4. Optimization is handled by optimizer hooks that update model parameters.
5. Various hooks are called at different stages of training for customization.
6. Metrics are collected and logged during training and evaluation.

Sources: [modelscope/trainers/trainer.py:852-881](), [modelscope/trainers/hooks/logger/text_logger_hook.py:1-185]()

## Evaluation and Prediction

The trainer provides methods for evaluating and making predictions with a trained model.

### Evaluation

The `evaluate()` method evaluates a trained model using the evaluation dataset:

```python
metrics = trainer.evaluate(
    checkpoint_path="path/to/checkpoint.pth",  # Optional checkpoint to load
    saving_fn=None,  # Optional function to save outputs
)
```

This method:
1. Loads a checkpoint if specified
2. Sets the model to evaluation mode
3. Runs the model on the evaluation dataset
4. Collects and returns metrics

Sources: [modelscope/trainers/trainer.py:761-804](), [modelscope/trainers/utils/inference.py:18-77]()

### Prediction

The `predict()` method runs prediction on a dataset and saves the results:

```python
trainer.predict(
    predict_datasets=predict_dataset,
    saving_fn=saving_function,  # Function to save predictions
    checkpoint_path="path/to/checkpoint.pth"  # Optional checkpoint
)
```

The saving function allows customization of how predictions are saved:

```python
def saving_fn(inputs, outputs):
    # Process and save predictions
    with open('results.txt', 'a') as f:
        predictions = outputs['predictions']
        for pred in predictions:
            f.write(f"{pred}\n")
```

Sources: [modelscope/trainers/trainer.py:713-760](), [tests/trainers/test_trainer_with_nlp.py:173-187]()

## Device and Model Management

The trainer handles placement of models on appropriate devices and supports distributed training.

### Device Placement

By default, the trainer places the model on GPU if available:

```python
# Place model on specific device
trainer = EpochBasedTrainer(
    model=model,
    device='cpu'  # or 'gpu', 'cuda', 'cuda:0', etc.
)
```

The trainer handles moving data to the appropriate device before passing it to the model. This is managed through the `to_device()` utility and the `_collate_fn()` method.

Sources: [modelscope/trainers/trainer.py:277-301](), [modelscope/utils/torch_utils.py:121-157]()

### Distributed Training

The trainer supports distributed training with PyTorch's DistributedDataParallel:

```python
# Initialize distributed training
trainer = EpochBasedTrainer(
    model=model,
    launcher='pytorch',  # or 'slurm', 'mpi'
)
```

When initialized with a launcher, the trainer automatically adds a DDPHook and configures the distributed environment.

Sources: [modelscope/trainers/trainer.py:250-259](), [modelscope/utils/torch_utils.py:51-116]()

## Hook System Integration

The hook system is the core extensibility mechanism of `EpochBasedTrainer`, implemented through a priority-ordered list of `Hook` objects stored in `_hooks: List[Hook]`. The trainer invokes hooks at specific `TrainerStages` throughout the training lifecycle.

### Hook Architecture and Lifecycle

```mermaid
graph TD
    subgraph "Hook Management in EpochBasedTrainer"
        HooksList["_hooks: List[Hook]"]
        RegisterHook["register_hook(hook: Hook)"]
        RegisterFromCfg["register_hook_from_cfg(hooks)"]
        InvokeHook["invoke_hook(stage: TrainerStages)"]
        
        HooksList --> RegisterHook
        HooksList --> RegisterFromCfg
        HooksList --> InvokeHook
    end
    
    subgraph "Hook Registration Sources"
        ConfigHooks["cfg.train.hooks"]
        DefaultHooks["DEFAULT_HOOKS_CONFIG"]
        CallbackParam["callbacks parameter"]
        MergeHooks["merge_hooks(cfg)"]
        
        ConfigHooks --> MergeHooks
        DefaultHooks --> MergeHooks
        CallbackParam --> RegisterHook
        MergeHooks --> RegisterFromCfg
    end
    
    subgraph "Built-in Hook Classes"
        CheckpointHook["CheckpointHook"]
        TextLoggerHook["TextLoggerHook"]
        IterTimerHook["IterTimerHook"]
        LrSchedulerHook["LrSchedulerHook"]
        EvaluationHook["EvaluationHook"]
        OptimizerHook["OptimizerHook"]
        BestCkptSaverHook["BestCkptSaverHook"]
        DDPHook["DDPHook"]
        TensorboardHook["TensorboardHook"]
    end
    
    subgraph "TrainerStages Enum"
        AfterInit["after_init"]
        BeforeRun["before_run"]
        BeforeTrainEpoch["before_train_epoch"]
        BeforeTrainIter["before_train_iter"]
        AfterTrainIter["after_train_iter"]
        AfterTrainEpoch["after_train_epoch"]
        BeforeVal["before_val"]
        BeforeValEpoch["before_val_epoch"]
        BeforeValIter["before_val_iter"]
        AfterValIter["after_val_iter"]
        AfterValEpoch["after_val_epoch"]
        AfterVal["after_val"]
        AfterRun["after_run"]
    end
    
    InvokeHook --> AfterInit
    InvokeHook --> BeforeRun
    InvokeHook --> BeforeTrainEpoch
    InvokeHook --> BeforeTrainIter
    InvokeHook --> AfterTrainIter
    InvokeHook --> AfterTrainEpoch
    InvokeHook --> BeforeVal
    InvokeHook --> AfterRun
```

### Hook Priority System

Hooks are executed in priority order defined by the `Priority` enum:

| Priority Level | Value | Hook Examples |
|---|---|---|
| `Priority.HIGHEST` | 0 | System-critical hooks |
| `Priority.HIGH` | 10 | `OptimizerHook` |
| `Priority.ABOVE_NORMAL` | 30 | `LrSchedulerHook` |
| `Priority.NORMAL` | 50 | `CheckpointHook`, `EvaluationHook` |
| `Priority.BELOW_NORMAL` | 70 | `TextLoggerHook` |
| `Priority.LOW` | 90 | `IterTimerHook` |
| `Priority.LOWEST` | 100 | Custom logging hooks |

### Default Hook Configuration

The trainer automatically includes default hooks through `merge_cfg()`:

```python
DEFAULT_HOOKS_CONFIG = {
    'train.hooks': [
        {'type': 'CheckpointHook', 'interval': 1},
        {'type': 'TextLoggerHook', 'interval': 10},
        {'type': 'IterTimerHook'}
    ]
}
```

### Hook Registration Methods

1. **Configuration-based registration**: Hooks defined in `cfg.train.hooks` are automatically registered
2. **Callback parameter**: Hooks passed via `callbacks` parameter during initialization
3. **Programmatic registration**: Direct calls to `register_hook(hook_instance)`
4. **Automatic DDP registration**: `DDPHook` is automatically added when `launcher` is specified

```python
# Example: Custom hook registration
class CustomCallback:
    def after_train_iter(self, trainer):
        if trainer.iter == 100:
            trainer._stop_training = True

trainer = EpochBasedTrainer(
    model=model,
    callbacks=[CustomCallback()]  # Registered as callback
)
```

Sources: [modelscope/trainers/trainer.py:261-268](), [modelscope/trainers/default_config.py:7-44](), [modelscope/trainers/hooks/hook.py:10-30](), [modelscope/trainers/hooks/priority.py](), [modelscope/utils/constant.py]()

## Checkpoint Management

The trainer provides functionality for saving and loading checkpoints during training:

```python
# Save checkpoint
trainer.train()  # Checkpoints are saved during training

# Load checkpoint and continue training
trainer.train(checkpoint_path="path/to/checkpoint.pth")

# Load checkpoint for evaluation
metrics = trainer.evaluate(checkpoint_path="path/to/checkpoint.pth")
```

Checkpoints include:
- Model state dict
- Optimizer state
- Learning rate scheduler state
- Training iteration/epoch information
- Random states for reproducibility

Sources: [modelscope/trainers/trainer.py:669-682](), [modelscope/utils/checkpoint.py:47-156]()

## Custom Datasets and Preprocessing

The trainer supports different types of datasets:

1. `MsDataset`: ModelScope's dataset format
2. PyTorch `Dataset`: Standard PyTorch datasets
3. Custom datasets through the `build_dataset` method

Data preprocessing is handled by preprocessors that can be:
1. Passed directly to the trainer
2. Configured in the config file
3. Built automatically from the model configuration

```python
# Use custom preprocessor
trainer = EpochBasedTrainer(
    model=model,
    preprocessor=my_preprocessor,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset
)
```

The trainer supports separate preprocessors for training and evaluation phases.

Sources: [modelscope/trainers/trainer.py:371-400](), [modelscope/trainers/trainer.py:510-588](), [modelscope/preprocessors/base.py:181-343]()

## Example Usage

Here's a simple example of initializing and using the EpochBasedTrainer:

```python
from modelscope.trainers import EpochBasedTrainer

# Initialize trainer
trainer = EpochBasedTrainer(
    model="damo/nlp_bert_text-classification_chinese-base",
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    work_dir="./outputs",
    max_epochs=5
)

# Train model
trainer.train()

# Evaluate model
metrics = trainer.evaluate()
print(f"Evaluation metrics: {metrics}")

# Make predictions
def save_predictions(inputs, outputs):
    # Save predictions to file
    pass

trainer.predict(
    predict_datasets=test_dataset,
    saving_fn=save_predictions
)
```

For more advanced usage with hooks:

```python
# Create custom callback
class CustomCallback:
    def after_train_iter(self, trainer):
        if trainer.iter == 100:
            # Stop training after 100 iterations
            trainer._stop_training = True

# Initialize trainer with callback
trainer = EpochBasedTrainer(
    model=model,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    callbacks=[CustomCallback()]
)

# Train with early stopping via callback
trainer.train()
```

Sources: [tests/trainers/test_trainer_with_nlp.py:81-102](), [tests/trainers/test_finetune_sequence_classification.py:41-586]()

## Integration with ModelScope Architecture

The `EpochBasedTrainer` integrates deeply with ModelScope's core systems, serving as the primary training orchestrator that connects models, datasets, preprocessors, and inference pipelines.

### ModelScope System Integration

```mermaid
graph TD
    subgraph "Core Framework Components"
        TRAINERS["TRAINERS Registry"]
        MODELS["MODELS Registry"]
        PREPROCESSORS["PREPROCESSORS Registry"]
        PIPELINES["PIPELINES Registry"]
        
        TRAINERS --> |"builds"| EpochBasedTrainer
        MODELS --> |"provides models to"| EpochBasedTrainer
        PREPROCESSORS --> |"provides preprocessors to"| EpochBasedTrainer
    end
    
    subgraph "EpochBasedTrainer Core"
        EpochBasedTrainer["EpochBasedTrainer"]
        BuildModel["build_model()"]
        BuildPreprocessor["build_preprocessor()"]
        BuildDataset["build_dataset()"]
        
        EpochBasedTrainer --> BuildModel
        EpochBasedTrainer --> BuildPreprocessor
        EpochBasedTrainer --> BuildDataset
    end
    
    subgraph "Data Flow"
        ModelFromPretrained["Model.from_pretrained()"]
        PreprocessorFromPretrained["Preprocessor.from_pretrained()"]
        MsDataset["MsDataset"]
        TorchCustomDataset["TorchCustomDataset"]
        
        BuildModel --> ModelFromPretrained
        BuildPreprocessor --> PreprocessorFromPretrained
        BuildDataset --> MsDataset
        BuildDataset --> TorchCustomDataset
    end
    
    subgraph "Training to Inference Bridge"
        TrainOutput["train() → output/"]
        SaveCheckpoint["save_checkpoint()"]
        SaveConfiguration["save_configuration()"]
        PipelineUsage["pipeline(task, model=output_dir)"]
        
        EpochBasedTrainer --> TrainOutput
        TrainOutput --> SaveCheckpoint
        TrainOutput --> SaveConfiguration
        SaveConfiguration --> PipelineUsage
        PIPELINES --> PipelineUsage
    end
    
    subgraph "Hub Integration"
        SnapshotDownload["snapshot_download()"]
        ModelFileDownload["model_file_download()"]
        ReadConfig["read_config()"]
        CheckLocalModel["check_local_model_is_latest()"]
        
        ModelFromPretrained --> SnapshotDownload
        PreprocessorFromPretrained --> ModelFileDownload
        EpochBasedTrainer --> ReadConfig
        EpochBasedTrainer --> CheckLocalModel
    end
```

### Training-Inference Continuum

The trainer produces outputs that seamlessly integrate with ModelScope's inference pipelines:

1. **Training Output Structure**: The trainer saves models in ModelScope-compatible format in `work_dir/output/`
2. **Configuration Preservation**: Training configuration is saved for pipeline inference
3. **Model State Management**: Checkpoints include full state for resumable training
4. **Pipeline Compatibility**: Trained models can be directly used in `pipeline()` calls

```python
# Training produces ModelScope-compatible output
trainer = EpochBasedTrainer(model="model_id", work_dir="./training")
trainer.train()

# Direct pipeline usage of training output
pipe = pipeline(task=Tasks.text_classification, model="./training/output")
result = pipe("input text")
```

### Builder Integration

The trainer integrates with ModelScope's builder pattern:

```python
# Via builder pattern
trainer = build_trainer(
    name=Trainers.default,  # Resolves to EpochBasedTrainer
    default_args={
        'model': 'model_id',
        'train_dataset': dataset,
        'cfg_file': 'config.json'
    }
)
```

Sources: [modelscope/trainers/trainer.py:810-821](), [modelscope/trainers/trainer.py:144-175](), [modelscope/trainers/trainer.py:629-643](), [modelscope/trainers/builder.py](), [modelscope/utils/checkpoint.py:346-380](), [modelscope/hub/snapshot_download.py]()

## Conclusion

The `EpochBasedTrainer` provides a comprehensive framework for training PyTorch models with ModelScope. It handles the common tasks of model training, allowing users to focus on the model architecture and dataset preparation. The hook system offers extensive customization options for advanced users who need more control over the training process.

---

# Page: Hook System

# Hook System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cv/configuration.json](configs/cv/configuration.json)
- [modelscope/metrics/sequence_classification_metric.py](modelscope/metrics/sequence_classification_metric.py)
- [modelscope/pipelines/base.py](modelscope/pipelines/base.py)
- [modelscope/preprocessors/base.py](modelscope/preprocessors/base.py)
- [modelscope/trainers/default_config.py](modelscope/trainers/default_config.py)
- [modelscope/trainers/hooks/__init__.py](modelscope/trainers/hooks/__init__.py)
- [modelscope/trainers/hooks/distributed/__init__.py](modelscope/trainers/hooks/distributed/__init__.py)
- [modelscope/trainers/hooks/evaluation_hook.py](modelscope/trainers/hooks/evaluation_hook.py)
- [modelscope/trainers/hooks/hook.py](modelscope/trainers/hooks/hook.py)
- [modelscope/trainers/hooks/logger/base.py](modelscope/trainers/hooks/logger/base.py)
- [modelscope/trainers/hooks/logger/text_logger_hook.py](modelscope/trainers/hooks/logger/text_logger_hook.py)
- [modelscope/trainers/hooks/lr_scheduler_hook.py](modelscope/trainers/hooks/lr_scheduler_hook.py)
- [modelscope/trainers/hooks/optimizer/base.py](modelscope/trainers/hooks/optimizer/base.py)
- [modelscope/trainers/lrscheduler/warmup/base.py](modelscope/trainers/lrscheduler/warmup/base.py)
- [modelscope/trainers/nlp_trainer.py](modelscope/trainers/nlp_trainer.py)
- [modelscope/trainers/trainer.py](modelscope/trainers/trainer.py)
- [modelscope/trainers/utils/inference.py](modelscope/trainers/utils/inference.py)
- [modelscope/utils/checkpoint.py](modelscope/utils/checkpoint.py)
- [modelscope/utils/config.py](modelscope/utils/config.py)
- [modelscope/utils/data_utils.py](modelscope/utils/data_utils.py)
- [modelscope/utils/hub.py](modelscope/utils/hub.py)
- [modelscope/utils/json_utils.py](modelscope/utils/json_utils.py)
- [modelscope/utils/torch_utils.py](modelscope/utils/torch_utils.py)
- [tests/hub/test_hub_examples.py](tests/hub/test_hub_examples.py)
- [tests/pipelines/test_base.py](tests/pipelines/test_base.py)
- [tests/trainers/hooks/logger/test_tensorboard_hook.py](tests/trainers/hooks/logger/test_tensorboard_hook.py)
- [tests/trainers/hooks/test_checkpoint_hook.py](tests/trainers/hooks/test_checkpoint_hook.py)
- [tests/trainers/hooks/test_evaluation_hook.py](tests/trainers/hooks/test_evaluation_hook.py)
- [tests/trainers/hooks/test_lr_scheduler_hook.py](tests/trainers/hooks/test_lr_scheduler_hook.py)
- [tests/trainers/hooks/test_optimizer_hook.py](tests/trainers/hooks/test_optimizer_hook.py)
- [tests/trainers/hooks/test_timer_hook.py](tests/trainers/hooks/test_timer_hook.py)
- [tests/trainers/test_finetune_sequence_classification.py](tests/trainers/test_finetune_sequence_classification.py)
- [tests/trainers/test_trainer.py](tests/trainers/test_trainer.py)
- [tests/trainers/test_trainer_gpu.py](tests/trainers/test_trainer_gpu.py)
- [tests/trainers/test_trainer_with_nlp.py](tests/trainers/test_trainer_with_nlp.py)

</details>



The ModelScope Hook System provides a flexible mechanism for customizing the training process by executing code at specific points in the training workflow. This allows users to add functionality like logging, checkpointing, evaluation, and custom behaviors without modifying the core training loop code. This document explains how hooks work, their lifecycle, and how to create and use them in ModelScope trainers.

## Hook System Architecture

The Hook System consists of three main components:
1. The `Hook` base class that defines the interface for all hooks
2. A registry system for hook registration and discovery
3. A priority mechanism for controlling hook execution order

```mermaid
graph TD
    subgraph "Hook System"
        Hook["Hook Base Class"]
        HOOKS["HOOKS Registry"]
        Priority["Priority System"]
        InvokeMethod["Trainer.invoke_hook()"]
        
        subgraph "Built-in Hooks"
            LoggerHooks["Logger Hooks:<br/>- TextLoggerHook<br/>- TensorboardHook"]
            CheckpointHooks["Checkpoint Hooks:<br/>- CheckpointHook<br/>- LoadCheckpointHook<br/>- BestCkptSaverHook"]
            OptimHooks["Optimizer Hooks:<br/>- OptimizerHook<br/>- TorchAMPOptimizerHook<br/>- ApexAMPOptimizerHook"]
            LRHooks["LR Scheduler Hooks:<br/>- LrSchedulerHook"]
            EvalHooks["Evaluation Hooks:<br/>- EvaluationHook"]
            TimerHooks["Timer Hooks:<br/>- IterTimerHook"]
            DistHooks["Distributed Hooks:<br/>- DDPHook<br/>- MegatronHook<br/>- DeepspeedHook"]
            CustomHooks["Custom Hooks"]
        end
    end
    
    subgraph "Trainer"
        EpochBasedTrainer["EpochBasedTrainer"]
        RegisterHook["register_hook()"]
        TrainLoop["train_loop()"]
    end
    
    Hook --> LoggerHooks
    Hook --> CheckpointHooks
    Hook --> OptimHooks
    Hook --> LRHooks
    Hook --> EvalHooks
    Hook --> TimerHooks
    Hook --> DistHooks
    Hook --> CustomHooks
    
    Priority --> Hook
    HOOKS --> Hook
    
    EpochBasedTrainer --> RegisterHook
    RegisterHook --> HOOKS
    TrainLoop --> InvokeMethod
    InvokeMethod --> Hook
```

Sources: [modelscope/trainers/hooks/hook.py](modelscope/trainers/hooks/hook.py), [modelscope/trainers/hooks/builder.py](modelscope/trainers/hooks/builder.py), [modelscope/trainers/hooks/priority.py](modelscope/trainers/hooks/priority.py), [modelscope/trainers/hooks/__init__.py](modelscope/trainers/hooks/__init__.py)

## Hook Lifecycle and Training Integration

Hooks are invoked at specific stages during the training process. The `EpochBasedTrainer` class maintains a list of hooks and calls them at predefined stages.

```mermaid
sequenceDiagram
    participant Trainer as "EpochBasedTrainer"
    participant HookList as "_hooks (sorted by priority)"
    participant Hook as "Individual Hook"
    
    Note over Trainer: Initialization
    Trainer->>HookList: register_hook(hook)
    Trainer->>HookList: invoke_hook(TrainerStages.after_init)
    
    Note over Trainer: Training Begins
    Trainer->>HookList: invoke_hook(TrainerStages.before_run)
    
    loop For each epoch
        Trainer->>HookList: invoke_hook(TrainerStages.before_train_epoch)
        
        loop For each iteration
            Trainer->>HookList: invoke_hook(TrainerStages.before_train_iter)
            Note over Trainer: train_step()
            Trainer->>HookList: invoke_hook(TrainerStages.after_train_iter)
        end
        
        Trainer->>HookList: invoke_hook(TrainerStages.after_train_epoch)
        
        alt If evaluation is scheduled
            Trainer->>HookList: invoke_hook(TrainerStages.before_val)
            
            loop For validation dataset
                Trainer->>HookList: invoke_hook(TrainerStages.before_val_epoch)
                
                loop For each validation iteration
                    Trainer->>HookList: invoke_hook(TrainerStages.before_val_iter)
                    Note over Trainer: evaluation_step()
                    Trainer->>HookList: invoke_hook(TrainerStages.after_val_iter)
                end
                
                Trainer->>HookList: invoke_hook(TrainerStages.after_val_epoch)
            end
            
            Trainer->>HookList: invoke_hook(TrainerStages.after_val)
        end
    end
    
    Note over Trainer: Training Ends
    Trainer->>HookList: invoke_hook(TrainerStages.after_run)
    
    Note over HookList: For each stage
    HookList->>Hook: call corresponding method
```

Sources: [modelscope/trainers/trainer.py:124-268](modelscope/trainers/trainer.py), [modelscope/trainers/hooks/hook.py:15-69](modelscope/trainers/hooks/hook.py)

## Hook Priority System

The priority system determines the order in which hooks are executed at each stage. This is crucial when multiple hooks need to run in a specific sequence.

```mermaid
graph LR
    subgraph "Priority Levels"
        HIGHEST["HIGHEST (0)"]
        VERY_HIGH["VERY_HIGH (10)"]
        HIGH["HIGH (30)"]
        NORMAL["NORMAL (50)"]
        LOW["LOW (70)"]
        VERY_LOW["VERY_LOW (90)"]
        LOWEST["LOWEST (100)"]
    end
    
    subgraph "Hook Execution Order"
        Hook1["Hook with HIGHEST priority"]
        Hook2["Hook with HIGH priority"]
        Hook3["Hook with NORMAL priority"]
        Hook4["Hook with LOW priority"]
    end
    
    HIGHEST --> VERY_HIGH --> HIGH --> NORMAL --> LOW --> VERY_LOW --> LOWEST
    
    Hook1 --> Hook2 --> Hook3 --> Hook4
```

Each hook can define its priority by setting the `PRIORITY` class attribute. The default priority is `NORMAL`.

Sources: [modelscope/trainers/hooks/priority.py](modelscope/trainers/hooks/priority.py), [modelscope/trainers/trainer.py:456-458](modelscope/trainers/trainer.py)

## Built-in Hooks

ModelScope provides several built-in hooks for common tasks:

| Hook | Purpose | Priority | Configuration Options |
|------|---------|----------|------------------------|
| **CheckpointHook** | Saves model checkpoints | NORMAL | `interval`, `by_epoch`, `max_checkpoint_num` |
| **LoadCheckpointHook** | Loads model checkpoints | HIGHEST | `checkpoint_file`, `strict`, `load_all_state` |
| **BestCkptSaverHook** | Saves best checkpoint based on metric | NORMAL | `metric_key`, `save_dir`, `restore_best` |
| **TextLoggerHook** | Logs training progress to console and file | LOW | `interval`, `ignore_last`, `reset_flag` |
| **TensorboardHook** | Logs metrics to TensorBoard | LOW | `interval`, `ignore_last` |
| **EvaluationHook** | Performs model evaluation | NORMAL | `interval`, `eval_strategy`, `by_epoch` |
| **LrSchedulerHook** | Updates learning rates | LOW | `lr_strategy`, `warmup` |
| **OptimizerHook** | Performs optimization steps | HIGH | `grad_clip` |
| **IterTimerHook** | Times training iterations | NORMAL | None |
| **DDPHook** | Sets up distributed data parallel training | HIGHEST | `launcher` |
| **MegatronHook** | Sets up Megatron-LM style model parallel training | HIGHEST | Various model parallel settings |

Sources: [modelscope/trainers/hooks/checkpoint.py](modelscope/trainers/hooks/checkpoint.py), [modelscope/trainers/hooks/logger/text_logger_hook.py](modelscope/trainers/hooks/logger/text_logger_hook.py), [modelscope/trainers/hooks/evaluation_hook.py](modelscope/trainers/hooks/evaluation_hook.py), [modelscope/trainers/hooks/lr_scheduler_hook.py](modelscope/trainers/hooks/lr_scheduler_hook.py)

## Registering Hooks in the Trainer

Hooks are registered with the trainer during initialization or later using the `register_hook` method:

```python
def register_hook(self, hook: Hook):
    """Register a hook into the hook list.
    The hook will be inserted into a priority queue, with the specified
    priority determining its order.
    Args:
        hook (:obj:`Hook`): The hook to be registered.
    """
    # insert the hook to a sorted list
    inserted = False
    for i in range(len(self._hooks) - 1, -1, -1):
        p = get_priority(self._hooks[i])
        if get_priority(hook) >= p:
            self._hooks.insert(i + 1, hook)
            inserted = True
            break
    if not inserted:
        self._hooks.insert(0, hook)
```

The trainer also provides a method to register hooks from a configuration:

```python
def register_hook_from_cfg(self, hook_cfg):
    """Register hooks from the config dict.
    Args:
        hook_cfg (dict): Hook config dict.
    """
    hook_cfg = hook_cfg.copy()
    hook = build_hook(hook_cfg)
    self.register_hook(hook)
```

Sources: [modelscope/trainers/trainer.py:133-137](modelscope/trainers/trainer.py), [modelscope/trainers/hooks/builder.py](modelscope/trainers/hooks/builder.py)

## Creating Custom Hooks

To create a custom hook, subclass the `Hook` base class, define its priority, and implement the methods for the stages you want to hook into:

```python
from modelscope.trainers.hooks.hook import Hook
from modelscope.trainers.hooks.priority import Priority
from modelscope.trainers.hooks.builder import HOOKS

@HOOKS.register_module(module_name='EarlyStopHook')
class EarlyStopHook(Hook):
    # Define the priority (optional, defaults to NORMAL)
    PRIORITY = Priority.VERY_LOW
    
    def __init__(self, patience=5):
        super().__init__()
        self.patience = patience
        self.best_score = None
        self.counter = 0
        
    def after_val_epoch(self, trainer):
        # Access evaluation metrics
        score = trainer.metric_values.get('accuracy', 0)
        
        if self.best_score is None:
            self.best_score = score
        elif score <= self.best_score:
            self.counter += 1
            if self.counter >= self.patience:
                # Stop training
                trainer._stop_training = True
        else:
            self.best_score = score
            self.counter = 0
```

Sources: [tests/trainers/test_trainer_with_nlp.py:86-91](tests/trainers/test_trainer_with_nlp.py), [tests/trainers/test_finetune_sequence_classification.py:249-254](tests/trainers/test_finetune_sequence_classification.py)

## Using Hooks in Training

Hooks can be configured in three ways:

### 1. Via Configuration File

Define hooks in the configuration dictionary or JSON file:

```python
cfg = {
    "task": "image_classification",
    "train": {
        "hooks": [
            {
                "type": "CheckpointHook",
                "interval": 1
            },
            {
                "type": "TextLoggerHook",
                "interval": 10
            },
            {
                "type": "EvaluationHook",
                "interval": 1
            }
        ]
    }
}
```

Sources: [tests/trainers/test_trainer.py:77-131](tests/trainers/test_trainer.py)

### 2. Via Callback Registration

Register hooks programmatically:

```python
class CustomCallback:
    def after_train_iter(self, trainer):
        if trainer.iter == 5:
            trainer._stop_training = True

trainer = build_trainer(
    default_args=dict(
        model='damo/nlp_structbert_sentence-similarity_chinese-tiny',
        train_dataset=dataset,
        eval_dataset=dataset,
        work_dir='/tmp/output',
        callbacks=[CustomCallback()]  # Register as callback
    )
)
```

Sources: [tests/trainers/test_trainer_with_nlp.py:86-114](tests/trainers/test_trainer_with_nlp.py)

### 3. Via Direct Registration

Register hooks directly to the trainer instance:

```python
from modelscope.trainers.hooks import LoadCheckpointHook

trainer = build_trainer(...)
load_ckpt_hook = LoadCheckpointHook(checkpoint_file='model.pth')
trainer.register_hook(load_ckpt_hook)
```

Sources: [modelscope/trainers/trainer.py:670-682](modelscope/trainers/trainer.py)

## Default Hooks Configuration

ModelScope provides default hook configurations to ensure basic functionality:

```python
DEFAULT_HOOKS_CONFIG = {
    'train.hooks': [{
        'type': 'CheckpointHook',
        'interval': 1
    }, {
        'type': 'TextLoggerHook',
        'interval': 10
    }, {
        'type': 'IterTimerHook'
    }]
}
```

These default hooks are merged with user-provided hooks during trainer initialization.

Sources: [modelscope/trainers/default_config.py:7-17](modelscope/trainers/default_config.py)

## Examples of Common Hook Patterns

### 1. Early Stopping

Stop training when a metric stops improving:

```python
@HOOKS.register_module(module_name='EarlyStopHook')
class EarlyStopHook(Hook):
    PRIORITY = Priority.VERY_LOW

    def after_train_iter(self, trainer):
        if trainer.iter == 10:
            trainer._stop_training = True
```

Sources: [tests/trainers/test_trainer_with_nlp.py:246-266](tests/trainers/test_trainer_with_nlp.py)

### 2. Best Checkpoint Saving

Save only the best model checkpoints based on a metric:

```python
cfg.train.hooks = [{
    'type': 'BestCkptSaverHook',
    'interval': 1,
    'by_epoch': False,
    'output_dir': '/tmp/output_best',
    'metric_key': 'accuracy',
    'max_checkpoint_num': 4,
    'restore_best': True,
}]
```

Sources: [tests/trainers/test_trainer_with_nlp.py:207-222](tests/trainers/test_trainer_with_nlp.py)

### 3. Custom Visualization

Implement custom visualization during evaluation:

```python
@TRAINERS.register_module(module_name='test_vis')
class VisTrainer(EpochBasedTrainer):
    def visualization(self, results, dataset, **kwargs):
        num_image = 5
        f = 'data/test/images/bird.JPEG'
        filenames = [f for _ in range(num_image)]
        imgs = [cv2.imread(f) for f in filenames]
        filenames = [f + str(i) for i in range(num_image)]
        vis_results = {'images': imgs, 'filenames': filenames}
        
        # visualization results will be displayed in group named eva_vis
        self.visualization_buffer.output['eval_vis'] = vis_results
```

Sources: [tests/trainers/test_trainer.py:60-73](tests/trainers/test_trainer.py)

## Conclusion

The Hook System is a powerful mechanism in ModelScope that allows for customizing the training process with minimal code changes. By understanding hook lifecycle, priorities, and registration methods, users can extend the framework's capabilities to suit their specific needs.

For info about the overall training process and EpochBasedTrainer, see [EpochBasedTrainer](#5.1).

---

# Page: Distributed and Large-Scale Training

# Distributed and Large-Scale Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/cv/configuration.json](configs/cv/configuration.json)
- [modelscope/metrics/sequence_classification_metric.py](modelscope/metrics/sequence_classification_metric.py)
- [modelscope/models/nlp/gpt3/__init__.py](modelscope/models/nlp/gpt3/__init__.py)
- [modelscope/models/nlp/gpt3/backbone.py](modelscope/models/nlp/gpt3/backbone.py)
- [modelscope/models/nlp/gpt3/configuration.py](modelscope/models/nlp/gpt3/configuration.py)
- [modelscope/models/nlp/gpt3/distributed_gpt3.py](modelscope/models/nlp/gpt3/distributed_gpt3.py)
- [modelscope/models/nlp/gpt3/text_generation.py](modelscope/models/nlp/gpt3/text_generation.py)
- [modelscope/models/nlp/gpt3/tokenizer.py](modelscope/models/nlp/gpt3/tokenizer.py)
- [modelscope/models/nlp/heads/text_generation_head.py](modelscope/models/nlp/heads/text_generation_head.py)
- [modelscope/models/nlp/task_models/text_generation.py](modelscope/models/nlp/task_models/text_generation.py)
- [modelscope/pipelines/base.py](modelscope/pipelines/base.py)
- [modelscope/pipelines/nlp/distributed_gpt3_pipeline.py](modelscope/pipelines/nlp/distributed_gpt3_pipeline.py)
- [modelscope/pipelines/nlp/mglm_text_summarization_pipeline.py](modelscope/pipelines/nlp/mglm_text_summarization_pipeline.py)
- [modelscope/preprocessors/base.py](modelscope/preprocessors/base.py)
- [modelscope/preprocessors/nlp/text_generation_preprocessor.py](modelscope/preprocessors/nlp/text_generation_preprocessor.py)
- [modelscope/trainers/default_config.py](modelscope/trainers/default_config.py)
- [modelscope/trainers/hooks/__init__.py](modelscope/trainers/hooks/__init__.py)
- [modelscope/trainers/hooks/distributed/__init__.py](modelscope/trainers/hooks/distributed/__init__.py)
- [modelscope/trainers/hooks/evaluation_hook.py](modelscope/trainers/hooks/evaluation_hook.py)
- [modelscope/trainers/hooks/hook.py](modelscope/trainers/hooks/hook.py)
- [modelscope/trainers/hooks/logger/base.py](modelscope/trainers/hooks/logger/base.py)
- [modelscope/trainers/hooks/logger/tensorboard_hook.py](modelscope/trainers/hooks/logger/tensorboard_hook.py)
- [modelscope/trainers/hooks/logger/text_logger_hook.py](modelscope/trainers/hooks/logger/text_logger_hook.py)
- [modelscope/trainers/hooks/lr_scheduler_hook.py](modelscope/trainers/hooks/lr_scheduler_hook.py)
- [modelscope/trainers/hooks/optimizer/base.py](modelscope/trainers/hooks/optimizer/base.py)
- [modelscope/trainers/lrscheduler/warmup/base.py](modelscope/trainers/lrscheduler/warmup/base.py)
- [modelscope/trainers/nlp/gpt3_trainer.py](modelscope/trainers/nlp/gpt3_trainer.py)
- [modelscope/trainers/nlp_trainer.py](modelscope/trainers/nlp_trainer.py)
- [modelscope/trainers/trainer.py](modelscope/trainers/trainer.py)
- [modelscope/trainers/utils/inference.py](modelscope/trainers/utils/inference.py)
- [modelscope/utils/checkpoint.py](modelscope/utils/checkpoint.py)
- [modelscope/utils/config.py](modelscope/utils/config.py)
- [modelscope/utils/data_utils.py](modelscope/utils/data_utils.py)
- [modelscope/utils/hub.py](modelscope/utils/hub.py)
- [modelscope/utils/json_utils.py](modelscope/utils/json_utils.py)
- [modelscope/utils/megatron_utils.py](modelscope/utils/megatron_utils.py)
- [modelscope/utils/nlp/distributed.py](modelscope/utils/nlp/distributed.py)
- [modelscope/utils/nlp/load_checkpoint.py](modelscope/utils/nlp/load_checkpoint.py)
- [modelscope/utils/streaming_output.py](modelscope/utils/streaming_output.py)
- [modelscope/utils/torch_utils.py](modelscope/utils/torch_utils.py)
- [tests/hub/test_hub_examples.py](tests/hub/test_hub_examples.py)
- [tests/pipelines/test_base.py](tests/pipelines/test_base.py)
- [tests/pipelines/test_gpt3_text_generation.py](tests/pipelines/test_gpt3_text_generation.py)
- [tests/pipelines/test_text_generation.py](tests/pipelines/test_text_generation.py)
- [tests/trainers/hooks/logger/test_tensorboard_hook.py](tests/trainers/hooks/logger/test_tensorboard_hook.py)
- [tests/trainers/hooks/test_checkpoint_hook.py](tests/trainers/hooks/test_checkpoint_hook.py)
- [tests/trainers/hooks/test_evaluation_hook.py](tests/trainers/hooks/test_evaluation_hook.py)
- [tests/trainers/hooks/test_lr_scheduler_hook.py](tests/trainers/hooks/test_lr_scheduler_hook.py)
- [tests/trainers/hooks/test_optimizer_hook.py](tests/trainers/hooks/test_optimizer_hook.py)
- [tests/trainers/hooks/test_timer_hook.py](tests/trainers/hooks/test_timer_hook.py)
- [tests/trainers/test_finetune_gpt3.py](tests/trainers/test_finetune_gpt3.py)
- [tests/trainers/test_finetune_sequence_classification.py](tests/trainers/test_finetune_sequence_classification.py)
- [tests/trainers/test_trainer.py](tests/trainers/test_trainer.py)
- [tests/trainers/test_trainer_gpu.py](tests/trainers/test_trainer_gpu.py)
- [tests/trainers/test_trainer_with_nlp.py](tests/trainers/test_trainer_with_nlp.py)
- [tests/utils/test_megatron.py](tests/utils/test_megatron.py)
- [tools/convert_megatron_ckpt.py](tools/convert_megatron_ckpt.py)
- [tools/convert_megatron_ckpt.sh](tools/convert_megatron_ckpt.sh)

</details>



This page explains how to perform distributed and large-scale training with ModelScope, covering different parallelism strategies, configurations, and practical usage for training large models that require multiple GPUs or nodes. Large-scale training encompasses both distributed training techniques and specialized approaches for models that exceed single-GPU memory limits.

For basic single-GPU training, see [EpochBasedTrainer](5.1).

## Overview of Distributed and Large-Scale Training

ModelScope provides comprehensive support for distributed and large-scale training through multiple architectural layers:

1. **Data Parallelism (DP)**: Replicate model across devices, each processing different data batches
2. **Tensor Parallelism (TP)**: Split individual tensors/weights across devices  
3. **Pipeline Parallelism (PP)**: Split model layers across devices in a pipeline fashion
4. **Sequence Parallelism**: Split along the sequence dimension for transformer models
5. **Model Parallelism**: For models exceeding single-device memory limits

### Large-Scale Training Architecture

```mermaid
flowchart TB
    subgraph "Training Infrastructure"
        EpochBasedTrainer["EpochBasedTrainer"]
        DistributedPipeline["DistributedPipeline"]
        
        subgraph "Parallel Processing"
            parallel_groups["trainer.parallel_groups"]
            dp_group["dp_group (DistributedParallelType.DP)"]
            tp_group["tp_group (DistributedParallelType.TP)"] 
            pp_group["pp_group (DistributedParallelType.PP)"]
        end
        
        subgraph "Distributed Hooks"
            DDPHook["DDPHook"]
            MegatronHook["MegatronHook"] 
            DeepspeedHook["DeepspeedHook"]
        end
        
        subgraph "Backends & Models"
            TorchDDP["torch.nn.parallel.DistributedDataParallel"]
            DistributedGPT3["DistributedGPT3"]
            megatron_util["megatron_util (mpu)"]
        end
    end
    
    EpochBasedTrainer --> parallel_groups
    parallel_groups --> dp_group
    parallel_groups --> tp_group
    parallel_groups --> pp_group
    
    EpochBasedTrainer --> DDPHook
    EpochBasedTrainer --> MegatronHook
    EpochBasedTrainer --> DeepspeedHook
    
    DDPHook --> TorchDDP
    MegatronHook --> megatron_util
    DistributedPipeline --> DistributedGPT3
```

Sources: [modelscope/trainers/trainer.py:412-449](), [modelscope/pipelines/base.py:438-561](), [modelscope/models/nlp/gpt3/distributed_gpt3.py](), [modelscope/trainers/hooks/__init__.py:19-22]()

## Distributed Training Configuration

### Initialization and Environment Setup

The `EpochBasedTrainer` automatically initializes distributed environments through the `init_dist` function and launcher configuration. The supported launchers correspond to different distributed backends:

| Launcher Type | Function | Environment Variables | Use Case |
|---------------|----------|----------------------|----------|
| `'pytorch'` | `_init_dist_pytorch` | `LOCAL_RANK`, `RANK`, `WORLD_SIZE` | Standard multi-GPU training on single node |
| `'mpi'` | `_init_dist_mpi` | `OMPI_COMM_WORLD_*` | Multi-node training with MPI support |
| `'slurm'` | `_init_dist_slurm` | `SLURM_*` environment | Training on SLURM-based clusters |

The trainer automatically configures distributed setup when a launcher is provided:

```python
trainer = EpochBasedTrainer(
    model=model,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    launcher='pytorch'  # Triggers automatic DDPHook addition
)
```

This triggers the logic in [modelscope/trainers/trainer.py:250-259]() where ModelScope automatically adds a `DDPHook` if no distributed hook is already configured.

### Process Group Management

The trainer maintains parallel groups through the `parallel_groups` dictionary, initialized during hook setup:

```python
# Available in trainer after initialization
trainer.dp_group        # Data parallel group
trainer.tp_group        # Tensor parallel group  
trainer.pp_group        # Pipeline parallel group

# Check availability
trainer.is_dp_group_available()
trainer.is_tp_group_available()  
trainer.is_pp_group_available()
```

Sources: [modelscope/trainers/trainer.py:250-259](), [modelscope/trainers/trainer.py:412-449](), [modelscope/utils/torch_utils.py:51-121]()

## Large-Scale Model Training

### DistributedPipeline for Multi-GPU Models

For models too large to fit on a single GPU, ModelScope provides `DistributedPipeline` which handles model distribution across multiple processes:

```mermaid
flowchart LR
    subgraph "DistributedPipeline Architecture"
        main_process["Main Process"]
        
        subgraph "Worker Pool"
            worker1["Worker 1\n_instantiate_one()"]
            worker2["Worker 2\n_instantiate_one()"]
            workerN["Worker N\n_instantiate_one()"]
        end
        
        subgraph "Model Execution"
            preprocess["preprocess()"]
            forward_dist["_forward_one()"]
            postprocess["postprocess()"]
        end
    end
    
    main_process --> worker1
    main_process --> worker2  
    main_process --> workerN
    
    preprocess --> forward_dist
    forward_dist --> postprocess
```

The `DistributedPipeline` uses multiprocessing to distribute model pieces:

```python
# Initialization creates worker pool
self.model_pool = Pool(self.world_size)
self.model_pool.map(
    partial(self.__class__._instantiate_one, 
            model_dir=self.model_dir, **self.cfg.model), 
    ranks
)

# Forward distributes across workers
res = self.model_pool.map(self.__class__._forward_one, 
                         [inputs] * self.world_size)
```

### Megatron-LM Integration for Large Language Models

ModelScope integrates with Megatron-LM for training very large transformer models through the `DistributedGPT3` implementation and `megatron_util` module.

```mermaid
flowchart TB
    subgraph "Megatron Integration"
        init_megatron_util["init_megatron_util()"]
        DistributedGPT3["DistributedGPT3"]
        
        subgraph "Megatron Components"
            mpu["megatron_util.mpu"]
            GPT3ParallelMLP["GPT3ParallelMLP"]
            GPT3ParallelAttention["GPT3ParallelAttention"]
            VocabParallelEmbedding["VocabParallelEmbedding"]
        end
        
        subgraph "Parallelism Types"
            ColumnParallel["ColumnParallelLinear"]
            RowParallel["RowParallelLinear"]
            tensor_parallel["get_tensor_model_parallel_world_size()"]
        end
    end
    
    init_megatron_util --> mpu
    DistributedGPT3 --> GPT3ParallelMLP
    DistributedGPT3 --> GPT3ParallelAttention
    GPT3ParallelMLP --> ColumnParallel
    GPT3ParallelMLP --> RowParallel
    GPT3ParallelAttention --> VocabParallelEmbedding
```

Sources: [modelscope/pipelines/base.py:438-561](), [modelscope/models/nlp/gpt3/distributed_gpt3.py:39-85](), [modelscope/utils/megatron_utils.py:36-87]()

## Data Parallelism with PyTorch DDP

Data Parallelism is implemented through the `DDPHook` and PyTorch's `DistributedDataParallel`. The model is replicated across devices, with each processing different data batches and gradient synchronization during backward passes.

### EpochBasedTrainer DDP Integration

The trainer's `to_parallel` method converts models to DDP:

```python
def to_parallel(self, model):
    if self.cfg.get('parallel', None) is not None:
        dp_cfg = deepcopy(self.cfg['parallel'])
        dp_cfg.update(dict(
            module=model, 
            device_ids=[torch.cuda.current_device()]
        ))
        return build_parallel(dp_cfg)
    
    # Default DDP configuration
    dp_cfg = dict(
        type='DistributedDataParallel',
        module=model,
        find_unused_parameters=True,
        device_ids=[torch.cuda.current_device()],
        process_group=self.dp_group
    )
    return build_parallel(dp_cfg)
```

### Multi-GPU Evaluation

ModelScope provides specialized evaluation for distributed settings through `multi_gpu_test`:

```python
def multi_gpu_test(trainer, data_loader, device, 
                   metric_classes=None, tmpdir=None, 
                   gpu_collect=False):
    rank, world_size = get_dist_info(trainer.dp_group)
    # Distributed evaluation with result collection
    if gpu_collect:
        metric_classes_list = collect_results_gpu(
            metric_classes, trainer.dp_group
        )
    else:
        metric_classes_list = collect_results_cpu(
            metric_classes, trainer, tmpdir
        )
```

### Configuration Options

Configure DDP through the trainer's parallel configuration:

```json
{
  "parallel": {
    "type": "DistributedDataParallel", 
    "find_unused_parameters": false,
    "broadcast_buffers": true,
    "bucket_cap_mb": 25
  }
}
```

Sources: [modelscope/trainers/trainer.py:823-838](), [modelscope/trainers/utils/inference.py:80-176](), [modelscope/trainers/parallel/builder.py]()

## Megatron-LM Integration for Large-Scale Training

ModelScope provides deep integration with Megatron-LM for training models that exceed single-GPU memory limits through tensor and pipeline parallelism.

### Tensor and Pipeline Parallelism Implementation

The `DistributedGPT3` model demonstrates how ModelScope implements Megatron-style parallelism:

```mermaid
flowchart TB
    subgraph "GPT3 Parallel Architecture"
        GPT3ParallelMLP["GPT3ParallelMLP"]
        GPT3ParallelAttention["GPT3ParallelAttention"]
        
        subgraph "Tensor Parallel Operations"
            ColumnParallel["ColumnParallelLinear\n(dense_h_to_4h)"]
            RowParallel["RowParallelLinear\n(dense_4h_to_h)"]
            VocabParallel["VocabParallelEmbedding"]
        end
        
        subgraph "Communication"
            scatter_to_tp["scatter_to_sequence_parallel_region()"]
            gather_from_tp["gather_from_sequence_parallel_region()"] 
            all_reduce["mpu tensor operations"]
        end
    end
    
    GPT3ParallelMLP --> ColumnParallel
    GPT3ParallelMLP --> RowParallel
    GPT3ParallelAttention --> VocabParallel
    
    ColumnParallel --> scatter_to_tp
    RowParallel --> gather_from_tp
    VocabParallel --> all_reduce
```

### Megatron Utilities Initialization

The `init_megatron_util` function sets up the Megatron environment with model-specific configurations:

```python
def init_megatron_util(megatron_cfg=None, model_dir=None, **kwargs):
    """Initialize megatron_util environment for megatron_based model."""
    # Default configurations for different model types
    _DEFAULT_CFG_WITH_MODEL_TYPE = {
        'gpt-moe': {'version': 'moe', 'world_size': 8},
        'plug': {
            'version': 'v1', 
            'world_size': 8,
            'tensor_model_parallel_size': 8,
            'seed': 1234
        }
    }
```

### Model Parallel Components

Key Megatron components in ModelScope:

| Component | Purpose | Parallelism Type |
|-----------|---------|------------------|
| `ColumnParallelLinear` | Split weights column-wise | Tensor Parallel |
| `RowParallelLinear` | Split weights row-wise | Tensor Parallel |
| `VocabParallelEmbedding` | Split vocabulary across GPUs | Tensor Parallel |
| `GPT3CoreAttention` | Distributed attention computation | Tensor Parallel |

### Configuration Example

```json
{
  "megatron": {
    "world_size": 8,
    "tensor_model_parallel_size": 4,
    "pipeline_model_parallel_size": 2
  },
  "train": {
    "hooks": [
      {
        "type": "MegatronHook",
        "tensor_model_parallel_size": 4,
        "pipeline_model_parallel_size": 2
      }
    ]
  }
}
```

Sources: [modelscope/models/nlp/gpt3/distributed_gpt3.py:39-450](), [modelscope/utils/megatron_utils.py:14-87](), [modelscope/trainers/hooks/__init__.py:21]()

## DeepSpeed Integration

ModelScope also supports DeepSpeed for efficient distributed training with optimizations like ZeRO (Zero Redundancy Optimizer), mixed precision training, and offloading.

### Configuration

To use DeepSpeed, add the `DeepspeedHook` to your training configuration:

```json
{
  "train": {
    "hooks": [
      {
        "type": "DeepspeedHook",
        "config": {
          "train_micro_batch_size_per_gpu": 4,
          "gradient_accumulation_steps": 1,
          "optimizer": {
            "type": "Adam",
            "params": {
              "lr": 1e-5
            }
          },
          "fp16": {
            "enabled": true
          },
          "zero_optimization": {
            "stage": 2
          }
        }
      }
    ]
  }
}
```

Sources: [modelscope/trainers/hooks/__init__.py:20]()

## Practical Usage Examples

### Standard Distributed Training

```python
from modelscope.trainers import build_trainer
from modelscope.metainfo import Trainers

# Standard DDP training
trainer = build_trainer(
    Trainers.default,
    model=model,
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    max_epochs=10,
    launcher='pytorch',  # Automatic DDPHook addition
    device='gpu'
)

trainer.train()
```

### Large-Scale Model with DistributedPipeline

For models exceeding single-GPU memory:

```python
from modelscope.pipelines.base import DistributedPipeline

class LargeModelPipeline(DistributedPipeline):
    @classmethod
    def _instantiate_one(cls, rank, model_dir, **kwargs):
        # Initialize model piece on each worker
        model_piece = load_model_shard(rank, model_dir)
        cls.model_handlers[rank] = model_piece
    
    @classmethod  
    def _forward_one(cls, inputs):
        # Forward through model piece
        return cls.model_handlers[rank](inputs['inputs'])

# Usage
pipeline = LargeModelPipeline(
    model=model_id,
    world_size=8,
    master_ip='127.0.0.1',
    master_port='29500'
)
```

### Megatron-LM Training Configuration

```python
# For GPT-3 style models with Megatron
trainer = EpochBasedTrainer(
    model=model_dir,  # Will auto-detect Megatron config
    train_dataset=train_dataset,
    eval_dataset=eval_dataset,
    cfg_modify_fn=lambda cfg: cfg.update({
        'megatron': {
            'tensor_model_parallel_size': 4,
            'pipeline_model_parallel_size': 2,
            'sequence_parallel': True
        }
    })
)
```

### Command-Line Execution

#### PyTorch DDP Launch
```bash
# Single node, 4 GPUs
torchrun --nproc_per_node=4 --nnodes=1 train.py

# Multi-node with node coordination
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 \
         --master_addr="192.168.1.1" --master_port=29500 train.py
```

#### SLURM Integration
```bash
# SLURM job script
srun --job-name=distributed_train \
     --nodes=4 --ntasks-per-node=8 \
     --gres=gpu:8 --mem=500G \
     python train.py
```

### Environment Variables

Key environment variables for distributed training:

| Variable | Purpose | Set By |
|----------|---------|---------|
| `LOCAL_RANK` | GPU rank within node | Launcher |
| `RANK` | Global process rank | Launcher |
| `WORLD_SIZE` | Total number of processes | Launcher |
| `MASTER_ADDR` | Master node address | User/Launcher |
| `MASTER_PORT` | Master node port | User/Launcher |

Sources: [modelscope/pipelines/base.py:455-561](), [modelscope/utils/torch_utils.py:64-121](), [tests/trainers/test_trainer_gpu.py:65-125]()

## Performance Optimization and Monitoring

### Memory and Communication Optimization

ModelScope provides built-in memory monitoring and optimization features:

```python
# Memory tracking in TextLoggerHook
def _get_max_memory(self, trainer):
    device = torch.cuda.current_device()
    mem = torch.cuda.max_memory_allocated(device=device)
    mem_mb = torch.tensor([int(mem / (1024 * 1024))], 
                         dtype=torch.int, device=device)
    if trainer._dist:
        dist.reduce(mem_mb, 0, op=dist.ReduceOp.MAX)
    return mem_mb.item()
```

### Gradient Synchronization and Accumulation

The trainer automatically handles gradient synchronization for distributed training:

```python
# In training step
if isinstance(train_outputs, ModelOutputBase):
    train_outputs = train_outputs.to_dict()

# Automatic gradient scaling and accumulation
loss = train_outputs['loss']
if self.use_fp16:
    # Automatic mixed precision handling
    loss = self.fp16_scale_loss(loss)

# DDP automatically synchronizes gradients on loss.backward()
```

### Communication Backend Configuration

Configure NCCL backend for optimal GPU-to-GPU communication:

```json
{
  "train": {
    "hooks": [
      {
        "type": "DDPHook",
        "launcher": "pytorch",
        "backend": "nccl"
      }
    ]
  }
}
```

### Batch Size and Learning Rate Scaling

For large-scale training, consider these scaling strategies:

| Strategy | Implementation | Use Case |
|----------|---------------|----------|
| Linear LR Scaling | `lr = base_lr * world_size` | When batch size scales linearly |
| Warmup Scheduling | `LinearWarmup` + base scheduler | Large batch training |
| Gradient Accumulation | `gradient_accumulation_steps` | Memory-constrained scenarios |

### Memory-Efficient Training Patterns

```python
# Large model training with memory optimization
trainer = EpochBasedTrainer(
    model=model,
    train_dataset=train_dataset,
    use_fp16=True,  # Mixed precision training
    cfg_modify_fn=lambda cfg: cfg.update({
        'train': {
            'dataloader': {'batch_size_per_gpu': 4},
            'gradient_accumulation_steps': 8,  # Effective batch size: 4*8*world_size
            'optimizer': {
                'type': 'AdamW',
                'lr': 1e-4 * world_size,  # Scaled learning rate
                'options': {'grad_clip': {'max_norm': 1.0}}
            }
        }
    })
)
```

Sources: [modelscope/trainers/hooks/logger/text_logger_hook.py:75-83](), [modelscope/trainers/trainer.py:852-890](), [modelscope/utils/torch_utils.py:51-121]()

## Debugging and Troubleshooting

### Common Distributed Training Issues

| Issue | Symptoms | Debug Approach |
|-------|----------|----------------|
| Deadlocks | Training hangs indefinitely | Check synchronization points, verify all ranks execute same operations |
| Rank Inconsistency | Different results per rank | Ensure deterministic operations, check random seeding |
| OOM Errors | CUDA out of memory | Reduce batch size, enable gradient checkpointing |
| Communication Failures | NCCL errors, timeout | Verify network connectivity, check firewall settings |

### Debugging Utilities

ModelScope provides several utilities for debugging distributed training:

```python
from modelscope.utils.torch_utils import get_dist_info, is_master, synchronize

# Check distributed state
rank, world_size = get_dist_info()
logger.info(f"Process {rank}/{world_size} initialized")

# Master-only operations
if is_master():
    logger.info("Saving checkpoint...")

# Explicit synchronization points
synchronize()  # Equivalent to torch.distributed.barrier()

# Broadcast objects across ranks
from modelscope.utils.torch_utils import broadcast
shared_data = broadcast(data_from_rank_0, src=0)
```

### Environment Debugging

Check distributed environment setup:

```python
# Verify environment variables
import os
required_vars = ['RANK', 'WORLD_SIZE', 'LOCAL_RANK', 'MASTER_ADDR', 'MASTER_PORT']
for var in required_vars:
    print(f"{var}: {os.environ.get(var, 'NOT SET')}")

# Check CUDA device placement
import torch
print(f"Current device: {torch.cuda.current_device()}")
print(f"Device count: {torch.cuda.device_count()}")
```

### Process Group Verification

Verify parallel groups are properly initialized:

```python
# Check trainer parallel groups
if trainer.is_dp_group_available():
    dp_rank = torch.distributed.get_rank(trainer.dp_group)
    dp_size = torch.distributed.get_world_size(trainer.dp_group)
    print(f"DP group: rank {dp_rank}/{dp_size}")

if trainer.is_tp_group_available():
    tp_rank = torch.distributed.get_rank(trainer.tp_group)
    tp_size = torch.distributed.get_world_size(trainer.tp_group)
    print(f"TP group: rank {tp_rank}/{tp_size}")
```

### Memory and Performance Monitoring

Enable detailed logging for performance analysis:

```python
# Training configuration with detailed logging
cfg = {
    "train": {
        "hooks": [
            {
                "type": "TextLoggerHook",
                "interval": 1,  # Log every iteration for debugging
                "rounding_digits": 6
            },
            {
                "type": "IterTimerHook"  # Track iteration timing
            }
        ]
    }
}
```

Sources: [modelscope/utils/torch_utils.py:123-249](), [modelscope/trainers/hooks/logger/text_logger_hook.py:75-185](), [modelscope/trainers/trainer.py:412-449]()

## Conclusion

ModelScope provides comprehensive support for distributed training across various parallelism strategies and backends. By choosing the appropriate parallelism approach based on your model size, dataset size, and available hardware, you can significantly accelerate training and enable training of larger models.

For specific model training examples with distributed training, refer to the relevant model training documentation.

---

# Page: Fine-tuning Diffusion Models

# Fine-tuning Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py](examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py)
- [examples/pytorch/stable_diffusion/custom/run_train_custom.sh](examples/pytorch/stable_diffusion/custom/run_train_custom.sh)
- [examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py](examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py)
- [examples/pytorch/stable_diffusion/dreambooth/run_train_dreambooth.sh](examples/pytorch/stable_diffusion/dreambooth/run_train_dreambooth.sh)
- [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py](examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py)
- [examples/pytorch/stable_diffusion/lora/run_train_lora.sh](examples/pytorch/stable_diffusion/lora/run_train_lora.sh)
- [examples/pytorch/stable_diffusion/lora_xl/finetune_stable_diffusion_xl_lora.py](examples/pytorch/stable_diffusion/lora_xl/finetune_stable_diffusion_xl_lora.py)
- [examples/pytorch/stable_diffusion/lora_xl/run_train_xl_lora.sh](examples/pytorch/stable_diffusion/lora_xl/run_train_xl_lora.sh)
- [examples/pytorch/stable_diffusion/tutorial.ipynb](examples/pytorch/stable_diffusion/tutorial.ipynb)
- [modelscope/models/multi_modal/stable_diffusion/__init__.py](modelscope/models/multi_modal/stable_diffusion/__init__.py)
- [modelscope/trainers/multi_modal/custom_diffusion/__init__.py](modelscope/trainers/multi_modal/custom_diffusion/__init__.py)
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py](modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py)
- [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py](modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py)
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py](modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py)
- [modelscope/trainers/multi_modal/lora_diffusion_xl/__init__.py](modelscope/trainers/multi_modal/lora_diffusion_xl/__init__.py)
- [modelscope/trainers/multi_modal/lora_diffusion_xl/lora_diffusion_xl_trainer.py](modelscope/trainers/multi_modal/lora_diffusion_xl/lora_diffusion_xl_trainer.py)
- [tests/trainers/test_custom_diffusion_trainer.py](tests/trainers/test_custom_diffusion_trainer.py)

</details>



This document covers ModelScope's specialized training infrastructure for fine-tuning diffusion models using various parameter-efficient and few-shot learning techniques. The system provides trainers for Custom Diffusion, LoRA (Low-Rank Adaptation), DreamBooth, and Stable Diffusion XL variants.

For general training concepts and the base `EpochBasedTrainer` framework, see [EpochBasedTrainer](#5.1). For distributed training setup, see [Distributed and Large-Scale Training](#5.3).

## Overview

ModelScope implements four main approaches for diffusion model fine-tuning, each targeting different use cases and parameter efficiency requirements:

```mermaid
graph TB
    subgraph "Diffusion Fine-tuning Trainers"
        CustomDiffusion["CustomDiffusionTrainer<br/>• Cross-attention fine-tuning<br/>• Modifier token optimization<br/>• Concept-specific adaptation"]
        LoRA["LoraDiffusionTrainer<br/>• Low-rank attention layers<br/>• Parameter-efficient<br/>• Standard diffusion models"]
        DreamBooth["DreamboothDiffusionTrainer<br/>• Subject-driven generation<br/>• Prior preservation loss<br/>• Full model fine-tuning"]
        LoRAXL["LoraDiffusionXLTrainer<br/>• SDXL-specific LoRA<br/>• Enhanced attention processors<br/>• Scaled model support"]
    end
    
    subgraph "Base Training Infrastructure"
        EpochTrainer["EpochBasedTrainer"]
        Hooks["Hook System"]
        Checkpoints["Checkpoint Processors"]
    end
    
    subgraph "Diffusion Models"
        StableDiff["StableDiffusion"]
        StableDiffXL["StableDiffusionXL"]
        UNet["UNet"]
        TextEncoder["TextEncoder"]
    end
    
    CustomDiffusion --> EpochTrainer
    LoRA --> EpochTrainer
    DreamBooth --> EpochTrainer
    LoRAXL --> EpochTrainer
    
    EpochTrainer --> Hooks
    EpochTrainer --> Checkpoints
    
    CustomDiffusion --> StableDiff
    LoRA --> StableDiff
    DreamBooth --> StableDiff
    LoRAXL --> StableDiffXL
    
    StableDiff --> UNet
    StableDiff --> TextEncoder
    StableDiffXL --> UNet
    StableDiffXL --> TextEncoder
```

Sources: [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:265-266](), [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:44-45](), [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:175-176](), [modelscope/trainers/multi_modal/lora_diffusion_xl/lora_diffusion_xl_trainer.py:72-73]()

## Custom Diffusion Training

The `CustomDiffusionTrainer` implements fine-tuning through cross-attention key-value projection layers and modifier token optimization, enabling concept-specific model adaptation with minimal parameter changes.

### Architecture and Implementation

```mermaid
graph LR
    subgraph "Custom Diffusion Components"
        CDTrainer["CustomDiffusionTrainer"]
        CDDataset["CustomDiffusionDataset"]
        CDCheckpoint["CustomCheckpointProcessor"]
        CDAttnProc["CustomDiffusionAttnProcessor"]
    end
    
    subgraph "Training Data"
        InstanceImages["Instance Images"]
        ClassImages["Class Images"] 
        Concepts["concepts_list"]
        ModifierTokens["modifier_token"]
    end
    
    subgraph "Model Components"
        UNetAttn["UNet Attention Layers"]
        TextEmbeddings["Text Encoder Embeddings"]
        AttnProcsLayers["AttnProcsLayers"]
    end
    
    CDTrainer --> CDDataset
    CDTrainer --> CDCheckpoint
    CDTrainer --> CDAttnProc
    
    CDDataset --> InstanceImages
    CDDataset --> ClassImages
    CDDataset --> Concepts
    
    CDTrainer --> ModifierTokens
    CDTrainer --> UNetAttn
    CDTrainer --> TextEmbeddings
    CDTrainer --> AttnProcsLayers
    
    ModifierTokens --> TextEmbeddings
    CDAttnProc --> UNetAttn
```

Sources: [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:80-240](), [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:265-484]()

### Key Components

The `CustomDiffusionTrainer` operates on several core components:

- **Modifier Token Optimization**: New tokens added to the tokenizer and initialized from existing embeddings [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:340-386]()
- **Cross-Attention Modification**: Custom attention processors for key/value projections [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:406-460]()
- **Concept-based Dataset**: Multi-concept training with instance and class preservation [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:80-239]()

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `modifier_token` | Concept identifier in prompts | `<new1>`, `<new2>`, etc. |
| `initializer_token` | Token for embedding initialization | `ktn+pll+ucd` |
| `freeze_model` | Attention layer freezing strategy | `crossattn_kv` or full |
| `with_prior_preservation` | Enable class preservation loss | Boolean flag |

The training process involves several specialized steps:

1. **Token Setup**: Adding modifier tokens to the tokenizer and resizing embeddings [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:354-376]()
2. **Attention Processor Installation**: Custom processors for cross-attention layers [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:443-458]()
3. **Gradient Masking**: Selective gradient updates for new tokens only [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:617-631]()

Sources: [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:265-500]()

## LoRA Fine-tuning

LoRA (Low-Rank Adaptation) provides parameter-efficient fine-tuning by inserting trainable low-rank matrices into attention layers while keeping the base model frozen.

### LoRA Implementation

```mermaid
graph TB
    subgraph "LoRA Training Flow"
        LoRATrainer["LoraDiffusionTrainer"]
        LoRACheckpoint["LoraDiffusionCheckpointProcessor"]
        LoRAAttnProc["LoRAAttnProcessor"]
        AttnProcsLayers["AttnProcsLayers"]
    end
    
    subgraph "Attention Layer Modification"
        OriginalAttn["Original Attention"]
        LoRALayers["LoRA Low-Rank Layers"]
        CombinedOutput["Combined Output"]
    end
    
    subgraph "Training Parameters"
        LoRARank["lora_rank"]
        TorchType["torch_type"]
        SafeSerialization["safe_serialization"]
    end
    
    LoRATrainer --> LoRACheckpoint
    LoRATrainer --> LoRAAttnProc
    LoRATrainer --> AttnProcsLayers
    
    OriginalAttn --> CombinedOutput
    LoRALayers --> CombinedOutput
    LoRAAttnProc --> LoRALayers
    
    LoRARank --> LoRAAttnProc
    TorchType --> LoRACheckpoint
    SafeSerialization --> LoRACheckpoint
```

Sources: [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:44-107]()

The `LoraDiffusionTrainer` implements LoRA by:

1. **Attention Processor Replacement**: Installing `LoRAAttnProcessor` instances for each attention layer [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:69-91]()
2. **Rank Configuration**: Configurable low-rank dimension for adaptation matrices [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:57-89]()
3. **Parameter Isolation**: Only LoRA parameters are optimized during training [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:95-106]()

The checkpoint processor saves only the LoRA weights, enabling efficient model sharing and deployment [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:18-42]().

Sources: [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:44-107]()

## DreamBooth Training

DreamBooth enables subject-driven generation by fine-tuning the entire UNet while using prior preservation loss to maintain model generalization.

### DreamBooth Architecture

```mermaid
graph LR
    subgraph "DreamBooth Training"
        DBTrainer["DreamboothDiffusionTrainer"]
        DBCheckpoint["DreamboothCheckpointProcessor"]
        ClassDataset["ClassDataset"]
        PromptDataset["PromptDataset"]
    end
    
    subgraph "Loss Computation"
        InstanceLoss["Instance Loss"]
        PriorLoss["Prior Preservation Loss"]
        CombinedLoss["Combined Loss"]
    end
    
    subgraph "Data Generation"
        ClassGeneration["Class Image Generation"]
        DiffusionPipeline["DiffusionPipeline"]
        ClassImages["Generated Class Images"]
    end
    
    DBTrainer --> DBCheckpoint
    DBTrainer --> ClassDataset
    DBTrainer --> PromptDataset
    
    DBTrainer --> InstanceLoss
    DBTrainer --> PriorLoss
    InstanceLoss --> CombinedLoss
    PriorLoss --> CombinedLoss
    
    PromptDataset --> ClassGeneration
    ClassGeneration --> DiffusionPipeline
    DiffusionPipeline --> ClassImages
    ClassImages --> ClassDataset
```

Sources: [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:175-284]()

Key features of `DreamboothDiffusionTrainer`:

- **Prior Preservation**: Generates class images to prevent overfitting [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:238-266]()
- **Dual Loss Training**: Combines instance and prior preservation losses [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:326-378]()
- **Full Model Saving**: Saves complete diffusion pipeline [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:58-71]()

The training step processes both instance and class data simultaneously, computing weighted losses for optimal subject learning while preserving general capabilities [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:298-405]().

Sources: [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:175-405]()

## Stable Diffusion XL LoRA

The `LoraDiffusionXLTrainer` extends LoRA support to Stable Diffusion XL models with enhanced attention processors and specialized checkpoint handling.

### SDXL LoRA Differences

| Feature | Standard LoRA | SDXL LoRA |
|---------|---------------|-----------|
| Attention Processor | `LoRAAttnProcessor` | `LoRAAttnProcessor2_0` |
| Checkpoint Format | `save_attn_procs()` | `StableDiffusionXLPipeline.save_lora_weights()` |
| Default Rank | 4 | 16 |
| Optimization Target | `lora_layers.parameters()` | `unet.parameters()` |

The SDXL trainer automatically selects the appropriate attention processor based on PyTorch version capabilities [modelscope/trainers/multi_modal/lora_diffusion_xl/lora_diffusion_xl_trainer.py:114-121]().

Sources: [modelscope/trainers/multi_modal/lora_diffusion_xl/lora_diffusion_xl_trainer.py:72-137]()

## Training Configuration and Usage

### Trainer Registration and Building

All diffusion trainers are registered in the `TRAINERS` registry with specific identifiers:

```mermaid
graph LR
    subgraph "Trainer Registry"
        Registry["TRAINERS Registry"]
        CustomID["Trainers.custom_diffusion"]
        LoRAID["Trainers.lora_diffusion"]  
        DreamBoothID["Trainers.dreambooth_diffusion"]
        LoRAXLID["Trainers.lora_diffusion_xl"]
    end
    
    subgraph "Trainer Classes"
        CustomTrainer["CustomDiffusionTrainer"]
        LoRATrainer["LoraDiffusionTrainer"]
        DreamBoothTrainer["DreamboothDiffusionTrainer"]
        LoRAXLTrainer["LoraDiffusionXLTrainer"]
    end
    
    Registry --> CustomID
    Registry --> LoRAID
    Registry --> DreamBoothID
    Registry --> LoRAXLID
    
    CustomID --> CustomTrainer
    LoRAID --> LoRATrainer
    DreamBoothID --> DreamBoothTrainer
    LoRAXLID --> LoRAXLTrainer
```

Sources: [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:265](), [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:44](), [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py:175](), [modelscope/trainers/multi_modal/lora_diffusion_xl/lora_diffusion_xl_trainer.py:72]()

### Example Configurations

Training configurations are typically provided through command-line arguments and configuration modification functions. Common parameters include:

| Parameter | Custom Diffusion | LoRA | DreamBooth |
|-----------|------------------|------|------------|
| `model` | Stable Diffusion model ID | Stable Diffusion model ID | Stable Diffusion model ID |
| `train_dataset_name` | Instance data source | Training image dataset | Instance data source |
| `max_epochs` | Training duration | Training duration | Training duration |
| `torch_type` | `float32`/`float16` | `float32`/`float16` | `float32`/`float16` |

Specific trainer parameters:
- **Custom Diffusion**: `modifier_token`, `initializer_token`, `freeze_model`, `concepts_list`
- **LoRA**: `lora_rank`, `safe_serialization`
- **DreamBooth**: `instance_prompt`, `class_prompt`, `with_prior_preservation`, `prior_loss_weight`

Sources: [examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py:18-106](), [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py:18-37](), [examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py:18-70]()

### Training Workflow

The typical training workflow follows this pattern:

1. **Dataset Loading**: Using `MsDataset.load()` for training data
2. **Model Instantiation**: `Model.from_pretrained()` with torch type specification
3. **Trainer Building**: `build_trainer()` with trainer-specific parameters
4. **Training Execution**: `trainer.train()` with hook-based monitoring
5. **Pipeline Creation**: Post-training inference pipeline setup

Pipeline integration varies by method:
- **Custom Diffusion**: Requires `custom_dir` and `modifier_token` parameters
- **LoRA**: Uses `lora_dir` parameter for weight loading
- **DreamBooth**: Direct model path usage for full pipeline

Sources: [examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py:140-187](), [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py:70-104](), [examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py:105-144]()

---

# Page: Computer Vision

# Computer Vision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/source/develop.md](docs/source/develop.md)
- [docs/source/develop_cn.md](docs/source/develop_cn.md)
- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/cv/image_matting_pipeline.py](modelscope/pipelines/cv/image_matting_pipeline.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/pipelines/test_image_matting.py](tests/pipelines/test_image_matting.py)
- [tests/pipelines/test_text_classification.py](tests/pipelines/test_text_classification.py)
- [tests/preprocessors/test_image.py](tests/preprocessors/test_image.py)
- [tests/run_config.yaml](tests/run_config.yaml)

</details>



This document provides a comprehensive guide to Computer Vision (CV) capabilities in ModelScope, covering task definitions, pipeline architectures, and implementation patterns for image and video processing tasks. For detailed information about specific image processing pipelines, see [Image Processing Pipelines](#6.1). For general pipeline concepts and the unified interface, see [Pipeline System](#2.2).

## Overview

ModelScope's Computer Vision module provides a unified interface for over 100 CV tasks spanning image classification, object detection, segmentation, image enhancement, video processing, and 3D reconstruction. All CV tasks are accessible through the same `pipeline()` interface while supporting task-specific models, preprocessors, and output formats.

The CV system is organized around the `Fields.cv` designation and integrates with ModelScope's core components through standardized task definitions, model loading, and preprocessing pipelines.

## CV Task Organization

ModelScope organizes CV tasks into logical categories defined in the `CVTasks` class, providing a comprehensive taxonomy for computer vision applications.

### Task Categories Diagram

```mermaid
graph TB
    subgraph "Core CV Tasks"
        ICls["image_classification"]
        IOD["image_object_detection"] 
        ISeg["image_segmentation"]
        FD["face_detection"]
        HD["human_detection"]
    end
    
    subgraph "OCR and Document"
        OcrDet["ocr_detection"]
        OcrRec["ocr_recognition"]
        TabRec["table_recognition"]
        LicPlate["license_plate_detection"]
    end
    
    subgraph "Image Enhancement"
        ISR["image_super_resolution"]
        IDenoise["image_denoising"]
        IColor["image_colorization"]
        IInpaint["image_inpainting"]
        IMatting["portrait_matting"]
    end
    
    subgraph "Human Analysis"
        FaceKP["face_2d_keypoints"]
        BodyKP["body_2d_keypoints"]
        FaceRec["face_recognition"]
        PedAttr["pedestrian_attribute_recognition"]
    end
    
    subgraph "Video Processing"
        VidOD["video_object_detection"]
        VidSeg["video_object_segmentation"]
        VidStab["video_stabilization"]
        VidSR["video_super_resolution"]
    end
    
    subgraph "3D and Advanced"
        Depth["image_depth_estimation"]
        Nerf["nerf_recon_acc"]
        Human3D["human_reconstruction"]
        Motion["motion_generation"]
    end
    
    Fields.cv --> ICls
    Fields.cv --> IOD
    Fields.cv --> ISeg
    Fields.cv --> FD
    Fields.cv --> HD
    Fields.cv --> OcrDet
    Fields.cv --> OcrRec
    Fields.cv --> TabRec
    Fields.cv --> LicPlate
    Fields.cv --> ISR
    Fields.cv --> IDenoise
    Fields.cv --> IColor
    Fields.cv --> IInpaint
    Fields.cv --> IMatting
    Fields.cv --> FaceKP
    Fields.cv --> BodyKP
    Fields.cv --> FaceRec
    Fields.cv --> PedAttr
    Fields.cv --> VidOD
    Fields.cv --> VidSeg
    Fields.cv --> VidStab
    Fields.cv --> VidSR
    Fields.cv --> Depth
    Fields.cv --> Nerf
    Fields.cv --> Human3D
    Fields.cv --> Motion
```

Sources: [modelscope/utils/constant.py:20-193](), [modelscope/metainfo.py:14-139]()

## CV Pipeline Architecture

CV pipelines in ModelScope follow a standardized three-stage processing pattern: preprocess → forward → postprocess, with task-specific implementations registered through the `PIPELINES` registry.

### CV Pipeline Flow Diagram

```mermaid
graph TD
    subgraph "Pipeline Entry"
        PipelineFunc["pipeline()"]
        TaskName["task='image-classification'"]
        ModelInput["model='damo/cv_resnet50_...'"]
    end
    
    subgraph "Pipeline Resolution"
        TaskLookup["Tasks.image_classification"]
        PipelineReg["PIPELINES.register_module()"]
        DefaultModel["DEFAULT_MODEL_FOR_PIPELINE"]
    end
    
    subgraph "Pipeline Components"
        LoadImage["LoadImage.convert_to_ndarray()"]
        CVPreprocessor["ImageClassificationPreprocessor"]
        CVModel["ResNet50/ViT/EfficientNet"]
        OutputFormat["OutputKeys.SCORES, OutputKeys.LABELS"]
    end
    
    subgraph "Execution Flow"
        Preprocess["preprocess(input)"]
        Forward["forward(preprocessed)"]
        Postprocess["postprocess(outputs)"]
    end
    
    PipelineFunc --> TaskLookup
    TaskName --> TaskLookup
    ModelInput --> DefaultModel
    TaskLookup --> PipelineReg
    
    PipelineReg --> LoadImage
    PipelineReg --> CVPreprocessor
    PipelineReg --> CVModel
    
    LoadImage --> Preprocess
    CVPreprocessor --> Preprocess
    Preprocess --> Forward
    CVModel --> Forward
    Forward --> Postprocess
    Postprocess --> OutputFormat
```

Sources: [modelscope/pipelines/builder.py:72-218](), [modelscope/pipelines/cv/__init__.py:1-327](), [modelscope/metainfo.py:630-1140]()

## Key Components

### Models and Backbones

CV models in ModelScope are defined in the `Models` class and registered with specific tasks. The system supports various architectures including ResNet, ViT, YOLO, and specialized models for different CV tasks.

Common model types include:
- **Classification models**: `classification_model`, `easyrobust_model`, `tinynas_classification`
- **Detection models**: `detection`, `realtime_object_detection`, `scrfd`, `retinaface`  
- **Segmentation models**: `cascade_mask_rcnn_swin`, `maskdino_swin`
- **Image enhancement**: `nafnet`, `rrdb`, `gpen`
- **Face analysis**: `arcface`, `mogface`, `mtcnn`

### Preprocessors

CV preprocessors handle image loading, normalization, and task-specific transformations. Key preprocessor types:

- `LoadImage`: Universal image loading and format conversion
- `ImageClassificationMmcvPreprocessor`: Classification-specific preprocessing  
- `ImageInstanceSegmentationPreprocessor`: Segmentation preprocessing
- `ImageRestorationPreprocessor`: Enhancement task preprocessing

### Input Types

CV tasks primarily accept `InputType.IMAGE` inputs, with some tasks supporting additional parameters:

| Task Category | Input Format | Example |
|---------------|--------------|---------|
| Basic Vision | `InputType.IMAGE` | Single image file/array |
| Image Enhancement | `{'img': IMAGE, 'mask': IMAGE}` | Image + mask for inpainting |
| Face Fusion | `{'template': IMAGE, 'user': IMAGE}` | Two images for fusion |
| Style Transfer | `{'content': IMAGE, 'style': IMAGE}` | Content + style images |

Sources: [modelscope/pipeline_inputs.py:94-328]()

### Output Formats

CV pipelines produce standardized outputs defined in `OutputKeys`, enabling consistent result handling across different tasks:

| Task Type | Output Keys | Description |
|-----------|-------------|-------------|
| Classification | `SCORES`, `LABELS` | Confidence scores and class labels |
| Detection | `BOXES`, `SCORES`, `LABELS` | Bounding boxes with confidence |
| Segmentation | `MASKS`, `SCORES`, `LABELS` | Segmentation masks |
| Keypoints | `KEYPOINTS`, `BOXES`, `SCORES` | 2D/3D keypoint coordinates |
| Enhancement | `OUTPUT_IMG` | Enhanced/processed image |
| Matting | `OUTPUT_IMG` | Alpha matte or RGBA image |

Sources: [modelscope/outputs/outputs.py:446-1094]()

## Task-to-Pipeline Mapping

ModelScope maintains a mapping between CV tasks and their default pipeline implementations through the `DEFAULT_MODEL_FOR_PIPELINE` dictionary, enabling automatic model selection and pipeline instantiation.

### Example Task Mappings

```mermaid
graph LR
    subgraph "Task Registration"
        ICTask["Tasks.image_classification"]
        IMTask["Tasks.portrait_matting"] 
        FDTask["Tasks.face_detection"]
        ODTask["Tasks.image_object_detection"]
    end
    
    subgraph "Pipeline Mapping"
        ICPipe["Pipelines.image_classification"]
        IMPipe["Pipelines.portrait_matting"]
        FDPipe["Pipelines.mog_face_detection"]
        ODPipe["Pipelines.object_detection"]
    end
    
    subgraph "Default Models"
        ICModel["'damo/cv_resnet50_...'"]
        IMModel["'damo/cv_unet_image-matting'"]
        FDModel["'damo/cv_resnet101_face-detection_...'"]
        ODModel["'damo/cv_vit_object-detection_coco'"]
    end
    
    ICTask --> ICPipe
    IMTask --> IMPipe  
    FDTask --> FDPipe
    ODTask --> ODPipe
    
    ICPipe --> ICModel
    IMPipe --> IMModel
    FDPipe --> FDModel
    ODPipe --> ODModel
```

Sources: [modelscope/metainfo.py:630-1140]()

## Usage Examples

### Basic Image Classification

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Using default model
classifier = pipeline(Tasks.image_classification)
result = classifier('path/to/image.jpg')
# Returns: {'scores': [0.9, 0.1, ...], 'labels': ['dog', 'cat', ...]}

# Using specific model
classifier = pipeline(
    Tasks.image_classification, 
    model='damo/cv_resnet50_image-classification_ImageNet'
)
```

### Image Matting Pipeline

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks
from modelscope.outputs import OutputKeys

matting_pipeline = pipeline(Tasks.portrait_matting)
result = matting_pipeline('portrait.jpg')
alpha_matte = result[OutputKeys.OUTPUT_IMG]  # RGBA image with alpha channel
```

### Object Detection with Custom Preprocessing

```python
from modelscope.pipelines import pipeline  
from modelscope.utils.constant import Tasks

detector = pipeline(
    Tasks.image_object_detection,
    model='damo/cv_vit_object-detection_coco'
)

result = detector('street_scene.jpg')
boxes = result[OutputKeys.BOXES]      # [[x1,y1,x2,y2], ...]
scores = result[OutputKeys.SCORES]    # [0.95, 0.87, ...]  
labels = result[OutputKeys.LABELS]    # ['person', 'car', ...]
```

Sources: [tests/pipelines/test_image_matting.py:14-65](), [modelscope/pipelines/cv/image_matting_pipeline.py:24-69]()

## Integration with Core Framework

CV pipelines integrate seamlessly with ModelScope's core framework components:

- **Registry System**: CV pipelines register with `PIPELINES` using task-specific decorators
- **Model Loading**: Automatic model download and caching through `Model.from_pretrained()`
- **Device Management**: GPU/CPU placement handled automatically by the framework
- **Preprocessing**: Unified preprocessing interface with task-specific implementations
- **Hub Integration**: Direct model loading from ModelScope Hub with revision control

The CV module leverages the framework's plugin system for extending functionality and supports both local and remote model execution through the unified pipeline interface.

Sources: [modelscope/pipelines/builder.py:25-55](), [modelscope/pipelines/cv/__init__.py:129-327](), [modelscope/metainfo.py:1-262]()

---

# Page: Image Processing Pipelines

# Image Processing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/source/develop.md](docs/source/develop.md)
- [docs/source/develop_cn.md](docs/source/develop_cn.md)
- [modelscope/pipelines/cv/image_matting_pipeline.py](modelscope/pipelines/cv/image_matting_pipeline.py)
- [tests/pipelines/test_image_matting.py](tests/pipelines/test_image_matting.py)
- [tests/pipelines/test_text_classification.py](tests/pipelines/test_text_classification.py)
- [tests/preprocessors/test_image.py](tests/preprocessors/test_image.py)

</details>



## Purpose and Scope

This document covers the computer vision image processing pipelines in ModelScope, focusing on the architecture, implementation, and usage of image-based AI tasks. Image processing pipelines handle tasks such as portrait matting, universal matting, image classification, and other computer vision operations through a unified pipeline interface.

For information about multi-modal pipelines that combine vision and language, see [Multi-Modal Tasks](#9). For training computer vision models, see [Training System](#5).

## Overview

ModelScope's image processing pipelines provide a standardized interface for computer vision tasks through the pipeline abstraction. These pipelines follow the core three-stage processing pattern (preprocess → forward → postprocess) and integrate seamlessly with the ModelScope Hub for model loading and caching.

**Image Processing Pipeline Architecture**

```mermaid
graph TB
    subgraph "Pipeline Interface Layer"
        PipelineFunc["pipeline()"]
        TaskEnum["Tasks Enumeration"]
    end
    
    subgraph "Task Registration System"
        PipelineRegistry["PIPELINES Registry"]
        TaskMapping["Task-to-Pipeline Mapping"]
    end
    
    subgraph "Image Pipeline Implementations"
        ImageMattingPipeline["ImageMattingPipeline"]
        ImageClassificationPipeline["ImageClassificationPipeline"]
        OtherImagePipelines["Other CV Pipelines"]
    end
    
    subgraph "Processing Components"
        LoadImage["LoadImage Preprocessor"]
        ModelInference["Model Forward Pass"]
        OutputProcessor["Output Processing"]
    end
    
    subgraph "Model and Data Infrastructure"
        ModelLoader["Model Loading"]
        HubIntegration["ModelScope Hub"]
        CacheSystem["Model Cache"]
    end
    
    PipelineFunc --> TaskEnum
    TaskEnum --> PipelineRegistry
    PipelineRegistry --> TaskMapping
    TaskMapping --> ImageMattingPipeline
    TaskMapping --> ImageClassificationPipeline
    TaskMapping --> OtherImagePipelines
    
    ImageMattingPipeline --> LoadImage
    ImageMattingPipeline --> ModelInference
    ImageMattingPipeline --> OutputProcessor
    
    ModelInference --> ModelLoader
    ModelLoader --> HubIntegration
    HubIntegration --> CacheSystem
```

Sources: [modelscope/pipelines/cv/image_matting_pipeline.py:1-69](), [tests/pipelines/test_image_matting.py:1-66]()

## Task Registration and Pipeline Discovery

Image processing pipelines use the ModelScope registry system to map tasks to pipeline implementations. The registration mechanism allows automatic discovery and instantiation of the appropriate pipeline for each task.

**Pipeline Registration System**

```mermaid
graph TD
    subgraph "Task Definition"
        PortraitMatting["Tasks.portrait_matting"]
        UniversalMatting["Tasks.universal_matting"]
        ImageClassification["Tasks.image_classification"]
    end
    
    subgraph "Pipeline Registration"
        PipelinesDecorator["@PIPELINES.register_module()"]
        ModuleMapping["module_name=Pipelines.portrait_matting"]
        RegistryStorage["PIPELINES Registry Store"]
    end
    
    subgraph "Pipeline Classes"
        ImageMattingPipelineClass["ImageMattingPipeline"]
        ClassInheritance["extends Pipeline"]
        PipelineInterface["preprocess() forward() postprocess()"]
    end
    
    subgraph "Pipeline Instantiation"
        PipelineBuilder["Pipeline Builder"]
        ModelLoading["Model.from_pretrained()"]
        ConfigMerging["Configuration Merging"]
    end
    
    PortraitMatting --> PipelinesDecorator
    UniversalMatting --> PipelinesDecorator
    PipelinesDecorator --> ModuleMapping
    ModuleMapping --> RegistryStorage
    
    RegistryStorage --> ImageMattingPipelineClass
    ImageMattingPipelineClass --> ClassInheritance
    ClassInheritance --> PipelineInterface
    
    PipelineInterface --> PipelineBuilder
    PipelineBuilder --> ModelLoading
    PipelineBuilder --> ConfigMerging
```

Sources: [modelscope/pipelines/cv/image_matting_pipeline.py:24-28]()

## ImageMattingPipeline Implementation

The `ImageMattingPipeline` class demonstrates the standard implementation pattern for image processing pipelines in ModelScope. It handles both portrait matting and universal matting tasks using TensorFlow-based models.

### Core Components

| Component | Description | File Reference |
|-----------|-------------|----------------|
| `Pipeline` base class | Abstract base providing pipeline interface | [modelscope/pipelines/base.py]() |
| `@PIPELINES.register_module()` | Decorator for task registration | [modelscope/pipelines/cv/image_matting_pipeline.py:24-27]() |
| `LoadImage` preprocessor | Image loading and conversion utilities | [modelscope/preprocessors]() |
| TensorFlow model loading | Graph definition and session management | [modelscope/pipelines/cv/image_matting_pipeline.py:37-52]() |

### Three-Stage Processing Pattern

**Image Processing Data Flow**

```mermaid
graph LR
    subgraph "Input Stage"
        InputImage["Input Image"]
        ImagePath["File Path or ndarray"]
    end
    
    subgraph "Preprocess Stage"
        LoadImageStep["LoadImage.convert_to_ndarray()"]
        FloatConversion["img.astype(float)"]
        DictWrapper["{'img': img}"]
    end
    
    subgraph "Forward Stage"
        TFSession["TensorFlow Session"]
        FeedDict["feed_dict creation"]
        ModelInference["session.run()"]
        ColorConversion["cv2.cvtColor(RGBA2BGRA)"]
    end
    
    subgraph "Postprocess Stage"
        OutputKeys["OutputKeys.OUTPUT_IMG"]
        ResultDict["Result Dictionary"]
    end
    
    InputImage --> LoadImageStep
    ImagePath --> LoadImageStep
    LoadImageStep --> FloatConversion
    FloatConversion --> DictWrapper
    
    DictWrapper --> FeedDict
    FeedDict --> TFSession
    TFSession --> ModelInference
    ModelInference --> ColorConversion
    
    ColorConversion --> OutputKeys
    OutputKeys --> ResultDict
```

Sources: [modelscope/pipelines/cv/image_matting_pipeline.py:54-68]()

## Pipeline Usage Patterns

ModelScope image processing pipelines support multiple usage patterns for different scenarios, from simple single-image processing to batch processing with datasets.

### Basic Pipeline Creation

```python
# Using specific model
img_matting = pipeline(Tasks.portrait_matting, model='damo/cv_unet_image-matting')

# Using default model for task
img_matting = pipeline(Tasks.portrait_matting)
```

### Input Data Handling

| Input Type | Description | Example |
|------------|-------------|---------|
| File path | String path to image file | `'data/test/images/image_matting.png'` |
| Dataset | MsDataset with image data | `MsDataset.load(input_location, target='image')` |
| Direct array | NumPy array or PIL Image | Direct image data |

Sources: [tests/pipelines/test_image_matting.py:26-46]()

### Output Processing

Image processing pipelines return results through the `OutputKeys` system, providing standardized access to pipeline outputs.

**Output Structure**

```mermaid
graph TD
    subgraph "Pipeline Output"
        ResultDict["Result Dictionary"]
        OutputKeysOutput["OutputKeys.OUTPUT_IMG"]
    end
    
    subgraph "Data Types"
        NumpyArray["NumPy ndarray"]
        ImageFormat["Image format (BGR/BGRA)"]
        CVWritable["cv2.imwrite() compatible"]
    end
    
    subgraph "Usage Patterns"
        SingleResult["Single image result"]
        GeneratorResult["Dataset generator results"]
        IterableProcessing["for result in pipeline(dataset)"]
    end
    
    ResultDict --> OutputKeysOutput
    OutputKeysOutput --> NumpyArray
    NumpyArray --> ImageFormat
    ImageFormat --> CVWritable
    
    CVWritable --> SingleResult
    CVWritable --> GeneratorResult
    GeneratorResult --> IterableProcessing
```

Sources: [tests/pipelines/test_image_matting.py:28-29](), [tests/pipelines/test_image_matting.py:36-37]()

## Model Loading and Framework Integration

Image processing pipelines integrate with ModelScope's model loading infrastructure and support multiple deep learning frameworks. The `ImageMattingPipeline` demonstrates TensorFlow integration patterns.

### TensorFlow Integration

The pipeline uses TensorFlow v1 compatibility mode for model loading and inference:

```python
# Framework setup
if tf.__version__ >= '2.0':
    tf = tf.compat.v1

# Session configuration
config = tf.ConfigProto(allow_soft_placement=True)
config.gpu_options.allow_growth = True
self._session = tf.Session(config=config)
```

### Model File Management

| Component | Description | Location |
|-----------|-------------|----------|
| `ModelFile.TF_GRAPH_FILE` | TensorFlow graph definition | Model directory |
| `model_path` | Full path to model file | `osp.join(self.model, ModelFile.TF_GRAPH_FILE)` |
| Graph loading | `tf.import_graph_def()` | Session initialization |

Sources: [modelscope/pipelines/cv/image_matting_pipeline.py:37-52]()

## Testing and Validation

Image processing pipelines include comprehensive test coverage demonstrating different usage scenarios and integration patterns.

### Test Levels and Coverage

| Test Level | Description | Example Test |
|------------|-------------|--------------|
| Level 0 | Basic interface validation | Core pipeline functionality |
| Level 1 | End-to-end workflow testing | `test_run_modelhub()` |
| Level 2 | Comprehensive scenario testing | `test_run_modelhub_default_model()` |

### Dataset Integration Testing

The test suite validates pipeline integration with various data sources:

- Single image files: `'data/test/images/image_matting.png'`
- Local image directories: `input_location = ['/dir/to/images']`
- ModelScope Hub datasets: `MsDataset.load('fixtures_image_utils', namespace='damotest')`

Sources: [tests/pipelines/test_image_matting.py:20-61](), [docs/source/develop.md:40-44]()

## Extension and Customization

Image processing pipelines can be extended through the registry system and custom pipeline implementations. New tasks can be registered by implementing the `Pipeline` interface and using the `@PIPELINES.register_module()` decorator.

### Custom Pipeline Implementation Pattern

```python
@PIPELINES.register_module(Tasks.your_task, module_name=Pipelines.your_pipeline)
class YourImagePipeline(Pipeline):
    def preprocess(self, input: Input) -> Dict[str, Any]:
        # Image preprocessing logic
        
    def forward(self, input: Dict[str, Any]) -> Dict[str, Any]:
        # Model inference logic
        
    def postprocess(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        # Output processing logic
```

Sources: [modelscope/pipelines/cv/image_matting_pipeline.py:24-68]()

---

# Page: Natural Language Processing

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

# Page: Text Generation and LLM Support

# Text Generation and LLM Support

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



The Text Generation system in ModelScope provides a comprehensive interface for generating text using large language models. It combines standardized pipelines for text generation with an advanced template management system that automatically adapts to different model families. The system handles preprocessing, model inference, post-processing, and template selection for a wide range of models including Llama, Qwen, ChatGLM, Gemma, Phi, Mistral, and many others.

For specialized chat-focused LLM pipelines, see [Large Language Model Pipeline](#7.2), and for other NLP tasks, see [Other NLP Tasks](#7.3).

## System Architecture

```mermaid
graph TD
    subgraph "Pipeline Interface Layer"
        Pipeline["Pipeline(__call__, stream_generate)"]
        --> TextGenPipeline["TextGenerationPipeline"]
    end
    
    subgraph "Pipeline Variants"
        TextGenPipeline --> TextGenT5["TextGenerationT5Pipeline"]
        TextGenPipeline --> ChatGLM["ChatGLM6bTextGenerationPipeline"]
        TextGenPipeline --> ChatGLMV2["ChatGLM6bV2TextGenerationPipeline"]
        TextGenPipeline --> QWen["QWenTextGenerationPipeline"]
        TextGenPipeline --> QWenChat["QWenChatPipeline"]
        TextGenPipeline --> SeqGPT["SeqGPTPipeline"]
        TextGenPipeline --> Llama2["Llama2TaskPipeline"]
        TextGenPipeline --> Llama2Chat["Llama2chatTaskPipeline"]
    end
    
    subgraph "Template Management"
        TemplateLoader["TemplateLoader"]
        TemplateInfo["TemplateInfo"]
        TemplateType["TemplateType"]
        TemplateLoader --> TemplateInfo
        TemplateLoader --> TemplateType
    end
    
    subgraph "Core Components"
        Preprocessor["Preprocessor"]
        Model["Model"]
        Tokenizer["AutoTokenizer"]
    end
    
    TextGenPipeline --> Preprocessor
    TextGenPipeline --> Model
    TextGenPipeline --> TemplateLoader
    Preprocessor --> Tokenizer
    TemplateLoader --> Tokenizer
```

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:35-37](), [modelscope/pipelines/nlp/text_generation_pipeline.py:571-573](), [modelscope/preprocessors/templates/loader.py:15-21]()

## Core Components

### TextGenerationPipeline

The `TextGenerationPipeline` class is the foundation for text generation tasks. It inherits from `Pipeline` and includes streaming capabilities through `PipelineStreamingOutputMixin`.

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as TextGenerationPipeline
    participant Preprocessor
    participant Model
    participant Postprocessor
    
    User->>Pipeline: __call__(input_text)
    Pipeline->>Preprocessor: preprocess(input_text)
    Preprocessor-->>Pipeline: tokenized_input
    Pipeline->>Model: forward(tokenized_input)
    Model-->>Pipeline: generated_tokens
    Pipeline->>Postprocessor: postprocess(generated_tokens)
    Postprocessor-->>Pipeline: decoded_text
    Pipeline-->>User: {"text": decoded_text}
```

Key methods:
- `__init__`: Initializes the pipeline with a model and preprocessor
- `forward`: Handles model inference 
- `decode`: Converts tokens to text
- `postprocess`: Processes and formats the output

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:37-93]()

### Preprocessors

The pipeline uses different preprocessors depending on the model type:

| Preprocessor | Description | Use Case |
|--------------|-------------|----------|
| `TextGenerationTransformersPreprocessor` | Uses HuggingFace tokenizers | Most models |
| `TextGenerationJiebaPreprocessor` | Uses Jieba for Chinese segmentation | Chinese models |
| `TextGenerationSentencePiecePreprocessor` | Uses SentencePiece tokenization | Models with SentencePiece |
| `TextGenerationT5Preprocessor` | Specialized for T5-type models | T5 models |

Sources: [modelscope/preprocessors/nlp/text_generation_preprocessor.py:22-33](), [modelscope/preprocessors/nlp/text_generation_preprocessor.py:102-152]()

### Models

The text generation pipeline supports various model implementations:

```mermaid
graph TD
    Model["Model Base Class"] --> TorchModel["TorchModel"]
    TorchModel --> TextGenModel["GPT3ForTextGeneration"]
    TextGenModel --> DistGPT3["DistributedGPT3"]
    TorchModel --> OtherModels["Other Model Implementations"]
    
    subgraph "Generation Methods"
        TextGenModel --> GenerateMethod["generate()"]
        TextGenModel --> StreamMethod["stream_generate()"]
    end
```

Sources: [modelscope/models/nlp/gpt3/text_generation.py:19-86]()

## Usage Examples

### Basic Usage

```python
from modelscope.pipelines import pipeline

# Initialize with model ID
pipe = pipeline(task='text-generation', 
                model='damo/nlp_palm2.0_text-generation_chinese-base')

# Generate text from input
result = pipe("本文总结了十个可穿戴产品的设计原则，而这些原则，同样也是笔者认为是这个行业最吸引人的地方：")
print(result['text'])

# Or use dictionary input
result = pipe({'sentence': "本文总结了十个可穿戱产品的设计原则，而这些原则，同样也是笔者认为是这个行业最吸引人的地方："})
print(result['text'])
```

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:57-67]()

### Control Generation Parameters

```python
# Control generation with parameters
result = pipe("中国的首都是", 
              top_p=0.9,         # Nucleus sampling parameter
              temperature=0.7,   # Temperature for sampling
              max_length=100)    # Maximum length to generate
```

Sources: [tests/pipelines/test_text_generation.py:98-105]()

### Batch Processing

```python
# Process multiple inputs in batch
inputs = [
    "本文总结了十个可穿戴产品的设计原则",
    "本文总结了十个可穿戴产品",
    "本文总结了十个可穿戴"
]
results = pipe(inputs, batch_size=2)  # Process 2 inputs at a time
```

Sources: [tests/pipelines/test_text_generation.py:108-114]()

### Streaming Generation

The streaming capability allows token-by-token generation for interactive applications:

```python
# Stream tokens as they're generated
for output in pipe.stream_generate("好的", max_length=64):
    print(output['text'], end='\r')  # Update display in place
```

Sources: [tests/pipelines/test_text_generation.py:154-158](), [modelscope/utils/streaming_output.py:38-105]()

## Specialized Pipeline Variants

### TextGenerationT5Pipeline

Specialized for sequence-to-sequence T5 models:

```python
# T5 pipeline for text2text generation tasks
t5_pipe = pipeline(
    task='text2text_generation', 
    model='t5-translation-model-id'
)
result = t5_pipe("Translate English to German: The weather is nice today.")
```

The T5 pipeline handles task-specific prefixes and manages different max lengths for source and target.

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:143-202]()

### ChatGLM Pipelines

Specialized for ChatGLM models with chat capabilities:

```python
chatglm_pipe = pipeline(
    task='chat', 
    module_name='chatglm6b-text-generation',
    model='THUDM/chatglm-6b'
)
response = chatglm_pipe({'text': "介绍一下你自己", 'history': []})
```

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:207-246](), [modelscope/pipelines/nlp/text_generation_pipeline.py:249-307]()

### QWen Pipelines

ModelScope provides specialized pipelines for Qwen models with automatic template detection:

```python
# Qwen Text Generation Pipeline
qwen_pipe = pipeline(
    task='text-generation', 
    module_name='qwen-text-generation',
    model='Qwen/Qwen2.5-7B-Instruct',
    device_map='auto'
)
result = qwen_pipe("Write a short poem about nature")

# Qwen Chat Pipeline with conversation history
qwen_chat = pipeline(
    task='chat',
    module_name='qwen-chat', 
    model='Qwen/Qwen2.5-7B-Instruct'
)
response = qwen_chat({
    'text': 'What is machine learning?',
    'history': [('Hello', 'Hi there! How can I help you?')]
})
```

The Qwen pipelines automatically detect model variants and apply appropriate templates:
- Qwen 2.5+ models use `TemplateType.qwen` 
- Qwen2-Math models get specialized math templates
- CodeQwen models get code-specific formatting

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:310-372](), [modelscope/pipelines/nlp/text_generation_pipeline.py:377-435](), [modelscope/preprocessors/templates/loader.py:221-255]()

### Llama2 Pipelines

Specialized for Meta's Llama2 models:

```python
llama_pipe = pipeline(
    task='text-generation', 
    module_name='llama2_text_generation_pipeline',
    model='modelscope/Llama-2-7b-ms',
    device_map='auto',
    torch_dtype=torch.float16
)
result = llama_pipe("咖啡的作用是什么？",
                   max_length=200, 
                   do_sample=True, 
                   top_p=0.85,
                   temperature=1.0)
```

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:488-568]()

## Internal Pipeline Flow

```mermaid
graph TD
    subgraph "Pipeline Entry Points"
        Call["__call__(input)"]
        Stream["stream_generate(input)"]
    end
    
    subgraph "Processing Stages"
        Preprocess["preprocess(input)"]
        Forward["forward(inputs)"]
        Postprocess["postprocess(outputs)"]
    end
    
    subgraph "Model Interaction"
        ModelGenerate["model.generate()"]
        ModelStream["model.stream_generate()"]
    end
    
    Call --> Preprocess
    Stream --> Preprocess
    
    Preprocess --> Forward
    Forward --> ModelGenerate
    
    Stream -.-> ModelStream
    
    ModelGenerate --> Postprocess
    ModelStream -.-> Postprocess
    
    Postprocess --> Result["Return Result"]
```

1. **Input Processing**:
   - Pipeline accepts string or dictionary input
   - Input is tokenized by the preprocessor
   - Resulting tokens are passed to the model

2. **Generation**:
   - Model executes token generation with specified parameters
   - For standard generation, all tokens are generated at once
   - For streaming, tokens are yielded one-by-one

3. **Output Processing**:
   - Output tokens are decoded to text
   - Special tokens are removed
   - Formatted result is returned

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:97-117](), [modelscope/pipelines/nlp/text_generation_pipeline.py:123-140]()

## Template Management System

ModelScope includes a sophisticated template management system that automatically detects and applies the correct conversation template based on model names. This system supports over 100+ model families with their specific chat formats.

### Template Detection Flow

```mermaid
graph TD
    subgraph "Model Identification"
        ModelName["Model Name/Path"]
        --> RegexMatch["Regex Pattern Matching"]
        RegexMatch --> TemplateInfo["TemplateInfo Selection"]
    end
    
    subgraph "Template Components"
        TemplateInfo --> TemplateType["TemplateType"]
        TemplateInfo --> ModelfilePrefix["modelfile_prefix"]
        TemplateInfo --> TemplateRegex["template_regex"]
    end
    
    subgraph "Template Application"
        TemplateType --> Template["Template Instance"]
        Template --> Tokenizer["AutoTokenizer"]
        Template --> ChatFormat["Chat Format"]
    end
    
    ModelName -.-> Examples["'LLM-Research/Meta-Llama-3-8B-Instruct'<br/>'Qwen/Qwen2.5-3B-Instruct'<br/>'deepseek-ai/DeepSeek-V2.5'"]
```

Sources: [modelscope/preprocessors/templates/loader.py:55-285](), [modelscope/preprocessors/templates/loader.py:23-47]()

### Supported Model Families

The template system supports extensive model families through regex pattern matching:

| Model Family | Template Type | Example Models |
|--------------|---------------|----------------|
| Llama 3.x | `TemplateType.llama3` | Meta-Llama-3.1-8B-Instruct, Llama-3.2-11B-Vision |
| Llama 2.x | `TemplateType.llama` | Llama-2-7b-chat-ms, CodeLlama variants |
| Qwen 2.5+ | `TemplateType.qwen` | Qwen2.5-3B-Instruct, Qwen2.5-Coder |
| DeepSeek V2.5 | `TemplateType.deepseek2_5` | DeepSeek-V2.5 |
| DeepSeek Coder | `TemplateType.deepseek_coder` | deepseek-coder-v2, deepseek-coder-1.3b |
| Gemma 2/3 | `TemplateType.gemma` | gemma-2-27b-it, gemma3-27b-it |
| Phi 3/4 | `TemplateType.phi3` | Phi-3-128k-instruct, phi-4-mini |
| ChatGLM 4 | `TemplateType.chatglm4` | glm-4-9b-chat |
| Yi Coder | `TemplateType.yi_coder` | Yi-Coder-9B-Chat |

Sources: [modelscope/preprocessors/templates/loader.py:77-120](), [modelscope/preprocessors/templates/loader.py:161-196](), [modelscope/preprocessors/templates/loader.py:210-255]()

### Template Loading API

```python
from modelscope.preprocessors.templates.loader import TemplateLoader

# Load template by model ID
template = TemplateLoader.load_by_model_id('LLM-Research/Meta-Llama-3-8B-Instruct')
print(template.template_type)  # TemplateType.llama3

# Convert to Ollama format
ollama_config, info = TemplateLoader.to_ollama('Qwen/Qwen2.5-3B-Instruct-GGUF')
```

The `TemplateLoader` class provides methods for:
- `load_by_model_id()`: Detect and load appropriate template
- `to_ollama()`: Convert ModelScope models to Ollama format
- Pattern matching against 100+ model family regex patterns

Sources: [tests/tools/test_to_ollama.py:21-28](), [tests/tools/test_to_ollama.py:90-96]()

### Template Configuration

Each `TemplateInfo` contains:

```python
@dataclass
class TemplateInfo:
    template: str = None                    # Template type identifier
    template_regex: str = None              # Regex for model name matching
    modelfile_prefix: str = None            # URL prefix for Ollama modelfiles
    allow_general_name: bool = True         # Allow generic name matching
```

The system uses ordered pattern matching with specific patterns taking precedence over general ones.

Sources: [modelscope/preprocessors/templates/loader.py:15-21]()

## Advanced Features

### Model Precision Control

```python
# Use half precision (float16)
pipe = pipeline('text-generation', 
                model='model_id', 
                torch_dtype=torch.float16)

# Use bfloat16 precision (for Ampere+ GPUs)
pipe = pipeline('text-generation', 
                model='model_id', 
                torch_dtype=torch.bfloat16)

# Quantize ChatGLM models
chatglm_pipe = pipeline('chat', 
                        model='model_id', 
                        quantization_bit=4)
```

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:224-227](), [modelscope/pipelines/nlp/text_generation_pipeline.py:269-272]()

### Device Mapping

```python
# Automatic device mapping for models larger than GPU memory
pipe = pipeline('text-generation', 
                model='model_id', 
                device_map='auto')

# Specific device mapping
pipe = pipeline('text-generation', 
                model='model_id', 
                device_map={'model.layers.0': 0, 'model.layers.1': 1})
```

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:381-383](), [modelscope/pipelines/nlp/text_generation_pipeline.py:266-268]()

## Implementation Details

### Registration System

Pipelines are registered using the ModelScope registry system:

```python
@PIPELINES.register_module(Tasks.text_generation, module_name=Pipelines.text_generation)
class TextGenerationPipeline(Pipeline, PipelineStreamingOutputMixin):
    # Implementation
```

This enables finding the correct pipeline implementation when using the `pipeline()` function.

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:35-37]()

### Tokenization and Decoding

The pipeline handles various tokenization and decoding methods:

```python
# Standard decoding
def decode(self, inputs) -> str:
    return self.preprocessor.decode(inputs.tolist(), skip_special_tokens=True)

# SentencePiece decoding
def sentence_piece(self, inputs) -> str:
    return self.preprocessor.decode(inputs.tolist())

# RoBERTa-specific decoding
def roberta(self, inputs) -> str:
    decoded = self.preprocessor.decode(inputs.tolist())
    return decoded.replace('<q>', '. ').replace('<mask>', '. ').replace('</s>', '')
```

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:111-121]()

### Streaming Implementation

The streaming capability leverages Python generators to yield results incrementally:

```python
def stream_generate(self, input, **kwargs):
    # Process inputs
    inputs = self.preprocess(input)
    
    # Generate tokens incrementally
    for output in self.model.stream_generate(inputs, **kwargs):
        # Process each batch of tokens
        yield self.postprocess(output)
```

This feature utilizes the `PipelineStreamingOutputMixin` mixin class that adds streaming functionality to the pipeline.

Sources: [modelscope/utils/streaming_output.py:38-105](), [modelscope/pipelines/nlp/text_generation_pipeline.py:22]()

The Text Generation Pipeline provides a flexible and powerful interface for text generation tasks, supporting a wide range of models and use cases, from simple text completion to complex story generation and specialized tasks like translation.

Sources: [modelscope/pipelines/nlp/text_generation_pipeline.py:1-661]()

---

# Page: Large Language Model Pipeline

# Large Language Model Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [.pre-commit-config_local.yaml](.pre-commit-config_local.yaml)
- [modelscope/models/nlp/gpt3/__init__.py](modelscope/models/nlp/gpt3/__init__.py)
- [modelscope/models/nlp/gpt3/backbone.py](modelscope/models/nlp/gpt3/backbone.py)
- [modelscope/models/nlp/gpt3/configuration.py](modelscope/models/nlp/gpt3/configuration.py)
- [modelscope/models/nlp/gpt3/distributed_gpt3.py](modelscope/models/nlp/gpt3/distributed_gpt3.py)
- [modelscope/models/nlp/gpt3/text_generation.py](modelscope/models/nlp/gpt3/text_generation.py)
- [modelscope/models/nlp/gpt3/tokenizer.py](modelscope/models/nlp/gpt3/tokenizer.py)
- [modelscope/models/nlp/heads/text_generation_head.py](modelscope/models/nlp/heads/text_generation_head.py)
- [modelscope/models/nlp/task_models/text_generation.py](modelscope/models/nlp/task_models/text_generation.py)
- [modelscope/pipelines/nlp/distributed_gpt3_pipeline.py](modelscope/pipelines/nlp/distributed_gpt3_pipeline.py)
- [modelscope/pipelines/nlp/mglm_text_summarization_pipeline.py](modelscope/pipelines/nlp/mglm_text_summarization_pipeline.py)
- [modelscope/preprocessors/nlp/text_generation_preprocessor.py](modelscope/preprocessors/nlp/text_generation_preprocessor.py)
- [modelscope/preprocessors/templates/__init__.py](modelscope/preprocessors/templates/__init__.py)
- [modelscope/preprocessors/templates/base.py](modelscope/preprocessors/templates/base.py)
- [modelscope/preprocessors/templates/loader.py](modelscope/preprocessors/templates/loader.py)
- [modelscope/preprocessors/templates/loss_scale.py](modelscope/preprocessors/templates/loss_scale.py)
- [modelscope/preprocessors/templates/template.py](modelscope/preprocessors/templates/template.py)
- [modelscope/preprocessors/templates/utils.py](modelscope/preprocessors/templates/utils.py)
- [modelscope/trainers/hooks/logger/tensorboard_hook.py](modelscope/trainers/hooks/logger/tensorboard_hook.py)
- [modelscope/trainers/nlp/gpt3_trainer.py](modelscope/trainers/nlp/gpt3_trainer.py)
- [modelscope/utils/megatron_utils.py](modelscope/utils/megatron_utils.py)
- [modelscope/utils/nlp/distributed.py](modelscope/utils/nlp/distributed.py)
- [modelscope/utils/nlp/load_checkpoint.py](modelscope/utils/nlp/load_checkpoint.py)
- [modelscope/utils/streaming_output.py](modelscope/utils/streaming_output.py)
- [tests/pipelines/test_gpt3_text_generation.py](tests/pipelines/test_gpt3_text_generation.py)
- [tests/pipelines/test_text_generation.py](tests/pipelines/test_text_generation.py)
- [tests/tools/__init__.py](tests/tools/__init__.py)
- [tests/tools/test_to_ollama.py](tests/tools/test_to_ollama.py)
- [tests/trainers/test_finetune_gpt3.py](tests/trainers/test_finetune_gpt3.py)
- [tests/utils/test_megatron.py](tests/utils/test_megatron.py)
- [tools/convert_megatron_ckpt.py](tools/convert_megatron_ckpt.py)
- [tools/convert_megatron_ckpt.sh](tools/convert_megatron_ckpt.sh)

</details>



The Large Language Model Pipeline in ModelScope provides specialized support for text generation and chat tasks using various LLM architectures. Built on the foundation of the general pipeline system, it offers streaming output, template-based model adaptation, and integration with acceleration frameworks like Swift and vLLM. For information about general pipelines, see [Pipeline System](#2.2).

## Architecture Overview

The LLM pipeline system is composed of text generation pipelines with streaming capabilities, a template system for model adaptation, and framework integration for acceleration.

```mermaid
graph TD
    subgraph "Text Generation Pipeline System"
        USER["User Input"] --> PIPELINE["pipeline(task=Tasks.text_generation)"]
        
        subgraph "Core Pipeline Flow"
            PIPELINE --> PREPROCESS["TextGenerationTransformersPreprocessor"]
            PREPROCESS --> MODEL["Model (GPT3ForTextGeneration, etc.)"]
            MODEL --> GENERATE["model.generate() / stream_generate()"]
            GENERATE --> POSTPROCESS["postprocess()"]
        end
        
        subgraph "Streaming Support"
            STREAM_MIXIN["StreamingOutputMixin"]
            PIPELINE_STREAM["PipelineStreamingOutputMixin"]
            STREAM_MIXIN --> GENERATE
            PIPELINE_STREAM --> PIPELINE
        end
        
        subgraph "Template System"
            LOADER["TemplateLoader"]
            TEMPLATES["Model Templates"]
            LOADER --> TEMPLATES
            TEMPLATES --> PREPROCESS
        end
        
        subgraph "Framework Integration"
            EXTERNAL["external_engine_for_llm"]
            SWIFT["Swift Framework"]
            VLLM["vLLM Framework"]
            EXTERNAL --> SWIFT
            EXTERNAL --> VLLM
        end
        
        POSTPROCESS --> OUTPUT["Formatted Output"]
    end
```

Sources:
- [tests/pipelines/test_text_generation.py:58-73]()
- [modelscope/utils/streaming_output.py:26-35]()
- [modelscope/preprocessors/templates/loader.py:1-41]()
- [modelscope/models/nlp/gpt3/text_generation.py:19-20]()

## Key Components

### Text Generation Pipeline

The text generation pipeline is created using the general `pipeline` function with `Tasks.text_generation`:

```mermaid
classDiagram
    class Pipeline {
        +__init__(model, preprocessor, ...)
        +preprocess(inputs)
        +forward(inputs)
        +postprocess(outputs)
        +__call__(inputs)
    }
    
    class StreamingOutputMixin {
        +stream_generate(*args, **kwargs)
    }
    
    class PipelineStreamingOutputMixin {
        +stream_generate(input, *args, **kwargs)
        +_stream_single(model_input, ...)
        +_stream_batch(model_input_list, ...)
    }
    
    class TextGenerationPipeline {
        +__call__(inputs)
        +postprocess(inputs)
    }
    
    class GPT3ForTextGeneration {
        +forward(input)
        +generate(inputs, **kwargs)
        +stream_generate(inputs, **kwargs)
    }
    
    Pipeline <|-- TextGenerationPipeline
    StreamingOutputMixin <|-- GPT3ForTextGeneration
    PipelineStreamingOutputMixin <|-- TextGenerationPipeline
```

Sources:
- [tests/pipelines/test_text_generation.py:58-62]()
- [modelscope/utils/streaming_output.py:26-35]()
- [modelscope/utils/streaming_output.py:37-80]()
- [modelscope/models/nlp/gpt3/text_generation.py:19-20]()

### Template System

The `TemplateLoader` provides model-specific template management for different LLM architectures:

```mermaid
graph TD
    subgraph "Template System Architecture"
        LOADER["TemplateLoader"]
        MODEL_ID["Model ID"] --> LOADER
        
        subgraph "Template Resolution"
            LOADER --> LOAD_BY_ID["load_by_model_id()"]
            LOAD_BY_ID --> TEMPLATE_INFO["TemplateInfo"]
            TEMPLATE_INFO --> TEMPLATE_TYPE["template"]
            TEMPLATE_INFO --> REGEX["template_regex"]
            TEMPLATE_INFO --> MODELFILE["modelfile_prefix"]
        end
        
        subgraph "Model Family Support"
            FAMILIES["Model Families"]
            FAMILIES --> LLAMA["llama, llama3, llama4"]
            FAMILIES --> QWEN["qwen, qwen2.5, qwen3"]
            FAMILIES --> CHATGLM["chatglm2, chatglm3, chatglm4"]
            FAMILIES --> DEEPSEEK["deepseek, deepseek2, deepseek2_5"]
            FAMILIES --> BAICHUAN["baichuan"]
            FAMILIES --> YI["yi, yi_coder"]
        end
        
        LOADER --> TO_OLLAMA["to_ollama()"]
        TO_OLLAMA --> OLLAMA_FORMAT["Ollama Model Format"]
    end
```

Sources:
- [modelscope/preprocessors/templates/loader.py:15-21]()
- [modelscope/preprocessors/templates/loader.py:54-209]()
- [tests/tools/test_to_ollama.py:20-88]()

## Model Support

The template system supports numerous LLM architectures through pattern matching and template registration:

| Model Family | Template Types | Example Models |
|--------------|----------------|----------------|
| LLaMA        | llama, llama3, llama4 | Meta-Llama-3-8B-Instruct, CodeLLaMA, TinyLlama |
| Qwen         | qwen, qwen2.5, qwen3 | Qwen2.5-3B-Instruct, Qwen-VL, CodeQwen1.5 |
| ChatGLM      | chatglm2, chatglm3, chatglm4 | ChatGLM2, ChatGLM3, GLM-4 |
| DeepSeek     | deepseek, deepseek2, deepseek2_5, deepseek_coder | DeepSeek-V2-Lite, DeepSeek-Coder |
| Baichuan     | baichuan | Baichuan, Baichuan2 |
| Yi           | yi_coder, chatml | Yi-1.5-9B-Chat, Yi-Coder-9B-Chat |
| Gemma        | gemma | Gemma-2-27b-it, CodeGemma |
| Mistral      | mistral, mistral_nemo | Mistral-7B-Instruct, Mistral-Nemo |
| Phi          | phi3 | Phi-3-128k-instruct |

Sources:
- [modelscope/preprocessors/templates/loader.py:56-290]()
- [tests/tools/test_to_ollama.py:22-88]()
- [tests/tools/test_to_ollama.py:124-425]()

## Using the LLM Pipeline

### Basic Text Generation

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create text generation pipeline
pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_palm2.0_text-generation_chinese-base',
    external_engine_for_llm=False
)

# Simple text generation
input_text = '本文总结了十个可穿戴产品的设计原则'
result = pipe(input_text)
print(result)

# With generation parameters
result = pipe(input_text, top_p=0.9, temperature=0.9, max_length=64)
print(result)
```

Sources:
- [tests/pipelines/test_text_generation.py:65-73]()
- [tests/pipelines/test_text_generation.py:97-105]()

### Streaming Generation

The pipeline supports streaming generation through the `StreamingOutputMixin`:

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create pipeline with streaming support
pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_gpt3_text-generation_chinese-base',
    external_engine_for_llm=False
)

input_text = '《故乡》。深蓝的天空中挂着一轮金黄的圆月，下面是海边的沙地，'

# Stream the output as it's generated
for output in pipe.stream_generate(input_text, max_length=64):
    print(output, end='\r')
print()
```

Sources:
- [tests/pipelines/test_text_generation.py:75-89]()
- [tests/pipelines/test_text_generation.py:154-158]()
- [modelscope/utils/streaming_output.py:37-80]()

## Text Preprocessing

The pipeline uses `TextGenerationTransformersPreprocessor` for input preprocessing and template matching:

```mermaid
flowchart TD
    subgraph "Text Preprocessing Flow"
        INPUT["Input Text"] --> PREPROCESSOR["TextGenerationTransformersPreprocessor"]
        
        subgraph "Tokenization Process"
            PREPROCESSOR --> TOKENIZER["NLPTokenizer / NLPTokenizerForRoberta"]
            TOKENIZER --> ENCODE["tokenizer.encode()"]
            ENCODE --> TOKENS["Token IDs"]
        end
        
        subgraph "Template System"
            MODEL_DIR["Model Directory"] --> TEMPLATE_LOAD["TemplateLoader.load_by_model_id()"]
            TEMPLATE_LOAD --> TEMPLATE_INFO["TemplateInfo"]
            TEMPLATE_INFO --> TEMPLATE_TYPE["template_type"]
            TEMPLATE_TYPE --> PREPROCESSING["Preprocessing params"]
        end
        
        subgraph "Configuration"
            PARAMS["Preprocessing Parameters"]
            PARAMS --> MAX_LENGTH["max_length"]
            PARAMS --> TRUNCATION["truncation"]
            PARAMS --> PADDING["padding"]
            PARAMS --> RETURN_TENSORS["return_tensors"]
        end
        
        TOKENS --> OUTPUT["Preprocessed Input"]
        PREPROCESSING --> OUTPUT
    end
```

Sources:
- [modelscope/preprocessors/nlp/text_generation_preprocessor.py:102-151]()
- [modelscope/preprocessors/nlp/text_generation_preprocessor.py:163-193]()
- [modelscope/preprocessors/templates/loader.py:15-21]()

### Custom Template Registration

The template system supports custom template registration for new model types:

```python
from modelscope.preprocessors.templates.loader import TemplateInfo, template_info

# Add a custom template info
custom_template = TemplateInfo(
    template='my_custom_template',
    template_regex=r'.*my-model.*',
    modelfile_prefix='https://example.com/my-model-template'
)

# Insert into template_info list for automatic matching
template_info.insert(0, custom_template)

# Use TemplateLoader to load templates
from modelscope.preprocessors.templates.loader import TemplateLoader

template = TemplateLoader.load_by_model_id('my-custom/model-name')
if template:
    print(f"Template type: {template.template_type}")
```

Sources:
- [modelscope/preprocessors/templates/loader.py:15-21]()
- [modelscope/preprocessors/templates/loader.py:54-209]()
- [tests/tools/test_to_ollama.py:21-88]()

## Framework Integration

The pipeline system supports external engines for LLM acceleration through the `external_engine_for_llm` parameter:

### External Engine Control

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Use default PyTorch implementation
pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_gpt3_text-generation_chinese-base',
    external_engine_for_llm=False  # Use PyTorch directly
)

# Enable external engine (Swift/vLLM when available)
pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_gpt3_text-generation_chinese-base',
    external_engine_for_llm=True  # Use acceleration frameworks
)
```

### Distributed GPT3 Pipeline

For large-scale models, the system supports distributed inference:

```python
from modelscope.pipelines.nlp.distributed_gpt3_pipeline import DistributedGPT3Pipeline
from modelscope.models.nlp import DistributedGPT3

# Create distributed model and pipeline
model = DistributedGPT3(model_dir, rank=0)
pipe = DistributedGPT3Pipeline(model, preprocessor=None)

# Use with streaming support
for output in pipe.stream_generate(input_text, max_length=64):
    print(output, end='\r')
```

Sources:
- [tests/pipelines/test_text_generation.py:70]()
- [tests/pipelines/test_text_generation.py:295]()
- [modelscope/pipelines/nlp/distributed_gpt3_pipeline.py:17-21]()
- [modelscope/pipelines/nlp/distributed_gpt3_pipeline.py:73-92]()

## Advanced Features

### Batch Processing

The pipeline supports batch processing for improved throughput:

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_palm2.0_text-generation_chinese-base',
    external_engine_for_llm=False
)

# Batch processing
inputs = [
    '本文总结了十个可穿戴产品的设计原则',
    '深蓝的天空中挂着一轮金黄的圆月',
    '今日天气类型=浮尘&空气质量等级=重度污染'
]

result = pipe(inputs, batch_size=2)
print(result)
```

### Model-Specific Preprocessing

Different preprocessor types are available for specific model architectures:

```python
from modelscope.preprocessors import TextGenerationJiebaPreprocessor
from modelscope.preprocessors.nlp.text_generation_preprocessor import TextGenerationSentencePiecePreprocessor

# Jieba tokenizer for Chinese models
jieba_preprocessor = TextGenerationJiebaPreprocessor(
    model_dir='path/to/model',
    sequence_length=512
)

# SentencePiece tokenizer
sp_preprocessor = TextGenerationSentencePiecePreprocessor(
    model_dir='path/to/model',
    src_txt='sentence'
)
```

Sources:
- [tests/pipelines/test_text_generation.py:108-123]()
- [modelscope/preprocessors/nlp/text_generation_preprocessor.py:204-233]()
- [modelscope/preprocessors/nlp/text_generation_preprocessor.py:292-347]()

## Usage Examples

### GPT3 Text Generation

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# GPT3 Chinese text generation
pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_gpt3_text-generation_chinese-base',
    external_engine_for_llm=False
)

input_text = '《故乡》。深蓝的天空中挂着一轮金黄的圆月，下面是海边的沙地，'
result = pipe(input_text, top_p=0.9, temperature=0.9, max_length=64)
print(result)
```

### PALM Model with Streaming

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# PALM model with streaming generation
pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_palm2.0_text-generation_chinese-base',
    external_engine_for_llm=False
)

input_text = '本文总结了十个可穿戴产品的设计原则'

# Stream generation
for output in pipe.stream_generate(input_text, max_length=64):
    print(output, end='\r')
print()
```

### Poetry Generation with GPT3

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Poetry generation model
pipe = pipeline(
    task=Tasks.text_generation,
    model='damo/nlp_gpt3_poetry-generation_chinese-large',
    external_engine_for_llm=False
)

poetry_input = '天生我材必有用，'
result = pipe(poetry_input)
print(result)
```

Sources:
- [tests/pipelines/test_text_generation.py:131-144]()
- [tests/pipelines/test_text_generation.py:92-94]()
- [tests/pipelines/test_text_generation.py:235-237]()

## Conclusion

The LLM Pipeline in ModelScope provides a flexible and powerful interface for working with different Large Language Models. Its adapter-based design allows for seamless support of various model architectures, while offering advanced features like streaming generation and acceleration framework integration. The pipeline abstracts away the complexities of different model formats, tokenizers, and preprocessing steps, providing a unified API for model inference.

---

# Page: Other NLP Tasks

# Other NLP Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/fileio/__init__.py](modelscope/fileio/__init__.py)
- [modelscope/fileio/file.py](modelscope/fileio/file.py)
- [modelscope/hub/deploy.py](modelscope/hub/deploy.py)
- [modelscope/metrics/loss_metric.py](modelscope/metrics/loss_metric.py)
- [modelscope/metrics/prediction_saving_wrapper.py](modelscope/metrics/prediction_saving_wrapper.py)
- [modelscope/models/nlp/heads/token_classification_head.py](modelscope/models/nlp/heads/token_classification_head.py)
- [modelscope/models/nlp/task_models/__init__.py](modelscope/models/nlp/task_models/__init__.py)
- [modelscope/models/nlp/task_models/token_classification.py](modelscope/models/nlp/task_models/token_classification.py)
- [modelscope/pipelines/nlp/table_question_answering_pipeline.py](modelscope/pipelines/nlp/table_question_answering_pipeline.py)
- [modelscope/pipelines/nlp/token_classification_pipeline.py](modelscope/pipelines/nlp/token_classification_pipeline.py)
- [modelscope/preprocessors/nlp/space_T_cn/fields/struct.py](modelscope/preprocessors/nlp/space_T_cn/fields/struct.py)
- [modelscope/preprocessors/nlp/text_classification_preprocessor.py](modelscope/preprocessors/nlp/text_classification_preprocessor.py)
- [modelscope/preprocessors/nlp/token_classification_preprocessor.py](modelscope/preprocessors/nlp/token_classification_preprocessor.py)
- [modelscope/trainers/nlp/space/dialog_intent_trainer.py](modelscope/trainers/nlp/space/dialog_intent_trainer.py)
- [modelscope/utils/ast_utils.py](modelscope/utils/ast_utils.py)
- [modelscope/utils/plugins.py](modelscope/utils/plugins.py)
- [tests/models/test_model_base.py](tests/models/test_model_base.py)
- [tests/pipelines/plugin_remote_pipelines/__init__.py](tests/pipelines/plugin_remote_pipelines/__init__.py)
- [tests/pipelines/plugin_remote_pipelines/configuration.json](tests/pipelines/plugin_remote_pipelines/configuration.json)
- [tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py](tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py)
- [tests/pipelines/plugin_remote_pipelines/test_plugin_model.py](tests/pipelines/plugin_remote_pipelines/test_plugin_model.py)
- [tests/pipelines/test_multilingual_named_entity_recognition.py](tests/pipelines/test_multilingual_named_entity_recognition.py)
- [tests/pipelines/test_multilingual_word_segmentation.py](tests/pipelines/test_multilingual_word_segmentation.py)
- [tests/pipelines/test_named_entity_recognition.py](tests/pipelines/test_named_entity_recognition.py)
- [tests/pipelines/test_part_of_speech.py](tests/pipelines/test_part_of_speech.py)
- [tests/pipelines/test_table_question_answering.py](tests/pipelines/test_table_question_answering.py)
- [tests/trainers/test_finetune_token_classification.py](tests/trainers/test_finetune_token_classification.py)
- [tests/utils/test_ast.py](tests/utils/test_ast.py)
- [tests/utils/test_plugin.py](tests/utils/test_plugin.py)

</details>



This page covers ModelScope's support for specialized NLP tasks beyond text generation and large language models. These include token-level classification tasks (Named Entity Recognition, Part-of-Speech tagging, Word Segmentation) and structured data understanding (Table Question Answering). For text generation capabilities, see [Text Generation and LLM Support](#7.1). For LLM-specific pipelines, see [Large Language Model Pipeline](#7.2).

## Token Classification Framework

ModelScope provides a unified framework for token-level classification tasks through the `TokenClassificationPipeline`. This pipeline handles sequence labeling tasks where each token in the input receives a classification label.

```mermaid
graph TD
    Input["Input Text"] --> Preprocessor["TokenClassificationTransformersPreprocessor"]
    Preprocessor --> Model["ModelForTokenClassification / ModelForTokenClassificationWithCRF"]
    Model --> Pipeline["TokenClassificationPipeline"]
    Pipeline --> Output["Labeled Chunks"]
    
    subgraph "Task Registration"
        Tasks.token_classification --> Pipeline
        Tasks.named_entity_recognition --> Pipeline
        Tasks.part_of_speech --> Pipeline
        Tasks.word_segmentation --> Pipeline
    end
    
    subgraph "Model Types"
        TCRF["ModelForTokenClassificationWithCRF"]
        TC["ModelForTokenClassification"]
        LSTM["LSTMForTokenClassificationWithCRF"]
    end
```

**Token Classification Pipeline Architecture**

The framework supports multiple model architectures and preprocessing approaches:

| Component | Class | Purpose |
|-----------|-------|---------|
| Pipeline | `TokenClassificationPipeline` | Unified interface for token classification |
| Preprocessor | `TokenClassificationTransformersPreprocessor` | Tokenization and encoding |
| Models | `ModelForTokenClassification`, `ModelForTokenClassificationWithCRF` | Base and CRF-enhanced models |
| Head | `TokenClassificationHead` | Classification layer |

Sources: [modelscope/pipelines/nlp/token_classification_pipeline.py:22-32](), [modelscope/models/nlp/task_models/token_classification.py:17-29](), [modelscope/preprocessors/nlp/token_classification_preprocessor.py:191-197]()

## Named Entity Recognition

Named Entity Recognition (NER) identifies and classifies named entities in text such as persons, organizations, and locations. ModelScope supports both transformer-based and LSTM-CRF models across multiple languages and domains.

```mermaid
graph LR
    Text["Input: '新华社北京二月十一日电'"] --> NERPipeline["NamedEntityRecognitionPipeline"]
    NERPipeline --> Chunks["Output: [{'type': 'ORG', 'span': '新华社', 'start': 0, 'end': 3}]"]
    
    subgraph "Model Support"
        RANER["RANER Models (Transformer)"]
        LSTM["LSTM-CRF Models"]
        TCRF["Transformer-CRF Models"]
    end
    
    subgraph "Domain Variants"
        News["News Domain"]
        Finance["Finance Domain"] 
        Medical["Medical Domain"]
        Ecommerce["E-commerce Domain"]
    end
```

**NER Pipeline Flow**

The NER pipeline processes text through tokenization, model inference, and chunk extraction:

1. **Tokenization**: Text is tokenized using transformer-compatible tokenizers
2. **Label Prediction**: Models predict BIO/BIOES tags for each token
3. **Chunk Extraction**: Consecutive entity tokens are grouped into spans
4. **Post-processing**: Entity types and boundaries are extracted

Key implementation features:
- Support for long sequences via automatic splitting with `split_max_length`
- Batch processing capabilities
- Multilingual model support
- Domain-specific fine-tuned models

Sources: [tests/pipelines/test_named_entity_recognition.py:48-257](), [modelscope/pipelines/nlp/token_classification_pipeline.py:147-193]()

## Part-of-Speech Tagging

Part-of-Speech (POS) tagging assigns grammatical categories to each word in a sentence. ModelScope provides POS taggers for multiple languages using both StructBERT and LSTM-CRF architectures.

```mermaid
flowchart TD
    Input["'今天天气不错，适合出去游玩'"] --> POSPipeline["TokenClassificationPipeline<br/>(Tasks.part_of_speech)"]
    POSPipeline --> TokenHead["TokenClassificationHead"]
    TokenHead --> Labels["POS Labels: [N, N, A, P, V, V, V]"]
    
    subgraph "Model Options"
        StructBERT["damo/nlp_structbert_part-of-speech_chinese-lite"]
        LSTMCRF["damo/nlp_lstmcrf_part-of-speech_chinese-news"]
    end
```

**POS Tagging Models**

The framework includes specialized models for different text domains:

- **StructBERT Models**: Fast inference with good accuracy for general text
- **LSTM-CRF Models**: Enhanced sequence modeling for news and formal text
- **Domain Adaptation**: Models fine-tuned for news, social media, and literature

Sources: [tests/pipelines/test_part_of_speech.py:18-21](), [modelscope/models/nlp/task_models/token_classification.py:17-21]()

## Word Segmentation

Word segmentation identifies word boundaries in languages without explicit word separators, particularly important for Chinese and Thai text processing.

```mermaid
graph TD
    RawText["连续文本无分隔符"] --> WSPipeline["WordSegmentationPipeline"]
    WSPipeline --> Segmented["分词 结果 输出"]
    
    subgraph "Preprocessing"
        BlankSet["WordSegmentationBlankSetToLabelPreprocessor"]
        Thai["WordSegmentationPreprocessorThai"] 
        Vietnamese["NERPreprocessorViet"]
    end
    
    subgraph "Label Scheme"
        BIES["B-CWS: Begin<br/>I-CWS: Inside<br/>E-CWS: End<br/>S-CWS: Single"]
    end
```

**Word Segmentation Architecture**

The segmentation process uses BIO-style labeling:
- `B-CWS`: Beginning of a word
- `I-CWS`: Inside a word  
- `E-CWS`: End of a word
- `S-CWS`: Single character word

Language-specific implementations handle different scripts and tokenization requirements:

| Language | Preprocessor | Model Architecture |
|----------|-------------|-------------------|
| Chinese | `TokenClassificationTransformersPreprocessor` | StructBERT + CRF |
| Thai | `WordSegmentationPreprocessorThai` | XLM-R + CRF |
| Vietnamese | `NERPreprocessorViet` | XLM-R + CRF |

Sources: [tests/pipelines/test_multilingual_word_segmentation.py:19-22](), [modelscope/preprocessors/nlp/token_classification_preprocessor.py:22-56]()

## Table Question Answering

Table Question Answering converts natural language questions into SQL queries for structured data retrieval. The `TableQuestionAnsweringPipeline` supports both single-turn and multi-turn conversational interactions.

```mermaid
graph TB
    Question["Natural Language Question<br/>'有哪些风险类型？'"] --> TQAPipeline["TableQuestionAnsweringPipeline"]
    
    subgraph "Core Components"
        TQAModel["TableQuestionAnswering Model"]
        Database["Database (table.json + synonym.txt)"]
        Preprocessor["TableQuestionAnsweringPreprocessor"]
    end
    
    TQAPipeline --> SQLGeneration["SQL Generation"]
    SQLGeneration --> PostProcess["post_process_multi_turn()"]
    PostProcess --> SQLString["SQL String: 'SELECT 风险类型 FROM fund'"]
    PostProcess --> QueryResult["Query Results"]
    
    subgraph "Multi-turn Support"
        HistorySQL["history_sql"]
        ActionOps["action_ops: [add_cond, change_cond, del_focus, ...]"]
    end
    
    HistorySQL --> PostProcess
    ActionOps --> PostProcess
```

**Table QA Pipeline Components**

The Table QA system integrates several specialized components:

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `TableQuestionAnsweringPipeline` | [modelscope/pipelines/nlp/table_question_answering_pipeline.py:30]() | Main pipeline orchestration |
| `Database` | [modelscope/preprocessors/nlp/space_T_cn/fields/database.py]() | Table storage and schema management |
| `SQLQuery` | [modelscope/preprocessors/nlp/space_T_cn/fields/struct.py:19-25]() | SQL query representation |
| `Constant` | [modelscope/preprocessors/nlp/space_T_cn/fields/struct.py:143-204]() | Operation definitions and constraints |

**Multi-turn Conversation Flow**

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as TableQuestionAnsweringPipeline
    participant Model as TableQuestionAnswering
    participant DB as Database
    
    User->>Pipeline: "有哪些风险类型？"
    Pipeline->>Model: process(question, history_sql=None)
    Model->>Pipeline: {action: 'firstTurn', sql: {...}}
    Pipeline->>Pipeline: post_process_multi_turn()
    Pipeline->>DB: execute SQL query
    DB->>Pipeline: query results
    Pipeline->>User: SQL + results + history
    
    User->>Pipeline: "风险类型有多少种？" 
    Pipeline->>Model: process(question, history_sql=previous)
    Model->>Pipeline: {action: 'change_agg_only', sql: {...}}
    Pipeline->>Pipeline: post_process_multi_turn(history, result)
    Pipeline->>User: Updated SQL + results
```

**Table QA Multi-turn Actions**

The system supports sophisticated conversation management through action-based SQL modification:

- `firstTurn`: Initial query generation
- `change_focus_total`: Modify SELECT columns
- `change_agg_only`: Change aggregation functions
- `add_cond`/`del_cond`: Modify WHERE conditions
- `switch_table`: Change target table
- `restart`: Start new conversation

Sources: [modelscope/pipelines/nlp/table_question_answering_pipeline.py:98-246](), [tests/pipelines/test_table_question_answering.py:21-106](), [modelscope/preprocessors/nlp/space_T_cn/fields/struct.py:143-204]()

## Multilingual Support

ModelScope's NLP pipelines provide extensive multilingual capabilities through XLM-R and language-specific model variants.

```mermaid
graph TD
    subgraph "Language Support Matrix"
        Chinese["Chinese<br/>zh: 新华社北京"]
        English["English<br/>en: Italy recalled"]
        Thai["Thai<br/>th: เครื่องชั่งดิจิตอล"]
        Vietnamese["Vietnamese<br/>vi: Nón vành dễ thương"]
        Multilingual["Multilingual<br/>multi: Generic models"]
    end
    
    subgraph "Model Architecture"
        XLMR["XLM-RoBERTa Base Models"]
        RANER["RANER (Multilingual NER)"]
        DomainSpecific["Domain-Specific Fine-tuning"]
    end
    
    Chinese --> XLMR
    English --> RANER
    Thai --> XLMR
    Vietnamese --> XLMR
    Multilingual --> RANER
    
    XLMR --> DomainSpecific
    RANER --> DomainSpecific
```

**Multilingual Model Coverage**

ModelScope supports over 15 languages with specialized models:

| Language Family | Languages | Model Examples |
|----------------|-----------|----------------|
| East Asian | Chinese, Korean, Japanese | `damo/nlp_raner_named-entity-recognition_chinese-large-generic` |
| European | English, German, French, Spanish, Dutch | `damo/nlp_raner_named-entity-recognition_english-large-generic` |
| South Asian | Hindi, Bengali | `damo/nlp_raner_named-entity-recognition_hindi-large-generic` |
| Southeast Asian | Thai, Vietnamese | `damo/nlp_xlmr_named-entity-recognition_thai-ecommerce-title` |
| Cross-lingual | Multilingual generic | `damo/nlp_raner_named-entity-recognition_multilingual-large-generic` |

**Language-Specific Preprocessing**

Different languages require specialized tokenization and preprocessing:

- **Chinese**: Character-level tokenization with word boundary detection
- **Thai**: No word boundaries, requires specialized segmentation  
- **Vietnamese**: Diacritic handling and tone-aware processing
- **Arabic/RTL**: Right-to-left text direction support

Sources: [tests/pipelines/test_named_entity_recognition.py:17-46](), [tests/pipelines/test_multilingual_named_entity_recognition.py:20-28](), [tests/pipelines/test_multilingual_word_segmentation.py:19-22]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/models/audio/sv/DTDNN.py](modelscope/models/audio/sv/DTDNN.py)
- [modelscope/models/audio/sv/DTDNN_layers.py](modelscope/models/audio/sv/DTDNN_layers.py)
- [modelscope/models/audio/sv/ERes2Net.py](modelscope/models/audio/sv/ERes2Net.py)
- [modelscope/models/audio/sv/ERes2NetV2.py](modelscope/models/audio/sv/ERes2NetV2.py)
- [modelscope/models/audio/sv/ERes2Net_aug.py](modelscope/models/audio/sv/ERes2Net_aug.py)
- [modelscope/models/audio/sv/Res2Net.py](modelscope/models/audio/sv/Res2Net.py)
- [modelscope/models/audio/sv/ResNet.py](modelscope/models/audio/sv/ResNet.py)
- [modelscope/models/audio/sv/cluster_backend.py](modelscope/models/audio/sv/cluster_backend.py)
- [modelscope/models/audio/sv/ecapa_tdnn.py](modelscope/models/audio/sv/ecapa_tdnn.py)
- [modelscope/models/audio/sv/lanuage_recognition_eres2net.py](modelscope/models/audio/sv/lanuage_recognition_eres2net.py)
- [modelscope/models/audio/sv/lanuage_recognition_model.py](modelscope/models/audio/sv/lanuage_recognition_model.py)
- [modelscope/models/audio/sv/speaker_change_locator.py](modelscope/models/audio/sv/speaker_change_locator.py)
- [modelscope/models/audio/sv/speaker_change_locator_xvector.py](modelscope/models/audio/sv/speaker_change_locator_xvector.py)
- [modelscope/pipelines/audio/language_recognition_eres2net_pipeline.py](modelscope/pipelines/audio/language_recognition_eres2net_pipeline.py)
- [modelscope/pipelines/audio/language_recognition_pipeline.py](modelscope/pipelines/audio/language_recognition_pipeline.py)
- [modelscope/pipelines/audio/segmentation_clustering_pipeline.py](modelscope/pipelines/audio/segmentation_clustering_pipeline.py)
- [modelscope/pipelines/audio/speaker_change_locating_pipeline.py](modelscope/pipelines/audio/speaker_change_locating_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py](modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_eres2netv2_pipeline.py](modelscope/pipelines/audio/speaker_verification_eres2netv2_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_light_pipeline.py](modelscope/pipelines/audio/speaker_verification_light_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py](modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_resnet_pipeline.py](modelscope/pipelines/audio/speaker_verification_resnet_pipeline.py)
- [modelscope/pipelines/audio/speech_separation_pipeline.py](modelscope/pipelines/audio/speech_separation_pipeline.py)
- [modelscope/preprocessors/asr.py](modelscope/preprocessors/asr.py)
- [modelscope/utils/audio/audio_utils.py](modelscope/utils/audio/audio_utils.py)
- [modelscope/utils/pipeline_schema.json](modelscope/utils/pipeline_schema.json)
- [requirements/audio.txt](requirements/audio.txt)
- [requirements/audio/audio_asr.txt](requirements/audio/audio_asr.txt)
- [tests/pipelines/test_automatic_speech_recognition.py](tests/pipelines/test_automatic_speech_recognition.py)
- [tests/pipelines/test_face_recognition_onnx_transface.py](tests/pipelines/test_face_recognition_onnx_transface.py)
- [tests/pipelines/test_speaker_verification.py](tests/pipelines/test_speaker_verification.py)

</details>



This page documents ModelScope's audio processing capabilities, covering speech recognition, speaker verification, language recognition, speaker diarization, and speech separation tasks. Audio processing in ModelScope follows the unified pipeline architecture, providing consistent interfaces for diverse audio AI tasks.

For text-to-speech and audio generation tasks, see [Multi-Modal Tasks](#9). For audio feature extraction in multi-modal contexts, see [Multi-Modal Model Architectures](#9.2).

## Audio Task Overview

ModelScope supports multiple audio processing tasks through specialized pipelines and models. The audio domain integrates with the broader pipeline system while providing audio-specific preprocessing and model architectures.

```mermaid
graph TB
    subgraph "Audio Tasks"
        ASR["auto_speech_recognition"]
        SV["speaker_verification"] 
        LRE["speech_language_recognition"]
        SD["speaker_diarization"]
        SS["speech_separation"]
        ANS["acoustic_noise_suppression"]
        AEC["acoustic_echo_cancellation"]
        AQ["audio_quantization"]
    end
    
    subgraph "Pipeline Registration"
        PIPELINES["PIPELINES Registry"]
        TasksEnum["Tasks Enumeration"]
    end
    
    subgraph "Audio Utilities"
        AudioUtils["audio_utils.py"]
        ASRPreproc["asr.py preprocessor"]
        WavToScp["WavToScp"]
    end
    
    subgraph "Model Architectures"
        FunASR["FunASR Integration"]
        ERes2Net["ERes2Net Models"]
        CAMPPlus["CAMPPlus Models"] 
        ECAPATDNN["ECAPA-TDNN Models"]
        ClusterBackend["ClusterBackend"]
    end
    
    ASR --> PIPELINES
    SV --> PIPELINES  
    LRE --> PIPELINES
    SD --> PIPELINES
    SS --> PIPELINES
    
    PIPELINES --> AudioUtils
    AudioUtils --> WavToScp
    AudioUtils --> ASRPreproc
    
    PIPELINES --> FunASR
    PIPELINES --> ERes2Net
    PIPELINES --> CAMPPlus
    PIPELINES --> ECAPATDNN
    PIPELINES --> ClusterBackend
```

**Sources:** [modelscope/utils/constant.py:Tasks](), [modelscope/pipelines/builder.py:PIPELINES](), [modelscope/utils/audio/audio_utils.py:1-354]()

## Core Audio Utilities

The audio utilities provide fundamental functions for audio data handling, format conversion, and preprocessing operations across all audio tasks.

### Audio Format Support and Conversion

ModelScope supports multiple audio formats and provides utilities for seamless format conversion and data extraction.

```mermaid
graph LR
    subgraph "Supported Formats"
        FLAC[".flac"]
        MP3[".mp3"] 
        OGG[".ogg"]
        OPUS[".opus"]
        WAV[".wav"]
        PCM[".pcm"]
    end
    
    subgraph "Format Utilities"
        extract_pcm_from_wav["extract_pcm_from_wav()"]
        ndarray_pcm_to_wav["ndarray_pcm_to_wav()"]
        load_bytes_from_url["load_bytes_from_url()"]
    end
    
    subgraph "Data Generation"
        generate_scp_from_url["generate_scp_from_url()"]
        generate_sv_scp_from_url["generate_sv_scp_from_url()"]
        generate_sd_scp_from_url["generate_sd_scp_from_url()"]
    end
    
    FLAC --> extract_pcm_from_wav
    MP3 --> extract_pcm_from_wav
    WAV --> extract_pcm_from_wav
    
    extract_pcm_from_wav --> generate_scp_from_url
    load_bytes_from_url --> generate_scp_from_url
    
    generate_scp_from_url --> generate_sv_scp_from_url
    generate_scp_from_url --> generate_sd_scp_from_url
```

**Sources:** [modelscope/utils/audio/audio_utils.py:20-21](), [modelscope/utils/audio/audio_utils.py:90-122](), [modelscope/utils/audio/audio_utils.py:150-195](), [modelscope/utils/audio/audio_utils.py:211-302]()

### Audio Preprocessing Pipeline

The `WavToScp` preprocessor provides a unified interface for converting various audio inputs into the format expected by ModelScope audio models.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `WavToScp` | Audio format preprocessing | `__call__()`, `forward()`, `config_checking()` |
| `TtsTrainType` | TTS training type constants | `TRAIN_TYPE_SAMBERT`, `TRAIN_TYPE_BERT`, `TRAIN_TYPE_VOC` |
| `TtsCustomParams` | TTS parameter definitions | `VOICE_NAME`, `AM_CKPT`, `VOC_CKPT` |

**Sources:** [modelscope/preprocessors/asr.py:15-17](), [modelscope/utils/audio/audio_utils.py:23-39]()

## Speaker Verification System

Speaker verification determines whether two audio samples belong to the same speaker. ModelScope provides multiple speaker verification architectures through a unified pipeline interface.

### Speaker Verification Pipeline Architecture

```mermaid
graph TB
    subgraph "Pipeline Interface"
        SpeakerVerificationPipeline["SpeakerVerificationPipeline"]
        Res2Net_Pipeline["Res2Net_Pipeline"]
        ERes2Net_Pipeline["ERes2Net_Pipeline"] 
        ERes2NetV2_Pipeline["ERes2NetV2_Pipeline"]
        ResNet_Pipeline["ResNet_Pipeline"]
    end
    
    subgraph "Model Architectures"
        ERes2Net["SpeakerVerificationERes2Net"]
        ERes2NetV2["SpeakerVerificationERes2NetV2"]
        CAMPPlus["SpeakerVerificationCAMPPlus"]
        Res2Net["Res2Net Model"]
        ResNet["ResNet Model"]
        ECAPATDNN["ECAPA-TDNN Model"]
    end
    
    subgraph "Processing Steps"
        preprocess["preprocess()"]
        forward["forward()"]
        postprocess["postprocess()"]
        compute_cos_similarity["compute_cos_similarity()"]
    end
    
    SpeakerVerificationPipeline --> preprocess
    Res2Net_Pipeline --> preprocess
    ERes2Net_Pipeline --> preprocess
    
    preprocess --> forward
    forward --> postprocess
    postprocess --> compute_cos_similarity
    
    forward --> ERes2Net
    forward --> CAMPPlus
    forward --> Res2Net
    forward --> ECAPATDNN
```

**Sources:** [modelscope/pipelines/audio/speaker_verification_light_pipeline.py:25-27](), [modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py:23-25](), [modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py:23-25]()

### Speaker Verification Models

ModelScope implements several state-of-the-art speaker verification architectures, each registered with specific model names:

| Architecture | Model Registration | Key Features |
|--------------|-------------------|--------------|
| `ERes2Net` | `Models.eres2net_sv` | Enhanced Res2Net with local/global fusion |
| `ERes2Net_aug` | `Models.eres2net_aug_sv` | Augmented version with more parameters |
| `ERes2NetV2` | `Models.eres2netv2_sv` | Optimized version with pruned structures |
| `CAMPPlus` | `Models.campplus_sv` | Context-Aware Multi-Path Plus architecture |
| `ECAPA-TDNN` | `Models.ecapa_tdnn_sv` | Emphasized Channel Attention TDNN |

**Sources:** [modelscope/models/audio/sv/ERes2Net.py:299-301](), [modelscope/models/audio/sv/ERes2Net_aug.py:295-297](), [modelscope/models/audio/sv/ERes2NetV2.py:285-287](), [modelscope/models/audio/sv/DTDNN.py:149-151]()

## Speech Recognition System

Automatic Speech Recognition (ASR) converts spoken language into text. ModelScope integrates with FunASR for advanced speech recognition capabilities.

### ASR Pipeline Integration

```mermaid
graph TB
    subgraph "ASR Pipeline Entry"
        Tasks_auto_speech_recognition["Tasks.auto_speech_recognition"]
        pipeline_function["pipeline()"]
    end
    
    subgraph "Preprocessing"
        WavToScp["WavToScp preprocessor"]
        config_checking["config_checking()"]
        env_setting["env_setting()"]
    end
    
    subgraph "FunASR Integration"
        funasr_models["FunASR Models"]
        paraformer["Paraformer Models"]
        uniASR["UniASR Models"]
        conformer["Conformer Models"]
    end
    
    subgraph "Configuration"
        model_config["Model Configuration"]
        am_model_config["am_model_config"]
        lm_model_config["lm_model_config"]
        vocab_file["vocab_file"]
    end
    
    Tasks_auto_speech_recognition --> pipeline_function
    pipeline_function --> WavToScp
    WavToScp --> config_checking
    config_checking --> env_setting
    
    config_checking --> model_config
    model_config --> am_model_config
    model_config --> lm_model_config
    model_config --> vocab_file
    
    env_setting --> funasr_models
    funasr_models --> paraformer
    funasr_models --> uniASR
    funasr_models --> conformer
```

**Sources:** [modelscope/preprocessors/asr.py:80-234](), [tests/pipelines/test_automatic_speech_recognition.py:83-267]()

### ASR Model Support

ModelScope supports various ASR model architectures through FunASR integration:

| Model Family | Example Model ID | Features |
|-------------|------------------|----------|
| Paraformer | `damo/speech_paraformer_asr_nat-zh-cn-16k-common-vocab8358-tensorflow1` | Non-autoregressive transformer |
| UniASR | `damo/speech_UniASR_asr_2pass-zh-cn-16k-common-vocab8358-tensorflow1-online` | Two-pass architecture |
| Conformer | `damo/speech_conformer_asr_nat-zh-cn-16k-aishell1-vocab4234-pytorch` | Convolution-augmented transformer |

**Sources:** [tests/pipelines/test_automatic_speech_recognition.py:84-267]()

## Language Recognition System  

Speech language recognition identifies the language spoken in audio input. ModelScope provides models based on ERes2Net and CAMPPlus architectures.

### Language Recognition Architecture

```mermaid
graph TB
    subgraph "Language Recognition Pipeline"
        LanguageRecognitionPipeline["LanguageRecognitionPipeline"]
        speech_language_recognition["Tasks.speech_language_recognition"]
    end
    
    subgraph "Model Architectures"
        LanguageRecognitionERes2Net["LanguageRecognitionERes2Net"]
        LanguageRecognitionCAMPPlus["LanguageRecognitionCAMPPlus"]
    end
    
    subgraph "Components"
        encoder["Encoder (ERes2Net/CAMPPlus)"]
        backend["LinearClassifier Backend"]
        extract_feature["_extract_feature()"]
    end
    
    subgraph "Processing Flow"
        preprocess_lre["preprocess()"]
        forward_lre["forward()"]
        postprocess_lre["postprocess()"]
    end
    
    speech_language_recognition --> LanguageRecognitionPipeline
    LanguageRecognitionPipeline --> preprocess_lre
    preprocess_lre --> forward_lre
    forward_lre --> postprocess_lre
    
    forward_lre --> LanguageRecognitionERes2Net
    forward_lre --> LanguageRecognitionCAMPPlus
    
    LanguageRecognitionERes2Net --> encoder
    LanguageRecognitionCAMPPlus --> encoder
    encoder --> backend
    encoder --> extract_feature
```

**Sources:** [modelscope/pipelines/audio/language_recognition_pipeline.py:25-28](), [modelscope/models/audio/sv/lanuage_recognition_model.py:48-50](), [modelscope/models/audio/sv/lanuage_recognition_eres2net.py:49-51]()

## Speaker Diarization System

Speaker diarization segments audio by speaker identity and determines "who spoke when". ModelScope provides clustering-based diarization with optional speaker change locating.

### Diarization Pipeline Architecture

```mermaid
graph TB
    subgraph "Diarization Pipeline"
        SegmentationClusteringPipeline["SegmentationClusteringPipeline"]
        SpeakerChangeLocatingPipeline["SpeakerChangeLocatingPipeline"]
    end
    
    subgraph "Processing Steps"
        vad_preprocessing["VAD Preprocessing"]
        segmentation["Segmentation (chunk())"]
        embedding_extraction["Embedding Extraction"]
        clustering["Clustering"]
        postprocessing["Post-processing"]
    end
    
    subgraph "Supporting Models"
        sv_pipeline["Speaker Verification Pipeline"]
        vad_pipeline["VAD Pipeline"]
        change_locator_pipeline["Change Locator Pipeline"]
    end
    
    subgraph "Clustering Backend"
        ClusterBackend["ClusterBackend"]
        SpectralCluster["SpectralCluster"]
        UmapHdbscan["UmapHdbscan"]
    end
    
    SegmentationClusteringPipeline --> vad_preprocessing
    vad_preprocessing --> segmentation
    segmentation --> embedding_extraction
    embedding_extraction --> clustering
    clustering --> postprocessing
    
    vad_preprocessing --> vad_pipeline
    embedding_extraction --> sv_pipeline
    postprocessing --> change_locator_pipeline
    
    clustering --> ClusterBackend
    ClusterBackend --> SpectralCluster
    ClusterBackend --> UmapHdbscan
```

**Sources:** [modelscope/pipelines/audio/segmentation_clustering_pipeline.py:26-28](), [modelscope/pipelines/audio/speaker_change_locating_pipeline.py:24-26](), [modelscope/models/audio/sv/cluster_backend.py:135-137]()

### Clustering Algorithms

ModelScope implements two clustering approaches for speaker diarization:

| Algorithm | Implementation | Use Case |
|-----------|----------------|----------|
| `SpectralCluster` | Unnormalized Laplacian spectral clustering | Small to medium datasets (<2048 embeddings) |
| `UmapHdbscan` | UMAP + HDBSCAN clustering | Large datasets (≥2048 embeddings) |

**Sources:** [modelscope/models/audio/sv/cluster_backend.py:17-100](), [modelscope/models/audio/sv/cluster_backend.py:102-133](), [modelscope/models/audio/sv/cluster_backend.py:159-164]()

## Audio Model Architectures

ModelScope implements several advanced neural architectures specifically designed for audio processing tasks.

### Enhanced Res2Net (ERes2Net) Family

The ERes2Net family incorporates local and global feature fusion for improved speaker recognition performance:

```mermaid
graph TB
    subgraph "ERes2Net Architecture"
        input_layer["Input Layer (1 → m_channels)"]
        layer1["Layer1 (BasicBlockERes2Net)"]
        layer2["Layer2 (BasicBlockERes2Net)"] 
        layer3["Layer3 (BasicBlockERes2Net_AFF)"]
        layer4["Layer4 (BasicBlockERes2Net_AFF)"]
    end
    
    subgraph "Feature Fusion"
        fuse_mode12["AFF Fusion 1-2"]
        fuse_mode123["AFF Fusion 1-2-3"]
        fuse_mode1234["AFF Fusion 1-2-3-4"]
    end
    
    subgraph "Pooling and Output"
        pooling_layer["Statistics Pooling"]
        embedding_layer["Linear Embedding"]
    end
    
    input_layer --> layer1
    layer1 --> layer2
    layer2 --> layer3
    layer3 --> layer4
    
    layer2 --> fuse_mode12
    layer3 --> fuse_mode123
    layer4 --> fuse_mode1234
    
    fuse_mode1234 --> pooling_layer
    pooling_layer --> embedding_layer
```

**Sources:** [modelscope/models/audio/sv/ERes2Net.py:190-297](), [modelscope/models/audio/sv/ERes2Net_aug.py:192-293](), [modelscope/models/audio/sv/ERes2NetV2.py:185-283]()

### CAMPPlus Architecture

CAMPPlus combines frequency convolution modules with densely connected time delay neural networks:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `FCM` | Frequency feature extraction | 2D convolution with residual blocks |
| `CAMDenseTDNNBlock` | Temporal modeling | Dense TDNN with channel attention |
| `TransitLayer` | Dimension reduction | 1x1 convolution between blocks |
| `StatsPool` | Feature aggregation | Statistics pooling (mean + std) |

**Sources:** [modelscope/models/audio/sv/DTDNN.py:24-70](), [modelscope/models/audio/sv/DTDNN.py:72-147]()

---

# Page: Speech Recognition

# Speech Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/pipelines/audio/speech_separation_pipeline.py](modelscope/pipelines/audio/speech_separation_pipeline.py)
- [modelscope/preprocessors/asr.py](modelscope/preprocessors/asr.py)
- [modelscope/utils/audio/audio_utils.py](modelscope/utils/audio/audio_utils.py)
- [requirements/audio.txt](requirements/audio.txt)
- [requirements/audio/audio_asr.txt](requirements/audio/audio_asr.txt)
- [tests/pipelines/test_automatic_speech_recognition.py](tests/pipelines/test_automatic_speech_recognition.py)

</details>



This document details the Automatic Speech Recognition (ASR) capabilities in ModelScope, focusing on how to use ASR pipelines to convert speech audio into text. ModelScope provides a comprehensive framework for speech recognition tasks with support for multiple model architectures, languages, and deployment scenarios.

## Architecture Overview

The speech recognition system in ModelScope follows a pipeline architecture that processes audio inputs through several stages to produce textual output.

```mermaid
flowchart TD
    subgraph "ASR Pipeline Flow"
        InputAudio["Audio Input"]
        Preprocessor["Preprocessor"]
        ASRModel["ASR Model"]
        TextOutput["Text Output"]
        
        InputAudio --> Preprocessor
        Preprocessor --> ASRModel
        ASRModel --> TextOutput
    end
    
    subgraph "Audio Input Types"
        wav["WAV File"]
        pcm["PCM Data"]
        url["URL"]
        bytesData["Bytes"]
        
        wav --> InputAudio
        pcm --> InputAudio
        url --> InputAudio
        bytesData --> InputAudio
    end
    
    subgraph "Pipeline Components"
        task["Tasks.auto_speech_recognition"]
        wavscp["WavToScp Preprocessor"]
        modelId["Model ID"]
        
        task --> pipelineInit["pipeline()"]
        wavscp --> pipelineInit
        modelId --> pipelineInit
        pipelineInit --> ASRPipeline["ASR Pipeline Instance"]
        ASRPipeline --- Preprocessor
    end
    
    subgraph "Model Frameworks"
        pytorch["PyTorch Models"]
        tensorflow["TensorFlow Models"] 
        funasr["FunASR Integration"]
        
        pytorch --- ASRModel
        tensorflow --- ASRModel
        funasr --- ASRModel
    end
```

Sources: [modelscope/preprocessors/asr.py:15-78](), [tests/pipelines/test_automatic_speech_recognition.py:287-292]()

## Supported Models

ModelScope offers a variety of speech recognition models suitable for different languages and use cases. The models can be broadly categorized into three architectures:

```mermaid
flowchart TD
    subgraph "ASR Model Architectures"
        direction TB
        ASRModels["ASR Models in ModelScope"]
        
        ASRModels --> Paraformer["Paraformer Models"]
        ASRModels --> UniASR["UniASR Models"]
        ASRModels --> Conformer["Conformer Models"]
        
        Paraformer --> ParaNAT["Paraformer NAT"]
        Paraformer --> ParaLarge["Paraformer Large"]
        Paraformer --> ParaBERT["ParaformerBERT"]
        
        UniASR --> UniASR2P["UniASR 2Pass"]
        UniASR2P --> Online["Online Mode"]
        UniASR2P --> Offline["Offline Mode"]
    end
    
    subgraph "Language Support"
        direction TB
        ZhCN["Chinese (zh-cn)"]
        En["English (en)"]
        Multi["Multilingual"]
        Language["Other Languages"]
        Language --> Ru["Russian (ru)"]
        Language --> Es["Spanish (es)"]
        Language --> Ko["Korean (ko)"]
        Language --> Pt["Portuguese (pt)"]
        Language --> Ja["Japanese (ja)"]
        Language --> Id["Indonesian (id)"]
    end
    
    Paraformer --- ZhCN
    Paraformer --- En
    UniASR2P --- ZhCN
    UniASR2P --- En
    UniASR2P --- Multi
    UniASR2P --- Language
    Conformer --- ZhCN
```

Sources: [tests/pipelines/test_automatic_speech_recognition.py:83-267]()

## Key Components

### WavToScp Preprocessor

The `WavToScp` preprocessor is a critical component that converts audio inputs into a format suitable for ASR models. It handles various audio formats and generates the appropriate command configurations for the pipeline.

```mermaid
flowchart TD
    subgraph "WavToScp Preprocessor"
        Input["Input Audio"]
        ConfigCheck["Config Checking"]
        EnvSet["Environment Setting"]
        Output["Processed Output"]
        
        Input --> |"__call__()"| Forward["forward()"]
        Forward --> ConfigCheck
        ConfigCheck --> EnvSet
        EnvSet --> Output
    end
    
    subgraph "Config Checking"
        ModelType["Model Type Check"]
        CodeBase["Code Base Check"] 
        ModelConfig["Model Config Check"]
        LMConfig["Language Model Config"]
        
        ConfigCheck --> ModelType
        ConfigCheck --> CodeBase
        ConfigCheck --> ModelConfig
        ConfigCheck --> LMConfig
    end
    
    subgraph "Environment Setting"
        RecogType["Recognition Type"]
        AudioFormat["Audio Format"]
        DatasetPath["Dataset Path"] 
        WavPath["WAV Path"]
        
        EnvSet --> RecogType
        EnvSet --> AudioFormat
        EnvSet --> DatasetPath
        EnvSet --> WavPath
    end
```

Sources: [modelscope/preprocessors/asr.py:15-234]()

### Audio Utilities

ModelScope provides utility functions for processing audio data, extracting PCM data from WAV files, and handling audio from various sources like URLs.

Key functions include:
- `extract_pcm_from_wav`: Extracts PCM data from WAV files
- `generate_scp_from_url`: Generates SCP files from audio URLs
- `ndarray_pcm_to_wav`: Converts NumPy arrays to WAV format

Sources: [modelscope/utils/audio/audio_utils.py:90-121](), [modelscope/utils/audio/audio_utils.py:198-233]()

## Using ASR Pipelines

### Basic Usage

To use speech recognition in ModelScope, you create a pipeline specifying the ASR task and model, then pass audio data to it:

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create the ASR pipeline
asr_pipeline = pipeline(
    task=Tasks.auto_speech_recognition,
    model='damo/speech_paraformer_asr_nat-zh-cn-16k-common-vocab8358-tensorflow1'
)

# Recognize speech from a WAV file
result = asr_pipeline('path/to/audio.wav')
print(result['text'])  # Prints the recognized text
```

Sources: [tests/pipelines/test_automatic_speech_recognition.py:287-292]()

### Input Types

The ASR pipeline supports various input formats:

| Input Type | Description | Example |
|------------|-------------|---------|
| WAV File   | Local path to a WAV file | `asr_pipeline('data/audio.wav')` |
| PCM Data   | Raw audio bytes | `asr_pipeline(audio_bytes, audio_fs=16000)` |
| URL        | URL to an audio file | `asr_pipeline('https://example.com/audio.wav')` |
| Dataset    | Path to a dataset directory | `asr_pipeline('data/testset/')` |

Sources: [tests/pipelines/test_automatic_speech_recognition.py:332-384](), [modelscope/utils/audio/audio_utils.py:198-233]()

### Model Selection

ModelScope provides numerous pre-trained ASR models for different languages and scenarios. Some commonly used models include:

| Model Type | Model ID | Description |
|------------|----------|-------------|
| Paraformer | damo/speech_paraformer_asr_nat-zh-cn-16k-common-vocab8358-tensorflow1 | Chinese ASR model (TensorFlow) |
| Paraformer | damo/speech_paraformer_asr_nat-aishell1-pytorch | Chinese ASR model trained on AISHELL-1 (PyTorch) |
| UniASR | damo/speech_UniASR_asr_2pass-zh-cn-16k-common-vocab8358-tensorflow1-online | Chinese ASR model with online mode |
| UniASR | damo/speech_UniASR_asr_2pass-en-16k-common-vocab1080-tensorflow1-offline | English ASR model with offline mode |
| Paraformer Large | damo/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch | Large Chinese ASR model (PyTorch) |

Sources: [tests/pipelines/test_automatic_speech_recognition.py:83-267]()

## Advanced Features

### Recognition Types and Audio Formats

The ASR pipelines support different recognition types and audio formats:

```mermaid
flowchart TD
    subgraph "Recognition Types"
        wav["wav - Single file recognition"]
        test["test - Test dataset recognition"]
        dev["dev - Development dataset recognition"]
        train["train - Training dataset recognition"]
    end
    
    subgraph "Audio Formats"
        wavFormat["wav - Waveform file"]
        pcmFormat["pcm - Raw PCM data"]
        kaldiFormat["kaldi_ark - Kaldi archive"]
        tfrecordFormat["tfrecord - TensorFlow record"]
    end
    
    RecogType["recog_type parameter"] --- wav
    RecogType --- test
    RecogType --- dev
    RecogType --- train
    
    AudioFormat["audio_format parameter"] --- wavFormat
    AudioFormat --- pcmFormat
    AudioFormat --- kaldiFormat
    AudioFormat --- tfrecordFormat
    
    subgraph "Pipeline Configuration"
        Pipeline["ASR Pipeline"]
        Pipeline --> RecogType
        Pipeline --> AudioFormat
        Pipeline --> AudioFs["audio_fs - Sample rate"]
    end
```

Sources: [modelscope/preprocessors/asr.py:193-234]()

### Dataset Processing

For batch recognition on datasets, ModelScope supports a specific directory structure:

```
<dataset_path>/
├── wav/
│   ├── test/     # Test audio files
│   ├── dev/      # Development audio files
│   └── train/    # Training audio files
└── transcript/
    └── data.text  # Reference text
```

The ASR pipeline can process these datasets to perform batch recognition:

```python
# Process a test dataset
result = asr_pipeline('path/to/dataset/wav/test')
```

Sources: [tests/pipelines/test_automatic_speech_recognition.py:400-435](), [modelscope/preprocessors/asr.py:193-234]()

### FunASR Integration

ModelScope integrates with FunASR (FUNdamental Non-Autoregressive Speech Recognition toolkit) for enhanced ASR capabilities. This integration allows using advanced ASR models:

```python
# Using a FunASR model
funasr_pipeline = pipeline(
    task=Tasks.auto_speech_recognition, 
    model='damo/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch'
)
result = funasr_pipeline('https://example.com/audio.wav')
```

Sources: [requirements/audio/audio_asr.txt:1-2](), [tests/pipelines/test_automatic_speech_recognition.py:387-395]()

## Conclusion

ModelScope provides a comprehensive toolkit for speech recognition with support for various model architectures, languages, and deployment scenarios. The pipeline-based approach makes it easy to perform ASR tasks with minimal code while providing flexibility for advanced usage.

For other audio processing tasks such as Speaker Verification, see [Speaker Verification](#7.2).

---

# Page: Speaker Verification and Audio Analysis

# Speaker Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/models/audio/sv/DTDNN.py](modelscope/models/audio/sv/DTDNN.py)
- [modelscope/models/audio/sv/DTDNN_layers.py](modelscope/models/audio/sv/DTDNN_layers.py)
- [modelscope/models/audio/sv/ERes2Net.py](modelscope/models/audio/sv/ERes2Net.py)
- [modelscope/models/audio/sv/ERes2NetV2.py](modelscope/models/audio/sv/ERes2NetV2.py)
- [modelscope/models/audio/sv/ERes2Net_aug.py](modelscope/models/audio/sv/ERes2Net_aug.py)
- [modelscope/models/audio/sv/Res2Net.py](modelscope/models/audio/sv/Res2Net.py)
- [modelscope/models/audio/sv/ResNet.py](modelscope/models/audio/sv/ResNet.py)
- [modelscope/models/audio/sv/TDNN.py](modelscope/models/audio/sv/TDNN.py)
- [modelscope/models/audio/sv/cluster_backend.py](modelscope/models/audio/sv/cluster_backend.py)
- [modelscope/models/audio/sv/ecapa_tdnn.py](modelscope/models/audio/sv/ecapa_tdnn.py)
- [modelscope/models/audio/sv/lanuage_recognition_eres2net.py](modelscope/models/audio/sv/lanuage_recognition_eres2net.py)
- [modelscope/models/audio/sv/lanuage_recognition_model.py](modelscope/models/audio/sv/lanuage_recognition_model.py)
- [modelscope/models/audio/sv/speaker_change_locator.py](modelscope/models/audio/sv/speaker_change_locator.py)
- [modelscope/models/audio/sv/speaker_change_locator_xvector.py](modelscope/models/audio/sv/speaker_change_locator_xvector.py)
- [modelscope/models/audio/sv/xvector.py](modelscope/models/audio/sv/xvector.py)
- [modelscope/pipelines/audio/language_recognition_eres2net_pipeline.py](modelscope/pipelines/audio/language_recognition_eres2net_pipeline.py)
- [modelscope/pipelines/audio/language_recognition_pipeline.py](modelscope/pipelines/audio/language_recognition_pipeline.py)
- [modelscope/pipelines/audio/segmentation_clustering_pipeline.py](modelscope/pipelines/audio/segmentation_clustering_pipeline.py)
- [modelscope/pipelines/audio/speaker_change_locating_pipeline.py](modelscope/pipelines/audio/speaker_change_locating_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py](modelscope/pipelines/audio/speaker_verification_eres2net_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_eres2netv2_pipeline.py](modelscope/pipelines/audio/speaker_verification_eres2netv2_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_light_pipeline.py](modelscope/pipelines/audio/speaker_verification_light_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py](modelscope/pipelines/audio/speaker_verification_res2net_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_resnet_pipeline.py](modelscope/pipelines/audio/speaker_verification_resnet_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py](modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py)
- [modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py](modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py)
- [modelscope/utils/pipeline_schema.json](modelscope/utils/pipeline_schema.json)
- [modelscope/version.py](modelscope/version.py)
- [tests/pipelines/test_face_recognition_onnx_transface.py](tests/pipelines/test_face_recognition_onnx_transface.py)
- [tests/pipelines/test_speaker_verification.py](tests/pipelines/test_speaker_verification.py)

</details>



Speaker Verification (SV) in ModelScope provides models and pipelines for verifying if two audio segments are from the same speaker. This system supports various speaker embedding extraction techniques including TDNN (Time Delay Neural Network), X-vector, and ECAPA-TDNN with self-distillation (SDPN).

## Overview

Speaker verification determines whether two utterances are spoken by the same person. The ModelScope implementation follows a standard pipeline of:
1. Feature extraction (typically MFCC or Fbank features)
2. Neural embedding extraction
3. Similarity comparison (cosine similarity)

```mermaid
flowchart LR
    subgraph "Speaker Verification Pipeline"
        audio1["Input Audio 1"] --> feat1["Feature Extraction"]
        audio2["Input Audio 2"] --> feat2["Feature Extraction"]
        feat1 --> embed1["Speaker Embedding Model"]
        feat2 --> embed2["Speaker Embedding Model"]
        embed1 --> sim["Similarity Scoring"]
        embed2 --> sim
        sim --> decision["Decision (Yes/No)"]
    end
```

Sources: [modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py](), [modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py]()

## Model Architectures

ModelScope provides multiple speaker verification model architectures:

### TDNN-based Architecture

The Time Delay Neural Network (TDNN) architecture forms the backbone for speaker verification models, capturing temporal dependencies in speech signals.

```mermaid
flowchart TD
    subgraph "TDNN Architecture"
        input["Input Features (80-dim)"] --> frame1["TDNN Frame Layer 1 (5x1, d=1)"]
        frame1 --> frame2["TDNN Frame Layer 2 (3x1, d=2)"]
        frame2 --> frame3["TDNN Frame Layer 3 (3x1, d=3)"]
        frame3 --> frame4["TDNN Frame Layer 4 (1x1, d=1)"]
        frame4 --> frame5["TDNN Frame Layer 5 (1x1, d=1)"]
        frame5 --> pooling["Statistics Pooling"]
        pooling --> segment["Segment Layer"]
        segment --> embedding["Speaker Embedding (512-dim)"]
    end
```

Sources: [modelscope/models/audio/sv/xvector.py:60-102](), [modelscope/models/audio/sv/TDNN.py:228-303]()

### ECAPA-TDNN Architecture (SDPN)

The ECAPA-TDNN model enhances the standard TDNN with emphasized channel attention, propagation, and aggregation mechanisms.

```mermaid
flowchart TD
    subgraph "ECAPA-TDNN Architecture"
        input["Input Features (80-dim)"] --> tdnn["Initial TDNN Layer"]
        tdnn --> se1["SE-Res2Net Block 1"]
        se1 --> se2["SE-Res2Net Block 2"]
        se2 --> se3["SE-Res2Net Block 3"]
        se3 --> mfa["Multi-layer Feature Aggregation"]
        mfa --> asp["Attentive Statistical Pooling"]
        asp --> bn["Batch Normalization"]
        bn --> fc["Final Linear Transformation"]
        fc --> embedding["Speaker Embedding (512-dim)"]
    end
```

Sources: [modelscope/models/audio/sv/sdpn.py:352-461]()

## Speaker Verification Pipeline

The system architecture integrates with ModelScope's pipeline framework, registered under the `speaker_verification` task.

```mermaid
flowchart TD
    subgraph "ModelScope SV System"
        direction LR
        pipeline["Pipeline API"] --> |instantiates| svPipeline["Speaker Verification Pipeline"]
        svPipeline --> |uses| tdnnModel["SpeakerVerificationTDNN"]
        svPipeline --> |uses| sdpnModel["SpeakerVerificationSDPN"]
        
        subgraph "Pipeline Flow"
            direction LR
            preprocess["preprocess()"] --> forward["forward()"]
            forward --> postprocess["postprocess()"]
        end
        
        svPipeline --> |implements| preprocess
        svPipeline --> |implements| forward
        svPipeline --> |implements| postprocess
    end
```

Sources: [modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py:23-160](), [modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py:20-110]()

## Models

ModelScope provides two main speaker verification models:

### TDNN-based X-vector Model

The TDNN-based X-vector model is a standard approach for extracting speaker embeddings, registered as `tdnn_sv`.

Key components:
- TdnnLayer: Basic building block for frame-level feature extraction
- XVEC: X-vector architecture implementation
- SpeakerVerificationTDNN: Model class registered with ModelScope

Sources: [modelscope/models/audio/sv/xvector.py:25-153]()

### SDPN (Self-Distillation Prototypes Network)

SDPN is an advanced architecture based on ECAPA-TDNN with self-distillation, registered as `sdpn_sv`.

Key components:
- ECAPA_TDNN: Enhanced speaker embedding model
- SDPNHead: MLP head for feature transformation
- Combiner: Combines backbone and head
- SpeakerVerificationSDPN: Model class registered with ModelScope

Sources: [modelscope/models/audio/sv/sdpn.py:352-614]()

## Pipeline Implementation

ModelScope provides two pipeline implementations for speaker verification:

### TDNN Pipeline

```python
@PIPELINES.register_module(
    Tasks.speaker_verification,
    module_name=Pipelines.speaker_verification_tdnn)
class SpeakerVerificationTDNNPipeline(Pipeline):
    # Pipeline implementation for TDNN-based speaker verification
```

The TDNN pipeline supports:
- Processing of audio files or numpy arrays
- Similarity computation between two speaker embeddings
- Optional embedding extraction without comparison

Sources: [modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py:23-160]()

### SDPN Pipeline

```python
@PIPELINES.register_module(
    Tasks.speaker_verification,
    module_name=Pipelines.speaker_verification_sdpn)
class SDPNPipeline(Pipeline):
    # Pipeline implementation for SDPN-based speaker verification
```

The SDPN pipeline provides:
- Audio processing for two input files
- Embedding extraction and similarity computation
- Yes/No decision based on a configurable threshold

Sources: [modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py:20-110]()

## Usage Example

Here's how to use the speaker verification pipeline:

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create the pipeline with a pre-trained model
sv_pipeline = pipeline(
    task=Tasks.speaker_verification, 
    model='damo/speech_ecapa-tdnn_sv_en_voxceleb_16k'
)

# Compare two audio files
result = sv_pipeline([audio_file_1, audio_file_2])

# Access the similarity score and decision
score = result['score']  # Cosine similarity score
decision = result['text']  # 'yes' or 'no'
```

The threshold for the yes/no decision can be customized when calling the pipeline:

```python
# Use a custom threshold
result = sv_pipeline([audio_file_1, audio_file_2], thr=0.75)
```

Sources: [modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py:43-73](), [modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py:40-63]()

## Technical Details

### Feature Extraction

Both implementations use 80-dimensional Fbank features extracted using torchaudio's Kaldi implementation:

```python
feature = Kaldi.fbank(audio, num_mel_bins=self.feature_dim)
feature = feature - feature.mean(dim=0, keepdim=True)  # Mean normalization
```

Sources: [modelscope/models/audio/sv/xvector.py:138-145](), [modelscope/models/audio/sv/sdpn.py:598-602]()

### Similarity Computation

Cosine similarity is used to compute the similarity between speaker embeddings:

```python
def compute_cos_similarity(self, emb1: torch.Tensor, emb2: torch.Tensor) -> float:
    cos = torch.nn.CosineSimilarity(dim=1, eps=1e-6)
    cosine = cos(emb1, emb2)
    return cosine.item()
```

Sources: [modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py:147-160](), [modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py:105-110]()

## Integration with ModelScope Core

The Speaker Verification system integrates with ModelScope's registry and pipeline pattern, allowing it to be used as a standard component in the larger ModelScope ecosystem.

```mermaid
flowchart TD
    subgraph "ModelScope Integration"
        registry["Registry System"] -->|registers| svModels["Speaker Verification Models"]
        registry -->|registers| svPipelines["Speaker Verification Pipelines"]
        
        svModels -->|includes| tdnnModel["SpeakerVerificationTDNN"]
        svModels -->|includes| sdpnModel["SpeakerVerificationSDPN"]
        
        svPipelines -->|includes| tdnnPipeline["SpeakerVerificationTDNNPipeline"]
        svPipelines -->|includes| sdpnPipeline["SDPNPipeline"]
        
        pipelineFactory["pipeline() function"] -->|instantiates| svPipelines
        modelHub["ModelScope Hub"] -->|provides pretrained| svModels
    end
```

Sources: [modelscope/models/audio/sv/xvector.py:102-153](), [modelscope/models/audio/sv/sdpn.py:558-614](), [modelscope/pipelines/audio/speaker_verification_tdnn_pipeline.py:23-26](), [modelscope/pipelines/audio/speaker_verification_sdpn_pipeline.py:20-23]()

---

# Page: Multi-Modal Tasks

# Multi-Modal Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/metrics/accuracy_metric.py](modelscope/metrics/accuracy_metric.py)
- [modelscope/metrics/ned_metric.py](modelscope/metrics/ned_metric.py)
- [modelscope/metrics/text_generation_metric.py](modelscope/metrics/text_generation_metric.py)
- [modelscope/models/multi_modal/__init__.py](modelscope/models/multi_modal/__init__.py)
- [modelscope/models/multi_modal/mplug/__init__.py](modelscope/models/multi_modal/mplug/__init__.py)
- [modelscope/models/multi_modal/mplug/configuration_mplug.py](modelscope/models/multi_modal/mplug/configuration_mplug.py)
- [modelscope/models/multi_modal/mplug/modeling_mplug.py](modelscope/models/multi_modal/mplug/modeling_mplug.py)
- [modelscope/models/multi_modal/mplug/mvit.py](modelscope/models/multi_modal/mplug/mvit.py)
- [modelscope/models/multi_modal/mplug_for_all_tasks.py](modelscope/models/multi_modal/mplug_for_all_tasks.py)
- [modelscope/models/multi_modal/ofa/utils/constant.py](modelscope/models/multi_modal/ofa/utils/constant.py)
- [modelscope/models/multi_modal/ofa_for_all_tasks.py](modelscope/models/multi_modal/ofa_for_all_tasks.py)
- [modelscope/pipelines/multi_modal/__init__.py](modelscope/pipelines/multi_modal/__init__.py)
- [modelscope/pipelines/multi_modal/image_captioning_pipeline.py](modelscope/pipelines/multi_modal/image_captioning_pipeline.py)
- [modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py](modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_entailment_pipeline.py](modelscope/pipelines/multi_modal/visual_entailment_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_grounding_pipeline.py](modelscope/pipelines/multi_modal/visual_grounding_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py](modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py)
- [modelscope/pipelines/nlp/summarization_pipeline.py](modelscope/pipelines/nlp/summarization_pipeline.py)
- [modelscope/pipelines/nlp/text_classification_pipeline.py](modelscope/pipelines/nlp/text_classification_pipeline.py)
- [modelscope/preprocessors/multi_modal.py](modelscope/preprocessors/multi_modal.py)
- [modelscope/preprocessors/ofa/__init__.py](modelscope/preprocessors/ofa/__init__.py)
- [modelscope/preprocessors/ofa/asr.py](modelscope/preprocessors/ofa/asr.py)
- [modelscope/preprocessors/ofa/base.py](modelscope/preprocessors/ofa/base.py)
- [modelscope/preprocessors/ofa/image_captioning.py](modelscope/preprocessors/ofa/image_captioning.py)
- [modelscope/preprocessors/ofa/image_classification.py](modelscope/preprocessors/ofa/image_classification.py)
- [modelscope/preprocessors/ofa/ocr_recognition.py](modelscope/preprocessors/ofa/ocr_recognition.py)
- [modelscope/preprocessors/ofa/summarization.py](modelscope/preprocessors/ofa/summarization.py)
- [modelscope/preprocessors/ofa/text_classification.py](modelscope/preprocessors/ofa/text_classification.py)
- [modelscope/preprocessors/ofa/utils/collate.py](modelscope/preprocessors/ofa/utils/collate.py)
- [modelscope/preprocessors/ofa/visual_entailment.py](modelscope/preprocessors/ofa/visual_entailment.py)
- [modelscope/preprocessors/ofa/visual_grounding.py](modelscope/preprocessors/ofa/visual_grounding.py)
- [modelscope/preprocessors/ofa/visual_question_answering.py](modelscope/preprocessors/ofa/visual_question_answering.py)
- [modelscope/trainers/multi_modal/__init__.py](modelscope/trainers/multi_modal/__init__.py)
- [modelscope/trainers/multi_modal/mplug/__init__.py](modelscope/trainers/multi_modal/mplug/__init__.py)
- [modelscope/trainers/multi_modal/mplug/mplug_trainer.py](modelscope/trainers/multi_modal/mplug/mplug_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py](modelscope/trainers/multi_modal/ofa/ofa_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py](modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py)
- [modelscope/utils/chinese_utils.py](modelscope/utils/chinese_utils.py)
- [requirements/multi-modal.txt](requirements/multi-modal.txt)
- [tests/pipelines/test_ofa_tasks.py](tests/pipelines/test_ofa_tasks.py)
- [tests/trainers/test_finetune_mplug.py](tests/trainers/test_finetune_mplug.py)
- [tests/trainers/test_finetune_text_generation.py](tests/trainers/test_finetune_text_generation.py)
- [tests/trainers/test_ofa_trainer.py](tests/trainers/test_ofa_trainer.py)

</details>



Multi-modal tasks involve processing information across different modalities such as text, images, audio, and video. ModelScope provides comprehensive support for multi-modal applications through specialized models, preprocessors, trainers, and pipelines. This page documents the multi-modal capabilities in the ModelScope framework, focusing on the supported tasks, architectures, and practical usage patterns.

## Overview of Multi-Modal Support

ModelScope supports a variety of multi-modal tasks:

| Task Type | Description | Key Implementations |
|-----------|-------------|---------------------|
| Text-to-Image Generation | Generate images from text descriptions using diffusion models | Stable Diffusion, LoRA, Custom Diffusion, Dreambooth |
| Image Captioning | Generate descriptive text from images | OFA image captioning |
| Visual Question Answering | Answer questions about image content | OFA VQA |
| Visual Grounding | Locate objects in images based on text descriptions | OFA visual grounding |
| Visual Entailment | Determine if a text statement is entailed by an image | OFA visual entailment |
| OCR Recognition | Extract text from images | OFA OCR recognition |
| Multi-modal Embeddings | Generate joint embeddings for text and images | CLIP, VLDoc |
| Video Understanding | Process video data with text | HiTeA |

Sources:
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:31-42](]
- [modelscope/preprocessors/multi_modal.py:34-36](]
- [modelscope/preprocessors/ofa/image_captioning.py](]
- [modelscope/preprocessors/ofa/visual_question_answering.py](]

## Architecture Overview

```mermaid
flowchart TD
    subgraph "Multi-Modal System Architecture"
        Pipeline["Pipeline System"]
        
        subgraph "Multi-Modal Models"
            OFA["OFA (One For All)"]
            Diffusion["Diffusion Models"]
            CLIP["CLIP"]
            MPlug["MPlug"]
            VLDoc["VLDoc"]
            HiTeA["HiTeA"]
        end
        
        subgraph "Multi-Modal Preprocessors"
            OfaPreprocessor["OfaPreprocessor"]
            DiffusionPreprocessor["DiffusionImageGenerationPreprocessor"]
            CLIPPreprocessor["CLIPPreprocessor"]
            MPlugPreprocessor["MPlugPreprocessor"]
            HiTeAPreprocessor["HiTeAPreprocessor"]
            MplugOwlPreprocessor["MplugOwlPreprocessor"]
        end
        
        subgraph "Multi-Modal Trainers"
            OFATrainer["OFATrainer"]
            CustomDiffusionTrainer["CustomDiffusionTrainer"]
            LoraDiffusionTrainer["LoraDiffusionTrainer"]
            DreamboothTrainer["DreamboothDiffusionTrainer"]
        end
        
        Pipeline -->|uses| Multi-Modal Models
        Pipeline -->|uses| Multi-Modal Preprocessors
        OFATrainer -->|trains| OFA
        CustomDiffusionTrainer -->|fine-tunes| Diffusion
        LoraDiffusionTrainer -->|fine-tunes| Diffusion
        DreamboothTrainer -->|fine-tunes| Diffusion
    end

    User[(User)] -->|interacts with| Pipeline
```

Sources:
- [modelscope/preprocessors/multi_modal.py:39-797](]
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py](]
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py](]

## OFA Framework

OFA (One For All) is a unified framework in ModelScope that supports multiple vision-language tasks. It uses a single model architecture that can be adapted to different multi-modal tasks through specific preprocessing and inference methods.

```mermaid
flowchart TD
    subgraph "OFA Architecture"
        OfaModel["OFAModel"]
        OfaTokenizer["OFATokenizer/OFATokenizerZH"]
        
        subgraph "Task Types"
            ImageCaptioning["Image Captioning"]
            OcrRecognition["OCR Recognition"]
            VisualGrounding["Visual Grounding"]
            VQA["Visual Question Answering"]
            VisualEntailment["Visual Entailment"]
            ImageClassification["Image Classification"]
            TextClassification["Text Classification"]
            TextSummarization["Text Summarization"]
            ASR["Auto Speech Recognition"]
            Sudoku["Sudoku"]
            Text2SQL["Text2SQL"]
        end
        
        subgraph "Inference Methods"
            TextGenInference["_text_gen_inference()"]
            VisualGroundingInference["_visual_grounding_inference()"]
            TraverseInference["_traverse_inference()"]
        end
        
        OfaPreprocessor["OfaPreprocessor"] -->|task-specific preprocess| TaskPreprocessors
        
        subgraph "TaskPreprocessors"
            ImageCaptioningPreprocessor["OfaImageCaptioningPreprocessor"]
            OcrPreprocessor["OfaOcrRecognitionPreprocessor"]
            VQAPreprocessor["OfaVisualQuestionAnsweringPreprocessor"]
            GroundingPreprocessor["OfaVisualGroundingPreprocessor"]
            EntailmentPreprocessor["OfaVisualEntailmentPreprocessor"]
            OtherPreprocessors["Other Task Preprocessors"]
        end
    end
    
    OfaModel -->|uses| OfaTokenizer
    Task Types -->|routed to| Inference Methods
    OfaModel -->|forward| OfaForAllTasks["OfaForAllTasks"]
    TaskPreprocessors -->|provides input for| OfaForAllTasks
```

Sources:
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:43-195](]
- [modelscope/preprocessors/ofa/image_captioning.py](]
- [modelscope/preprocessors/ofa/ocr_recognition.py](]
- [modelscope/preprocessors/ofa/visual_question_answering.py](]
- [modelscope/preprocessors/ofa/visual_grounding.py](]
- [modelscope/preprocessors/ofa/visual_entailment.py](]
- [tests/pipelines/test_ofa_tasks.py](]

### OFA Task Implementations

The `OfaForAllTasks` class in ModelScope is a unified model that handles various multi-modal tasks. It registers for multiple tasks and provides task-specific inference methods:

1. `_text_gen_inference`: Used for text generation tasks like image captioning, OCR, summarization
2. `_visual_grounding_inference`: Used for locating objects in images based on text descriptions
3. `_traverse_inference`: Used for classification tasks with fixed label sets

The model determines which inference method to use based on the task type and generation strategy configured.

Sources:
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:177-191](]
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:283-440](]

## Diffusion Models

ModelScope provides extensive support for diffusion models, particularly for text-to-image generation tasks. It includes several fine-tuning approaches for adapting pre-trained diffusion models to specific domains or concepts.

```mermaid
flowchart TD
    subgraph "Diffusion Models Architecture"
        StableDiffusion["StableDiffusion"]
        StableDiffusionXL["StableDiffusionXL"]
        
        subgraph "Fine-tuning Approaches"
            CustomDiffusion["CustomDiffusion"]
            LoRA["LoRA (Low-Rank Adaptation)"]
            Dreambooth["Dreambooth"]
        end
        
        subgraph "Trainers"
            CustomDiffusionTrainer["CustomDiffusionTrainer"]
            LoraDiffusionTrainer["LoraDiffusionTrainer"]
            DreamboothDiffusionTrainer["DreamboothDiffusionTrainer"]
        end
        
        subgraph "Core Components"
            UNet["UNet"]
            TextEncoder["Text Encoder"]
            VAE["VAE (Variational Autoencoder)"]
            Scheduler["Noise Scheduler"]
        end
        
        CustomDiffusionTrainer -->|fine-tunes| CustomDiffusion
        LoraDiffusionTrainer -->|fine-tunes| LoRA
        DreamboothDiffusionTrainer -->|fine-tunes| Dreambooth
        
        StableDiffusion -->|contains| Core Components
        StableDiffusionXL -->|contains| Core Components
        
        CustomDiffusion -->|modifies| UNet
        CustomDiffusion -->|modifies| TextEncoder
        LoRA -->|modifies| UNet
        Dreambooth -->|modifies| UNet
        Dreambooth -->|modifies| TextEncoder
    end
```

Sources:
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py](]
- [modelscope/trainers/multi_modal/dreambooth_diffusion/dreambooth_diffusion_trainer.py](]
- [modelscope/models/multi_modal/stable_diffusion/__init__.py](]

### Fine-tuning Approaches

1. **Custom Diffusion**: Fine-tunes the attention layers and text embeddings of a pre-trained diffusion model to learn new concepts. It modifies both the UNet's cross-attention layers and text encoder embeddings.

2. **LoRA (Low-Rank Adaptation)**: Adds low-rank matrices to the attention layers of the UNet, allowing for efficient fine-tuning with fewer parameters. The main model weights remain frozen.

3. **Dreambooth**: Personalizes diffusion models to generate images of specific subjects given a few reference images, using class-conditioning to preserve the model's prior knowledge.

Sources:
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:38-76](]
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:265-461](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:18-94](]
- [examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py](]
- [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py](]
- [examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py](]

## Multi-Modal Preprocessors

ModelScope provides specialized preprocessors for handling multi-modal data:

```mermaid
flowchart LR
    subgraph "Multi-Modal Preprocessors"
        DiffusionPreprocessor["DiffusionImageGenerationPreprocessor"]
        OfaPreprocessor["OfaPreprocessor"]
        CLIPPreprocessor["CLIPPreprocessor"]
        MPlugPreprocessor["MPlugPreprocessor"]
        HiTeAPreprocessor["HiTeAPreprocessor"]
        MplugOwlPreprocessor["MplugOwlPreprocessor"]
        VLDocPreprocessor["VLDocPreprocessor"]
    end
    
    subgraph "OFA Task Preprocessors"
        ImageCaptioningPreprocessor["OfaImageCaptioningPreprocessor"]
        OcrPreprocessor["OfaOcrRecognitionPreprocessor"]
        VisualGroundingPreprocessor["OfaVisualGroundingPreprocessor"]
        VQAPreprocessor["OfaVisualQuestionAnsweringPreprocessor"]
        EntailmentPreprocessor["OfaVisualEntailmentPreprocessor"]
        ImageClassificationPreprocessor["OfaImageClassificationPreprocessor"]
        TextClassificationPreprocessor["OfaTextClassificationPreprocessor"]
        SummarizationPreprocessor["OfaSummarizationPreprocessor"]
        ASRPreprocessor["OfaASRPreprocessor"]
    end
    
    OfaPreprocessor -->|routes to| OFA Task Preprocessors
    
    subgraph "Input Types"
        TextInput["Text Input"]
        ImageInput["Image Input"]
        AudioInput["Audio Input"]
        VideoInput["Video Input"]
    end
    
    TextInput -->|processed by| OfaPreprocessor
    TextInput -->|processed by| DiffusionPreprocessor
    TextInput -->|processed by| CLIPPreprocessor
    ImageInput -->|processed by| OfaPreprocessor
    ImageInput -->|processed by| CLIPPreprocessor
    ImageInput -->|processed by| MPlugPreprocessor
    AudioInput -->|processed by| ASRPreprocessor
    VideoInput -->|processed by| HiTeAPreprocessor
```

Sources:
- [modelscope/preprocessors/multi_modal.py:42-76](]
- [modelscope/preprocessors/multi_modal.py:82-165](]
- [modelscope/preprocessors/multi_modal.py:172-339](]
- [modelscope/preprocessors/multi_modal.py:344-442](]
- [modelscope/preprocessors/multi_modal.py:518-651](]
- [modelscope/preprocessors/multi_modal.py:656-796](]
- [modelscope/preprocessors/ofa/base.py](]

### Key Preprocessor Implementations

1. **DiffusionImageGenerationPreprocessor**: Preprocesses text and images for diffusion models. It handles image resizing, normalization, and tensor conversion.

2. **OfaPreprocessor**: A general preprocessor for OFA models that routes to task-specific preprocessors based on the specified task.

3. **CLIPPreprocessor**: Processes text and images for CLIP-based models, handling tokenization and image transformations.

4. **MPlugPreprocessor**: Processes inputs for MPlug multi-modal models.

5. **HiTeAPreprocessor**: Handles video and text inputs for HiTeA video-text tasks.

6. **MplugOwlPreprocessor**: Processes inputs for MplugOwl large multi-modal models.

Sources:
- [modelscope/preprocessors/multi_modal.py:42-79](]
- [modelscope/preprocessors/multi_modal.py:84-164](]
- [modelscope/preprocessors/multi_modal.py:172-337](]
- [modelscope/preprocessors/multi_modal.py:343-442](]
- [modelscope/preprocessors/multi_modal.py:518-652](]
- [modelscope/preprocessors/multi_modal.py:656-796](]

## Training Multi-Modal Models

ModelScope provides specialized trainers for multi-modal tasks:

### OFA Trainer

The `OFATrainer` handles training OFA models for various multi-modal tasks. It supports:
- Configuration from ModelScope model ids or local paths
- Customizable optimization strategies
- Data collation for OFA inputs
- Criterion setup for different training objectives

```python
from modelscope.metainfo import Trainers
from modelscope.trainers import build_trainer

trainer = build_trainer(
    name=Trainers.ofa,
    default_args={
        'model': 'damo/ofa_ocr-recognition_scene_base_zh',
        'train_dataset': train_dataset,
        'eval_dataset': eval_dataset,
        'work_dir': './ofa_finetuned'
    })
trainer.train()
```

Sources:
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py:35-196](]
- [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py](]
- [tests/trainers/test_ofa_trainer.py](]

### Diffusion Model Trainers

ModelScope provides three main trainers for fine-tuning diffusion models:

1. **CustomDiffusionTrainer**: Fine-tunes diffusion models with the Custom Diffusion approach, which modifies UNet attention layers and text embeddings.

2. **LoraDiffusionTrainer**: Implements LoRA (Low-Rank Adaptation) for efficient fine-tuning of diffusion models.

3. **DreamboothDiffusionTrainer**: Implements the Dreambooth approach for personalizing diffusion models.

Example usage of `CustomDiffusionTrainer`:

```python
from modelscope.metainfo import Trainers
from modelscope.trainers import build_trainer

trainer = build_trainer(
    name=Trainers.custom_diffusion,
    default_args={
        'model': 'AI-ModelScope/stable-diffusion-v1-5',
        'train_dataset': train_dataset,
        'class_prompt': 'dog',
        'instance_prompt': 'a photo of a <new1> dog',
        'modifier_token': '<new1>',
        'work_dir': './custom_diffusion_output'
    })
trainer.train()
```

Sources:
- [modelscope/trainers/multi_modal/custom_diffusion/custom_diffusion_trainer.py:38-756](]
- [modelscope/trainers/multi_modal/lora_diffusion/lora_diffusion_trainer.py:18-106](]
- [examples/pytorch/stable_diffusion/custom/finetune_stable_diffusion_custom.py](]
- [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py](]
- [examples/pytorch/stable_diffusion/dreambooth/finetune_stable_diffusion_dreambooth.py](]
- [tests/trainers/test_custom_diffusion_trainer.py](]

## Data Processing Pipeline

```mermaid
flowchart LR
    subgraph "Multi-Modal Data Processing Pipeline"
        Input["Raw Input (Text/Image/Audio/Video)"]
        
        subgraph "Preprocessing"
            TextPreprocessing["Text Tokenization/Normalization"]
            ImagePreprocessing["Image Resizing/Normalization"]
            AudioPreprocessing["Audio Feature Extraction"]
            VideoPreprocessing["Video Frame Extraction"]
        end
        
        subgraph "ModelProcessing"
            Encoding["Multi-Modal Encoding"]
            TaskSpecificProcessing["Task-Specific Processing"]
            Generation["Output Generation"]
        end
        
        Output["Task Output"]
        
        Input -->|text| TextPreprocessing
        Input -->|image| ImagePreprocessing
        Input -->|audio| AudioPreprocessing
        Input -->|video| VideoPreprocessing
        
        TextPreprocessing -->|tokens| Encoding
        ImagePreprocessing -->|tensors| Encoding
        AudioPreprocessing -->|features| Encoding
        VideoPreprocessing -->|frames| Encoding
        
        Encoding --> TaskSpecificProcessing
        TaskSpecificProcessing --> Generation
        Generation --> Output
    end
```

Sources:
- [modelscope/preprocessors/multi_modal.py](]
- [modelscope/preprocessors/ofa/base.py:24-301](]
- [modelscope/preprocessors/ofa/utils/collate.py:9-170](]
- [modelscope/models/multi_modal/ofa_for_all_tasks.py:195-234](]

## Practical Usage Examples

### Image Captioning with OFA

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create pipeline
img_captioning = pipeline(
    Tasks.image_captioning,
    model='damo/ofa_image-caption_coco_large_en')

# Process single image
result = img_captioning('data/test/images/image_captioning.png')
print(result['caption'])

# Batch processing
img_captioning.model.num_return_sequences = 2  # Generate multiple captions
results = img_captioning(
    [{'image': 'data/test/images/image_captioning.png'} for _ in range(3)],
    batch_size=2)
for r in results:
    print(r['caption'])
```

Sources:
- [tests/pipelines/test_ofa_tasks.py:29-59](]

### Visual Question Answering

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create pipeline
vqa_pipe = pipeline(
    Tasks.visual_question_answering,
    model='damo/ofa_visual-question-answering_pretrain_large_en')

# Process input
image = 'data/test/images/visual_question_answering.png'
text = 'what is grown on the plant?'
result = vqa_pipe({'image': image, 'text': text})
print(result['text'])
```

Sources:
- [tests/pipelines/test_ofa_tasks.py:246-258](]

### Text-to-Image Generation with Stable Diffusion

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Create pipeline
pipe = pipeline(
    task=Tasks.text_to_image_synthesis,
    model='AI-ModelScope/stable-diffusion-v1-5')

# Generate image
output = pipe({'text': 'a photo of a cat'})
output['output_imgs'][0].save('cat.png')
```

Sources:
- [examples/pytorch/stable_diffusion/tutorial.ipynb](]

### Fine-tuning Stable Diffusion with LoRA

```python
import torch
from modelscope.metainfo import Trainers
from modelscope.models import Model
from modelscope.msdatasets import MsDataset
from modelscope.trainers import build_trainer
from modelscope.pipelines import pipeline

# Load dataset
train_dataset = MsDataset.load('buptwq/lora-stable-diffusion-finetune')

# Build model
model = Model.from_pretrained('AI-ModelScope/stable-diffusion-v1-5')

# Configure trainer
trainer = build_trainer(
    name=Trainers.lora_diffusion,
    default_args={
        'model': model,
        'train_dataset': train_dataset,
        'lora_rank': 16,
        'work_dir': './lora_output',
        'torch_type': torch.float16
    })

# Train model
trainer.train()

# Use fine-tuned model
pipe = pipeline(
    task=Tasks.text_to_image_synthesis,
    model='AI-ModelScope/stable-diffusion-v1-5',
    lora_dir='./lora_output/output')
output = pipe({'text': 'a dog'})
```

Sources:
- [examples/pytorch/stable_diffusion/lora/finetune_stable_diffusion_lora.py](]
- [examples/pytorch/stable_diffusion/lora/run_train_lora.sh](]

## Metrics and Evaluation

ModelScope provides metrics for evaluating multi-modal tasks:

1. **AccuracyMetric**: Calculates accuracy for classification tasks
2. **NedMetric**: Calculates Normalized Edit Distance for text generation tasks

These metrics can be used with the evaluation hooks in trainers to monitor training progress and evaluate model performance.

Sources:
- [modelscope/metrics/accuracy_metric.py:16-70](]
- [modelscope/metrics/ned_metric.py:14-98](]

---

# Page: OFA (One For All) Models

# OFA (One For All) Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/metrics/accuracy_metric.py](modelscope/metrics/accuracy_metric.py)
- [modelscope/metrics/ned_metric.py](modelscope/metrics/ned_metric.py)
- [modelscope/models/multi_modal/ofa_for_all_tasks.py](modelscope/models/multi_modal/ofa_for_all_tasks.py)
- [modelscope/preprocessors/multi_modal.py](modelscope/preprocessors/multi_modal.py)
- [modelscope/preprocessors/ofa/asr.py](modelscope/preprocessors/ofa/asr.py)
- [modelscope/preprocessors/ofa/base.py](modelscope/preprocessors/ofa/base.py)
- [modelscope/preprocessors/ofa/image_captioning.py](modelscope/preprocessors/ofa/image_captioning.py)
- [modelscope/preprocessors/ofa/image_classification.py](modelscope/preprocessors/ofa/image_classification.py)
- [modelscope/preprocessors/ofa/ocr_recognition.py](modelscope/preprocessors/ofa/ocr_recognition.py)
- [modelscope/preprocessors/ofa/summarization.py](modelscope/preprocessors/ofa/summarization.py)
- [modelscope/preprocessors/ofa/text_classification.py](modelscope/preprocessors/ofa/text_classification.py)
- [modelscope/preprocessors/ofa/utils/collate.py](modelscope/preprocessors/ofa/utils/collate.py)
- [modelscope/preprocessors/ofa/visual_entailment.py](modelscope/preprocessors/ofa/visual_entailment.py)
- [modelscope/preprocessors/ofa/visual_grounding.py](modelscope/preprocessors/ofa/visual_grounding.py)
- [modelscope/preprocessors/ofa/visual_question_answering.py](modelscope/preprocessors/ofa/visual_question_answering.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py](modelscope/trainers/multi_modal/ofa/ofa_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py](modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py)
- [requirements/multi-modal.txt](requirements/multi-modal.txt)
- [tests/pipelines/test_ofa_tasks.py](tests/pipelines/test_ofa_tasks.py)
- [tests/trainers/test_ofa_trainer.py](tests/trainers/test_ofa_trainer.py)

</details>



OFA (One For All) is a unified multimodal framework in ModelScope that implements a sequence-to-sequence architecture for diverse AI tasks across vision, language, and audio modalities. The core implementation centers around the `OfaForAllTasks` class, which provides a single model interface for 11 different task types ranging from image captioning to speech recognition.

## Core Architecture

The OFA framework is built around the `OfaForAllTasks` class which implements a unified encoder-decoder transformer architecture. The class is registered for multiple tasks via the `@MODELS.register_module` decorator and dynamically routes inference based on task configuration.

**OFA Core Architecture Diagram**
```mermaid
graph TD
    subgraph "OfaForAllTasks Class"
        OfaForAllTasks[OfaForAllTasks]
        model_init["__init__()"]
        forward_method["forward()"]
        inference_method["inference()"]
        
        OfaForAllTasks --> model_init
        OfaForAllTasks --> forward_method
        OfaForAllTasks --> inference_method
    end
    
    subgraph "Core Components"
        OFAModel["OFAModel / MMSpeechModel"]
        OFATokenizer["OFATokenizer"]
        OFATokenizerZH["OFATokenizerZH"] 
        SequenceGenerator["sg.SequenceGenerator"]
        
        model_init --> OFAModel
        model_init --> OFATokenizer
        model_init --> OFATokenizerZH
        model_init --> SequenceGenerator
    end
    
    subgraph "Task Inference Mapping"
        task_inference_mapping["task_inference_mapping"]
        text_gen_inference["_text_gen_inference()"]
        traverse_inference["_traverse_inference()"]
        visual_grounding_inference["_visual_grounding_inference()"]
        
        inference_method --> task_inference_mapping
        task_inference_mapping --> text_gen_inference
        task_inference_mapping --> traverse_inference
        task_inference_mapping --> visual_grounding_inference
    end
```

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:31-43](), [modelscope/models/multi_modal/ofa_for_all_tasks.py:75-194](), [modelscope/models/multi_modal/ofa_for_all_tasks.py:175-191]()

The architecture supports two operational modes controlled by the `gen_type` configuration:
- **Generation mode**: Uses `_text_gen_inference()` for sequence generation tasks
- **Traverse mode**: Uses `_traverse_inference()` for classification with constraint trie validation

The model handles multimodal inputs through specialized token types:
- Image tokens: `<code_{i}>` for i in range(8192)  
- Bin tokens: `<bin_{i}>` for i in range(1000)
- Audio tokens: `<audio_{i}>` for i in range(30000) (MMSpeech variant)

## Task Registration and Routing

The `OfaForAllTasks` class uses ModelScope's registry system to register for multiple tasks simultaneously. Each task maps to a specific inference method via the `task_inference_mapping` dictionary.

**Task Registration Pattern**
```mermaid
graph LR
    subgraph "MODELS Registry"
        register_module["@MODELS.register_module"]
        Tasks_enum["Tasks.*"]
        Models_enum["Models.ofa"]
    end
    
    subgraph "OfaForAllTasks Class"
        class_def["class OfaForAllTasks(TorchModel)"]
        task_inference_mapping["task_inference_mapping = {...}"]
    end
    
    register_module --> class_def
    Tasks_enum --> register_module  
    Models_enum --> register_module
    class_def --> task_inference_mapping
    
    subgraph "Registered Tasks"
        Tasks.image_captioning
        Tasks.ocr_recognition
        Tasks.visual_grounding
        Tasks.visual_question_answering
        Tasks.visual_entailment
        Tasks.image_classification
        Tasks.text_summarization
        Tasks.text_classification
        Tasks.auto_speech_recognition
        Tasks.sudoku
        Tasks.text2sql
    end
    
    register_module --> Tasks.image_captioning
    register_module --> Tasks.ocr_recognition
    register_module --> Tasks.visual_grounding
    register_module --> Tasks.visual_question_answering
    register_module --> Tasks.visual_entailment
    register_module --> Tasks.image_classification
    register_module --> Tasks.text_summarization
    register_module --> Tasks.text_classification
    register_module --> Tasks.auto_speech_recognition
    register_module --> Tasks.sudoku
    register_module --> Tasks.text2sql
```

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:31-43](), [modelscope/models/multi_modal/ofa_for_all_tasks.py:179-191]()

## Supported Tasks and Inference Methods

The `OfaForAllTasks` class supports 11 different task types through three core inference methods. Each task is mapped to a specific inference strategy based on its output requirements.

| Task | Task Constant | Inference Method | Output Key | Preprocessor Class |
|------|---------------|------------------|------------|-------------------|
| Image Captioning | `Tasks.image_captioning` | `_text_gen_inference` | `CAPTION` | `OfaImageCaptioningPreprocessor` |
| OCR Recognition | `Tasks.ocr_recognition` | `_text_gen_inference` | `TEXT` | `OfaOcrRecognitionPreprocessor` |
| Visual Grounding | `Tasks.visual_grounding` | `_visual_grounding_inference` | `BOXES` | `OfaVisualGroundingPreprocessor` |
| Visual Question Answering | `Tasks.visual_question_answering` | `inference_d[self.gen_type]` | `TEXT`/`LABELS` | `OfaVisualQuestionAnsweringPreprocessor` |
| Visual Entailment | `Tasks.visual_entailment` | `inference_d[self.gen_type]` | `LABELS`, `SCORES` | `OfaVisualEntailmentPreprocessor` |
| Image Classification | `Tasks.image_classification` | `inference_d[self.gen_type]` | `LABELS`, `SCORES` | `OfaImageClassificationPreprocessor` |
| Text Summarization | `Tasks.text_summarization` | `_text_gen_inference` | `TEXT` | `OfaSummarizationPreprocessor` |
| Text Classification | `Tasks.text_classification` | `inference_d[self.gen_type]` | `LABELS`, `SCORES` | `OfaTextClassificationPreprocessor` |
| Speech Recognition | `Tasks.auto_speech_recognition` | `_text_gen_inference` | `TEXT` | `OfaASRPreprocessor` |
| Sudoku | `Tasks.sudoku` | `_text_gen_inference` | `TEXT` | `OfaSudokuPreprocessor` |
| Text2SQL | `Tasks.text2sql` | `_text_gen_inference` | `TEXT` | `OfaTextToSqlPreprocessor` |

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:179-191](), [modelscope/preprocessors/multi_modal.py:98-112]()

### Inference Method Details

**Text Generation Inference (`_text_gen_inference`)**
- Uses `SequenceGenerator` with beam search
- Generates token sequences decoded to text
- Supports `num_return_sequences` for multiple outputs
- Default beam size: 5, configurable via `beam_search` config

**Traverse Inference (`_traverse_inference`)**  
- For classification tasks with predefined answer sets
- Uses constraint trie for valid token generation
- Scores each candidate answer via model likelihood
- Returns top-scored answer with confidence

**Visual Grounding Inference (`_visual_grounding_inference`)**
- Generates coordinate tokens for bounding boxes
- Converts bin tokens to pixel coordinates  
- Applies resize ratios for original image dimensions
- Returns box coordinates and confidence scores

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:283-350](), [modelscope/models/multi_modal/ofa_for_all_tasks.py:352-440](), [modelscope/models/multi_modal/ofa_for_all_tasks.py:321-350]()

## Preprocessing System

The OFA preprocessing system implements a two-tier architecture: the `OfaPreprocessor` acts as a task router, while task-specific preprocessors handle modality-specific transformations.

**OFA Preprocessing Pipeline**
```mermaid
graph TD
    subgraph "Entry Point"
        OfaPreprocessor["OfaPreprocessor.__call__()"]
        _build_dict["_build_dict()"]
        preprocess_mapping["preprocess_mapping = {...}"]
    end
    
    subgraph "Task-Specific Preprocessors"
        OfaBasePreprocessor["OfaBasePreprocessor"]
        OfaOcrRecognitionPreprocessor["OfaOcrRecognitionPreprocessor"]
        OfaImageCaptioningPreprocessor["OfaImageCaptioningPreprocessor"] 
        OfaVisualGroundingPreprocessor["OfaVisualGroundingPreprocessor"]
        OfaVisualQuestionAnsweringPreprocessor["OfaVisualQuestionAnsweringPreprocessor"]
        OfaVisualEntailmentPreprocessor["OfaVisualEntailmentPreprocessor"]
        OfaImageClassificationPreprocessor["OfaImageClassificationPreprocessor"]
        OfaTextClassificationPreprocessor["OfaTextClassificationPreprocessor"]
        OfaSummarizationPreprocessor["OfaSummarizationPreprocessor"]
        OfaASRPreprocessor["OfaASRPreprocessor"]
        OfaSudokuPreprocessor["OfaSudokuPreprocessor"]
        OfaTextToSqlPreprocessor["OfaTextToSqlPreprocessor"]
        
        OfaBasePreprocessor --> OfaOcrRecognitionPreprocessor
        OfaBasePreprocessor --> OfaImageCaptioningPreprocessor
        OfaBasePreprocessor --> OfaVisualGroundingPreprocessor
        OfaBasePreprocessor --> OfaVisualQuestionAnsweringPreprocessor
        OfaBasePreprocessor --> OfaVisualEntailmentPreprocessor
        OfaBasePreprocessor --> OfaImageClassificationPreprocessor
        OfaBasePreprocessor --> OfaTextClassificationPreprocessor
        OfaBasePreprocessor --> OfaSummarizationPreprocessor
        OfaBasePreprocessor --> OfaASRPreprocessor
        OfaBasePreprocessor --> OfaSudokuPreprocessor
        OfaBasePreprocessor --> OfaTextToSqlPreprocessor
    end
    
    subgraph "Output Processing"
        collate_fn["collate_fn()"]
        net_input["net_input dict"]
    end
    
    OfaPreprocessor --> _build_dict
    OfaPreprocessor --> preprocess_mapping
    preprocess_mapping --> OfaOcrRecognitionPreprocessor
    preprocess_mapping --> OfaImageCaptioningPreprocessor
    OfaOcrRecognitionPreprocessor --> collate_fn
    OfaImageCaptioningPreprocessor --> collate_fn
    collate_fn --> net_input
```

Sources: [modelscope/preprocessors/multi_modal.py:82-164](), [modelscope/preprocessors/ofa/base.py:24-301](), [modelscope/preprocessors/ofa/utils/collate.py:9-108]()

### Base Preprocessor Functionality

The `OfaBasePreprocessor` class provides common functionality for all task-specific preprocessors:

- **Tokenization**: `tokenize_text()` method handles text input with BOS/EOS tokens
- **Image Processing**: `get_img_pil()` loads images from paths/URLs/PIL objects  
- **Audio Processing**: `get_audio_bytes()` and `prepare_fbank()` for audio feature extraction
- **Constraint Handling**: `constraint_trie` for classification tasks with predefined answers
- **Token Management**: Special token addition for `<code_N>`, `<bin_N>`, `<audio_N>` embeddings

Key configuration parameters:
- `patch_image_size`: Default 480, configurable via model config
- `max_src_length` / `max_tgt_length`: Text sequence limits (default 256)
- `language`: 'en' or 'zh'/'cn' for tokenizer selection
- `prompt_type`: 'none', 'src', or 'prev_output' for decoder prompt strategy

Sources: [modelscope/preprocessors/ofa/base.py:29-103](), [modelscope/preprocessors/ofa/base.py:107-134]()

### Task-Specific Preprocessing Examples

**OCR Recognition Preprocessing**
The `OfaOcrRecognitionPreprocessor` handles document/scene text recognition:

```python
# Image processing with OCR-specific resize
def ocr_resize(img, patch_image_size, is_document=False):
    # Aspect ratio preservation for text images
    # Document mode: 64x1920 -> chunked to patch_image_size
    # Scene mode: preserves aspect ratio with padding
```

Key features:
- Custom resize function maintaining text aspect ratios
- Document vs scene mode handling  
- Unicode normalization for Chinese text: `unicodedata2.normalize('NFKC', convert(target, 'zh-hans'))`

Sources: [modelscope/preprocessors/ofa/ocr_recognition.py:15-57](), [modelscope/preprocessors/ofa/ocr_recognition.py:89-153]()

**Visual Grounding Preprocessing**  
The `OfaVisualGroundingPreprocessor` handles object localization:

```python
# Coordinate quantization for training
quant_x0 = '<bin_{}>'.format(int((patch_boxes['boxes'][0][0] * (self.num_bins - 1)).round()))
# Instruction generation
prompt = ' which region does the text " {} " describe?'
```

Key features:
- Coordinate quantization to `<bin_N>` tokens (num_bins=1000)
- Region-aware image transforms via `T.Compose`
- Box coordinate normalization and scaling

Sources: [modelscope/preprocessors/ofa/visual_grounding.py:65-147](), [modelscope/preprocessors/ofa/visual_grounding.py:117-126]()

**Speech Recognition Preprocessing**
The `OfaASRPreprocessor` handles audio-to-text conversion:

```python  
# Audio feature extraction
fbank = self.prepare_fbank(torch.tensor([wav], dtype=torch.float32), sr, speed, target_sample_rate=16000, is_train=True)
# Phone-level tokenization
phone_item = self.to_phone(target) + 1
```

Key features:
- Fbank feature extraction with speed perturbation
- Phone-level intermediate representation
- `Text2Phone` tokenizer for phonetic encoding

Sources: [modelscope/preprocessors/ofa/asr.py:21-131](), [modelscope/preprocessors/ofa/asr.py:56-92]()

## Using OFA Models

OFA models are accessed through ModelScope's pipeline system. The pipeline automatically loads the appropriate `OfaForAllTasks` model and `OfaPreprocessor` based on the task type.

### Pipeline Integration

**Pipeline Loading Flow**
```mermaid
graph LR
    subgraph "Pipeline Creation"
        pipeline_fn["pipeline(task, model)"]
        Tasks_constant["Tasks.*"]
        model_id["model_id string"]
    end
    
    subgraph "Model Loading"  
        Model_from_pretrained["Model.from_pretrained()"]
        OfaForAllTasks_instance["OfaForAllTasks instance"]
        MODELS_registry["MODELS.registry"]
    end
    
    subgraph "Preprocessor Loading"
        PREPROCESSORS_registry["PREPROCESSORS.registry"]
        OfaPreprocessor_instance["OfaPreprocessor instance"]
        task_specific_preprocessor["Task-specific preprocessor"]
    end
    
    pipeline_fn --> Tasks_constant
    pipeline_fn --> model_id
    Tasks_constant --> MODELS_registry
    model_id --> Model_from_pretrained
    MODELS_registry --> OfaForAllTasks_instance
    Model_from_pretrained --> OfaForAllTasks_instance
    
    Tasks_constant --> PREPROCESSORS_registry  
    PREPROCESSORS_registry --> OfaPreprocessor_instance
    OfaPreprocessor_instance --> task_specific_preprocessor
```

### Usage Examples with Output Keys

**Image Captioning**
```python
# Creates OfaImageCaptioningPreprocessor -> OfaForAllTasks
img_captioning = pipeline(Tasks.image_captioning, model='damo/ofa_image-caption_coco_large_en')
result = img_captioning('data/test/images/image_captioning.png') 
# result[OutputKeys.CAPTION] contains generated captions
```

**Visual Question Answering**  
```python
# Creates OfaVisualQuestionAnsweringPreprocessor -> OfaForAllTasks
vqa_pipeline = pipeline(Tasks.visual_question_answering, model='damo/ofa_visual-question-answering_pretrain_large_en')
result = vqa_pipeline({'image': 'data/test/images/visual_question_answering.png', 'text': 'what is grown on the plant?'})
# result[OutputKeys.TEXT] contains answer
```

**OCR Recognition**
```python  
# Creates OfaOcrRecognitionPreprocessor -> OfaForAllTasks
ocr_pipeline = pipeline(Tasks.ocr_recognition, model='damo/ofa_ocr-recognition_scene_base_zh')
result = ocr_pipeline('data/test/images/image_ocr_recognition.jpg')
# result[OutputKeys.TEXT] contains extracted text
```

Sources: [tests/pipelines/test_ofa_tasks.py:40-49](), [tests/pipelines/test_ofa_tasks.py:246-258](), [tests/pipelines/test_ofa_tasks.py:62-73]()

### Batch Processing

OFA pipelines support batch processing for efficient inference:

```python
# Batch image captioning
results = img_captioning([{'image': 'path1.png'}, {'image': 'path2.png'}], batch_size=2)

# Batch OCR processing  
results = ocr_pipeline(['image1.jpg', 'image2.jpg'], batch_size=2)
```

The `collate_fn` function handles batching by padding sequences and stacking tensors appropriately.

Sources: [tests/pipelines/test_ofa_tasks.py:54-59](), [tests/pipelines/test_ofa_tasks.py:69-73]()

## Training System

The OFA training system centers around the `OFATrainer` class, which extends `EpochBasedTrainer` with OFA-specific components for multimodal training.

**OFA Training Architecture**
```mermaid
graph TD
    subgraph "OFATrainer Class"
        OFATrainer["OFATrainer.__init__()"]
        train_step["train_step()"]
        rebuild_config["rebuild_config()"]
        get_config_file["get_config_file()"]
    end
    
    subgraph "Training Components"
        AdjustLabelSmoothedCrossEntropyCriterion["AdjustLabelSmoothedCrossEntropyCriterion"]
        build_optimizer["build_optimizer()"]
        get_schedule["get_schedule()"]
        collate_fn_partial["partial(collate_fn)"]
        OfaPreprocessor_train["OfaPreprocessor(mode=TRAIN)"]
        OfaPreprocessor_val["OfaPreprocessor(mode=EVAL)"]
    end
    
    subgraph "Loss Computation"
        label_smoothed_nll_loss["label_smoothed_nll_loss()"]
        construct_rdrop_sample["construct_rdrop_sample()"]
        kl_loss["kl_loss()"]
    end
    
    OFATrainer --> AdjustLabelSmoothedCrossEntropyCriterion
    OFATrainer --> build_optimizer
    OFATrainer --> get_schedule
    OFATrainer --> collate_fn_partial
    OFATrainer --> OfaPreprocessor_train
    OFATrainer --> OfaPreprocessor_val
    
    train_step --> AdjustLabelSmoothedCrossEntropyCriterion
    AdjustLabelSmoothedCrossEntropyCriterion --> label_smoothed_nll_loss
    AdjustLabelSmoothedCrossEntropyCriterion --> construct_rdrop_sample
    AdjustLabelSmoothedCrossEntropyCriterion --> kl_loss
```

Sources: [modelscope/trainers/multi_modal/ofa/ofa_trainer.py:36-166](), [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py:190-357]()

### Loss Function Details

The `AdjustLabelSmoothedCrossEntropyCriterion` implements several advanced features:

**Label Smoothing**: Standard cross-entropy with smoothing parameter `eps` (default 0.1)
**R-Drop Regularization**: When `use_rdrop=True`, applies KL divergence between duplicate samples  
**Constraint Handling**: Supports constraint masks for classification tasks
**Token Dropping**: `drop_worst_ratio` allows dropping worst-performing tokens during training

Key parameters:
- `label_smoothing`: Smoothing factor (default 0.1)
- `use_rdrop`: Enable R-Drop regularization (default False)  
- `reg_alpha`: R-Drop loss weight (default 1.0)
- `constraint_range`: Token range for constraints
- `sample_patch_num`: Number of image patches (default 196)

Sources: [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py:190-214](), [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py:79-187]()

### Training Configuration Example

```python
trainer_config = {
    'framework': 'pytorch',
    'task': 'ocr-recognition', 
    'model': {'type': 'ofa', 'beam_search': {'beam_size': 5, 'max_len_b': 64}},
    'train': {
        'max_epochs': 1,
        'dataloader': {'batch_size_per_gpu': 4, 'workers_per_gpu': 0},
        'optimizer': {'type': 'AdamW', 'lr': 5e-05, 'weight_decay': 0.01},
        'lr_scheduler': {'name': 'polynomial_decay', 'warmup_proportion': 0.01},
        'criterion': {
            'name': 'AdjustLabelSmoothedCrossEntropyCriterion',
            'label_smoothing': 0.1,
            'use_rdrop': True
        }
    }
}

trainer = build_trainer(
    name=Trainers.ofa,
    default_args={
        'model': 'damo/ofa_ocr-recognition_scene_base_zh',
        'train_dataset': train_dataset,
        'eval_dataset': eval_dataset  
    }
)
```

Sources: [tests/trainers/test_ofa_trainer.py:19-71](), [tests/trainers/test_ofa_trainer.py:86-104]()

## Advanced Features

### Constraint-Based Generation

For classification tasks, OFA uses constraint tries to ensure valid token generation. The `Trie` class from `modelscope.utils.trie` constructs valid token sequences.

```python
# From OfaForAllTasks.__init__()
if len(self.ans2label_dict) > 0:
    self.constraint_trie = Trie(self.tokenizer.eos_token_id)
    for answer in ans2label_dict.keys():
        answer_item = self.tokenizer(' ' + answer, add_special_tokens=False).input_ids
        self.constraint_trie.insert([self.tokenizer.bos_token_id] + answer_item + [self.tokenizer.eos_token_id])
```

During `_traverse_inference()`, constraint masks limit generation to valid tokens at each position, enabling exact classification over predefined answer sets.

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:166-174](), [modelscope/models/multi_modal/ofa_for_all_tasks.py:442-476]()

### Multi-Language Support

OFA supports both English and Chinese through language-specific tokenizers:

- **English**: `OFATokenizer` (standard BPE tokenization)
- **Chinese**: `OFATokenizerZH` (specialized for Chinese text)

Language detection is based on the `language` parameter in model configuration, defaulting to 'en'. Chinese preprocessing includes additional normalization steps like Unicode NFKC normalization and traditional-to-simplified conversion.

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:107-112](), [modelscope/preprocessors/ofa/ocr_recognition.py:151-152]()

### Multimodal Token Extensions

The tokenizer is extended with specialized tokens for different modalities:

```python
# Default multimodal type
tokenizer.add_tokens(['<code_{}>'.format(i) for i in range(8192)])  # Image tokens
tokenizer.add_tokens(['<bin_{}>'.format(i) for i in range(1000)])   # Coordinate tokens

# MMSpeech multimodal type  
tokenizer.add_tokens('<blank>')
tokenizer.add_tokens(['<audio_{}>'.format(i) for i in range(30000)]) # Audio tokens

# Text2SQL multimodal type (additional operators)
tokenizer.add_tokens(['>=', '<='])
```

These tokens enable the model to handle discretized representations of images, coordinates, and audio features within the unified sequence-to-sequence framework.

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:116-135]()

### Postprocessing Pipeline

The `postprocess()` method handles task-specific output formatting:

1. **Punctuation Removal**: For English image captioning, removes punctuation using `str.maketrans`
2. **Chinese Text Processing**: Applies `detokenizer()` to remove unwanted spaces using regex pattern matching
3. **Output Standardization**: Ensures consistent output key format across tasks
4. **Single/Multiple Results**: Flattens single-item lists for non-visual-grounding tasks

The postprocessing is configurable per task and language, enabling clean outputs suitable for downstream applications.

Sources: [modelscope/models/multi_modal/ofa_for_all_tasks.py:235-281](), [modelscope/models/multi_modal/ofa_for_all_tasks.py:517-521]()

## Conclusion

OFA (One For All) provides a unified multimodal framework in ModelScope that handles diverse AI tasks through a single architecture. Its key advantages include:

1. **Unified Architecture**: One model handles multiple modality combinations and tasks
2. **Extensible Design**: Task-specific preprocessors and inference methods handle specialized requirements
3. **Simple Interface**: Consistent pipeline API across different tasks
4. **Fine-tuning Support**: Specialized training system for customization

This unified approach simplifies the use of multimodal AI capabilities within applications while maintaining high performance across diverse tasks.

---

# Page: Multi-Modal Model Architectures

# Multi-Modal Model Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/metrics/accuracy_metric.py](modelscope/metrics/accuracy_metric.py)
- [modelscope/metrics/ned_metric.py](modelscope/metrics/ned_metric.py)
- [modelscope/metrics/text_generation_metric.py](modelscope/metrics/text_generation_metric.py)
- [modelscope/models/multi_modal/__init__.py](modelscope/models/multi_modal/__init__.py)
- [modelscope/models/multi_modal/mplug/__init__.py](modelscope/models/multi_modal/mplug/__init__.py)
- [modelscope/models/multi_modal/mplug/configuration_mplug.py](modelscope/models/multi_modal/mplug/configuration_mplug.py)
- [modelscope/models/multi_modal/mplug/modeling_mplug.py](modelscope/models/multi_modal/mplug/modeling_mplug.py)
- [modelscope/models/multi_modal/mplug/mvit.py](modelscope/models/multi_modal/mplug/mvit.py)
- [modelscope/models/multi_modal/mplug_for_all_tasks.py](modelscope/models/multi_modal/mplug_for_all_tasks.py)
- [modelscope/models/multi_modal/ofa/utils/constant.py](modelscope/models/multi_modal/ofa/utils/constant.py)
- [modelscope/models/multi_modal/ofa_for_all_tasks.py](modelscope/models/multi_modal/ofa_for_all_tasks.py)
- [modelscope/pipelines/multi_modal/__init__.py](modelscope/pipelines/multi_modal/__init__.py)
- [modelscope/pipelines/multi_modal/image_captioning_pipeline.py](modelscope/pipelines/multi_modal/image_captioning_pipeline.py)
- [modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py](modelscope/pipelines/multi_modal/ocr_recognition_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_entailment_pipeline.py](modelscope/pipelines/multi_modal/visual_entailment_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_grounding_pipeline.py](modelscope/pipelines/multi_modal/visual_grounding_pipeline.py)
- [modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py](modelscope/pipelines/multi_modal/visual_question_answering_pipeline.py)
- [modelscope/pipelines/nlp/summarization_pipeline.py](modelscope/pipelines/nlp/summarization_pipeline.py)
- [modelscope/pipelines/nlp/text_classification_pipeline.py](modelscope/pipelines/nlp/text_classification_pipeline.py)
- [modelscope/preprocessors/multi_modal.py](modelscope/preprocessors/multi_modal.py)
- [modelscope/preprocessors/ofa/__init__.py](modelscope/preprocessors/ofa/__init__.py)
- [modelscope/preprocessors/ofa/asr.py](modelscope/preprocessors/ofa/asr.py)
- [modelscope/preprocessors/ofa/base.py](modelscope/preprocessors/ofa/base.py)
- [modelscope/preprocessors/ofa/image_captioning.py](modelscope/preprocessors/ofa/image_captioning.py)
- [modelscope/preprocessors/ofa/image_classification.py](modelscope/preprocessors/ofa/image_classification.py)
- [modelscope/preprocessors/ofa/ocr_recognition.py](modelscope/preprocessors/ofa/ocr_recognition.py)
- [modelscope/preprocessors/ofa/summarization.py](modelscope/preprocessors/ofa/summarization.py)
- [modelscope/preprocessors/ofa/text_classification.py](modelscope/preprocessors/ofa/text_classification.py)
- [modelscope/preprocessors/ofa/utils/collate.py](modelscope/preprocessors/ofa/utils/collate.py)
- [modelscope/preprocessors/ofa/visual_entailment.py](modelscope/preprocessors/ofa/visual_entailment.py)
- [modelscope/preprocessors/ofa/visual_grounding.py](modelscope/preprocessors/ofa/visual_grounding.py)
- [modelscope/preprocessors/ofa/visual_question_answering.py](modelscope/preprocessors/ofa/visual_question_answering.py)
- [modelscope/trainers/multi_modal/__init__.py](modelscope/trainers/multi_modal/__init__.py)
- [modelscope/trainers/multi_modal/mplug/__init__.py](modelscope/trainers/multi_modal/mplug/__init__.py)
- [modelscope/trainers/multi_modal/mplug/mplug_trainer.py](modelscope/trainers/multi_modal/mplug/mplug_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer.py](modelscope/trainers/multi_modal/ofa/ofa_trainer.py)
- [modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py](modelscope/trainers/multi_modal/ofa/ofa_trainer_utils.py)
- [modelscope/utils/chinese_utils.py](modelscope/utils/chinese_utils.py)
- [requirements/multi-modal.txt](requirements/multi-modal.txt)
- [tests/pipelines/test_ofa_tasks.py](tests/pipelines/test_ofa_tasks.py)
- [tests/trainers/test_finetune_mplug.py](tests/trainers/test_finetune_mplug.py)
- [tests/trainers/test_finetune_text_generation.py](tests/trainers/test_finetune_text_generation.py)
- [tests/trainers/test_ofa_trainer.py](tests/trainers/test_ofa_trainer.py)

</details>



This document covers the multi-modal model architectures in ModelScope beyond OFA, including MPlug, HiTeA, CLIP, diffusion models, and other cross-modal architectures. These models support various tasks including visual question answering, image captioning, video understanding, text-to-image synthesis, and multi-modal embedding generation.

For information about OFA (One For All) models, see [OFA Models](#9.1).

## Architecture Overview

ModelScope provides several distinct multi-modal architectures, each optimized for different types of cross-modal tasks:

```mermaid
graph TB
    subgraph "Multi-Modal Architectures"
        MPlug["MPlugForAllTasks<br/>• VQA<br/>• Image Captioning<br/>• Image-Text Retrieval"]
        HiTeA["HiTeAForAllTasks<br/>• Video Captioning<br/>• Video QA"]
        CLIP["CLIPForMultiModalEmbedding<br/>• Multi-modal Similarity<br/>• Zero-shot Classification"]
        Diffusion["DiffusionForTextToImageSynthesis<br/>• Text-to-Image Generation<br/>• Custom Diffusion"]
        MplugOwl["MplugOwlForConditionalGeneration<br/>• Conversational AI<br/>• Multi-turn Dialog"]
    end
    
    subgraph "Supporting Components"
        Preprocessors["Multi-modal Preprocessors<br/>• MPlugPreprocessor<br/>• HiTeAPreprocessor<br/>• CLIPPreprocessor"]
        Pipelines["Task Pipelines<br/>• ImageCaptioningPipeline<br/>• VisualQuestionAnsweringPipeline<br/>• TextToImageSynthesisPipeline"]
    end
    
    subgraph "Additional Architectures"
        GEMM["GEMMForMultiModalEmbedding"]
        RLEG["RLEGForMultiModalEmbedding"] 
        TEAM["TEAMForMultiModalSimilarity"]
        VideoClip["VideoCLIPForMultiModalEmbedding"]
        VLDoc["VLDocForDocVLEmbedding"]
    end
    
    MPlug --> Preprocessors
    HiTeA --> Preprocessors
    CLIP --> Preprocessors
    Preprocessors --> Pipelines
```

Sources: [modelscope/models/multi_modal/__init__.py:1-60](), [modelscope/preprocessors/multi_modal.py:33-36]()

## MPlug Architecture

MPlug is a multi-modal pre-trained model that unifies vision and language understanding through a unified encoder-decoder architecture. The implementation centers around the `MPlugForAllTasks` class which supports multiple downstream tasks.

### Core Implementation

```mermaid
graph TD
    subgraph "MPlug Core Classes"
        MPlugForAllTasks["MPlugForAllTasks<br/>[mplug_for_all_tasks.py:21]"]
        MPlug["MPlug<br/>[modeling_mplug.py]"]
        MPlugConfig["MPlugConfig<br/>[configuration_mplug.py:29]"]
        MPlugPreprocessor["MPlugPreprocessor<br/>[multi_modal.py:343]"]
    end
    
    subgraph "Supported Tasks"
        VQA["Tasks.visual_question_answering"]
        ImageCap["Tasks.image_captioning"] 
        ImageTextRet["Tasks.image_text_retrieval"]
    end
    
    subgraph "Key Methods"
        Forward["forward(input: Dict[str, Tensor])"]
        FromPretrained["MPlug.from_pretrained()"]
        TrainMode["train/eval mode handling"]
    end
    
    MPlugForAllTasks --> MPlug
    MPlugForAllTasks --> MPlugConfig
    MPlugForAllTasks --> VQA
    MPlugForAllTasks --> ImageCap
    MPlugForAllTasks --> ImageTextRet
    
    MPlug --> Forward
    MPlug --> FromPretrained
    MPlugForAllTasks --> TrainMode
```

The `MPlugForAllTasks` class implements task-specific logic in its `forward` method:

- **Inference Mode**: Processes image and question inputs, returns decoded text or similarity scores
- **Training Mode**: Handles image, question, and answer inputs for fine-tuning
- **Evaluation Mode**: Generates sequences for metric computation

Sources: [modelscope/models/multi_modal/mplug_for_all_tasks.py:21-84](), [modelscope/models/multi_modal/mplug/modeling_mplug.py:1-50]()

### MPlug Preprocessor Pipeline

```mermaid
graph LR
    subgraph "MPlugPreprocessor Flow"
        Input["Raw Input<br/>• Image path/PIL<br/>• Text/Question"]
        ImageProc["Image Processing<br/>• patch_resize_transform<br/>• BICUBIC interpolation<br/>• Normalization"]
        TextProc["Text Processing<br/>• BertTokenizer<br/>• max_length=25<br/>• padding/truncation"]
        Output["Processed Output<br/>• image: Tensor<br/>• question: BatchEncoding"]
    end
    
    Input --> ImageProc
    Input --> TextProc
    ImageProc --> Output
    TextProc --> Output
```

The preprocessor handles both training and inference modes, with different tensor shaping for batch processing:

Sources: [modelscope/preprocessors/multi_modal.py:342-443]()

## HiTeA Architecture  

HiTeA (Hierarchical Temporal-Aware) extends MPlug for video understanding tasks. It processes video frames using temporal sampling and applies the same encoder-decoder paradigm to video-language tasks.

### Video Processing Pipeline

```mermaid
graph TD
    subgraph "HiTeAForAllTasks"
        HiTeAModel["HiTeAForAllTasks<br/>[mplug_for_all_tasks.py:89]"]
        HiTeA["HiTeA.from_pretrained()"]
        HiTeAConfig["HiTeAConfig"]
    end
    
    subgraph "Video Processing"
        VideoReader["decord.VideoReader"]
        FrameSampling["sample_frames()<br/>• Uniform sampling<br/>• num_frames intervals"]
        FrameTransform["patch_resize_transform<br/>• Per-frame processing"]
        VideoTensor["torch.stack(frames)"]
    end
    
    subgraph "Tasks"
        VideoCap["Tasks.video_captioning"]
        VideoQA["Tasks.video_question_answering"]
    end
    
    HiTeAModel --> HiTeA
    HiTeA --> VideoReader
    VideoReader --> FrameSampling
    FrameSampling --> FrameTransform
    FrameTransform --> VideoTensor
    
    HiTeAModel --> VideoCap
    HiTeAModel --> VideoQA
```

The `HiTeAPreprocessor` implements sophisticated video frame sampling:

```python
def sample_frames(self, num_frames: int, vlen: int) -> List[int]:
    acc_samples = min(num_frames, vlen)
    intervals = np.linspace(start=0, stop=vlen, num=acc_samples + 1).astype(int)
    ranges = [(intervals[i], intervals[i + 1] - 1) for i in range(len(intervals) - 1)]
    frame_indices = [(x[0] + x[1]) // 2 for x in ranges]
```

Sources: [modelscope/models/multi_modal/mplug_for_all_tasks.py:86-150](), [modelscope/preprocessors/multi_modal.py:517-653]()

## CLIP Architecture

CLIP (Contrastive Language-Image Pre-training) provides multi-modal embeddings for similarity computation and zero-shot classification tasks.

### CLIP Components

```mermaid
graph TB
    subgraph "CLIP Implementation"
        CLIPModel["CLIPForMultiModalEmbedding"]
        CLIPPreprocessor["CLIPPreprocessor<br/>[multi_modal.py:173]"]
        CLIPTokenizer["FullTokenizer<br/>• BERT-based tokenization"]
        ImageTransform["Image Transform Pipeline"]
    end
    
    subgraph "Input Processing"
        ImageInput["Image Input<br/>• PIL.Image or List[PIL.Image]"]
        TextInput["Text Input<br/>• str or List[str]"]
        Resolution["image_resolution<br/>• From vision_model_config.json"]
    end
    
    subgraph "Output"
        ImageEmbed["img: Tensor<br/>• Visual embeddings"]
        TextEmbed["text: Tensor<br/>• Text embeddings"]
    end
    
    CLIPPreprocessor --> CLIPTokenizer
    CLIPPreprocessor --> ImageTransform
    ImageInput --> ImageTransform
    TextInput --> CLIPTokenizer
    
    ImageTransform --> ImageEmbed
    CLIPTokenizer --> TextEmbed
```

The CLIP preprocessor supports both single and batch processing:

- **Image Processing**: Handles PIL images or lists, applies bicubic interpolation and normalization
- **Text Processing**: Uses BERT tokenizer with configurable context length (default 52)
- **Flexible Input Keys**: Configurable through `set_input_img_key()` and `set_input_text_key()`

Sources: [modelscope/preprocessors/multi_modal.py:171-340]()

## Diffusion Models

ModelScope supports various diffusion architectures for text-to-image synthesis, including custom diffusion training techniques.

### Diffusion Preprocessor

```mermaid
graph LR
    subgraph "DiffusionImageGenerationPreprocessor"
        Input["Input Data<br/>• Text prompts<br/>• Images (optional)"]
        TextPass["Text Pass-through<br/>• key.lower() = value"]
        ImageProc["Image Processing<br/>• load_image()<br/>• transform_input"]
        Transform["Transform Pipeline<br/>• Resize to resolution<br/>• CenterCrop/RandomCrop<br/>• ToTensor + Normalize"]
        Output["Processed Output<br/>• Text: str<br/>• Image: Tensor"]
    end
    
    Input --> TextPass
    Input --> ImageProc
    ImageProc --> Transform
    Transform --> Output
    TextPass --> Output
```

The diffusion preprocessor automatically detects image keys (ending with `:FILE` or in `image_keys`) and applies appropriate transforms:

Sources: [modelscope/preprocessors/multi_modal.py:39-80]()

## Other Multi-Modal Architectures

ModelScope includes several additional specialized architectures:

### Architecture Registry

| Model Class | Primary Tasks | Key Features |
|-------------|---------------|--------------|
| `GEMMForMultiModalEmbedding` | Generative multi-modal embedding | Generative approach to embeddings |
| `RLEGForMultiModalEmbedding` | Representation learning | Cross-modal representation learning |
| `TEAMForMultiModalSimilarity` | Multi-modal similarity | Specialized similarity computation |
| `VideoCLIPForMultiModalEmbedding` | Video-text embedding | Video understanding with CLIP |
| `VLDocForDocVLEmbedding` | Document understanding | Vision-language for documents |
| `ProSTForTVRetrieval` | Text-video retrieval | Temporal video retrieval |

### VLDoc Architecture

The `VLDocPreprocessor` handles document vision-language tasks with OCR integration:

```mermaid
graph TD
    subgraph "VLDoc Processing"
        DocInput["Document Input<br/>• images: List[str]<br/>• ocr_info_paths: List[str]"]
        OCRLoad["OCR Info Loading<br/>• JSON format<br/>• form field extraction"]
        Processor["VLDoc Processor<br/>• max_seq_length<br/>• max_block_num<br/>• OCR integration"]
        Output["Encodings<br/>• Multi-modal document representation"]
    end
    
    DocInput --> OCRLoad
    OCRLoad --> Processor
    Processor --> Output
```

Sources: [modelscope/models/multi_modal/__init__.py:29-49](), [modelscope/preprocessors/multi_modal.py:445-515]()

## Preprocessor System Architecture

The multi-modal preprocessor system provides a unified interface for different model architectures while maintaining model-specific processing logic.

### Preprocessor Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        BasePreprocessor["Preprocessor<br/>• Base interface"]
        MultiModalBase["Multi-modal base processing"]
    end
    
    subgraph "Model-Specific Preprocessors"
        MPlugPrep["MPlugPreprocessor<br/>• tokenizer_max_length<br/>• patch_resize_transform"]
        HiTeAPrep["HiTeAPreprocessor<br/>• video processing<br/>• frame sampling"]
        CLIPPrep["CLIPPreprocessor<br/>• dual-encoder processing<br/>• flexible input keys"]
        DiffusionPrep["DiffusionImageGenerationPreprocessor<br/>• image-text combination<br/>• key detection"]
        VLDocPrep["VLDocPreprocessor<br/>• OCR integration<br/>• document layout"]
        MplugOwlPrep["MplugOwlPreprocessor<br/>• conversational format<br/>• media token handling"]
    end
    
    BasePreprocessor --> MultiModalBase
    MultiModalBase --> MPlugPrep
    MultiModalBase --> HiTeAPrep
    MultiModalBase --> CLIPPrep
    MultiModalBase --> DiffusionPrep
    MultiModalBase --> VLDocPrep
    MultiModalBase --> MplugOwlPrep
```

### Common Processing Patterns

All multi-modal preprocessors follow similar patterns:

1. **Mode Handling**: Support for `ModeKeys.TRAIN`, `ModeKeys.EVAL`, and `ModeKeys.INFERENCE`
2. **Image Processing**: Consistent use of torchvision transforms with model-specific parameters
3. **Text Tokenization**: Model-appropriate tokenizers (BERT, LLaMA, etc.)
4. **Tensor Preparation**: Proper batching and device placement

Sources: [modelscope/preprocessors/multi_modal.py:1-811]()

## Task Coverage and Model Selection

ModelScope's multi-modal architectures provide comprehensive coverage across different task categories:

### Task-to-Architecture Mapping

```mermaid
graph LR
    subgraph "Vision-Language Tasks"
        VQA["Visual Question Answering"]
        ImageCap["Image Captioning"]
        VisualGround["Visual Grounding"]
        VisualEntail["Visual Entailment"]
    end
    
    subgraph "Video-Language Tasks"  
        VideoCap["Video Captioning"]
        VideoQA["Video Question Answering"]
        VideoRetrieval["Text-Video Retrieval"]
    end
    
    subgraph "Generation Tasks"
        TextToImage["Text-to-Image Synthesis"]
        ImageToText["Image-to-Text Generation"]
    end
    
    subgraph "Embedding Tasks"
        MultiModalEmbed["Multi-modal Embedding"]
        Similarity["Cross-modal Similarity"]
        ZeroShot["Zero-shot Classification"]
    end
    
    VQA --> MPlugArch["MPlug"]
    ImageCap --> MPlugArch
    VideoCap --> HiTeAArch["HiTeA"]
    VideoQA --> HiTeAArch
    MultiModalEmbed --> CLIPArch["CLIP"]
    Similarity --> CLIPArch
    TextToImage --> DiffusionArch["Diffusion"]
```

The architecture selection is handled automatically through the registry system, with task-specific model loading in pipelines and preprocessor instantiation.

Sources: [modelscope/pipelines/multi_modal/__init__.py:31-59](), [requirements/multi-modal.txt:1-33]()

---

# Page: Tools and Infrastructure

# Tools and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [docker/Dockerfile.extra_install](docker/Dockerfile.extra_install)
- [docker/Dockerfile.ubuntu](docker/Dockerfile.ubuntu)
- [docker/Dockerfile.ubuntu_base](docker/Dockerfile.ubuntu_base)
- [docker/build_image.py](docker/build_image.py)
- [docker/install.sh](docker/install.sh)
- [docker/install_cpu.sh](docker/install_cpu.sh)
- [docker/rcfiles/ubuntu2204.aliyun](docker/rcfiles/ubuntu2204.aliyun)
- [docker/scripts/install_apex.sh](docker/scripts/install_apex.sh)
- [docker/scripts/install_colmap.sh](docker/scripts/install_colmap.sh)
- [docker/scripts/install_pytorch3d_nvdiffrast.sh](docker/scripts/install_pytorch3d_nvdiffrast.sh)
- [docker/scripts/install_tiny_cuda_nn.sh](docker/scripts/install_tiny_cuda_nn.sh)
- [docker/scripts/modelscope_env_init.sh](docker/scripts/modelscope_env_init.sh)
- [docs/source/command.md](docs/source/command.md)
- [modelscope/cli/cli.py](modelscope/cli/cli.py)
- [modelscope/cli/download.py](modelscope/cli/download.py)
- [modelscope/cli/scancache.py](modelscope/cli/scancache.py)
- [modelscope/cli/upload.py](modelscope/cli/upload.py)
- [modelscope/hub/api.py](modelscope/hub/api.py)
- [modelscope/hub/cache_manager.py](modelscope/hub/cache_manager.py)
- [modelscope/hub/constants.py](modelscope/hub/constants.py)
- [modelscope/hub/errors.py](modelscope/hub/errors.py)
- [modelscope/hub/file_download.py](modelscope/hub/file_download.py)
- [modelscope/hub/snapshot_download.py](modelscope/hub/snapshot_download.py)
- [modelscope/hub/utils/caching.py](modelscope/hub/utils/caching.py)
- [modelscope/hub/utils/utils.py](modelscope/hub/utils/utils.py)
- [modelscope/models/cv/referring_video_object_segmentation/utils/postprocessing.py](modelscope/models/cv/referring_video_object_segmentation/utils/postprocessing.py)
- [modelscope/msdatasets/utils/__init__.py](modelscope/msdatasets/utils/__init__.py)
- [modelscope/utils/pre_compile.py](modelscope/utils/pre_compile.py)
- [requirements/audio/audio_kws.txt](requirements/audio/audio_kws.txt)
- [requirements/audio/audio_signal.txt](requirements/audio/audio_signal.txt)
- [requirements/audio/audio_tts.txt](requirements/audio/audio_tts.txt)
- [tests/cli/test_download_cmd.py](tests/cli/test_download_cmd.py)
- [tests/cli/test_scancache_cmd.py](tests/cli/test_scancache_cmd.py)
- [tests/fileio/test_file.py](tests/fileio/test_file.py)
- [tests/hub/test_hub_retry.py](tests/hub/test_hub_retry.py)
- [tests/hub/test_hub_scan_cache.py](tests/hub/test_hub_scan_cache.py)

</details>



This document covers the development tools, command-line utilities, containerization infrastructure, and cache management systems that support ModelScope's core functionality. For information about the core framework components like pipelines and registries, see [Core Framework](#2). For deployment and production considerations, see [Docker Containers and Deployment](#10.3).

## Overview

ModelScope provides a comprehensive suite of tools and infrastructure components that facilitate development, deployment, and management of AI models. The infrastructure includes a command-line interface for common operations, Docker containerization for consistent environments, sophisticated caching mechanisms for efficient model storage, and plugin systems for extensibility.

## Command Line Interface

ModelScope's CLI provides a unified interface for model and dataset operations, accessible through the `modelscope` command. The CLI architecture follows a plugin-based design where each command is implemented as a separate module.

### CLI Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        CLI["cli.py<br/>run_cmd()"]
    end
    
    subgraph "Command Modules"
        DownloadCMD["download.py<br/>DownloadCMD"]
        UploadCMD["upload.py<br/>UploadCMD"] 
        LoginCMD["login.py<br/>LoginCMD"]
        PipelineCMD["pipeline.py<br/>PipelineCMD"]
        ServerCMD["server.py<br/>ServerCMD"]
        ScanCacheCMD["scancache.py<br/>ScanCacheCMD"]
        ClearCacheCMD["clearcache.py<br/>ClearCacheCMD"]
        PluginsCMD["plugins.py<br/>PluginsCMD"]
    end
    
    subgraph "Core Services"
        HubApi["HubApi<br/>api.py"]
        SnapshotDownload["snapshot_download()<br/>snapshot_download.py"]
        CacheManager["scan_cache_dir()<br/>cache_manager.py"]
    end
    
    CLI --> DownloadCMD
    CLI --> UploadCMD
    CLI --> LoginCMD
    CLI --> PipelineCMD
    CLI --> ServerCMD
    CLI --> ScanCacheCMD
    CLI --> ClearCacheCMD
    CLI --> PluginsCMD
    
    DownloadCMD --> HubApi
    DownloadCMD --> SnapshotDownload
    UploadCMD --> HubApi
    ScanCacheCMD --> CacheManager
    
    style CLI fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style HubApi fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

**CLI Command Dispatch System**

The main CLI entry point uses Python's `argparse` with subparsers to route commands to their respective handlers. Each command module implements a `CLICommand` base class and defines its argument structure.

Sources: [modelscope/cli/cli.py:22-48](), [modelscope/cli/base.py](), [modelscope/cli/download.py:22-27]()

### Core CLI Commands

| Command | Purpose | Key Files |
|---------|---------|-----------|
| `download` | Download models/datasets from ModelScope Hub | `download.py`, `snapshot_download.py` |
| `upload` | Upload models/datasets to ModelScope Hub | `upload.py`, `api.py` |
| `login` | Authenticate with ModelScope Hub | `login.py` |
| `scan-cache` | Scan and analyze local cache directory | `scancache.py`, `cache_manager.py` |
| `pipeline` | Execute pipelines from command line | `pipeline.py` |
| `server` | Start ModelScope server instance | `server.py` |

### Download Command Implementation

The download command supports both individual file downloads and full repository snapshots with sophisticated filtering and parallel download capabilities.

```mermaid
graph LR
    subgraph "Download Command Flow"
        DownloadArgs["Download Arguments<br/>--model, --dataset<br/>--include, --exclude<br/>--cache_dir, --local_dir"]
        
        FileCheck["File Selection<br/>Single file vs Multiple files<br/>vs Full repo"]
        
        ModelDownload["model_file_download()<br/>file_download.py"]
        SnapshotDownload["snapshot_download()<br/>snapshot_download.py"]
        DatasetDownload["dataset_snapshot_download()<br/>snapshot_download.py"]
        
        HubApiCall["HubApi Operations<br/>get_model_files()<br/>get_dataset_files()"]
        ParallelDownload["Parallel Download<br/>thread_executor<br/>max_workers config"]
    end
    
    DownloadArgs --> FileCheck
    FileCheck -->|"Single file"| ModelDownload
    FileCheck -->|"Multiple/All files"| SnapshotDownload
    FileCheck -->|"Dataset"| DatasetDownload
    
    ModelDownload --> HubApiCall
    SnapshotDownload --> HubApiCall
    DatasetDownload --> HubApiCall
    
    HubApiCall --> ParallelDownload
    
    style DownloadArgs fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style ParallelDownload fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

Sources: [modelscope/cli/download.py:108-196](), [modelscope/hub/snapshot_download.py:33-105](), [modelscope/hub/file_download.py:42-98]()

## Docker Infrastructure

ModelScope provides a comprehensive Docker infrastructure supporting multiple environments and use cases, from development to production deployment. The build system creates specialized images for different scenarios including CPU-only, GPU-accelerated, LLM-focused, and Swift integration environments.

### Docker Build Architecture

```mermaid
graph TB
    subgraph "Build System"
        BuildScript["build_image.py<br/>Builder Classes"]
        BuildArgs["Build Arguments<br/>--image_type<br/>--cuda_version<br/>--python_version"]
    end
    
    subgraph "Base Images"
        BaseCPU["BaseCPUImageBuilder<br/>Ubuntu + Python + PyTorch CPU"]
        BaseGPU["BaseGPUImageBuilder<br/>CUDA + Python + PyTorch GPU"]
    end
    
    subgraph "Application Images"
        CPU["CPUImageBuilder<br/>ModelScope + MS-Swift<br/>CPU optimized"]
        GPU["GPUImageBuilder<br/>ModelScope + CV/NLP deps<br/>GPU optimized"]
        LLM["LLMImageBuilder<br/>VLLM + LMDeploy<br/>LLM inference focus"]
        Swift["SwiftImageBuilder<br/>MS-Swift + Megatron<br/>Training focus"]
    end
    
    subgraph "Dockerfiles"
        UbuntuBase["Dockerfile.ubuntu_base<br/>Base system setup"]
        Ubuntu["Dockerfile.ubuntu<br/>ModelScope installation"]
        ExtraInstall["Dockerfile.extra_install<br/>Additional components"]
    end
    
    BuildScript --> BuildArgs
    BuildArgs --> BaseCPU
    BuildArgs --> BaseGPU
    
    BaseCPU --> CPU
    BaseGPU --> GPU
    BaseGPU --> LLM
    BaseGPU --> Swift
    
    CPU --> Ubuntu
    GPU --> Ubuntu
    LLM --> Ubuntu
    Swift --> Ubuntu
    
    Ubuntu --> UbuntuBase
    LLM --> ExtraInstall
    Swift --> ExtraInstall
    
    style BuildScript fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style GPU fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

### Image Types and Configurations

The Docker build system supports multiple image types, each optimized for specific use cases:

| Image Type | Base | Key Components | Use Case |
|------------|------|----------------|----------|
| `base_cpu` | Ubuntu 22.04 | Python, PyTorch CPU | Development base |
| `base_gpu` | CUDA 12.1+ | Python, PyTorch GPU, CUDA toolkit | GPU development base |
| `cpu` | base_cpu | ModelScope, MS-Swift, CPU deps | CPU inference/training |
| `gpu` | base_gpu | ModelScope, CV/NLP libs, GPU deps | Full GPU capabilities |
| `llm` | CUDA 12.4+ | VLLM, LMDeploy, Flash Attention | LLM inference optimization |
| `swift` | CUDA 12.4+ | MS-Swift, Megatron, DeepSpeed | Large model training |

Sources: [docker/build_image.py:89-434](), [docker/Dockerfile.ubuntu:1-103](), [docker/Dockerfile.ubuntu_base:1-217]()

### Environment Setup and Dependencies

The Docker infrastructure includes comprehensive environment setup with optimized dependency management:

```mermaid
graph LR
    subgraph "Dependency Installation"
        Framework["Framework Dependencies<br/>requirements/framework.txt<br/>Core ModelScope deps"]
        
        Domain["Domain-Specific<br/>requirements/cv.txt<br/>requirements/nlp.txt<br/>requirements/audio.txt"]
        
        Specialized["Specialized Tools<br/>VLLM, LMDeploy<br/>Flash Attention<br/>AutoGPTQ"]
    end
    
    subgraph "System Setup"
        Python["Python Installation<br/>Source compilation<br/>Optimized builds"]
        
        CUDA["CUDA Environment<br/>Toolkit setup<br/>Architecture targeting"]
        
        System["System Packages<br/>Git LFS, build tools<br/>Audio/video libs"]
    end
    
    subgraph "Optimization Layers"
        Compilation["Compilation Flags<br/>TORCH_CUDA_ARCH_LIST<br/>Multi-arch support"]
        
        Cache["Package Caching<br/>pip cache purge<br/>Minimal image size"]
    end
    
    Framework --> Python
    Domain --> CUDA
    Specialized --> System
    
    Python --> Compilation
    CUDA --> Compilation
    System --> Cache
    
    style Framework fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style CUDA fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

Sources: [docker/Dockerfile.ubuntu:22-89](), [docker/install.sh:1-29](), [docker/scripts/install_apex.sh:1-8]()

## Hub API and File Management

The Hub API provides the core infrastructure for interacting with ModelScope's model and dataset repositories. It handles authentication, file operations, version management, and distributed downloading with comprehensive error handling and retry mechanisms.

### Hub API Architecture

```mermaid
graph TB
    subgraph "Hub API Core"
        HubApi["HubApi Class<br/>api.py"]
        Config["ModelScopeConfig<br/>Token & cookie management"]
        Session["HTTP Session<br/>Retry logic & timeouts"]
    end
    
    subgraph "Authentication System"
        Login["login()<br/>Access token exchange"]
        Cookies["Cookie Management<br/>Session persistence"]
        TokenValidation["Token Validation<br/>Endpoint resolution"]
    end
    
    subgraph "Repository Operations"
        ModelOps["Model Operations<br/>create_model()<br/>delete_model()<br/>get_model()"]
        FileOps["File Operations<br/>get_model_files()<br/>upload_file()<br/>upload_folder()"]
        VersionOps["Version Management<br/>get_valid_revision()<br/>list_model_revisions()"]
    end
    
    subgraph "Download System"
        SnapshotDL["Snapshot Download<br/>snapshot_download.py<br/>Full repo downloads"]
        FileDL["File Download<br/>file_download.py<br/>Individual files"]
        ParallelDL["Parallel Downloads<br/>thread_executor<br/>chunk-based transfers"]
    end
    
    HubApi --> Config
    HubApi --> Session
    
    Config --> Login
    Login --> Cookies
    Cookies --> TokenValidation
    
    HubApi --> ModelOps
    HubApi --> FileOps
    HubApi --> VersionOps
    
    FileOps --> SnapshotDL
    FileOps --> FileDL
    FileDL --> ParallelDL
    
    style HubApi fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style ParallelDL fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

### File Download Implementation

ModelScope implements sophisticated download mechanisms with parallel processing, resume capability, and integrity verification:

```mermaid
graph LR
    subgraph "Download Strategy Selection"
        SizeCheck["File Size Check<br/>PARALLEL_DOWNLOAD_THRESHOLD_MB"]
        ParallelCheck["Parallel Decision<br/>MODELSCOPE_DOWNLOAD_PARALLELS"]
    end
    
    subgraph "Parallel Download"
        ChunkSplit["Chunk Splitting<br/>160MB per chunk<br/>Range requests"]
        Workers["Worker Threads<br/>ThreadPoolExecutor<br/>Retry per chunk"]
        ChunkMerge["Chunk Merging<br/>Sequential assembly<br/>Hash validation"]
    end
    
    subgraph "Single Download"
        Resume["Resume Support<br/>Range: bytes=offset-end<br/>Partial content handling"]
        Integrity["Integrity Check<br/>SHA256 verification<br/>Real-time hashing"]
    end
    
    subgraph "Error Handling"
        RetryLogic["Retry Mechanism<br/>Exponential backoff<br/>5 retry attempts"]
        Timeout["Timeout Handling<br/>60s per request<br/>Connection pooling"]
    end
    
    SizeCheck -->|">500MB"| ParallelCheck
    SizeCheck -->|"<500MB"| Resume
    
    ParallelCheck --> ChunkSplit
    ChunkSplit --> Workers
    Workers --> ChunkMerge
    
    Resume --> Integrity
    
    Workers --> RetryLogic
    Resume --> RetryLogic
    RetryLogic --> Timeout
    
    style ChunkSplit fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style RetryLogic fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

Sources: [modelscope/hub/file_download.py:434-484](), [modelscope/hub/file_download.py:486-590](), [modelscope/hub/constants.py:10-27]()

## Cache Management System

ModelScope implements a sophisticated caching system that optimizes storage, tracks file metadata, and provides comprehensive cache analysis capabilities. The cache system is essential for efficient model reuse and storage management.

### Cache Architecture

```mermaid
graph TB
    subgraph "Cache Structure"
        CacheRoot["Cache Root Directory<br/>~/.cache/modelscope/hub"]
        ModelDirs["Model Directories<br/>owner/model_name/<br/>Organized by repository"]
        Files["Cached Files<br/>Original file structure<br/>preserved"]
    end
    
    subgraph "Cache Metadata"
        KeyFile[".msc File<br/>Pickled file index<br/>Revision tracking"]
        ModelMeta[".mdl File<br/>Model metadata<br/>Owner/name info"]
        VersionFile[".mv File<br/>Version information<br/>Revision details"]
    end
    
    subgraph "Cache Operations"
        FileSystemCache["FileSystemCache<br/>Base cache interface"]
        ModelFileSystemCache["ModelFileSystemCache<br/>Model-specific caching"]
        CacheManager["CacheManager<br/>scan_cache_dir()<br/>Cache analysis"]
    end
    
    subgraph "Cache Analysis"
        ScanResults["CacheInfo<br/>Repository listing<br/>Size calculations"]
        FileInfo["CachedFileInfo<br/>Individual file metadata<br/>Access times"]
        RevisionInfo["CachedRevisionInfo<br/>Revision-level data<br/>Snapshot information"]
    end
    
    CacheRoot --> ModelDirs
    ModelDirs --> Files
    
    Files --> KeyFile
    Files --> ModelMeta
    Files --> VersionFile
    
    KeyFile --> FileSystemCache
    ModelMeta --> ModelFileSystemCache
    VersionFile --> ModelFileSystemCache
    
    ModelFileSystemCache --> CacheManager
    
    CacheManager --> ScanResults
    ScanResults --> FileInfo
    ScanResults --> RevisionInfo
    
    style CacheRoot fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style CacheManager fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

### Cache Management Operations

The cache system provides comprehensive management capabilities including integrity checking, space analysis, and cleanup operations:

| Operation | Implementation | Purpose |
|-----------|----------------|---------|
| **File Existence Check** | `ModelFileSystemCache.exists()` | Verify cached file validity with hash |
| **Cache Scanning** | `scan_cache_dir()` | Analyze cache contents and size |
| **File Retrieval** | `get_file_by_path()` | Locate cached files by repository path |
| **Cache Cleanup** | `clear_cache()` | Remove cache contents |
| **Integrity Validation** | SHA256 hash comparison | Ensure file corruption detection |

### Cache File Organization

```mermaid
graph LR
    subgraph "Cache Directory Structure"
        Root["~/.cache/modelscope/hub/"]
        
        Owner1["owner1/"]
        Owner2["owner2/"]
        
        Model1["model1/"]
        Model2["model2/"]
        
        Files1["config.json<br/>pytorch_model.bin<br/>tokenizer.json"]
        Meta1[".msc (file index)<br/>.mdl (model meta)<br/>.mv (version info)"]
        
        Files2["README.md<br/>model.safetensors<br/>generation_config.json"]
        Meta2[".msc<br/>.mdl<br/>.mv"]
    end
    
    Root --> Owner1
    Root --> Owner2
    
    Owner1 --> Model1
    Owner1 --> Model2
    
    Model1 --> Files1
    Model1 --> Meta1
    
    Model2 --> Files2
    Model2 --> Meta2
    
    style Root fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style Meta1 fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

Sources: [modelscope/hub/utils/caching.py:120-339](), [modelscope/hub/cache_manager.py:22-284](), [modelscope/cli/scancache.py:24-65]()

## Plugin System and Extensions

ModelScope supports extensibility through a plugin system that allows dynamic loading of custom components and integrations. The plugin architecture enables third-party developers to extend ModelScope's capabilities without modifying core code.

### Plugin Architecture

The plugin system leverages Python's dynamic import capabilities and ModelScope's registry system to enable runtime component discovery and loading.

```mermaid
graph TB
    subgraph "Plugin Discovery"
        PluginsCMD["PluginsCMD<br/>CLI plugin management"]
        ModuleScanning["Dynamic Module Loading<br/>AST-based discovery"]
        Registry["Component Registry<br/>PIPELINES, MODELS<br/>registration"]
    end
    
    subgraph "Plugin Types"
        PipelinePlugins["Pipeline Plugins<br/>Custom task implementations<br/>@PIPELINES.register_module()"]
        ModelPlugins["Model Plugins<br/>Custom architectures<br/>@MODELS.register_module()"]
        PreprocessorPlugins["Preprocessor Plugins<br/>Data transformation<br/>@PREPROCESSORS.register_module()"]
    end
    
    subgraph "Plugin Integration"
        DynamicLoading["Dynamic Loading<br/>Runtime import<br/>Decorator processing"]
        ConfigMerging["Configuration Merging<br/>Plugin configs<br/>Default overrides"]
        RuntimeRegistration["Runtime Registration<br/>Component availability<br/>Factory patterns"]
    end
    
    PluginsCMD --> ModuleScanning
    ModuleScanning --> Registry
    
    Registry --> PipelinePlugins
    Registry --> ModelPlugins
    Registry --> PreprocessorPlugins
    
    PipelinePlugins --> DynamicLoading
    ModelPlugins --> DynamicLoading
    PreprocessorPlugins --> DynamicLoading
    
    DynamicLoading --> ConfigMerging
    ConfigMerging --> RuntimeRegistration
    
    style Registry fill:#e1f5fe,stroke:#01579b,stroke-width:3px
    style DynamicLoading fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

Sources: [modelscope/cli/plugins.py](), [modelscope/utils/registry.py](), [modelscope/utils/ast_utils.py]()

## Error Handling and Monitoring

ModelScope implements comprehensive error handling and monitoring across its infrastructure components, ensuring robust operation and helpful diagnostics.

### Error Handling Strategy

```mermaid
graph LR
    subgraph "Error Categories"
        NetworkErrors["Network Errors<br/>HTTPError, TimeoutError<br/>Connection failures"]
        AuthErrors["Authentication Errors<br/>NotLoginException<br/>Invalid tokens"]
        FileErrors["File Errors<br/>FileDownloadError<br/>FileIntegrityError"]
        CacheErrors["Cache Errors<br/>CacheNotFound<br/>CorruptedCacheException"]
    end
    
    subgraph "Error Handling"
        RetryMech["Retry Mechanisms<br/>Exponential backoff<br/>Max retry limits"]
        Fallback["Fallback Strategies<br/>Alternative endpoints<br/>Local cache usage"]
        UserFeedback["User Feedback<br/>Progress bars<br/>Error messages"]
    end
    
    subgraph "Monitoring"
        Logging["Structured Logging<br/>Logger hierarchy<br/>Level-based filtering"]
        RequestTracking["Request Tracking<br/>X-Request-ID headers<br/>Operation correlation"]
        Metrics["Operation Metrics<br/>Download speeds<br/>Success rates"]
    end
    
    NetworkErrors --> RetryMech
    AuthErrors --> Fallback
    FileErrors --> UserFeedback
    CacheErrors --> UserFeedback
    
    RetryMech --> Logging
    Fallback --> RequestTracking
    UserFeedback --> Metrics
    
    style RetryMech fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    style Logging fill:#fff3e0,stroke:#e65100,stroke-width:2px
```

Sources: [modelscope/hub/errors.py:17-221](), [modelscope/hub/api.py:106-124](), [modelscope/utils/logger.py]()

The ModelScope tools and infrastructure provide a robust foundation for AI model development and deployment, with sophisticated caching, comprehensive CLI tools, flexible containerization, and extensible plugin architecture that enables efficient workflows from development to production.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/command.md](docs/source/command.md)
- [modelscope/cli/cli.py](modelscope/cli/cli.py)
- [modelscope/cli/download.py](modelscope/cli/download.py)
- [modelscope/cli/scancache.py](modelscope/cli/scancache.py)
- [modelscope/cli/upload.py](modelscope/cli/upload.py)
- [modelscope/hub/api.py](modelscope/hub/api.py)
- [modelscope/hub/cache_manager.py](modelscope/hub/cache_manager.py)
- [modelscope/hub/constants.py](modelscope/hub/constants.py)
- [modelscope/hub/errors.py](modelscope/hub/errors.py)
- [modelscope/hub/file_download.py](modelscope/hub/file_download.py)
- [modelscope/hub/snapshot_download.py](modelscope/hub/snapshot_download.py)
- [modelscope/hub/utils/caching.py](modelscope/hub/utils/caching.py)
- [modelscope/hub/utils/utils.py](modelscope/hub/utils/utils.py)
- [modelscope/msdatasets/utils/__init__.py](modelscope/msdatasets/utils/__init__.py)
- [tests/cli/test_download_cmd.py](tests/cli/test_download_cmd.py)
- [tests/cli/test_scancache_cmd.py](tests/cli/test_scancache_cmd.py)
- [tests/fileio/test_file.py](tests/fileio/test_file.py)
- [tests/hub/test_hub_retry.py](tests/hub/test_hub_retry.py)
- [tests/hub/test_hub_scan_cache.py](tests/hub/test_hub_scan_cache.py)

</details>



The ModelScope Command Line Interface (CLI) provides a unified interface for interacting with ModelScope Hub from the command line, enabling users to download models and datasets, upload content, manage authentication, and perform cache operations. The CLI is built as a modular system of subcommands that leverage the underlying Hub API infrastructure.

For information about the Hub API that powers these CLI commands, see [ModelScope Hub](#3). For details about the caching system used by CLI operations, see [Model Download and Caching](#3.1).

## CLI Architecture Overview

The CLI is structured as a main command dispatcher with pluggable subcommands, each implementing specific functionality for interacting with ModelScope Hub.

### Command Registration and Entry Point

```mermaid
graph TD
    run_cmd["run_cmd()"] --> parser["ArgumentParser creation"]
    parser --> subparsers["Subparsers creation"]
    subparsers --> DownloadCMD["DownloadCMD.define_args()"]
    subparsers --> UploadCMD["UploadCMD.define_args()"]
    subparsers --> LoginCMD["LoginCMD.define_args()"]
    subparsers --> ScanCacheCMD["ScanCacheCMD.define_args()"]
    subparsers --> ClearCacheCMD["ClearCacheCMD.define_args()"]
    subparsers --> others["Other Commands..."]
    
    DownloadCMD --> args_parse["args.func(args)"]
    UploadCMD --> args_parse
    LoginCMD --> args_parse
    ScanCacheCMD --> args_parse
    ClearCacheCMD --> args_parse
    others --> args_parse
    
    args_parse --> execute["cmd.execute()"]
```

The CLI entry point in [modelscope/cli/cli.py:22-48]() creates an argument parser and registers all available commands as subparsers. Each command implements the `CLICommand` base class and defines its own argument structure.

Sources: [modelscope/cli/cli.py:22-48](), [modelscope/cli/base.py]()

### Command Class Hierarchy

```mermaid
graph TD
    CLICommand["CLICommand (Base)"] --> DownloadCMD["DownloadCMD"]
    CLICommand --> UploadCMD["UploadCMD"]
    CLICommand --> LoginCMD["LoginCMD"]
    CLICommand --> ScanCacheCMD["ScanCacheCMD"]
    CLICommand --> ClearCacheCMD["ClearCacheCMD"]
    CLICommand --> others["ModelCardCMD, PipelineCMD, etc."]
    
    DownloadCMD --> define_args1["@staticmethod define_args()"]
    DownloadCMD --> execute1["execute()"]
    DownloadCMD --> subparser_func1["subparser_func()"]
    
    UploadCMD --> define_args2["@staticmethod define_args()"]
    UploadCMD --> execute2["execute()"]
    UploadCMD --> subparser_func2["subparser_func()"]
```

Each command follows a consistent pattern with static argument definition, instance creation via `subparser_func()`, and execution through the `execute()` method.

Sources: [modelscope/cli/base.py](), [modelscope/cli/download.py:16-26](), [modelscope/cli/upload.py:11-22]()

## Download Command Implementation

The download command is one of the most complex CLI operations, supporting both individual file downloads and full repository snapshots.

### Download Command Flow

```mermaid
graph TD
    DownloadCMD_execute["DownloadCMD.execute()"] --> validate_args["Validate model/dataset args"]
    validate_args --> check_token["Check token and create cookies"]
    check_token --> determine_type["Determine download type"]
    
    determine_type --> single_file["Single file download"]
    determine_type --> multiple_files["Multiple specific files"]
    determine_type --> full_repo["Full repository download"]
    
    single_file --> model_file_download["model_file_download()"]
    multiple_files --> snapshot_download1["snapshot_download() with allow_file_pattern"]
    full_repo --> snapshot_download2["snapshot_download() with filters"]
    
    model_file_download --> _repo_file_download["_repo_file_download()"]
    snapshot_download1 --> _snapshot_download["_snapshot_download()"]
    snapshot_download2 --> _snapshot_download
    
    _repo_file_download --> HubApi["HubApi operations"]
    _snapshot_download --> HubApi
```

The download command in [modelscope/cli/download.py:108-196]() handles three distinct download scenarios: single files, multiple specific files, and full repository downloads with optional filtering.

Sources: [modelscope/cli/download.py:108-196](), [modelscope/hub/file_download.py:42-98](), [modelscope/hub/snapshot_download.py:33-50]()

### Download Pipeline Integration

```mermaid
graph LR
    CLI_Args["CLI Arguments"] --> convert_patterns["convert_patterns()"]
    convert_patterns --> snapshot_download["snapshot_download()"]
    snapshot_download --> _snapshot_download["_snapshot_download()"]
    
    _snapshot_download --> HubApi_get_files["HubApi.get_model_files()"]
    _snapshot_download --> filter_files["File pattern filtering"]
    _snapshot_download --> download_file_lists["_download_file_lists()"]
    
    download_file_lists --> thread_executor["@thread_executor"]
    thread_executor --> download_single_file["_download_single_file()"]
    download_single_file --> ModelFileSystemCache["ModelFileSystemCache"]
```

The download system uses the Hub API to retrieve file listings, applies pattern-based filtering, and leverages multi-threaded downloads with caching integration.

Sources: [modelscope/hub/snapshot_download.py:244-416](), [modelscope/hub/snapshot_download.py:476-586](), [modelscope/hub/utils/caching.py:120-339]()

## Upload Command Implementation

The upload command handles both individual files and directory uploads to ModelScope Hub.

### Upload Command Workflow

```mermaid
graph TD
    UploadCMD_execute["UploadCMD.execute()"] --> validate_repo_id["Validate repo_id format"]
    validate_repo_id --> determine_paths["Determine local_path and path_in_repo"]
    determine_paths --> auth_check["Check authentication cookies"]
    
    auth_check --> is_file["os.path.isfile(local_path)"]
    auth_check --> is_dir["os.path.isdir(local_path)"]
    
    is_file --> upload_file["HubApi.upload_file()"]
    is_dir --> upload_folder["HubApi.upload_folder()"]
    
    upload_file --> file_params["File upload parameters"]
    upload_folder --> folder_params["Folder upload with patterns"]
    
    file_params --> HubApi_operations["HubApi file operations"]
    folder_params --> HubApi_operations
```

The upload command in [modelscope/cli/upload.py:98-181]() determines the upload type and delegates to appropriate HubApi methods with authentication and pattern filtering.

Sources: [modelscope/cli/upload.py:98-181](), [modelscope/hub/api.py:456-599]()

## Authentication and Session Management

### Login Command and Token Management

```mermaid
graph TD
    LoginCMD["LoginCMD"] --> token_input["Access token input"]
    token_input --> HubApi_login["HubApi.login()"]
    HubApi_login --> session_post["Session POST /api/v1/login"]
    session_post --> validate_response["Validate response"]
    
    validate_response --> save_token["ModelScopeConfig.save_token()"]
    validate_response --> save_cookies["ModelScopeConfig.save_cookies()"]
    validate_response --> save_user_info["ModelScopeConfig.save_user_info()"]
    
    save_token --> credentials_file[".modelscope/credentials"]
    save_cookies --> credentials_file
    save_user_info --> credentials_file
```

The login system in [modelscope/hub/api.py:136-183]() exchanges access tokens for session cookies and stores them locally for subsequent CLI operations.

Sources: [modelscope/hub/api.py:136-183](), [modelscope/hub/constants.py:18-20]()

## Cache Management Commands

### Scan Cache Command

The scan cache command provides detailed information about the local ModelScope cache structure.

```mermaid
graph TD
    ScanCacheCMD["ScanCacheCMD.execute()"] --> scan_cache_dir["scan_cache_dir()"]
    scan_cache_dir --> get_cache_dir["get_modelscope_cache_dir()"]
    get_cache_dir --> scan_models["Scan models/ directory"]
    get_cache_dir --> scan_datasets["Scan datasets/ directory"]
    
    scan_models --> process_repo["Process each repo"]
    scan_datasets --> process_repo
    process_repo --> ModelFileSystemCache_load["ModelFileSystemCache.load_cache()"]
    ModelFileSystemCache_load --> CachedRepoInfo["Create CachedRepoInfo"]
    
    CachedRepoInfo --> ModelScopeCacheInfo["Aggregate ModelScopeCacheInfo"]
    ModelScopeCacheInfo --> export_table["export_as_table()"]
```

The scan cache functionality in [modelscope/cli/scancache.py:47-65]() and [modelscope/hub/cache_manager.py:291-435]() traverses the cache directory structure and provides detailed reports on cached repositories.

Sources: [modelscope/cli/scancache.py:47-65](), [modelscope/hub/cache_manager.py:291-435](), [modelscope/hub/utils/caching.py:120-339]()

## Hub API Integration

### CLI-to-HubApi Communication Pattern

```mermaid
graph LR
    CLI_Commands["CLI Commands"] --> HubApi_instance["HubApi()"]
    HubApi_instance --> session_config["Session configuration"]
    session_config --> retry_config["Retry configuration"]
    retry_config --> timeout_config["Timeout configuration"]
    
    HubApi_instance --> get_model_files["get_model_files()"]
    HubApi_instance --> upload_file["upload_file()"]
    HubApi_instance --> create_model["create_model()"]
    HubApi_instance --> login["login()"]
    
    get_model_files --> http_requests["HTTP requests with retries"]
    upload_file --> http_requests
    create_model --> http_requests
    login --> http_requests
```

All CLI commands use the `HubApi` class from [modelscope/hub/api.py:90-126]() which provides session management, retry logic, and standardized HTTP client configuration.

Sources: [modelscope/hub/api.py:90-126](), [modelscope/hub/constants.py:21-27]()

## File Download and Caching Architecture

### Download Execution Pipeline

```mermaid
graph TD
    download_request["Download Request"] --> create_cache["create_temporary_directory_and_cache()"]
    create_cache --> ModelFileSystemCache["ModelFileSystemCache instance"]
    
    download_request --> check_local["local_files_only check"]
    check_local --> cache_hit["Cache hit - return cached file"]
    check_local --> download_flow["Download flow"]
    
    download_flow --> get_endpoint["HubApi.get_endpoint_for_read()"]
    get_endpoint --> get_file_list["HubApi.get_model_files()"]
    get_file_list --> thread_executor_download["@thread_executor download"]
    
    thread_executor_download --> parallel_download["parallel_download() for large files"]
    thread_executor_download --> http_get_model_file["http_get_model_file() for normal files"]
    
    parallel_download --> cache_put["cache.put_file()"]
    http_get_model_file --> cache_put
```

The download system integrates caching, parallel downloads for large files, and progress tracking through the callback system defined in [modelscope/hub/file_download.py:674-734]().

Sources: [modelscope/hub/file_download.py:674-734](), [modelscope/hub/file_download.py:434-484](), [modelscope/hub/utils/caching.py:260-339]()

## CLI Command Summary

| Command | Primary Function | Key Implementation |
|---------|------------------|-------------------|
| `download` | Download models/datasets | [modelscope/cli/download.py:22]() |
| `upload` | Upload files/directories | [modelscope/cli/upload.py:17]() |
| `login` | Authenticate with Hub | [modelscope/cli/login.py]() |
| `scan-cache` | Analyze local cache | [modelscope/cli/scancache.py:24]() |
| `clear-cache` | Clear local cache | [modelscope/cli/clearcache.py]() |
| `pipeline` | Create pipeline templates | [modelscope/cli/pipeline.py]() |

Each command follows the same architectural pattern: argument definition via `define_args()`, instance creation through `subparser_func()`, and execution via `execute()` with direct Hub API integration.

Sources: [modelscope/cli/cli.py:30-39](), [modelscope/cli/download.py:22-196](), [modelscope/cli/upload.py:17-181](), [modelscope/cli/scancache.py:24-65]()

---

# Page: Plugin System and Extensions

# Plugin System and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modelscope/fileio/__init__.py](modelscope/fileio/__init__.py)
- [modelscope/fileio/file.py](modelscope/fileio/file.py)
- [modelscope/hub/deploy.py](modelscope/hub/deploy.py)
- [modelscope/metrics/loss_metric.py](modelscope/metrics/loss_metric.py)
- [modelscope/metrics/prediction_saving_wrapper.py](modelscope/metrics/prediction_saving_wrapper.py)
- [modelscope/models/nlp/heads/token_classification_head.py](modelscope/models/nlp/heads/token_classification_head.py)
- [modelscope/models/nlp/task_models/__init__.py](modelscope/models/nlp/task_models/__init__.py)
- [modelscope/models/nlp/task_models/token_classification.py](modelscope/models/nlp/task_models/token_classification.py)
- [modelscope/pipelines/nlp/token_classification_pipeline.py](modelscope/pipelines/nlp/token_classification_pipeline.py)
- [modelscope/preprocessors/nlp/text_classification_preprocessor.py](modelscope/preprocessors/nlp/text_classification_preprocessor.py)
- [modelscope/preprocessors/nlp/token_classification_preprocessor.py](modelscope/preprocessors/nlp/token_classification_preprocessor.py)
- [modelscope/utils/ast_utils.py](modelscope/utils/ast_utils.py)
- [modelscope/utils/plugins.py](modelscope/utils/plugins.py)
- [tests/models/test_model_base.py](tests/models/test_model_base.py)
- [tests/pipelines/plugin_remote_pipelines/__init__.py](tests/pipelines/plugin_remote_pipelines/__init__.py)
- [tests/pipelines/plugin_remote_pipelines/configuration.json](tests/pipelines/plugin_remote_pipelines/configuration.json)
- [tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py](tests/pipelines/plugin_remote_pipelines/test_allow_remote_model.py)
- [tests/pipelines/plugin_remote_pipelines/test_plugin_model.py](tests/pipelines/plugin_remote_pipelines/test_plugin_model.py)
- [tests/pipelines/test_multilingual_named_entity_recognition.py](tests/pipelines/test_multilingual_named_entity_recognition.py)
- [tests/pipelines/test_multilingual_word_segmentation.py](tests/pipelines/test_multilingual_word_segmentation.py)
- [tests/pipelines/test_named_entity_recognition.py](tests/pipelines/test_named_entity_recognition.py)
- [tests/pipelines/test_part_of_speech.py](tests/pipelines/test_part_of_speech.py)
- [tests/trainers/test_finetune_token_classification.py](tests/trainers/test_finetune_token_classification.py)
- [tests/utils/test_ast.py](tests/utils/test_ast.py)
- [tests/utils/test_plugin.py](tests/utils/test_plugin.py)

</details>



This document covers ModelScope's plugin system and extension mechanisms that enable dynamic component discovery, remote code execution, and third-party package integration. The plugin system allows users to extend ModelScope with custom models, pipelines, preprocessors, and other components without modifying the core framework.

For information about the core registry system that plugins integrate with, see [Registry and Component Discovery](#2.1). For details about dynamic module loading in training contexts, see [Training System](#5).

## Overview

ModelScope's plugin system provides multiple mechanisms for extending functionality:

1. **AST-based Component Discovery** - Automatically scans Python files for `@register_module` decorators
2. **File-based Plugin Discovery** - Loads plugins specified in configuration files  
3. **Package-based Plugin Installation** - Installs and imports external Python packages
4. **Remote Model Plugins** - Downloads and executes code from model repositories
5. **Dynamic Module Creation** - Creates importable modules from downloaded files

The plugin system is primarily implemented in two core modules: `plugins.py` for plugin management and `ast_utils.py` for component discovery through AST scanning.

Sources: [modelscope/utils/plugins.py:1-1038](), [modelscope/utils/ast_utils.py:1-790]()

## Component Discovery through AST Scanning

### AST-based Registry Indexing

The AST scanning system automatically discovers components by parsing Python source files to find decorator usage patterns. This enables ModelScope to build a comprehensive index of all available components without requiring manual registration.

```mermaid
flowchart TD
    scan["FilesAstScanning.get_files_scan_results()"] --> parse["AstScanning.generate_ast()"]
    parse --> decorators["parse_decorators()"]
    decorators --> registry["_registry_indexer()"]
    registry --> index["Component Index"]
    
    files["Python Files"] --> scan
    astParse["ast.parse()"] --> parse
    
    index --> cache["AST Cache File"]
    cache --> load["load_index()"]
    load --> components["Registry Components"]
    
    scan -.-> folders["SCAN_SUB_FOLDERS<br/>['models', 'metrics', 'pipelines',<br/>'preprocessors', 'trainers']"]
```

The AST scanner processes Python files in specific subdirectories and extracts information about components decorated with `@register_module`. The scanner creates tuples in the format `(REGISTRY_TYPE, group_key, module_name)` for indexing.

### Incremental Index Updates

The system maintains a cache of scanning results with MD5 checksums and file modification times to enable incremental updates without rescanning unchanged files.

```mermaid
flowchart LR
    check["Check File mtime"] --> compare["Compare with Cache"]
    compare -->|Changed| rescan["Rescan File"]
    compare -->|Unchanged| skip["Skip File"]
    rescan --> update["Update Index"]
    skip --> next["Next File"]
    update --> next
    
    cache["AST Index Cache<br/>MD5 + mtime"] --> compare
```

Sources: [modelscope/utils/ast_utils.py:560-578](), [modelscope/utils/ast_utils.py:636-667](), [modelscope/utils/ast_utils.py:683-761]()

## Plugin Discovery Mechanisms

### File-based Plugin Discovery

ModelScope discovers plugins through configuration files that list module names to import:

```mermaid
flowchart TD
    local[".modelscope_plugins<br/>(Local Directory)"] --> discover["discover_plugins()"]
    global["~/.modelscope/plugins<br/>(Global Directory)"] --> discover
    custom["Custom Plugin File"] --> discover
    
    discover --> validate["Validate Plugin Names"]
    validate --> import["import_file_plugins()"]
    
    import --> modules["importlib.import_module()"]
    modules --> register["Auto-register Components"]
```

The `discover_plugins()` function checks multiple locations for plugin configuration files and yields unique plugin names for importing.

### Package-based Plugin Management

The `PluginsManager` class provides functionality for installing, managing, and importing external packages as plugins:

```mermaid
graph TB
    install["PluginsManager.install_plugins()"] --> pip["pip_command('install')"]
    pip --> validate["check_plugin_installed()"]
    validate --> modules["get_modules_from_package()"]
    modules --> import["import_plugins()"]
    
    subgraph "Package Analysis"
        whl["Download .whl file"]
        meta["Extract METADATA"]
        toplevel["Read top_level.txt"]
        whl --> meta
        meta --> toplevel
    end
    
    modules --> whl
    import --> register["Component Registration"]
```

Sources: [modelscope/utils/plugins.py:85-127](), [modelscope/utils/plugins.py:162-198](), [modelscope/utils/plugins.py:747-891]()

## Remote Model Plugin System

### Dynamic Module Creation

ModelScope can download code from model repositories and create importable Python modules dynamically:

```mermaid
sequenceDiagram
    participant User
    participant Hub as ModelScope Hub
    participant Scanner as FilesAstScanning  
    participant Creator as create_module_from_files
    participant Import as importlib
    
    User->>Hub: Download model with code
    Hub-->>Scanner: Scan downloaded files
    Scanner-->>Scanner: Find .py files and requirements
    Scanner-->>Creator: Create module structure
    Creator-->>Creator: Copy files to BASE_MODULE_DIR
    Creator-->>Import: Import all submodules
    Import-->>User: Components available
```

The system uses `FilesAstScanning` to discover Python files in downloaded model directories, installs any requirements, and creates importable modules in the `modelscope_modules` directory.

### Remote Code Execution Safety

The `register_modelhub_repo()` function includes safety warnings for remote code execution:

```python
# From modelscope/utils/plugins.py:451-463
def register_modelhub_repo(model_dir, allow_remote=False) -> None:
    if allow_remote:
        logger.warning(
            f'Use allow_remote=True. Will invoke codes from {model_dir}. Please make sure '
            'that you can trust the external codes.')
```

Sources: [modelscope/utils/plugins.py:328-401](), [modelscope/utils/plugins.py:451-463](), [modelscope/utils/plugins.py:363-401]()

## Integration with Registry System

### Component Import and Registration

The plugin system integrates with ModelScope's registry system through controlled module importing that triggers component registration:

```mermaid
flowchart TD
    plugins["import_all_plugins()"] --> builders["Import Builders"]
    plugins --> defaults["Import DEFAULT_PLUGINS"]
    plugins --> discovered["Import Discovered Plugins"]
    plugins --> custom["Import Custom Plugins"]
    
    builders --> modules["modelscope.*.builder modules"]
    modules --> decorators["@REGISTRY.register_module"]
    decorators --> registry["Component Registry"]
    
    subgraph "Controlled Import"
        include["Include Patterns"]
        exclude["Exclude Patterns"]
        include --> filter["import_module_and_submodules()"]
        exclude --> filter
    end
    
    discovered --> filter
    custom --> filter
    filter --> registry
```

The system uses include/exclude patterns to control which submodules are imported, preventing unnecessary imports while ensuring component registration.

### Registry Index Management

The AST scanning system creates indexes that map component identifiers to their source modules and import requirements:

```mermaid
graph LR
    subgraph "Index Structure"
        key["('MODELS', 'nlp', 'bert')"]
        meta["Component Metadata"]
        file["Source File Path"]
        imports["Import Dependencies"]
        module["Module Path"]
    end
    
    key --> meta
    meta --> file
    meta --> imports  
    meta --> module
    
    subgraph "Cache Format"
        json["JSON Index File"]
        version["ModelScope Version"]
        md5["File MD5 Hash"]
        mtime["Modification Times"]
    end
    
    meta --> json
    json --> version
    json --> md5
    json --> mtime
```

Sources: [modelscope/utils/plugins.py:129-160](), [modelscope/utils/plugins.py:226-282](), [modelscope/utils/ast_utils.py:486-558]()

## Plugin Installation and Management

### Dependency Resolution

The plugin system handles dependency installation through pip integration and requirement file processing:

```mermaid
flowchart TD
    req["Requirement Files"] --> parse["Parse Requirements"]
    packages["Package Names"] --> check["check_plugin_installed()"]
    
    parse --> install["install_module_from_requirements()"]
    check -->|Not Installed| queue["Add to Install Queue"]
    check -->|Installed| skip["Skip Installation"]
    
    queue --> pip["PluginsManager.pip_command()"]
    install --> pip
    pip --> validate["Validate Installation"]
    validate --> record["Update Plugin Records"]
```

### Plugin File Management

The system maintains plugin installation records and provides management commands:

```mermaid
graph TB
    subgraph "Plugin Storage"
        cache["MODELSCOPE_CACHE_DIR"]
        plugins[".modelscope_plugins"]
        modules["modelscope_modules/"]
    end
    
    cache --> plugins
    cache --> modules
    
    subgraph "Operations"
        list["list_plugins()"]
        install["install_plugins()"]
        uninstall["uninstall_plugins()"]
    end
    
    plugins --> list
    install --> plugins
    uninstall --> plugins
    modules --> install
```

Sources: [modelscope/utils/plugins.py:284-311](), [modelscope/utils/plugins.py:427-438](), [modelscope/utils/plugins.py:857-891]()

## Error Handling and Development Support

### Development Mode Detection

The AST scanning system includes development mode detection to handle different scanning behaviors:

```python
# From modelscope/utils/ast_utils.py:670-681
def __is_develop_model():
    # use the trick of release time check is in development
    release_timestamp = int(round(
        datetime.strptime(version.__release_datetime__, 
                         '%Y-%m-%d %H:%M:%S').timestamp()))
    SECONDS_PER_YEAR = 24 * 365 * 60 * 60
    current_timestamp = int(round(datetime.now().timestamp()))
    if release_timestamp > current_timestamp + SECONDS_PER_YEAR:
        return True
    return False
```

### Plugin Import Error Handling

The system provides graceful error handling for plugin import failures:

```python
# From modelscope/utils/plugins.py:194-196
except ModuleNotFoundError as e:
    logger.error(f'Plugin {module_name} could not be loaded: {e}')
```

This ensures that plugin loading failures don't crash the entire system, allowing ModelScope to continue operating with available components.

Sources: [modelscope/utils/ast_utils.py:670-681](), [modelscope/utils/plugins.py:194-196](), [modelscope/utils/plugins.py:277-281]()

---

# Page: Docker Containers and Deployment

# Docker Containers and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [docker/Dockerfile.extra_install](docker/Dockerfile.extra_install)
- [docker/Dockerfile.ubuntu](docker/Dockerfile.ubuntu)
- [docker/Dockerfile.ubuntu_base](docker/Dockerfile.ubuntu_base)
- [docker/build_image.py](docker/build_image.py)
- [docker/install.sh](docker/install.sh)
- [docker/install_cpu.sh](docker/install_cpu.sh)
- [docker/rcfiles/ubuntu2204.aliyun](docker/rcfiles/ubuntu2204.aliyun)
- [docker/scripts/install_apex.sh](docker/scripts/install_apex.sh)
- [docker/scripts/install_colmap.sh](docker/scripts/install_colmap.sh)
- [docker/scripts/install_pytorch3d_nvdiffrast.sh](docker/scripts/install_pytorch3d_nvdiffrast.sh)
- [docker/scripts/install_tiny_cuda_nn.sh](docker/scripts/install_tiny_cuda_nn.sh)
- [docker/scripts/modelscope_env_init.sh](docker/scripts/modelscope_env_init.sh)
- [modelscope/models/cv/referring_video_object_segmentation/utils/postprocessing.py](modelscope/models/cv/referring_video_object_segmentation/utils/postprocessing.py)
- [modelscope/utils/pre_compile.py](modelscope/utils/pre_compile.py)
- [requirements/audio/audio_kws.txt](requirements/audio/audio_kws.txt)
- [requirements/audio/audio_signal.txt](requirements/audio/audio_signal.txt)
- [requirements/audio/audio_tts.txt](requirements/audio/audio_tts.txt)

</details>



This document covers ModelScope's Docker container infrastructure, including the multi-tier image build system, CI/CD integration, and deployment strategies for both CPU and GPU environments. The Docker system supports multiple specialized image types for different AI workloads, from basic inference to large language model training.

For information about the command line interface that interacts with these containers, see [Command Line Interface](#10.1). For details about the testing framework that utilizes these containers, see [Testing Framework and CI](#11.1).

## Docker Image Architecture

ModelScope employs a hierarchical Docker image architecture with specialized variants for different computational requirements and AI tasks.

```mermaid
graph TD
    BaseImages["Base Images"]
    BaseImages --> BaseCPU["ubuntu22.04-py310-torch2.3.1-base"]
    BaseImages --> BaseGPU["ubuntu22.04-cuda12.1.0-py310-torch2.3.1-tf2.16.1-base"]
    
    BaseCPU --> CPUImage["ubuntu22.04-py310-torch2.3.1-9.99.0-test"]
    BaseGPU --> GPUImage["ubuntu22.04-cuda12.1.0-py310-torch2.3.1-tf2.16.1-9.99.0-test"]
    BaseGPU --> LLMImage["ubuntu22.04-cuda12.4.0-py310-torch2.6.0-9.99.0-LLM-test"]
    BaseGPU --> SwiftImage["ubuntu22.04-cuda12.4.0-py310-torch2.6.0-9.99.0-swift-test"]
    
    CPUImage --> CPUWorkloads["CPU Inference<br/>Basic Tasks"]
    GPUImage --> GPUWorkloads["GPU Inference<br/>CV/NLP/Audio Tasks"]
    LLMImage --> LLMWorkloads["Large Language Models<br/>Text Generation"]
    SwiftImage --> SwiftWorkloads["Advanced Training<br/>Megatron/DeepSpeed"]
```

**Sources:** [docker/build_image.py:419-434](), [docker/Dockerfile.ubuntu_base:1-217](), [docker/Dockerfile.ubuntu:1-103]()

## Image Build System

The build system is implemented through the `Builder` class hierarchy in `build_image.py`, supporting different image types with configurable parameters.

```mermaid
graph LR
    BuildScript["docker/build_image.py"]
    BuildScript --> BuilderBase["Builder"]
    
    BuilderBase --> BaseCPUBuilder["BaseCPUImageBuilder"]
    BuilderBase --> BaseGPUBuilder["BaseGPUImageBuilder"]
    BuilderBase --> CPUBuilder["CPUImageBuilder"]
    BuilderBase --> GPUBuilder["GPUImageBuilder"]
    BuilderBase --> LLMBuilder["LLMImageBuilder"]
    BuilderBase --> SwiftBuilder["SwiftImageBuilder"]
    
    BaseCPUBuilder --> BaseDockerfile["Dockerfile.ubuntu_base"]
    BaseGPUBuilder --> BaseDockerfile
    CPUBuilder --> MainDockerfile["Dockerfile.ubuntu"]
    GPUBuilder --> MainDockerfile
    LLMBuilder --> MainDockerfile
    SwiftBuilder --> MainDockerfile
    
    MainDockerfile --> InstallScript1["install_cpu.sh"]
    MainDockerfile --> InstallScript2["install.sh"]
    MainDockerfile --> ExtraInstall["Dockerfile.extra_install"]
```

### Image Type Configuration

| Image Type | Base Image | Python | PyTorch | CUDA | Specialized Dependencies |
|------------|------------|---------|---------|------|--------------------------|
| `base_cpu` | ubuntu22.04 | 3.10.14 | 2.3.1 | N/A | Basic Python/PyTorch |
| `base_gpu` | nvidia/cuda:12.1.0-devel | 3.10.14 | 2.3.1 | 12.1.0 | CUDA toolkit, TensorFlow |
| `cpu` | base_cpu | 3.10.14 | 2.3.1 | N/A | ModelScope, MS-Swift |
| `gpu` | base_gpu | 3.10.14 | 2.3.1 | 12.1.0 | Full ML stack, Computer Vision |
| `llm` | nvidia/cuda:12.4.0-devel | 3.10.14 | 2.6.0 | 12.4.0 | VLLM, LMDeploy, Flash Attention |
| `swift` | nvidia/cuda:12.4.0-devel | 3.10.14 | 2.6.0 | 12.4.0 | DeepSpeed, Megatron, Apex |

**Sources:** [docker/build_image.py:21-41](), [docker/build_image.py:267-285]()

## Build Process and Configuration

The build process uses template-based Dockerfile generation with dynamic parameter substitution.

```mermaid
graph TD
    BuildArgs["Build Arguments"]
    BuildArgs --> ArgProcessing["args = builder.init_args()"]
    
    ArgProcessing --> TemplateLoad["Load Dockerfile Template"]
    TemplateLoad --> Dockerfile_ubuntu["docker/Dockerfile.ubuntu"]
    
    Dockerfile_ubuntu --> ParamSubst["Parameter Substitution"]
    ParamSubst --> BaseImage["{base_image}"]
    ParamSubst --> ExtraContent["{extra_content}"]
    ParamSubst --> MetaFile["{meta_file}"]
    ParamSubst --> VersionArgs["{version_args}"]
    ParamSubst --> InstallFlags["{install_ms_deps}<br/>{install_megatron_deps}"]
    
    ParamSubst --> DockerBuild["docker build -t image_name"]
    DockerBuild --> DockerPush["docker push image_name"]
    
    DockerPush --> ImageTagging["Additional Tags<br/>ci_image, timestamp"]
```

### Key Build Parameters

The build system supports extensive configuration through build arguments:

- **Base Configuration**: `base_image`, `python_version`, `ubuntu_version`
- **Framework Versions**: `torch_version`, `torchvision_version`, `cuda_version`, `tf_version`
- **Specialized Libraries**: `vllm_version`, `lmdeploy_version`, `flashattn_version`, `autogptq_version`
- **Source Control**: `modelscope_branch`, `swift_branch`, `modelscope_version`
- **Feature Flags**: `install_ms_deps`, `install_megatron_deps`

**Sources:** [docker/build_image.py:398-417](), [docker/build_image.py:51-79]()

## CI/CD Integration

The Docker build process is integrated with GitHub Actions for automated image builds and deployments.

```mermaid
graph LR
    GitHubAction[".github/workflows/docker-image.yml"]
    GitHubAction --> WorkflowTrigger["workflow_dispatch"]
    
    WorkflowTrigger --> BuildInputs["Workflow Inputs"]
    BuildInputs --> ModelScopeBranch["modelscope_branch"]
    BuildInputs --> ImageType["image_type"]
    BuildInputs --> Version["modelscope_version"]
    BuildInputs --> SwiftBranch["swift_branch"]
    
    BuildInputs --> SelfHostedRunner["modelscope-self-hosted-us"]
    SelfHostedRunner --> BuildExecution["python docker/build_image.py"]
    
    BuildExecution --> ImageRegistry["DOCKER_REGISTRY"]
    ImageRegistry --> ImagePush["Push to Registry"]
    ImagePush --> CITag["Optional ci_image tag"]
```

### Workflow Configuration

The CI workflow supports flexible builds with the following parameters:

- **Branch Selection**: Choose ModelScope and Swift branches for building
- **Image Type**: Select from `cpu`, `gpu`, `llm`, `swift` variants
- **Version Control**: Specify ModelScope version and Python version
- **CI Integration**: Optional tagging as CI image for testing

**Sources:** [.github/workflows/docker-image.yml:3-59]()

## Environment Configuration and Dependencies

### System Dependencies

The Docker images include comprehensive system-level dependencies for AI workloads:

```bash
# Core development tools and libraries
apt-get install -y make apt-utils openssh-server locales wget git
apt-get install -y sox libopenmpi-dev curl ffmpeg libsm6
apt-get install -y build-essential ninja-build cmake
```

### Python Environment Setup

Python is compiled from source for optimal performance and compatibility:

```bash
# Custom Python installation from source
PYTHON_VERSION=3.10.14
wget -O python.tar.xz "https://www.python.org/ftp/python/${PYTHON_VERSION}/Python-$PYTHON_VERSION.tar.xz"
./configure --enable-optimizations --enable-shared --with-lto
```

**Sources:** [docker/Dockerfile.ubuntu_base:8-27](), [docker/Dockerfile.ubuntu_base:41-103]()

### ModelScope Dependencies

The dependency installation follows a hierarchical approach based on image type:

```mermaid
graph TD
    Requirements["requirements/"]
    Requirements --> Framework["framework.txt"]
    Requirements --> Audio["audio.txt"]
    Requirements --> CV["cv.txt"]
    Requirements --> MultiModal["multi-modal.txt"]
    Requirements --> NLP["nlp.txt"]
    Requirements --> Science["science.txt"]
    Requirements --> Tests["tests.txt"]
    Requirements --> Server["server.txt"]
    
    InstallCondition["INSTALL_MS_DEPS = True"]
    InstallCondition --> Framework
    InstallCondition --> Audio
    InstallCondition --> CV
    InstallCondition --> MultiModal
    InstallCondition --> NLP
    InstallCondition --> Science
    InstallCondition --> Tests
    InstallCondition --> Server
    
    MegatronCondition["INSTALL_MEGATRON_DEPS = True"]
    MegatronCondition --> TransformerEngine["NVIDIA/TransformerEngine"]
    MegatronCondition --> Apex["NVIDIA/apex"]
    MegatronCondition --> LigerKernel["liger_kernel"]
```

**Sources:** [docker/Dockerfile.ubuntu:24-54](), [docker/Dockerfile.ubuntu:78-89]()

## GPU Resource Management

### CUDA Architecture Support

The Docker images support multiple CUDA architectures for optimal GPU utilization:

```bash
# CUDA architecture list for compilation
TORCH_CUDA_ARCH_LIST="6.0;6.1;7.0;7.5;8.0;8.6;8.9;9.0"

# Specific library optimizations
CMAKE_CUDA_ARCHITECTURES="50;52;60;61;70;75;80;8.6+PTX;87;89;90"
```

### Specialized GPU Libraries

The GPU images include optimized libraries for different AI workloads:

- **Computer Vision**: `pytorch3d`, `nvdiffrast`, `mmcv`, `detectron2`
- **Large Language Models**: `flash-attention`, `vllm`, `auto-gptq`, `lmdeploy`
- **Training Optimization**: `apex`, `transformer-engine`, `deepspeed`
- **3D Processing**: `colmap`, `tiny-cuda-nn`, `pointnet2`

**Sources:** [docker/scripts/install_pytorch3d_nvdiffrast.sh:1-26](), [docker/scripts/install_apex.sh:1-8](), [docker/install.sh:1-29]()

## Environment Variables and Runtime Configuration

### ModelScope-Specific Environment

```bash
# ModelScope configuration
ENV VLLM_USE_MODELSCOPE=True
ENV LMDEPLOY_USE_MODELSCOPE=True
ENV MODELSCOPE_CACHE=/mnt/workspace/.cache/modelscope/hub
ENV SETUPTOOLS_USE_DISTUTILS=stdlib
```

### Localization and System Settings

```bash
# Timezone and locale configuration
ENV TZ=Asia/Shanghai
ENV LANG=zh_CN.UTF-8 LANGUAGE=zh_CN.UTF-8 LC_ALL=zh_CN.UTF-8
```

**Sources:** [docker/Dockerfile.ubuntu:98-102](), [docker/Dockerfile.ubuntu_base:29]()

## Deployment Strategies

### Container Initialization

The containers include initialization scripts for environment setup:

```bash
# ModelScope environment initialization
COPY docker/scripts/modelscope_env_init.sh /usr/local/bin/ms_env_init.sh
```

This script configures:
- Git credentials for ModelScope repositories
- User authentication headers
- Package index configuration for faster downloads

### Volume Mounting and Persistence

Recommended volume mounts for production deployments:

- **Model Cache**: `/mnt/workspace/.cache/modelscope/hub`
- **User Data**: `/workspace`
- **Temporary Files**: `/tmp`

**Sources:** [docker/Dockerfile.ubuntu:7](), [docker/scripts/modelscope_env_init.sh:1-51]()

## Image Size Optimization

The build process includes several optimization strategies:

### Layer Caching and Cleanup

```bash
# Package cache cleanup
pip cache purge
apt-get clean && rm -rf /var/lib/apt/lists/*

# Remove build artifacts
cd / && rm -fr /tmp/modelscope
```

### Multi-stage Dependencies

Base images are built separately to enable layer reuse across specialized images, reducing overall storage requirements and build times.

**Sources:** [docker/Dockerfile.ubuntu:50](), [docker/Dockerfile.ubuntu:65](), [docker/Dockerfile.ubuntu:69]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/ci_container_test.sh](.dev_scripts/ci_container_test.sh)
- [.dev_scripts/dockerci.sh](.dev_scripts/dockerci.sh)
- [.github/workflows/citest.yaml](.github/workflows/citest.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [MANIFEST.in](MANIFEST.in)
- [modelscope/pipelines/cv/ocr_utils/ops.py](modelscope/pipelines/cv/ocr_utils/ops.py)
- [modelscope/utils/device.py](modelscope/utils/device.py)
- [modelscope/utils/model_tag.py](modelscope/utils/model_tag.py)
- [modelscope/utils/test_utils.py](modelscope/utils/test_utils.py)
- [setup.cfg](setup.cfg)
- [tests/run.py](tests/run.py)
- [tests/run_analysis.py](tests/run_analysis.py)
- [tests/utils/case_file_analyzer.py](tests/utils/case_file_analyzer.py)
- [tests/utils/source_file_analyzer.py](tests/utils/source_file_analyzer.py)
- [tests/utils/test_device.py](tests/utils/test_device.py)

</details>



This document provides a comprehensive guide to the development and testing infrastructure of ModelScope. It covers the testing framework, continuous integration, regression testing tools, and best practices for developers who want to contribute to the project. For detailed guidelines on how to contribute, see [Contributing Guide](#10.2).

## Testing Framework Architecture

The ModelScope testing system is built upon Python's unittest framework with sophisticated enhancements for intelligent test discovery, parallel execution, Docker-based CI, and regression testing to ensure model behavior consistency across changes.

### Core Testing Infrastructure

```mermaid
graph TB
    subgraph "Test Discovery & Analysis"
        RunAnalysis["run_analysis.py<br/>Smart Test Selection"]
        CaseAnalyzer["case_file_analyzer.py<br/>AST-based Test Parsing"]
        SourceAnalyzer["source_file_analyzer.py<br/>Code Dependency Analysis"]
    end
    
    subgraph "Test Execution Engine"
        TestRunner["run.py<br/>TimeCostTextTestRunner"]
        TestUtils["test_utils.py<br/>DistributedTestCase"]
        ModelTag["model_tag.py<br/>Result Tracking"]
    end
    
    subgraph "CI/CD Pipeline"
        GitHubActions[".github/workflows/citest.yaml<br/>GitHub Actions"]
        DockerCI["dockerci.sh<br/>Docker Orchestration"]
        ContainerTest["ci_container_test.sh<br/>Container Execution"]
    end
    
    subgraph "Test Organization"
        TestLevels["TEST_LEVEL<br/>(0=P0, 1=P1, 2=P2)"]
        ParallelExec["Parallel Workers<br/>(GPU allocation)"]
        ResultCollection["pandas DataFrame<br/>Result Aggregation"]
    end
    
    Developer -->|"git changes"| RunAnalysis
    RunAnalysis -->|"uses"| CaseAnalyzer
    RunAnalysis -->|"uses"| SourceAnalyzer
    RunAnalysis -->|"selects tests"| TestRunner
    
    GitHubActions -->|"triggers"| DockerCI
    DockerCI -->|"executes"| ContainerTest
    ContainerTest -->|"runs"| TestRunner
    
    TestRunner -->|"creates"| TestUtils
    TestRunner -->|"reports to"| ModelTag
    TestRunner -->|"manages"| ParallelExec
    TestRunner -->|"generates"| ResultCollection
    
    TestLevels -->|"filters"| TestRunner
```

Sources: [tests/run.py:1-645](), [tests/run_analysis.py:1-400](), [tests/utils/case_file_analyzer.py:1-500](), [tests/utils/source_file_analyzer.py:1-411](), [modelscope/utils/test_utils.py:1-390](), [.github/workflows/citest.yaml:1-76](), [.dev_scripts/dockerci.sh:1-86](), [.dev_scripts/ci_container_test.sh:1-50]()

## Smart Test Selection and Execution Flow

The test execution system implements intelligent test selection based on git changes and sophisticated parallel execution with Docker containerization.

### Test Discovery and Selection

```mermaid
flowchart TD
    Start["python tests/run.py"] --> CheckDiff{"--no-diff flag?"}
    
    CheckDiff -->|"False"| GetChanges["get_modified_files()<br/>PR_CHANGED_FILES or git diff"]
    CheckDiff -->|"True"| AllTests["gather_test_suites_files()<br/>All test_*.py files"]
    
    GetChanges --> AnalyzeDiff["analysis_diff()<br/>Modified register modules"]
    AnalyzeDiff --> MapTests["get_test_suites_to_run()<br/>Map modules to test cases"]
    
    subgraph "Smart Mapping Process"
        MapTests --> PipelineMap["task_pipeline_test_suite_map<br/>Tasks to test files"]
        MapTests --> TrainerMap["trainer_test_suite_map<br/>Trainers to test files"]
        MapTests --> ModelMap["model_trainer_map<br/>Models to tests"]
    end
    
    PipelineMap --> SelectedTests["Selected test cases"]
    TrainerMap --> SelectedTests
    ModelMap --> SelectedTests
    AllTests --> SelectedTests
    
    SelectedTests --> ExecutionMode{"Execution Mode?"}
    
    ExecutionMode -->|"--subprocess"| SubprocessMode["run_in_subprocess()<br/>Isolated execution"]
    ExecutionMode -->|"--parallel N"| ParallelMode["parallel_run_case()<br/>N worker processes"]
    ExecutionMode -->|"default"| StandardMode["main()<br/>Sequential execution"]
```

### Parallel Test Execution

```mermaid
flowchart LR
    ParallelStart["parallel_run_case()"] --> WorkerPool["worker_processes = [None] * parallel"]
    
    WorkerPool --> WaitWorker["wait_for_free_worker()<br/>Find available GPU"]
    WaitWorker --> StartWorker["async_run_command_with_popen()<br/>CUDA_VISIBLE_DEVICES=device_id"]
    
    StartWorker --> TestExec["python tests/run.py --pattern test_file.py"]
    TestExec --> CollectResult["collect_test_results()<br/>TimeCostTextTestResult"]
    
    CollectResult --> SaveResult["save_test_result()<br/>pandas DataFrame"]
    SaveResult --> WaitAll["wait_for_workers()<br/>All processes complete"]
    
    WaitAll --> FinalReport["statistics_test_result()<br/>Success/Failure summary"]
```

Sources: [tests/run_analysis.py:208-307](), [tests/run.py:267-285](), [tests/run.py:409-474](), [tests/run.py:152-177](), [tests/run.py:220-265]()

## Three-Tier Testing System

ModelScope implements a sophisticated three-tier testing approach controlled by the `TEST_LEVEL` environment variable and the `set_test_level()` function in `test_utils.py`.

### Test Level Configuration

| Level | Name | Purpose | Usage Context | Control Function |
|-------|------|---------|---------------|------------------|
| 0     | P0   | Critical tests that must pass | CI pipeline, quick verification | `test_level() >= 0` |
| 1     | P1   | Important tests for most changes | Pre-submit testing | `test_level() >= 1` |
| 2     | P2   | Comprehensive tests | Nightly builds, release validation | `test_level() >= 2` |

### Test Level Implementation

The test level system is implemented through several key components:

```python
# In modelscope/utils/test_utils.py
TEST_LEVEL = 2  # Default comprehensive testing
TEST_LEVEL_STR = 'TEST_LEVEL'

def test_level():
    global TEST_LEVEL
    if TEST_LEVEL_STR in os.environ:
        TEST_LEVEL = int(os.environ[TEST_LEVEL_STR])
    return TEST_LEVEL

def set_test_level(level: int):
    global TEST_LEVEL
    TEST_LEVEL = level
```

### Test Level Usage in Test Cases

Tests use the `@unittest.skipUnless` decorator to control execution based on test level:

```python
@unittest.skipUnless(test_level() >= 0, 'skip test in current test level')
def test_basic_functionality():
    # P0: Critical functionality - runs at all levels
    
@unittest.skipUnless(test_level() >= 1, 'skip test in current test level') 
def test_important_functionality():
    # P1: Important functionality - runs at level 1 and 2
    
@unittest.skipUnless(test_level() >= 2, 'skip test in current test level')
def test_comprehensive_functionality():
    # P2: Comprehensive testing - runs only at level 2
```

### CI Integration

The test runner automatically sets the test level based on command-line arguments:

```bash
# Set test level in CI or manual execution
python tests/run.py --level 0  # P0 only
python tests/run.py --level 1  # P0 + P1
python tests/run.py --level 2  # P0 + P1 + P2 (default)
```

Sources: [modelscope/utils/test_utils.py:24-63](), [tests/run.py:601-636](), [tests/pipelines/test_fill_mask.py:50-66](), [tests/pipelines/test_word_segmentation.py:97-105]()

## Running Tests

The main test runner (`tests/run.py`) supports several options:

- `--list_tests`: List all tests without running them
- `--pattern`: Specify a pattern for test file discovery (default: `test_*.py`)
- `--test_dir`: Specify the directory to search for tests (default: `tests`)
- `--level`: Set the test level (0, 1, or 2)
- `--parallel`: Run tests in parallel with the specified number of processes
- `--no-diff`: Run all tests instead of only those affected by changes
- `--suites`: Run specific test suites

Example usage:

```bash
# Run all P0 tests
python tests/run.py --level 0

# Run a specific test file
python tests/run.py --pattern test_fill_mask.py

# Run tests in parallel with 4 processes
python tests/run.py --parallel 4

# Run only tests affected by recent git changes
python tests/run.py
```

Sources: [tests/run.py:593-632](), [.dev_scripts/ci_container_test.sh:43-49]()

## Test Structure

A typical test file in ModelScope follows this structure:

```python
import unittest
from modelscope.utils.test_utils import test_level

class MyFeatureTest(unittest.TestCase):
    def setUp(self):
        # Setup code runs before each test
        self.model_id = 'damo/some_model_id'
        
    @unittest.skipUnless(test_level() >= 0, 'skip test in current test level')
    def test_basic_functionality(self):
        # Test P0 (critical) functionality
        
    @unittest.skipUnless(test_level() >= 1, 'skip test in current test level')
    def test_advanced_functionality(self):
        # Test P1 (important) functionality
```

The test framework collects these test classes, builds them into test suites, and executes them based on the current test level setting.

Sources: [tests/pipelines/test_fill_mask.py:17-29](), [tests/pipelines/test_nli.py:14-26]()

## Pipeline Tests

Many tests in ModelScope validate the functionality of pipelines, which are the primary interface for using models. Here's an example pattern:

```python
def test_run_with_model_name(self):
    # Create a pipeline using a model from the hub
    pipeline_ins = pipeline(task=Tasks.fill_mask, model=self.model_id)
    
    # Monitor model forward pass with regression tool (optional)
    with self.regress_tool.monitor_module_single_forward(
            pipeline_ins.model, 'model_name'):
        
        # Execute the pipeline with test input
        result = pipeline_ins(input=self.test_input)
    
    # Verify the results
    self.assertIn('text', result)
```

Sources: [tests/pipelines/test_fill_mask.py:131-140](), [tests/pipelines/test_nli.py:50-56](), [tests/pipelines/test_zero_shot_classification.py:64-74]()

## Regression Testing

ModelScope includes a powerful regression testing framework in `modelscope.utils.regress_test_utils` that ensures model outputs remain consistent between code versions. This is crucial for machine learning models where subtle changes can affect behavior.

```mermaid
flowchart TD
    Start["Start Regression Test"] --> Mode{"Mode?"}
    
    Mode -->|"baseline=True"| Baseline["Create Baseline Records<br>(First Run)"]
    Mode -->|"baseline=False"| Comparison["Compare Against Baseline<br>(Subsequent Runs)"]
    
    subgraph "Monitoring Options"
        Comparison --> MonitorType{"What to Monitor?"}
        MonitorType -->|"monitor_module_single_forward()"| Forward["Monitor Single Forward Pass"]
        MonitorType -->|"monitor_module_train()"| Training["Monitor Training Process"]
        
        Forward --> CompareOutputs["Compare Model Outputs"]
        Training --> CompareItems["Compare Multiple Items:"]
        CompareItems --> Config["Configuration"]
        CompareItems --> Weights["Model Weights"]
        CompareItems --> Optimizer["Optimizer State"]
        CompareItems --> LRScheduler["LR Scheduler State"]
        CompareItems --> Random["Random Seeds"]
    end
    
    CompareOutputs --> Result["Test Result: Pass/Fail"]
    Config --> Result
    Weights --> Result
    Optimizer --> Result
    LRScheduler --> Result
    Random --> Result
```

Sources: [modelscope/utils/regress_test_utils.py:26-169](), [modelscope/utils/regress_test_utils.py:340-454](), [tests/pipelines/test_fill_mask.py:48]()

## Advanced Testing Utilities

### Distributed Testing Support

ModelScope provides comprehensive distributed testing capabilities through the `DistributedTestCase` class for testing multi-GPU scenarios:

```python
from modelscope.utils.test_utils import DistributedTestCase

class DistTest(DistributedTestCase):
    def test_distributed_training(self):
        def _test_distributed_func(*args, **kwargs):
            # Distributed test logic here
            init_dist(launcher='pytorch')
            # ... test implementation
            return result
        
        # Run test across 2 GPUs
        self.start(
            _test_distributed_func,
            num_gpus=2,
            assert_callback=lambda x: self.assertEqual(x, expected_value),
            *test_args,
            **test_kwargs
        )
```

The `DistributedTestCase` automatically:
- Creates temporary Python scripts for distributed execution
- Manages GPU allocation and process synchronization  
- Handles distributed communication setup
- Collects and validates results from multiple processes

### Regression Testing with MsRegressTool

The `MsRegressTool` class provides sophisticated regression testing capabilities:

```python
from modelscope.utils.regress_test_utils import MsRegressTool, IgnoreKeyFn

# Create regression tool (baseline=False to compare against baseline)
regress_tool = MsRegressTool(baseline=False)

# Monitor a model's forward pass
with regress_tool.monitor_module_single_forward(
        model,
        'model_name',
        compare_fn=IgnoreKeyFn('.*intermediate_act_fn')):
    result = model(**inputs)

# Monitor training process including optimizer state
with regress_tool.monitor_module_train(
        model, 
        'training_session',
        optimizer=optimizer,
        lr_scheduler=lr_scheduler):
    # Training logic
    loss = model(inputs)
    loss.backward()
    optimizer.step()
```

### Model Result Tracking

The `ModelTag` system provides automated tracking of model test results:

```python
# Automatic result reporting in tests/run.py
model_cases = get_case_model_info()
for model_name, case_info in model_cases.items():
    if result == ModelTag.MODEL_PASS:
        commit_model_ut_result(model_name, ModelTag.MODEL_PASS)
    elif any_failures:
        commit_model_ut_result(model_name, ModelTag.MODEL_FAIL)
```

The system tracks:
- `MODEL_SKIP = 0`: Test was skipped
- `MODEL_FAIL = 1`: Test failed  
- `MODEL_PASS = 2`: Test passed

Sources: [modelscope/utils/test_utils.py:256-390](), [modelscope/utils/regress_test_utils.py:69-168](), [modelscope/utils/model_tag.py:173-184](), [tests/run.py:70-86](), [tests/pipelines/test_word_segmentation.py:29]()

## Docker-Based Continuous Integration

ModelScope implements a sophisticated Docker-based CI pipeline that provides isolated, reproducible test environments with GPU resource management and parallel execution capabilities.

### GitHub Actions CI Pipeline

```mermaid
flowchart TB
    GitHubTrigger["GitHub Push/PR<br/>.github/workflows/citest.yaml"] --> ResetPerms["Reset File Permissions<br/>sudo chown -R"]
    ResetPerms --> Checkout["Checkout Code<br/>actions/checkout@v3"]
    Checkout --> GetChanges["Get Changed Files<br/>git diff --name-only"]
    GetChanges --> SetEnv["Set PR_CHANGED_FILES<br/>Environment Variable"]
    SetEnv --> RunCI["Execute dockerci.sh<br/>Docker Container Orchestration"]
```

### Docker Container Orchestration

```mermaid
flowchart TD
    DockerStart["dockerci.sh<br/>Docker Orchestration"] --> GPULock["Acquire GPU Lock<br/>flock on /tmp/gpu$gpu"]
    
    GPULock --> PullImage["docker pull<br/>\${IMAGE_NAME}:\${IMAGE_VERSION}"]
    PullImage --> CheckDebug{"MODELSCOPE_SDK_DEBUG?"}
    
    CheckDebug -->|"True"| DebugMode["Debug Container Setup<br/>Development Environment"]
    CheckDebug -->|"False"| ReleaseMode["Release Container<br/>Pre-built Environment"]
    
    subgraph "Container Configuration"
        DebugMode --> VolumeMounts["Volume Mounts:<br/>- Code: /Maas-lib<br/>- Cache: /modelscope_cache<br/>- Home: /root"]
        ReleaseMode --> VolumeMounts
        VolumeMounts --> EnvVars["Environment Variables:<br/>- CUDA_VISIBLE_DEVICES<br/>- PR_CHANGED_FILES<br/>- TEST_LEVEL"]
        EnvVars --> GPUConfig["GPU Configuration:<br/>--gpus='device=\$gpu'<br/>--cpuset-cpus=\${cpu_sets_arr[\$idx]}"]
    end
    
    GPUConfig --> ContainerExec["docker run<br/>ci_container_test.sh"]
```

### Container Test Execution

```mermaid
flowchart LR
    ContainerStart["ci_container_test.sh"] --> CheckMode{"MODELSCOPE_SDK_DEBUG?"}
    
    CheckMode -->|"True"| DevSetup["Development Setup"]
    CheckMode -->|"False"| ProdRun["Production Run"]
    
    subgraph "Development Environment Setup"
        DevSetup --> InstallDeps["pip install -r requirements/tests.txt"]
        InstallDeps --> LinterCheck["pre-commit run<br/>--all-files"]
        LinterCheck --> InstallReqs["Install Requirements:<br/>- framework.txt<br/>- audio.txt<br/>- cv.txt<br/>- multi-modal.txt<br/>- nlp.txt<br/>- science.txt"]
        InstallReqs --> InstallPackage["pip install .<br/>Install ModelScope"]
    end
    
    InstallPackage --> CleanCache["rm -rf ~/.cache/torch_extensions"]
    ProdRun --> CleanCache
    CleanCache --> RunTests["Execute Tests<br/>python tests/run.py --subprocess"]
```

### Resource Management

The CI system implements sophisticated resource management:

| Resource | Management Strategy | Configuration |
|----------|-------------------|---------------|
| **GPUs** | File-based locking | `/tmp/gpu$gpu` lock files |
| **CPUs** | Core assignment | `--cpuset-cpus=${cpu_sets_arr[$idx]}` |
| **Memory** | Shared memory | `--shm-size=16gb` |
| **Storage** | Volume mounting | Code, cache, and home directories |

### Environment Variables

Key environment variables control CI behavior:

| Variable | Purpose | Values |
|----------|---------|--------|
| `MODELSCOPE_SDK_DEBUG` | Development vs production mode | `True`/`False` |
| `PR_CHANGED_FILES` | Changed files for smart testing | Space-separated file list |
| `TEST_LEVEL` | Test execution level | `0`/`1`/`2` |
| `CI_TEST` | CI environment flag | `True` |
| `CUDA_VISIBLE_DEVICES` | GPU assignment | Device index |

Sources: [.github/workflows/citest.yaml:39-76](), [.dev_scripts/dockerci.sh:1-86](), [.dev_scripts/ci_container_test.sh:1-50](), [.dev_scripts/dockerci.sh:18-35](), [.dev_scripts/ci_container_test.sh:24-35]()

## Development Utilities

### Profiling

ModelScope includes a profiling utility in `tests/utils/profiler.py` that helps identify performance bottlenecks:

```python
from tests.utils.profiler import enable

# Enable profiling for all pipeline calls
enable()

# Run your code
pipeline_ins = pipeline(task=Tasks.image_classification, model=model_id)
result = pipeline_ins(input=test_image)
```

You can also enable profiling through the test runner:

```bash
python tests/run.py --profile
```

Sources: [tests/utils/profiler.py](), [tests/run.py:637-640]()

### Device Handling

ModelScope provides utilities for handling devices (CPU/GPU) in `modelscope.utils.device`. These ensure that code runs on the appropriate hardware and gracefully handles cases where requested devices are unavailable.

Key functions:

- `verify_device`: Validates a device specification
- `device_placement`: Context manager for placing operations on a specific device
- `create_device`: Creates a PyTorch device object from a specification
- `get_device`: Gets the current device

Example:

```python
from modelscope.utils.device import device_placement
from modelscope.utils.constant import Frameworks

# Run code on GPU if available, fallback to CPU
with device_placement(Frameworks.torch, 'gpu:0'):
    model = Model.from_pretrained(model_id)
```

Sources: [modelscope/utils/device.py:11-119](), [modelscope/pipelines/cv/image_style_transfer_pipeline.py:37-41](), [tests/utils/test_device.py:19-108]()

## Code Style and Linting

ModelScope enforces consistent code style through linting tools, configured in `setup.cfg`:

```ini
[isort]
line_length = 79
multi_line_output = 0

[yapf]
BASED_ON_STYLE = pep8
BLANK_LINE_BEFORE_NESTED_CLASS_OR_DEF = true

[flake8]
max-line-length = 120
select = B,C,E,F,P,T4,W,B9
ignore = F401,F403,F405,F821,W503,E251
```

Linting is run automatically during CI checks, but you can also run it locally with pre-commit:

```bash
pre-commit run --all-files
```

Sources: [setup.cfg:1-28](), [.dev_scripts/ci_container_test.sh:11-22]()

## Conclusion

This document has provided an overview of the development and testing resources available for contributors to ModelScope. By following these guidelines and using the provided tools, you can ensure your contributions maintain the high quality standards of the project.

For more detailed information, see:
- [Testing Framework](#10.1) - Detailed explanation of testing infrastructure
- [Contributing Guide](#10.2) - Comprehensive guidelines for contributing to ModelScope

---

# Page: Testing Framework and CI

# Testing Framework and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/ci_container_test.sh](.dev_scripts/ci_container_test.sh)
- [.dev_scripts/dockerci.sh](.dev_scripts/dockerci.sh)
- [.github/workflows/citest.yaml](.github/workflows/citest.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [MANIFEST.in](MANIFEST.in)
- [modelscope/pipelines/cv/ocr_utils/ops.py](modelscope/pipelines/cv/ocr_utils/ops.py)
- [modelscope/utils/device.py](modelscope/utils/device.py)
- [modelscope/utils/model_tag.py](modelscope/utils/model_tag.py)
- [modelscope/utils/test_utils.py](modelscope/utils/test_utils.py)
- [setup.cfg](setup.cfg)
- [tests/run.py](tests/run.py)
- [tests/run_analysis.py](tests/run_analysis.py)
- [tests/utils/case_file_analyzer.py](tests/utils/case_file_analyzer.py)
- [tests/utils/source_file_analyzer.py](tests/utils/source_file_analyzer.py)
- [tests/utils/test_device.py](tests/utils/test_device.py)

</details>



This document describes ModelScope's comprehensive testing framework and continuous integration (CI) system. The testing infrastructure provides automated quality assurance through a three-tier architecture that combines GitHub Actions orchestration, Docker-based test execution, and intelligent test selection based on code changes.

For information about contributing code and development guidelines, see [Contributing Guide](#11.2). For details about ModelScope's overall development tools and infrastructure, see [Tools and Infrastructure](#10).

## Overview

ModelScope implements a sophisticated testing framework designed to efficiently validate changes across its extensive codebase spanning CV, NLP, Audio, and Multi-modal domains. The system consists of three primary tiers:

1. **GitHub Actions CI Orchestration** - Manages workflow triggers and environment setup
2. **Docker-based Test Execution** - Provides isolated, reproducible test environments with GPU resource management
3. **Intelligent Test Selection** - Analyzes code changes to run only relevant tests, dramatically reducing CI time

```mermaid
graph TB
    subgraph "GitHub Actions Layer"
        PushTrigger["Push/PR Trigger"]
        CITest["`**citest.yaml**
        - Environment setup
        - File change detection
        - Docker orchestration`"]
        LintTest["`**lint.yaml**
        - Pre-commit hooks
        - Code formatting
        - Static analysis`"]
    end
    
    subgraph "Docker Execution Layer"
        DockerCI["`**dockerci.sh**
        - GPU resource allocation
        - Container lifecycle
        - Environment isolation`"]
        ContainerTest["`**ci_container_test.sh**
        - Dependency installation
        - Test environment setup
        - Test execution`"]
    end
    
    subgraph "Test Framework Layer"
        TestRunner["`**tests/run.py**
        - Parallel test execution
        - Result aggregation
        - Timing analysis`"]
        TestAnalysis["`**tests/run_analysis.py**
        - Git diff analysis
        - Test selection
        - Dependency mapping`"]
        TestUtils["`**test_utils.py**
        - Distributed testing
        - Device management
        - Model validation`"]
    end
    
    PushTrigger --> CITest
    PushTrigger --> LintTest
    CITest --> DockerCI
    DockerCI --> ContainerTest
    ContainerTest --> TestRunner
    TestRunner --> TestAnalysis
    TestRunner --> TestUtils
    
    style CITest fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TestRunner fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TestAnalysis fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [.github/workflows/citest.yaml:1-76](), [.dev_scripts/dockerci.sh:1-86](), [tests/run.py:1-645](), [tests/run_analysis.py:1-400]()

## GitHub Actions CI Pipeline

The CI system is triggered by pushes to master/release branches and pull requests, orchestrated through GitHub Actions workflows defined in `.github/workflows/`.

### Main CI Workflow

The primary testing workflow is defined in `citest.yaml` and includes several key stages:

```mermaid
flowchart TD
    Trigger["`**GitHub Event**
    - Push to master/release
    - Pull request`"]
    
    FileDetection["`**File Change Detection**
    - git diff analysis
    - PR_CHANGED_FILES env var
    - Exclusion patterns`"]
    
    EnvSetup["`**Environment Setup**
    - Reset file permissions
    - Checkout with LFS
    - Load CI environment`"]
    
    DockerExec["`**Docker Execution**
    - GPU resource allocation
    - Container orchestration
    - Test execution`"]
    
    ResultAgg["`**Result Aggregation**
    - Test result collection
    - Model validation tagging
    - Failure reporting`"]
    
    Trigger --> FileDetection
    FileDetection --> EnvSetup
    EnvSetup --> DockerExec
    DockerExec --> ResultAgg
```

The workflow excludes certain paths from triggering CI runs, including documentation, setup files, and development scripts:

- `setup.*`, `requirements.txt`, `requirements/**`
- `docs/**`, `tools/**`, `.dev_scripts/**`
- README files and GitHub workflow configurations

**Sources:** [.github/workflows/citest.yaml:1-76]()

### Lint Workflow

A separate linting workflow runs `pre-commit` hooks for code quality validation:

| Component | Purpose | Tools |
|-----------|---------|-------|
| `lint.yaml` | Code quality checks | pre-commit, flake8, yapf |
| `setup.cfg` | Configuration | isort, yapf, flake8, codespell |
| Pre-commit hooks | Automated formatting | Multiple linters and formatters |

**Sources:** [.github/workflows/lint.yaml:1-23](), [setup.cfg:1-29]()

## Docker-based Test Execution

The Docker execution layer provides isolated, reproducible test environments with sophisticated GPU resource management and parallel execution capabilities.

### Container Orchestration

The `dockerci.sh` script manages Docker containers with GPU allocation and resource constraints:

```mermaid
graph LR
    GPUPool["`**GPU Pool**
    gpus='0,1 2,3 4,5 6,7'
    cpu_sets='0-15 16-31 32-47 48-63'`"]
    
    LockMgmt["`**Lock Management**
    flock-based GPU allocation
    Prevents resource conflicts`"]
    
    ContainerExec["`**Container Execution**
    Docker run with:
    - GPU assignment
    - CPU set allocation
    - Volume mounts
    - Environment variables`"]
    
    TestExec["`**Test Execution**
    ci_container_test.sh
    inside container`"]
    
    GPUPool --> LockMgmt
    LockMgmt --> ContainerExec
    ContainerExec --> TestExec
```

Key container configuration:
- **GPU Management**: File-based locking system for GPU allocation
- **Resource Isolation**: CPU set allocation and memory limits (`--shm-size=16gb`)
- **Environment Variables**: Test configuration, model cache paths, authentication tokens
- **Volume Mounts**: Code directory, model cache, home directory, pre-commit cache

**Sources:** [.dev_scripts/dockerci.sh:1-86]()

### Container Test Execution

The `ci_container_test.sh` script handles dependency installation and test execution within containers:

```mermaid
flowchart TD
    DebugCheck{"`**MODELSCOPE_SDK_DEBUG**
    Environment check`"}
    
    DepInstall["`**Dependency Installation**
    - pip config for mirrors
    - Framework requirements
    - Domain-specific packages`"]
    
    LintTest["`**Linting (Debug mode)**
    pre-commit run
    --all-files`"]
    
    TestExec["`**Test Execution**
    python tests/run.py
    --subprocess`"]
    
    DebugCheck -->|True| DepInstall
    DepInstall --> LintTest
    LintTest --> TestExec
    DebugCheck -->|False| TestExec
```

The script installs comprehensive dependencies across all ModelScope domains:
- Framework requirements (`requirements/framework.txt`)
- Domain-specific packages (CV, NLP, Audio, Multi-modal, Science)
- Additional tools (spaCy models, FAISS, HuggingFace Hub, ms-swift)

**Sources:** [.dev_scripts/ci_container_test.sh:1-50]()

## Intelligent Test Selection

ModelScope implements sophisticated test selection logic that analyzes code changes to determine which tests need to run, significantly reducing CI execution time.

### Git Diff Analysis

The `run_analysis.py` script performs comprehensive analysis of code changes:

```mermaid
graph TB
    subgraph "Change Detection"
        GitDiff["`**Git Diff Analysis**
        - PR_CHANGED_FILES env var
        - git diff origin/master
        - File existence validation`"]
        
        ModuleAnalysis["`**Module Analysis**
        - AST parsing
        - Import dependency mapping
        - Register module extraction`"]
    end
    
    subgraph "Dependency Resolution"
        ImportMap["`**Import Mapping**
        get_import_map()
        All file dependencies`"]
        
        RegisterMap["`**Register Module Map**
        PIPELINES, TRAINERS, MODELS
        Component registry mapping`"]
    end
    
    subgraph "Test Selection"
        TaskMapping["`**Task-Pipeline Mapping**
        Task → Test suite files`"]
        
        TestCaseSelection["`**Selected Test Cases**
        Filtered test suite list`"]
    end
    
    GitDiff --> ModuleAnalysis
    ModuleAnalysis --> ImportMap
    ImportMap --> RegisterMap
    RegisterMap --> TaskMapping
    TaskMapping --> TestCaseSelection
```

The system maps code changes to relevant tests through several mechanisms:

| Component Type | Mapping Strategy | Implementation |
|----------------|------------------|----------------|
| **PIPELINES** | Task-based mapping | Pipeline task → test_pipelines/ files |
| **TRAINERS** | Trainer name mapping | Trainer type → test_trainers/ files |
| **MODELS** | Task inheritance | Model task → pipeline tests |
| **PREPROCESSORS** | Model dependency | Model usage → related tests |
| **HOOKS/METRICS** | Broad impact | All trainer tests |

**Sources:** [tests/run_analysis.py:149-308]()

### AST-based Code Analysis

The framework uses Abstract Syntax Tree (AST) parsing to understand code structure and dependencies:

```mermaid
graph LR
    subgraph "Source Analysis"
        SourceFiles["`**Source Files**
        modelscope/**/*.py`"]
        
        ASTParser["`**AST Parser**
        AnalysisSourceFileDefines
        AnalysisSourceFileImports`"]
        
        SymbolMap["`**Symbol Mapping**
        Module → File path
        Symbol → Definition location`"]
    end
    
    subgraph "Register Module Detection"
        RegisterDecorator["`**@register_module**
        Decorator detection`"]
        
        ComponentMap["`**Component Mapping**
        (type, task, name, class)`"]
    end
    
    subgraph "Test Case Analysis"
        TestAST["`**Test File AST**
        AnalysisTestFile
        AnalysisTestClass`"]
        
        BuilderCalls["`**Builder Call Analysis**
        pipeline() calls
        build_trainer() calls`"]
    end
    
    SourceFiles --> ASTParser
    ASTParser --> SymbolMap
    SymbolMap --> RegisterDecorator
    RegisterDecorator --> ComponentMap
    ComponentMap --> TestAST
    TestAST --> BuilderCalls
```

**Sources:** [tests/utils/source_file_analyzer.py:1-411](), [tests/utils/case_file_analyzer.py:1-500]()

## Test Execution Framework

The test execution framework provides comprehensive test running capabilities with parallel execution, result aggregation, and detailed reporting.

### Test Runner Architecture

The main test runner (`tests/run.py`) implements a sophisticated execution system:

```mermaid
graph TB
    subgraph "Test Discovery"
        PatternMatch["`**Pattern Matching**
        test_*.py discovery
        Directory traversal`"]
        
        SuiteBuilder["`**Suite Building**
        unittest.TestSuite
        Test case aggregation`"]
    end
    
    subgraph "Parallel Execution"
        ProcessMgmt["`**Process Management**
        Worker process allocation
        GPU device assignment`"]
        
        NonParallel["`**Non-parallelizable**
        Hub operations
        Upload/download tests
        CLI tests`"]
    end
    
    subgraph "Result Collection"
        TimingCapture["`**Timing Capture**
        TimeCostTextTestResult
        Start/stop timestamps`"]
        
        ResultAgg["`**Result Aggregation**
        pandas DataFrame
        Statistics calculation`"]
    end
    
    PatternMatch --> SuiteBuilder
    SuiteBuilder --> ProcessMgmt
    ProcessMgmt --> NonParallel
    NonParallel --> TimingCapture
    TimingCapture --> ResultAgg
```

Key execution features:

- **Parallel Test Execution**: Configurable worker processes with GPU assignment
- **Non-parallelizable Test Handling**: Special treatment for hub operations and CLI tests
- **Timing Analysis**: Detailed test execution timing with `TimeCostTextTestResult`
- **Result Aggregation**: Comprehensive statistics and failure analysis

**Sources:** [tests/run.py:267-473]()

### Test Result Processing

The framework provides detailed result analysis and model validation tagging:

| Result Type | Processing | Purpose |
|-------------|------------|---------|
| **Success** | Model tagging | Mark models as passing |
| **Failures/Errors** | Detailed logging | Debug information |
| **Model Cases** | Validation tracking | Model-specific test results |
| **Timing Data** | Performance analysis | Execution optimization |

The system integrates with external model validation through `ModelTag` for tracking test results across the ModelScope ecosystem.

**Sources:** [tests/run.py:37-91](), [modelscope/utils/model_tag.py:1-185]()

## Test Utilities and Framework

ModelScope provides comprehensive test utilities for complex testing scenarios including distributed training, device management, and specialized test cases.

### Distributed Testing Support

The `DistributedTestCase` class enables testing of distributed training scenarios:

```mermaid
graph LR
    TestMethod["`**Test Method**
    Distributed function
    Multi-GPU requirements`"]
    
    ScriptGen["`**Script Generation**
    Temporary test script
    Parameter serialization`"]
    
    DistLaunch["`**Distributed Launch**
    torch.distributed.launch
    Multi-process execution`"]
    
    ResultCol["`**Result Collection**
    Pickle serialization
    Rank-specific results`"]
    
    TestMethod --> ScriptGen
    ScriptGen --> DistLaunch
    DistLaunch --> ResultCol
```

Key features:
- **Automatic Script Generation**: Creates temporary scripts for distributed execution
- **Multi-GPU Support**: Handles GPU allocation and process coordination
- **Result Serialization**: Collects results from all distributed processes
- **Environment Management**: Handles distributed training environment setup

**Sources:** [modelscope/utils/test_utils.py:256-390]()

### Device Management

The testing framework includes sophisticated device management for cross-platform testing:

```mermaid
graph TB
    DeviceVerify["`**Device Verification**
    verify_device()
    CPU/GPU validation`"]
    
    DevicePlace["`**Device Placement**
    device_placement()
    Framework-specific context`"]
    
    DeviceCreate["`**Device Creation**
    create_device()
    PyTorch device objects`"]
    
    DeviceGet["`**Device Detection**
    get_device()
    Distributed-aware selection`"]
    
    DeviceVerify --> DevicePlace
    DevicePlace --> DeviceCreate
    DeviceCreate --> DeviceGet
```

**Sources:** [modelscope/utils/device.py:11-120](), [tests/utils/test_device.py:1-109]()

### Test Level Management

The framework implements a hierarchical test level system for selective test execution:

| Test Level | Description | Usage |
|------------|-------------|-------|
| **Level 0** | P0 - Critical tests | Core functionality |
| **Level 1** | P1 - Important tests | Major features |
| **Level 2** | All tests | Complete test suite |

Test levels are controlled through the `TEST_LEVEL` environment variable and `set_test_level()` function.

**Sources:** [modelscope/utils/test_utils.py:24-63]()

## Development Workflow Integration

The testing framework integrates seamlessly into the development workflow through multiple entry points and configuration options.

### Command Line Interface

The test runner provides comprehensive CLI options for different testing scenarios:

```bash
# Run all tests with parallel execution
python tests/run.py --parallel 2

# Run specific test suites
python tests/run.py --suites test_pipeline.py test_trainer.py

# Run tests based on git diff (default behavior)
python tests/run.py

# Run all tests (disable diff-based selection)
python tests/run.py --no-diff

# List available tests
python tests/run.py --list_tests
```

### Configuration Management

The system supports various configuration mechanisms:

| Configuration | Source | Purpose |
|---------------|--------|---------|
| **Test Level** | `--level` flag | Control test scope |
| **Parallel Execution** | `--parallel N` | Worker process count |
| **Pattern Matching** | `--pattern` | Test file selection |
| **Result Directory** | `--result_dir` | Output location |
| **Run Config** | `--run_config` | Environment-specific settings |

**Sources:** [tests/run.py:592-645]()

### Environment-specific Testing

The framework supports environment-specific test execution through run configuration files that specify requirements and dependencies for different testing environments.

**Sources:** [tests/run.py:287-341]()

---

# Page: Contributing Guide

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dev_scripts/ci_container_test.sh](.dev_scripts/ci_container_test.sh)
- [.dev_scripts/dockerci.sh](.dev_scripts/dockerci.sh)
- [.github/workflows/citest.yaml](.github/workflows/citest.yaml)
- [.github/workflows/lint.yaml](.github/workflows/lint.yaml)
- [MANIFEST.in](MANIFEST.in)
- [modelscope/pipelines/cv/ocr_utils/ops.py](modelscope/pipelines/cv/ocr_utils/ops.py)
- [modelscope/utils/device.py](modelscope/utils/device.py)
- [modelscope/utils/model_tag.py](modelscope/utils/model_tag.py)
- [modelscope/utils/test_utils.py](modelscope/utils/test_utils.py)
- [setup.cfg](setup.cfg)
- [tests/run.py](tests/run.py)
- [tests/run_analysis.py](tests/run_analysis.py)
- [tests/utils/case_file_analyzer.py](tests/utils/case_file_analyzer.py)
- [tests/utils/source_file_analyzer.py](tests/utils/source_file_analyzer.py)
- [tests/utils/test_device.py](tests/utils/test_device.py)

</details>



This document provides a comprehensive guide for contributing to the ModelScope framework, covering the development workflow, testing infrastructure, CI/CD pipeline, and code quality standards. It targets developers who want to understand how to contribute code, add new models/pipelines, and ensure their changes integrate smoothly with the existing system.

For information about using the testing framework for development, see [Testing Framework and CI](#11.1). For details about the plugin system and extending ModelScope, see [Plugin System and Extensions](#10.2).

## Development Workflow Overview

ModelScope uses a sophisticated multi-tier development and testing workflow that integrates smart test selection, parallel execution, and comprehensive quality checks.

### Development Environment Setup

The development environment relies on Docker containers for consistency and includes pre-commit hooks for code quality enforcement.

```mermaid
graph TB
    Developer["Developer Environment"]
    PreCommit["pre-commit hooks"]
    Docker["Docker CI Environment"]
    
    subgraph "Quality Gates"
        Linting["Linting (flake8, yapf, isort)"]
        TypeCheck["Type Checking"]
        TestSelection["Smart Test Selection"]
    end
    
    subgraph "Testing Tiers"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"] 
        ModelTests["Model-specific Tests"]
    end
    
    Developer --> PreCommit
    PreCommit --> Linting
    PreCommit --> TypeCheck
    Developer --> Docker
    Docker --> TestSelection
    TestSelection --> UnitTests
    TestSelection --> IntegrationTests
    TestSelection --> ModelTests
```

**Development Setup Workflow**
Sources: [.dev_scripts/ci_container_test.sh:1-50](), [.github/workflows/lint.yaml:1-23]()

## Testing Framework Architecture

ModelScope implements a three-tier testing system with intelligent test selection and parallel execution capabilities.

### Core Testing Components

```mermaid
graph TB
    subgraph "Test Orchestration"
        TestRunner["tests/run.py"]
        TestAnalysis["tests/run_analysis.py"]
        ConfigLoader["run_config.yaml"]
    end
    
    subgraph "Analysis Engine"
        SourceAnalyzer["source_file_analyzer.py"]
        CaseAnalyzer["case_file_analyzer.py"]
        DiffAnalyzer["Git Diff Analysis"]
    end
    
    subgraph "Execution Engine"
        ParallelRunner["Parallel Test Execution"]
        ContainerManager["Docker Container Management"]
        ResultCollector["Result Collection & Reporting"]
    end
    
    subgraph "Test Categories"
        PipelineTests["Pipeline Tests"]
        TrainerTests["Trainer Tests"]
        UtilityTests["Utility Tests"]
        ModelTests["Model-specific Tests"]
    end
    
    TestRunner --> TestAnalysis
    TestAnalysis --> SourceAnalyzer
    TestAnalysis --> CaseAnalyzer
    TestAnalysis --> DiffAnalyzer
    
    TestRunner --> ParallelRunner
    ParallelRunner --> ContainerManager
    ContainerManager --> ResultCollector
    
    TestAnalysis --> PipelineTests
    TestAnalysis --> TrainerTests
    TestAnalysis --> UtilityTests
    TestAnalysis --> ModelTests
```

**Testing Framework Core Architecture**
Sources: [tests/run.py:1-644](), [tests/run_analysis.py:1-400](), [tests/utils/case_file_analyzer.py:1-490]()

### Smart Test Selection System

The framework uses AST analysis to determine which tests need to run based on code changes:

```mermaid
graph LR
    subgraph "Input Analysis"
        GitDiff["Git Diff Analysis"]
        ModifiedFiles["Modified Files"]
        ImportMap["Import Dependency Map"]
    end
    
    subgraph "Dependency Resolution"
        ASTScanner["AST Scanner"]
        RegisterModules["Register Modules"]
        ImportChain["Import Chain Analysis"]
    end
    
    subgraph "Test Selection"
        TaskMapping["Task-to-Test Mapping"]
        TrainerMapping["Trainer-to-Test Mapping"]
        ComponentMapping["Component-to-Test Mapping"]
    end
    
    subgraph "Execution Strategy"
        IsolatedCases["Isolated Test Cases"]
        ParallelSuites["Parallel Test Suites"]
        NonParallelizable["Non-parallelizable Tests"]
    end
    
    GitDiff --> ModifiedFiles
    ModifiedFiles --> ImportMap
    ImportMap --> ASTScanner
    ASTScanner --> RegisterModules
    RegisterModules --> ImportChain
    
    ImportChain --> TaskMapping
    ImportChain --> TrainerMapping
    ImportChain --> ComponentMapping
    
    TaskMapping --> IsolatedCases
    TrainerMapping --> ParallelSuites
    ComponentMapping --> NonParallelizable
```

**Smart Test Selection Process**
Sources: [tests/run_analysis.py:149-308](), [tests/utils/source_file_analyzer.py:348-407]()

## CI/CD Pipeline Architecture

### GitHub Actions Integration

The CI pipeline integrates with GitHub Actions and uses self-hosted runners with GPU support:

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PushRelease["Push to release/*"]
        PullRequest["Pull Request"]
    end
    
    subgraph "CI Orchestration"
        GitHubActions[".github/workflows/citest.yaml"]
        SelfHostedRunner["modelscope-self-hosted-us"]
        DockerCI[".dev_scripts/dockerci.sh"]
    end
    
    subgraph "Environment Setup"
        GPUAllocation["GPU Resource Allocation"]
        ContainerSetup["Docker Container Setup"]
        DependencyInstall["Dependency Installation"]
    end
    
    subgraph "Execution Pipeline"
        LintCheck["pre-commit Linting"]
        TestSelection["Smart Test Selection"]
        ParallelExecution["Parallel Test Execution"]
        ResultAggregation["Result Aggregation"]
    end
    
    PushMaster --> GitHubActions
    PushRelease --> GitHubActions
    PullRequest --> GitHubActions
    
    GitHubActions --> SelfHostedRunner
    SelfHostedRunner --> DockerCI
    DockerCI --> GPUAllocation
    GPUAllocation --> ContainerSetup
    ContainerSetup --> DependencyInstall
    
    DependencyInstall --> LintCheck
    LintCheck --> TestSelection
    TestSelection --> ParallelExecution
    ParallelExecution --> ResultAggregation
```

**CI/CD Pipeline Flow**
Sources: [.github/workflows/citest.yaml:1-76](), [.dev_scripts/dockerci.sh:1-86]()

### Docker-based Testing Environment

The testing environment uses Docker containers with GPU support and resource isolation:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `IMAGE_NAME` | Docker image with ModelScope dependencies | Consistent testing environment |
| `MODELSCOPE_CACHE` | Shared model cache volume | Reduce download times |
| `GPU_ALLOCATION` | `--gpus="device=$gpu"` | GPU resource isolation |
| `CPU_SETS` | `--cpuset-cpus` | CPU core allocation |
| `PARALLEL_WORKERS` | Multiple container instances | Parallel test execution |

Sources: [.dev_scripts/dockerci.sh:18-81]()

## Code Quality and Standards

### Linting Configuration

ModelScope enforces code quality through multiple linting tools configured in `setup.cfg`:

| Tool | Purpose | Key Settings |
|------|---------|--------------|
| `flake8` | Code style and error checking | Max line length: 120, ignore F401/F403 |
| `yapf` | Code formatting | PEP8 style, split before operators |
| `isort` | Import sorting | Line length: 79, known packages defined |
| `codespell` | Spell checking | Ignore technical terms and abbreviations |

```mermaid
graph LR
    subgraph "Pre-commit Hooks"
        PreCommitConfig[".pre-commit-config.yaml"]
        LocalConfig[".pre-commit-config_local.yaml"]
    end
    
    subgraph "Linting Tools"
        Flake8["flake8: Code Style"]
        Yapf["yapf: Formatting"]
        Isort["isort: Import Sorting"]
        Codespell["codespell: Spell Check"]
    end
    
    subgraph "Quality Gates"
        StyleCheck["Code Style Check"]
        ImportOrder["Import Order Validation"]
        SpellCheck["Spelling Validation"]
        ErrorDetection["Error Detection"]
    end
    
    PreCommitConfig --> Flake8
    PreCommitConfig --> Yapf
    PreCommitConfig --> Isort
    PreCommitConfig --> Codespell
    
    Flake8 --> StyleCheck
    Flake8 --> ErrorDetection
    Yapf --> StyleCheck
    Isort --> ImportOrder
    Codespell --> SpellCheck
```

**Code Quality Pipeline**
Sources: [setup.cfg:1-29](), [.dev_scripts/ci_container_test.sh:9-22]()

## Adding New Components

### Registering New Models and Pipelines

When adding new models or pipelines, the testing system automatically detects them through decorator analysis:

```mermaid
graph TB
    subgraph "Component Registration"
        RegisterDecorator["@MODELS.register_module()"]
        PipelineDecorator["@PIPELINES.register_module()"]
        TrainerDecorator["@TRAINERS.register_module()"]
    end
    
    subgraph "AST Analysis Detection"
        SourceFileAnalyzer["AnalysisSourceFileRegisterModules"]
        DecoratorExtraction["Decorator Extraction"]
        ParameterExtraction["Parameter Extraction"]
    end
    
    subgraph "Test Mapping Generation"
        TaskPipelineMap["task_pipeline_test_suite_map"]
        TrainerTestMap["trainer_test_suite_map"]
        ComponentTestMap["Component Test Mapping"]
    end
    
    subgraph "Automatic Test Selection"
        ModifiedAnalysis["Modified Component Analysis"]
        RelatedTestSelection["Related Test Selection"]
        ExecutionPlanning["Test Execution Planning"]
    end
    
    RegisterDecorator --> SourceFileAnalyzer
    PipelineDecorator --> SourceFileAnalyzer
    TrainerDecorator --> SourceFileAnalyzer
    
    SourceFileAnalyzer --> DecoratorExtraction
    DecoratorExtraction --> ParameterExtraction
    ParameterExtraction --> TaskPipelineMap
    ParameterExtraction --> TrainerTestMap
    ParameterExtraction --> ComponentTestMap
    
    TaskPipelineMap --> ModifiedAnalysis
    TrainerTestMap --> ModifiedAnalysis
    ComponentTestMap --> ModifiedAnalysis
    ModifiedAnalysis --> RelatedTestSelection
    RelatedTestSelection --> ExecutionPlanning
```

**Component Registration and Test Discovery**
Sources: [tests/utils/source_file_analyzer.py:239-299](), [tests/utils/case_file_analyzer.py:302-355]()

### Test Case Structure Requirements

Test cases must follow specific patterns for automatic detection:

| Pattern | Purpose | Detection Method |
|---------|---------|------------------|
| `test_*.py` | Test file naming | File pattern matching |
| `class *TestCase(unittest.TestCase)` | Test class structure | AST class inheritance analysis |
| `def test_*()` | Test method naming | AST method name analysis |
| `pipeline(task='...')` calls | Pipeline usage | AST function call analysis |
| `build_trainer(name='...')` calls | Trainer usage | AST function call analysis |

Sources: [tests/utils/case_file_analyzer.py:17-62](), [tests/utils/case_file_analyzer.py:118-139]()

## Test Execution and Reporting

### Parallel Test Execution

The framework supports parallel test execution with resource management:

```python
# Key execution parameters from tests/run.py
PARALLEL_WORKERS = args.parallel  # Default: 1
NON_PARALLELIZABLE_SUITES = [
    'test_download_dataset.py',
    'test_hub_examples.py', 
    'test_hub_operation.py',
    # ... other hub-related tests
]
```

### Result Collection and Model Tagging

Test results are collected and can be submitted to a model tagging service:

```mermaid
graph LR
    subgraph "Test Execution"
        TestRunner["TimeCostTextTestRunner"]
        TestResult["TimeCostTextTestResult"]
        ResultCollection["collect_test_results()"]
    end
    
    subgraph "Result Processing"
        DataFrameConversion["test_cases_result_to_df()"]
        StatisticsCalculation["statistics_test_result()"]
        ModelInfoExtraction["get_case_model_info()"]
    end
    
    subgraph "Model Tagging"
        ModelTag["ModelTag.commit_ut_result()"]
        ResultSubmission["HTTP POST to tagging service"]
        StatusTracking["Model test status tracking"]
    end
    
    TestRunner --> TestResult
    TestResult --> ResultCollection
    ResultCollection --> DataFrameConversion
    DataFrameConversion --> StatisticsCalculation
    StatisticsCalculation --> ModelInfoExtraction
    ModelInfoExtraction --> ModelTag
    ModelTag --> ResultSubmission
    ResultSubmission --> StatusTracking
```

**Test Result Processing and Reporting**
Sources: [tests/run.py:119-151](), [tests/run.py:70-90](), [modelscope/utils/model_tag.py:173-184]()

## Troubleshooting Common Issues

### CI Test Failures

Common failure patterns and resolution strategies:

| Issue Type | Symptoms | Resolution |
|------------|----------|------------|
| Linting failures | Pre-commit hook failures | Run `pre-commit run --all-files` locally |
| GPU resource conflicts | Container startup failures | Check GPU allocation in `dockerci.sh` |
| Import dependency issues | Module not found errors | Update dependency analysis in source analyzer |
| Test isolation problems | Flaky test results | Move tests to non-parallelizable list |

### Development Environment Issues

1. **Pre-commit Hook Setup**: Install with `pip install -r requirements/tests.txt` and `pre-commit install`
2. **Docker Environment**: Ensure Docker has GPU access and sufficient resources
3. **Cache Issues**: Clear torch extensions cache with `rm -rf ~/.cache/torch_extensions`

Sources: [.dev_scripts/ci_container_test.sh:14-21](), [.dev_scripts/ci_container_test.sh:41-42]()