<!-- source: DeepWiki mcp.deepwiki.com · repo jianchang512/clone-voice · page 5 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- clone/__init__.py
- code_dev.py
- params.json
- requirements.txt
- train.py
- tts_cache/cache

</details>



This guide is intended for developers who want to contribute to or modify the Clone Voice system. It covers setting up a development environment, building from source, training custom models, and understanding the system's architecture. For installation instructions for end-users, refer to [Installation & Setup](#1.1).

## Prerequisites

Before you begin development with Clone Voice, ensure you have the following:

- Python 3.8 or newer
- Git
- CUDA-capable GPU (recommended) with compatible drivers
- HTTP proxy for accessing GitHub repositories (optional but recommended)

## Development Environment Setup

Setting up your development environment involves several steps to prepare your system for working with the Clone Voice codebase.

### Clone the Repository

```bash
git clone https://github.com/jianchang512/clone-voice
cd clone-voice
```

### Create a Virtual Environment

It's recommended to use a virtual environment to avoid conflicts with other Python projects:

```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

### Install Dependencies

Install the required dependencies from the requirements files:

```bash
# For CPU-only development
pip install -r requirements.txt

# For GPU-accelerated development (recommended)
pip install -r requirements-gpu.txt
```

The system has a large number of dependencies, including TTS, PyTorch, Flask, and various audio processing libraries.

Sources: [requirements.txt:1-193]()

### Environment Variables

Create a `.env` file in the project root to configure environment variables:

```
# HTTP proxy for accessing GitHub repositories (optional)
HTTP_PROXY=your_proxy_address
HTTPS_PROXY=your_proxy_address

# Custom paths and configurations
TTS_HOME=/path/to/your/clone-voice/directory
```

### Initialize Models

Run the `code_dev.py` script to initialize the TTS models and agree to the Coqui.ai license:

```bash
python code_dev.py
```

This script is essential for source code deployment as it sets up the TTS environment, downloads or updates models, and handles the Coqui.ai license agreement.

Sources: [code_dev.py:1-47]()

## Source Code Structure

The Clone Voice repository is organized into several key components:

```mermaid
graph TD
    subgraph "Repository Structure"
        app["app.py"] --> |"Main Application"| clone["clone/ Package"]
        code_dev["code_dev.py"] --> |"Downloads Models"| tts_cache["tts_cache/"]
        train["train.py"] --> |"Custom Model Training"| models["models/mymodels/"]
        
        subgraph "Core Package"
            clone --> logic["logic.py"]
            clone --> cfg["cfg.py"]
            clone --> init["__init__.py"]
        end
        
        subgraph "Web Interface"
            app --> templates["templates/"]
            app --> static["static/"]
        end
        
        subgraph "Configuration"
            dotenv[".env"] --> app
            params["params.json"] --> train
        end
    end
```

Sources: [clone/__init__.py:1-2](), [code_dev.py:1-47](), [train.py:1-428](), [params.json:1-8]()

### Key Components

1. **app.py** - Main application entry point that serves the web interface
2. **clone/** - Core package containing the logic and configuration
3. **code_dev.py** - Script for development environment setup and model initialization
4. **train.py** - Script for training custom voice models
5. **tts_cache/** - Directory for storing downloaded TTS models
6. **models/mymodels/** - Directory for storing custom trained models

## Development Workflow

The typical development workflow for Clone Voice involves:

```mermaid
flowchart TD
    setup["Setup Environment"] --> code_dev["Run code_dev.py"]
    code_dev --> develop["Develop Features/Fix Bugs"]
    develop --> test["Test Changes"]
    test --> |"Success"| commit["Commit Changes"]
    test --> |"Failure"| develop
    
    subgraph "Custom Model Development"
        train_setup["Configure params.json"] --> run_train["Run train.py"]
        run_train --> test_model["Test Custom Model"]
        test_model --> |"Success"| integrate["Integrate with Main App"]
        test_model --> |"Needs Improvement"| adjust["Adjust Training Parameters"]
        adjust --> run_train
    end
```

Sources: [code_dev.py:1-47](), [train.py:1-428](), [params.json:1-8]()

## Building From Source

To build the application from source:

1. Set up your development environment as described above
2. Run the Flask application:
   ```bash
   python app.py
   ```
3. For creating executable builds, PyInstaller is used:
   ```bash
   # Install PyInstaller if not already installed
   pip install pyinstaller
   
   # Build the executable
   pyinstaller --onefile app.py
   ```

For more detailed information about building from source, including platform-specific instructions, see [Building from Source](#5.1).

Sources: [requirements.txt:125-126]()

## Training Custom Models

Clone Voice allows developers to train custom voice models using their own audio samples. The `train.py` script provides a web interface for this purpose.

### Training Process Flow

```mermaid
sequenceDiagram
    participant User
    participant TrainUI as "Training UI (Gradio)"
    participant DataProcessor as "Data Processor"
    participant Trainer as "Model Trainer"
    participant FileSystem as "File System"
    
    User->>TrainUI: Upload audio files
    User->>TrainUI: Select language
    User->>TrainUI: Click "Start processing data"
    TrainUI->>DataProcessor: Process audio files
    DataProcessor->>FileSystem: Create dataset directory
    DataProcessor->>FileSystem: Process and save audio samples
    DataProcessor->>TrainUI: Return processed text data
    User->>TrainUI: Edit transcriptions (optional)
    User->>TrainUI: Click "Start training"
    TrainUI->>Trainer: Start model training
    Trainer->>FileSystem: Save trained model
    Trainer->>TrainUI: Return model paths
    User->>TrainUI: Test model
    User->>TrainUI: Copy to clone-voice
```

Sources: [train.py:1-428](), [params.json:1-8]()

### Training Configuration

The training process is configured through the `params.json` file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| port | Port for the training web interface | 5003 |
| out_path | Output path for trained models | "" (auto-determined) |
| num_epochs | Number of training epochs | 4 |
| batch_size | Batch size for training | 2 |
| grad_acumm | Gradient accumulation steps | 1 |
| max_audio_length | Maximum audio length in seconds | 10 |

Sources: [params.json:1-8](), [train.py:297-300]()

### Running the Training Interface

To start the training interface:

```bash
python train.py
```

This will launch a Gradio web interface on port 5003 (or as configured in `params.json`), which you can access in your web browser.

Sources: [train.py:421-427]()

## Development With Docker

Docker provides an isolated and reproducible environment for development and deployment.

For details on Docker-based development, see [Docker Deployment](#5.2).

## Version Management

The Clone Voice system uses a version numbering scheme defined in `clone/__init__.py`:

```python
VERSION=908
ver="0.908"
```

Version updates are managed by modifying these values. For more information about version management, see [Version Management](#5.3).

Sources: [clone/__init__.py:1-2]()

## Advanced Development Topics

### Model Cache Management

The TTS models are cached in the `tts_cache/` directory to avoid repeated downloads. The `code_dev.py` script includes a function to update the cache timestamps:

```python
def updatecache():
    # Update cache timestamps to prevent unnecessary downloads
    file=os.path.join(rootdir,'tts_cache/cache')
    if file:
        import json,time
        j=json.load(open(file,'r',encoding='utf-8'))
        for i,it in enumerate(j):
            if "time" in it and "fn" in it:
                cache_file=os.path.join(rootdir,f'tts_cache/{it["fn"]}')
                if os.path.exists(cache_file) and os.path.getsize(cache_file)>17000000:
                    it['time']=time.time()
                    j[i]=it
        json.dump(j,open(file,'w',encoding='utf-8'))
```

Sources: [code_dev.py:12-25](), [tts_cache/cache:1]()

### Development Architecture

The following diagram illustrates the development architecture and flow:

```mermaid
graph TD
    subgraph "Development Environment"
        dev_env["Development Environment Setup"]
        code_dev["code_dev.py"]
        env_vars[".env File"]
        
        dev_env --> code_dev
        env_vars --> code_dev
        code_dev --> tts_model["TTS Models Download"]
    end
    
    subgraph "Training Environment"
        train_py["train.py"]
        params["params.json"]
        training_ui["Gradio Web Interface"]
        
        params --> train_py
        train_py --> training_ui
        training_ui --> custom_model["Custom Model Training"]
    end
    
    subgraph "Application"
        app_py["app.py"]
        flask["Flask Application"]
        web_ui["Web Interface"]
        
        app_py --> flask
        flask --> web_ui
        custom_model --> app_py
    end
    
    code_dev -.-> app_py
    custom_model -.-> clone_models["models/mymodels/"]
```

Sources: [code_dev.py:1-47](), [train.py:1-428](), [params.json:1-8]()

## Testing and Debugging

### Testing Custom Models

After training a custom model, you can test it directly in the training interface before integrating it with the main application:

```python
def run_tts(lang, tts_text, speaker_audio_file):
    if XTTS_MODEL is None:
        gr.Error("Model not yet trained or loaded, please wait")
        return "Model not yet trained or loaded, please wait !!", None, None
    # ... [implementation details]
    return "Sound created!", out_path, speaker_audio_file
```

Sources: [train.py:65-92]()

### Debugging Tips

1. Check the logs for errors and warnings
2. Ensure the TTS models are correctly downloaded and cached
3. Verify that the environment variables are properly set
4. For GPU issues, check CUDA compatibility and installation
5. Use the training interface to test custom models before integrating them

## Contributing Guidelines

When contributing to the Clone Voice project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

Follow the existing code style and organization. Ensure your changes are well-documented and include appropriate tests.

## Summary

The Development Guide provides the necessary information for developers to contribute to or modify the Clone Voice system. It covers setting up the development environment, understanding the source code structure, building from source, training custom models, and contributing to the project.

For more detailed information on specific aspects of development, refer to the relevant subsections:
- [Building from Source](#5.1)
- [Docker Deployment](#5.2)
- [Version Management](#5.3)

---

