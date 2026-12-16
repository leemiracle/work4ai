<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 10 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [FastChat/.pylintrc](FastChat/.pylintrc)
- [FastChat/docs/commands/test_process.md](FastChat/docs/commands/test_process.md)

</details>



This document provides comprehensive guidance for developers who wish to contribute to FastChat, extend its functionality, or understand its internal development practices. It covers development environment setup, coding standards, testing procedures, and contribution workflows.

For information about installing and using FastChat as an end-user, see [Installation](#2.1). For deployment to production environments, see [Production Best Practices](#7.3). For adding support for new models, see [Adding New Model Support](#4.3).

## Development Stack Overview

FastChat's development environment consists of multiple interacting components that developers need to understand when making changes to the codebase.

### Core Development Components

```mermaid
graph TB
    subgraph "Development Environment"
        IDE["Development IDE<br/>.vscode, .idea ignored"]
        Git[".gitignore<br/>Version Control Config"]
        Pylint[".pylintrc<br/>Code Quality Rules"]
    end
    
    subgraph "FastChat Core Modules"
        Serve["fastchat.serve<br/>Server Components"]
        Model["fastchat.model<br/>Model Adapters"]
        Train["fastchat.train<br/>Training Scripts"]
        Eval["fastchat.eval<br/>Evaluation Tools"]
    end
    
    subgraph "Testing Infrastructure"
        CLITest["test_cli.py<br/>CLI Testing"]
        APITest["test_openai_api.py<br/>API Server Testing"]
        LaunchTest["launch_openai_api_test_server.py<br/>Test Server Launcher"]
    end
    
    subgraph "Dependencies"
        PyTorch["PyTorch<br/>Deep Learning Framework"]
        Gradio["Gradio<br/>Web UI Framework"]
        FastAPI["FastAPI<br/>API Server Framework"]
        Transformers["Transformers<br/>Model Loading"]
        vLLM["vLLM (optional)<br/>Performance Optimization"]
    end
    
    IDE --> Git
    IDE --> Pylint
    
    Serve --> PyTorch
    Serve --> Gradio
    Serve --> FastAPI
    Model --> Transformers
    Train --> PyTorch
    
    CLITest --> Serve
    APITest --> Serve
    LaunchTest --> Serve
    
    Pylint -.->|validates| Serve
    Pylint -.->|validates| Model
    Pylint -.->|validates| Train
    Pylint -.->|validates| Eval
```

**Sources:** [.gitignore:1-181](), [FastChat/.pylintrc:1-450]()

### Development File Structure

The repository follows a specific structure that determines where different types of development work should be performed:

| Directory/File | Purpose | Key Files |
|---------------|---------|-----------|
| `fastchat/serve/` | Server components (controller, workers, API servers) | `controller.py`, `model_worker.py`, `openai_api_server.py` |
| `fastchat/model/` | Model adapters and conversation templates | `model_adapter.py`, `compression.py` |
| `fastchat/train/` | Training and fine-tuning scripts | `train.py`, `train_lora.py` |
| `fastchat/eval/` | Evaluation tools (MT-bench, Arena analysis) | `eval.py`, `gen_model_answer.py` |
| `fastchat/protocol/` | API protocol definitions | `openai_api_protocol.py` |
| `tests/` | Test scripts | `test_cli.py`, `test_openai_api.py` |
| `.pylintrc` | Linting configuration | Coding standards enforcement |
| `.gitignore` | Version control exclusions | Build artifacts, outputs, credentials |

**Sources:** [.gitignore:1-181]()

## Code Standards and Quality

FastChat enforces strict code quality standards to maintain consistency and readability across the codebase. The project uses Pylint for code quality checks, configured through `.pylintrc`.

### Pylint Configuration

The project uses a customized Pylint configuration based on Google's Python style guide with FastChat-specific adaptations.

```mermaid
graph LR
    subgraph "Pylint Configuration"
        Master["[MASTER]<br/>ignore: third_party, ray_patches, providers<br/>jobs: 4 parallel processes"]
        Messages["[MESSAGES CONTROL]<br/>Disabled checks for flexibility"]
        Format["[FORMAT]<br/>max-line-length: 100<br/>indent-string: 4 spaces"]
        Basic["[BASIC]<br/>Naming conventions<br/>function-rgx, variable-rgx"]
    end
    
    subgraph "Code Validation"
        Names["Variable Names<br/>snake_case: ^[a-z][a-z0-9_]*$"]
        Functions["Function Names<br/>snake_case or camelCase"]
        Classes["Class Names<br/>PascalCase: ^_?[A-Z][a-zA-Z0-9]*$"]
        Constants["Constants<br/>UPPER_CASE or lower_case"]
    end
    
    subgraph "Disabled Checks"
        TooMany["too-many-* checks<br/>Complex systems allowed"]
        NoElse["no-else-return<br/>Early returns allowed"]
        FixMe["fixme, logging-format-interpolation<br/>Pragmatic allowances"]
    end
    
    Master --> Names
    Master --> Functions
    Master --> Classes
    Master --> Constants
    
    Messages --> TooMany
    Messages --> NoElse
    Messages --> FixMe
    
    Format -.->|enforces| Names
    Basic -.->|defines| Functions
```

**Sources:** [FastChat/.pylintrc:1-450]()

### Key Coding Standards

#### Naming Conventions

Based on the Pylint configuration, FastChat enforces the following naming patterns:

| Entity Type | Pattern | Example | Regex |
|------------|---------|---------|-------|
| Variables | snake_case | `model_path`, `worker_addr` | `^[a-z][a-z0-9_]*$` |
| Functions | snake_case or camelCase | `load_model()`, `setUp()` | Complex pattern allowing both |
| Classes | PascalCase | `ModelWorker`, `Controller` | `^_?[A-Z][a-zA-Z0-9]*$` |
| Constants | UPPER_CASE or lower_case | `MAX_WORKERS`, `default_port` | `^(_?[A-Z][A-Z0-9_]*\|__[a-z0-9_]+__\|_?[a-z][a-z0-9_]*)$` |
| Private attributes | Leading underscore | `_internal_state` | `^_{0,2}[a-z][a-z0-9_]*$` |

**Sources:** [FastChat/.pylintrc:200-228]()

#### Formatting Rules

- **Maximum line length:** 100 characters
- **Indentation:** 4 spaces (not tabs)
- **Import line exemption:** Import statements can exceed line length
- **String quotes:** Single quotes for strings, double quotes for docstrings
- **Quote consistency:** Enforced via `check-quote-consistency=yes`

**Sources:** [FastChat/.pylintrc:269-315]()

#### Disabled Checks for Pragmatism

FastChat disables certain Pylint checks to accommodate the complexity of ML systems:

- **Complexity checks:** `too-many-arguments`, `too-many-branches`, `too-many-locals`, `too-many-statements`
- **Design patterns:** `no-else-return`, `no-else-raise` (early returns are allowed)
- **Documentation:** `missing-function-docstring`, `fixme` (TODOs allowed)
- **Import issues:** `import-error`, `no-name-in-module` (dynamic imports in ML frameworks)
- **Logging:** `logging-format-interpolation`, `logging-fstring-interpolation`

**Sources:** [FastChat/.pylintrc:53-151]()

### Git Version Control Standards

The `.gitignore` file defines what should not be committed to version control:

```mermaid
graph TB
    subgraph "Excluded from Version Control"
        Build["Build Artifacts<br/>__pycache__/, *.pyc<br/>build/, dist/, *.egg-info/"]
        Env["Virtual Environments<br/>.env, venv/<br/>ENV/, .venv/"]
        IDE["IDE Configuration<br/>.idea/, .vscode/<br/>.DS_Store"]
        Outputs["Development Outputs<br/>outputs/, scripts/<br/>*.json, *.jsonl"]
        Test["Test Artifacts<br/>.pytest_cache/<br/>.coverage, htmlcov/"]
    end
    
    subgraph "Included in Version Control"
        Source["Source Code<br/>*.py files<br/>fastchat/"]
        Config["Configuration<br/>.pylintrc<br/>pyproject.toml"]
        Docs["Documentation<br/>README.md<br/>docs/"]
        Tests["Test Scripts<br/>test_*.py<br/>launch_*_test_server.py"]
    end
    
    Build -.->|excluded| Git[".git repository"]
    Env -.->|excluded| Git
    IDE -.->|excluded| Git
    Outputs -.->|excluded| Git
    Test -.->|excluded| Git
    
    Source -->|included| Git
    Config -->|included| Git
    Docs -->|included| Git
    Tests -->|included| Git
```

**Notable exclusions:**
- **All JSON/JSONL files** except specific test data: `!agentverse/tasks/llm_eval/data/faireval/preprocessed_data/test.json`
- **Output directories:** `outputs/`, `scripts/`, `figs/`, `raw/`, `frontend/`
- **Custom scripts:** `g_push.sh`, `llm_eval_azure.py`

**Sources:** [.gitignore:1-181]()

## Testing Infrastructure

FastChat provides a comprehensive testing infrastructure to validate different components of the system. Tests are located in the repository root and cover CLI inference, API serving, GUI components, and PEFT functionality.

### Test Architecture

```mermaid
graph TB
    subgraph "Test Execution Commands"
        CLICmd["python3 test_cli.py<br/>Direct CLI Testing"]
        APILaunch["python3 launch_openai_api_test_server.py<br/>Start Test Server"]
        APITest["python3 test_openai_api.py<br/>API Endpoint Testing"]
    end
    
    subgraph "Component Under Test"
        Controller["fastchat.serve.controller<br/>Port 21001<br/>Worker Registry"]
        Workers["Model Workers<br/>Ports 30000-30007<br/>Multiple GPUs"]
        GradioServer["fastchat.serve.gradio_web_server_multi<br/>Multi-Model Interface"]
        MultiWorker["fastchat.serve.multi_model_worker<br/>PEFT_SHARE_BASE_WEIGHTS=true"]
    end
    
    subgraph "Test Scenarios"
        Inference["CLI Inference<br/>Single Model Testing"]
        APIEndpoints["OpenAI API Compatibility<br/>/v1/chat/completions<br/>/v1/completions"]
        MultiModel["Multi-Model GUI<br/>Arena + Chat Tabs"]
        PEFT["PEFT Adapter Serving<br/>Shared Base Weights"]
    end
    
    CLICmd --> Inference
    APILaunch --> Controller
    APITest --> APIEndpoints
    
    Controller --> Workers
    Workers --> GradioServer
    Controller --> MultiWorker
    
    Inference -.->|validates| CLI["CLI Interface"]
    APIEndpoints -.->|validates| API["OpenAI API Server"]
    MultiModel -.->|validates| GradioServer
    PEFT -.->|validates| MultiWorker
```

**Sources:** [FastChat/docs/commands/test_process.md:1-52]()

### Test Types and Execution

#### 1. CLI Inference Testing

Tests the command-line interface for basic model inference.

**Command:**
```bash
python3 test_cli.py
```

This test validates the `fastchat.serve.cli` module for interactive model usage without requiring a distributed setup.

**Sources:** [FastChat/docs/commands/test_process.md:1-5]()

#### 2. OpenAI API Server Testing

Tests the OpenAI-compatible API endpoints with a full server setup.

**Step 1 - Launch Test Server:**
```bash
python3 launch_openai_api_test_server.py
```

**Step 2 - Run API Tests:**
```bash
python3 test_openai_api.py
```

This validates the `fastchat.serve.openai_api_server` module and ensures compatibility with OpenAI SDK clients.

**Sources:** [FastChat/docs/commands/test_process.md:7-15]()

#### 3. GUI Serving Testing

Tests the distributed serving architecture with multiple model workers and the Gradio web interface.

**Setup Sequence:**

| Step | Component | Command Pattern |
|------|-----------|----------------|
| 1 | Controller | `python3 -m fastchat.serve.controller` |
| 2 | Model Workers | `CUDA_VISIBLE_DEVICES=<gpus> python3 -m fastchat.serve.model_worker --model-path <path> --port <port> --worker http://localhost:<port> --num-gpus <n>` |
| 3 | Web Server | `python3 -m fastchat.serve.gradio_web_server_multi` |

**Example Worker Configurations:**

```bash
# Multi-GPU worker for Vicuna-13B
CUDA_VISIBLE_DEVICES=4,5 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/vicuna-13b \
  --port 30004 \
  --worker http://localhost:30004 \
  --num-gpus 2

# Single-GPU worker for ChatGLM-6B
CUDA_VISIBLE_DEVICES=4 python3 -m fastchat.serve.model_worker \
  --model-path THUDM/chatglm-6b \
  --port 30004 \
  --worker http://localhost:30004
```

**Tested Models:**
- Vicuna (7B, 13B, 33B variants)
- Alpaca, Koala
- OpenAssistant/Pythia
- StabilityAI/StableLM
- Databricks/Dolly
- THUDM/ChatGLM
- FastChat-T5
- Baize
- RWKV

**Sources:** [FastChat/docs/commands/test_process.md:17-39]()

#### 4. PEFT (Parameter-Efficient Fine-Tuning) Serving Testing

Tests the multi-model worker with shared base weights for PEFT adapters (LoRA, etc.).

**Setup:**

```bash
# Start controller
python3 -m fastchat.serve.controller

# Start multi-model worker with shared base weights
PEFT_SHARE_BASE_WEIGHTS=true python3 -m fastchat.serve.multi_model_worker \
  --model-path SurfaceData/dummy_pythia160m_lora16_peft_chat \
  --model-path SurfaceData/dummy_pythia160m_lora8_peft_chat
```

**Key Testing Points:**
- Validates `fastchat.serve.multi_model_worker` module
- Tests memory efficiency of shared base weights
- Verifies correct adapter loading and switching
- Environment variable: `PEFT_SHARE_BASE_WEIGHTS=true`

**Sources:** [FastChat/docs/commands/test_process.md:41-52]()

### Test Workflow Diagram

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as test_cli.py
    participant Launch as launch_openai_api_test_server.py
    participant API as test_openai_api.py
    participant Ctrl as Controller
    participant Worker as Model Workers
    participant Gradio as gradio_web_server_multi
    
    Note over Dev,Gradio: Test 1: CLI Inference
    Dev->>CLI: python3 test_cli.py
    CLI->>CLI: Load model directly
    CLI->>CLI: Run inference tests
    CLI-->>Dev: Test results
    
    Note over Dev,Gradio: Test 2: API Server
    Dev->>Launch: python3 launch_openai_api_test_server.py
    Launch->>Ctrl: Start controller
    Launch->>Worker: Start workers
    Launch->>Launch: Start OpenAI API server
    Dev->>API: python3 test_openai_api.py
    API->>Launch: HTTP requests to API endpoints
    API-->>Dev: Test results
    
    Note over Dev,Gradio: Test 3: GUI Serving
    Dev->>Ctrl: python3 -m fastchat.serve.controller
    Ctrl->>Ctrl: Listen on port 21001
    Dev->>Worker: Start multiple workers (ports 30000-30007)
    Worker->>Ctrl: Register with controller
    Dev->>Gradio: python3 -m fastchat.serve.gradio_web_server_multi
    Gradio->>Ctrl: Query available models
    Ctrl-->>Gradio: Model list
    Gradio-->>Dev: Web UI available for manual testing
    
    Note over Dev,Gradio: Test 4: PEFT Serving
    Dev->>Ctrl: python3 -m fastchat.serve.controller
    Dev->>Worker: PEFT_SHARE_BASE_WEIGHTS=true multi_model_worker
    Worker->>Worker: Load shared base model
    Worker->>Worker: Load multiple PEFT adapters
    Worker->>Ctrl: Register all model variants
```

**Sources:** [FastChat/docs/commands/test_process.md:1-52]()

## Development Workflow Best Practices

### Local Development Setup

1. **Create isolated environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```

2. **Install in development mode:**
   ```bash
   pip3 install -e ".[dev]"  # Install with development dependencies
   ```

3. **Configure IDE:**
   - Ensure `.vscode` and `.idea` directories are git-ignored
   - Configure linting to use `.pylintrc`
   - Set line length to 100 characters
   - Use 4-space indentation

**Sources:** [.gitignore:163-164]()

### Code Quality Checks

Before committing code, developers should run:

1. **Pylint:**
   ```bash
   pylint fastchat --rcfile=FastChat/.pylintrc
   ```

2. **Test suite:**
   ```bash
   # Quick validation
   python3 test_cli.py
   
   # Full API testing
   python3 launch_openai_api_test_server.py
   python3 test_openai_api.py
   ```

3. **Clean up outputs:**
   Ensure no temporary files are committed:
   - Remove files matching `*.json`, `*.jsonl` patterns (except whitelisted test data)
   - Clean `outputs/`, `scripts/` directories
   - Remove custom development scripts like `g_push.sh`

**Sources:** [.gitignore:173-181](), [FastChat/docs/commands/test_process.md:1-15]()

### Multi-Process Development

When developing distributed components (controller, workers, API server), use multiple terminal sessions:

| Terminal | Purpose | Port | Command |
|----------|---------|------|---------|
| 1 | Controller | 21001 | `python3 -m fastchat.serve.controller` |
| 2 | Model Worker 1 | 30000 | `python3 -m fastchat.serve.model_worker --model-path <path> --port 30000` |
| 3 | Model Worker 2 | 30002 | `python3 -m fastchat.serve.model_worker --model-path <path> --port 30002` |
| 4 | API/Web Server | 8000/7860 | `python3 -m fastchat.serve.openai_api_server` or `gradio_web_server_multi` |
| 5 | Test client | N/A | `python3 test_openai_api.py` |

**Sources:** [FastChat/docs/commands/test_process.md:17-39]()

### GPU Management in Development

When testing with multiple workers on shared GPU hardware:

```bash
# Distribute workers across available GPUs
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker --num-gpus 2 --port 30000
CUDA_VISIBLE_DEVICES=2,3 python3 -m fastchat.serve.model_worker --num-gpus 2 --port 30002
CUDA_VISIBLE_DEVICES=4 python3 -m fastchat.serve.model_worker --port 30004
```

**Best Practices:**
- Use `CUDA_VISIBLE_DEVICES` to isolate workers
- Test with both single-GPU and multi-GPU configurations
- Monitor GPU memory with `nvidia-smi`
- Test quantized models (GPTQ, AWQ) separately

**Sources:** [FastChat/docs/commands/test_process.md:24-34]()

## Related Documentation

For more specific development topics, see:
- **Development Setup:** [Development Setup](#10.1) - Detailed dependency installation and environment configuration
- **Code Standards:** [Code Standards](#10.2) - In-depth coding conventions and style guide
- **Testing:** [Testing](#10.3) - Comprehensive testing procedures and test writing guide
- **Contributing:** [Contributing](#10.4) - Contribution guidelines, PR process, and community standards
- **Adding Model Support:** [Adding New Model Support](#4.3) - How to implement support for new models
- **Deployment:** [Production Best Practices](#7.3) - Production deployment considerations

This development guide provides the foundation for contributing to FastChat. The testing infrastructure ensures code quality, while the code standards maintain consistency across the codebase.

---

