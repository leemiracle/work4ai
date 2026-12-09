# Page: AutoPrompt Overview

# AutoPrompt Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AutoPrompt system, explaining its purpose, architecture, and core capabilities for automated prompt generation using gradient-guided search. AutoPrompt enables masked language models to perform diverse NLP tasks including sentiment analysis, natural language inference, fact retrieval, and relation extraction without traditional fine-tuning.

For specific implementation details of the core algorithm, see [Core AutoPrompt Algorithm](#4). For information about the interactive demonstration interface, see [Interactive Demo Application](#2). For data processing infrastructure details, see [Data Processing Infrastructure](#3).

**Sources:** [README.md:1-168]()

## What is AutoPrompt

AutoPrompt is an automated method that uses gradient-guided search to create prompts for natural language processing tasks. The system demonstrates that masked language models (MLMs) have an innate ability to perform complex reasoning tasks through carefully constructed prompts containing optimized "trigger tokens."

The core innovation is the automatic discovery of trigger tokens - special tokens that, when inserted into prompt templates, significantly improve model performance on downstream tasks. Instead of manually crafting prompts or fine-tuning entire models, AutoPrompt optimizes only these trigger tokens using gradient information from the language model.

### Core Concepts

**Prompt Templates**: Structured patterns like `<s> {sentence} [T] [T] [T] [P] . </s>` where `{sentence}` represents input text, `[T]` denotes trigger tokens to be optimized, and `[P]` marks the prediction position for the `[MASK]` token.

**Trigger Tokens**: Automatically discovered tokens (e.g., `[T]` positions) that guide the language model toward correct predictions. These are optimized through gradient-based search rather than manual selection.

**Label Mapping**: Associations between task labels and specific tokens in the model's vocabulary, such as `{"0": ["worse"], "1": ["wonderful"]}` for sentiment analysis.

**Sources:** [README.md:1-48]()

## System Architecture Overview

The AutoPrompt system consists of several interconnected components working together to enable automated prompt generation and evaluation:

### High-Level Component Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        StreamlitApp["Streamlit Demo App<br/>app/run.py"]
        CLI["Command Line Interface<br/>autoprompt.create_trigger"]
    end
    
    subgraph "Core Algorithm Engine"
        CreateTrigger["create_trigger.py<br/>Main Algorithm"]
        LabelSearch["label_search.py<br/>Label Token Discovery"]
        Utils["utils.py<br/>Data Processing"]
    end
    
    subgraph "Model Integration"
        HFModels["HuggingFace Models<br/>BERT, RoBERTa"]
        GradientStorage["GradientStorage<br/>Hook System"]
        PredictWrapper["PredictWrapper<br/>Model Interface"]
    end
    
    subgraph "Data Processing"
        TriggerTemplatizer["TriggerTemplatizer<br/>Template Processing"]
        Collator["Collator<br/>Batch Processing"]
        DataLoaders["Dataset Loaders<br/>TSV/JSONL"]
    end
    
    subgraph "Assets and Data"
        SST2["SST-2 Dataset<br/>app/assets/*.jsonl"]
        PregenPrompts["Pre-generated Prompts<br/>prompts/*.jsonl"]
        ConfigFiles["Configuration<br/>requirements.txt"]
    end
    
    StreamlitApp --> CreateTrigger
    StreamlitApp --> Utils
    CLI --> CreateTrigger
    CLI --> LabelSearch
    
    CreateTrigger --> Utils
    CreateTrigger --> HFModels
    LabelSearch --> HFModels
    
    Utils --> TriggerTemplatizer
    Utils --> Collator
    Utils --> DataLoaders
    
    HFModels --> GradientStorage
    HFModels --> PredictWrapper
    
    CreateTrigger --> SST2
    StreamlitApp --> SST2
    StreamlitApp --> PregenPrompts
```

**Sources:** [README.md:1-168](), [requirements.txt:1-12]()

### Core Algorithm Flow

```mermaid
graph TD
    subgraph "Data Preparation"
        InputData["Training Data<br/>SST-2, T-REx, SICK"]
        Template["Prompt Template<br/>'<s> {sentence} [T] [T] [T] [P] . </s>'"]
        LabelMap["Label Mapping<br/>{'0': ['worse'], '1': ['wonderful']}"]
    end
    
    subgraph "Template Processing"
        TriggerTemplatizer["TriggerTemplatizer<br/>apply_template()"]
        MaskGeneration["Mask Generation<br/>trigger_mask, predict_mask"]
        BatchCollation["Collator<br/>create_batch()"]
    end
    
    subgraph "Optimization Loop"
        InitializeTriggers["Initialize Triggers<br/>random_init()"]
        ForwardPass["Model Forward Pass<br/>HuggingFace Model"]
        GradientCompute["Gradient Computation<br/>GradientStorage.backward()"]
        CandidateGen["Candidate Generation<br/>HotFlip Attack"]
        CandidateEval["Evaluate Candidates<br/>accuracy_score()"]
        UpdateBest["Update Best Triggers<br/>replace_trigger_tokens()"]
    end
    
    subgraph "Output Generation"
        OptimizedTriggers["Optimized Trigger Tokens"]
        PerformanceMetrics["Performance Metrics<br/>Accuracy, Loss"]
        LAMAFormat["LAMA Format Output<br/>--print-lama"]
    end
    
    InputData --> TriggerTemplatizer
    Template --> TriggerTemplatizer
    LabelMap --> TriggerTemplatizer
    
    TriggerTemplatizer --> MaskGeneration
    MaskGeneration --> BatchCollation
    BatchCollation --> InitializeTriggers
    
    InitializeTriggers --> ForwardPass
    ForwardPass --> GradientCompute
    GradientCompute --> CandidateGen
    CandidateGen --> CandidateEval
    CandidateEval --> ForwardPass
    CandidateEval --> UpdateBest
    UpdateBest --> ForwardPass
    
    UpdateBest --> OptimizedTriggers
    CandidateEval --> PerformanceMetrics
    OptimizedTriggers --> LAMAFormat
```

**Sources:** [README.md:39-105]()

## Key Capabilities and Task Support

AutoPrompt supports four primary NLP task categories, each with specialized template patterns and optimization approaches:

| Task Type | Template Pattern | Key Modules | Example Usage |
|-----------|------------------|-------------|---------------|
| Sentiment Analysis | `<s> {sentence} [T] [T] [T] [P] . </s>` | `create_trigger.py` | SST-2 sentiment classification |
| Natural Language Inference | `<s> {sentence_A} [P] [T] [T] [T] [T] {sentence_B} </s>` | `create_trigger.py` | SICK entailment detection |
| Fact Retrieval | `<s> {sub_label} [T] [T] [T] [P] . </s>` | `create_trigger.py` with `--print-lama` | T-REx knowledge probing |
| Relation Extraction | `[CLS] {context} [SEP] {sub_label} [T] [T] [T] [P] . [SEP]` | `create_trigger.py` with `--use-ctx` | Context-aware relation prediction |

### Model Compatibility

The system integrates with HuggingFace Transformers and supports multiple pre-trained language models:

- **BERT models**: `bert-base-cased`, `bert-large-cased` with `[CLS]`/`[SEP]` tokens
- **RoBERTa models**: `roberta-base`, `roberta-large` with `<s>`/`</s>` tokens
- **Custom tokenization**: Automatic handling of model-specific vocabularies and special tokens

**Sources:** [README.md:50-105](), [requirements.txt:6-7]()

## Integration Points and Extensibility

### Command-Line Interface Integration

The system provides comprehensive CLI access through the `autoprompt.create_trigger` module with configurable parameters:

- `--template`: Prompt template specification
- `--label-map`: JSON mapping of labels to vocabulary tokens  
- `--num-cand`: Number of candidate tokens per optimization step
- `--iters`: Maximum optimization iterations
- `--model-name`: HuggingFace model identifier

### Interactive Demo Integration  

The Streamlit web application (`app/run.py`) provides a user-friendly interface for:
- Real-time parameter configuration
- Dataset upload and manual entry
- Live training progress visualization
- Interactive testing of discovered prompts

### External System Integration

**LAMA Evaluation Framework**: AutoPrompt integrates with the LAMA (Language Model Analysis) framework for standardized knowledge probing evaluation using the `--print-lama` flag.

**HuggingFace Ecosystem**: Full compatibility with HuggingFace tokenizers, models, and datasets through the `transformers` library integration.

**Sources:** [README.md:119-158]()

## Development and Deployment Environment

The AutoPrompt system is designed for flexible deployment across different environments:

### Dependency Management

The system requires specific versions of key dependencies managed through `requirements.txt`:
- `torch==1.4.0`: PyTorch deep learning framework
- `transformers==2.9.1`: HuggingFace model integration  
- `streamlit==0.79.0`: Interactive web application framework
- `spacy==2.2.0`: Natural language processing utilities

### Container Support

Docker containerization enables consistent deployment across environments with pre-configured dependencies and model access. For detailed setup instructions, see [Development Environment Setup](#7).

**Sources:** [requirements.txt:1-12]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/.streamlit/config.toml](app/.streamlit/config.toml)
- [app/assets/icon.png](app/assets/icon.png)
- [app/run.py](app/run.py)
- [autoprompt/create_trigger.py](autoprompt/create_trigger.py)
- [autoprompt/utils.py](autoprompt/utils.py)

</details>



This document provides a comprehensive overview of the AutoPrompt system architecture, explaining how the main components work together to enable automated prompt generation for language models. It covers the interactive demo application, core trigger creation algorithm, data processing infrastructure, and their integration patterns.

For information about specific configuration parameters and user interface details, see [Configuration and Parameters](#2.1). For details about the core optimization algorithm, see [Trigger Creation Process](#4.1).

## Overall System Architecture

The AutoPrompt system consists of four main layers that work together to provide both interactive demonstration capabilities and programmatic access to the core algorithm:

```mermaid
graph TB
    subgraph "Interactive Demo Layer"
        StreamlitApp["Streamlit Web App<br/>app/run.py"]
        ArgsConfig["Args Configuration<br/>Lines 44-118"]
        UIComponents["UI Components<br/>Sidebar & Main Content"]
    end
    
    subgraph "Core Algorithm Engine"
        CreateTrigger["create_trigger.py<br/>Main Algorithm"]
        GradientStorage["GradientStorage<br/>Lines 22-35"]
        PredictWrapper["PredictWrapper<br/>Lines 38-54"]
        AccuracyFn["AccuracyFn<br/>Lines 57-104"]
        HotFlipAttack["hotflip_attack<br/>Lines 134-151"]
    end
    
    subgraph "Data Processing Layer"
        TriggerTemplatizer["TriggerTemplatizer<br/>utils.py Lines 107-193"]
        Collator["Collator<br/>utils.py Lines 57-81"]
        DatasetLoaders["Dataset Loaders<br/>load_trigger_dataset"]
        EncodeLabel["encode_label<br/>Lines 84-104"]
    end
    
    subgraph "Model & Infrastructure"
        GlobalData["GlobalData<br/>Lines 123-150"]
        PretrainedModels["HuggingFace Models<br/>BERT/RoBERTa"]
        TaskTokens["Task-Specific Tokens<br/>[T], [P], [Y]"]
    end
    
    StreamlitApp --> ArgsConfig
    StreamlitApp --> CreateTrigger
    ArgsConfig --> GlobalData
    
    CreateTrigger --> GradientStorage
    CreateTrigger --> PredictWrapper
    CreateTrigger --> AccuracyFn
    CreateTrigger --> HotFlipAttack
    
    CreateTrigger --> TriggerTemplatizer
    TriggerTemplatizer --> Collator
    TriggerTemplatizer --> EncodeLabel
    Collator --> DatasetLoaders
    
    GlobalData --> PretrainedModels
    TriggerTemplatizer --> TaskTokens
    
    GradientStorage --> GlobalData
    PredictWrapper --> GlobalData
```

**Sources:** [app/run.py:1-556](), [autoprompt/create_trigger.py:1-524](), [autoprompt/utils.py:1-381]()

## Core Algorithm Components

The AutoPrompt algorithm operates through a coordinated set of classes and functions that implement gradient-based trigger optimization:

```mermaid
graph TD
    subgraph "Model Interface Components"
        LoadPretrained["load_pretrained<br/>Lines 106-116"]
        GetEmbeddings["get_embeddings<br/>Lines 127-131"]
        GradStorage["GradientStorage<br/>Hook Registration"]
        PredWrapper["PredictWrapper<br/>Model Prediction"]
    end
    
    subgraph "Optimization Components"
        RunModel["run_model<br/>Lines 194-523"]
        HotFlip["hotflip_attack<br/>Candidate Generation"]
        ReplaceTrigger["replace_trigger_tokens<br/>Lines 154-164"]
        GetLoss["get_loss<br/>Lines 167-172"]
    end
    
    subgraph "Evaluation Components"
        AccuracyFunction["AccuracyFn<br/>Multi-token Label Support"]
        EvaluationLoop["Evaluation Loop<br/>Lines 406-419"]
    end
    
    subgraph "Data Flow"
        ModelInputs["model_inputs<br/>Tokenized Templates"]
        TriggerIds["trigger_ids<br/>Optimized Tokens"]
        Candidates["candidates<br/>HotFlip Results"]
        Labels["labels<br/>Encoded Labels"]
    end
    
    LoadPretrained --> GetEmbeddings
    GetEmbeddings --> GradStorage
    LoadPretrained --> PredWrapper
    
    RunModel --> HotFlip
    RunModel --> ReplaceTrigger
    RunModel --> GetLoss
    
    HotFlip --> Candidates
    ReplaceTrigger --> ModelInputs
    GetLoss --> AccuracyFunction
    
    GradStorage --> HotFlip
    PredWrapper --> EvaluationLoop
    AccuracyFunction --> EvaluationLoop
    
    ModelInputs --> PredWrapper
    TriggerIds --> ReplaceTrigger
    Candidates --> TriggerIds
    Labels --> AccuracyFunction
```

**Sources:** [autoprompt/create_trigger.py:22-172](), [autoprompt/create_trigger.py:194-523]()

## Template Processing and Data Flow

The system processes raw data through a sophisticated templating system that converts task inputs into model-ready formats:

```mermaid
graph LR
    subgraph "Input Processing"
        RawData["Raw Dataset<br/>{sentence, label}"]
        Template["Template String<br/>'{sentence} [T] [T] [T] [P].'"]
        LabelMap["Label Mapping<br/>{'0': 'negative', '1': 'positive'}"]
    end
    
    subgraph "TriggerTemplatizer Processing"
        FormatTemplate["Template Formatting<br/>__call__ Lines 153-157"]
        TokenizeText["Tokenizer Encoding<br/>Lines 164-168"]
        CreateMasks["Mask Generation<br/>Lines 170-175"]
        ProcessTokenTypes["Token Type Processing<br/>Lines 178-181"]
        EncodeLabels["Label Encoding<br/>Lines 184-191"]
    end
    
    subgraph "Collation and Batching"
        CollatorCall["Collator.__call__<br/>Lines 64-81"]
        PadSequences["pad_squeeze_sequence<br/>Lines 19-21"]
        BatchInputs["Batched Model Inputs<br/>{input_ids, attention_mask, etc}"]
    end
    
    subgraph "Model Ready Data"
        ModelInputDict["Model Input Dictionary"]
        TriggerMask["trigger_mask<br/>Boolean tensor"]
        PredictMask["predict_mask<br/>Boolean tensor"]
        LabelIds["Encoded Label IDs"]
    end
    
    RawData --> FormatTemplate
    Template --> FormatTemplate
    FormatTemplate --> TokenizeText
    TokenizeText --> CreateMasks
    CreateMasks --> ProcessTokenTypes
    ProcessTokenTypes --> EncodeLabels
    LabelMap --> EncodeLabels
    
    EncodeLabels --> CollatorCall
    CollatorCall --> PadSequences
    PadSequences --> BatchInputs
    
    BatchInputs --> ModelInputDict
    CreateMasks --> TriggerMask
    CreateMasks --> PredictMask
    EncodeLabels --> LabelIds
```

**Sources:** [autoprompt/utils.py:107-193](), [autoprompt/utils.py:57-81](), [autoprompt/utils.py:84-104]()

## Interactive Demo Integration

The Streamlit application provides a user-friendly interface that integrates all system components while maintaining caching for performance:

```mermaid
graph TB
    subgraph "Streamlit Interface"
        StreamlitRun["run()<br/>Lines 426-554"]
        ArgsFromStreamlit["Args.from_streamlit<br/>Lines 63-118"]
        DatasetModes["Dataset Input Modes<br/>Manual/CSV/Example"]
    end
    
    subgraph "Caching Layer"
        GlobalDataCache["GlobalData.from_pretrained<br/>@st.cache Lines 133-150"]
        RunAutopromptCache["run_autoprompt<br/>@st.cache Lines 167-329"]
        CacheTest["CacheTest<br/>Cache Validation"]
    end
    
    subgraph "Core Integration"
        LoadTriggerDataset["load_trigger_dataset<br/>Lines 159-163"]
        TriggerTemplatizer2["TriggerTemplatizer<br/>Template Creation"]
        CreateTriggerExecution["Core Algorithm Execution<br/>Lines 208-302"]
    end
    
    subgraph "Results Processing"
        PredictTest["predict_test<br/>Lines 332-358"]
        ResultsDisplay["Results Visualization<br/>DataFrames & Progress"]
    end
    
    StreamlitRun --> ArgsFromStreamlit
    StreamlitRun --> DatasetModes
    ArgsFromStreamlit --> RunAutopromptCache
    DatasetModes --> RunAutopromptCache
    
    RunAutopromptCache --> GlobalDataCache
    RunAutopromptCache --> CacheTest
    GlobalDataCache --> TriggerTemplatizer2
    
    TriggerTemplatizer2 --> LoadTriggerDataset
    LoadTriggerDataset --> CreateTriggerExecution
    CreateTriggerExecution --> PredictTest
    
    PredictTest --> ResultsDisplay
    RunAutopromptCache --> ResultsDisplay
```

**Sources:** [app/run.py:166-329](), [app/run.py:426-554](), [app/run.py:332-358]()

## Component Dependencies and Integration Points

The system architecture relies on several key integration points that coordinate between components:

| Component | Key Classes/Functions | Integration Points | Purpose |
|-----------|----------------------|-------------------|---------|
| **Demo App** | `Args`, `GlobalData`, `run_autoprompt` | Streamlit caching, dataset loading | User interface and workflow orchestration |
| **Core Algorithm** | `GradientStorage`, `PredictWrapper`, `AccuracyFn` | Model hooks, gradient computation | Trigger optimization and evaluation |
| **Data Processing** | `TriggerTemplatizer`, `Collator` | Tokenizer integration, batch processing | Template processing and data preparation |
| **Model Interface** | `load_pretrained`, `get_embeddings` | HuggingFace transformers | Model loading and embedding access |

The integration follows a clear dependency hierarchy where the demo app orchestrates high-level workflows, the core algorithm handles optimization logic, and data processing components provide the necessary data transformations. Each component maintains clean interfaces that allow for modular testing and development.

**Sources:** [app/run.py:44-150](), [autoprompt/create_trigger.py:22-116](), [autoprompt/utils.py:107-193]()

---

# Page: Interactive Demo Application

# Interactive Demo Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/.streamlit/config.toml](app/.streamlit/config.toml)
- [app/assets/icon.png](app/assets/icon.png)
- [app/run.py](app/run.py)

</details>



This document covers the Streamlit web application that provides an interactive demonstration interface for the AutoPrompt system. The demo allows users to experiment with automatic prompt generation through a browser-based interface without needing command-line knowledge.

For information about the core AutoPrompt algorithm implementation, see [Core AutoPrompt Algorithm](#4). For details about the underlying data processing utilities, see [Data Processing Infrastructure](#3).

## Application Architecture

The interactive demo is built using Streamlit and provides a complete web interface for the AutoPrompt system. The application follows a modular architecture with clear separation between UI components, data processing, and core algorithm execution.

```mermaid
graph TB
    subgraph "UI Layer"
        StreamlitApp["run()"]
        Sidebar["Args.from_streamlit()"]
        MainContent["Dataset Input & Results"]
        ProgressDisplay["Progress Bar & Live Updates"]
    end
    
    subgraph "Configuration Management"
        ArgsClass["Args (dataclass)"]
        CacheTest["CacheTest (dataclass)"]
        GlobalData["GlobalData (dataclass)"]
    end
    
    subgraph "Data Input Methods"
        ManualInput["manual_dataset()"]
        CSVUpload["csv_dataset()"]
        DatasetClass["Dataset (dataclass)"]
    end
    
    subgraph "Core Processing"
        RunAutoprompt["run_autoprompt()"]
        PredictTest["predict_test()"]
        TriggerCreation["ct.create_trigger"]
    end
    
    subgraph "Model Management"
        ModelLoading["GlobalData.from_pretrained()"]
        Caching["@st.cache"]
        HuggingFaceModels["Transformers Models"]
    end
    
    StreamlitApp --> Sidebar
    StreamlitApp --> MainContent
    Sidebar --> ArgsClass
    MainContent --> ManualInput
    MainContent --> CSVUpload
    ManualInput --> DatasetClass
    CSVUpload --> DatasetClass
    
    StreamlitApp --> RunAutoprompt
    RunAutoprompt --> GlobalData
    RunAutoprompt --> TriggerCreation
    GlobalData --> ModelLoading
    ModelLoading --> HuggingFaceModels
    
    RunAutoprompt --> ProgressDisplay
    RunAutoprompt --> PredictTest
```

**Sources:** [app/run.py:1-556]()

## User Interaction Flow

The demo application provides three distinct modes for data input and a streamlined workflow for prompt generation and testing.

```mermaid
graph TD
    UserAccess["User Access Browser"]
    ConfigSidebar["Configure Parameters in Sidebar"]
    ChooseMode{Choose Data Input Mode}
    
    subgraph "Data Input Options"
        ExampleData["Example Data Mode<br/>manual_dataset(use_defaults=True)"]
        ManualInput["Manual Input Mode<br/>manual_dataset(use_defaults=False)"]
        CSVUpload["CSV Upload Mode<br/>csv_dataset()"]
    end
    
    TrainButton["Click Train Button"]
    
    subgraph "Training Process"
        CacheCheck{Cache Check}
        RunTraining["run_autoprompt()"]
        ShowProgress["Display Progress Bar"]
        UpdateTriggers["Live Trigger Updates"]
    end
    
    subgraph "Results Display"
        FinalTriggers["Show Final Triggers"]
        TrainingResults["Display Training Results Table"]
        AccuracyMetrics["Show Accuracy Metrics"]
    end
    
    TestInterface["Interactive Test Interface"]
    PredictNew["predict_test() for New Sentences"]
    
    UserAccess --> ConfigSidebar
    ConfigSidebar --> ChooseMode
    ChooseMode --> ExampleData
    ChooseMode --> ManualInput
    ChooseMode --> CSVUpload
    
    ExampleData --> TrainButton
    ManualInput --> TrainButton
    CSVUpload --> TrainButton
    
    TrainButton --> CacheCheck
    CacheCheck -->|Cache Miss| RunTraining
    CacheCheck -->|Cache Hit| FinalTriggers
    
    RunTraining --> ShowProgress
    ShowProgress --> UpdateTriggers
    UpdateTriggers --> FinalTriggers
    
    FinalTriggers --> TrainingResults
    TrainingResults --> AccuracyMetrics
    AccuracyMetrics --> TestInterface
    TestInterface --> PredictNew
```

**Sources:** [app/run.py:426-554](), [app/run.py:495-518]()

## Core Application Components

### Configuration Management Classes

The application uses several dataclasses to manage configuration and state:

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `Args` | Training configuration | `template`, `model_name`, `iters`, `num_cand` |
| `GlobalData` | Model and tokenizer cache | `model`, `tokenizer`, `embeddings`, `predictor` |
| `Dataset` | Training data container | `train`, `label_map` |
| `CacheTest` | Cache invalidation control | `is_test` |

The `Args` class implements a `from_streamlit()` class method that creates configuration from Streamlit UI widgets:

**Sources:** [app/run.py:28-151]()

### Model Loading and Caching

The application implements sophisticated caching to avoid reloading models unnecessarily. The `GlobalData.from_pretrained()` method is decorated with `@st.cache(allow_output_mutation=True)` to cache loaded models across sessions.

```mermaid
graph LR
    subgraph "Model Loading Pipeline"
        UserSelectModel["User Selects Model<br/>'roberta-large' or 'bert-base-cased'"]
        CacheCheck{Cache Check}
        LoadPretrained["ct.load_pretrained()"]
        
        subgraph "Model Components"
            Config["PretrainedConfig"]
            Model["PreTrainedModel"]
            Tokenizer["PreTrainedTokenizer"]
            Embeddings["torch.nn.Module"]
        end
        
        GradientStorage["ct.GradientStorage"]
        PredictWrapper["ct.PredictWrapper"]
        DeviceMove["model.to(device)"]
    end
    
    UserSelectModel --> CacheCheck
    CacheCheck -->|Cache Miss| LoadPretrained
    LoadPretrained --> Config
    LoadPretrained --> Model
    LoadPretrained --> Tokenizer
    
    Model --> DeviceMove
    DeviceMove --> Embeddings
    Embeddings --> GradientStorage
    Model --> PredictWrapper
```

**Sources:** [app/run.py:132-151](), [app/run.py:172]()

### Data Input Methods

The application provides three methods for users to input training data:

#### Manual Data Input
- Configurable number of training instances (4-32)
- Text input fields for sentences and labels
- Real-time validation for completeness and label diversity

#### CSV Upload
- File upload with header validation
- Automatic label extraction and mapping
- Size limit of 64 rows maximum

#### Example Data
- Pre-loaded SST-2 sentiment analysis examples
- Defaults from `assets/sst2_train.jsonl`

**Sources:** [app/run.py:361-424](), [app/run.py:24-25]()

## Training Process Integration

The demo application integrates with the core AutoPrompt algorithm through the `run_autoprompt()` function, which serves as the bridge between the Streamlit UI and the underlying optimization process.

```mermaid
graph TB
    subgraph "UI Integration Layer"
        StreamlitProgress["st.progress()"]
        TriggerPlaceholder["st.empty() for Live Updates"]
        TrainButton["Train Button Click"]
    end
    
    subgraph "Core Training Loop"
        RunAutoprompt["run_autoprompt()"]
        InitializeTriggers["Initialize Trigger Tokens"]
        
        subgraph "Iteration Loop"
            ComputeGradients["Compute Loss Gradients"]
            GenerateCandidates["ct.hotflip_attack()"]
            EvaluateCandidates["Evaluate Candidate Performance"]
            UpdateBest["Update Best Triggers"]
        end
        
        ProgressUpdates["Update Progress Bar"]
        LiveTriggerDisplay["Display Current Triggers"]
    end
    
    subgraph "Result Processing"
        FinalTriggers["Extract Final Trigger Tokens"]
        TrainPredictions["predict_test() on Training Data"]
        AccuracyCalculation["Calculate Final Accuracy"]
    end
    
    TrainButton --> RunAutoprompt
    RunAutoprompt --> InitializeTriggers
    InitializeTriggers --> ComputeGradients
    
    ComputeGradients --> GenerateCandidates
    GenerateCandidates --> EvaluateCandidates
    EvaluateCandidates --> UpdateBest
    UpdateBest --> ComputeGradients
    
    ComputeGradients --> ProgressUpdates
    UpdateBest --> LiveTriggerDisplay
    ProgressUpdates --> StreamlitProgress
    LiveTriggerDisplay --> TriggerPlaceholder
    
    UpdateBest --> FinalTriggers
    FinalTriggers --> TrainPredictions
    TrainPredictions --> AccuracyCalculation
```

**Sources:** [app/run.py:166-329](), [app/run.py:208-302]()

### Real-time Progress Display

The application provides live updates during training through several mechanisms:

- **Progress Bar**: Updated each iteration using `st.progress(float(i)/args.iters)`
- **Live Trigger Display**: Shows current trigger tokens using `trigger_placeholder.markdown()`
- **Candidate Evaluation**: Progress bar using `tqdm` for candidate evaluation steps

**Sources:** [app/run.py:205-214](), [app/run.py:247]()

## Results Visualization and Testing

After training completion, the application displays comprehensive results and provides an interactive testing interface.

### Results Display Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Final Triggers | `st.markdown()` with trigger tokens | Show optimized trigger sequence |
| Training Results Table | `pd.DataFrame().style.highlight_min()` | Compare loss values across labels |
| Accuracy Metrics | `st.write()` with percentage | Display final training accuracy |
| Test Interface | `st.text_input()` for new sentences | Allow interactive prediction |

### Interactive Testing Flow

```mermaid
graph LR
    subgraph "Test Interface"
        UserInput["st.text_input('Sentence')"]
        PredictButton["Automatic Prediction"]
    end
    
    subgraph "Prediction Pipeline"
        CreateInputs["templatizer() with User Text"]
        ApplyTriggers["ct.replace_trigger_tokens()"]
        ModelPrediction["predictor() with Optimized Triggers"]
        CalculateLosses["Loss for Each Label"]
    end
    
    subgraph "Results Display"
        ResultsTable["pd.DataFrame() with Losses"]
        HighlightMin["style.highlight_min() for Best Prediction"]
    end
    
    UserInput --> PredictButton
    PredictButton --> CreateInputs
    CreateInputs --> ApplyTriggers
    ApplyTriggers --> ModelPrediction
    ModelPrediction --> CalculateLosses
    CalculateLosses --> ResultsTable
    ResultsTable --> HighlightMin
```

**Sources:** [app/run.py:332-358](), [app/run.py:532-534]()

## Application Configuration

### Streamlit Configuration

The application includes custom Streamlit configuration in `config.toml`:

- **CORS Settings**: Disabled for local development
- **XSRF Protection**: Disabled for local development  
- **Theme Settings**: Commented out but includes dark theme options

### UI Customization

The application uses several UI customization techniques:

- **Custom Icon**: Displays AutoPrompt logo in sidebar using `st.sidebar.image()`
- **Highlight Colors**: Uses `HIGHLIGHT_COLOR = '#eec66d'` for result highlighting
- **Educational Content**: Includes explanatory text about prompting and AutoPrompt methodology

**Sources:** [app/.streamlit/config.toml:1-13](), [app/run.py:23](), [app/run.py:428-494]()

## Error Handling and Validation

The application implements several validation mechanisms:

### Data Validation
- **Empty Fields**: Warns users about incomplete manual input
- **Label Diversity**: Requires at least 2 different labels
- **Dataset Size**: Limits CSV uploads to 64 rows maximum
- **Template Fields**: Validates that template placeholders match dataset columns

### Runtime Error Handling
- **Insufficient Data**: Handles cases where accumulation steps exceed available data
- **KeyError**: Catches missing template fields and provides helpful error messages
- **Cache Management**: Uses `CacheMiss` exception for cache invalidation control

**Sources:** [app/run.py:382-388](), [app/run.py:413-415](), [app/run.py:196-200](), [app/run.py:37-38]()

---

# Page: Configuration and Parameters

# Configuration and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/.streamlit/config.toml](app/.streamlit/config.toml)
- [app/assets/icon.png](app/assets/icon.png)
- [app/run.py](app/run.py)

</details>



This document covers the configuration system and parameters for the AutoPrompt interactive demo application. It details how users configure training parameters through the Streamlit interface, how these parameters are processed and validated, and their effects on the AutoPrompt algorithm execution.

For information about the core AutoPrompt algorithm parameters used in command-line execution, see [Command-Line Interface](#4.2). For details about the user interface components that display these configuration options, see [User Interface Components](#2.2).

## Configuration Architecture

The demo application uses a centralized configuration system built around the `Args` dataclass, which serves as the bridge between user interface inputs and the core AutoPrompt algorithm parameters.

### Configuration Parameter Flow

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI_SIDEBAR["Streamlit Sidebar\nParameter Widgets"]
        UI_TEMPLATE["Template Text Input"]
        UI_MODEL["Model Selection"]
        UI_ITERS["Iterations Input"]
        UI_CAND["Candidates Input"] 
        UI_ACCUM["Accumulation Steps"]
    end
    
    subgraph "Configuration Processing"
        ARGS_FROM_ST["Args.from_streamlit()"]
        ARGS_DATACLASS["Args dataclass\nFrozen & Hashable"]
        VALIDATION["Parameter Validation\nRange Checking"]
    end
    
    subgraph "Algorithm Integration"
        RUN_AUTOPROMPT["run_autoprompt()"]
        CORE_ALGORITHM["AutoPrompt Core\nTrigger Creation"]
        MODEL_LOADING["Model Loading\nGlobalData.from_pretrained()"]
    end
    
    UI_SIDEBAR --> ARGS_FROM_ST
    UI_TEMPLATE --> ARGS_FROM_ST
    UI_MODEL --> ARGS_FROM_ST
    UI_ITERS --> ARGS_FROM_ST
    UI_CAND --> ARGS_FROM_ST
    UI_ACCUM --> ARGS_FROM_ST
    
    ARGS_FROM_ST --> ARGS_DATACLASS
    ARGS_DATACLASS --> VALIDATION
    VALIDATION --> RUN_AUTOPROMPT
    
    RUN_AUTOPROMPT --> MODEL_LOADING
    RUN_AUTOPROMPT --> CORE_ALGORITHM
```

**Sources:** [app/run.py:44-118](), [app/run.py:62-118](), [app/run.py:167-329]()

## Core Configuration Classes

### Args Dataclass

The `Args` dataclass centralizes all configuration parameters and ensures they are immutable and hashable for Streamlit caching.

```mermaid
classDiagram
    class Args {
        +str template
        +str model_name
        +int iters
        +int num_cand
        +int accumulation_steps
        +int seed = 0
        +int sentence_size = 64
        +bool tokenize_labels = True
        +bool filter = False
        +initial_trigger = None
        +str label_field = "label"
        +int bsz = 32
        +int eval_size = 1
        +from_streamlit() Args
    }
    
    class StreamlitUI {
        +selectbox() model_name
        +number_input() iters
        +number_input() num_cand
        +number_input() accumulation_steps
        +text_input() template
    }
    
    class GlobalData {
        +device torch.device
        +config PretrainedConfig
        +model PreTrainedModel
        +tokenizer PreTrainedTokenizer
        +embeddings Module
        +embedding_gradient GradientStorage
        +predictor PredictWrapper
        +from_pretrained() GlobalData
    }
    
    StreamlitUI --> Args : creates via from_streamlit()
    Args --> GlobalData : model_name parameter
```

**Sources:** [app/run.py:43-61](), [app/run.py:122-151]()

## User-Configurable Parameters

### Model Selection

| Parameter | Type | Options | Default | Description |
|-----------|------|---------|---------|-------------|
| `model_name` | str | `roberta-large`, `bert-base-cased` | `roberta-large` | Pre-trained language model for trigger search |

The model selection affects memory usage, performance, and trigger quality. RoBERTa-Large typically provides better results but requires more computational resources.

### Search Algorithm Parameters

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `iters` | int | 1-100 | 10 | Number of trigger search iterations |
| `num_cand` | int | 1-100 | 25 | Candidate trigger tokens evaluated per iteration |
| `accumulation_steps` | int | 1-10 | 1 | Gradient accumulation steps for training |

### Template Configuration

The template parameter accepts a string with special placeholders:
- `{sentence}`: Task-specific input field placeholder
- `[T]`: Trigger token placeholder (learned automatically)
- `[P]`: Prediction token placeholder (where model predicts)

**Default Template:** `"{sentence} [T] [T] [T] [P]."`

**Sources:** [app/run.py:66-93](), [app/run.py:96-111]()

## Fixed System Parameters

These parameters are not configurable through the UI but affect system behavior:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `seed` | 0 | Random seed for reproducibility |
| `sentence_size` | 64 | Maximum input sequence length |
| `tokenize_labels` | true | Whether to tokenize label strings |
| `bsz` | 32 | Batch size for training |
| `eval_size` | 1 | Evaluation batch size |
| `label_field` | "label" | Expected label field name in data |

**Sources:** [app/run.py:53-61]()

## Parameter Validation and Effects

### Validation Flow

```mermaid
graph TD
    subgraph "Input Validation"
        RANGE_CHECK["Range Validation\n1 ≤ iters ≤ 100\n1 ≤ num_cand ≤ 100\n1 ≤ accumulation_steps ≤ 10"]
        MODEL_CHECK["Model Availability\nroberta-large\nbert-base-cased"]
        TEMPLATE_CHECK["Template Validation\nContains {sentence}\nContains [T] tokens\nContains [P] token"]
    end
    
    subgraph "Runtime Validation"
        DATA_SIZE_CHECK["Dataset Size Check\naccumulation_steps ≤ dataset_size / 2"]
        MEMORY_CHECK["Memory Requirements\nBased on model_name\nBatch size constraints"]
    end
    
    subgraph "Error Handling"
        WARNINGS["st.warning() Messages"]
        RUNTIME_ERRORS["Runtime Exceptions"]
        CACHE_MISSES["CacheMiss Exceptions"]
    end
    
    RANGE_CHECK --> DATA_SIZE_CHECK
    MODEL_CHECK --> MEMORY_CHECK
    TEMPLATE_CHECK --> WARNINGS
    
    DATA_SIZE_CHECK --> RUNTIME_ERRORS
    MEMORY_CHECK --> CACHE_MISSES
```

**Sources:** [app/run.py:71-93](), [app/run.py:196-200](), [app/run.py:224-228]()

## Configuration Impact on Algorithm Performance

### Iteration Count Effects

- **Low iterations (1-5):** Fast execution, potentially suboptimal triggers
- **Medium iterations (6-20):** Balanced performance and quality
- **High iterations (21-100):** Better triggers, longer execution time

### Candidate Count Effects

- **Low candidates (1-10):** Limited search space, faster per iteration
- **Medium candidates (11-50):** Good exploration vs. speed tradeoff  
- **High candidates (51-100):** Thorough search, slower execution

### Accumulation Steps Effects

- **Single step (1):** Noisy gradients, unstable search
- **Multiple steps (2-5):** Smoother gradients, better convergence
- **Many steps (6-10):** Stable but may require larger datasets

**Sources:** [app/run.py:220-244](), [app/run.py:246-292]()

## Streamlit Configuration Files

### Application Configuration

The Streamlit application uses configuration in `app/.streamlit/config.toml`:

```toml
[server]
enableCORS = false
enableXsrfProtection = false
```

This configuration disables CORS and XSRF protection for simplified demo deployment.

**Sources:** [app/.streamlit/config.toml:1-3]()

## Caching and Performance Configuration

The `Args` dataclass is designed with `eq=True` and `frozen=True` to enable proper Streamlit caching:

```mermaid
graph LR
    subgraph "Caching Strategy"
        ARGS_HASH["Args.__hash__()\nGenerated from dataclass"]
        CACHE_KEY["Streamlit Cache Key\nBased on Args hash"]
        CACHE_HIT["Cache Hit\nReuse previous results"]
        CACHE_MISS["Cache Miss\nRun new computation"]
    end
    
    subgraph "Cache Dependencies"
        MODEL_CACHE["@st.cache\nGlobalData.from_pretrained()"]
        RUN_CACHE["@st.cache\nrun_autoprompt()"]
        CACHE_TEST["CacheTest\nPrevents unwanted caching"]
    end
    
    ARGS_HASH --> CACHE_KEY
    CACHE_KEY --> CACHE_HIT
    CACHE_KEY --> CACHE_MISS
    
    MODEL_CACHE --> RUN_CACHE
    CACHE_TEST --> RUN_CACHE
```

**Sources:** [app/run.py:41-43](), [app/run.py:133](), [app/run.py:166]()

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/.streamlit/config.toml](app/.streamlit/config.toml)
- [app/assets/bert-mouth.png](app/assets/bert-mouth.png)
- [app/assets/icon.png](app/assets/icon.png)
- [app/assets/sst2_dev.jsonl](app/assets/sst2_dev.jsonl)
- [app/assets/sst2_train.jsonl](app/assets/sst2_train.jsonl)
- [app/assets/template.png](app/assets/template.png)
- [app/run.py](app/run.py)

</details>



This document provides comprehensive documentation of the Streamlit web interface components that make up the AutoPrompt interactive demo application. It covers the UI elements, data input methods, configuration interfaces, and result visualization components implemented in the web application layer.

For information about the underlying AutoPrompt algorithm and data processing, see [Core AutoPrompt Algorithm](#4). For details about configuration parameters and their effects, see [Configuration and Parameters](#2.1).

## Overview of UI Architecture

The AutoPrompt demo interface is implemented as a Streamlit web application that provides an interactive environment for experimenting with automated prompt generation. The interface consists of several key component groups that work together to provide a complete user experience from configuration through results analysis.

```mermaid
graph TB
    subgraph "Streamlit Application Structure"
        run["run() Function<br/>Main Entry Point"]
        config["Args.from_streamlit()<br/>Configuration Sidebar"]
        dataset["Dataset Input Components<br/>manual_dataset() & csv_dataset()"]
        train["run_autoprompt()<br/>Training Execution"]
        results["Results Display<br/>DataFrames & Metrics"]
        test["predict_test()<br/>Interactive Testing"]
    end
    
    subgraph "UI State Management"
        cache["@st.cache Decorators<br/>Model & Training Caching"]
        progress["st.progress()<br/>Real-time Updates"]
        placeholders["st.empty()<br/>Dynamic Content"]
        buttons["st.button()<br/>User Actions"]
    end
    
    run --> config
    run --> dataset
    run --> train
    run --> results
    run --> test
    
    train --> cache
    train --> progress
    train --> placeholders
    results --> placeholders
    dataset --> buttons
```

**Sources:** [app/run.py:426-554]()

## Configuration Interface Components

The configuration interface is implemented through `Args.from_streamlit()` which creates a sidebar with parameter controls. This component uses Streamlit's sidebar widgets to collect user-configurable training parameters.

```mermaid
graph LR
    subgraph "Configuration Sidebar Components"
        image["st.sidebar.image()<br/>AutoPrompt Logo"]
        model["st.sidebar.selectbox()<br/>Model Selection"]
        iters["st.sidebar.number_input()<br/>Iteration Count"]
        candidates["st.sidebar.number_input()<br/>Candidate Count"]  
        accum["st.sidebar.number_input()<br/>Accumulation Steps"]
        template["st.sidebar.text_input()<br/>Template String"]
        help["Help Text<br/>Markdown Documentation"]
    end
    
    subgraph "Args Dataclass"
        args_obj["Args(template, model_name,<br/>iters, num_cand, accumulation_steps)"]
    end
    
    image --> args_obj
    model --> args_obj
    iters --> args_obj
    candidates --> args_obj
    accum --> args_obj
    template --> args_obj
    help --> args_obj
```

The sidebar includes comprehensive help documentation for template syntax, explaining the use of `{sentence}`, `[T]` (trigger tokens), and `[P]` (prediction tokens) placeholders. The configuration state is encapsulated in the frozen `Args` dataclass for consistent parameter management.

**Sources:** [app/run.py:44-119]()

## Data Input Components

The application provides multiple data input methods through a radio button selection interface that switches between different input modes.

### Input Mode Selection

```mermaid
graph TD
    radio["st.radio()<br/>Dataset Input Mode"]
    
    radio --> example["Example Data<br/>manual_dataset(use_defaults=True)"]
    radio --> manual["Manual Input<br/>manual_dataset(use_defaults=False)"]
    radio --> csv["CSV Upload<br/>csv_dataset()"]
    
    subgraph "Dataset Object"
        dataset_obj["Dataset(train, label_map)"]
    end
    
    example --> dataset_obj
    manual --> dataset_obj
    csv --> dataset_obj
```

### Manual Data Input Interface

The `manual_dataset()` function creates a dynamic form with configurable number of training instances:

```mermaid
graph LR
    subgraph "Manual Input Components"
        slider["st.slider()<br/>Number of Train Instances"]
        cols["st.beta_columns([3,1])<br/>Data/Label Layout"]
        
        subgraph "Instance Input Loop"
            text_input["st.text_input()<br/>Train Instance"]
            label_input["st.text_input()<br/>Train Label"]
        end
    end
    
    subgraph "Validation Logic"
        empty_check["Empty Field Validation"]
        label_check["Minimum Label Count"]
        warning["st.warning()<br/>Error Messages"]
        stop["st.stop()<br/>Execution Halt"]
    end
    
    slider --> text_input
    cols --> text_input
    cols --> label_input
    text_input --> empty_check
    label_input --> label_check
    empty_check --> warning
    label_check --> warning
    warning --> stop
```

**Sources:** [app/run.py:361-394]()

### CSV Upload Interface

The `csv_dataset()` function handles file uploads with validation:

```mermaid
graph TD
    subgraph "CSV Upload Flow"
        uploader["st.file_uploader()<br/>CSV File Input"]
        decode["StringIO & csv.DictReader<br/>File Processing"]
        validate["Size & Format Validation<br/>(max 64 rows)"]
        labels["Label Extraction<br/>set(x['label'])"]
        
        subgraph "Error Handling"
            size_error["ValueError<br/>Dataset Too Large"]
            format_error["Missing 'label' Column"]
        end
    end
    
    uploader --> decode
    decode --> validate
    validate --> size_error
    validate --> labels
    decode --> format_error
```

**Sources:** [app/run.py:396-424]()

## Training Execution Interface

The training execution interface manages the core AutoPrompt algorithm execution with real-time progress updates and intermediate result display.

```mermaid
graph TB
    subgraph "Training UI Components"
        button["st.button('Train')<br/>Training Trigger"]
        progress_bar["st.progress()<br/>Iteration Progress"]
        trigger_display["st.empty()<br/>Current Trigger Tokens"]
        cache_wrapper["@st.cache<br/>run_autoprompt() Caching"]
    end
    
    subgraph "Training State Management"
        cache_test["CacheTest(is_test)<br/>Cache Control"]
        cache_miss["CacheMiss Exception<br/>Cache Invalidation"]
        global_data["GlobalData.from_pretrained()<br/>Model Loading"]
    end
    
    button --> cache_wrapper
    cache_wrapper --> cache_test
    cache_test --> cache_miss
    cache_wrapper --> global_data
    global_data --> progress_bar
    progress_bar --> trigger_display
```

The training loop provides real-time feedback through progress indicators and dynamic trigger token display:

```mermaid
graph LR
    subgraph "Training Loop UI Updates"
        iteration_loop["for i in range(args.iters)"]
        progress_update["progress.progress(float(i)/args.iters)"]
        trigger_tokens["tokenizer.convert_ids_to_tokens()"]
        markdown_display["trigger_placeholder.markdown()"]
    end
    
    iteration_loop --> progress_update
    iteration_loop --> trigger_tokens
    trigger_tokens --> markdown_display
```

**Sources:** [app/run.py:166-329]()

## Results Display and Visualization

The results display system uses pandas DataFrames with custom styling to present training outcomes and model predictions.

```mermaid
graph TD
    subgraph "Results Display Components"
        final_trigger["st.markdown()<br/>Final Trigger Tokens"]
        dataframe["st.dataframe()<br/>Styled Results Table"]
        accuracy["st.write()<br/>Accuracy Metric"]
        highlight["DataFrame.style.highlight_min()<br/>Visual Styling"]
    end
    
    subgraph "Data Processing"
        predict_output["predict_test()<br/>Generate Predictions"]
        pandas_df["pd.DataFrame(train_output)<br/>Tabular Format"]
        highlight_color["HIGHLIGHT_COLOR = '#eec66d'<br/>Styling Constant"]
    end
    
    predict_output --> pandas_df
    pandas_df --> highlight
    highlight_color --> highlight
    highlight --> dataframe
    final_trigger --> dataframe
    dataframe --> accuracy
```

The results table shows predictions for each training instance across different labels, with minimum loss values highlighted for easy interpretation.

**Sources:** [app/run.py:520-524]()

## Interactive Testing Interface

The testing interface allows users to evaluate the trained model on new text inputs through a streamlined prediction workflow.

```mermaid
graph LR
    subgraph "Testing Interface Components"
        test_input["st.text_input('Sentence')<br/>New Text Input"]
        predict_call["predict_test([sentence])<br/>Single Prediction"]
        test_results["st.dataframe()<br/>Prediction Results"]
        styling["style.highlight_min()<br/>Result Highlighting"]
    end
    
    subgraph "Prediction Data Flow"
        sentence_list["[sentence] List Wrapper"]
        model_inputs["templatizer({'sentence': sentence})<br/>Template Processing"]
        logits["predictor(model_inputs, best_trigger_ids)<br/>Model Inference"]
        loss_calc["get_loss(predict_logits, label_id)<br/>Loss Calculation"]
    end
    
    test_input --> sentence_list
    sentence_list --> predict_call
    predict_call --> model_inputs
    model_inputs --> logits
    logits --> loss_calc
    loss_calc --> test_results
    styling --> test_results
```

**Sources:** [app/run.py:532-535]()

## Progress and Status Indicators

The application uses several Streamlit components to provide real-time feedback during long-running operations:

| Component Type | Implementation | Purpose |
|---------------|----------------|---------|
| Progress Bar | `st.progress(float(i)/args.iters)` | Training iteration progress |
| Dynamic Text | `st.empty().markdown()` | Current trigger token display |
| Warning Messages | `st.warning()` | Validation error feedback |
| Execution Control | `st.stop()` | Conditional flow control |

```mermaid
graph TD
    subgraph "Status Management Flow"
        validation["Input Validation Checks"]
        warnings["st.warning() Messages"]
        stop_execution["st.stop() Calls"]
        progress_updates["Progress Bar Updates"]
        placeholder_updates["Dynamic Content Updates"]
    end
    
    validation --> warnings
    warnings --> stop_execution
    validation --> progress_updates
    progress_updates --> placeholder_updates
```

The status system ensures users receive appropriate feedback for both error conditions and successful operations, with dynamic updates during model training to maintain engagement during long-running processes.

**Sources:** [app/run.py:205-318]()

## Asset and Styling Components

The interface includes visual assets and styling elements to enhance user experience:

```mermaid
graph LR
    subgraph "Visual Assets"
        logo["assets/icon.png<br/>Sidebar Logo"]
        bert_image["assets/bert-mouth.png<br/>Explanation Diagram"]
        template_image["assets/template.png<br/>Template Illustration"]
    end
    
    subgraph "Styling Constants"
        highlight_color["HIGHLIGHT_COLOR = '#eec66d'<br/>Table Highlighting"]
        config_theme["config.toml<br/>Streamlit Theme"]
    end
    
    logo --> sidebar["st.sidebar.image()"]
    bert_image --> main_content["st.image()"]
    template_image --> main_content
    highlight_color --> dataframe_styling["DataFrame.style.highlight_min()"]
```

**Sources:** [app/run.py:23](), [app/assets/icon.png](), [app/assets/bert-mouth.png](), [app/.streamlit/config.toml]()

---

# Page: Data Processing Infrastructure

# Data Processing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/utils.py](autoprompt/utils.py)

</details>



The Data Processing Infrastructure provides the foundational data handling capabilities for the AutoPrompt system. This module encompasses template processing, dataset loading, batching mechanisms, and various utility classes that transform raw text data into model-ready tensors. The infrastructure handles multiple data formats, implements custom tokenization logic, and manages the complex process of integrating trigger tokens into language model inputs.

For information about the template-specific functionality, see [Template System](#3.1). For dataset loading and collation details, see [Dataset Loading and Collation](#3.2).

## Core Components Overview

The data processing infrastructure is primarily implemented in [autoprompt/utils.py:1-381]() and consists of several interconnected components that work together to prepare data for the AutoPrompt algorithm.

```mermaid
graph TB
    subgraph "Input Sources"
        TSV["TSV Files<br/>(.tsv format)"]
        JSONL["JSONL Files<br/>(.jsonl format)"]
        RAW["Raw Text Data"]
    end
    
    subgraph "Data Loading Layer"
        load_tsv["load_tsv()"]
        load_jsonl["load_jsonl()"]
        LOADERS["LOADERS dict<br/>{'.tsv': load_tsv, '.jsonl': load_jsonl}"]
    end
    
    subgraph "Dataset Processing"
        load_trigger_dataset["load_trigger_dataset()"]
        load_augmented_trigger_dataset["load_augmented_trigger_dataset()"]
        load_classification_dataset["load_classification_dataset()"]
    end
    
    subgraph "Template Processing"
        TriggerTemplatizer["TriggerTemplatizer class<br/>Template → Model Inputs"]
        add_task_specific_tokens["add_task_specific_tokens()"]
        encode_label["encode_label()"]
    end
    
    subgraph "Batching & Utilities"
        Collator["Collator class<br/>Batching & Padding"]
        pad_squeeze_sequence["pad_squeeze_sequence()"]
        OutputStorage["OutputStorage class"]
        ExponentialMovingAverage["ExponentialMovingAverage class"]
    end
    
    TSV --> load_tsv
    JSONL --> load_jsonl
    load_tsv --> LOADERS
    load_jsonl --> LOADERS
    
    LOADERS --> load_trigger_dataset
    LOADERS --> load_augmented_trigger_dataset
    LOADERS --> load_classification_dataset
    
    load_trigger_dataset --> TriggerTemplatizer
    load_augmented_trigger_dataset --> TriggerTemplatizer
    load_classification_dataset --> encode_label
    
    TriggerTemplatizer --> Collator
    add_task_specific_tokens --> TriggerTemplatizer
    encode_label --> TriggerTemplatizer
    
    Collator --> pad_squeeze_sequence
```

**Sources:** [autoprompt/utils.py:211-227](), [autoprompt/utils.py:230-267](), [autoprompt/utils.py:340-381](), [autoprompt/utils.py:107-193](), [autoprompt/utils.py:57-82]()

## Template Processing System

The `TriggerTemplatizer` class is the core component responsible for converting template strings into model-compatible inputs. It processes templates containing special placeholders and transforms them into tokenized sequences with appropriate masks.

```mermaid
graph LR
    subgraph "Template Input"
        TEMPLATE["Template String<br/>'[T] [T] [T] {sentence} [P] .'"]
        FORMAT_KWARGS["Format Arguments<br/>{sentence: 'text', label: '1'}"]
    end
    
    subgraph "TriggerTemplatizer Processing"
        INIT["__init__()<br/>template, config, tokenizer<br/>label_field, label_map"]
        CALL["__call__(format_kwargs)<br/>Main processing method"]
        FORMAT["Template Formatting<br/>Replace {fields} with values"]
        TOKENIZE["Tokenizer.encode_plus()<br/>Text → Token IDs"]
        MASK_CREATE["Create Masks<br/>trigger_mask, predict_mask"]
        LABEL_ENCODE["encode_label()<br/>Process label tokens"]
    end
    
    subgraph "Output"
        MODEL_INPUTS["model_inputs dict<br/>input_ids, attention_mask<br/>trigger_mask, predict_mask"]
        LABEL_ID["label_id tensor<br/>Encoded label"]
    end
    
    TEMPLATE --> INIT
    FORMAT_KWARGS --> CALL
    INIT --> CALL
    CALL --> FORMAT
    FORMAT --> TOKENIZE
    TOKENIZE --> MASK_CREATE
    MASK_CREATE --> LABEL_ENCODE
    LABEL_ENCODE --> MODEL_INPUTS
    LABEL_ENCODE --> LABEL_ID
```

**Sources:** [autoprompt/utils.py:107-193](), [autoprompt/utils.py:84-104]()

### TriggerTemplatizer Key Features

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Template Placeholders | `[T]` for triggers, `[P]` for predictions, `{fields}` for data | Flexible template definition |
| Special Token Handling | `trigger_token_id`, `predict_token_id`, `mask_token_id` | Integration with tokenizer vocabulary |
| Mask Generation | `trigger_mask`, `predict_mask` boolean tensors | Identify token positions for optimization |
| Label Mapping | `label_map` dictionary and `encode_label()` function | Convert string labels to token IDs |
| Context Support | `use_ctx` parameter for relation extraction | Handle multi-sequence inputs |

The class maintains several important properties:

- **num_trigger_tokens**: Computed by counting `[T]` tokens in template [autoprompt/utils.py:150-151]()
- **Template formatting**: Uses Python string `.format()` to replace `{fields}` [autoprompt/utils.py:154-157]()
- **Mask token replacement**: Replaces `[P]` tokens with `[MASK]` tokens [autoprompt/utils.py:172]()

**Sources:** [autoprompt/utils.py:125-148](), [autoprompt/utils.py:153-192]()

## Dataset Loading Pipeline

The system supports multiple dataset loading patterns through a unified interface. Each loader function handles specific data formats and processing requirements.

```mermaid
graph TD
    subgraph "File Format Loaders"
        load_tsv_func["load_tsv(fname)<br/>CSV.DictReader with tab delimiter"]
        load_jsonl_func["load_jsonl(fname)<br/>JSON.loads per line"]
    end
    
    subgraph "Dataset Type Loaders"
        load_trigger_dataset_func["load_trigger_dataset()<br/>fname, templatizer, use_ctx, limit"]
        load_augmented_trigger_dataset_func["load_augmented_trigger_dataset()<br/>fname, templatizer, limit"]
        load_classification_dataset_func["load_classification_dataset()<br/>fname, tokenizer, fields, labels"]
    end
    
    subgraph "Processing Steps"
        VALIDATE["Validation & Filtering<br/>Skip invalid samples"]
        CONTEXT["Context Processing<br/>Handle evidences, truncation"]
        TEMPLATIZE["Apply Templatizer<br/>Convert to model inputs"]
        AUGMENT["Data Augmentation<br/>Synthetic fact generation"]
        LIMIT["Apply Sample Limit<br/>random.sample()"]
    end
    
    subgraph "Output"
        INSTANCES["List of (model_inputs, label_id)<br/>tuples ready for training"]
        LABEL_MAP["Label mapping dictionary<br/>For classification tasks"]
    end
    
    load_tsv_func --> load_trigger_dataset_func
    load_jsonl_func --> load_trigger_dataset_func
    load_tsv_func --> load_augmented_trigger_dataset_func
    load_jsonl_func --> load_augmented_trigger_dataset_func
    load_tsv_func --> load_classification_dataset_func
    load_jsonl_func --> load_classification_dataset_func
    
    load_trigger_dataset_func --> VALIDATE
    load_augmented_trigger_dataset_func --> VALIDATE
    load_classification_dataset_func --> VALIDATE
    
    VALIDATE --> CONTEXT
    CONTEXT --> TEMPLATIZE
    TEMPLATIZE --> AUGMENT
    AUGMENT --> LIMIT
    LIMIT --> INSTANCES
    load_classification_dataset_func --> LABEL_MAP
```

**Sources:** [autoprompt/utils.py:211-227](), [autoprompt/utils.py:230-267](), [autoprompt/utils.py:269-337](), [autoprompt/utils.py:340-381]()

### Context Processing for Relation Extraction

For relation extraction tasks, the system implements sophisticated context processing logic:

1. **Evidence Selection**: Randomly selects from available evidence sentences [autoprompt/utils.py:245]()
2. **Length Truncation**: Limits context to `MAX_CONTEXT_LEN` tokens [autoprompt/utils.py:247-249]()
3. **MASK Replacement**: Replaces `[MASK]` with object surface forms [autoprompt/utils.py:253]()

For augmented datasets, the system generates synthetic facts by:

1. **Object Collection**: Gathers unique objects and surface forms [autoprompt/utils.py:291-294]()
2. **Label Substitution**: Replaces objects with different ones [autoprompt/utils.py:315-316]()
3. **Context Update**: Updates masked sentences with new surface forms [autoprompt/utils.py:317]()

**Sources:** [autoprompt/utils.py:236-255](), [autoprompt/utils.py:274-324]()

## Batching and Collation System

The `Collator` class handles the complex task of batching variable-length sequences and creating properly padded tensors for model input.

```mermaid
graph LR
    subgraph "Input"
        FEATURES["List of (model_inputs, labels)<br/>Variable length sequences"]
    end
    
    subgraph "Collator.__call__ Processing"
        SEPARATE["Separate inputs and labels<br/>list(zip(*features))"]
        EXTRACT_KEYS["Extract input keys<br/>from first sample"]
        PAD_INPUTS["Pad each input type<br/>input_ids, attention_mask, etc."]
        PAD_LABELS["Pad label sequences<br/>pad_squeeze_sequence()"]
        DETERMINE_PADDING["Determine padding values<br/>pad_token_id for input_ids<br/>0 for others"]
    end
    
    subgraph "Output"
        PADDED_INPUTS["Padded model inputs dict<br/>All sequences same length"]
        PADDED_LABELS["Padded labels tensor<br/>Batch-first format"]
    end
    
    FEATURES --> SEPARATE
    SEPARATE --> EXTRACT_KEYS
    EXTRACT_KEYS --> DETERMINE_PADDING
    DETERMINE_PADDING --> PAD_INPUTS
    SEPARATE --> PAD_LABELS
    PAD_INPUTS --> PADDED_INPUTS
    PAD_LABELS --> PADDED_LABELS
```

**Sources:** [autoprompt/utils.py:57-82](), [autoprompt/utils.py:19-21]()

### Padding Strategy

The collator implements a sophisticated padding strategy:

| Input Type | Padding Value | Reason |
|------------|---------------|---------|
| `input_ids` | `pad_token_id` (configurable) | Preserves tokenizer padding convention |
| Other inputs | `0` | Standard padding for attention masks, token types |
| Labels | `0` | Standard label padding |

The `pad_squeeze_sequence()` function is crucial because it removes the fake batch dimension added by tokenizers before applying PyTorch's `pad_sequence()` [autoprompt/utils.py:19-21]().

**Sources:** [autoprompt/utils.py:64-82]()

## Utility Classes and Functions

### Special Token Management

The `add_task_specific_tokens()` function extends tokenizer vocabularies with AutoPrompt-specific tokens:

```mermaid
graph LR
    subgraph "Token Addition"
        ADD_SPECIAL["tokenizer.add_special_tokens()<br/>['[T]', '[P]', '[Y]']"]
        SET_TRIGGER["Set trigger_token = '[T]'<br/>trigger_token_id"]
        SET_PREDICT["Set predict_token = '[P]'<br/>predict_token_id"]
        SET_LAMA["Set lama_y = '[Y]'<br/>lama_x_id"]
    end
    
    subgraph "Result"
        ENHANCED_TOKENIZER["Enhanced Tokenizer<br/>with task-specific tokens"]
    end
    
    ADD_SPECIAL --> SET_TRIGGER
    SET_TRIGGER --> SET_PREDICT
    SET_PREDICT --> SET_LAMA
    SET_LAMA --> ENHANCED_TOKENIZER
```

**Sources:** [autoprompt/utils.py:195-208]()

### Label Encoding System

The `encode_label()` function provides flexible label encoding for different data types:

| Input Type | Processing | Output |
|------------|------------|---------|
| String | Tokenize and validate single token | `torch.tensor` |
| List | Convert token list to IDs | `torch.tensor` |  
| Integer | Wrap in tensor format | `torch.tensor` |

Key validation includes:
- Multi-token rejection [autoprompt/utils.py:94-95]()
- UNK token detection [autoprompt/utils.py:96-97]()
- Consistent tensor format [autoprompt/utils.py:99-104]()

**Sources:** [autoprompt/utils.py:84-104]()

### Helper Utilities

The module includes several utility classes for training and monitoring:

- **OutputStorage**: Captures intermediate gradients using forward hooks [autoprompt/utils.py:24-37]()
- **ExponentialMovingAverage**: Tracks running averages of metrics [autoprompt/utils.py:40-54]()

These utilities support the gradient-based optimization process in the main AutoPrompt algorithm.

**Sources:** [autoprompt/utils.py:24-54]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/utils.py](autoprompt/utils.py)
- [pytest.ini](pytest.ini)
- [tests/test_create_trigger.py](tests/test_create_trigger.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



The Template System is the core mechanism for converting human-readable prompt templates into transformer-friendly model inputs for AutoPrompt's gradient-based optimization. This system handles the parsing, tokenization, and masking of templates containing trigger placeholders `[T]`, prediction placeholders `[P]`, and dataset fields `{field_name}`.

For information about how templates are used in the trigger creation algorithm, see [Trigger Creation Process](#4.1). For details about dataset loading that works with the template system, see [Dataset Loading and Collation](#3.2).

## Template Syntax and Structure

The template system uses a specialized syntax that combines placeholders with natural language text:

| Token Type | Syntax | Purpose | Example |
|------------|--------|---------|---------|
| Trigger Placeholder | `[T]` | Marks positions where optimized trigger tokens will be inserted | `[T] [T] The movie was [P]` |
| Prediction Placeholder | `[P]` | Marks the position where the model should make predictions | `{sentence} [T] [T] [P]` |
| Dataset Fields | `{field_name}` | Replaced with actual values from dataset instances | `{premise} [T] [P] {hypothesis}` |

**Template Architecture Overview**
```mermaid
graph TD
    Template["Template String<br/>'[T] [T] {sentence} [P] .'"] 
    DataInstance["Dataset Instance<br/>{'sentence': 'great movie', 'label': '1'}"]
    
    subgraph "TriggerTemplatizer Processing"
        Format["Template Formatting<br/>format_kwargs.pop(label_field)"]
        Tokenize["Tokenization<br/>tokenizer.encode_plus()"]
        MaskGen["Mask Generation<br/>trigger_mask, predict_mask"]
        Replace["Token Replacement<br/>input_ids[predict_mask] = mask_token_id"]
    end
    
    subgraph "Output Components"
        ModelInputs["Model Inputs<br/>{'input_ids', 'attention_mask', 'token_type_ids'}"]
        TriggerMask["Trigger Mask<br/>Boolean tensor marking [T] positions"]
        PredictMask["Predict Mask<br/>Boolean tensor marking [P] positions"]
        LabelId["Encoded Label<br/>Token IDs for target label"]
    end
    
    Template --> Format
    DataInstance --> Format
    Format --> Tokenize
    Tokenize --> MaskGen
    MaskGen --> Replace
    
    Replace --> ModelInputs
    MaskGen --> TriggerMask
    MaskGen --> PredictMask
    Replace --> LabelId
```

Sources: [autoprompt/utils.py:107-193](), [tests/test_utils.py:27-112]()

## TriggerTemplatizer Class Architecture

The `TriggerTemplatizer` class serves as the central component for template processing, implementing the complete pipeline from template strings to model-ready inputs.

**TriggerTemplatizer Component Structure**
```mermaid
graph TB
    subgraph "TriggerTemplatizer.__init__"
        Template["_template: str"]
        Config["_config: AutoConfig"] 
        Tokenizer["_tokenizer: PretrainedTokenizer"]
        LabelField["_label_field: str"]
        LabelMap["_label_map: dict"]
        AddSpecial["_add_special_tokens: bool"]
        UseCtx["_use_ctx: bool"]
    end
    
    subgraph "Core Processing Methods"
        Call["__call__(format_kwargs)<br/>Main template processing"]
        NumTriggers["num_trigger_tokens property<br/>Count [T] tokens in template"]
    end
    
    subgraph "Internal Processing Steps"
        FormatStep["Template string formatting<br/>text = template.format(**kwargs)"]
        EncodeStep["Tokenizer encoding<br/>tokenizer.encode_plus()"]
        MaskStep["Mask creation<br/>trigger_mask, predict_mask"]
        ReplaceStep["Token replacement<br/>[P] → [MASK]"]
        LabelStep["Label encoding<br/>encode_label()"]
    end
    
    subgraph "Special Token Requirements"
        TriggerToken["tokenizer.trigger_token = '[T]'"]
        PredictToken["tokenizer.predict_token = '[P]'"]
        TokenIds["trigger_token_id, predict_token_id"]
    end
    
    Template --> Call
    Config --> Call
    Tokenizer --> Call
    Call --> FormatStep
    FormatStep --> EncodeStep
    EncodeStep --> MaskStep
    MaskStep --> ReplaceStep
    ReplaceStep --> LabelStep
    
    TriggerToken --> EncodeStep
    PredictToken --> EncodeStep
    TokenIds --> MaskStep
```

Sources: [autoprompt/utils.py:107-193](), [autoprompt/utils.py:195-208]()

## Tokenization and Special Token Integration

The template system requires specific special tokens to be added to the tokenizer vocabulary. The `add_task_specific_tokens()` function extends the tokenizer with AutoPrompt-specific tokens.

**Special Token Processing Pipeline**
```mermaid
graph LR
    subgraph "add_task_specific_tokens Function"
        AddTokens["tokenizer.add_special_tokens()<br/>additional_special_tokens: ['[T]', '[P]', '[Y]']"]
        SetAttributes["Set tokenizer attributes<br/>trigger_token, predict_token, lama_y"]
        GetIds["Convert tokens to IDs<br/>trigger_token_id, predict_token_id"]
    end
    
    subgraph "Token Replacement Process"
        InputIds["input_ids tensor<br/>Original tokenized sequence"]
        TriggerEq["input_ids.eq(trigger_token_id)<br/>Create boolean trigger_mask"]
        PredictEq["input_ids.eq(predict_token_id)<br/>Create boolean predict_mask"]
        MaskReplace["input_ids[predict_mask] = mask_token_id<br/>Replace [P] with [MASK]"]
    end
    
    subgraph "Model Type Specific Processing"
        BertCheck["if config.model_type == 'bert'"]
        TokenTypes["Update token_type_ids<br/>Handle sequence separation"]
        SepIndices["Find SEP token positions<br/>Mark sequence boundaries"]
    end
    
    AddTokens --> SetAttributes
    SetAttributes --> GetIds
    GetIds --> InputIds
    InputIds --> TriggerEq
    InputIds --> PredictEq
    TriggerEq --> MaskReplace
    PredictEq --> MaskReplace
    
    MaskReplace --> BertCheck
    BertCheck --> TokenTypes
    TokenTypes --> SepIndices
```

Sources: [autoprompt/utils.py:195-208](), [autoprompt/utils.py:177-181]()

## Label Encoding System

The `encode_label()` function handles the conversion of various label formats into tensor representations compatible with the model training process.

**Label Encoding Decision Tree**
```mermaid
graph TD
    Input["encode_label(tokenizer, label, tokenize=False)"]
    
    TypeCheck{"`Label Type Check`"}
    
    StringPath["isinstance(label, str)"]
    ListPath["isinstance(label, list)"] 
    IntPath["isinstance(label, int)"]
    
    TokenizeCheck{"`tokenize parameter`"}
    TokenizeTrue["Tokenize string<br/>tokenizer.tokenize(label)"]
    TokenizeFalse["Use label directly"]
    
    Validate["Validation<br/>Check for multiple tokens<br/>Check for UNK token"]
    
    ConvertStr["tokenizer.convert_tokens_to_ids([label])<br/>torch.tensor().unsqueeze(0)"]
    ConvertList["tokenizer.convert_tokens_to_ids(label)<br/>torch.tensor().unsqueeze(0)"] 
    ConvertInt["torch.tensor([[label]])"]
    
    Output["Encoded tensor output"]
    
    Input --> TypeCheck
    TypeCheck --> StringPath
    TypeCheck --> ListPath  
    TypeCheck --> IntPath
    
    StringPath --> TokenizeCheck
    TokenizeCheck --> TokenizeTrue
    TokenizeCheck --> TokenizeFalse
    TokenizeTrue --> Validate
    TokenizeFalse --> ConvertStr
    Validate --> ConvertStr
    
    ListPath --> ConvertList
    IntPath --> ConvertInt
    
    ConvertStr --> Output
    ConvertList --> Output
    ConvertInt --> Output
```

Sources: [autoprompt/utils.py:84-104](), [tests/test_utils.py:10-25]()

## Data Flow Integration

The template system integrates with dataset loading and model training through a well-defined data flow pipeline that processes templates alongside dataset instances.

**Template System Data Flow**
```mermaid
graph TB
    subgraph "Dataset Loading Functions" 
        LoadTrigger["load_trigger_dataset()<br/>Load dataset with TriggerTemplatizer"]
        LoadClassification["load_classification_dataset()<br/>Load classification data"]
        LoadAugmented["load_augmented_trigger_dataset()<br/>Load augmented RE data"]
    end
    
    subgraph "Template Processing Pipeline"
        Templatizer["TriggerTemplatizer instance<br/>Configured with template & tokenizer"]
        ProcessInstance["templatizer(dataset_instance)<br/>Returns (model_inputs, label_id)"]
        ErrorHandling["ValueError catching<br/>Skip malformed instances"]
    end
    
    subgraph "Collation and Batching"
        Collator["Collator class<br/>pad_token_id configuration"]
        PadSequence["pad_squeeze_sequence()<br/>Handle fake batch dimensions"]
        BatchCreate["Create padded batches<br/>model_inputs, labels"]
    end
    
    subgraph "Output for Training"
        ModelInputs["Batched model inputs<br/>input_ids, attention_mask, etc."]
        TriggerMasks["Trigger position masks<br/>Boolean tensors"]
        PredictMasks["Prediction position masks<br/>Boolean tensors"] 
        Labels["Encoded label tensors<br/>Target predictions"]
    end
    
    LoadTrigger --> Templatizer
    LoadClassification --> Templatizer
    LoadAugmented --> Templatizer
    
    Templatizer --> ProcessInstance
    ProcessInstance --> ErrorHandling
    ErrorHandling --> Collator
    
    Collator --> PadSequence
    PadSequence --> BatchCreate
    
    BatchCreate --> ModelInputs
    BatchCreate --> TriggerMasks
    BatchCreate --> PredictMasks
    BatchCreate --> Labels
```

Sources: [autoprompt/utils.py:230-266](), [autoprompt/utils.py:269-337](), [autoprompt/utils.py:57-81](), [tests/test_utils.py:114-160]()

## Context Handling for Relation Extraction

For relation extraction tasks, the template system provides specialized context handling that processes evidence sentences and manages object surface forms.

**Context Processing for Relation Extraction**
```mermaid
graph TD
    subgraph "Context Selection Process"
        Evidence["x['evidences']<br/>List of evidence sentences"]
        RandomChoice["random.choice()<br/>Select evidence + obj_surface"]
        LengthCheck["len(words) > MAX_CONTEXT_LEN<br/>Truncate if too long"]
        MaskReplace["masked_sent.replace('[MASK]', obj_surface)<br/>Insert object surface"]
    end
    
    subgraph "Augmented Dataset Processing"
        UniqueObjs["unique_objs_dict<br/>Collect all object labels & surfaces"]
        SynthGeneration["Generate synthetic facts<br/>Replace objects with alternatives"]
        DeepCopy["copy.deepcopy(fact)<br/>Create modified instances"]
    end
    
    subgraph "Template Integration"
        ContextField["x['context'] = context<br/>Add processed context to instance"]
        TemplatizeCall["templatizer(x)<br/>Process with context"]
        ModelInputs["model_inputs, label_id<br/>Ready for training"]
    end
    
    Evidence --> RandomChoice
    RandomChoice --> LengthCheck
    LengthCheck --> MaskReplace
    MaskReplace --> ContextField
    
    Evidence --> UniqueObjs
    UniqueObjs --> SynthGeneration
    SynthGeneration --> DeepCopy
    DeepCopy --> ContextField
    
    ContextField --> TemplatizeCall
    TemplatizeCall --> ModelInputs
```

Sources: [autoprompt/utils.py:234-255](), [autoprompt/utils.py:274-337]()

---

# Page: Dataset Loading and Collation

# Dataset Loading and Collation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/utils.py](autoprompt/utils.py)
- [pytest.ini](pytest.ini)
- [tests/test_create_trigger.py](tests/test_create_trigger.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the data loading infrastructure and collation mechanisms in the AutoPrompt system. It explains how datasets are loaded from various file formats, processed through the templating system, and batched for model training and inference.

For information about the template processing and prompt construction, see [Template System](#3.1). For details about the core AutoPrompt algorithm that uses these datasets, see [Core AutoPrompt Algorithm](#4).

## Dataset Loading Infrastructure

The AutoPrompt system provides a flexible dataset loading infrastructure that supports multiple file formats and handles both classification and trigger-based tasks. The core loading functionality is centralized in the `utils.py` module.

### File Format Support

```mermaid
graph TB
    subgraph "File Formats"
        TSV["TSV Files<br/>Tab-separated values"]
        JSONL["JSONL Files<br/>JSON Lines format"]
    end
    
    subgraph "Loader Functions"
        load_tsv["load_tsv()<br/>CSV DictReader"]
        load_jsonl["load_jsonl()<br/>JSON parsing"]
    end
    
    subgraph "LOADERS Registry"
        LOADERS_DICT["LOADERS = {<br/>'.tsv': load_tsv,<br/>'.jsonl': load_jsonl<br/>}"]
    end
    
    subgraph "High-Level Loaders"
        load_trigger_dataset["load_trigger_dataset()<br/>Trigger-based tasks"]
        load_classification_dataset["load_classification_dataset()<br/>Classification tasks"]
        load_augmented_trigger_dataset["load_augmented_trigger_dataset()<br/>Augmented RE tasks"]
    end
    
    TSV --> load_tsv
    JSONL --> load_jsonl
    load_tsv --> LOADERS_DICT
    load_jsonl --> LOADERS_DICT
    LOADERS_DICT --> load_trigger_dataset
    LOADERS_DICT --> load_classification_dataset
    LOADERS_DICT --> load_augmented_trigger_dataset
```

The system uses a registry pattern to map file extensions to appropriate loader functions. The `LOADERS` dictionary provides this mapping, allowing the high-level loading functions to automatically select the correct parser based on file extension.

**Sources:** [autoprompt/utils.py:224-227](), [autoprompt/utils.py:211-221]()

### Dataset Loading Functions

| Function | Purpose | Input Types | Output Format |
|----------|---------|-------------|---------------|
| `load_trigger_dataset` | Load data for trigger-based tasks | TSV/JSONL with template fields | List of (model_inputs, label_id) tuples |
| `load_classification_dataset` | Load data for standard classification | TSV/JSONL with text fields | List of (model_inputs, label_id) tuples, label_map |
| `load_augmented_trigger_dataset` | Load synthetic data for relation extraction | JSONL with evidence contexts | List of (model_inputs, label_id) tuples |

#### Trigger Dataset Loading

The `load_trigger_dataset` function handles datasets for prompt-based learning tasks. It processes each instance through the `TriggerTemplatizer` to create model-ready inputs with trigger and prediction masks.

```mermaid
graph LR
    subgraph "Input Processing"
        FILE["Dataset File<br/>(TSV/JSONL)"]
        LOADER["File Loader<br/>load_tsv/load_jsonl"]
        RAW_DATA["Raw Data Instance<br/>{field1: value1, ...}"]
    end
    
    subgraph "Context Processing"
        USE_CTX{"use_ctx flag"}
        EVIDENCE_CHECK["Check evidences field"]
        CONTEXT_SELECT["Select random context"]
        CONTEXT_TRUNC["Truncate if > MAX_CONTEXT_LEN"]
        MASK_REPLACE["Replace [MASK] with obj_surface"]
    end
    
    subgraph "Templating"
        TEMPLATIZER["TriggerTemplatizer"]
        MODEL_INPUTS["model_inputs dict"]
        LABEL_ID["encoded label_id"]
    end
    
    FILE --> LOADER
    LOADER --> RAW_DATA
    RAW_DATA --> USE_CTX
    USE_CTX -->|"True"| EVIDENCE_CHECK
    USE_CTX -->|"False"| TEMPLATIZER
    EVIDENCE_CHECK --> CONTEXT_SELECT
    CONTEXT_SELECT --> CONTEXT_TRUNC
    CONTEXT_TRUNC --> MASK_REPLACE
    MASK_REPLACE --> TEMPLATIZER
    TEMPLATIZER --> MODEL_INPUTS
    TEMPLATIZER --> LABEL_ID
```

**Sources:** [autoprompt/utils.py:230-266](), [autoprompt/utils.py:13]()

#### Classification Dataset Loading

For standard classification tasks, the system provides `load_classification_dataset` which handles text classification without the trigger-based templating mechanism. This function automatically builds a label mapping and encodes text pairs when needed.

**Sources:** [autoprompt/utils.py:340-380]()

## Data Collation and Batching

The `Collator` class handles batching multiple instances together with appropriate padding for efficient processing by transformer models.

### Collator Implementation

```mermaid
graph TB
    subgraph "Input Batch"
        FEATURES["List of (model_inputs, labels)"]
        MODEL_INPUTS["model_inputs dicts"]
        LABELS["label tensors"]
    end
    
    subgraph "Collator.__call__"
        ZIP_SEPARATE["Separate inputs and labels<br/>list(zip(*features))"]
        PROTO_INPUT["Extract keys from first input<br/>proto_input = model_inputs[0]"]
        KEY_ITERATION["For each key in proto_input"]
    end
    
    subgraph "Padding Logic"
        INPUT_IDS_CHECK{"key == 'input_ids'"}
        PAD_TOKEN["padding_value = pad_token_id"]
        ZERO_PAD["padding_value = 0"]
        PAD_SQUEEZE["pad_squeeze_sequence()<br/>Remove fake batch dim"]
    end
    
    subgraph "Output"
        PADDED_INPUTS["padded_inputs dict"]
        PADDED_LABELS["padded labels tensor"]
        BATCH_RETURN["Return (padded_inputs, labels)"]
    end
    
    FEATURES --> ZIP_SEPARATE
    ZIP_SEPARATE --> MODEL_INPUTS
    ZIP_SEPARATE --> LABELS
    MODEL_INPUTS --> PROTO_INPUT
    PROTO_INPUT --> KEY_ITERATION
    KEY_ITERATION --> INPUT_IDS_CHECK
    INPUT_IDS_CHECK -->|"True"| PAD_TOKEN
    INPUT_IDS_CHECK -->|"False"| ZERO_PAD
    PAD_TOKEN --> PAD_SQUEEZE
    ZERO_PAD --> PAD_SQUEEZE
    PAD_SQUEEZE --> PADDED_INPUTS
    LABELS --> PADDED_LABELS
    PADDED_INPUTS --> BATCH_RETURN
    PADDED_LABELS --> BATCH_RETURN
```

The collator handles the complexities of batching variable-length sequences:
- Uses the tokenizer's pad token ID for `input_ids` sequences
- Uses zero padding for attention masks and other auxiliary tensors
- Removes fake batch dimensions added by the tokenizer before padding
- Ensures all sequences in a batch have the same length

**Sources:** [autoprompt/utils.py:57-81](), [autoprompt/utils.py:19-21]()

### Label Encoding

The `encode_label` function provides flexible label encoding that handles different label formats:

| Input Type | Processing | Output |
|------------|------------|---------|
| String | Convert to token IDs, validate single token | `torch.tensor([[token_id]])` |
| List | Convert multiple tokens to IDs | `torch.tensor([token_ids])` |
| Integer | Wrap in tensor format | `torch.tensor([[int_value]])` |

**Sources:** [autoprompt/utils.py:84-104]()

## Integration with Template System

The dataset loading system is tightly integrated with the `TriggerTemplatizer` class, which processes loaded data through prompt templates to create model inputs.

```mermaid
graph LR
    subgraph "Dataset Loading"
        LOAD_FUNC["load_trigger_dataset()"]
        RAW_INSTANCE["Raw data instance"]
        CONTEXT_PROC["Context processing<br/>(if use_ctx=True)"]
    end
    
    subgraph "TriggerTemplatizer"
        TEMPLATE_FORMAT["Format template string<br/>template.format(**kwargs)"]
        TOKENIZE["tokenizer.encode_plus()"]
        MASK_CREATION["Create trigger_mask<br/>predict_mask"]
        LABEL_ENCODE["encode_label()"]
    end
    
    subgraph "Model Inputs"
        INPUT_IDS["input_ids tensor"]
        ATTENTION_MASK["attention_mask tensor"]
        TRIGGER_MASK["trigger_mask tensor"]
        PREDICT_MASK["predict_mask tensor"]
        TOKEN_TYPE["token_type_ids tensor<br/>(BERT only)"]
        LABEL_TENSOR["label_id tensor"]
    end
    
    LOAD_FUNC --> RAW_INSTANCE
    RAW_INSTANCE --> CONTEXT_PROC
    CONTEXT_PROC --> TEMPLATE_FORMAT
    TEMPLATE_FORMAT --> TOKENIZE
    TOKENIZE --> INPUT_IDS
    TOKENIZE --> ATTENTION_MASK
    TOKENIZE --> TOKEN_TYPE
    TOKENIZE --> MASK_CREATION
    MASK_CREATION --> TRIGGER_MASK
    MASK_CREATION --> PREDICT_MASK
    RAW_INSTANCE --> LABEL_ENCODE
    LABEL_ENCODE --> LABEL_TENSOR
```

The integration ensures that:
- Template fields are properly filled from dataset instances
- Special tokens `[T]` and `[P]` are correctly masked
- Labels are encoded in the appropriate format for the task
- Context sentences are processed for relation extraction tasks

**Sources:** [autoprompt/utils.py:107-192](), [autoprompt/utils.py:230-266]()

## Special Dataset Processing

### Relation Extraction with Context

For relation extraction tasks, the system supports context-aware processing when `use_ctx=True`. This involves:

1. **Evidence Selection**: Randomly choosing from available evidence sentences
2. **Length Truncation**: Limiting context to `MAX_CONTEXT_LEN` tokens (50)
3. **Mask Replacement**: Substituting `[MASK]` tokens with object surface forms
4. **Token Type Assignment**: Setting appropriate token type IDs for BERT models

**Sources:** [autoprompt/utils.py:236-254](), [autoprompt/utils.py:178-181]()

### Augmented Relation Extraction

The `load_augmented_trigger_dataset` function creates synthetic training data by:
1. Collecting unique objects and their surface forms
2. Replacing original objects with different ones
3. Updating context sentences with new surface forms
4. Generating diverse training examples for better generalization

**Sources:** [autoprompt/utils.py:269-337]()

---

# Page: Core AutoPrompt Algorithm

# Core AutoPrompt Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoprompt/create_trigger.py](autoprompt/create_trigger.py)

</details>



This document covers the core gradient-based trigger optimization algorithm implemented in AutoPrompt. This is the central component that automatically discovers optimal trigger tokens for prompt-based language model tasks through iterative gradient-guided search.

For information about the command-line interface and usage examples, see [Command-Line Interface](#4.2). For template processing and data preparation, see [Template System](#3.1). For label token discovery, see [Label Search](#5.1).

## Algorithm Overview

The AutoPrompt algorithm uses a gradient-based search to find optimal trigger tokens that maximize task performance. The process involves iteratively replacing trigger tokens based on gradients computed from the model's embedding layer, using a technique called HotFlip attack to generate candidate replacements.

```mermaid
graph TD
    subgraph "Initialization Phase"
        LoadModel["load_pretrained()"]
        SetupTemplate["TriggerTemplatizer"]
        InitTriggers["Initialize trigger_ids"]
        SetupEval["AccuracyFn / evaluation_fn"]
    end
    
    subgraph "Main Optimization Loop"
        AccumGrad["Accumulate Gradients"]
        HotFlip["hotflip_attack()"]
        EvalCand["Evaluate Candidates"]
        UpdateTrigger["Update Best Trigger"]
        EvalDev["Evaluate on Dev Set"]
    end
    
    subgraph "Core Components"
        GradStore["GradientStorage"]
        PredWrap["PredictWrapper"]
        EmbedLayer["Embedding Layer"]
    end
    
    LoadModel --> SetupTemplate
    SetupTemplate --> InitTriggers
    InitTriggers --> SetupEval
    SetupEval --> AccumGrad
    
    AccumGrad --> GradStore
    GradStore --> EmbedLayer
    AccumGrad --> HotFlip
    HotFlip --> EvalCand
    EvalCand --> PredWrap
    EvalCand --> UpdateTrigger
    UpdateTrigger --> EvalDev
    EvalDev --> AccumGrad
    
    UpdateTrigger --> InitTriggers
```

**Algorithm Flow:**
The `run_model` function orchestrates the complete optimization process, iterating through gradient accumulation, candidate generation, and evaluation phases until convergence or maximum iterations.

Sources: [autoprompt/create_trigger.py:194-523](), [README.md:39-105]()

## Core Components

The algorithm consists of several key classes that handle different aspects of the optimization process:

### GradientStorage Class

The `GradientStorage` class captures intermediate gradients from the model's embedding layer that would otherwise be discarded.

```mermaid
classDiagram
    class GradientStorage {
        -_stored_gradient: Tensor
        +__init__(module)
        +hook(module, grad_in, grad_out)
        +get() Tensor
    }
    
    class PredictWrapper {
        -_model: Model
        +__call__(model_inputs, trigger_ids) Tensor
    }
    
    class AccuracyFn {
        -_all_label_ids: List[Tensor]
        -_pred_to_label: List[str]
        +__init__(tokenizer, label_map, device, tokenize_labels)
        +__call__(predict_logits, gold_label_ids) Tensor
        +predict(predict_logits) List[str]
    }
    
    GradientStorage --> "registers hook on" EmbeddingLayer
    PredictWrapper --> "wraps" LanguageModel
    AccuracyFn --> "evaluates" PredictWrapper
```

**Key Responsibilities:**
- `GradientStorage`: Hooks into embedding layer to capture gradients during backpropagation
- `PredictWrapper`: Handles trigger token replacement and model forward passes
- `AccuracyFn`: Computes accuracy metrics by comparing predictions across all possible labels

Sources: [autoprompt/create_trigger.py:22-104]()

### Model Integration

The algorithm integrates with HuggingFace transformers through several key functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `load_pretrained` | Load model, config, tokenizer | `model_name` |
| `get_embeddings` | Extract embedding layer | `model`, `config` |
| `replace_trigger_tokens` | Insert optimized triggers | `model_inputs`, `trigger_ids`, `trigger_mask` |

Sources: [autoprompt/create_trigger.py:106-165]()

## Optimization Process

The core optimization loop runs for a specified number of iterations, with each iteration consisting of gradient accumulation, candidate generation, and evaluation phases.

```mermaid
graph TD
    subgraph "Iteration i"
        StartIter["Start Iteration i"]
        ZeroGrad["model.zero_grad()"]
        
        subgraph "Gradient Accumulation"
            LoadBatch["Load Training Batch"]
            Forward["predictor(model_inputs, trigger_ids)"]
            ComputeLoss["get_loss(predict_logits, labels)"]
            Backward["loss.backward()"]
            ExtractGrad["embedding_gradient.get()"]
            AccumGrad["averaged_grad += grad"]
        end
        
        subgraph "Candidate Generation"
            SelectToken["token_to_flip = random.randrange()"]
            GenerateCand["candidates = hotflip_attack()"]
        end
        
        subgraph "Evaluation Phase"
            EvalLoop["For each candidate"]
            TempTrigger["temp_trigger = trigger_ids.clone()"]
            TestCand["predictor(model_inputs, temp_trigger)"]
            ScoreCand["candidate_scores[i] += eval_metric"]
        end
        
        BestCand["Select best candidate"]
        UpdateTrig["trigger_ids[:, token_to_flip] = best_candidate"]
        DevEval["Evaluate on dev set"]
    end
    
    StartIter --> ZeroGrad
    ZeroGrad --> LoadBatch
    LoadBatch --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> ExtractGrad
    ExtractGrad --> AccumGrad
    AccumGrad --> LoadBatch
    AccumGrad --> SelectToken
    SelectToken --> GenerateCand
    GenerateCand --> EvalLoop
    EvalLoop --> TempTrigger
    TempTrigger --> TestCand
    TestCand --> ScoreCand
    ScoreCand --> BestCand
    BestCand --> UpdateTrig
    UpdateTrig --> DevEval
```

**Accumulation Strategy:**
The algorithm uses gradient accumulation across multiple batches to get stable gradient estimates before generating candidates. The `accumulation_steps` parameter controls how many batches to accumulate over.

Sources: [autoprompt/create_trigger.py:299-432]()

## Gradient Computation and HotFlip Attack

The HotFlip attack is the core mechanism for generating candidate trigger tokens based on gradient information.

### Gradient Extraction Process

```mermaid
sequenceDiagram
    participant Model as "Language Model"
    participant Embed as "Embedding Layer"
    participant GradStore as "GradientStorage"
    participant Optimizer as "Optimization Loop"
    
    Model->>Embed: Forward pass
    Embed->>Model: Embeddings
    Model->>Model: Compute loss
    Model->>Embed: Backward pass
    Embed->>GradStore: hook(grad_out[0])
    GradStore->>Optimizer: get() gradients
    Optimizer->>Optimizer: Process gradients
```

### HotFlip Implementation

The `hotflip_attack` function computes the dot product between gradients and the full embedding matrix to identify tokens that would most improve (or worsen) the loss:

**Algorithm Steps:**
1. Compute `gradient_dot_embedding_matrix = torch.matmul(embedding_matrix, averaged_grad)`
2. Apply filtering to exclude unwanted tokens
3. Select top-k candidates based on gradient scores
4. Return candidate token IDs for evaluation

```mermaid
graph LR
    subgraph "HotFlip Process"
        Grad["averaged_grad[token_to_flip]"]
        EmbedMatrix["embeddings.weight"]
        DotProduct["torch.matmul()"]
        Filter["Apply filter"]
        TopK["topk(num_candidates)"]
        Candidates["candidate_ids"]
    end
    
    Grad --> DotProduct
    EmbedMatrix --> DotProduct
    DotProduct --> Filter
    Filter --> TopK
    TopK --> Candidates
```

**Parameters:**
- `increase_loss`: Whether to find tokens that increase or decrease loss
- `num_candidates`: Number of candidate tokens to return
- `filter`: Tensor to exclude special tokens and unwanted words

Sources: [autoprompt/create_trigger.py:134-151](), [autoprompt/create_trigger.py:328-348]()

## Evaluation and Selection

The algorithm evaluates candidates using either accuracy-based or loss-based metrics, depending on whether a label map is provided.

### Accuracy Computation

For tasks with fixed label sets, the `AccuracyFn` class implements a sophisticated accuracy computation that handles multi-token labels:

**Multi-token Label Handling:**
1. Compute log-probability for the gold label: `gold_logp = get_loss(predict_logits, gold_label_ids)`
2. Compute log-probabilities for all possible labels
3. Predict the label with highest log-probability
4. Count predictions where gold label probability is higher than all but one other label

### Loss Computation

The `get_loss` function computes negative log-likelihood with masking support:

```python
# Simplified loss computation flow
predict_logp = F.log_softmax(predict_logits, dim=-1)
target_logp = predict_logp.gather(-1, label_ids)
target_logp = target_logp - 1e32 * label_ids.eq(0)  # Apply mask
target_logp = torch.logsumexp(target_logp, dim=-1)
return -target_logp
```

**Filtering Strategy:**
The algorithm can filter out unwanted tokens during candidate generation:
- Special tokens (CLS, SEP, etc.)
- Label tokens (to prevent cheating)  
- Capitalized tokens (to avoid proper nouns)

Sources: [autoprompt/create_trigger.py:57-104](), [autoprompt/create_trigger.py:167-192](), [autoprompt/create_trigger.py:258-281]()

## Implementation Details

### Memory and Performance Optimizations

The algorithm includes several optimizations for efficiency:

| Optimization | Implementation | Location |
|-------------|----------------|----------|
| Gradient accumulation | Batch processing over multiple steps | Lines 306-337 |
| Candidate batching | Evaluate multiple candidates per batch | Lines 353-387 |
| Token filtering | Pre-compute filter tensor | Lines 258-280 |
| Random token selection | Only flip one token per iteration | Line 343 |

### LAMA Integration

For knowledge probing tasks, the algorithm includes special handling to generate templates compatible with the LAMA evaluation framework:

**LAMA Output Format:**
- Replace subject with `[X]` placeholder
- Replace object with `[Y]` placeholder  
- Generate JSON template for relation extraction

Sources: [autoprompt/create_trigger.py:436-471]()

---

# Page: Trigger Creation Process

# Trigger Creation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/create_trigger.py](autoprompt/create_trigger.py)
- [pytest.ini](pytest.ini)
- [tests/test_create_trigger.py](tests/test_create_trigger.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope

This document describes the core trigger creation algorithm that forms the heart of the AutoPrompt system. It covers the gradient-guided search process for automatically discovering optimal trigger tokens that improve language model performance on downstream tasks. The process involves iterative optimization using gradients from the model's embedding layer to generate and evaluate candidate trigger tokens.

For information about the overall system architecture, see [System Architecture](#1.1). For details about the command-line interface and usage examples, see [Command-Line Interface](#4.2).

## Algorithm Overview

The trigger creation process implements a gradient-based search algorithm that iteratively optimizes trigger tokens by:

1. **Initialization**: Starting with random or manually specified trigger tokens
2. **Gradient Accumulation**: Computing gradients from the embedding layer across training batches
3. **Candidate Generation**: Using the HotFlip attack to generate promising replacement tokens
4. **Evaluation**: Testing candidates on training data to select the best performing token
5. **Validation**: Evaluating updated triggers on development data to track overall progress

The process continues for a specified number of iterations, maintaining the best-performing trigger sequence found so far.

Sources: [autoprompt/create_trigger.py:194-523]()

## Core Algorithm Flow

```mermaid
graph TB
    subgraph "Initialization Phase"
        SEED["set_seed()"]
        LOAD["load_pretrained()"]
        INIT["Initialize trigger_ids"]
        SETUP["Setup PredictWrapper, GradientStorage, AccuracyFn"]
    end
    
    subgraph "Data Preparation"
        TEMPLATE["TriggerTemplatizer"]
        LOADER["DataLoader with Collator"]
        FILTER["Token filtering setup"]
    end
    
    subgraph "Optimization Loop (args.iters)"
        GRADACC["Gradient Accumulation"]
        HOTFLIP["hotflip_attack()"]
        CANDEVAL["Candidate Evaluation"]
        UPDATE["Update trigger_ids"]
        DEVEVAL["Development Evaluation"]
    end
    
    subgraph "Output Generation"
        BEST["best_trigger_tokens"]
        LAMA["LAMA format output"]
    end
    
    SEED --> LOAD
    LOAD --> INIT
    INIT --> SETUP
    SETUP --> TEMPLATE
    TEMPLATE --> LOADER
    LOADER --> FILTER
    FILTER --> GRADACC
    
    GRADACC --> HOTFLIP
    HOTFLIP --> CANDEVAL
    CANDEVAL --> UPDATE
    UPDATE --> DEVEVAL
    DEVEVAL --> GRADACC
    
    UPDATE --> BEST
    BEST --> LAMA
```

**Trigger Creation Algorithm Flow**

Sources: [autoprompt/create_trigger.py:194-523]()

## Key Components and Classes

The trigger creation process relies on several specialized classes and functions that handle different aspects of the optimization:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `GradientStorage` | Captures and stores gradients from embedding layer | `hook()`, `get()` |
| `PredictWrapper` | Handles model predictions with trigger token replacement | `__call__()` |
| `AccuracyFn` | Computes accuracy metrics for evaluation | `__call__()`, `predict()` |
| `hotflip_attack()` | Generates candidate replacement tokens using gradients | Returns top-k candidates |
| `replace_trigger_tokens()` | Substitutes trigger tokens in model inputs | Modifies `input_ids` |
| `get_loss()` | Computes loss for prediction evaluation | Returns negative log probability |

### GradientStorage Class

The `GradientStorage` class captures gradients from the model's embedding layer during backpropagation:

```mermaid
graph LR
    subgraph "Forward Pass"
        INPUT["model_inputs"]
        EMBED["embeddings.word_embeddings"]
        MODEL["Language Model"]
    end
    
    subgraph "Backward Pass"
        LOSS["get_loss()"]
        GRADSTORE["GradientStorage"]
        HOOK["register_backward_hook"]
    end
    
    INPUT --> EMBED
    EMBED --> MODEL
    MODEL --> LOSS
    LOSS --> GRADSTORE
    GRADSTORE --> HOOK
    HOOK --> EMBED
```

**Gradient Storage Mechanism**

Sources: [autoprompt/create_trigger.py:22-36]()

### PredictWrapper Class

The `PredictWrapper` handles the integration of trigger tokens into model inputs and extracts predictions for the masked positions:

Sources: [autoprompt/create_trigger.py:38-54]()

## Iterative Optimization Process

The core optimization loop runs for `args.iters` iterations, with each iteration consisting of gradient accumulation, candidate generation, and evaluation phases:

```mermaid
graph TB
    subgraph "Gradient Accumulation Phase"
        ZERO["model.zero_grad()"]
        BATCH["Process training batches"]
        FORWARD["predictor(model_inputs, trigger_ids)"]
        BACKWARD["loss.backward()"]
        EXTRACT["Extract trigger gradients"]
        AVERAGE["Average across batches"]
    end
    
    subgraph "Candidate Generation Phase"
        RANDOM["Select random token position"]
        HOTFLIP["hotflip_attack(averaged_grad)"]
        CANDIDATES["Generate num_cand candidates"]
    end
    
    subgraph "Evaluation Phase"
        EVALLOOP["Evaluate each candidate"]
        SCORE["candidate_scores"]
        SELECT["Select best candidate"]
        REPLACE["Update trigger_ids"]
    end
    
    ZERO --> BATCH
    BATCH --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> EXTRACT
    EXTRACT --> AVERAGE
    
    AVERAGE --> RANDOM
    RANDOM --> HOTFLIP
    HOTFLIP --> CANDIDATES
    
    CANDIDATES --> EVALLOOP
    EVALLOOP --> SCORE
    SCORE --> SELECT
    SELECT --> REPLACE
```

**Single Optimization Iteration**

The process maintains several key variables:
- `trigger_ids`: Current trigger token IDs
- `best_trigger_ids`: Best performing triggers found so far
- `best_dev_metric`: Best development set performance

Sources: [autoprompt/create_trigger.py:299-432]()

## Gradient Computation and HotFlip Attack

The gradient-based candidate generation is the core innovation of the trigger creation process:

### Gradient Extraction

1. **Forward Pass**: Model processes inputs with current trigger tokens
2. **Loss Computation**: `get_loss()` computes negative log probability for target labels
3. **Backward Pass**: Gradients flow back to embedding layer
4. **Gradient Capture**: `GradientStorage` captures embedding gradients
5. **Gradient Selection**: Extract gradients only for trigger token positions using `trigger_mask`

### HotFlip Attack Implementation

The `hotflip_attack()` function implements the core candidate generation logic:

```python
def hotflip_attack(averaged_grad, embedding_matrix, increase_loss=False, 
                   num_candidates=1, filter=None)
```

**Process**:
1. **Dot Product**: Compute `gradient_dot_embedding_matrix = embeddings @ averaged_grad`
2. **Filtering**: Apply token filters to exclude unwanted candidates
3. **Direction**: Multiply by -1 to decrease loss (improve performance)
4. **Selection**: Use `topk()` to select best candidates

Sources: [autoprompt/create_trigger.py:134-151]()

## Evaluation and Selection Mechanism

The candidate evaluation process determines which trigger token updates improve model performance:

```mermaid
graph TB
    subgraph "Current Performance"
        CURRENT["current_score = 0"]
        EVALCUR["evaluation_fn(predict_logits, labels)"]
    end
    
    subgraph "Candidate Testing"
        CANDLOOP["For each candidate in candidates"]
        TEMPTRIG["temp_trigger = trigger_ids.clone()"]
        REPLACE["temp_trigger[:, token_to_flip] = candidate"]
        EVALCAND["evaluation_fn with temp_trigger"]
        ACCUMSCORE["candidate_scores[i] += eval_metric"]
    end
    
    subgraph "Selection Logic"
        COMPARE["candidate_scores > current_score"]
        SELECTBEST["best_candidate_idx = argmax(candidate_scores)"]
        UPDATE["trigger_ids[:, token_to_flip] = candidates[best_idx]"]
    end
    
    CURRENT --> EVALCUR
    EVALCUR --> CANDLOOP
    CANDLOOP --> TEMPTRIG
    TEMPTRIG --> REPLACE
    REPLACE --> EVALCAND
    EVALCAND --> ACCUMSCORE
    ACCUMSCORE --> COMPARE
    COMPARE --> SELECTBEST
    SELECTBEST --> UPDATE
```

**Candidate Evaluation and Selection Process**

### AccuracyFn Implementation

The `AccuracyFn` class handles the complexity of computing accuracy when labels map to multiple tokens:

1. **Label Encoding**: All possible labels are encoded into token sequences
2. **Log Probability**: Compute log probability for each label option
3. **Comparison**: Select label with highest probability
4. **Accuracy**: Count correct predictions

Sources: [autoprompt/create_trigger.py:57-104](), [autoprompt/create_trigger.py:350-404]()

## Token Filtering and Constraints

The system implements several filtering mechanisms to constrain the search space:

### Filter Categories

| Filter Type | Purpose | Implementation |
|-------------|---------|---------------|
| **Label Tokens** | Prevent triggers from using label tokens | `filter[label_ids] = -1e32` |
| **Special Tokens** | Exclude model-specific tokens like `[CLS]`, `[SEP]` | `tokenizer.all_special_ids` |
| **Capitalized Tokens** | Remove proper nouns (lazy approach) | `isupper()` function |
| **Short Tokens** | Exclude single character tokens | `len(word) == 1` |

### Filter Application

The filter is applied during the HotFlip attack by subtracting large negative values from the gradient dot products, effectively eliminating these tokens from consideration.

Sources: [autoprompt/create_trigger.py:258-281](), [autoprompt/create_trigger.py:175-191]()

## Implementation Details

### Initialization Options

Trigger tokens can be initialized in two ways:
- **Manual**: Using `--initial-trigger` with specific tokens
- **Random**: Using `[MASK]` tokens as starting points

### Accumulation Strategy

The algorithm uses gradient accumulation across multiple batches (`args.accumulation_steps`) to:
- Reduce gradient noise
- Handle larger effective batch sizes
- Improve optimization stability

### Random Token Selection

Instead of optimizing all trigger positions simultaneously, the algorithm randomly selects one position per iteration (`token_to_flip = random.randrange(num_trigger_tokens)`). This prevents gradient staleness and improves convergence.

Sources: [autoprompt/create_trigger.py:225-233](), [autoprompt/create_trigger.py:306-338](), [autoprompt/create_trigger.py:343-348]()

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoprompt/create_trigger.py](autoprompt/create_trigger.py)

</details>



This document covers the command-line interface for the AutoPrompt trigger creation algorithm, accessible through the `autoprompt.create_trigger` module. The CLI provides the primary method for generating optimized trigger tokens using gradient-guided search across various NLP tasks including sentiment analysis, natural language inference, fact retrieval, and relation extraction.

For information about the interactive web interface, see [Interactive Demo Application](#2). For details about the underlying algorithm implementation, see [Trigger Creation Process](#4.1).

## Overview and Basic Usage

The AutoPrompt CLI is invoked as a Python module using the `-m` flag. The basic syntax follows this pattern:

```bash
python -m autoprompt.create_trigger [required_args] [optional_args]
```

The CLI accepts datasets in TSV or JSONL format and outputs optimized trigger tokens along with performance metrics. The algorithm uses gradient-based optimization to iteratively improve trigger tokens that are inserted into prompt templates.

## Command-Line Argument Flow

The following diagram illustrates how CLI arguments map to internal processing components:

```mermaid
flowchart TD
    CLI["Command Line Arguments"]
    
    subgraph "Data Input Arguments"
        TRAIN["--train"]
        DEV["--dev"]
        TEMPLATE["--template"]
        LABELMAP["--label-map"]
    end
    
    subgraph "Model Configuration"
        MODEL["--model-name"]
        BSZ["--bsz"]
        EVALSIZE["--eval-size"]
        SEED["--seed"]
    end
    
    subgraph "Algorithm Parameters"
        ITERS["--iters"]
        ACCUM["--accumulation-steps"]
        NUMCAND["--num-cand"]
        INITIAL["--initial-trigger"]
    end
    
    subgraph "Task-Specific Flags"
        TOKENIZE["--tokenize-labels"]
        FILTER["--filter"]
        USECTX["--use-ctx"]
        LAMA["--print-lama"]
    end
    
    subgraph "Internal Components"
        TEMPLATIZER["TriggerTemplatizer"]
        DATASET["Dataset Loaders"]
        PREDICTOR["PredictWrapper"]
        ACCURACY["AccuracyFn"]
        RUNMODEL["run_model()"]
    end
    
    CLI --> TRAIN
    CLI --> DEV
    CLI --> TEMPLATE
    CLI --> LABELMAP
    CLI --> MODEL
    CLI --> BSZ
    CLI --> EVALSIZE
    CLI --> SEED
    CLI --> ITERS
    CLI --> ACCUM
    CLI --> NUMCAND
    CLI --> INITIAL
    CLI --> TOKENIZE
    CLI --> FILTER
    CLI --> USECTX
    CLI --> LAMA
    
    TRAIN --> DATASET
    DEV --> DATASET
    TEMPLATE --> TEMPLATIZER
    LABELMAP --> TEMPLATIZER
    LABELMAP --> ACCURACY
    MODEL --> PREDICTOR
    BSZ --> DATASET
    EVALSIZE --> DATASET
    
    DATASET --> RUNMODEL
    TEMPLATIZER --> RUNMODEL
    PREDICTOR --> RUNMODEL
    ACCURACY --> RUNMODEL
```

Sources: [autoprompt/create_trigger.py:474-523]()

## Required Arguments

The CLI requires three essential arguments to function:

| Argument | Type | Description |
|----------|------|-------------|
| `--train` | Path | Path to training dataset (TSV or JSONL format) |
| `--dev` | Path | Path to development/validation dataset |
| `--template` | String | Prompt template with placeholders for triggers and predictions |

The template string uses special tokens: `[T]` for trigger token positions, `[P]` for prediction positions, and field placeholders like `{sentence}` for data substitution.

Sources: [autoprompt/create_trigger.py:476-478]()

## Model and Training Parameters

These arguments control the underlying language model and training process:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--model-name` | String | `bert-base-cased` | HuggingFace model identifier |
| `--bsz` | Integer | 32 | Training batch size |
| `--eval-size` | Integer | 256 | Evaluation batch size |
| `--iters` | Integer | 100 | Number of trigger search iterations |
| `--accumulation-steps` | Integer | 10 | Gradient accumulation steps |
| `--num-cand` | Integer | 10 | Number of candidate tokens per iteration |
| `--seed` | Integer | 0 | Random seed for reproducibility |

Sources: [autoprompt/create_trigger.py:497-512]()

## Label Configuration

These parameters define how labels are processed and mapped:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--label-map` | String | None | JSON object mapping labels to token lists |
| `--label-field` | String | `label` | Field name containing labels in dataset |
| `--tokenize-labels` | Flag | False | Split labels into word pieces (for LAMA) |

The `--label-map` argument expects a JSON string mapping class labels to lists of representative tokens:
```json
{"0": ["worse", "terrible"], "1": ["wonderful", "great"]}
```

Sources: [autoprompt/create_trigger.py:479], [autoprompt/create_trigger.py:482-484], [autoprompt/create_trigger.py:494-495]()

## Task-Specific Configuration

### LAMA Knowledge Probing

For fact retrieval and relation extraction tasks using LAMA format:

| Argument | Description |
|----------|-------------|
| `--filter` | Filter special tokens and proper nouns from candidates |
| `--print-lama` | Output results in LAMA JSON format |
| `--tokenize-labels` | Required for multi-token object labels |

### Relation Extraction

Additional parameters for relation extraction tasks:

| Argument | Description |
|----------|-------------|
| `--use-ctx` | Include context sentences in templates |
| `--perturbed` | Use perturbed evaluation with random object substitution |

Sources: [autoprompt/create_trigger.py:482-491], [autoprompt/create_trigger.py:506-509]()

## Task-Specific Usage Examples

The following diagram shows the typical invocation patterns for different NLP tasks:

```mermaid
flowchart LR
    subgraph "Sentiment Analysis"
        SA_CMD["python -m autoprompt.create_trigger"]
        SA_ARGS["--train SST-2/train.tsv<br/>--template '&lt;s&gt; {sentence} [T] [T] [T] [P] . &lt;/s&gt;'<br/>--label-map sentiment_labels<br/>--model-name roberta-large"]
    end
    
    subgraph "Natural Language Inference"
        NLI_CMD["python -m autoprompt.create_trigger"]
        NLI_ARGS["--train SICK_TRAIN.tsv<br/>--template '&lt;s&gt; {sentence_A} [P] [T] [T] [T] [T] {sentence_B} &lt;/s&gt;'<br/>--label-map nli_labels<br/>--model-name roberta-large"]
    end
    
    subgraph "Fact Retrieval"
        FR_CMD["python -m autoprompt.create_trigger"]
        FR_ARGS["--train facts/train.jsonl<br/>--template '&lt;s&gt; {sub_label} [T] [T] [T] [P] . &lt;/s&gt;'<br/>--tokenize-labels --filter --print-lama<br/>--label-field obj_label"]
    end
    
    subgraph "Relation Extraction"
        RE_CMD["python -m autoprompt.create_trigger"]
        RE_ARGS["--train relations/train.jsonl<br/>--template '[CLS] {context} [SEP] {sub_label} [T] [T] [T] [P] . [SEP]'<br/>--use-ctx --tokenize-labels --filter<br/>--model-name bert-base-cased"]
    end
    
    SA_CMD --> SA_ARGS
    NLI_CMD --> NLI_ARGS
    FR_CMD --> FR_ARGS
    RE_CMD --> RE_ARGS
```

Sources: [README.md:50-105]()

### Sentiment Analysis Example

```bash
python -m autoprompt.create_trigger \
    --train glue_data/SST-2/train.tsv \
    --dev glue_data/SST-2/dev.tsv \
    --template '<s> {sentence} [T] [T] [T] [P] . </s>' \
    --label-map '{"0": ["worse", "terrible"], "1": ["wonderful", "great"]}' \
    --num-cand 100 \
    --bsz 24 \
    --iters 180 \
    --model-name roberta-large
```

### Fact Retrieval Example

```bash
python -m autoprompt.create_trigger \
    --train facts/train.jsonl \
    --dev facts/dev.jsonl \
    --template '<s> {sub_label} [T] [T] [T] [P] . </s>' \
    --num-cand 10 \
    --model-name roberta-large \
    --bsz 56 \
    --iters 1000 \
    --label-field 'obj_label' \
    --tokenize-labels \
    --filter \
    --print-lama
```

Sources: [README.md:51-86]()

## Output and Results

The CLI produces several types of output during execution:

### Progress Logging

The algorithm logs progress information including:
- Current iteration number
- Training metrics per iteration  
- Development set evaluation results
- Best trigger tokens discovered so far

### Final Results

Upon completion, the CLI outputs:
- **Best trigger tokens**: The optimized sequence of trigger tokens
- **Best development metric**: Final performance score on validation data
- **LAMA format** (if `--print-lama` specified): JSON template for knowledge probing

### LAMA Output Format

When using `--print-lama`, the output includes a JSON object with the relation and complete template:

```json
{"relation": "P30", "template": "[X] is located in [MASK] ."}
```

Sources: [autoprompt/create_trigger.py:433-471]()

## Advanced Options

Additional parameters for specialized use cases:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--initial-trigger` | String List | None | Manually specified initial trigger tokens |
| `--limit` | Integer | None | Limit number of training examples |
| `--patience` | Integer | 5 | Early stopping patience (currently unused) |
| `--sentence-size` | Integer | 50 | Maximum sentence length (currently unused) |
| `--debug` | Flag | False | Enable debug-level logging |

The `--initial-trigger` parameter allows manual specification of starting tokens instead of using mask tokens:

```bash
--initial-trigger "the" "best" "movie"
```

Sources: [autoprompt/create_trigger.py:493], [autoprompt/create_trigger.py:505], [autoprompt/create_trigger.py:510-515]()

---

# Page: Supporting Tools and Utilities

# Supporting Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/finetune.py](autoprompt/finetune.py)
- [autoprompt/label_search.py](autoprompt/label_search.py)
- [autoprompt/run_linear_probe.py](autoprompt/run_linear_probe.py)

</details>



This document covers the additional tools provided in the AutoPrompt codebase for supporting tasks beyond the core trigger creation algorithm. These utilities enable traditional model evaluation methods and automated label discovery to complement the gradient-guided prompt generation approach.

The tools documented here include automated label token search, traditional model finetuning, and linear probe evaluation. For information about the core AutoPrompt trigger creation algorithm, see [Core AutoPrompt Algorithm](#4). For data processing utilities that support these tools, see [Data Processing Infrastructure](#3).

## Overview

The AutoPrompt codebase includes three main supporting utilities that provide alternative approaches to model training and evaluation:

| Tool | Purpose | Primary Use Case |
|------|---------|------------------|
| `label_search.py` | Automated label token discovery | Finding optimal label words for classification tasks |
| `finetune.py` | Traditional model finetuning | Baseline comparison with full parameter updates |
| `run_linear_probe.py` | Linear probe evaluation | Frozen representation evaluation |

These tools share common infrastructure with the main AutoPrompt system while providing complementary functionality for comprehensive model evaluation.

## Tool Architecture Overview

```mermaid
graph TB
    subgraph "Supporting Tools Layer"
        LS["label_search.py<br/>Automated Label Discovery"]
        FT["finetune.py<br/>Traditional Finetuning"]
        LP["run_linear_probe.py<br/>Linear Probe Evaluation"]
    end
    
    subgraph "Shared Infrastructure"
        UTILS["autoprompt.utils<br/>Data Loading & Processing"]
        COLLATOR["Collator<br/>Batch Processing"]
        DATASETS["Dataset Loaders<br/>load_classification_dataset"]
    end
    
    subgraph "Model Interface"
        HF_SEQ["AutoModelForSequenceClassification<br/>Finetuning Interface"]
        HF_LM["AutoModelWithLMHead<br/>Masked LM Interface"]
        POPSICLE["AutoPopsicle<br/>Linear Probe Interface"]
    end
    
    subgraph "Optimization Components"
        ADAMW["AdamW<br/>Finetuning Optimizer"]
        ADAM["Adam<br/>Linear Classifier Optimizer"]
        SCHEDULER["LambdaLR<br/>Learning Rate Scheduling"]
    end
    
    LS --> UTILS
    FT --> UTILS
    LP --> UTILS
    
    LS --> HF_LM
    FT --> HF_SEQ
    LP --> POPSICLE
    
    FT --> ADAMW
    FT --> SCHEDULER
    LP --> ADAM
    LS --> ADAM
    
    UTILS --> COLLATOR
    UTILS --> DATASETS
```

Sources: [autoprompt/label_search.py:1-166](), [autoprompt/finetune.py:1-204](), [autoprompt/run_linear_probe.py:1-152]()

## Label Search Architecture

The label search tool implements a gradient-based approach to discover optimal label tokens by training a linear classifier over masked language model embeddings.

```mermaid
graph TD
    subgraph "Input Processing"
        TRAIN_DATA["Training Dataset<br/>load_trigger_dataset"]
        TEMPLATE["Template String<br/>TriggerTemplatizer"]
        LABEL_MAP["Label Mapping<br/>JSON Configuration"]
    end
    
    subgraph "Model Components"
        LM["Language Model<br/>AutoModelWithLMHead"]
        FINAL_EMB["Final Embeddings<br/>get_final_embeddings"]
        WORD_EMB["Word Embeddings<br/>get_word_embeddings"]
        STORAGE["OutputStorage<br/>Embedding Capture"]
    end
    
    subgraph "Training Loop"
        PROJECTION["Linear Projection<br/>torch.nn.Linear"]
        OPTIMIZER["Adam Optimizer<br/>lr=3e-4"]
        LOSS["CrossEntropy Loss<br/>F.cross_entropy"]
    end
    
    subgraph "Token Discovery"
        SCORES["Similarity Scores<br/>torch.matmul + softmax"]
        TOPK["Top-K Selection<br/>row.topk(k)"]
        DECODE["Token Decoding<br/>convert_ids_to_tokens"]
    end
    
    TRAIN_DATA --> TEMPLATE
    TEMPLATE --> LM
    LABEL_MAP --> TEMPLATE
    
    LM --> FINAL_EMB
    LM --> WORD_EMB
    FINAL_EMB --> STORAGE
    
    STORAGE --> PROJECTION
    PROJECTION --> OPTIMIZER
    PROJECTION --> LOSS
    
    PROJECTION --> SCORES
    WORD_EMB --> SCORES
    SCORES --> TOPK
    TOPK --> DECODE
```

Sources: [autoprompt/label_search.py:57-135](), [autoprompt/label_search.py:39-54]()

## Finetuning and Linear Probe Workflow

```mermaid
graph LR
    subgraph "Data Preparation"
        TRAIN["Training Data<br/>load_classification_dataset"]
        DEV["Development Data<br/>Validation Set"]
        TEST["Test Data<br/>Final Evaluation"]
    end
    
    subgraph "Model Initialization"
        CONFIG["AutoConfig<br/>num_labels configuration"]
        SEQ_MODEL["AutoModelForSequenceClassification<br/>Traditional Finetuning"]
        PROBE_MODEL["AutoPopsicle<br/>Linear Probe Only"]
    end
    
    subgraph "Training Process"
        FULL_OPT["AdamW<br/>Full Parameter Optimization"]
        LINEAR_OPT["Adam<br/>Classifier Only Optimization"]
        SCHEDULER["Learning Rate Scheduler<br/>Linear Warmup + Decay"]
    end
    
    subgraph "Evaluation Pipeline"
        ACCURACY["Accuracy Calculation<br/>(preds == labels).sum()"]
        CHECKPOINT["Model Checkpointing<br/>save_pretrained"]
        TESTING["Final Test Evaluation<br/>Best Model Performance"]
    end
    
    TRAIN --> CONFIG
    DEV --> CONFIG
    TEST --> CONFIG
    
    CONFIG --> SEQ_MODEL
    CONFIG --> PROBE_MODEL
    
    SEQ_MODEL --> FULL_OPT
    PROBE_MODEL --> LINEAR_OPT
    FULL_OPT --> SCHEDULER
    
    FULL_OPT --> ACCURACY
    LINEAR_OPT --> ACCURACY
    ACCURACY --> CHECKPOINT
    CHECKPOINT --> TESTING
```

Sources: [autoprompt/finetune.py:55-174](), [autoprompt/run_linear_probe.py:23-123]()

## Command-Line Interface Specifications

### Label Search Parameters

The `label_search.py` tool accepts the following command-line arguments:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--train` | Path | Required | Training data file path |
| `--template` | str | Required | Prompt template string |
| `--label-map` | str | Required | JSON object defining label mappings |
| `--initial-trigger` | str | None | Optional manual trigger initialization |
| `--label-field` | str | 'label' | Name of the label field in data |
| `--lr` | float | 3e-4 | Learning rate for projection training |
| `--k` | int | 50 | Number of top label tokens to display |
| `--bsz` | int | 32 | Training batch size |
| `--iters` | int | 10 | Number of training iterations |
| `--model-name` | str | 'bert-base-cased' | HuggingFace model identifier |
| `--seed` | int | 0 | Random seed for reproducibility |

Sources: [autoprompt/label_search.py:138-165]()

### Finetuning Parameters

The `finetune.py` script provides comprehensive finetuning configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | Required | HuggingFace model identifier |
| `--train/dev/test` | Path | Required | Dataset file paths |
| `--field-a/field-b` | str | Required/None | Input text field names |
| `--label-field` | str | 'label' | Label field name |
| `--num-labels` | int | 2 | Number of classification labels |
| `--bsz` | int | 32 | Training batch size |
| `--epochs` | int | 3 | Number of training epochs |
| `--lr` | float | 2e-5 | Learning rate |
| `--bias-correction` | bool | False | Enable Adam bias correction |
| `--ckpt-dir` | Path | 'ckpt/' | Checkpoint directory |

Sources: [autoprompt/finetune.py:176-203]()

## Model Interface Integration

The supporting tools integrate with different HuggingFace model interfaces depending on their specific requirements:

```mermaid
graph TB
    subgraph "HuggingFace Model Types"
        LM_HEAD["AutoModelWithLMHead<br/>Masked Language Modeling"]
        SEQ_CLASS["AutoModelForSequenceClassification<br/>Classification Tasks"]
        POPSICLE["AutoPopsicle<br/>Linear Probe Interface"]
    end
    
    subgraph "Model-Specific Components"
        BERT_PRED["BertForMaskedLM<br/>cls.predictions.transform"]
        ROBERTA_PRED["RobertaForMaskedLM<br/>lm_head.layer_norm"]
        CLASSIFIER["Classification Head<br/>Linear Layer"]
    end
    
    subgraph "Usage Patterns"
        LABEL_SEARCH["Label Search<br/>Embedding Analysis"]
        FINETUNING["Traditional Finetuning<br/>Full Parameter Updates"]
        LINEAR_PROBE["Linear Probe<br/>Frozen Representations"]
    end
    
    LM_HEAD --> BERT_PRED
    LM_HEAD --> ROBERTA_PRED
    SEQ_CLASS --> CLASSIFIER
    POPSICLE --> CLASSIFIER
    
    LM_HEAD --> LABEL_SEARCH
    SEQ_CLASS --> FINETUNING
    POPSICLE --> LINEAR_PROBE
```

Sources: [autoprompt/label_search.py:39-54](), [autoprompt/finetune.py:59-62](), [autoprompt/run_linear_probe.py:26-29]()

## Training Loop Implementations

### Label Search Training Loop

The label search algorithm implements an iterative training process that optimizes a linear projection to identify semantically appropriate label tokens:

1. **Initialization**: Creates a linear projection from hidden size to number of labels [autoprompt/label_search.py:80-81]()
2. **Forward Pass**: Processes training data through the language model with fixed trigger tokens [autoprompt/label_search.py:118-122]()
3. **Embedding Extraction**: Captures embeddings at predict positions using `OutputStorage` [autoprompt/label_search.py:121-122]()
4. **Projection Training**: Updates projection weights using cross-entropy loss [autoprompt/label_search.py:123-127]()
5. **Token Discovery**: Computes similarity scores and extracts top-k candidates [autoprompt/label_search.py:129-134]()

### Finetuning Training Loop

The traditional finetuning approach follows standard GLUE task training patterns:

1. **Model Setup**: Initializes `AutoModelForSequenceClassification` with task-specific number of labels [autoprompt/finetune.py:59-62]()
2. **Optimizer Configuration**: Uses `AdamW` with configurable bias correction and weight decay [autoprompt/finetune.py:98-103]()
3. **Learning Rate Scheduling**: Implements linear warmup followed by linear decay [autoprompt/finetune.py:106-109]()
4. **Training Loop**: Full parameter updates with gradient accumulation and validation [autoprompt/finetune.py:119-156]()
5. **Checkpointing**: Saves best performing model based on development set accuracy [autoprompt/finetune.py:152-156]()

### Linear Probe Training Loop

The linear probe evaluation freezes the base model and only trains the classification head:

1. **Model Freezing**: Sets model to eval mode to prevent base parameter updates [autoprompt/run_linear_probe.py:70]()
2. **Classifier-Only Optimization**: Uses `Adam` optimizer on classifier parameters only [autoprompt/run_linear_probe.py:58]()
3. **Frozen Forward Pass**: Computes representations without gradient updates to base model [autoprompt/run_linear_probe.py:77]()
4. **Linear Classification**: Updates only the final linear layer for task-specific predictions [autoprompt/run_linear_probe.py:77-82]()

Sources: [autoprompt/label_search.py:109-135](), [autoprompt/finetune.py:119-156](), [autoprompt/run_linear_probe.py:68-82]()

---

# Page: Label Search

# Label Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [autoprompt/finetune.py](autoprompt/finetune.py)
- [autoprompt/label_search.py](autoprompt/label_search.py)
- [autoprompt/run_linear_probe.py](autoprompt/run_linear_probe.py)

</details>



## Purpose and Scope

The Label Search module provides an automated method for identifying optimal label tokens for prompt-based classification tasks. This tool uses gradient-guided search to discover which vocabulary tokens best represent each class in a given classification task, serving as a preprocessing step for the main AutoPrompt algorithm. For information about the core prompt creation algorithm, see [Trigger Creation Process](#4.1).

The module implements a linear classifier approach that analyzes model embeddings to find vocabulary tokens that are most semantically aligned with each target class, eliminating the need for manual label selection.

Sources: [autoprompt/label_search.py:1-10](), [README.md:107-118]()

## Algorithm Overview

The label search algorithm trains a linear projection layer on top of a pretrained language model to identify the most suitable label tokens for each class. The process leverages the model's internal representations to find vocabulary tokens that best capture the semantic meaning of each classification label.

```mermaid
graph TB
    subgraph "Input Components"
        TRAIN["Training Dataset<br/>TSV/JSONL Format"]
        TEMPLATE["Template String<br/>'{sentence} [T] [T] [T] [P]'"]
        LABELMAP["Label Mapping<br/>{'0': 0, '1': 1}"]
    end
    
    subgraph "Model Infrastructure" 
        MODEL["Pretrained LM<br/>load_pretrained()"]
        TOKENIZER["AutoTokenizer<br/>HuggingFace"]
        TEMPLATIZER["TriggerTemplatizer<br/>utils.TriggerTemplatizer"]
    end
    
    subgraph "Label Search Core"
        PROJECTION["Linear Projection<br/>torch.nn.Linear"]
        EMBEDDINGS["Final Embeddings<br/>get_final_embeddings()"]
        WORDEMBEDS["Word Embeddings<br/>get_word_embeddings()"]
    end
    
    subgraph "Training Loop"
        FORWARD["Forward Pass<br/>model(**inputs)"]
        EXTRACT["Extract Embeddings<br/>OutputStorage"]
        CLASSIFY["Linear Classification<br/>projection()"]
        OPTIMIZE["Optimize Weights<br/>torch.optim.Adam"]
    end
    
    subgraph "Output Analysis"
        SCORES["Similarity Scores<br/>torch.matmul()"]
        TOPK["Top-K Selection<br/>row.topk(k)"]
        DECODE["Token Decoding<br/>convert_ids_to_tokens()"]
    end
    
    TRAIN --> TEMPLATIZER
    TEMPLATE --> TEMPLATIZER  
    LABELMAP --> TEMPLATIZER
    MODEL --> EMBEDDINGS
    MODEL --> WORDEMBEDS
    TEMPLATIZER --> FORWARD
    
    EMBEDDINGS --> PROJECTION
    FORWARD --> EXTRACT
    EXTRACT --> CLASSIFY
    CLASSIFY --> OPTIMIZE
    OPTIMIZE --> FORWARD
    
    PROJECTION --> SCORES
    WORDEMBEDS --> SCORES
    SCORES --> TOPK
    TOPK --> DECODE
```

Sources: [autoprompt/label_search.py:57-135]()

## System Integration

The label search module integrates with the broader AutoPrompt ecosystem by utilizing shared infrastructure components while providing specialized functionality for label token discovery.

```mermaid
graph LR
    subgraph "Data Processing Layer"
        UTILS["autoprompt.utils<br/>Shared Utilities"]
        COLLATOR["utils.Collator<br/>Batch Processing"] 
        DATASET["utils.load_trigger_dataset<br/>Data Loading"]
        TEMPLAT["utils.TriggerTemplatizer<br/>Template Processing"]
    end
    
    subgraph "Label Search Module"
        LABELSEARCH["autoprompt.label_search<br/>main()"]
        LOADPRETRAINED["load_pretrained()<br/>Model Loading"]
        GETEMBEDS["get_final_embeddings()<br/>Layer Access"]
        GETWORDS["get_word_embeddings()<br/>Vocab Access"]
    end
    
    subgraph "Model Interface"
        BERTLM["BertForMaskedLM<br/>BERT Support"]
        ROBERTALM["RobertaForMaskedLM<br/>RoBERTa Support"] 
        OUTPUTSTORAGE["utils.OutputStorage<br/>Embedding Capture"]
    end
    
    subgraph "Core AutoPrompt"
        CREATETRIGGER["autoprompt.create_trigger<br/>Main Algorithm"]
        REPLACETOKENS["ct.replace_trigger_tokens<br/>Token Replacement"]
    end
    
    UTILS --> LABELSEARCH
    COLLATOR --> LABELSEARCH
    DATASET --> LABELSEARCH
    TEMPLAT --> LABELSEARCH
    
    LABELSEARCH --> LOADPRETRAINED
    LOADPRETRAINED --> BERTLM
    LOADPRETRAINED --> ROBERTALM
    GETEMBEDS --> BERTLM
    GETEMBEDS --> ROBERTALM
    GETWORDS --> BERTLM
    GETWORDS --> ROBERTALM
    
    OUTPUTSTORAGE --> LABELSEARCH
    REPLACETOKENS --> LABELSEARCH
    
    LABELSEARCH -.-> CREATETRIGGER
```

Sources: [autoprompt/label_search.py:19-21](), [autoprompt/label_search.py:39-55]()

## Command-Line Interface

The label search module provides a comprehensive command-line interface for automated label token discovery across different tasks and models.

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--train` | Path | Required | Training data file path |
| `--template` | str | Required | Template string with placeholders |
| `--label-map` | str | Required | JSON mapping of labels to indices |
| `--model-name` | str | `'bert-base-cased'` | HuggingFace model identifier |
| `--iters` | int | `10` | Number of training iterations |
| `--k` | int | `50` | Number of top label tokens to display |

### Additional Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--initial-trigger` | str | `None` | Manual trigger initialization |
| `--label-field` | str | `'label'` | Label field name in dataset |
| `--lr` | float | `3e-4` | Learning rate for projection layer |
| `--bsz` | int | `32` | Batch size for training |
| `--use-ctx` | flag | `False` | Enable context sentence usage |
| `--seed` | int | `0` | Random seed for reproducibility |

Sources: [autoprompt/label_search.py:139-156]()

## Implementation Architecture

The label search implementation follows a structured approach that separates model-specific logic from the core optimization algorithm.

### Model Support Architecture

```mermaid
graph TD
    subgraph "Model Loading"
        AUTOCONFIG["AutoConfig.from_pretrained()<br/>Model Configuration"]
        AUTOMODEL["AutoModelWithLMHead<br/>Generic Model Loading"]
        AUTOTOKENIZER["AutoTokenizer.from_pretrained()<br/>Tokenizer Loading"]
    end
    
    subgraph "Model-Specific Access"
        BERTCHECK{"isinstance(BertForMaskedLM)"}
        ROBERTACHECK{"isinstance(RobertaForMaskedLM)"}
        
        BERTFINAL["model.cls.predictions.transform<br/>BERT Final Layer"]
        BERTWORDS["model.cls.predictions.decoder.weight<br/>BERT Word Embeddings"]
        
        ROBERTAFINAL["model.lm_head.layer_norm<br/>RoBERTa Final Layer"]  
        ROBERTAWORDS["model.lm_head.decoder.weight<br/>RoBERTa Word Embeddings"]
    end
    
    subgraph "Training Infrastructure"
        PROJECTION["torch.nn.Linear<br/>Classification Head"]
        OPTIMIZER["torch.optim.Adam<br/>Parameter Optimization"]
        EMBEDSTORAGE["utils.OutputStorage<br/>Gradient Hook"]
    end
    
    AUTOCONFIG --> AUTOMODEL
    AUTOMODEL --> AUTOTOKENIZER
    AUTOMODEL --> BERTCHECK
    AUTOMODEL --> ROBERTACHECK
    
    BERTCHECK -->|True| BERTFINAL
    BERTCHECK -->|True| BERTWORDS
    ROBERTACHECK -->|True| ROBERTAFINAL  
    ROBERTACHECK -->|True| ROBERTAWORDS
    
    BERTFINAL --> EMBEDSTORAGE
    ROBERTAFINAL --> EMBEDSTORAGE
    BERTWORDS --> PROJECTION
    ROBERTAWORDS --> PROJECTION
    
    PROJECTION --> OPTIMIZER
```

Sources: [autoprompt/label_search.py:26-36](), [autoprompt/label_search.py:39-55]()

### Training Loop Implementation

The core training algorithm alternates between forward passes through the language model and optimization of the linear projection layer.

```mermaid
graph LR
    subgraph "Data Processing"
        BATCH["DataLoader Batch<br/>model_inputs, labels"]
        TRIGMASK["trigger_mask<br/>Trigger Token Positions"]
        PREDMASK["predict_mask<br/>Prediction Token Positions"]
    end
    
    subgraph "Forward Pass"
        REPLACE["ct.replace_trigger_tokens()<br/>Insert Trigger Tokens"]
        FORWARD["model(**model_inputs)<br/>Language Model Forward"]
        EXTRACT["embedding_storage.get()<br/>Extract Embeddings"]
    end
    
    subgraph "Classification"
        MASKSELECT["embeddings.masked_select()<br/>Select Prediction Embeddings"]
        PROJECT["projection(embeddings)<br/>Linear Classification"]
        LOSS["F.cross_entropy()<br/>Classification Loss"]
    end
    
    subgraph "Optimization"
        BACKWARD["loss.backward()<br/>Compute Gradients"]
        STEP["optimizer.step()<br/>Update Parameters"]
        ANALYZE["torch.matmul()<br/>Analyze Token Similarity"]
    end
    
    BATCH --> TRIGMASK
    BATCH --> PREDMASK
    TRIGMASK --> REPLACE
    REPLACE --> FORWARD
    FORWARD --> EXTRACT
    
    EXTRACT --> MASKSELECT
    PREDMASK --> MASKSELECT
    MASKSELECT --> PROJECT
    PROJECT --> LOSS
    
    LOSS --> BACKWARD
    BACKWARD --> STEP
    STEP --> ANALYZE
```

Sources: [autoprompt/label_search.py:110-135]()

## Usage Examples

### Sentiment Analysis Label Search

For binary sentiment classification tasks using BERT:

```bash
python -m autoprompt.label_search \
    --train ../data/SST-2/train.tsv \
    --template '[CLS] {sentence} [T] [T] [T] [P]. [SEP]' \
    --label-map '{"0": 0, "1": 1}' \
    --iters 50 \
    --model-name 'bert-base-cased'
```

### Natural Language Inference Label Search

For three-way NLI classification using RoBERTa:

```bash
python -m autoprompt.label_search \
    --train ../data/SICK-E-balanced/3-balance/SICK_TRAIN_ALL_S.tsv \
    --template '<s> {sentence_A} [P] [T] [T] [T] [T] {sentence_B} </s>' \
    --label-map '{"ENTAILMENT": 0, "CONTRADICTION": 1, "NEUTRAL": 2}' \
    --iters 50 \
    --model-name roberta-large
```

### Output Interpretation

The tool outputs the top-k most similar tokens for each class after each iteration:

```
Top k for class 0: worse, bad, terrible, awful, disappointing
Top k for class 1: wonderful, great, excellent, amazing, fantastic
```

This output guides the selection of label tokens for use in the main AutoPrompt trigger creation process.

Sources: [README.md:109-117](), [autoprompt/label_search.py:131-134]()

## Integration with Core AutoPrompt

The label search results inform the `--label-map` parameter used in the main `create_trigger` module, creating a seamless workflow from label discovery to trigger optimization.

Sources: [README.md:51-63](), [autoprompt/label_search.py:68-69]()

---

# Page: Model Finetuning and Linear Probing

# Model Finetuning and Linear Probing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/finetune.py](autoprompt/finetune.py)
- [autoprompt/label_search.py](autoprompt/label_search.py)
- [autoprompt/run_linear_probe.py](autoprompt/run_linear_probe.py)

</details>



This document covers the traditional supervised learning approaches provided in the AutoPrompt codebase for baseline comparisons and alternative training strategies. These tools complement the main AutoPrompt trigger creation algorithm by providing standard fine-tuning and linear probe evaluation methods.

For information about the core AutoPrompt gradient-based trigger optimization, see [Core AutoPrompt Algorithm](#4). For automated label token discovery specifically for prompt-based tasks, the label search functionality is also covered in this document.

## Overview

The AutoPrompt codebase includes three complementary supervised learning approaches:

| Approach | Script | Purpose | Parameters Trained |
|----------|--------|---------|-------------------|
| Traditional Finetuning | `finetune.py` | Full model adaptation | All model parameters |
| Linear Probing | `run_linear_probe.py` | Frozen feature evaluation | Classification head only |
| Label Search | `label_search.py` | Label token discovery | Linear projection layer |

These methods serve different evaluation and comparison purposes within the AutoPrompt framework, allowing researchers to establish baselines and understand the relative effectiveness of prompt-based approaches.

## Traditional Model Finetuning

### Architecture and Implementation

The traditional finetuning approach in [autoprompt/finetune.py:1-204]() implements standard end-to-end supervised learning for text classification tasks. The system uses HuggingFace's `AutoModelForSequenceClassification` architecture with full parameter optimization.

```mermaid
graph TD
    subgraph "Finetuning Pipeline"
        INPUT["Input Text Pairs<br/>field_a, field_b"]
        TOKENIZER["AutoTokenizer<br/>Text → Token IDs"]
        MODEL["AutoModelForSequenceClassification<br/>All Parameters Trainable"]
        LOSS["CrossEntropyLoss<br/>Classification Objective"]
        OPTIMIZER["AdamW + Scheduler<br/>Learning Rate Warmup"]
    end
    
    subgraph "Training Loop"
        FORWARD["Forward Pass<br/>model(**model_inputs)"]
        BACKWARD["Backward Pass<br/>loss.backward()"]
        UPDATE["Parameter Update<br/>optimizer.step()"]
        EVAL["Validation Evaluation<br/>Accuracy Computation"]
    end
    
    subgraph "Model Management"
        CHECKPOINT["Best Model Saving<br/>model.save_pretrained()"]
        SCHEDULER_STEP["Learning Rate Update<br/>scheduler.step()"]
    end
    
    INPUT --> TOKENIZER
    TOKENIZER --> MODEL
    MODEL --> LOSS
    LOSS --> OPTIMIZER
    
    OPTIMIZER --> FORWARD
    FORWARD --> BACKWARD
    BACKWARD --> UPDATE
    UPDATE --> EVAL
    EVAL --> CHECKPOINT
    UPDATE --> SCHEDULER_STEP
    SCHEDULER_STEP --> FORWARD
```

**Sources:** [autoprompt/finetune.py:55-204]()

### Key Components

The finetuning implementation includes several sophisticated training components:

**Learning Rate Scheduling**: The system implements linear warmup followed by linear decay using `get_linear_schedule_with_warmup` [autoprompt/finetune.py:37-52](). This creates a learning rate schedule with 10% of total steps as warmup period [autoprompt/finetune.py:106-109]().

**Optimization Strategy**: Uses AdamW optimizer with configurable bias correction [autoprompt/finetune.py:93-103]():
- Weight decay: 1e-2
- Configurable beta parameters based on `--bias-correction` flag
- Default learning rate: 2e-5

**Data Loading**: Utilizes the shared infrastructure from `utils.load_classification_dataset` [autoprompt/finetune.py:65-91]() for consistent data processing across training, development, and test splits.

### Command Line Interface

The finetuning script accepts comprehensive configuration through command-line arguments:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `--model-name` | str | Required | HuggingFace model identifier |
| `--train/dev/test` | Path | Required | Dataset file paths |
| `--field-a/field-b` | str | Required | Input text field names |
| `--epochs` | int | 3 | Number of training epochs |
| `--bsz` | int | 32 | Batch size |
| `--lr` | float | 2e-5 | Learning rate |
| `--bias-correction` | flag | False | Enable Adam bias correction |

**Sources:** [autoprompt/finetune.py:176-204]()

## Linear Probing

### Conceptual Framework

Linear probing evaluates the quality of learned representations by training only a classification head while keeping the base model frozen. The [autoprompt/run_linear_probe.py:1-152]() implementation uses a custom `AutoPopsicle` wrapper that isolates the classification layer.

```mermaid
graph TD
    subgraph "Linear Probe Architecture"
        FROZEN["Frozen Base Model<br/>AutoPopsicle.from_pretrained()"]
        CLASSIFIER["Trainable Classifier<br/>model.classifier.parameters()"]
        INPUT["Text Input<br/>Tokenized Sequences"]
        FEATURES["Fixed Features<br/>model.eval() throughout"]
        LOGITS["Classification Logits<br/>Linear Transformation"]
    end
    
    subgraph "Training Constraints"
        EVAL_MODE["model.eval()<br/>Frozen Representations"]
        OPTIMIZER["Adam Optimizer<br/>classifier parameters only"]
        SIMPLE_SCHEDULE["No Learning Rate Scheduling<br/>Fixed 1e-3 rate"]
    end
    
    INPUT --> FROZEN
    FROZEN --> FEATURES
    FEATURES --> CLASSIFIER
    CLASSIFIER --> LOGITS
    
    EVAL_MODE --> FROZEN
    OPTIMIZER --> CLASSIFIER
    SIMPLE_SCHEDULE --> OPTIMIZER
```

**Sources:** [autoprompt/run_linear_probe.py:23-57](), [autoprompt/run_linear_probe.py:67-83]()

### Implementation Details

The linear probe implementation ensures representation freezing through several mechanisms:

**Model State Management**: The base model remains in evaluation mode throughout training [autoprompt/run_linear_probe.py:70](), preventing updates to batch normalization and dropout layers.

**Parameter Isolation**: Only classifier parameters are included in the optimizer [autoprompt/run_linear_probe.py:58]():
```
optimizer = torch.optim.Adam(model.classifier.parameters(), lr=args.lr, weight_decay=1e-6)
```

**Simplified Training**: Unlike full finetuning, linear probing uses:
- Basic Adam optimizer without sophisticated scheduling
- Higher default learning rate (1e-3 vs 2e-5)
- Longer default training (10 epochs vs 3)
- Minimal weight decay (1e-6)

**Sources:** [autoprompt/run_linear_probe.py:58-83]()

## Label Search for Automated Discovery

### Purpose and Methodology

The label search functionality [autoprompt/label_search.py:1-166]() addresses a key challenge in prompt-based learning: identifying effective label words for classification tasks. This tool trains a linear projection to find tokens most suitable for representing class labels.

```mermaid
graph TD
    subgraph "Label Search Setup"
        TEMPLATE["Prompt Template<br/>TriggerTemplatizer"]
        TRIGGERS["Trigger Tokens<br/>Initial or [MASK] tokens"]
        MODEL["Masked Language Model<br/>BertForMaskedLM/RobertaForMaskedLM"]
        PROJECTION["Linear Projection<br/>hidden_size → num_classes"]
    end
    
    subgraph "Training Process"
        EMBEDDINGS["Final Layer Embeddings<br/>get_final_embeddings()"]
        PREDICT_MASK["Prediction Position<br/>predict_mask selection"]
        LOGITS["Classification Logits<br/>projection(predict_embeddings)"]
        LOSS["CrossEntropyLoss<br/>Label Classification"]
    end
    
    subgraph "Label Discovery"
        WORD_EMBEDDINGS["Word Embedding Matrix<br/>get_word_embeddings()"]
        SIMILARITY["Cosine Similarity<br/>projection.weight @ word_embeddings.T"]
        SOFTMAX["Softmax Normalization<br/>F.softmax(scores, dim=0)"]
        TOPK["Top-K Selection<br/>row.topk(args.k)"]
    end
    
    TEMPLATE --> TRIGGERS
    TRIGGERS --> MODEL
    MODEL --> EMBEDDINGS
    EMBEDDINGS --> PREDICT_MASK
    PREDICT_MASK --> LOGITS
    LOGITS --> LOSS
    
    PROJECTION --> SIMILARITY
    WORD_EMBEDDINGS --> SIMILARITY
    SIMILARITY --> SOFTMAX
    SOFTMAX --> TOPK
```

**Sources:** [autoprompt/label_search.py:57-135]()

### Technical Implementation

The label search algorithm operates through several key phases:

**Model Access Functions**: The system includes model-specific functions to access embedding layers [autoprompt/label_search.py:39-55]():
- `get_final_embeddings()`: Accesses the final transformation layer before prediction
- `get_word_embeddings()`: Retrieves the word embedding matrix for similarity computation

**Training Loop**: For each iteration [autoprompt/label_search.py:109-135]():
1. Forward pass through the masked language model with frozen trigger tokens
2. Extract embeddings at prediction positions using `predict_mask`
3. Apply linear projection to get classification logits
4. Compute cross-entropy loss and update projection parameters

**Label Discovery**: After each training iteration [autoprompt/label_search.py:129-134]():
1. Compute similarity between projection weights and word embeddings
2. Apply softmax normalization across vocabulary
3. Select top-k tokens for each class
4. Display discovered label candidates

### Configuration Parameters

The label search accepts specialized parameters for prompt-based evaluation:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--template` | Required | Prompt template with [T] and [P] placeholders |
| `--label-map` | Required | JSON mapping from class indices to label tokens |
| `--initial-trigger` | None | Manual trigger initialization (otherwise uses [MASK]) |
| `--k` | 50 | Number of label candidates to display |
| `--iters` | 10 | Training iterations for projection learning |

**Sources:** [autoprompt/label_search.py:139-156]()

## Comparative Analysis

### Computational Requirements

The three approaches differ significantly in computational cost and parameter requirements:

```mermaid
graph LR
    subgraph "Parameter Updates"
        FULL["Full Finetuning<br/>All Parameters<br/>~110M (BERT-base)"]
        LINEAR["Linear Probe<br/>Classifier Only<br/>~2K parameters"]
        LABEL["Label Search<br/>Projection Layer<br/>~768×num_classes"]
    end
    
    subgraph "Training Efficiency"
        FULL_TIME["Slow Training<br/>Full Forward/Backward"]
        LINEAR_TIME["Fast Training<br/>Frozen Base Model"]
        LABEL_TIME["Medium Training<br/>Small Projection Layer"]
    end
    
    FULL --> FULL_TIME
    LINEAR --> LINEAR_TIME
    LABEL --> LABEL_TIME
```

**Sources:** [autoprompt/finetune.py:98-109](), [autoprompt/run_linear_probe.py:58](), [autoprompt/label_search.py:80-81]()

### Use Case Scenarios

Each method serves distinct evaluation purposes:

**Traditional Finetuning**: Establishes upper-bound performance baselines for comparison with AutoPrompt results. Useful when task-specific adaptation is acceptable and computational resources permit full training.

**Linear Probing**: Evaluates the quality of pre-trained representations without task-specific fine-tuning. Essential for understanding how well models capture task-relevant features in their frozen representations.

**Label Search**: Discovers optimal label words for prompt-based approaches, complementing the trigger optimization in AutoPrompt. Particularly valuable for tasks where label choice significantly impacts performance.

**Sources:** [autoprompt/finetune.py:1-6](), [autoprompt/run_linear_probe.py:1-6](), [autoprompt/label_search.py:1-5]()

---

# Page: Datasets and Pre-generated Assets

# Datasets and Pre-generated Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/bert-mouth.png](app/assets/bert-mouth.png)
- [app/assets/sst2_dev.jsonl](app/assets/sst2_dev.jsonl)
- [app/assets/sst2_train.jsonl](app/assets/sst2_train.jsonl)
- [app/assets/template.png](app/assets/template.png)
- [prompts/fact_retrieval_bert_prompts.jsonl](prompts/fact_retrieval_bert_prompts.jsonl)
- [prompts/fact_retrieval_roberta_prompts.jsonl](prompts/fact_retrieval_roberta_prompts.jsonl)
- [prompts/relation_extraction_bert_prompts.jsonl](prompts/relation_extraction_bert_prompts.jsonl)
- [prompts/relation_extraction_roberta_prompts.jsonl](prompts/relation_extraction_roberta_prompts.jsonl)

</details>



This section documents the datasets, pre-generated prompt templates, and static assets included with the AutoPrompt system. These assets provide ready-to-use data for training and evaluation, as well as pre-optimized prompts for common tasks and models.

For information about the core data processing utilities that load and transform these assets, see [Data Processing Infrastructure](#3). For details about how these assets are used in the interactive demo, see [Interactive Demo Application](#2).

## Asset Structure Overview

The AutoPrompt repository includes several categories of assets organized across different directories:

```mermaid
graph TD
    subgraph "Asset Categories"
        SST2["SST-2 Dataset<br/>app/assets/*.jsonl"]
        PROMPTS["Pre-generated Prompts<br/>prompts/*.jsonl"] 
        IMAGES["Static Images<br/>app/assets/*.png"]
    end
    
    subgraph "Data Loading Pipeline"
        LOAD_TRIGGER["load_trigger_dataset()"]
        LOAD_CLASS["load_classification_dataset()"]
        TEMPLATE["TriggerTemplatizer"]
    end
    
    subgraph "Core System Integration"
        CREATE["create_trigger.py"]
        DEMO["Streamlit Demo<br/>app/run.py"]
        EVAL["Model Evaluation"]
    end
    
    SST2 --> LOAD_CLASS
    SST2 --> DEMO
    PROMPTS --> TEMPLATE
    PROMPTS --> EVAL
    IMAGES --> DEMO
    
    LOAD_CLASS --> CREATE
    LOAD_TRIGGER --> CREATE
    TEMPLATE --> CREATE
    
    style SST2 fill:#e8f5e8
    style PROMPTS fill:#fff3e0
    style IMAGES fill:#f3e5f5
```

Sources: [app/assets/sst2_train.jsonl:1-33](), [app/assets/sst2_dev.jsonl:1-33](), [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/fact_retrieval_roberta_prompts.jsonl:1-42]()

## SST-2 Sentiment Analysis Dataset

The Stanford Sentiment Treebank version 2 (SST-2) dataset is included for sentiment classification tasks. This binary classification dataset contains movie review sentences labeled as positive ("good") or negative ("bad").

### File Structure

| File | Purpose | Records | Format |
|------|---------|---------|---------|
| `app/assets/sst2_train.jsonl` | Training data | ~32 (truncated) | JSONL |
| `app/assets/sst2_dev.jsonl` | Development/validation data | ~32 (truncated) | JSONL |

### Data Schema

Each record follows this JSON structure:

```json
{
    "label": "good|bad",
    "idx": "unique_identifier", 
    "sentence": "text_content"
}
```

**Example records:**
```json
{"label": "bad", "idx": "61123", "sentence": "in its yearning for the days "}
{"label": "good", "idx": "23159", "sentence": "of riveting set pieces "}
{"label": "bad", "idx": "27987", "sentence": "( swimfan ) falls victim to sloppy plotting , an insultingly unbelievable final act and a villainess who is too crazy to be interesting . "}
```

### Integration with AutoPrompt

```mermaid
graph LR
    subgraph "SST-2 Data Files"
        TRAIN["sst2_train.jsonl<br/>Training Examples"]
        DEV["sst2_dev.jsonl<br/>Development Examples"]
    end
    
    subgraph "Data Processing"
        LOADER["load_classification_dataset()<br/>autoprompt/utils.py"]
        TEMPLATEIZER["TriggerTemplatizer<br/>Template Application"]
        COLLATOR["Collator<br/>Batch Processing"]
    end
    
    subgraph "Model Interface"
        TOKENIZER["HuggingFace Tokenizer<br/>Text → Token IDs"]
        MODEL["Language Model<br/>BERT/RoBERTa"]
        PREDICT["PredictWrapper<br/>Classification Output"]
    end
    
    TRAIN --> LOADER
    DEV --> LOADER
    LOADER --> TEMPLATEIZER
    TEMPLATEIZER --> COLLATOR
    COLLATOR --> TOKENIZER
    TOKENIZER --> MODEL
    MODEL --> PREDICT
```

The SST-2 data is loaded through the `load_classification_dataset()` function and processed with sentiment-specific label mappings like `{"0": ["worse"], "1": ["wonderful"]}` for prompt-based classification.

Sources: [app/assets/sst2_train.jsonl:1-33](), [app/assets/sst2_dev.jsonl:1-33]()

## Pre-generated Prompt Templates

The `prompts/` directory contains optimized prompt templates for different models and tasks, generated through previous AutoPrompt training runs. These provide starting points for common knowledge probing and relation extraction scenarios.

### Available Prompt Collections

| File | Model | Task | Relations |
|------|-------|------|-----------|
| `fact_retrieval_bert_prompts.jsonl` | BERT | Fact Retrieval | 41 relation types |
| `fact_retrieval_roberta_prompts.jsonl` | RoBERTa | Fact Retrieval | 41 relation types |
| `relation_extraction_bert_prompts.jsonl` | BERT | Relation Extraction | 39 relation types |
| `relation_extraction_roberta_prompts.jsonl` | RoBERTa | Relation Extraction | 39 relation types |

### Template Schema

Each prompt template follows this structure:

```json
{
    "relation": "wikidata_property_id",
    "template": "template_string_with_placeholders"
}
```

Templates use `[X]` and `[Y]` as entity placeholders, with optimized trigger tokens inserted at strategic positions.

### Example Templates

**BERT Fact Retrieval:**
```json
{"relation": "P1001", "template": "[X]vik nationwide disabilities policing within [Y]."}
{"relation": "P101", "template": "[X] probability earliest fame totaled studying [Y]."}
{"relation": "P103", "template": "[X]PA communerug speaks proper [Y]."}
```

**RoBERTa Relation Extraction:**
```json
{"relation": "P1001", "template": "[X] congratulated killers counterparts residing outage [Y] ."}
{"relation": "P101", "template": "[X]itations illustratingModern‐ risked [Y] ."}
{"relation": "P103", "template": "[X] website canceled learn languageposition [Y] ."}
```

### Relation Coverage

The templates cover common Wikidata relations including:

- **P17**: Country/territory relations
- **P19/P20**: Birth/death place
- **P27**: Nationality/citizenship  
- **P106**: Occupation
- **P136**: Genre classification
- **P159**: Headquarters location
- **P264**: Record label
- **P463**: Organization membership

### Template Loading and Usage

```mermaid
graph TD
    subgraph "Prompt Template Files"
        BERT_FACT["fact_retrieval_bert_prompts.jsonl"]
        ROBERTA_FACT["fact_retrieval_roberta_prompts.jsonl"] 
        BERT_REL["relation_extraction_bert_prompts.jsonl"]
        ROBERTA_REL["relation_extraction_roberta_prompts.jsonl"]
    end
    
    subgraph "Template Processing"
        LOAD["JSON Line Loading"]
        PARSE["Template Parsing<br/>[X], [Y] Placeholders"]
        SELECT["Relation Selection<br/>By Property ID"]
    end
    
    subgraph "AutoPrompt Integration"
        TEMPLATE_CLASS["TriggerTemplatizer<br/>Template Application"]
        REPLACE["replace_trigger_tokens()<br/>Token Substitution"]
        MODEL_INPUT["Model Input Generation"]
    end
    
    BERT_FACT --> LOAD
    ROBERTA_FACT --> LOAD  
    BERT_REL --> LOAD
    ROBERTA_REL --> LOAD
    
    LOAD --> PARSE
    PARSE --> SELECT
    SELECT --> TEMPLATE_CLASS
    TEMPLATE_CLASS --> REPLACE
    REPLACE --> MODEL_INPUT
```

These pre-generated templates can be used directly for evaluation or as initialization for new trigger optimization runs, providing substantial time savings over training from scratch.

Sources: [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/fact_retrieval_roberta_prompts.jsonl:1-42](), [prompts/relation_extraction_bert_prompts.jsonl:1-40](), [prompts/relation_extraction_roberta_prompts.jsonl:1-40]()

## Static Demo Assets  

The demo application includes visual assets for the user interface:

| File | Purpose | Usage |
|------|---------|-------|
| `app/assets/bert-mouth.png` | BERT model illustration | Streamlit interface |
| `app/assets/template.png` | Template visualization | UI documentation |

These PNG files provide visual context in the interactive demo interface, helping users understand the AutoPrompt process and model architecture.

Sources: [app/assets/bert-mouth.png:1-10](), [app/assets/template.png:1-10]()

## Data Format Integration

All dataset and prompt assets integrate with the core AutoPrompt data processing pipeline through standardized loaders and formatters:

```mermaid
graph LR
    subgraph "Asset Types"
        CLASSIFICATION["Classification Data<br/>SST-2 JSONL"]
        TEMPLATES["Template Data<br/>Prompt JSONL"] 
        IMAGES["Static Assets<br/>PNG Files"]
    end
    
    subgraph "Loading Functions"
        LOAD_CLASS["load_classification_dataset()"]
        LOAD_TRIGGER["load_trigger_dataset()"]
        STREAMLIT_LOAD["st.image()"]
    end
    
    subgraph "Processing Pipeline"
        UTILS["autoprompt/utils.py<br/>Data Utilities"]
        TEMPLATEIZER["TriggerTemplatizer<br/>Template Processing"]
        COLLATOR["Collator<br/>Batching"]
    end
    
    CLASSIFICATION --> LOAD_CLASS
    TEMPLATES --> LOAD_TRIGGER  
    IMAGES --> STREAMLIT_LOAD
    
    LOAD_CLASS --> UTILS
    LOAD_TRIGGER --> UTILS
    UTILS --> TEMPLATEIZER
    TEMPLATEIZER --> COLLATOR
```

The assets support both command-line usage through the core AutoPrompt algorithms and interactive usage through the Streamlit demo application, providing flexibility for different use cases and workflows.

Sources: [app/assets/sst2_train.jsonl:1-33](), [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [app/assets/bert-mouth.png:1-10]()

---

# Page: SST-2 Sentiment Analysis Dataset

# SST-2 Sentiment Analysis Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/bert-mouth.png](app/assets/bert-mouth.png)
- [app/assets/sst2_dev.jsonl](app/assets/sst2_dev.jsonl)
- [app/assets/sst2_train.jsonl](app/assets/sst2_train.jsonl)
- [app/assets/template.png](app/assets/template.png)

</details>



This document describes the Stanford Sentiment Treebank v2 (SST-2) dataset files included with the AutoPrompt system, their structure, and how they integrate with the core AutoPrompt functionality for sentiment classification tasks.

For information about other datasets and pre-generated assets, see [Pre-generated Prompt Templates](#6.2). For details about the data processing infrastructure that handles these files, see [Data Processing Infrastructure](#3).

## Dataset Overview

The SST-2 dataset provides binary sentiment classification data used for training and evaluating AutoPrompt's trigger generation capabilities. The dataset consists of movie review sentences labeled as either positive ("good") or negative ("bad") sentiment.

### File Organization

```mermaid
graph TB
    subgraph "SST-2 Dataset Files"
        TRAIN["sst2_train.jsonl<br/>Training Data<br/>~67K samples"]
        DEV["sst2_dev.jsonl<br/>Development Data<br/>~872 samples"]
    end
    
    subgraph "Data Processing"
        LOADER["load_trigger_dataset()<br/>autoprompt/utils.py"]
        TEMPLATE["TriggerTemplatizer<br/>Template Processing"]
    end
    
    subgraph "AutoPrompt Components"
        DEMO["Streamlit Demo App<br/>app/run.py"]
        CREATE["create_trigger.py<br/>Core Algorithm"]
        SEARCH["label_search.py<br/>Label Discovery"]
    end
    
    TRAIN --> LOADER
    DEV --> LOADER
    LOADER --> TEMPLATE
    TEMPLATE --> DEMO
    TEMPLATE --> CREATE
    TEMPLATE --> SEARCH
```

Sources: [app/assets/sst2_train.jsonl:1-33](), [app/assets/sst2_dev.jsonl:1-33]()

## Data Format and Structure

Each dataset file uses JSON Lines format (.jsonl), where each line contains a single JSON object representing one labeled example.

### Record Schema

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `label` | string | Sentiment label: "good" or "bad" | "good" |
| `idx` | string | Unique identifier for the sample | "23159" |
| `sentence` | string | Text content to be classified | "of riveting set pieces" |

### Sample Data Structure

```mermaid
graph LR
    subgraph "JSON Record Structure"
        RECORD["JSON Object"]
        LABEL["label: 'good'/'bad'"]
        IDX["idx: 'unique_id'"]
        SENTENCE["sentence: 'text_content'"]
    end
    
    RECORD --> LABEL
    RECORD --> IDX  
    RECORD --> SENTENCE
```

Sources: [app/assets/sst2_train.jsonl:1-10](), [app/assets/sst2_dev.jsonl:1-10]()

## Training Data Analysis

The training dataset (`sst2_train.jsonl`) contains diverse movie review fragments with balanced sentiment distribution:

**Positive Examples:**
- `"of riveting set pieces"` (idx: "23159")
- `"all-star reunions"` (idx: "21277") 
- `"astonishingly skillful and moving"` (idx: "25838")

**Negative Examples:**
- `"in its yearning for the days"` (idx: "61123")
- `"has been sacrificed for the sake of spectacle"` (idx: "35653")
- `"hard to imagine acting that could be any flatter"` (idx: "49778")

Sources: [app/assets/sst2_train.jsonl:1-25]()

## Development Data Characteristics  

The development dataset (`sst2_dev.jsonl`) serves as validation data with similar structure but different content distribution:

**Positive Examples:**
- `"has a lot of the virtues of eastwood at his best"` (idx: "48")
- `"among the year's most intriguing explorations of alienation"` (idx: "75")

**Negative Examples:**
- `"stultifyingly, dumbfoundingly, mind-numbingly bad"` (idx: "690")
- `"the iditarod lasts for days - this just felt like it did"` (idx: "21")

Sources: [app/assets/sst2_dev.jsonl:1-20]()

## Integration with AutoPrompt System

### Data Loading Pipeline

```mermaid
graph TD
    subgraph "File System"
        TRAIN_FILE["app/assets/sst2_train.jsonl"]
        DEV_FILE["app/assets/sst2_dev.jsonl"]
    end
    
    subgraph "Data Processing Pipeline"
        LOAD_FUNC["load_trigger_dataset()<br/>autoprompt/utils.py"]
        PARSE["JSON Lines Parser"]
        VALIDATE["Schema Validation"]
        CONVERT["Format Conversion"]
    end
    
    subgraph "Template Processing"
        TEMPLATER["TriggerTemplatizer"]
        MASK_GEN["Mask Generation"]
        BATCH["Collator Batching"]
    end
    
    subgraph "Model Input"
        INPUT_IDS["input_ids"]
        TRIGGER_MASK["trigger_mask"] 
        PREDICT_MASK["predict_mask"]
    end
    
    TRAIN_FILE --> LOAD_FUNC
    DEV_FILE --> LOAD_FUNC
    LOAD_FUNC --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> CONVERT
    CONVERT --> TEMPLATER
    TEMPLATER --> MASK_GEN
    MASK_GEN --> BATCH
    BATCH --> INPUT_IDS
    BATCH --> TRIGGER_MASK
    BATCH --> PREDICT_MASK
```

Sources: [app/assets/sst2_train.jsonl:1-33](), [app/assets/sst2_dev.jsonl:1-33]()

### Usage Contexts

The SST-2 dataset is utilized across multiple AutoPrompt components:

1. **Interactive Demo Application** - Loads dataset for user experimentation
2. **Trigger Creation Algorithm** - Uses training data for gradient-based optimization
3. **Label Search** - Employs both train/dev sets for label token discovery
4. **Evaluation Pipeline** - Development set serves as validation data

### Label Mapping

The binary sentiment labels map to prediction tokens as follows:

| Dataset Label | Prediction Token | Semantic Meaning |
|---------------|------------------|------------------|
| "bad" | "worse" | Negative sentiment |
| "good" | "wonderful" | Positive sentiment |

This mapping allows the AutoPrompt system to generate triggers that guide language models toward appropriate sentiment classifications.

Sources: [app/assets/sst2_train.jsonl:1-33](), [app/assets/sst2_dev.jsonl:1-33]()

---

# Page: Pre-generated Prompt Templates

# Pre-generated Prompt Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/fact_retrieval_bert_prompts.jsonl](prompts/fact_retrieval_bert_prompts.jsonl)
- [prompts/fact_retrieval_roberta_prompts.jsonl](prompts/fact_retrieval_roberta_prompts.jsonl)
- [prompts/relation_extraction_bert_prompts.jsonl](prompts/relation_extraction_bert_prompts.jsonl)
- [prompts/relation_extraction_roberta_prompts.jsonl](prompts/relation_extraction_roberta_prompts.jsonl)

</details>



This document covers the pre-generated prompt template files stored in JSONL format within the `prompts/` directory. These templates contain automatically optimized trigger sequences for knowledge probing tasks using BERT and RoBERTa models.

For information about the template processing system that uses these files, see [Template System](#3.1). For details about the core algorithm that generates these templates, see [Core AutoPrompt Algorithm](#4).

## Purpose and File Structure

The AutoPrompt system includes four pre-generated prompt template files that contain optimized trigger sequences for two main task types across two model architectures:

| Task Type | BERT Templates | RoBERTa Templates |
|-----------|----------------|-------------------|
| Fact Retrieval | `fact_retrieval_bert_prompts.jsonl` | `fact_retrieval_roberta_prompts.jsonl` |
| Relation Extraction | `relation_extraction_bert_prompts.jsonl` | `relation_extraction_roberta_prompts.jsonl` |

Each file contains optimized prompt templates that have been pre-computed using the AutoPrompt algorithm for specific Wikidata relation properties. These templates eliminate the need to run the computationally expensive optimization process from scratch for common knowledge probing tasks.

## Template File Format

### JSONL Structure
Each file follows the JSON Lines format where each line represents a single optimized template:

```json
{"relation": "P101", "template": "[X] probability earliest fame totaled studying [Y]."}
{"relation": "P103", "template": "[X]PA communerug speaks proper [Y]."}
```

### Template Components
- **relation**: Wikidata property ID (e.g., "P101" for field of work, "P103" for native language)
- **template**: Optimized prompt template containing subject placeholder `[X]`, object placeholder `[Y]`, and automatically generated trigger tokens

### Placeholder Conventions
- `[X]`: Subject entity placeholder (e.g., "Albert Einstein")  
- `[Y]`: Object entity placeholder (e.g., "physics")
- Trigger tokens: Automatically optimized words positioned between placeholders to maximize prediction accuracy

Sources: [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/fact_retrieval_roberta_prompts.jsonl:1-42]()

## Template Categories and Relations

### Supported Wikidata Relations
The template files cover 41 distinct Wikidata property relations commonly used in knowledge probing tasks:

```mermaid
graph TB
    subgraph "Person Relations"
        P19["P19: Place of Birth"]
        P20["P20: Place of Death"] 
        P27["P27: Country of Citizenship"]
        P39["P39: Position Held"]
        P106["P106: Occupation"]
        P108["P108: Employer"]
    end
    
    subgraph "Location Relations"
        P17["P17: Country"]
        P131["P131: Located In"]
        P276["P276: Location"]
        P36["P36: Capital"]
        P30["P30: Continent"]
    end
    
    subgraph "Organization Relations"
        P159["P159: Headquarters"]
        P127["P127: Owned By"]
        P463["P463: Member Of"]
        P176["P176: Manufacturer"]
    end
    
    subgraph "Cultural Relations"
        P103["P103: Native Language"]
        P37["P37: Official Language"]
        P140["P140: Religion"]
        P136["P136: Genre"]
        P407["P407: Language of Work"]
    end
```

### Task-Specific Variations
**Fact Retrieval Tasks**: Templates optimized for direct factual lookup where the model predicts missing information.

**Relation Extraction Tasks**: Templates optimized for identifying relationships between entities in context.

Sources: [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/relation_extraction_bert_prompts.jsonl:1-42]()

## Model-Specific Template Differences

### BERT vs RoBERTa Optimization
The templates show distinct optimization patterns between BERT and RoBERTa models due to their different tokenization and training approaches:

```mermaid
graph LR
    subgraph "BERT Templates"
        BERT_P103["P103: '[X]PA communerug speaks proper [Y].'"]
        BERT_P106["P106: '[X] supporters studied politicians musician turned [Y].'"]
        BERT_P159["P159: '[X] isnky galleries headquartered in [Y].'"]
    end
    
    subgraph "RoBERTa Templates"  
        ROB_P103["P103: '[X]neau optionally fluent!?\" traditional [Y] .'"]
        ROB_P106["P106: '[X] (), astronomers businessman·former [Y] .'"]
        ROB_P159["P159: '[X] spinsCompany organisedLocation near [Y] .'"]
    end
    
    BERT_P103 -.-> ROB_P103
    BERT_P106 -.-> ROB_P106  
    BERT_P159 -.-> ROB_P159
```

**BERT Templates**: Often contain more coherent word sequences and standard punctuation patterns.

**RoBERTa Templates**: Frequently include special characters, unusual tokenization boundaries, and less syntactically coherent trigger sequences due to RoBERTa's byte-pair encoding approach.

Sources: [prompts/fact_retrieval_bert_prompts.jsonl:3-4](), [prompts/fact_retrieval_roberta_prompts.jsonl:3-4]()

## Integration with AutoPrompt System

### Template Loading and Usage
The pre-generated templates integrate with the broader AutoPrompt system through the data processing pipeline:

```mermaid
graph TD
    subgraph "Template Files"
        BERT_FR["fact_retrieval_bert_prompts.jsonl"]
        BERT_RE["relation_extraction_bert_prompts.jsonl"] 
        ROB_FR["fact_retrieval_roberta_prompts.jsonl"]
        ROB_RE["relation_extraction_roberta_prompts.jsonl"]
    end
    
    subgraph "Data Processing"
        LOADER["Dataset Loader"]
        TEMPLATIZER["TriggerTemplatizer"]
        COLLATOR["Collator"]
    end
    
    subgraph "Model Interface"
        TOKENIZER["HuggingFace Tokenizer"]
        MODEL["Language Model"]
        PREDICTOR["PredictWrapper"]
    end
    
    BERT_FR --> LOADER
    BERT_RE --> LOADER
    ROB_FR --> LOADER  
    ROB_RE --> LOADER
    
    LOADER --> TEMPLATIZER
    TEMPLATIZER --> COLLATOR
    COLLATOR --> TOKENIZER
    TOKENIZER --> MODEL
    MODEL --> PREDICTOR
```

### Template Selection Logic
Templates are selected based on:
- **Model Architecture**: BERT vs RoBERTa variants
- **Task Type**: Fact retrieval vs relation extraction
- **Relation Property**: Specific Wikidata property ID

The system automatically matches templates to the configured model and task parameters during runtime.

Sources: [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/fact_retrieval_roberta_prompts.jsonl:1-42](), [prompts/relation_extraction_bert_prompts.jsonl:1-42](), [prompts/relation_extraction_roberta_prompts.jsonl:1-42]()

## Template Characteristics and Quality

### Trigger Token Patterns
The optimized trigger tokens exhibit several characteristic patterns:

| Pattern Type | BERT Example | RoBERTa Example |
|--------------|--------------|-----------------|
| Coherent Words | `"[X] supporters studied politicians musician turned [Y]."` | `"[X] (), astronomers businessman·former [Y] ."` |
| Fragmented Tokens | `"[X]ediatric close suburb throughout northwest [Y]."` | `"[X]\u00a2List unsu rivers spanning [Y] ."` |
| Special Characters | `"[X] m³ badminton pieces internationally representing [Y]."` | `"[X]vanathering preferred languagesEnglish [Y] ."` |

### Template Effectiveness
These pre-generated templates have been optimized through the full AutoPrompt algorithm and represent high-performing prompt configurations for their respective tasks. They provide:

- **Immediate Usability**: No optimization computation required
- **Proven Performance**: Pre-validated on standard benchmarks  
- **Task Specialization**: Tailored for specific relation types
- **Model Compatibility**: Architecture-specific optimizations

Sources: [prompts/fact_retrieval_bert_prompts.jsonl:1-42](), [prompts/fact_retrieval_roberta_prompts.jsonl:1-42](), [prompts/relation_extraction_bert_prompts.jsonl:1-42](), [prompts/relation_extraction_roberta_prompts.jsonl:1-42]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/cuda/devcontainer.json](.devcontainer/cuda/devcontainer.json)
- [Dockerfile](Dockerfile)
- [compose.yml](compose.yml)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of setting up the development environment for the AutoPrompt codebase. It covers the available development environment options, dependency requirements, and containerized development workflows. The AutoPrompt system requires specific versions of machine learning libraries and CUDA support for optimal performance.

For detailed dependency installation procedures, see [Dependencies and Installation](#7.1). For comprehensive Docker usage instructions, see [Docker and Development Containers](#7.2). For testing environment configuration, see [Testing Framework](#7.3).

## Development Environment Options

The AutoPrompt codebase supports multiple development environment configurations to accommodate different hardware setups and development preferences. The system is designed to work with CUDA-enabled GPUs for accelerated training but can also run on CPU-only environments.

### Environment Configuration Overview

```mermaid
graph TD
    DEV["Development Environment Setup"]
    
    subgraph "Local Installation"
        PYTHON["Python 3.7.17<br/>pyenv managed"]
        DEPS["requirements.txt<br/>dependencies"]
        SPACY["spacy en model<br/>python -m spacy download en"]
    end
    
    subgraph "Docker Environment"
        DOCKERFILE["Dockerfile<br/>CUDA 10.1 + Ubuntu 18.04"]
        COMPOSE["compose.yml<br/>sentiment-trigger-creation service"]
        NVIDIA["NVIDIA Docker Runtime<br/>GPU support"]
    end
    
    subgraph "VS Code DevContainer"
        DEVJSON[".devcontainer/cuda/devcontainer.json<br/>VS Code configuration"]
        EXTENSIONS["Python Extensions<br/>pylance, ruff, jupyter"]
        SETTINGS["Python Settings<br/>pyenv interpreter path"]
    end
    
    DEV --> PYTHON
    DEV --> DOCKERFILE
    DEV --> DEVJSON
    
    PYTHON --> DEPS
    DEPS --> SPACY
    
    DOCKERFILE --> COMPOSE
    COMPOSE --> NVIDIA
    
    DEVJSON --> EXTENSIONS
    EXTENSIONS --> SETTINGS
```

**Sources:** [Dockerfile:1-29](), [requirements.txt:1-12](), [.devcontainer/cuda/devcontainer.json:1-25](), [compose.yml:1-27]()

## Core Dependencies

The AutoPrompt system requires specific versions of key machine learning and NLP libraries to ensure compatibility with the gradient-based trigger creation algorithms. The dependency specifications are defined in `requirements.txt` and are automatically installed in containerized environments.

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Deep Learning | `torch` | 1.4.0 | PyTorch framework for model training |
| Transformers | `transformers` | 2.9.1 | HuggingFace model implementations |
| Web Interface | `streamlit` | 0.79.0 | Interactive demo application |
| Data Processing | `pandas` | 1.2.1 | Dataset manipulation |
| NLP Processing | `spacy` | 2.2.0 | Text preprocessing utilities |
| Visualization | `matplotlib` | 3.1.1 | Result plotting and analysis |
| Testing | `pytest` | (latest) | Unit test framework |

**Sources:** [requirements.txt:1-12]()

## Docker-Based Development

The primary recommended development approach uses Docker containers with CUDA support for consistent environment setup across different systems. The Docker configuration supports both interactive development and automated trigger creation workflows.

### Docker Infrastructure Components

```mermaid
graph TB
    subgraph "Base Infrastructure"
        CUDA["nvcr.io/nvidia/cuda:10.1-devel-ubuntu18.04<br/>Base CUDA image"]
        PYENV["pyenv installation<br/>Python version management"]
        PYTHON37["Python 3.7.17<br/>Global Python version"]
    end
    
    subgraph "Package Installation"
        APT["apt packages<br/>gcc, make, git-core, dev libraries"]
        REQUIREMENTS["requirements.txt installation<br/>pip install -r /opt/requirements.txt"]
        SPACYMODEL["spacy model download<br/>python -m spacy download en"]
    end
    
    subgraph "Service Configuration"
        COMPOSE["sentiment-trigger-creation service<br/>compose.yml"]
        AUTOPROMPT["autoprompt.create_trigger execution<br/>SST-2 training workflow"]
        GPUSUPPORT["nvidia GPU reservations<br/>CUDA device access"]
    end
    
    CUDA --> PYENV
    PYENV --> PYTHON37
    PYTHON37 --> APT
    APT --> REQUIREMENTS
    REQUIREMENTS --> SPACYMODEL
    
    SPACYMODEL --> COMPOSE
    COMPOSE --> AUTOPROMPT
    AUTOPROMPT --> GPUSUPPORT
```

**Sources:** [Dockerfile:1-29](), [compose.yml:1-27]()

The Docker Compose service `sentiment-trigger-creation` is pre-configured with optimal parameters for SST-2 sentiment analysis trigger creation, including batch sizes, iteration counts, and GPU resource allocation.

## VS Code Development Container

The codebase includes a VS Code development container configuration that provides a fully integrated development environment with Python tooling, linting, and debugging capabilities. The container configuration extends the base Docker image with development-specific extensions and settings.

### Development Container Configuration

The `.devcontainer/cuda/devcontainer.json` configuration specifies:

- **Container Name**: `autoprompt-dev-cuda`
- **Python Interpreter**: `/root/.pyenv/shims/python` (pyenv-managed)
- **Extensions**: Python language support, Pylance type checking, Ruff linting, Jupyter notebook support
- **GPU Access**: `--gpus all` runtime arguments for CUDA support
- **Linting Configuration**: Ruff with `pyproject.toml` configuration file

**Sources:** [.devcontainer/cuda/devcontainer.json:1-25]()

## Environment Verification

After setting up any of the development environments, the system can be verified by running the basic AutoPrompt functionality. The Docker Compose configuration demonstrates a complete working example that processes SST-2 data using the `autoprompt.create_trigger` module with RoBERTa-large model and specific template configuration.

The verification workflow includes:
- Model loading and tokenization
- Dataset processing from `glue_data/SST-2/` files  
- Trigger token optimization with gradient computation
- GPU utilization for accelerated training

For comprehensive testing procedures and environment validation, see [Testing Framework](#7.3). For detailed configuration file documentation, see [Configuration Files](#7.4).

**Sources:** [compose.yml:9-20]()

---

# Page: Dependencies and Installation

# Dependencies and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document details the Python package dependencies required for the AutoPrompt system and provides installation instructions. It covers the specific versions of libraries needed for machine learning, web interface, data processing, and development utilities.

For information about Docker containerization and development containers, see [Docker and Development Containers](#7.2). For testing framework setup, see [Testing Framework](#7.3).

## Dependency Overview

The AutoPrompt system relies on several categories of dependencies that support different aspects of the codebase functionality:

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core ML Dependencies"
        TORCH["torch==1.4.0<br/>[Deep Learning Framework]"]
        TRANSFORMERS["transformers==2.9.1<br/>[Pre-trained Models]"]
        NUMPY["numpy==1.17.2<br/>[Numerical Computing]"]
    end
    
    subgraph "Web Interface Dependencies"
        STREAMLIT["streamlit==0.79.0<br/>[Demo Application]"]
        MATPLOTLIB["matplotlib==3.1.1<br/>[Visualization]"]
        PANDAS["pandas==1.2.1<br/>[Data Manipulation]"]
    end
    
    subgraph "NLP & Processing Dependencies"
        SPACY["spacy==2.2.0<br/>[Text Processing]"]
        TQDM["tqdm==4.49.0<br/>[Progress Bars]"]
    end
    
    subgraph "Development & Utilities"
        PYTEST["pytest<br/>[Testing Framework]"]
        TERMCOLOR["termcolor==1.1.0<br/>[Colored Terminal Output]"]
        COLORAMA["colorama==0.4.1<br/>[Cross-platform Coloring]"]
    end
    
    TORCH --> |"Gradient computation"| TRANSFORMERS
    STREAMLIT --> |"Data display"| PANDAS
    STREAMLIT --> |"Chart rendering"| MATPLOTLIB
    TRANSFORMERS --> |"Array operations"| NUMPY
    SPACY --> |"Text preprocessing"| NUMPY
    TQDM --> |"Progress tracking"| STREAMLIT
```

Sources: [requirements.txt:1-12]()

## Core Dependencies

| Category | Package | Version | Purpose | Used By |
|----------|---------|---------|---------|---------|
| **Deep Learning** | `torch` | 1.4.0 | Neural network framework, gradient computation | `autoprompt.create_trigger`, `autoprompt.utils` |
| **NLP Models** | `transformers` | 2.9.1 | Pre-trained language models (BERT, RoBERTa) | Model loading and inference |
| **Numerical** | `numpy` | 1.17.2 | Array operations, mathematical functions | Data processing throughout |
| **Web Interface** | `streamlit` | 0.79.0 | Interactive demo application | `app.run` |
| **Data Processing** | `pandas` | 1.2.1 | DataFrame operations, CSV handling | Dataset loading and manipulation |
| **NLP Processing** | `spacy` | 2.2.0 | Text tokenization and processing | Text preprocessing utilities |
| **Visualization** | `matplotlib` | 3.1.1 | Chart generation for demo app | Results visualization |
| **Progress Tracking** | `tqdm` | 4.49.0 | Progress bars during training | Long-running operations |
| **Terminal Output** | `termcolor` | 1.1.0 | Colored console output | Status messages |
| **Terminal Output** | `colorama` | 0.4.1 | Cross-platform color support | Console formatting |
| **Testing** | `pytest` | (latest) | Unit testing framework | Test execution |

Sources: [requirements.txt:1-11]()

## Installation Process

### Installation Workflow

```mermaid
graph TD
    START["Installation Start"] --> PYTHON_CHECK["Python 3.6+ Available?"]
    
    PYTHON_CHECK -->|"Yes"| VENV_CREATE["Create Virtual Environment<br/>`python -m venv autoprompt-env`"]
    PYTHON_CHECK -->|"No"| PYTHON_INSTALL["Install Python 3.6+"]
    PYTHON_INSTALL --> VENV_CREATE
    
    VENV_CREATE --> VENV_ACTIVATE["Activate Environment<br/>`source autoprompt-env/bin/activate`"]
    VENV_ACTIVATE --> CLONE_REPO["Clone Repository<br/>`git clone https://github.com/ucinlp/autoprompt`"]
    CLONE_REPO --> CD_REPO["Navigate to Directory<br/>`cd autoprompt`"]
    
    CD_REPO --> PIP_INSTALL["Install Dependencies<br/>`pip install -r requirements.txt`"]
    
    PIP_INSTALL --> TORCH_CHECK["PyTorch Installation Success?"]
    TORCH_CHECK -->|"Yes"| SPACY_DOWNLOAD["Download spaCy Model<br/>`python -m spacy download en_core_web_sm`"]
    TORCH_CHECK -->|"No"| TORCH_MANUAL["Manual PyTorch Installation<br/>Check CUDA compatibility"]
    TORCH_MANUAL --> SPACY_DOWNLOAD
    
    SPACY_DOWNLOAD --> VERIFY["Verify Installation<br/>`python -c 'import torch, transformers'`"]
    VERIFY --> COMPLETE["Installation Complete"]
```

Sources: [requirements.txt:1-12]()

## Version Compatibility Considerations

### Critical Version Dependencies

The specified versions in `requirements.txt` represent a tested configuration with known compatibility:

- **PyTorch 1.4.0**: Required for gradient computation compatibility with the HotFlip algorithm implementation
- **Transformers 2.9.1**: Specific API version compatibility for model loading and tokenization
- **Streamlit 0.79.0**: Web interface components and caching mechanisms
- **NumPy 1.17.2**: Mathematical operations and array handling compatibility

### Component-Dependency Mapping

```mermaid
graph LR
    subgraph "AutoPrompt Components"
        CREATE_TRIGGER["create_trigger.py<br/>[Main Algorithm]"]
        UTILS["utils.py<br/>[Data Processing]"]
        APP_RUN["app/run.py<br/>[Demo Interface]"]
        LABEL_SEARCH["label_search.py<br/>[Label Discovery]"]
    end
    
    subgraph "Required Dependencies"
        TORCH_DEP["torch==1.4.0"]
        TRANSFORMERS_DEP["transformers==2.9.1"]
        STREAMLIT_DEP["streamlit==0.79.0"]
        NUMPY_DEP["numpy==1.17.2"]
        PANDAS_DEP["pandas==1.2.1"]
        SPACY_DEP["spacy==2.2.0"]
    end
    
    CREATE_TRIGGER --> TORCH_DEP
    CREATE_TRIGGER --> TRANSFORMERS_DEP
    CREATE_TRIGGER --> NUMPY_DEP
    
    UTILS --> TORCH_DEP
    UTILS --> TRANSFORMERS_DEP
    UTILS --> NUMPY_DEP
    UTILS --> SPACY_DEP
    
    APP_RUN --> STREAMLIT_DEP
    APP_RUN --> PANDAS_DEP
    APP_RUN --> NUMPY_DEP
    
    LABEL_SEARCH --> TORCH_DEP
    LABEL_SEARCH --> TRANSFORMERS_DEP
```

Sources: [requirements.txt:1-11]()

## Installation Commands

### Standard Installation

```bash
# Create and activate virtual environment
python -m venv autoprompt-env
source autoprompt-env/bin/activate  # On Windows: autoprompt-env\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy language model
python -m spacy download en_core_web_sm
```

### Development Installation

For development work including testing capabilities:

```bash
# Install with development dependencies
pip install -r requirements.txt

# Verify pytest installation
pytest --version

# Run tests to verify installation
pytest tests/
```

### GPU Support Considerations

The specified `torch==1.4.0` version supports both CPU and GPU computation. For GPU support, ensure CUDA compatibility:

```bash
# Check PyTorch CUDA availability after installation
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

Sources: [requirements.txt:5](), [requirements.txt:11]()

---

# Page: Docker and Development Containers

# Docker and Development Containers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/cuda/devcontainer.json](.devcontainer/cuda/devcontainer.json)
- [Dockerfile](Dockerfile)
- [compose.yml](compose.yml)

</details>



This document covers the Docker-based development environment and container configurations available in the AutoPrompt codebase. It provides guidance on setting up consistent development environments using Docker containers and VS Code development containers, including GPU support for CUDA-accelerated training.

For information about Python dependencies and local installation, see [Dependencies and Installation](#7.1). For details about testing within containers, see [Testing Framework](#7.3).

## Container Architecture Overview

The AutoPrompt project provides multiple containerization options to ensure consistent development and execution environments across different systems.

**Docker Container Architecture**
```mermaid
graph TB
    subgraph "Host System"
        HOST_GPU["NVIDIA GPU Hardware"]
        HOST_DOCKER["Docker Engine"]
        HOST_FILES["Project Files<br/>./workspace"]
    end
    
    subgraph "Base Container Image"
        BASE_IMAGE["nvidia/cuda:10.1-devel-ubuntu18.04"]
        SYSTEM_DEPS["System Dependencies<br/>gcc, curl, git, etc."]
        PYENV["Python Environment Manager<br/>pyenv 3.7.17"]
    end
    
    subgraph "AutoPrompt Container"
        PYTHON_DEPS["Python Dependencies<br/>requirements.txt"]
        SPACY_MODEL["spaCy English Model<br/>en_core_web_sm"]
        WORKSPACE["/workspace<br/>Mounted Project Directory"]
    end
    
    subgraph "Development Extensions"
        DEVCONTAINER["VS Code Dev Container<br/>.devcontainer/cuda/"]
        COMPOSE_SERVICE["Docker Compose Service<br/>sentiment-trigger-creation"]
    end
    
    HOST_GPU --> BASE_IMAGE
    HOST_DOCKER --> BASE_IMAGE
    HOST_FILES --> WORKSPACE
    
    BASE_IMAGE --> SYSTEM_DEPS
    SYSTEM_DEPS --> PYENV
    PYENV --> PYTHON_DEPS
    PYTHON_DEPS --> SPACY_MODEL
    
    WORKSPACE --> DEVCONTAINER
    WORKSPACE --> COMPOSE_SERVICE
    
    DEVCONTAINER --> HOST_DOCKER
    COMPOSE_SERVICE --> HOST_DOCKER
```

Sources: [Dockerfile:1-29](), [compose.yml:1-27](), [.devcontainer/cuda/devcontainer.json:1-25]()

## Docker Image Configuration

The primary Docker image is built from an NVIDIA CUDA base image to support GPU-accelerated model training and inference.

### Base Image and System Setup

The [Dockerfile:1-11]() establishes the foundation using Ubuntu 18.04 with CUDA 10.1 development tools:

- **Base Image**: `nvcr.io/nvidia/cuda:10.1-devel-ubuntu18.04`
- **System Dependencies**: Essential build tools including `gcc`, `make`, `curl`, `wget`, `git-core`
- **Development Libraries**: `zlib1g-dev`, `libreadline-dev`, `libsqlite3-dev`, `libssl-dev`, `libffi-dev`

### Python Environment Management  

The container uses `pyenv` for Python version management [Dockerfile:12-23]():

| Component | Configuration |
|-----------|---------------|
| Python Version | 3.7.17 |
| Environment Manager | pyenv |
| Installation Path | `/root/.pyenv` |
| Global Python | Set via `pyenv global 3.7.17` |

### Dependency Installation

Python dependencies are installed from [requirements.txt]() [Dockerfile:25-27](), followed by the spaCy English language model download.

Sources: [Dockerfile:1-29]()

## Development Container Integration

The `.devcontainer` configuration enables seamless VS Code development within the Docker environment.

**VS Code Dev Container Workflow**
```mermaid
graph LR
    subgraph "Local Development"
        VSCODE["VS Code Editor"]
        DEVCONTAINER_JSON[".devcontainer/cuda/<br/>devcontainer.json"]
        PROJECT_FILES["Local Project Files"]
    end
    
    subgraph "Container Runtime"
        CONTAINER["autoprompt-dev-cuda<br/>Container Instance"]
        PYTHON_ENV["Python 3.7.17<br/>Environment"]
        GPU_ACCESS["GPU Access<br/>--gpus all"]
    end
    
    subgraph "VS Code Extensions"
        PYTHON_EXT["ms-python.python"]
        PYLANCE["ms-python.vscode-pylance"]
        RUFF["charliermarsh.ruff"]
        JUPYTER["ms-toolsai.jupyter-keymap"]
    end
    
    VSCODE --> DEVCONTAINER_JSON
    DEVCONTAINER_JSON --> CONTAINER
    PROJECT_FILES --> CONTAINER
    
    CONTAINER --> PYTHON_ENV
    CONTAINER --> GPU_ACCESS
    
    CONTAINER --> PYTHON_EXT
    CONTAINER --> PYLANCE
    CONTAINER --> RUFF
    CONTAINER --> JUPYTER
```

### Container Configuration

The [.devcontainer/cuda/devcontainer.json:1-25]() defines the development container:

- **Container Name**: `autoprompt-dev-cuda`
- **Build Context**: Uses the root `Dockerfile` with relative path `../../Dockerfile`
- **GPU Support**: Enabled via `runArgs: ["--gpus", "all"]`

### VS Code Extensions and Settings

The development container automatically installs essential extensions:

| Extension | Purpose |
|-----------|---------|
| `ms-python.python` | Core Python language support |
| `ms-python.vscode-pylance` | Advanced Python IntelliSense |
| `charliermarsh.ruff` | Fast Python linter and formatter |
| `ms-toolsai.jupyter-keymap` | Jupyter notebook integration |

Key settings configured [.devcontainer/cuda/devcontainer.json:17-22]():
- **Python Interpreter**: `/root/.pyenv/shims/python`
- **Ruff Configuration**: Points to `pyproject.toml`

Sources: [.devcontainer/cuda/devcontainer.json:1-25]()

## Docker Compose Services

The `compose.yml` file defines a complete service for running AutoPrompt trigger creation tasks.

### Service Definition

The `sentiment-trigger-creation` service [compose.yml:2-20]() provides a ready-to-use configuration:

**Service Components**:
- **Build Context**: Current directory with `Dockerfile`
- **Volume Mount**: `./:/workspace` for live code editing
- **Working Directory**: `/workspace`
- **GPU Resources**: Single NVIDIA GPU reservation

### Command Configuration

The default command demonstrates SST-2 sentiment analysis trigger creation [compose.yml:9-20]():

```bash
python3 -m autoprompt.create_trigger 
  --train glue_data/SST-2/train.tsv 
  --dev glue_data/SST-2/dev.tsv 
  --template '<s> {sentence} [T] [T] [T] [P] . </s>' 
  --label-map '{"0": [...], "1": [...]}' 
  --model-name roberta-large
```

### GPU Resource Management

The service includes explicit GPU resource allocation [compose.yml:21-27]():

| Resource Type | Configuration |
|---------------|---------------|
| Driver | nvidia |
| Device Count | 1 |
| Capabilities | gpu |

**Container GPU Integration Flow**
```mermaid
graph TB
    subgraph "Host GPU Resources"
        NVIDIA_DRIVER["NVIDIA Driver"]
        GPU_HARDWARE["GPU Hardware"]
        DOCKER_RUNTIME["Docker with nvidia-container-runtime"]
    end
    
    subgraph "Compose Configuration"
        COMPOSE_YML["compose.yml"]
        GPU_RESERVATION["GPU Resource Reservation<br/>driver: nvidia, count: 1"]
        VOLUME_MOUNT["Volume Mount<br/>./:/workspace"]
    end
    
    subgraph "Container Execution"
        AUTOPROMPT_SERVICE["sentiment-trigger-creation<br/>Service"]
        CUDA_CONTAINER["CUDA Container Environment"]
        TRIGGER_CREATION["create_trigger.py<br/>Execution"]
    end
    
    NVIDIA_DRIVER --> DOCKER_RUNTIME
    GPU_HARDWARE --> DOCKER_RUNTIME
    
    COMPOSE_YML --> GPU_RESERVATION
    GPU_RESERVATION --> DOCKER_RUNTIME
    VOLUME_MOUNT --> AUTOPROMPT_SERVICE
    
    DOCKER_RUNTIME --> CUDA_CONTAINER
    AUTOPROMPT_SERVICE --> CUDA_CONTAINER
    CUDA_CONTAINER --> TRIGGER_CREATION
```

Sources: [compose.yml:1-27]()

## Usage Workflows

### Development Container Workflow

1. **Container Setup**: Open project in VS Code and select "Reopen in Container"
2. **Environment Access**: Automatic Python interpreter and extension configuration
3. **GPU Development**: Full GPU access for model training and inference
4. **Live Development**: Code changes reflected immediately via volume mount

### Docker Compose Workflow

1. **Service Launch**: `docker-compose up sentiment-trigger-creation`
2. **Automated Execution**: Runs complete trigger creation pipeline
3. **Resource Management**: GPU automatically allocated and released
4. **Result Access**: Output files available in mounted workspace

### Custom Container Usage

For custom workflows, build and run the container directly:

```bash
docker build -t autoprompt .
docker run --gpus all -v $(pwd):/workspace -it autoprompt
```

Sources: [Dockerfile:1-29](), [compose.yml:1-27](), [.devcontainer/cuda/devcontainer.json:1-25]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [pytest.ini](pytest.ini)
- [tests/test_create_trigger.py](tests/test_create_trigger.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This document covers the comprehensive testing infrastructure for the AutoPrompt system, including unit tests, test utilities, and continuous integration setup. The testing framework validates core functionality across data processing, model interfaces, and prompt optimization algorithms.

For information about development environment dependencies and installation procedures, see [Dependencies and Installation](#7.1). For CI/CD pipeline configuration details, see [Configuration Files](#7.4).

## Purpose and Scope

The AutoPrompt testing framework provides automated validation of:
- Data processing utilities and template system functionality
- Model integration and gradient computation mechanisms  
- Trigger token manipulation and optimization components
- Cross-model compatibility (BERT, RoBERTa) validation

The framework uses pytest as the primary testing engine with CircleCI for continuous integration, ensuring code quality and preventing regressions across all core system components.

## Test Organization Structure

```mermaid
graph TD
    subgraph "Test Suite Architecture"
        ROOT["tests/"]
        UTILS["test_utils.py"]
        TRIGGER["test_create_trigger.py"]
        CONFIG["pytest.ini"]
    end
    
    subgraph "Core Modules Under Test"
        AUTOPROMPT_UTILS["autoprompt.utils"]
        CREATE_TRIGGER["autoprompt.create_trigger"]
        MODELS["HuggingFace Models"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests"]
        INTEGRATION["Integration Tests"]
        MODEL_COMPAT["Model Compatibility Tests"]
    end
    
    ROOT --> UTILS
    ROOT --> TRIGGER
    ROOT --> CONFIG
    
    UTILS --> AUTOPROMPT_UTILS
    TRIGGER --> CREATE_TRIGGER
    
    UTILS --> UNIT
    TRIGGER --> UNIT
    UTILS --> MODEL_COMPAT
    TRIGGER --> MODEL_COMPAT
    
    AUTOPROMPT_UTILS --> MODELS
    CREATE_TRIGGER --> MODELS
```

Sources: [tests/test_utils.py:1-160](), [tests/test_create_trigger.py:1-64](), [pytest.ini:1-5]()

## Core Test Classes and Components

### Data Processing Tests

The `TestTriggerTemplatizer` class validates the template processing system across different model architectures:

| Test Method | Purpose | Models Tested |
|-------------|---------|---------------|
| `test_bert` | Validates BERT-specific templating | BERT-base-cased |
| `test_roberta` | Validates RoBERTa-specific templating | RoBERTa-base |

Key validation points include:
- Template token replacement (`[T]`, `[P]` tokens)
- Mask generation (`trigger_mask`, `predict_mask`)
- Label encoding and mapping
- Model input format compliance

```mermaid
graph LR
    subgraph "TriggerTemplatizer Test Flow"
        SETUP["setUp()"]
        TEMPLATE["Template: '[T] [T] {arbitrary} [T] {fields} [P]'"]
        INSTANCE["Test Instance Data"]
        TEMPLIZE["templatizer()"]
        VALIDATE["Validation Assertions"]
    end
    
    subgraph "Validation Checks"
        LABEL_CHECK["Label Token Mapping"]
        MASK_CHECK["trigger_mask & predict_mask"]
        INPUT_CHECK["Model Input Keys"]
        SPECIAL_CHECK["[MASK] Token Replacement"]
    end
    
    SETUP --> TEMPLATE
    TEMPLATE --> INSTANCE
    INSTANCE --> TEMPLIZE
    TEMPLIZE --> VALIDATE
    
    VALIDATE --> LABEL_CHECK
    VALIDATE --> MASK_CHECK
    VALIDATE --> INPUT_CHECK
    VALIDATE --> SPECIAL_CHECK
```

Sources: [tests/test_utils.py:27-112]()

### Model Integration Tests

The `TestGradientStorage` class validates the gradient capture mechanism essential for trigger optimization:

```mermaid
graph TD
    subgraph "Gradient Storage Test Architecture"
        EMB["torch.nn.Embedding"]
        STORAGE["GradientStorage"]
        INPUT["Input Tensor [0,1,2,1]"]
        OUTPUT["Embedding Outputs"]
        GRAD["Gradient Computation"]
        COMPARE["Gradient Comparison"]
    end
    
    EMB --> STORAGE
    INPUT --> EMB
    EMB --> OUTPUT
    OUTPUT --> GRAD
    STORAGE --> COMPARE
    GRAD --> COMPARE
```

The test validates that `GradientStorage.get()` correctly captures gradients from embedding layers during backpropagation.

Sources: [tests/test_create_trigger.py:30-44]()

### Trigger Token Manipulation Tests

The `test_replace_trigger_tokens` function validates the core mechanism for updating trigger tokens during optimization:

| Input Component | Test Data | Expected Behavior |
|-----------------|-----------|-------------------|
| `model_inputs['input_ids']` | `[[1,2,3,4], [1,1,1,0]]` | Token sequence input |
| `trigger_ids` | `[[5,6]]` | New trigger token values |
| `trigger_mask` | `[[True,True,False,False], [False,True,False,True]]` | Position indicators |
| Expected Output | `[[5,6,3,4], [1,5,1,6]]` | Updated sequences |

Sources: [tests/test_create_trigger.py:46-64]()

## Test Execution and Configuration

### Pytest Configuration

The testing framework uses pytest with specific configuration settings defined in `pytest.ini`:

```
testpaths = tests/
pythonpath = ./  
log_format = %(asctime)s - %(levelname)s - %(name)s - %(message)s
log_level = DEBUG
```

This configuration ensures:
- Test discovery in the `tests/` directory
- Proper Python path resolution for imports
- Detailed logging for debugging test failures

Sources: [pytest.ini:1-5]()

### Continuous Integration Pipeline

```mermaid
graph LR
    subgraph "CircleCI Pipeline"
        CHECKOUT["checkout"]
        PIP_UPGRADE["pip install --upgrade pip"]
        DEPS["pip install -r requirements.txt"]
        PYTEST["python -m pytest --disable-warnings"]
        RESULTS["store_test_results"]
    end
    
    subgraph "Environment Setup"
        PYTHON37["Python 3.7 Docker Image"]
        OMP_THREADS["OMP_NUM_THREADS=1"]
        MEDIUM_RESOURCE["Medium Resource Class"]
    end
    
    CHECKOUT --> PIP_UPGRADE
    PIP_UPGRADE --> DEPS
    DEPS --> PYTEST
    PYTEST --> RESULTS
    
    PYTHON37 --> CHECKOUT
    OMP_THREADS --> CHECKOUT
    MEDIUM_RESOURCE --> CHECKOUT
```

The CI pipeline automatically runs the full test suite on every code change, ensuring continuous validation of system functionality.

Sources: [.circleci/config.yml:1-19]()

## Model Compatibility Testing

The testing framework includes comprehensive cross-model validation to ensure AutoPrompt works correctly with different transformer architectures:

### Supported Model Architectures

| Model Family | Test Coverage | Key Validation Points |
|--------------|---------------|----------------------|
| BERT | `test_bert()`, `TestGetEmbeddings` | Token type IDs, special tokens, embedding access |
| RoBERTa | `test_roberta()`, `TestGetEmbeddings` | No token type IDs, different tokenization |

### Model Loading Test Pattern

The `_load()` function provides a consistent pattern for loading models in tests:

```python
def _load(model_name):
    config = AutoConfig.from_pretrained('bert-base-cased') 
    model = AutoModelWithLMHead.from_pretrained('bert-base-cased')
    tokenizer = AutoTokenizer.from_pretrained('bert-base-cased')
    return config, model, tokenizer
```

This pattern ensures consistent model initialization across different test scenarios.

Sources: [tests/test_create_trigger.py:9-14](), [tests/test_utils.py:74-112]()

## Running Tests

### Local Test Execution

Execute the complete test suite using pytest:

```bash
python -m pytest --disable-warnings
```

### Individual Test Execution

Run specific test files or methods:

```bash
python -m pytest tests/test_utils.py::TestTriggerTemplatizer::test_bert
python -m pytest tests/test_create_trigger.py::TestGradientStorage
```

The testing framework provides comprehensive coverage of AutoPrompt's core functionality, ensuring reliable operation across different model architectures and use cases.

Sources: [.circleci/config.yml:15](), [pytest.ini:2]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)

</details>



This document covers the various configuration files that support the AutoPrompt development environment, including version control settings and continuous integration pipeline configuration. These files establish the foundation for consistent development practices and automated testing workflows.

For information about Docker containerization and development containers, see [Docker and Development Containers](#7.2). For details about the testing framework itself, see [Testing Framework](#7.3).

## Overview

The AutoPrompt repository includes several key configuration files that manage development workflow, version control exclusions, and continuous integration processes. These configuration files ensure consistent behavior across different development environments and automate quality assurance processes.

## CircleCI Continuous Integration

The CircleCI configuration defines an automated testing pipeline that runs on every code commit and pull request.

### Pipeline Configuration

```mermaid
graph TD
    COMMIT["Code Commit/PR"]
    TRIGGER["CircleCI Trigger"]
    CHECKOUT["Checkout Code"]
    SETUP_PIP["pip install --upgrade pip"]
    INSTALL_DEPS["pip install -r requirements.txt"]
    RUN_TESTS["python -m pytest --disable-warnings"]
    STORE_RESULTS["Store Test Results"]
    
    COMMIT --> TRIGGER
    TRIGGER --> CHECKOUT
    CHECKOUT --> SETUP_PIP
    SETUP_PIP --> INSTALL_DEPS
    INSTALL_DEPS --> RUN_TESTS
    RUN_TESTS --> STORE_RESULTS
```

The CircleCI pipeline is configured in [.circleci/config.yml:1-19]() with the following key settings:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| CircleCI Version | `2` | Uses CircleCI 2.0 pipeline syntax |
| Docker Image | `circleci/python:3.7` | Python 3.7 runtime environment |
| Working Directory | `~/autoprompt` | Project root directory |
| Resource Class | `medium` | Computational resources allocation |
| Environment Variable | `OMP_NUM_THREADS: 1` | OpenMP thread limiting for reproducible tests |

### Build Steps

The CI pipeline executes the following sequence defined in [.circleci/config.yml:12-17]():

1. **Repository Checkout**: Downloads the latest code from the repository
2. **Pip Upgrade**: Updates pip to the latest version using `pip install --upgrade pip`
3. **Dependency Installation**: Installs project dependencies from `requirements.txt`
4. **Test Execution**: Runs the complete test suite using `python -m pytest --disable-warnings`
5. **Result Storage**: Archives test results for reporting and analysis

Sources: [.circleci/config.yml:1-19]()

## Git Version Control Configuration

The `.gitignore` file defines patterns for files and directories that should be excluded from version control tracking.

### Exclusion Categories

```mermaid
graph TD
    GITIGNORE[".gitignore File"]
    
    subgraph "Python Artifacts"
        PYCACHE["__pycache__/"]
        PYCOMPILED["*.py[cod]"]
        CEXT["*.so"]
    end
    
    subgraph "Distribution Files"
        BUILD_DIRS["build/, dist/, eggs/"]
        EGG_INFO["*.egg-info/"]
        WHEELS["*.egg"]
    end
    
    subgraph "Development Tools"
        COVERAGE[".coverage, htmlcov/"]
        PYTEST[".cache, .tox"]
        NOTEBOOKS[".ipynb_checkpoints"]
    end
    
    subgraph "IDE & System"
        VSCODE[".vscode/"]
        DSSTORE[".DS_Store"]
        LOGS["*.log"]
    end
    
    subgraph "Project Specific"
        OUTPUT["out/"]
        DATA_COMMENT["#data/ (commented)"]
    end
    
    GITIGNORE --> PYCACHE
    GITIGNORE --> PYCOMPILED
    GITIGNORE --> CEXT
    GITIGNORE --> BUILD_DIRS
    GITIGNORE --> EGG_INFO
    GITIGNORE --> WHEELS
    GITIGNORE --> COVERAGE
    GITIGNORE --> PYTEST
    GITIGNORE --> NOTEBOOKS
    GITIGNORE --> VSCODE
    GITIGNORE --> DSSTORE
    GITIGNORE --> LOGS
    GITIGNORE --> OUTPUT
    GITIGNORE --> DATA_COMMENT
```

The `.gitignore` configuration includes several categories of exclusions:

**Python Runtime Artifacts** [.gitignore:1-6]():
- `__pycache__/` directories containing bytecode cache
- `*.py[cod]` compiled Python files
- `*.so` compiled extension modules

**Build and Distribution Files** [.gitignore:8-24]():
- Package building directories (`build/`, `dist/`, `eggs/`)
- Installation artifacts (`*.egg-info/`, `*.egg`)
- Virtual environment directories (`env/`)

**Testing and Coverage** [.gitignore:36-44]():
- Test coverage reports (`htmlcov/`, `.coverage`)
- Testing framework cache (`.tox/`, `.cache`)
- Test result files (`nosetests.xml`, `coverage.xml`)

**Development Environment** [.gitignore:59-66]():
- IDE configuration (`.vscode/`)
- System files (`.DS_Store`)
- Output directories (`out/`)

Sources: [.gitignore:1-67]()

## Development Workflow Integration

The configuration files work together to support the development workflow and maintain code quality standards.

### Configuration Dependencies

```mermaid
graph TD
    subgraph "Developer Actions"
        CODE_CHANGE["Code Changes"]
        GIT_COMMIT["git commit"]
        GIT_PUSH["git push"]
    end
    
    subgraph "Configuration Files"
        GITIGNORE[".gitignore"]
        CIRCLECI_CONFIG[".circleci/config.yml"]
        REQUIREMENTS["requirements.txt"]
    end
    
    subgraph "Automated Processes"
        FILTER_FILES["Filter Tracked Files"]
        TRIGGER_CI["Trigger CI Pipeline"]
        RUN_TESTS["pytest Execution"]
        INSTALL_DEPS["pip install"]
    end
    
    subgraph "Quality Assurance"
        TEST_RESULTS["Test Results"]
        BUILD_STATUS["Build Status"]
        CODE_COVERAGE["Coverage Report"]
    end
    
    CODE_CHANGE --> GIT_COMMIT
    GIT_COMMIT --> FILTER_FILES
    FILTER_FILES --> GITIGNORE
    
    GIT_PUSH --> TRIGGER_CI
    TRIGGER_CI --> CIRCLECI_CONFIG
    CIRCLECI_CONFIG --> INSTALL_DEPS
    INSTALL_DEPS --> REQUIREMENTS
    CIRCLECI_CONFIG --> RUN_TESTS
    
    RUN_TESTS --> TEST_RESULTS
    RUN_TESTS --> BUILD_STATUS
    RUN_TESTS --> CODE_COVERAGE
```

The configuration files enable several key development processes:

**Version Control Filtering**: The `.gitignore` file ensures that only source code and essential configuration files are tracked, excluding temporary files, build artifacts, and IDE-specific settings.

**Continuous Integration**: The CircleCI configuration automatically validates code changes by running the full test suite in a clean environment, ensuring that new commits don't break existing functionality.

**Environment Consistency**: The CI configuration specifies exact dependency versions and Python runtime, providing reproducible test environments that match the intended deployment conditions.

Sources: [.circleci/config.yml:1-19](), [.gitignore:1-67]()

## Configuration File Relationships

The configuration files interact with other parts of the AutoPrompt infrastructure to provide comprehensive development support.

### Infrastructure Dependencies

| Configuration File | Dependencies | Purpose |
|-------------------|--------------|---------|
| `.circleci/config.yml` | `requirements.txt`, test files in `tests/` | Automated testing and validation |
| `.gitignore` | Python runtime, development tools | Version control hygiene |

The CircleCI configuration references the project's `requirements.txt` file for dependency installation and executes tests from the `tests/` directory. The `.gitignore` patterns are designed to work with standard Python development tools and the specific output patterns of AutoPrompt components.

**Integration Points**:
- CI pipeline installs dependencies required by AutoPrompt core modules
- Test execution validates functionality of `autoprompt.create_trigger`, `autoprompt.utils`, and other core components
- Version control exclusions prevent accidental commit of model checkpoints and generated output files

Sources: [.circleci/config.yml:14-15](), [.gitignore:65-66]()