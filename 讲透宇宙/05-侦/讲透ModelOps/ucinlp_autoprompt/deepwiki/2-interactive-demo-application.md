<!-- source: DeepWiki mcp.deepwiki.com · repo ucinlp/autoprompt · page 2 Interactive Demo Application · fetched 2026-11-28 -->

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

