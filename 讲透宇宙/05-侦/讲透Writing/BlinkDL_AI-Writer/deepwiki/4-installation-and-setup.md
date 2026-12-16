<!-- source: DeepWiki mcp.deepwiki.com · repo BlinkDL/AI-Writer · page 4 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- LICENSE
- README.md

</details>



This page provides comprehensive instructions for installing and configuring the AI-Writer system on various hardware platforms and operating systems. It covers the prerequisites, installation steps, and basic configuration required to get the AI-Writer running.

For information about using the command-line interface after installation, see [Command Line Interface](#3.1). For the web interface usage, see [Web Interface](#3.2).

## 1. System Requirements

Before installing AI-Writer, ensure your system meets the following requirements:

### 1.1 Hardware Requirements

| Hardware Configuration | Minimum Requirements | Recommended |
|------------------------|----------------------|-------------|
| NVIDIA GPU | 2GB VRAM (940MX or better) | 4GB+ VRAM (1050Ti or better) |
| AMD/Intel GPU | DirectML compatible | Recent AMD/Intel integrated or discrete GPU |
| CPU-only | CPU with AVX2 support (Intel 4th gen+) | Modern multi-core CPU |

### 1.2 Software Prerequisites

| Configuration | Required Software |
|---------------|-------------------|
| Windows with NVIDIA GPU | - Python 3.8<br>- CUDA 11.1<br>- CUDNN<br>- PyTorch 1.9.1+cu111 |
| Windows with AMD/Intel GPU | - Python 3.8<br>- PyTorch<br>- onnxruntime-directml |
| Windows CPU-only | - Python 3.8<br>- PyTorch |
| Linux with NVIDIA GPU | - Python 3.8<br>- CUDA 11.1<br>- CUDNN<br>- PyTorch 1.9.1+cu111 |
| Linux CPU-only | - Python 3.8<br>- PyTorch |
| Mac | - Python 3.8 (or Python3)<br>- PyTorch |

Sources: [README.md:40-50]()

## 2. Installation Process

### 2.1 Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"] --> CheckHW["Check Hardware Configuration"]
    CheckHW --> IsNvidia{"NVIDIA GPU?"}
    IsNvidia -->|Yes| NvidiaPath["NVIDIA GPU Path"]
    IsNvidia -->|No| IsAMD{"AMD/Intel GPU?"}
    IsAMD -->|Yes| AMDPath["AMD/Intel GPU Path"]
    IsAMD -->|No| CPUPath["CPU-only Path"]
    
    NvidiaPath --> InstallPython["Install Python 3.8"]
    NvidiaPath --> InstallCUDA["Install CUDA 11.1"]
    NvidiaPath --> InstallCUDNN["Install CUDNN"]
    NvidiaPath --> InstallTorchN["Install PyTorch 1.9.1+cu111"]
    
    AMDPath --> InstallPythonA["Install Python 3.8"]
    AMDPath --> InstallTorchA["Install PyTorch"]
    AMDPath --> InstallOnnx["Install onnxruntime-directml"]
    
    CPUPath --> InstallPythonC["Install Python 3.8"]
    CPUPath --> InstallTorchC["Install PyTorch"]
    
    InstallTorchN --> DownloadModel["Download Model Files"]
    InstallOnnx --> DownloadModel
    InstallTorchC --> DownloadModel
    
    DownloadModel --> ExtractModel["Extract Files to model/ Directory"]
    ExtractModel --> ConfigureScript["Configure run.py/server.py"]
    ConfigureScript --> TestRun["Test Installation"]
    TestRun --> End["Installation Complete"]
```

### 2.2 Installation Steps by Platform

#### 2.2.1 Windows with NVIDIA GPU

1. Install Python 3.8.x (exact version is important)
2. Install CUDA 11.1 and CUDNN
3. Install PyTorch 1.9.1 with CUDA 11.1 support:
   ```bash
   pip install torch==1.9.1+cu111 -f https://download.pytorch.org/whl/torch_stable.html
   ```
4. Download N-card model files from the releases: https://github.com/BlinkDL/AI-Writer/releases/tag/v2022-02-15
5. Extract model files to the `model` directory in your AI-Writer installation folder

Sources: [README.md:43-43]()

#### 2.2.2 Windows with AMD/Intel GPU

1. Install Python 3.8.x
2. Install PyTorch and onnxruntime-directml:
   ```bash
   pip install torch
   pip install onnxruntime-directml
   ```
3. Download A/I-card model files from the releases: https://github.com/BlinkDL/AI-Writer/releases/tag/v2022-02-15-A
4. Extract model files to the `model` directory
5. Set the mode to `dml` in run.py and server.py configuration (see Section 3)

Sources: [README.md:44-44]()

#### 2.2.3 Windows/Linux/Mac CPU-only

1. Install Python 3.8.x (on Mac, you may need to use `python3` and `pip3` instead)
2. Install PyTorch:
   ```bash
   pip install torch
   ```
3. Download N-card model files from the releases: https://github.com/BlinkDL/AI-Writer/releases/tag/v2022-02-15
4. Extract model files to the `model` directory
5. Set the mode to `cpu` in run.py and server.py configuration (see Section 3)

Sources: [README.md:45-49]()

## 3. System Architecture and Components

```mermaid
graph TD
    User["User"] --> RunPy["run.py\nCommand Line Interface"]
    User --> ServerPy["server.py\nWeb Server"]
    ServerPy --> WebClient["web-client/index.html\nWeb Interface"]
    
    RunPy --> ModelSrc["src/model.py\nRWKV Model Implementation"]
    ServerPy --> ModelSrc
    
    ModelSrc --> Utils["src/utils.py\nUtility Functions"]
    ModelSrc --> ModelFiles["model/*.pth\nModel Weight Files"]
    ModelSrc --> VocabFiles["model/*.json\nVocabulary Files"]
    
    subgraph "Core Components"
        ModelSrc
        Utils
        ModelFiles
        VocabFiles
    end
    
    subgraph "User Interfaces"
        RunPy
        ServerPy
        WebClient
    end
```

When installing AI-Writer, you need to ensure all components are properly set up:

1. **Python Scripts**: The main interface scripts (`run.py` and `server.py`)
2. **Source Code**: Core implementation in the `src` directory
3. **Model Files**: Model weights and vocabulary files in the `model` directory

Sources: [README.md:11-22]()

## 4. Configuration

After installation, you'll need to configure the system according to your hardware and preferences.

### 4.1 Configuration Options

```mermaid
graph TD
    Config["Configuration Parameters"] --> HardwareConfig["Hardware Configuration"]
    Config --> ModelConfig["Model Configuration"]
    Config --> GenerationConfig["Text Generation Configuration"]
    
    HardwareConfig --> Mode["Mode\n(cuda/cpu/dml)"]
    
    ModelConfig --> ModelPath["MODEL_NAME\nPath to model file"]
    ModelConfig --> VocabPath["WORD_NAME\nPath to vocabulary file"]
    ModelConfig --> ModelParams["Model Parameters\n(ctx_len, n_layer, n_head)"]
    ModelConfig --> UnknownChar["UNKNOWN_CHAR\nCharacter for unknown tokens"]
    
    GenerationConfig --> Genre["Genre\n(Fantasy/Romance)"]
    GenerationConfig --> Length["LENGTH_OF_EACH\nGeneration length"]
    GenerationConfig --> SamplingParams["Sampling Parameters\n(temperature, top_p)"]
```

### 4.2 Configuring run.py and server.py

Both `run.py` and `server.py` contain configuration settings that need to be modified according to your setup:

1. **Hardware Mode**:
   - For NVIDIA GPUs: Set mode to `cuda`
   - For AMD/Intel GPUs: Set mode to `dml`
   - For CPU-only: Set mode to `cpu`

2. **Model Selection**:
   - Change between Fantasy (xian) and Romance (yq) models by modifying the `WORD_NAME` and `MODEL_NAME` parameters

3. **Generation Parameters**:
   - Adjust `LENGTH_OF_EACH` to control how many characters are generated in each iteration
   - Modify sampling parameters like temperature and top_p to affect generation quality

Sources: [README.md:51-61]()

## 5. Running AI-Writer

### 5.1 Command Line Interface

To run AI-Writer using the command line interface:

1. Open a command prompt or terminal
2. Navigate to the AI-Writer directory
3. Run the script:
   
   ```bash
   python run.py
   ```
   
   Or on Windows, you can double-click `run.bat`

Sources: [README.md:22-22]()

### 5.2 Web Interface

To run AI-Writer using the web interface:

1. Open a command prompt or terminal
2. Navigate to the AI-Writer directory
3. Start the server:
   
   ```bash
   python server.py
   ```
   
   Or on Windows, you can double-click `server.bat`
4. Open `web-client/index.html` in a web browser (Chrome recommended)

Sources: [README.md:28-30]()

## 6. Troubleshooting

Here are solutions to common issues you might encounter during installation or use:

| Issue | Solution |
|-------|----------|
| `no module named 'xxx'` | Install the missing module: `pip install xxx` |
| For NVIDIA GPUs: Missing CUDA/PyTorch modules | Make sure to install PyTorch with CUDA support (1.9.1+cu111) |
| For AMD/Intel GPUs: Missing DirectML | Install onnxruntime-directml: `pip install onnxruntime-directml` |
| `module 'torch' has no attribute 'tile'` | Update PyTorch to version 1.9 or later |
| `no such file or directory: 'model/xxx'` | Ensure model files are extracted to the `model` directory and you're running the script from the AI-Writer directory |
| Generation stops or loops infinitely | Adjust the `LENGTH_OF_EACH` parameter in run.py/server.py |

Sources: [README.md:52-59]()

## 7. Directory Structure

After a complete installation, your AI-Writer directory should have the following structure:

```
AI-Writer/
├── model/                  # Model weights and vocabulary files
│   ├── rwkv_vocab.json     # Vocabulary file
│   └── rwkv_model.pth      # Model weights (actual filenames will vary)
├── src/                    # Source code
│   ├── __init__.py
│   ├── model.py            # RWKV model implementation
│   └── utils.py            # Utility functions
├── web-client/             # Web interface files
│   └── index.html          # Web client
├── run.py                  # Command-line interface
├── server.py               # Web server
├── run.bat                 # Windows batch file for run.py
└── server.bat              # Windows batch file for server.py
```

Sources: [README.md:21-28](), [.gitignore:1-132]()

---

