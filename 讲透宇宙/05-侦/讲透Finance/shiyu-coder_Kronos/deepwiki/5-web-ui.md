<!-- source: DeepWiki mcp.deepwiki.com · repo shiyu-coder/Kronos · page 5 Web UI · fetched 2026-11-12 -->

# Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [webui/README.md](webui/README.md)
- [webui/app.py](webui/app.py)
- [webui/prediction_results/prediction_20250826_163800.json](webui/prediction_results/prediction_20250826_163800.json)
- [webui/prediction_results/prediction_20250826_164030.json](webui/prediction_results/prediction_20250826_164030.json)
- [webui/prediction_results/prediction_20250826_164422.json](webui/prediction_results/prediction_20250826_164422.json)
- [webui/requirements.txt](webui/requirements.txt)
- [webui/start.sh](webui/start.sh)
- [webui/templates/index.html](webui/templates/index.html)

</details>



The Web UI provides an interactive, browser-based interface for running predictions with Kronos models. Built on Flask and Plotly.js, it enables users to load financial data, configure model parameters, execute predictions, and visualize results through interactive candlestick charts—all without writing code.

For information about the underlying prediction interface and model architecture, see [KronosPredictor](#3.3) and [Kronos Model](#3.2). For programmatic batch prediction workflows, see [Batch Prediction Tutorial](#6.1).

## Architecture Overview

The Web UI is a Flask-based web application that serves as a graphical frontend to the `KronosPredictor` API. It consists of a backend server (`app.py`) that handles model management, data loading, and prediction orchestration, along with a frontend that provides user interaction and visualization capabilities.

```mermaid
graph TB
    subgraph "Frontend (Browser)"
        HTML["index.html<br/>User Interface"]
        Plotly["Plotly.js<br/>Chart Rendering"]
    end
    
    subgraph "Backend (Flask Server)"
        App["app.py<br/>Flask Application<br/>Port 7070"]
        
        subgraph "API Routes"
            Index["GET /<br/>index()"]
            DataFiles["GET /api/data-files<br/>get_data_files()"]
            LoadData["POST /api/load-data<br/>load_data()"]
            LoadModel["POST /api/load-model<br/>load_model()"]
            Predict["POST /api/predict<br/>predict()"]
            ModelStatus["GET /api/model-status<br/>get_model_status()"]
            AvailModels["GET /api/available-models<br/>get_available_models()"]
        end
        
        subgraph "Processing Functions"
            LoadDataFile["load_data_file()<br/>CSV/Feather parsing"]
            CreateChart["create_prediction_chart()<br/>Plotly Figure generation"]
            SaveResults["save_prediction_results()<br/>JSON persistence"]
        end
        
        subgraph "Global State"
            GlobalTokenizer["tokenizer: KronosTokenizer"]
            GlobalModel["model: Kronos"]
            GlobalPredictor["predictor: KronosPredictor"]
        end
    end
    
    subgraph "Core Kronos Components"
        KronosTokenizer["KronosTokenizer<br/>from model.py"]
        KronosModel["Kronos<br/>from model.py"]
        KronosPred["KronosPredictor<br/>from model.py"]
    end
    
    subgraph "Data Layer"
        DataDir["data/<br/>CSV/Feather files"]
        ResultsDir["prediction_results/<br/>JSON output files"]
    end
    
    HTML --> Index
    HTML --> DataFiles
    HTML --> LoadData
    HTML --> LoadModel
    HTML --> Predict
    HTML --> ModelStatus
    
    LoadData --> LoadDataFile
    Predict --> CreateChart
    Predict --> SaveResults
    
    LoadModel --> KronosTokenizer
    LoadModel --> KronosModel
    LoadModel --> KronosPred
    
    KronosTokenizer --> GlobalTokenizer
    KronosModel --> GlobalModel
    KronosPred --> GlobalPredictor
    
    Predict --> GlobalPredictor
    
    LoadDataFile --> DataDir
    SaveResults --> ResultsDir
    CreateChart --> Plotly
```

**Sources**: [webui/app.py:1-709]()

## Child Pages
- [Web UI Overview](#5.1) — Introduce the web UI capabilities: model loading, data visualization, and prediction charts
- [Running the Web UI](#5.2) — Instructions for starting the Flask server and accessing the interface
- [API Endpoints](#5.3) — Document Flask API endpoints for data loading, model management, and prediction
- [Prediction Results Format](#5.4) — Explain prediction output structure, continuity analysis, and JSON format

## Starting the Web Server

The Web UI can be launched using three methods, all of which start the Flask server on port 7070.

### Method 1: Using run.py

The `run.py` script provides a convenient launcher.

### Method 2: Using start.sh

For Unix-based systems, a shell script is provided [webui/start.sh:1-41](). It checks for dependencies and installs them from `requirements.txt` if missing [webui/start.sh:21-32]().

### Method 3: Direct Flask Execution

The Flask application can be run directly [webui/app.py:700-708](). The server starts on `0.0.0.0:7070` with debug mode enabled. The application automatically adds the project root to `sys.path` to enable importing the `model` module [webui/app.py:14-15]().

For details, see [Running the Web UI](#5.2).

**Sources**: [webui/README.md:16-36](), [webui/app.py:700-708](), [webui/start.sh:1-41]()

## API Endpoints

The Web UI exposes a RESTful API with seven endpoints for managing models, data, and predictions. These endpoints are defined in `webui/app.py`.

| Endpoint | Method | Function | Purpose |
|----------|--------|----------|---------|
| `/` | GET | `index()` | Serve main HTML interface |
| `/api/data-files` | GET | `get_data_files()` | List available data files |
| `/api/load-data` | POST | `load_data()` | Load and validate data file |
| `/api/load-model` | POST | `load_model()` | Initialize Kronos model |
| `/api/predict` | POST | `predict()` | Execute prediction |
| `/api/model-status` | GET | `get_model_status()` | Check model availability |
| `/api/available-models` | GET | `get_available_models()` | List supported models |

For details, see [API Endpoints](#5.3).

**Sources**: [webui/app.py:330-671]()

## Data Flow Through Prediction

The prediction process follows a specific data flow from user input to chart visualization. The `predictor.predict()` call [webui/app.py:479-487]() is the central processing step, taking parameters like `temperature`, `top_p`, and `sample_count`.

```mermaid
graph LR
    subgraph "Input"
        FileSelect["User selects<br/>data file"]
        ParamSet["User sets<br/>lookback: 400<br/>pred_len: 120<br/>T, top_p, sample_count"]
        TimeWindow["User selects<br/>start_date (optional)"]
    end
    
    subgraph "Data Loading"
        LoadFile["load_data_file()<br/>Parse CSV/Feather"]
        ValidateCols["Validate columns<br/>open, high, low, close"]
        NormalizeTS["Normalize timestamps<br/>timestamps column"]
        DropNA["df.dropna()<br/>Clean data"]
    end
    
    subgraph "Window Extraction"
        ApplyMask["Apply time mask<br/>df[timestamps >= start_dt]"]
        ExtractX["Extract x_df<br/>first 400 rows<br/>OHLCV columns"]
        ExtractY["Extract y_timestamp<br/>rows 400-520"]
    end
    
    subgraph "Prediction"
        PredCall["predictor.predict(<br/>df=x_df,<br/>x_timestamp=x_timestamp,<br/>y_timestamp=y_timestamp,<br/>pred_len=120,<br/>T=T, top_p=top_p,<br/>sample_count=sample_count)"]
        PredDF["pred_df: DataFrame<br/>120 rows x OHLCV"]
    end
    
    subgraph "Comparison Data"
        ExtractActual["Extract actual_df<br/>rows 400-520 from<br/>original data"]
        FormatActual["Format as JSON<br/>actual_data list"]
    end
    
    subgraph "Visualization"
        CreateChart["create_prediction_chart()<br/>Build Plotly figure"]
        AddHistCandles["Add historical<br/>candlesticks<br/>400 points"]
        AddPredCandles["Add prediction<br/>candlesticks<br/>120 points"]
        AddActualCandles["Add actual<br/>candlesticks<br/>120 points"]
        SerializeChart["Serialize to JSON<br/>PlotlyJSONEncoder"]
    end
    
    subgraph "Persistence"
        SaveRes["save_prediction_results()<br/>prediction_results/ dir"]
        JSONFile["timestamp.json<br/>Complete results<br/>+ metadata"]
    end
    
    FileSelect --> LoadFile
    ParamSet --> PredCall
    TimeWindow --> ApplyMask
    
    LoadFile --> ValidateCols
    ValidateCols --> NormalizeTS
    NormalizeTS --> DropNA
    
    DropNA --> ApplyMask
    ApplyMask --> ExtractX
    ApplyMask --> ExtractY
    ApplyMask --> ExtractActual
    
    ExtractX --> PredCall
    ExtractY --> PredCall
    PredCall --> PredDF
    
    ExtractActual --> FormatActual
    
    PredDF --> CreateChart
    DropNA --> CreateChart
    FormatActual --> CreateChart
    
    CreateChart --> AddHistCandles
    AddHistCandles --> AddPredCandles
    AddPredCandles --> AddActualCandles
    AddActualCandles --> SerializeChart
    
    PredDF --> SaveRes
    FormatActual --> SaveRes
    SaveRes --> JSONFile
```

**Sources**: [webui/app.py:404-624](), [webui/app.py:78-123](), [webui/app.py:209-328]()

## Model Management

The Web UI maintains model state through global variables initialized at the module level [webui/app.py:27-30](). Three pre-defined configurations are available in `AVAILABLE_MODELS` [webui/app.py:33-58](), ranging from `kronos-mini` (4.1M params) to `kronos-base` (102.3M params).

### Model Loading Sequence

The loading sequence utilizes the `from_pretrained` methods of `KronosTokenizer` and `Kronos` [webui/app.py:645-646]().

```mermaid
sequenceDiagram
    participant User
    participant LoadModel as "/api/load-model<br/>load_model()"
    participant HF as "Hugging Face Hub"
    participant Global as "Global Variables"
    participant Predictor as "KronosPredictor"
    
    User->>LoadModel: POST {model_key, device}
    LoadModel->>LoadModel: Lookup model_key<br/>in AVAILABLE_MODELS
    
    LoadModel->>HF: KronosTokenizer.from_pretrained(<br/>tokenizer_id)
    HF-->>LoadModel: tokenizer instance
    
    LoadModel->>HF: Kronos.from_pretrained(<br/>model_id)
    HF-->>LoadModel: model instance
    
    LoadModel->>Predictor: KronosPredictor(<br/>model, tokenizer,<br/>device, max_context)
    Predictor-->>LoadModel: predictor instance
    
    LoadModel->>Global: Set global tokenizer
    LoadModel->>Global: Set global model
    LoadModel->>Global: Set global predictor
    
    LoadModel-->>User: {success, model_info}
```

**Sources**: [webui/app.py:17-30](), [webui/app.py:626-663](), [webui/app.py:33-58]()

## Prediction Results and Visualization

Predictions generated via the UI are visualized using Plotly [webui/app.py:209-328]() and persisted to JSON files in the `prediction_results/` directory [webui/app.py:125-135](). These files contain detailed metadata, input summaries, and continuity analysis comparing predicted points to actual data [webui/prediction_results/prediction_20250826_163800.json:1-171]().

For details, see [Prediction Results Format](#5.4).

**Sources**: [webui/app.py:125-207](), [webui/prediction_results/prediction_20250826_163800.json:1-171]()

---

