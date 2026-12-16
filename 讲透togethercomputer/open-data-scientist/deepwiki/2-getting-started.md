<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open-data-scientist · page 2 Getting Started · fetched 2026-12-02 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [interpreter/README.md](interpreter/README.md)
- [open_data_scientist/__init__.py](open_data_scientist/__init__.py)
- [open_data_scientist/utils/executors.py](open_data_scientist/utils/executors.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides installation instructions, initial setup, and quick start guide for the Open Data Scientist system. It covers the basic steps needed to install, configure, and run your first data analysis session using either cloud-based (TCI) or local Docker execution.

For detailed information about the system architecture and components, see [Core Architecture](#3). For advanced development setup including Docker service configuration, see [Development Environment](#5).

## Prerequisites

Before installing Open Data Scientist, ensure you have the following requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | 3.10+ | Core runtime environment |
| Together AI API Key | - | Required for TCI cloud execution |
| Docker & Docker Compose | Latest | Optional, for local execution mode |
| uv (recommended) | Latest | Fast Python package manager |

### API Key Setup

You'll need a Together AI API key to use the cloud execution mode. Get one at [together.ai](https://together.ai) and set it as an environment variable:

```bash
export TOGETHER_API_KEY="your-api-key-here"
```

Sources: [README.md:23-24](), [README.md:45](), [README.md:67-68]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

The simplest way to get started is installing the pre-built package from PyPI:

```bash
pip install open-data-scientist
```

This installs the `open-data-scientist` CLI command and makes the Python API available for import.

**Installation Flow Diagram**

```mermaid
graph TD
    Start["User starts installation"] --> PyPI["pip install open-data-scientist"]
    PyPI --> Dependencies["Install dependencies"]
    Dependencies --> CLIAvailable["CLI command available"]
    Dependencies --> PythonAPI["Python API available"]
    
    subgraph "Dependencies Installed"
        MLStack["together>=1.0.0<br/>pandas>=2.2.3<br/>numpy>=2.2.6"]
        DataStack["matplotlib>=3.7.0<br/>seaborn>=0.12.0<br/>scikit-learn>=1.3.0"]
        InfraStack["ipython>=9.2.0<br/>rich>=14.0.0<br/>requests>=2.31.0"]
    end
    
    Dependencies --> MLStack
    Dependencies --> DataStack  
    Dependencies --> InfraStack
    
    CLIAvailable --> Ready["Ready to use"]
    PythonAPI --> Ready
```

Sources: [README.md:17-20](), [pyproject.toml:27-40](), [pyproject.toml:50-51]()

### Method 2: Source Installation

For development or customization, install from source:

```bash
# Install uv package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create and activate virtual environment
uv venv --python=3.12
source .venv/bin/activate

# Install in development mode
uv pip install -e .
```

This method provides access to the full source code and enables modifications to the system.

Sources: [README.md:56-64]()

## Execution Mode Configuration

Open Data Scientist supports two execution modes for running Python code. The choice affects where your code runs and how your data is handled.

**Execution Mode Decision Flow**

```mermaid
graph TD
    UserTask["User has data analysis task"] --> ModeChoice{"Choose execution mode"}
    
    ModeChoice -->|"--executor tci"| TCISetup["TCI Cloud Mode"]
    ModeChoice -->|"--executor internal"| DockerSetup["Docker Local Mode"]
    
    subgraph "TCI Cloud Configuration"
        TCISetup --> APIKeyCheck["Check TOGETHER_API_KEY"]
        APIKeyCheck --> TCIReady["Ready for cloud execution"]
    end
    
    subgraph "Docker Local Configuration"  
        DockerSetup --> DockerCheck["Check Docker availability"]
        DockerCheck --> DockerBuild["docker-compose up --build -d"]
        DockerBuild --> HealthCheck["Health check :8123"]
        HealthCheck --> DockerReady["Ready for local execution"]
    end
    
    TCIReady --> Execute["execute_code_tci()"]
    DockerReady --> Execute2["execute_code_internal()"]
```

Sources: [open_data_scientist/utils/executors.py:99-118](), [README.md:143-157]()

### TCI Cloud Mode (Default Recommended)

TCI mode executes code in Together AI's cloud environment. Setup is minimal:

```bash
# Set API key
export TOGETHER_API_KEY="your-api-key-here"

# Run with TCI mode
open-data-scientist --executor tci
```

**Characteristics:**
- Files uploaded to Together AI servers
- Pre-configured environment with ML libraries
- Automatic session management
- Plot saving capabilities

Sources: [README.md:21-28](), [README.md:147-157]()

### Docker Internal Mode

Docker mode executes code locally in an isolated container. Requires Docker setup:

```bash
# Start Docker service
cd interpreter
docker-compose up --build -d

# Verify service is running
curl http://localhost:8123/health

# Run with internal mode
open-data-scientist --executor internal
```

**Characteristics:**
- All processing stays local
- Custom Docker environment
- Limited session isolation
- Direct file system access

Sources: [README.md:71-83](), [interpreter/README.md:11-25](), [open_data_scientist/utils/executors.py:105-112]()

## First Run Examples

### Basic Cloud Execution

Start with a simple data analysis task using TCI mode:

```bash
# Basic TCI execution
open-data-scientist --executor tci

# With custom model and iterations
open-data-scientist --executor tci --model "deepseek-ai/DeepSeek-V3" --iterations 15

# With data directory upload
open-data-scientist --executor tci --data-dir ./my_data --write-report
```

### Local Docker Execution

```bash
# Basic local execution
open-data-scientist

# With specific data directory
open-data-scientist --data-dir /path/to/data

# Multiple options combined
open-data-scientist --model "deepseek-ai/DeepSeek-V3" --iterations 20 --data-dir ./data
```

### Python API Usage

For programmatic access, use the Python API directly:

```python
from open_data_scientist.codeagent import ReActDataScienceAgent

# Cloud execution
agent = ReActDataScienceAgent(
    executor="tci",
    data_dir="path/to/data",
    max_iterations=10
)

# Local execution  
agent = ReActDataScienceAgent(
    executor="internal",
    data_dir="path/to/data", 
    max_iterations=10
)

result = agent.run("Explore the uploaded CSV files and create summary statistics")
```

Sources: [README.md:92-107](), [README.md:121-141](), [open_data_scientist/__init__.py:9-10]()

## Command Line Options Reference

| Option | Short | Description | Default |
|--------|-------|-------------|---------|
| `--model` | `-m` | Language model to use | `deepseek-ai/DeepSeek-V3` |
| `--iterations` | `-i` | Maximum reasoning iterations | `20` |
| `--executor` | `-e` | Execution mode: `tci` or `internal` | `internal` |
| `--data-dir` | `-d` | Data directory to upload | Current directory |
| `--session-id` | `-s` | Reuse existing session ID | Auto-generated |
| `--write-report` | - | Generate analysis report | False |
| `--help` | `-h` | Show help message | - |

Sources: [README.md:111-118]()

## Verification Steps

### Test TCI Mode

Verify cloud execution is working:

```bash
# Test basic TCI functionality
open-data-scientist --executor tci
# When prompted, enter: "print('Hello from TCI!')"
```

Expected output should show successful code execution and session ID.

### Test Docker Mode

Verify local Docker execution:

```bash
# Check Docker service health
curl http://localhost:8123/health

# Test basic execution
open-data-scientist --executor internal  
# When prompted, enter: "import pandas as pd; print(pd.__version__)"
```

Expected output should show pandas version and successful execution.

**Verification Flow Diagram**

```mermaid
graph TD
    Start["Installation complete"] --> TestChoice{"Test which mode?"}
    
    TestChoice --> TCITest["Test TCI mode"]
    TestChoice --> DockerTest["Test Docker mode"]
    
    subgraph "TCI Verification"
        TCITest --> TCIApiKey["Verify TOGETHER_API_KEY set"]
        TCIApiKey --> TCIExecute["Run simple code"]
        TCIExecute --> TCISuccess["See session ID and output"]
    end
    
    subgraph "Docker Verification"
        DockerTest --> DockerHealth["curl localhost:8123/health"]
        DockerHealth --> DockerExecute["Run simple code"]
        DockerExecute --> DockerSuccess["See execution results"]
    end
    
    TCISuccess --> Ready["System ready for use"]
    DockerSuccess --> Ready
```

Sources: [open_data_scientist/utils/executors.py:105-112](), [interpreter/README.md:17-20]()

## Next Steps

Once installation is complete and verified:

1. **Explore Examples**: See [Examples and Use Cases](#7) for detailed analysis walkthroughs
2. **Read Architecture**: Understand the system design in [Core Architecture](#3)  
3. **Advanced Configuration**: Set up development environment in [Development Environment](#5)
4. **Evaluation**: Learn about performance testing in [Evaluation Framework](#6)

## Important Considerations

### Privacy Warning
- **TCI Mode**: Files are uploaded to Together AI's cloud servers
- **Docker Mode**: All processing stays local but has directory access limitations

### Session Management
- TCI sessions are automatically managed by Together AI
- Docker sessions have limited isolation between concurrent users
- Use `--session-id` to reuse existing sessions

### File Handling
The system automatically handles common file types including `.csv`, `.txt`, `.json`, `.py` files. Excel files (`.xlsx`, `.xls`) are skipped during upload.

Sources: [README.md:158-161](), [interpreter/README.md:66-78](), [open_data_scientist/utils/executors.py:40-51]()

---

