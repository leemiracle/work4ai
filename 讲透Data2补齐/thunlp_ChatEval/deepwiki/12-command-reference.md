<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ChatEval · page 12 Command Reference · fetched 2026-11-22 -->

# Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FastChat/docs/commands/data_cleaning.md](FastChat/docs/commands/data_cleaning.md)
- [FastChat/docs/commands/leaderboard.md](FastChat/docs/commands/leaderboard.md)
- [FastChat/docs/commands/local_cluster.md](FastChat/docs/commands/local_cluster.md)
- [FastChat/docs/commands/test_process.md](FastChat/docs/commands/test_process.md)
- [FastChat/docs/commands/webserver.md](FastChat/docs/commands/webserver.md)

</details>



This document provides a comprehensive quick reference for all command-line interface (CLI) commands available in FastChat. Commands are organized by functional area for easy lookup.

For detailed explanations of the underlying architecture, see [Core Architecture](#3). For API endpoints and programmatic interfaces, see [API Reference](#8).

## Command Organization

FastChat provides CLI commands through Python module execution using the `-m` flag. Commands fall into several functional categories:

```mermaid
graph TB
    subgraph "Core Serving Commands"
        Controller["fastchat.serve.controller"]
        ModelWorker["fastchat.serve.model_worker"]
        VLLMWorker["fastchat.serve.vllm_worker"]
        MultiWorker["fastchat.serve.multi_model_worker"]
        APIServer["fastchat.serve.openai_api_server"]
        GradioWeb["fastchat.serve.gradio_web_server"]
        GradioMulti["fastchat.serve.gradio_web_server_multi"]
    end
    
    subgraph "Data Processing Commands"
        CleanShareGPT["fastchat.data.clean_sharegpt"]
        OptionalClean["fastchat.data.optional_clean"]
        SplitConv["fastchat.data.split_long_conversation"]
    end
    
    subgraph "Evaluation Commands"
        CleanBattle["fastchat.serve.monitor.clean_battle_data"]
        ELOAnalysis["fastchat.serve.monitor.elo_analysis"]
        TestMessage["fastchat.serve.test_message"]
    end
    
    subgraph "Management Commands"
        RegisterWorker["fastchat.serve.register_worker"]
        CLI["fastchat.serve.cli"]
    end
    
    subgraph "Invocation Pattern"
        PyModule["python3 -m MODULE_NAME [ARGS]"]
    end
    
    PyModule -.->|executes| Controller
    PyModule -.->|executes| ModelWorker
    PyModule -.->|executes| VLLMWorker
    PyModule -.->|executes| CleanShareGPT
    PyModule -.->|executes| TestMessage
```

**Sources:** [FastChat/docs/commands/local_cluster.md](), [FastChat/docs/commands/test_process.md](), [FastChat/docs/commands/data_cleaning.md]()

---

## Core Serving Commands

These commands start the fundamental distributed serving infrastructure. Services must be started in order: controller first, then workers, then frontend interfaces.

### Controller

The controller acts as the central registry and load balancer for all model workers.

**Command:**
```bash
python3 -m fastchat.serve.controller [OPTIONS]
```

**Common Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--host` | Bind address | `localhost` |
| `--port` | Port number | `21001` |
| `--dispatch-method` | Worker selection strategy | `lottery` |

**Examples:**
```bash
# Basic controller on localhost
python3 -m fastchat.serve.controller

# Controller accessible from network
python3 -m fastchat.serve.controller --host 0.0.0.0 --port 10002
```

**Sources:** [FastChat/docs/commands/local_cluster.md:4](), [FastChat/docs/commands/webserver.md:21]()

---

### Model Worker (Standard)

Standard model worker using Hugging Face Transformers for model inference.

**Command:**
```bash
python3 -m fastchat.serve.model_worker [OPTIONS]
```

**Key Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model-path` | Path or HF model ID | Yes |
| `--model-name` | Name for registration | No (auto-detected) |
| `--controller` | Controller URL | No (uses default) |
| `--host` | Worker bind address | No |
| `--port` | Worker port | No |
| `--worker` / `--worker-address` | Worker public URL | Yes for multi-node |
| `--num-gpus` | Number of GPUs to use | No (default: 1) |

**Examples:**
```bash
# Single GPU worker
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --controller http://localhost:21001 \
  --port 31000 \
  --worker http://localhost:31000

# Multi-GPU worker
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/vicuna-13b \
  --num-gpus 2 \
  --port 30004 \
  --worker http://localhost:30004

# Worker in distributed cluster
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000
```

**Sources:** [FastChat/docs/commands/test_process.md:24-27](), [FastChat/docs/commands/local_cluster.md:32]()

---

### vLLM Worker

High-performance worker using vLLM engine with continuous batching and PagedAttention.

**Command:**
```bash
python3 -m fastchat.serve.vllm_worker [OPTIONS]
```

**Key Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model-path` | Path or HF model ID | Yes |
| `--model-name` | Name for registration | Yes |
| `--controller` | Controller URL | Yes |
| `--host` | Worker bind address | No |
| `--port` | Worker port | No |
| `--worker-address` | Worker public URL | Yes for multi-node |
| `--num-gpus` | Number of GPUs | No (default: 1) |
| `--tokenizer` | Override tokenizer path | No |

**Examples:**
```bash
# Single GPU vLLM worker
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000

# Multi-GPU vLLM worker with custom tokenizer
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# Large model with tensor parallelism
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2
```

**Sources:** [FastChat/docs/commands/local_cluster.md:6-10](), [FastChat/docs/commands/local_cluster.md:15-18]()

---

### Multi-Model Worker

Worker that serves multiple models on a single GPU, optimized for PEFT adapters with shared base weights.

**Command:**
```bash
python3 -m fastchat.serve.multi_model_worker [OPTIONS]
```

**Key Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model-path` (multiple) | Paths to models (repeatable) | Yes |
| `--model-name` (multiple) | Names for models (repeatable) | Yes |
| `--controller` | Controller URL | Yes |
| `--limit` | Max concurrent requests per model | No |
| `--worker` | Worker public URL | Yes |

**Environment Variables:**
- `PEFT_SHARE_BASE_WEIGHTS=true` - Enable base weight sharing for PEFT models

**Examples:**
```bash
# Multiple distinct models
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker http://$(hostname):31002 \
  --limit 4

# PEFT models with shared base weights
PEFT_SHARE_BASE_WEIGHTS=true python3 -m fastchat.serve.multi_model_worker \
  --model-path SurfaceData/dummy_pythia160m_lora16_peft_chat \
  --model-path SurfaceData/dummy_pythia160m_lora8_peft_chat
```

**Sources:** [FastChat/docs/commands/local_cluster.md:29-32](), [FastChat/docs/commands/test_process.md:48-51]()

---

### OpenAI-Compatible API Server

RESTful API server providing OpenAI-compatible endpoints for chat completions, completions, and embeddings.

**Command:**
```bash
python3 -m fastchat.serve.openai_api_server [OPTIONS]
```

**Key Options:**

| Option | Description | Default |
|--------|-------------|---------|
| `--controller-address` | Controller URL | `http://localhost:21001` |
| `--host` | API server bind address | `localhost` |
| `--port` | API server port | `8000` |

**Example:**
```bash
python3 -m fastchat.serve.openai_api_server \
  --controller-address http://localhost:21001 \
  --host 0.0.0.0 \
  --port 8000
```

For detailed API endpoint documentation, see [OpenAI-Compatible API](#8.1).

**Sources:** Inferred from architecture documentation

---

### Gradio Web Server

Interactive web UI for single-model chat interface.

**Command:**
```bash
python3 -m fastchat.serve.gradio_web_server [OPTIONS]
```

**Key Options:**

| Option | Description |
|--------|-------------|
| `--controller-url` | Controller URL |
| `--model-list-mode` | Model selection mode |
| `--share` | Create public Gradio link |
| `--moderate` | Enable content moderation |

**Sources:** Architecture inference

---

### Gradio Multi-Model Web Server

Advanced web UI supporting Chatbot Arena, multiple models, and anonymous battles.

**Command:**
```bash
python3 -m fastchat.serve.gradio_web_server_multi [OPTIONS]
```

**Key Options:**

| Option | Description |
|--------|-------------|
| `--controller` | Controller URL |
| `--concurrency` | Max concurrent requests |
| `--add-chatgpt` | Add ChatGPT integration |
| `--add-claude` | Add Claude integration |
| `--add-palm` | Add PaLM integration |
| `--anony-only` | Anonymous mode only |
| `--elo` | Path to ELO results file |
| `--leaderboard-table-file` | Path to leaderboard CSV |

**Environment Variables Required:**
- `OPENAI_API_KEY` - For ChatGPT integration
- `ANTHROPIC_API_KEY` - For Claude integration

**Example:**
```bash
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...

python3 -m fastchat.serve.gradio_web_server_multi \
  --controller http://localhost:21001 \
  --concurrency 10 \
  --add-chatgpt \
  --add-claude \
  --add-palm \
  --anony-only \
  --elo ~/elo_results/elo_results_20230619.pkl \
  --leaderboard-table-file ~/elo_results/leaderboard_table_20230619.csv
```

**Sources:** [FastChat/docs/commands/webserver.md:30]()

---

### Command-Line Interface (CLI)

Interactive command-line chat interface for single-model conversations.

**Command:**
```bash
python3 -m fastchat.serve.cli [OPTIONS]
```

**Key Options:**

| Option | Description |
|--------|-------------|
| `--model-path` | Path or HF model ID |
| `--device` | Device (cpu/cuda/mps) |
| `--num-gpus` | Number of GPUs |
| `--load-8bit` | Use 8-bit quantization |
| `--conv-template` | Conversation template name |

For detailed CLI usage, see [Quick Start - CLI](#2.2).

**Sources:** Architecture inference

---

## Service Startup Sequence

The following diagram shows the typical order and dependencies for starting FastChat services:

```mermaid
graph TB
    Start["Start Deployment"]
    
    Controller["1. Start Controller<br/>python3 -m fastchat.serve.controller"]
    
    Workers["2. Start Workers<br/>(Standard/vLLM/Multi-Model)"]
    
    subgraph "Worker Registration"
        W1["Worker sends heartbeat"]
        W2["Controller registers worker"]
        W3["Worker available in registry"]
    end
    
    Verify["3. Verify Registration<br/>python3 -m fastchat.serve.test_message"]
    
    Frontend["4. Start Frontend<br/>(API Server or Web UI)"]
    
    subgraph "Frontend Options"
        API["OpenAI API Server<br/>fastchat.serve.openai_api_server"]
        WebSingle["Gradio Web Server<br/>fastchat.serve.gradio_web_server"]
        WebMulti["Gradio Multi-Model Server<br/>fastchat.serve.gradio_web_server_multi"]
    end
    
    Ready["System Ready"]
    
    Start --> Controller
    Controller --> Workers
    Workers --> W1
    W1 --> W2
    W2 --> W3
    W3 --> Verify
    Verify --> Frontend
    Frontend --> API
    Frontend --> WebSingle
    Frontend --> WebMulti
    API --> Ready
    WebSingle --> Ready
    WebMulti --> Ready
```

**Sources:** [FastChat/docs/commands/webserver.md:18-30](), [FastChat/docs/commands/test_process.md:20-39]()

---

## Data Processing Commands

Commands for preparing training data from raw sources like ShareGPT.

### Clean ShareGPT Data

Converts HTML-formatted ShareGPT data to clean markdown format.

**Command:**
```bash
python3 -m fastchat.data.clean_sharegpt [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--in` | Input JSON file | Yes |
| `--out` | Output JSON file | Yes |

**Prerequisites:**
```bash
pip3 install bs4 markdownify
```

**Example:**
```bash
python3 -m fastchat.data.clean_sharegpt \
  --in sharegpt_html.json \
  --out sharegpt_clean.json
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:12]()

---

### Optional Language Cleaning

Filters conversations by language, keeping or removing specific languages.

**Command:**
```bash
python3 -m fastchat.data.optional_clean [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--in` | Input JSON file | Yes |
| `--out` | Output JSON file | Yes |
| `--keep-lang` | Language codes to keep | No |
| `--skip-lang` | Language codes to skip | No |

**Prerequisites:**
```bash
pip3 install polyglot pyicu pycld2
```

**Example:**
```bash
python3 -m fastchat.data.optional_clean \
  --in sharegpt_clean.json \
  --out sharegpt_clean_lang.json \
  --skip-lang SOME_LANGUAGE_CODE
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:15]()

---

### Split Long Conversations

Segments conversations that exceed the model's maximum context length.

**Command:**
```bash
python3 -m fastchat.data.split_long_conversation [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--in` | Input JSON file | Yes |
| `--out` | Output JSON file | Yes |
| `--model-name` | Model path for tokenizer | Yes |

**Example:**
```bash
python3 -m fastchat.data.split_long_conversation \
  --in sharegpt_clean_lang.json \
  --out sharegpt_clean_lang_split.json \
  --model-name /home/ubuntu/model_weights/llama-7b/
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:18]()

---

### Complete Data Cleaning Pipeline

The typical data processing workflow follows this sequence:

```mermaid
graph LR
    Raw["Raw ShareGPT<br/>sharegpt_html.json<br/>(HTML format)"]
    
    Clean1["fastchat.data.clean_sharegpt<br/>HTML → Markdown"]
    
    Clean2["fastchat.data.optional_clean<br/>Language filtering"]
    
    Split["fastchat.data.split_long_conversation<br/>Segment long dialogs"]
    
    Final["Training Data<br/>sharegpt_clean_lang_split.json<br/>(Ready for fine-tuning)"]
    
    Raw -->|"--in/--out"| Clean1
    Clean1 -->|"--in/--out"| Clean2
    Clean2 -->|"--in/--out"| Split
    Split -->|"--in/--out"| Final
```

**Sources:** [FastChat/docs/commands/data_cleaning.md:10-19]()

---

## Evaluation & Leaderboard Commands

Commands for managing Chatbot Arena data and generating ELO rankings.

### Download Battle Logs

Downloads battle logs from Google Cloud Storage.

**Command:**
```bash
gsutil -m rsync -r gs://fastchat_logs ~/fastchat_logs/
```

**Prerequisites:**
- Google Cloud SDK (`gcloud`) installed
- Appropriate GCS credentials configured

**Sources:** [FastChat/docs/commands/leaderboard.md:3]()

---

### Clean Battle Data

Processes raw battle logs into clean format for analysis.

**Command:**
```bash
python3 clean_battle_data.py
```

**Working Directory:**
```bash
cd ~/FastChat/fastchat/serve/monitor
```

**Output:**
Produces cleaned JSON file: `clean_battle_YYYYMMDD.json`

**Sources:** [FastChat/docs/commands/leaderboard.md:7-9]()

---

### ELO Analysis

Computes ELO ratings from cleaned battle data using Bradley-Terry model.

**Command:**
```bash
python3 elo_analysis.py [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--clean-battle-file` | Cleaned battle data JSON | Yes |

**Working Directory:**
```bash
cd ~/FastChat/fastchat/serve/monitor
```

**Example:**
```bash
python3 elo_analysis.py --clean-battle-file clean_battle_20230523.json
```

**Output:**
Generates `elo_results_YYYYMMDD.pkl` file containing ELO ratings.

**Sources:** [FastChat/docs/commands/leaderboard.md:13-14]()

---

### Leaderboard Generation Pipeline

```mermaid
graph LR
    GCS["Google Cloud Storage<br/>gs://fastchat_logs"]
    
    Download["gsutil -m rsync -r"]
    
    Local["~/fastchat_logs/<br/>(Local battle logs)"]
    
    Clean["clean_battle_data.py<br/>Data cleaning"]
    
    CleanJSON["clean_battle_YYYYMMDD.json<br/>(Cleaned battles)"]
    
    ELO["elo_analysis.py<br/>Bradley-Terry model"]
    
    Results["elo_results_YYYYMMDD.pkl<br/>(ELO ratings)"]
    
    Leaderboard["leaderboard_table_YYYYMMDD.csv<br/>(Public rankings)"]
    
    GCS -->|download| Download
    Download --> Local
    Local --> Clean
    Clean --> CleanJSON
    CleanJSON -->|"--clean-battle-file"| ELO
    ELO --> Results
    Results --> Leaderboard
```

**Sources:** [FastChat/docs/commands/leaderboard.md]()

---

## Testing & Validation Commands

Commands for validating FastChat installations and testing different serving modes.

### Test Message

Sends a test message to verify worker registration and model availability.

**Command:**
```bash
python3 -m fastchat.serve.test_message [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--model` | Model name to test | Yes |
| `--controller` | Controller URL | Yes |

**Example:**
```bash
python3 -m fastchat.serve.test_message \
  --model vicuna-13b \
  --controller http://localhost:10002
```

**Sources:** [FastChat/docs/commands/local_cluster.md:37](), [FastChat/docs/commands/webserver.md:23]()

---

### Test CLI Inference

Runs automated tests for CLI inference functionality.

**Command:**
```bash
python3 test_cli.py
```

**Working Directory:**
Tests should be run from the repository root or test directory.

**Sources:** [FastChat/docs/commands/test_process.md:4]()

---

### Test OpenAI API Server

Validates OpenAI-compatible API endpoints.

**Step 1: Launch Test Server**
```bash
python3 launch_openai_api_test_server.py
```

**Step 2: Run API Tests**
```bash
python3 test_openai_api.py
```

**Sources:** [FastChat/docs/commands/test_process.md:10-14]()

---

### Test GUI Serving

Comprehensive test setup for multi-model web UI serving.

**Step 1: Start Controller**
```bash
python3 -m fastchat.serve.controller
```

**Step 2: Start Multiple Workers**
```bash
# Worker 1: Koala-13B on GPUs 0,1
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/koala-13b \
  --num-gpus 2 \
  --port 30000 \
  --worker http://localhost:30000

# Worker 2: Alpaca-13B on GPUs 2,3
CUDA_VISIBLE_DEVICES=2,3 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/alpaca-13b \
  --num-gpus 2 \
  --port 30002 \
  --worker http://localhost:30002

# Worker 3: Vicuna-13B on GPUs 4,5
CUDA_VISIBLE_DEVICES=4,5 python3 -m fastchat.serve.model_worker \
  --model-path ~/model_weights/vicuna-13b \
  --port 30004 \
  --worker http://localhost:30004 \
  --num-gpus 2

# Worker 4: OA Pythia-12B on GPUs 6,7
CUDA_VISIBLE_DEVICES=6,7 python3 -m fastchat.serve.model_worker \
  --model-path OpenAssistant/oasst-sft-1-pythia-12b \
  --port 30006 \
  --worker http://localhost:30006 \
  --num-gpus 2
```

**Step 3: Launch Web UI**
```bash
python3 -m fastchat.serve.gradio_web_server_multi
```

**Sources:** [FastChat/docs/commands/test_process.md:20-39]()

---

### Test PEFT Serving

Tests Parameter-Efficient Fine-Tuning model serving with shared base weights.

**Step 1: Start Controller**
```bash
python3 -m fastchat.serve.controller
```

**Step 2: Start Multi-Model Worker with PEFT**
```bash
PEFT_SHARE_BASE_WEIGHTS=true python3 -m fastchat.serve.multi_model_worker \
  --model-path SurfaceData/dummy_pythia160m_lora16_peft_chat \
  --model-path SurfaceData/dummy_pythia160m_lora8_peft_chat
```

**Sources:** [FastChat/docs/commands/test_process.md:43-51]()

---

## Worker Management Commands

Commands for managing worker registration and configuration.

### Register Worker

Manually registers a worker with the controller.

**Command:**
```bash
python3 -m fastchat.serve.register_worker [OPTIONS]
```

**Options:**

| Option | Description | Required |
|--------|-------------|----------|
| `--controller` | Controller URL | Yes |
| `--worker-name` | Worker URL to register | Yes |

**Example:**
```bash
python3 -m fastchat.serve.register_worker \
  --controller http://localhost:21001 \
  --worker-name https://worker-hostname:31000
```

**Use Case:**
Manual worker registration is typically used for external workers that cannot auto-register or for testing worker discovery mechanisms.

**Sources:** [FastChat/docs/commands/webserver.md:22]()

---

## Multi-Node Cluster Deployment

Complete example of deploying FastChat across multiple GPU nodes.

### Example 4-Node Cluster Configuration

```mermaid
graph TB
    subgraph "Node 1 - Control Plane"
        Controller["fastchat.serve.controller<br/>Port 10002"]
        V13b_1["vLLM: vicuna-13b<br/>GPU 0, Port 31000"]
        V13b_2["vLLM: vicuna-13b<br/>GPU 1, Port 31001"]
        V33b["vLLM: vicuna-33b<br/>GPUs 2-3, Port 31002"]
    end
    
    subgraph "Node 2 - LLaMA Models"
        L2_13b_1["vLLM: llama-2-13b-chat<br/>GPU 0, Port 31000"]
        L2_13b_2["vLLM: llama-2-13b-chat<br/>GPU 1, Port 31001"]
        L2_7b["vLLM: llama-2-7b-chat<br/>GPU 2, Port 31002"]
        Wizard["vLLM: wizardlm-13b<br/>GPU 3, Port 31003"]
    end
    
    subgraph "Node 3 - Large Models"
        MPT30["vLLM: mpt-30b-chat<br/>GPUs 0-1, Port 31000"]
        Guanaco["vLLM: guanaco-33b<br/>GPUs 2-3, Port 31002"]
    end
    
    subgraph "Node 4 - Multi-Model"
        Multi1["Multi: RWKV-14B + fastchat-t5<br/>GPU 0, Port 31000"]
        Multi2["Multi: oasst-pythia + mpt-7b<br/>GPU 1, Port 31001"]
        Multi3["Multi: vicuna-7b + chatglm-6b<br/>GPU 2, Port 31002"]
        Alpaca["vLLM: alpaca-13b<br/>GPU 3, Port 31003"]
    end
    
    V13b_1 -.->|registers| Controller
    V13b_2 -.->|registers| Controller
    V33b -.->|registers| Controller
    L2_13b_1 -.->|registers| Controller
    L2_13b_2 -.->|registers| Controller
    L2_7b -.->|registers| Controller
    Wizard -.->|registers| Controller
    MPT30 -.->|registers| Controller
    Guanaco -.->|registers| Controller
    Multi1 -.->|registers| Controller
    Multi2 -.->|registers| Controller
    Multi3 -.->|registers| Controller
    Alpaca -.->|registers| Controller
```

### Node 1: Control Plane + Vicuna Models

```bash
# Controller
python3 -m fastchat.serve.controller \
  --host 0.0.0.0 \
  --port 10002

# Vicuna-13B workers (single GPU each)
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --model-name vicuna-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31001 \
  --worker-address http://$(hostname):31001

# Vicuna-33B (tensor parallel across 2 GPUs)
CUDA_VISIBLE_DEVICES=2,3 ray start --head
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2
```

### Node 2: LLaMA 2 Family

```bash
# LLaMA 2 13B workers with custom tokenizer
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-13b-chat-hf \
  --model-name llama-2-13b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31001 \
  --worker-address http://$(hostname):31001 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# LLaMA 2 7B worker
CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.vllm_worker \
  --model-path meta-llama/Llama-2-7b-chat-hf \
  --model-name llama-2-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --tokenizer meta-llama/Llama-2-7b-chat-hf

# WizardLM worker
CUDA_VISIBLE_DEVICES=3 python3 -m fastchat.serve.vllm_worker \
  --model-path WizardLM/WizardLM-13B-V1.1 \
  --model-name wizardlm-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31003 \
  --worker-address http://$(hostname):31003
```

### Node 3: Large Models with Tensor Parallelism

```bash
# MPT-30B (tensor parallel)
python3 -m fastchat.serve.vllm_worker \
  --model-path mosaicml/mpt-30b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000 \
  --num-gpus 2

# Guanaco-33B (tensor parallel, custom tokenizer)
python3 -m fastchat.serve.vllm_worker \
  --model-path timdettmers/guanaco-33b-merged \
  --model-name guanaco-33b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker-address http://$(hostname):31002 \
  --num-gpus 2 \
  --tokenizer hf-internal-testing/llama-tokenizer
```

### Node 4: Multi-Model Workers

```bash
# Multi-model worker 1: RWKV + FastChat-T5
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path ~/model_weights/RWKV-4-Raven-14B-v12-Eng98%25-Other2%25-20230523-ctx8192.pth \
  --model-name RWKV-4-Raven-14B \
  --model-path lmsys/fastchat-t5-3b-v1.0 \
  --model-name fastchat-t5-3b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker http://$(hostname):31000 \
  --limit 4

# Multi-model worker 2: OA Pythia + MPT-7B
CUDA_VISIBLE_DEVICES=1 python3 -m fastchat.serve.multi_model_worker \
  --model-path OpenAssistant/oasst-sft-4-pythia-12b-epoch-3.5 \
  --model-name oasst-pythia-12b \
  --model-path mosaicml/mpt-7b-chat \
  --model-name mpt-7b-chat \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31001 \
  --worker http://$(hostname):31001 \
  --limit 4

# Multi-model worker 3: Vicuna-7B + ChatGLM-6B
CUDA_VISIBLE_DEVICES=2 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31002 \
  --worker http://$(hostname):31002 \
  --limit 4

# Standard worker for Alpaca
CUDA_VISIBLE_DEVICES=3 python3 -m fastchat.serve.vllm_worker \
  --model-path ~/model_weights/alpaca-13b \
  --controller http://node-01:10002 \
  --host 0.0.0.0 \
  --port 31003 \
  --worker-address http://$(hostname):31003
```

**Sources:** [FastChat/docs/commands/local_cluster.md]()

---

## Environment Configuration

### CUDA Device Selection

Control GPU visibility using the `CUDA_VISIBLE_DEVICES` environment variable:

```bash
# Single GPU (device 0)
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.model_worker ...

# Multiple GPUs (devices 0 and 1)
CUDA_VISIBLE_DEVICES=0,1 python3 -m fastchat.serve.model_worker --num-gpus 2 ...

# Specific GPU selection
CUDA_VISIBLE_DEVICES=2,5 python3 -m fastchat.serve.model_worker --num-gpus 2 ...
```

### API Keys for External Services

```bash
# OpenAI integration
export OPENAI_API_KEY=sk-...

# Anthropic Claude integration
export ANTHROPIC_API_KEY=sk-ant-...
```

### PEFT Base Weight Sharing

```bash
# Enable shared base weights for LoRA/QLoRA models
export PEFT_SHARE_BASE_WEIGHTS=true
```

**Sources:** [FastChat/docs/commands/webserver.md:27-28](), [FastChat/docs/commands/test_process.md:48]()

---

## System Resource Management

### Check Gradio Server Launch Times

```bash
for i in $(seq 0 11); do 
  cat fastchat_logs/server$i/gradio_web_server.log | grep "Running on local URL" | tail -n 1
done
```

### Increase File Descriptor Limits

**Per-Process (no reboot required):**
```bash
# Get process ID and increase limit
sudo prlimit --nofile=1048576:1048576 --pid=$id

# Apply to all Gradio servers
for id in $(ps -ef | grep gradio_web_server | awk '{print $2}'); do 
  echo $id
  prlimit --nofile=1048576:1048576 --pid=$id
done
```

**System-Wide (requires reboot):**

Add to `/etc/security/limits.conf`:
```
* hard nofile 65535
* soft nofile 65535
```

**Sources:** [FastChat/docs/commands/webserver.md:36-54]()

---

## Common Command Patterns

### Pattern: Starting a Basic Serving Stack

```bash
# Terminal 1: Controller
python3 -m fastchat.serve.controller

# Terminal 2: Worker
python3 -m fastchat.serve.model_worker \
  --model-path lmsys/vicuna-7b-v1.5

# Terminal 3: API Server
python3 -m fastchat.serve.openai_api_server
```

### Pattern: Multi-GPU Model Serving

```bash
# Use tensor parallelism for large models
CUDA_VISIBLE_DEVICES=0,1,2,3 python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-33b-v1.3 \
  --model-name vicuna-33b \
  --num-gpus 4
```

### Pattern: Multiple Models on One GPU

```bash
# Use multi-model worker with concurrency limits
CUDA_VISIBLE_DEVICES=0 python3 -m fastchat.serve.multi_model_worker \
  --model-path lmsys/vicuna-7b-v1.5 \
  --model-name vicuna-7b \
  --model-path THUDM/chatglm-6b \
  --model-name chatglm-6b \
  --limit 4
```

### Pattern: Distributed Cluster with Public Addresses

```bash
# Each worker must specify its public address
python3 -m fastchat.serve.vllm_worker \
  --model-path lmsys/vicuna-13b-v1.5 \
  --controller http://controller-node:10002 \
  --host 0.0.0.0 \
  --port 31000 \
  --worker-address http://$(hostname):31000
```

**Sources:** Multiple command examples from all referenced files

---

## Quick Reference Table

### Core Service Commands

| Command | Module | Default Port | Purpose |
|---------|--------|--------------|---------|
| Controller | `fastchat.serve.controller` | 21001 | Worker registry and router |
| Model Worker | `fastchat.serve.model_worker` | 21002 | Standard HF Transformers serving |
| vLLM Worker | `fastchat.serve.vllm_worker` | 21002 | High-performance vLLM serving |
| Multi-Model Worker | `fastchat.serve.multi_model_worker` | 21002 | Multiple models per GPU |
| OpenAI API Server | `fastchat.serve.openai_api_server` | 8000 | OpenAI-compatible REST API |
| Gradio Web Server | `fastchat.serve.gradio_web_server` | 7860 | Single-model web UI |
| Gradio Multi-Model | `fastchat.serve.gradio_web_server_multi` | 7860 | Arena + multi-model UI |
| CLI | `fastchat.serve.cli` | N/A | Interactive command-line chat |

### Data Processing Commands

| Command | Module | Purpose |
|---------|--------|---------|
| Clean ShareGPT | `fastchat.data.clean_sharegpt` | HTML to Markdown conversion |
| Optional Clean | `fastchat.data.optional_clean` | Language filtering |
| Split Conversations | `fastchat.data.split_long_conversation` | Segment by context length |

### Evaluation Commands

| Command | Module/Script | Purpose |
|---------|---------------|---------|
| Test Message | `fastchat.serve.test_message` | Verify worker registration |
| Clean Battle Data | `clean_battle_data.py` | Process battle logs |
| ELO Analysis | `elo_analysis.py` | Compute ELO ratings |

### Management Commands

| Command | Module | Purpose |
|---------|--------|---------|
| Register Worker | `fastchat.serve.register_worker` | Manual worker registration |

**Sources:** Synthesized from all command documentation files