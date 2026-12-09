<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/Amphion · page 10 Visualization · fetched 2026-12-09 -->

# Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [egs/visualization/README.md](egs/visualization/README.md)
- [egs/visualization/SingVisio/README.md](egs/visualization/SingVisio/README.md)
- [imgs/visualization/SingVisio_system.jpg](imgs/visualization/SingVisio_system.jpg)
- [preprocessors/Emilia/main_multi.py](preprocessors/Emilia/main_multi.py)
- [visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf](visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf)
- [visualization/SingVisio/webpage/README.md](visualization/SingVisio/webpage/README.md)

</details>



## Purpose and Scope

This document describes Amphion's visualization capabilities, focusing on the **SingVisio** visual analytics system for interactive analysis of diffusion-based singing voice conversion models. SingVisio provides a web-based interface for examining the step-wise generation process, comparing results across different conditions, and evaluating model performance through multiple metrics.

For information about the underlying singing voice conversion models being visualized, see [Singing Voice Conversion (SVC)](#5). For evaluation metrics used in visualization, see [Evaluation and Metrics](#9).

Sources: [egs/visualization/SingVisio/README.md:1-13](), [egs/visualization/README.md:1-19]()

---

## System Overview

SingVisio is designed as an educational and research tool to help users understand the inner workings of diffusion-based generative models, particularly for singing voice conversion. The system visualizes the denoising generation process at each diffusion step, allowing users to observe how the model progressively refines audio from noise to the final output.

### Supported Models

Currently, Amphion provides visualization support for:

| Model | Type | Status | Recipe Path |
|-------|------|--------|-------------|
| **MultipleContentsSVC** | Diffusion-based SVC | Production | `egs/svc/MultipleContentsSVC/` |
| **FastSpeech2** | Transformer-based TTS | In Development | `egs/tts/FastSpeech2/` |
| **VITS** | Flow-based TTS | In Development | `egs/tts/VITS/` |

The primary implementation focuses on **MultipleContentsSVC**, a diffusion-based singing voice conversion model that serves as the back-end generation model for SingVisio.

### Core Capabilities

SingVisio supports five analysis tasks:

- **T1**: Step-wise Diffusion Generation Comparison - Investigate evolution and quality of converted results at each diffusion step
- **T2**: Step-wise Metric Comparison - Examine metric changes throughout diffusion steps
- **T3**: Pair-wise SVC Comparison with Different Target Singers
- **T4**: Pair-wise SVC Comparison with Different Source Singers
- **T5**: Pair-wise SVC Comparison with Different Songs

Sources: [egs/visualization/SingVisio/README.md:39-49](), [egs/visualization/README.md:7-18]()

---

## System Architecture

SingVisio comprises two main components: a web-based front-end user interface and a back-end generation model.

### High-Level Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend Layer (D3.js)"]
        IndexHTML["index.html<br/>Entry point"]
        ConfigJSON["config/default.json<br/>Configuration"]
        Resources["resources/<br/>JavaScript + CSS"]
        
        InitJS["init.js<br/>Load config, initialize"]
        FunctionJS["function.js<br/>Visualization functions"]
        EventJS["event.js<br/>Event bindings"]
        
        Resources --> InitJS
        Resources --> FunctionJS
        Resources --> EventJS
    end
    
    subgraph Views["View Components"]
        ControlPanel["Control Panel (A)<br/>Mode selection, data choice"]
        StepView["Step View (B)<br/>Diffusion process overview"]
        ComparisonView["Comparison View (C)<br/>Condition comparison"]
        ProjectionView["Projection View (D)<br/>Trajectory visualization"]
        MetricView["Metric View (E)<br/>Objective metrics"]
    end
    
    subgraph Backend["Backend Layer (Python)"]
        FlaskServer["server.py<br/>Flask application<br/>Gunicorn WSGI"]
        DataProc["Data Processing<br/>numpy, scikit-learn"]
    end
    
    subgraph Data["Data Storage"]
        ProcessedData["Processed Data<br/>60-70 GB<br/>Audio, spectrograms, metrics"]
        ReferenceAudio["Reference Audio<br/>WAV files"]
        MetricData["Metric Curves<br/>JSON files"]
    end
    
    subgraph Model["Generation Model"]
        MultipleContentsSVC["MultipleContentsSVC<br/>Diffusion-based SVC<br/>egs/svc/MultipleContentsSVC/"]
    end
    
    ConfigJSON --> InitJS
    IndexHTML --> InitJS
    InitJS --> ControlPanel
    InitJS --> StepView
    InitJS --> ComparisonView
    InitJS --> ProjectionView
    InitJS --> MetricView
    
    FunctionJS --> Views
    EventJS --> Views
    
    Views -->|HTTP Requests| FlaskServer
    FlaskServer --> DataProc
    DataProc --> ProcessedData
    DataProc --> ReferenceAudio
    DataProc --> MetricData
    
    MultipleContentsSVC -->|Generates| ProcessedData
    
    ProcessedData -->|Serves| FlaskServer
```

Sources: [egs/visualization/SingVisio/README.md:15-18](), [visualization/SingVisio/webpage/README.md:13-21]()

### Technology Stack

The frontend is built using modern web technologies:

- **D3.js**: JavaScript library for dynamic, interactive data visualizations
- **Tailwind CSS**: Utility-first CSS framework for styling
- **Flowbite**: Component library built on Tailwind CSS
- **Driver.js**: Library for creating guided tours and tooltips

The backend uses Python with:

- **Flask**: Lightweight web framework
- **Gunicorn**: WSGI HTTP server for production deployment
- **NumPy**: Numerical computing for data processing
- **scikit-learn**: Machine learning utilities for projection and analysis

Sources: [visualization/SingVisio/webpage/README.md:5-10](), [visualization/SingVisio/webpage/README.md:114-117]()

---

## Frontend Architecture

### File Structure and Components

```mermaid
graph TD
    subgraph WebRoot["visualization/SingVisio/webpage/"]
        Index["index.html<br/>Entry point<br/>baseLink configuration"]
        
        subgraph ConfigDir["config/"]
            DefaultJSON["default.json<br/>Data paths, modes<br/>Metric configuration"]
        end
        
        subgraph ImgDir["img/"]
            ImageFiles["Image assets"]
        end
        
        subgraph ResourcesDir["resources/"]
            InitScript["init.js<br/>Load configuration<br/>Initialize variables"]
            FunctionScript["function.js<br/>Visualization functions<br/>D3.js rendering"]
            EventScript["event.js<br/>Mouse/keyboard bindings<br/>Interaction handlers"]
            StyleCSS["CSS styles<br/>Tailwind + custom"]
        end
        
        Dockerfile["Dockerfile<br/>Container deployment"]
    end
    
    Index -->|Loads| DefaultJSON
    Index -->|References| ImgDir
    Index -->|Includes| ResourcesDir
    
    InitScript -->|"Reads config"| DefaultJSON
    InitScript -->|"Calls"| FunctionScript
    EventScript -->|"Binds to"| FunctionScript
```

The webpage is structured as a static site with no build process required. The `index.html` file serves as the entry point and configures the `baseLink` variable to specify the data source location (either a remote server or local `data/` folder).

Sources: [visualization/SingVisio/webpage/README.md:13-21](), [visualization/SingVisio/webpage/README.md:98-108]()

### View Components and User Interface

SingVisio's user interface is organized into five coordinated views:

```mermaid
graph LR
    subgraph UserInterface["SingVisio User Interface"]
        A["(A) Control Panel<br/>- Display mode toggle<br/>- Dataset selection<br/>- Source/target/song choice<br/>- Step slider"]
        
        B["(B) Step View<br/>- Overview of diffusion steps<br/>- Step-wise spectrograms<br/>- Audio playback controls<br/>- Progress visualization"]
        
        C["(C) Comparison View<br/>- Side-by-side comparison<br/>- Different conditions<br/>- Spectrogram overlays<br/>- Audio player sync"]
        
        D["(D) Projection View<br/>- Trajectory visualization<br/>- With/without conditions<br/>- Dimensionality reduction<br/>- Step-wise positions"]
        
        E["(E) Metric View<br/>- Objective metrics display<br/>- Metric curves across steps<br/>- Interactive examination<br/>- Best step highlighting"]
    end
    
    A -->|"Controls display in"| B
    A -->|"Controls display in"| C
    A -->|"Controls display in"| D
    A -->|"Controls display in"| E
    
    B -.->|"Linked selection"| C
    B -.->|"Linked selection"| D
    B -.->|"Linked selection"| E
```

**View Descriptions:**

- **Control Panel (A)**: Enables users to adjust display mode (basic/advanced) and select data for visual analysis including dataset, source singer, target singer, and song choices [egs/visualization/SingVisio/README.md:54]()

- **Step View (B)**: Offers an overview of the diffusion generation process, showing how the model progressively refines audio at each denoising step [egs/visualization/SingVisio/README.md:55]()

- **Comparison View (C)**: Facilitates easy comparison of conversion results under different conditions (different target singers, source singers, or songs) [egs/visualization/SingVisio/README.md:56]()

- **Projection View (D)**: Assists in observing the diffusion steps' trajectory with or without conditions, using dimensionality reduction to visualize the high-dimensional latent space [egs/visualization/SingVisio/README.md:57]()

- **Metric View (E)**: Displays objective metrics evaluated on the diffusion-based SVC model, allowing interactive examination of metric trends across diffusion steps [egs/visualization/SingVisio/README.md:58]()

Sources: [egs/visualization/SingVisio/README.md:52-58]()

---

## Configuration System

SingVisio uses a JSON-based configuration system to specify data paths, modes, and visualization settings.

### Configuration File Structure

The primary configuration file is located at `visualization/SingVisio/webpage/config/default.json`. This file defines:

**Main Configuration Sections:**

| Section | Purpose | Required |
|---------|---------|----------|
| `pathData` | Maps modes to datasets and data paths | Yes |
| `mapToName` | Singer ID to display name mapping | Yes |
| `mapToSong` | Song ID to display name mapping | Yes |
| `mapToSpace` | Space/projection ID mapping | Optional |
| `picTypes` | Supported picture types for visualization | Yes |
| `evaluation_data` | Metric data for each combination | Yes |
| `colorList` | Color palette for visualizations | Yes |
| `histogramData` | Summary metric data for overview | Yes |

### Path Data Configuration

The `pathData` section supports multiple modes, each with its own configuration:

```json
{
    "pathData": {
        "<mode_name>": {
            "users": ["basic", "advanced"],
            "multi": ["<id>"],
            "curve": true,
            "referenceMap": {
                "<sourcesinger_id>": [
                    "<path_to_wav>"
                ]
            },
            "data": [
                {
                    "dataset": "<dataset_name>",
                    "basePath": "<path_to_processed_data>",
                    "pathMap": {
                        "<sourcesinger_id>": {
                            "songs": ["<song_id>"],
                            "targets": ["<target_id>"]
                        }
                    }
                }
            ]
        }
    }
}
```

**Key Configuration Parameters:**

- `users`: Array specifying supported user modes (`"basic"` or `"advanced"`)
- `multi`: Enables multiple choices for configured checkbox (song_id, sourcesinger_id, or target_id)
- `curve`: Boolean flag indicating whether metric curves should be displayed
- `referenceMap`: Maps source singer IDs to reference audio file paths
- `data`: Array of dataset configurations, each containing:
  - `dataset`: Dataset name identifier
  - `basePath`: Root path to processed data
  - `pathMap`: Nested mapping of source singers to their songs and target singers

Sources: [visualization/SingVisio/webpage/README.md:29-96]()

### Data Source Configuration

The system supports both remote and local data sources. The data source is configured in `index.html` at line 15:

```html
<script>
    const baseLink = ''; // Empty string for local, or URL for remote
</script>
```

- **Local Data**: Set `baseLink` to empty string (`''`), system reads from `data/` folder
- **Remote Data**: Set `baseLink` to server URL (without trailing slash)

The total size of pre-processed data is approximately 60-70 GB, including audio files, spectrograms, metrics, and projection data.

Sources: [visualization/SingVisio/webpage/README.md:98-108]()

---

## Backend Server Architecture

### Flask Application Structure

```mermaid
graph TB
    subgraph ServerProcess["server.py Flask Application"]
        GunicornWSGI["Gunicorn WSGI Server<br/>8 workers<br/>Port 8080"]
        FlaskApp["Flask App Instance"]
        
        subgraph Routes["HTTP Routes"]
            StaticRoute["/static/*<br/>Serve static files"]
            DataRoute["/data/*<br/>Serve processed data"]
            APIRoute["/api/*<br/>Data processing endpoints"]
        end
        
        subgraph Processing["Data Processing"]
            NumpyProc["NumPy Operations<br/>Array manipulation"]
            SKLearn["scikit-learn<br/>Projection/clustering"]
            FileIO["File I/O<br/>JSON, WAV, NPY"]
        end
    end
    
    subgraph DataStore["Data Storage"]
        ProcessedDir["processed_data/<br/>- Spectrograms<br/>- Metrics<br/>- Audio files"]
        ConfigData["config/<br/>Configuration JSON"]
    end
    
    subgraph Client["Web Browser"]
        D3Viz["D3.js Visualizations"]
        AudioPlayer["HTML5 Audio Players"]
    end
    
    GunicornWSGI --> FlaskApp
    FlaskApp --> Routes
    Routes --> Processing
    Processing --> DataStore
    
    Client -->|"HTTP GET/POST"| GunicornWSGI
    DataStore -->|"Serves files"| Routes
    Routes -->|"JSON/Audio"| Client
```

The backend server is a Python Flask application deployed using Gunicorn, a production-grade WSGI HTTP server. The server handles:

1. **Static file serving**: HTML, CSS, JavaScript, and image assets
2. **Data file serving**: Processed audio, spectrograms, and metric files
3. **API endpoints**: Data processing and transformation requests
4. **CORS support**: Enabled via `flask_cors` for cross-origin requests

### Server Startup

To start the server, run the following commands from the `visualization/SingVisio/webpage/` directory:

```bash
# Install dependencies
pip install numpy scikit-learn flask flask_cors gunicorn

# Start server with 8 workers on port 8080
gunicorn -w 8 -b 0.0.0.0:8080 server:app
```

The server will be accessible at `http://localhost:8080/`.

Sources: [visualization/SingVisio/webpage/README.md:114-124]()

---

## Data Pipeline and Processing

### Data Generation Workflow

```mermaid
graph TD
    subgraph ModelGeneration["MultipleContentsSVC Model"]
        SVCModel["Diffusion-based SVC Model<br/>egs/svc/MultipleContentsSVC/"]
        DiffusionSteps["Diffusion Steps<br/>0 to 1000 steps<br/>Progressive denoising"]
    end
    
    subgraph FeatureExtraction["Feature Extraction at Each Step"]
        Spectrogram["Mel Spectrogram<br/>Time-frequency representation"]
        Metrics["Objective Metrics<br/>- MCD, PESQ<br/>- F0 metrics<br/>- Speaker similarity"]
        Embeddings["Latent Embeddings<br/>High-dimensional features<br/>For projection"]
    end
    
    subgraph DataPreprocessing["Data Preprocessing"]
        AudioExport["Export Audio Files<br/>WAV format<br/>Per-step outputs"]
        MetricCompute["Compute Metrics<br/>Curve generation<br/>Best step detection"]
        Projection["Dimensionality Reduction<br/>scikit-learn<br/>2D visualization"]
    end
    
    subgraph DataStorage["Processed Data Storage"]
        AudioFiles["Audio Files<br/>data/<mode>/<dataset>/<combination>/audio/"]
        SpectrogramFiles["Spectrogram Images<br/>PNG format"]
        MetricJSON["Metric Data<br/>JSON format<br/>Per-step values"]
        ProjectionData["Projection Coordinates<br/>2D/3D positions"]
    end
    
    SVCModel --> DiffusionSteps
    DiffusionSteps --> Spectrogram
    DiffusionSteps --> Metrics
    DiffusionSteps --> Embeddings
    
    Spectrogram --> AudioExport
    Spectrogram --> SpectrogramFiles
    Metrics --> MetricCompute
    Embeddings --> Projection
    
    AudioExport --> AudioFiles
    MetricCompute --> MetricJSON
    Projection --> ProjectionData
    
    AudioFiles -->|"Serves to"| WebInterface["Web Interface"]
    SpectrogramFiles -->|"Serves to"| WebInterface
    MetricJSON -->|"Serves to"| WebInterface
    ProjectionData -->|"Serves to"| WebInterface
```

### Data Organization

The processed data is organized hierarchically:

```
data/
├── <mode_name>/
│   ├── <dataset_name>/
│   │   ├── <sourcesinger_id>_<song_id>_<target_id>/
│   │   │   ├── audio/
│   │   │   │   ├── step_0000.wav
│   │   │   │   ├── step_0010.wav
│   │   │   │   └── ...
│   │   │   ├── spectrograms/
│   │   │   │   ├── step_0000.png
│   │   │   │   └── ...
│   │   │   ├── metrics.json
│   │   │   └── projection.json
```

This structure allows the frontend to efficiently load and display data based on user selections in the Control Panel.

Sources: [visualization/SingVisio/webpage/README.md:27-59](), [egs/visualization/SingVisio/README.md:28]()

---

## Development Workflow

SingVisio follows a systematic seven-step development workflow for building visualization systems:

### Seven-Step Process

```mermaid
graph TD
    Step1["Step 1: Identify Model<br/>Select model for visualization<br/>(e.g., MultipleContentsSVC)"]
    Step2["Step 2: Task Analysis<br/>Discuss with experts/users<br/>Define visualization goals<br/>Determine what to show"]
    Step3["Step 3: Data & Feature Generation<br/>Produce visualization data<br/>Extract features from model<br/>Real-time or pre-computed"]
    Step4["Step 4: Design User Interface<br/>Design views and layouts<br/>Display model structure<br/>Show data and features"]
    Step5["Step 5: Iterative Refinement<br/>Test with users<br/>Improve UX/UI<br/>Optimize performance"]
    Step6["Step 6: User Study Preparation<br/>Design questionnaires<br/>Evaluate system design<br/>Measure explainability"]
    Step7["Step 7: Evaluation & Improvement<br/>Conduct user study<br/>Case study analysis<br/>Expert feedback"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
    Step5 -.->|"Iterate"| Step4
    Step5 --> Step6
    Step6 --> Step7
    Step7 -.->|"Major changes"| Step4
```

**Detailed Step Descriptions:**

1. **Identify the Model for Visualization**: Begin by selecting the model to visualize (e.g., diffusion-based SVC, transformer-based TTS)

2. **Task Analysis**: Analyze specific tasks through discussions with domain experts, model builders, and potential users. Determine what to visualize, such as the denoising generation process in diffusion models

3. **Data and Feature Generation**: Produce the data and features necessary for visualization based on the selected model. Can be generated offline or in real-time

4. **Design the User Interface**: Design and develop the user interface to effectively display model structure, data, and features using appropriate visualization techniques

5. **Iterative Refinement**: Iteratively refine the UI design based on user feedback for better visualization experience

6. **User Study Preparation**: Design questionnaires to evaluate the system in terms of system design, functionality, explainability, and user-friendliness

7. **Evaluation and Improvement**: Conduct comprehensive evaluations through user study, case study, and expert study to evaluate, analyze, and improve the system

Sources: [egs/visualization/SingVisio/README.md:20-37]()

### User Study

SingVisio includes a user study component to gather feedback on system effectiveness. The user study evaluates:

- System design and organization
- Functionality and feature completeness
- Model explainability and educational value
- User-friendliness and ease of use

A user study questionnaire is available, and users are encouraged to provide feedback after experiencing the system.

Sources: [egs/visualization/SingVisio/README.md:66-68]()

---

## Deployment Options

### Local Development Server

For development and testing:

```bash
cd visualization/SingVisio/webpage/
gunicorn -w 8 -b 0.0.0.0:8080 server:app
```

### Docker Deployment

The system includes a Dockerfile for containerized deployment:

```
visualization/SingVisio/webpage/
└── Dockerfile
```

This enables consistent deployment across different environments and simplifies production hosting.

### Online Deployment

SingVisio is deployed online and accessible at:
- **OpenXLab Platform**: https://openxlab.org.cn/apps/detail/Amphion/SingVisio
- **Demo Video**: Available via Google Drive

The online deployment hosts the 60-70 GB of pre-processed data on a remote server, with the `baseLink` variable configured to point to this server for efficient data loading.

Sources: [egs/visualization/SingVisio/README.md:3-13](), [visualization/SingVisio/webpage/README.md:21]()

---

## Integration with Amphion Models

### MultipleContentsSVC Integration

SingVisio's primary backend model is MultipleContentsSVC, a diffusion-based singing voice conversion model:

```mermaid
graph LR
    subgraph MultipleContentsSVC["MultipleContentsSVC Model"]
        ModelCode["egs/svc/MultipleContentsSVC/<br/>Model implementation"]
        DiffusionModel["Diffusion-based SVC<br/>DDPM/DDIM/PNDM samplers<br/>1000-step denoising"]
        ContentFeatures["Multiple Content Features<br/>Whisper, ContentVec, etc."]
    end
    
    subgraph VisualizationPipeline["SingVisio Visualization"]
        StepCapture["Capture Intermediate Steps<br/>Save mel-spectrograms<br/>Export audio at each step"]
        MetricComputation["Compute Metrics<br/>Evaluate quality<br/>Track convergence"]
        WebInterface["Web Interface<br/>Interactive exploration"]
    end
    
    ModelCode --> DiffusionModel
    DiffusionModel --> ContentFeatures
    DiffusionModel -->|"During inference"| StepCapture
    StepCapture --> MetricComputation
    MetricComputation --> WebInterface
```

The model generates step-wise outputs during the diffusion process, which are then processed and served by the SingVisio web interface for interactive analysis.

### Future Model Support

Additional models under development for visualization:

- **FastSpeech2** (Transformer-based TTS): Will visualize attention mechanisms, duration prediction, and acoustic feature generation
- **VITS** (Flow-based TTS): Will show flow transformations, VAE latent space, and GAN discriminator behavior

Sources: [egs/visualization/SingVisio/README.md:18](), [egs/visualization/README.md:13-17]()

---

## Resources and Documentation

### Documentation Files

| Document | Location | Purpose |
|----------|----------|---------|
| Main SingVisio README | `egs/visualization/SingVisio/README.md` | Overview, tasks, views, citations |
| Webpage README | `visualization/SingVisio/webpage/README.md` | Installation, configuration, tech stack |
| Visualization Overview | `egs/visualization/README.md` | Supported models, quick start |
| Detailed System Introduction | `visualization/SingVisio/System_Introduction_of_SingVisio_V2.pdf` | Comprehensive user guide |

### External Links

- **Paper**: [arXiv](https://arxiv.org/abs/2402.12660) and [Computers & Graphics](https://www.sciencedirect.com/science/article/pii/S0097849324001936)
- **Live System**: [OpenXLab](https://openxlab.org.cn/apps/detail/Amphion/SingVisio)
- **Demo Video**: [Google Drive](https://drive.google.com/file/d/15097SGhQh-SwUNbdWDYNyWEP--YGLba5/view)
- **User Study**: [Questionnaire](https://www.wjx.cn/vm/wkIH372.aspx#)

### Citations

If using SingVisio in research, cite the following papers:

```bibtex
@article{singvisio,
    author={Xue, Liumeng and Wang, Chaoren and Wang, Mingxuan and 
            Zhang, Xueyao and Han, Jun and Wu, Zhizheng},
    title={SingVisio: Visual Analytics of the Diffusion Model 
           for Singing Voice Conversion},
    journal={Computers & Graphics},
    year={2024}
}
```

Sources: [egs/visualization/SingVisio/README.md:62](), [egs/visualization/SingVisio/README.md:70-90]()

---

