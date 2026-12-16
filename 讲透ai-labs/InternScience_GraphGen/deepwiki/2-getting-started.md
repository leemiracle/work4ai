<!-- source: DeepWiki mcp.deepwiki.com · repo InternScience/GraphGen · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [webui/app.py](webui/app.py)
- [webui/base.py](webui/base.py)
- [webui/i18n.py](webui/i18n.py)
- [webui/translation.json](webui/translation.json)

</details>



This page guides users through the complete process of setting up GraphGen and running their first data generation pipeline. It covers installation methods, basic configuration requirements, and provides quick-start examples for generating various types of QA training data.

For detailed information about the overall system architecture and component interactions, see [Core Architecture](#3). For advanced customization and research baseline implementations, see [Advanced Topics](#9).

---

## Overview

GraphGen transforms input text into knowledge graph-driven QA training data through a multi-stage pipeline. The system can be accessed through three primary interfaces: a Gradio web UI ([webui/app.py]()), a command-line interface (`graphg`), or by directly invoking the Ray-based execution engine. All interfaces share the same underlying pipeline architecture but differ in how configuration is specified.

The typical workflow consists of:

1. **Installation** - Setting up the Python environment and dependencies
2. **Configuration** - Defining LLM backends and pipeline parameters  
3. **Execution** - Running the pipeline to generate training data
4. **Output** - Retrieving generated QA pairs in standard formats

---

## Installation Methods

GraphGen supports multiple installation approaches depending on your deployment needs. All methods require Python 3.10 or higher.

| Method | Use Case | Entry Point | Configuration Source | Key Dependencies |
|--------|----------|-------------|---------------------|------------------|
| **uv + source** | Development, customization | `python -m webui.app` or scripts | `.env` file + YAML configs | ray==2.53.0, gradio==5.50.0, kuzu, rocksdict |
| **PyPI** | Quick CLI usage | `graphg` command | Environment variables | Installed via `graphg` package |
| **Docker** | Isolated deployment | Port 7860 (webui/app.py) | `.env` mounted or ENV in Dockerfile | Full requirements.txt |
| **Cloud Demo** | Zero-install trial | HuggingFace/ModelScope UI | Web form parameters | Platform-managed |

**Installation tool:** GraphGen recommends [uv](https://docs.astral.sh/uv/) for dependency management. Install via:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Core dependencies** ([requirements.txt:1-44]()):
- `ray[default]==2.53.0` - Distributed execution engine
- `gradio==5.50.0` - Web UI framework
- `kuzu` - Graph database backend
- `rocksdict` - Key-value storage backend
- `openai`, `tiktoken` - LLM API clients
- `networkx`, `graspologic` - Graph algorithms
- `leidenalg`, `igraph` - Community detection

For detailed installation instructions for each method, see [Installation](#2.1).

**Sources:** [README.md:136-161](), [requirements.txt:1-44]()

---

## System Entry Points and Data Flow

The following diagram maps user-facing entry points to core execution components, showing how different interfaces converge on the Ray-based Engine.

```mermaid
graph TB
    subgraph "User_Interfaces"
        Browser["Browser<br/>localhost:7860"]
        CLICmd["Terminal<br/>graphg CLI"]
        ScriptExec["Bash<br/>generate_*.sh"]
    end
    
    subgraph "Entry_Functions"
        GradioMain["webui.app.demo.launch()<br/>line 688"]
        RunGraphGen["webui.app.run_graphgen()<br/>line 61"]
        PyPIMain["graphgen.run.main()<br/>CLI entrypoint"]
        ScriptEngine["Engine(config, operators)<br/>Direct instantiation"]
    end
    
    subgraph "Configuration_Construction"
        WebuiParams["webui.base.WebuiParams<br/>dataclass with 27 fields"]
        ConfigDict["config dict<br/>{global_params, nodes}"]
        EnvVars["os.environ<br/>SYNTHESIZER_BACKEND<br/>SYNTHESIZER_MODEL<br/>SYNTHESIZER_BASE_URL<br/>SYNTHESIZER_API_KEY"]
        YAMLFile["yaml.safe_load()<br/>examples/generate/*/config.yaml"]
    end
    
    subgraph "Ray_Initialization"
        RayInit["ray.init()<br/>Start local cluster"]
        LLMActors["LLMServiceActor.remote()<br/>Named actors:<br/>synthesizer_llm<br/>trainee_llm"]
        StorageActors["Storage actors:<br/>graph_storage<br/>kv_storage"]
    end
    
    subgraph "Engine_Core"
        EngineInit["Engine.__init__()<br/>Validates config<br/>Builds execution graph"]
        EngineExecute["Engine.execute(dataset)<br/>Applies operators via Ray Data"]
        TopoSort["Engine._topological_sort()<br/>Orders node execution"]
    end
    
    subgraph "Operator_Execution"
        OpRegistry["operators registry<br/>{read, chunk, build_kg,<br/>quiz, judge, partition,<br/>generate, evaluate}"]
        MapBatch["dataset.map_batches()<br/>Parallel execution"]
        Aggregate["dataset.aggregate()<br/>Full dataset operations"]
    end
    
    Browser --> GradioMain
    GradioMain --> RunGraphGen
    CLICmd --> PyPIMain
    ScriptExec --> ScriptEngine
    
    RunGraphGen --> WebuiParams
    RunGraphGen --> EnvVars
    WebuiParams --> ConfigDict
    
    PyPIMain --> EnvVars
    ScriptExec --> YAMLFile
    YAMLFile --> ConfigDict
    
    ConfigDict --> RayInit
    EnvVars --> RayInit
    
    RayInit --> LLMActors
    RayInit --> StorageActors
    
    ConfigDict --> EngineInit
    LLMActors --> EngineInit
    StorageActors --> EngineInit
    
    EngineInit --> TopoSort
    TopoSort --> EngineExecute
    
    EngineExecute --> OpRegistry
    OpRegistry --> MapBatch
    OpRegistry --> Aggregate
```

**Key execution paths:**

1. **Web UI**: `webui.app.demo.launch()` → User submits form → `run_graphgen(WebuiParams)` → Constructs config dict → `Engine(config, operators)` → `engine.execute(ray.data.from_items([]))`

2. **CLI**: `graphg` command → `graphgen.run.main()` → Reads env vars → Default config → `Engine(config, operators)` → `engine.execute(dataset)`

3. **Scripts**: `bash generate_*.sh` → Loads `.env` → Parses YAML config → `Engine(config, operators)` → `engine.execute(dataset)`

**Sources:** [webui/app.py:61-225](), [webui/app.py:686-688](), [webui/base.py:1-38]()

---

## Configuration Overview

GraphGen requires two categories of configuration:

### LLM Backend Configuration

GraphGen uses a dual-LLM architecture with distinct roles:

- **Synthesizer Model**: Constructs knowledge graphs and generates QA pairs (via `build_kg`, `generate` operators)
- **Trainee Model** (optional): Evaluates comprehension for knowledge gap detection (via `judge` operator)

Configuration follows the pattern `{ROLE}_BACKEND`, `{ROLE}_MODEL`, `{ROLE}_BASE_URL`, `{ROLE}_API_KEY`:

```bash
# Synthesizer (required)
SYNTHESIZER_BACKEND=openai_api
SYNTHESIZER_MODEL=gpt-4o-mini
SYNTHESIZER_BASE_URL=https://api.openai.com/v1
SYNTHESIZER_API_KEY=sk-...

# Trainee (optional, for ECE-based partitioning)
TRAINEE_BACKEND=openai_api
TRAINEE_MODEL=gpt-4o-mini
TRAINEE_BASE_URL=https://api.openai.com/v1
TRAINEE_API_KEY=sk-...

# Tokenizer (for counting)
TOKENIZER_MODEL=cl100k_base

# Rate limits (for API backends)
RPM=1000  # Requests per minute
TPM=50000 # Tokens per minute
```

**Supported backends** ([README.md:202-257]()):

| Backend | Type | Logprobs Support | Use as Trainee? | Configuration |
|---------|------|------------------|-----------------|---------------|
| `openai_api` | API | ✓ Yes | ✓ Yes | BASE_URL, API_KEY, MODEL |
| `azure_openai_api` | API | ✓ Yes | ✓ Yes | BASE_URL, API_KEY, MODEL, API_VERSION |
| `http_api` | API | ✓ Yes | ✓ Yes | BASE_URL, API_KEY, MODEL |
| `ollama_api` | API | ✗ No | ✗ No | BASE_URL, MODEL |
| `huggingface` | Local | ✓ Yes | ✓ Yes | MODEL (HF model path) |
| `sglang` | Local | ✓ Yes | ✓ Yes | MODEL, TP_SIZE, NUM_GPUS |
| `vllm` | Local | ✓ Yes | ✓ Yes | MODEL, NUM_GPUS |
| `tgi` | Local | ✓ Yes | ✓ Yes | MODEL, BASE_URL |
| `tensorrt` | Local | ✓ Yes | ✓ Yes | MODEL, ENGINE_PATH |

**Logprobs requirement:** The Trainee model must support `logprobs` (token probability extraction) for ECE calculation in the `judge` operator. Backends without logprobs support (`ollama_api`) can only be used as Synthesizer.

**Sources:** [README.md:196-257](), [webui/app.py:68-81]()

### Pipeline Configuration

Pipeline behavior is controlled through YAML configuration files with two main sections:

```yaml
global_params:
  working_dir: cache                    # Output directory
  graph_backend: kuzu                   # Graph storage: kuzu or networkx
  kv_backend: rocksdb                   # KV storage: rocksdb or json_kv

nodes:
  - id: read_files                      # Unique node identifier
    op_name: read                       # Operator type from registry
    type: source                        # Ray Data operation type
    dependencies: []                    # List of parent node IDs
    params:
      input_path: [data.jsonl]          # Operator-specific parameters
    
  - id: chunk
    op_name: chunk
    type: map_batch                     # Parallel batch processing
    dependencies: [read_files]
    execution_params:
      replicas: 1                       # Number of parallel workers
    params:
      chunk_size: 1024
      chunk_overlap: 100
```

**Node types** (Ray Data operations):
- `source` - Creates initial dataset (e.g., `read` operator)
- `map_batch` - Parallel batch transformation (e.g., `chunk`, `build_kg`, `generate`)
- `aggregate` - Full dataset aggregation (e.g., `quiz`, `partition`)

**Storage backends:**

| Backend | Type | Persistence | Use Case | Location |
|---------|------|-------------|----------|----------|
| `kuzu` | Graph | Disk (binary) | Large graphs, persistence | `{working_dir}/graph/` |
| `networkx` | Graph | Memory/GraphML | Small graphs, debugging | In-memory, saved to `.graphml` |
| `rocksdb` | KV | Disk (LSM tree) | High-performance caching | `{working_dir}/kv_storage/` |
| `json_kv` | KV | File (JSON) | Debugging, portability | `{working_dir}/kv_storage.json` |

**Configuration sources:**
- **YAML files**: `examples/generate/*/config.yaml` for script execution
- **Web UI**: `WebuiParams` (27 fields) → Dynamically constructed config dict at [webui/app.py:84-181]()
- **CLI**: Default config with env var overrides

For complete configuration details, see [Configuration](#2.2).

**Sources:** [README.md:258-279](), [webui/app.py:84-181]()

---

## Quick Start: Web Interface

The fastest way to experience GraphGen is through the Gradio web interface:

```bash
# After installation
python -m webui.app
```

The interface launches on `http://localhost:7860` with the following workflow:

**Step 1: Configure Models** ([webui/app.py:281-318]())
- Set Synthesizer URL, model name, API key
- Optionally enable Trainee model for ECE-based partitioning
- Test connection via `test_api_connection()` at [webui/test_api.py]()

**Step 2: Upload Data** ([webui/app.py:335-366]())
- Supported formats: TXT, JSON, JSONL, CSV, PDF (via MinerU)
- Real-time preview via `preview_file()` at [webui/utils.py]()
- Token counting via `count_tokens()` using specified tokenizer

**Step 3: Configure Pipeline** ([webui/app.py:368-546]())
- **Split Config**: `chunk_size` (256-4096), `chunk_overlap` (0-500)
- **Quiz Config**: `quiz_samples` (1+) if Trainee enabled
- **Partition Config**: Method selection (dfs, bfs, ece, leiden) with method-specific parameters
- **Generation Config**: Mode (atomic, aggregated, CoT, multi_hop, vqa, multi_choice, fill_in_blank, true_false) and output format (Alpaca, ShareGPT, ChatML)

**Step 4: Execute** ([webui/app.py:643-684]())
- Click "Run GraphGen" → Invokes `run_graphgen(WebuiParams)`
- Pipeline construction at [webui/app.py:84-181]()
- Engine execution: `Engine(config, operators).execute(ray.data.from_items([]))`
- Download generated JSONL file from temporary output location

**UI components:** Gradio 5.50.0 with internationalization support (English/Chinese) via [webui/i18n.py]() and [webui/translation.json]().

**Sources:** [webui/app.py:227-688](), [README.md:162-170]()

---

## Quick Start: Command Line

For programmatic usage, install from PyPI and use the CLI:

```bash
# Install package
uv pip install graphg

# Set required environment variables
export SYNTHESIZER_BACKEND=openai_api
export SYNTHESIZER_MODEL=gpt-4o-mini
export SYNTHESIZER_BASE_URL=https://api.openai.com/v1
export SYNTHESIZER_API_KEY=sk-...

# Optional: Configure Trainee model for ECE partitioning
export TRAINEE_BACKEND=openai_api
export TRAINEE_MODEL=gpt-4o-mini
export TRAINEE_BASE_URL=https://api.openai.com/v1
export TRAINEE_API_KEY=sk-...

# Optional: Set tokenizer
export TOKENIZER_MODEL=cl100k_base

# Execute with output directory
graphg --output_dir cache
```

**CLI behavior:**
- Entry point defined in `setup.py` console_scripts: `graphg = graphgen.run:main`
- Reads all `SYNTHESIZER_*` and `TRAINEE_*` environment variables
- Applies default pipeline configuration (read → chunk → build_kg → partition → generate)
- Output written to `{output_dir}/output/qa_pairs_{timestamp}.jsonl`

**CLI options:**
- `--output_dir`: Working directory for pipeline execution (default: `./cache`)
- Additional options documented in `graphgen.run.main()` function

**Sources:** [README.md:172-187]()

---

## Quick Start: Script Execution

For full control over pipeline configuration, run generation scripts with YAML configs:

```bash
# Clone repository
git clone --depth=1 https://github.com/open-sciencelab/GraphGen
cd GraphGen

# Create virtual environment
uv venv --python 3.10
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Install dependencies
uv pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with LLM credentials (see example below)
```

**Example .env configuration** ([README.md:196-257]()):
```bash
# Tokenizer
TOKENIZER_MODEL=cl100k_base

# Synthesizer (required)
SYNTHESIZER_BACKEND=openai_api
SYNTHESIZER_MODEL=gpt-4o-mini
SYNTHESIZER_BASE_URL=https://api.openai.com/v1
SYNTHESIZER_API_KEY=sk-...

# Trainee (optional, enables ECE partitioning)
TRAINEE_BACKEND=openai_api
TRAINEE_MODEL=gpt-4o-mini
TRAINEE_BASE_URL=https://api.openai.com/v1
TRAINEE_API_KEY=sk-...

# Rate limits
RPM=1000
TPM=50000
```

**Run generation scripts** ([README.md:283-295]()):
```bash
# Aggregated QA (complex multi-fact questions)
bash examples/generate/generate_aggregated_qa/generate_aggregated.sh

# Atomic QA (single-fact questions)
bash examples/generate/generate_atomic_qa/generate_atomic.sh

# Chain-of-Thought QA (step-by-step reasoning)
bash examples/generate/generate_cot_qa/generate_cot.sh

# Multi-hop QA (graph traversal reasoning)
bash examples/generate/generate_multi_hop_qa/generate_multi_hop.sh

# Visual QA (image + text questions)
bash examples/generate/generate_vqa/generate_vqa.sh

# Educational assessment formats
bash examples/generate/generate_multi_choice_qa/generate_multi_choice.sh
bash examples/generate/generate_fill_in_blank_qa/generate_fill_in_blank.sh
bash examples/generate/generate_true_false_qa/generate_true_false.sh
```

**Generation modes:**

| Mode | Script Location | Generator Class | Output Format | Use Case |
|------|----------------|-----------------|---------------|----------|
| `atomic` | `examples/generate/generate_atomic_qa/` | `AtomicGenerator` | Single-fact QA | Basic knowledge coverage |
| `aggregated` | `examples/generate/generate_aggregated_qa/` | `AggregatedGenerator` | Multi-fact QA | Complex reasoning |
| `cot` | `examples/generate/generate_cot_qa/` | `CoTGenerator` | Reasoning steps | Step-by-step logic |
| `multi_hop` | `examples/generate/generate_multi_hop_qa/` | `MultiHopGenerator` | Relational QA | Graph traversal |
| `vqa` | `examples/generate/generate_vqa/` | `VQAGenerator` | Image QA | Vision-language |
| `multi_choice` | `examples/generate/generate_multi_choice_qa/` | `MultiChoiceGenerator` | MCQ format | Single-answer assessment |
| `multi_answer` | `examples/generate/generate_multi_answer_qa/` | `MultiAnswerGenerator` | Multiple correct | Multi-answer assessment |
| `fill_in_blank` | `examples/generate/generate_fill_in_blank_qa/` | `FillInBlankGenerator` | Cloze test | Fill-in format |
| `true_false` | `examples/generate/generate_true_false_qa/` | `TrueFalseGenerator` | Binary choice | True/false judgment |

Each script loads a YAML configuration from its directory (e.g., `examples/generate/generate_aggregated_qa/aggregated_config.yaml`) that specifies the complete pipeline DAG including input paths, operator parameters, and execution settings.

For detailed walkthrough of each generation mode, see [Quick Start Examples](#2.3).

**Sources:** [README.md:189-295]()

---

## Configuration to Execution Flow

The following diagram shows how configuration parameters flow from user input through initialization to operator execution:

```mermaid
graph TB
    subgraph "Config_Sources"
        DotEnv[".env<br/>load_dotenv()"]
        YAMLConfig["YAML<br/>examples/generate/*/config.yaml"]
        UIInput["WebuiParams<br/>27 dataclass fields"]
    end
    
    subgraph "Environment_Setup"
        EnvVars["os.environ<br/>SYNTHESIZER_BACKEND<br/>SYNTHESIZER_MODEL<br/>SYNTHESIZER_BASE_URL<br/>SYNTHESIZER_API_KEY<br/>TRAINEE_*"]
        ConfigDict["config = {<br/>  global_params: {...},<br/>  nodes: [...]<br/>}"]
    end
    
    subgraph "Ray_Cluster_Init"
        RayInit["ray.init()<br/>address='auto' or local"]
        ActorDeploy["Named actor creation:<br/>ray.get_actor(name)<br/>or Actor.remote()"]
    end
    
    subgraph "LLM_Initialization"
        InitLLMFunc["init_llm(role='synthesizer')<br/>init_llm(role='trainee')"]
        LLMActorCreate["LLMServiceActor.options(<br/>  name='synthesizer_llm'<br/>).remote(wrapper)"]
        ProxyReturn["LLMServiceProxy<br/>(wraps actor handle)"]
    end
    
    subgraph "Storage_Initialization"
        CreateStorage["create_storage(<br/>  backend='kuzu',<br/>  working_dir='cache'<br/>)"]
        GraphActor["GraphStorageActor.options(<br/>  name='graph_storage'<br/>).remote(storage)"]
        KVActor["KVStorageActor.options(<br/>  name='kv_storage'<br/>).remote(storage)"]
    end
    
    subgraph "Engine_Creation"
        EngineInit["Engine.__init__(<br/>  config=config,<br/>  operators=operators<br/>)"]
        ValidateConfig["Validate node specs:<br/>- Required fields<br/>- Valid op_names<br/>- Type correctness"]
        BuildGraph["Build execution graph:<br/>node_id -> dependencies"]
        TopoSort["_topological_sort()<br/>Returns ordered node list"]
    end
    
    subgraph "Pipeline_Execution"
        ExecuteMethod["Engine.execute(<br/>  dataset=ray.data.from_items([]),<br/>  output_dir='cache'<br/>)"]
        ProcessNodes["For node in sorted_nodes:<br/>  Get operator from registry<br/>  Apply based on type"]
        MapBatches["type='map_batch':<br/>dataset.map_batches(<br/>  operator, batch_size=N<br/>)"]
        AggregateOp["type='aggregate':<br/>dataset = operator(<br/>  dataset.take_all()<br/>)"]
        SaveOutput["if node.save_output:<br/>Save to output_dir"]
    end
    
    DotEnv --> EnvVars
    YAMLConfig --> ConfigDict
    UIInput --> EnvVars
    UIInput --> ConfigDict
    
    EnvVars --> RayInit
    ConfigDict --> RayInit
    
    RayInit --> ActorDeploy
    ActorDeploy --> InitLLMFunc
    ActorDeploy --> CreateStorage
    
    InitLLMFunc --> LLMActorCreate
    LLMActorCreate --> ProxyReturn
    
    CreateStorage --> GraphActor
    CreateStorage --> KVActor
    
    ConfigDict --> EngineInit
    ProxyReturn --> EngineInit
    GraphActor --> EngineInit
    KVActor --> EngineInit
    
    EngineInit --> ValidateConfig
    ValidateConfig --> BuildGraph
    BuildGraph --> TopoSort
    
    TopoSort --> ExecuteMethod
    ExecuteMethod --> ProcessNodes
    ProcessNodes --> MapBatches
    ProcessNodes --> AggregateOp
    MapBatches --> SaveOutput
    AggregateOp --> SaveOutput
```

**Configuration paths:**

1. **Web UI** ([webui/app.py:61-215]()):
   - User submits form → `WebuiParams` populated
   - `run_graphgen()` sets env vars at lines 68-81
   - Constructs `config` dict with `nodes` list at lines 84-181
   - Calls `Engine(config, operators).execute()`

2. **CLI** (`graphg` command):
   - Env vars already set by user
   - `graphgen.run.main()` creates default config
   - Calls `Engine(config, operators).execute()`

3. **Scripts** (`.sh` files):
   - `.env` loaded via `dotenv.load_dotenv()`
   - YAML parsed via `yaml.safe_load()`
   - Calls `Engine(config, operators).execute()`

**Key classes/functions:**
- `init_llm()` at [graphgen/common/init_llm.py]() - Returns `LLMServiceProxy` wrapping Ray actor
- `create_storage()` at [graphgen/common/init_storage.py]() - Returns storage actor handles
- `Engine.__init__()` - Validates config, builds dependency graph
- `Engine._topological_sort()` - Orders nodes by dependencies
- `Engine.execute()` - Applies operators via Ray Data

**Sources:** [webui/app.py:61-215]()

---

## Output Formats

Generated QA pairs are saved in JSONL format with configurable schema. Format conversion occurs in the `generate` operator based on the `data_format` parameter.

**Format specifications:**

| Format | Structure | SFT Framework | Example |
|--------|-----------|---------------|---------|
| **Alpaca** | `{"instruction": str, "input": str, "output": str}` | LLaMA-Factory, xtuner | `{"instruction": "What is photosynthesis?", "input": "", "output": "Photosynthesis is..."}` |
| **ShareGPT** | `{"conversations": [{"from": "human"\|"gpt", "value": str}]}` | LLaMA-Factory, FastChat | `{"conversations": [{"from": "human", "value": "What is...?"}, {"from": "gpt", "value": "..."}]}` |
| **ChatML** | `{"messages": [{"role": "user"\|"assistant", "content": str}]}` | OpenAI API fine-tuning | `{"messages": [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}` |

**Configuration:**
- Web UI: Select from dropdown at [webui/app.py:540-546]()
- YAML: Set `params.data_format` in `generate` node
- Default: Alpaca format

**Output directory structure:**
```
{working_dir}/                              # Specified in global_params.working_dir
├── output/
│   └── qa_pairs_{timestamp}.jsonl          # Generated QA pairs
├── graph/                                   # Graph backend storage
│   ├── kuzu_db/                            # Kuzu database files (if backend=kuzu)
│   └── graph_{timestamp}.graphml           # GraphML export (if backend=networkx)
├── kv_storage/                              # KV backend storage
│   ├── rocksdb_db/                         # RocksDB files (if backend=rocksdb)
│   └── kv_storage.json                     # JSON file (if backend=json_kv)
└── logs/
    └── pipeline_{timestamp}.log            # Execution logs
```

**Output location:**
- Web UI: Returns temporary file for download, cleanup at [webui/app.py:198-224]()
- CLI/Scripts: Written to `{output_dir}/output/` directory
- File naming: `qa_pairs_{timestamp}.jsonl` with ISO 8601 timestamp

**Post-processing:** Generated JSONL files are ready for use with:
- [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) - Alpaca or ShareGPT format
- [xtuner](https://github.com/InternLM/xtuner) - Alpaca format
- OpenAI Fine-tuning API - ChatML format

**Sources:** [webui/app.py:158-170](), [webui/app.py:540-546](), [README.md:61-61](), [README.md:297-300]()

---

## Next Steps

After completing basic setup:

- **[Installation](#2.1)** - Detailed installation procedures for each method
- **[Configuration](#2.2)** - Complete reference for environment variables and YAML parameters
- **[Quick Start Examples](#2.3)** - Step-by-step tutorials for each generation mode
- **[Data Processing Pipeline](#4)** - Deep dive into each pipeline stage
- **[LLM Integration](#5)** - Backend configuration and model selection

For troubleshooting common issues, see the [FAQ](https://github.com/open-sciencelab/GraphGen/issues/10) or open an [issue](https://github.com/open-sciencelab/GraphGen/issues).

**Sources:** [README.md:1-349](), [webui/app.py:1-670]()

---

