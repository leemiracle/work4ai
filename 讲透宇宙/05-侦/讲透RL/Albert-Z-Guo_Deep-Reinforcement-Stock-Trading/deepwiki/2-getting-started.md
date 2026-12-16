<!-- source: DeepWiki mcp.deepwiki.com · repo Albert-Z-Guo/Deep-Reinforcement-Stock-Trading · page 2 Getting Started · fetched 2026-11-13 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)
- [visualizations/pattern_identification.ipynb](visualizations/pattern_identification.ipynb)

</details>



This document provides setup instructions, dependency management, and initial configuration for the Deep Reinforcement Learning Stock Trading System. It covers environment preparation, installation steps, project structure overview, and basic usage to get the system running for training and evaluation.

For detailed information about the training process, see [Training System](#4). For evaluation and backtesting procedures, see [Evaluation System](#5).

## Prerequisites

The system requires Python 3.7+ with TensorFlow 2.12.1 and associated machine learning libraries. The following table shows the core dependencies and their minimum versions:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tensorflow | 2.12.1 | Deep learning framework for neural networks |
| numpy | ≥1.18.1 | Numerical computing and array operations |
| pandas | ≥1.0.0 | Data manipulation and CSV handling |
| matplotlib | ≥3.1.2 | Visualization and plotting |
| yahoofinancials | 1.5 | Stock data retrieval API |
| empyrical | ≥0.5.0 | Financial performance metrics |
| statsmodels | ≥0.10.2 | Statistical analysis |
| scipy | ≥1.4.1 | Scientific computing |
| h5py | ≥2.9.0 | HDF5 model persistence |
| msgpack | ≥0.6.1 | Data serialization |
| grpcio | ≥1.24.3 | gRPC communication for TensorFlow |

Sources: [requirements.txt:1-11]()

## Installation

### Environment Setup

Create a virtual environment to isolate dependencies:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Dependency Installation

Install all required packages using the provided requirements file:

```bash
pip install -r requirements.txt
```

The system will automatically handle TensorFlow GPU configuration if CUDA-compatible hardware is available.

### Directory Structure

Understanding the project layout is essential for proper usage:

```mermaid
graph TD
    ROOT["Root Directory"] --> SCRIPTS["Command Line Scripts"]
    ROOT --> DATA["Data Files"]
    ROOT --> MODELS["Model Storage"]
    ROOT --> LOGS["Training Logs"]
    ROOT --> CONFIG["Configuration Files"]
    
    SCRIPTS --> TRAIN["train.py"]
    SCRIPTS --> EVAL["evaluate.py"]
    
    DATA --> CSV["CSV Data Files"]
    CSV --> GSPC2010["^GSPC_2010-2015.csv"]
    CSV --> GSPC2016["^GSPC_2016.csv"] 
    CSV --> GSPC2018["^GSPC_2018.csv"]
    CSV --> FB["FB.csv"]
    
    MODELS --> SAVED["saved_models/"]
    SAVED --> DQN_MODELS["DQN models (.h5)"]
    SAVED --> DDPG_MODELS["DDPG actor/critic (.h5)"]
    SAVED --> DDQN_MODELS["DDQN models (.h5)"]
    
    LOGS --> TB["TensorBoard logs"]
    LOGS --> PLOTS["Performance plots"]
    
    CONFIG --> REQ["requirements.txt"]
    CONFIG --> GIT[".gitignore"]
```

Sources: [.gitignore:1-108](), [requirements.txt:1-11]()

## Initial Setup Verification

### System Dependencies Check

Verify TensorFlow installation and GPU availability:

```python
import tensorflow as tf
print(f"TensorFlow version: {tf.__version__}")
print(f"GPU available: {tf.config.list_physical_devices('GPU')}")
```

### Data Availability Check

Ensure required data files are present in the project directory. The system expects CSV files with historical stock data in the root directory.

### Installation Flow

The following diagram shows the complete setup process:

```mermaid
flowchart TD
    START["Clone Repository"] --> ENV["Create Virtual Environment"]
    ENV --> ACTIVATE["Activate Environment"]
    ACTIVATE --> INSTALL["pip install -r requirements.txt"]
    
    INSTALL --> VERIFY["Verify TensorFlow Installation"]
    VERIFY --> CHECK_DATA["Check Data Files Present"]
    CHECK_DATA --> TEST_IMPORT["Test Import Core Modules"]
    
    TEST_IMPORT --> READY["System Ready"]
    
    VERIFY --> ERROR_TF["TensorFlow Issues?"]
    ERROR_TF --> REINSTALL["Reinstall TensorFlow"]
    REINSTALL --> VERIFY
    
    CHECK_DATA --> ERROR_DATA["Missing Data Files?"]
    ERROR_DATA --> DOWNLOAD["Download Stock Data"]
    DOWNLOAD --> CHECK_DATA
    
    TEST_IMPORT --> ERROR_IMPORT["Import Errors?"]
    ERROR_IMPORT --> CHECK_DEPS["Check Dependencies"]
    CHECK_DEPS --> INSTALL
```

Sources: [requirements.txt:1-11]()

## Basic Usage

### Training a Model

The primary entry point for training is the `train.py` script. Basic usage requires specifying the model type and stock symbol:

```bash
python train.py --model_name dqn --stock_name ^GSPC
```

### Evaluating a Trained Model

Use the `evaluate.py` script to test a trained model on evaluation data:

```bash
python evaluate.py --model_name dqn --stock_name ^GSPC
```

### Command Line Parameters

Both training and evaluation scripts accept the following parameters:

| Parameter | Description | Default | Example |
|-----------|-------------|---------|---------|
| `--model_name` | RL agent type (dqn, ddpg, ddqn) | Required | `dqn` |
| `--stock_name` | Stock symbol for training/evaluation | Required | `^GSPC` |
| `--window_size` | Sliding window for state generation | 10 | `15` |
| `--episodes` | Number of training episodes | 1000 | `2000` |

### File Dependencies

The system requires specific file naming conventions and locations:

```mermaid
graph LR
    TRAIN["train.py"] --> AGENT_SELECT["Agent Selection Logic"]
    EVAL["evaluate.py"] --> MODEL_LOAD["Model Loading Logic"]
    
    AGENT_SELECT --> DQN_FILE["DQN implementation"]
    AGENT_SELECT --> DDPG_FILE["DDPG implementation"] 
    AGENT_SELECT --> DDQN_FILE["DDQN implementation"]
    
    MODEL_LOAD --> H5_FILES["saved_models/*.h5"]
    
    TRAIN --> CSV_DATA["*.csv stock data"]
    EVAL --> CSV_DATA
    
    CSV_DATA --> GSPC_TRAIN["^GSPC_2010-2015.csv"]
    CSV_DATA --> GSPC_EVAL["^GSPC_2018.csv"]
    CSV_DATA --> FB_DATA["FB.csv"]
```

Sources: [requirements.txt:1-11](), [.gitignore:1-108]()

## Environment Variables and Configuration

The system uses default configurations but can be customized through command-line arguments. No environment variables are required for basic operation.

### TensorBoard Integration

Training automatically generates TensorBoard logs for monitoring. Start TensorBoard to view training progress:

```bash
tensorboard --logdir=.
```

The `.gitignore` file excludes TensorBoard files (`.v2` directories) from version control to prevent large log files from being committed.

## Troubleshooting Common Issues

### TensorFlow GPU Configuration

If GPU acceleration is not working, verify CUDA installation and TensorFlow-GPU compatibility. The system will automatically fall back to CPU execution.

### Missing Data Files

Ensure stock data CSV files are in the correct format and location. The system expects specific filename patterns matching the `--stock_name` parameter.

### Model Loading Errors

Check that saved models exist in the `saved_models/` directory with the correct naming convention based on the model type and stock symbol.

Sources: [.gitignore:1-3](), [requirements.txt:2]()

---

