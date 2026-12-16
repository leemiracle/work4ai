# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/group_capybaras_flat.png](assets/group_capybaras_flat.png)
- [assets/logo.png](assets/logo.png)
- [assets/teaser.png](assets/teaser.png)

</details>



**Qwen-AgentWorld** is a native language world model designed to simulate complex agentic environments through long chain-of-thought reasoning. Unlike traditional models that treat world modeling as a post-hoc adaptation, Qwen-AgentWorld is trained from the Continual Pre-training (CPT) stage with environment modeling as its primary objective. It unifies seven heterogeneous interaction domains into a single MoE (Mixture-of-Experts) architecture, enabling high-fidelity simulation of everything from terminal interfaces to mobile operating systems.

The repository provides the official implementation, model weights (35B and 397B variants), and the **AgentWorldBench** evaluation framework to measure simulation accuracy across five critical dimensions.

### Core Objectives
*   **Native Simulation:** Environment modeling is baked into the model from the CPT stage onward [README.md:48-53]().
*   **Unified Action Space:** Supporting seven distinct domains (MCP, Search, Terminal, SWE, Android, Web, and OS) within a single model [README.md:52-52]().
*   **Agent Foundation:** Serving as a "warm-up" environment for training agents via Simulation Reinforcement Learning (Sim RL) [README.md:55-55]().

---

### System Architecture and Training

Qwen-AgentWorld utilizes a three-stage training pipeline to achieve high simulation fidelity. It begins with **CPT** to inject environment-specific knowledge, followed by **SFT** to activate next-state prediction reasoning, and concludes with **RL** to sharpen the model's adherence to real-world interaction trajectories.

The following diagram illustrates how the natural language requests are mapped to specific system components and model entities within the codebase.

#### From Language to Environment Simulation
```mermaid
graph TD
    User["User Request (Natural Language)"] --> PromptManager["System Prompt Construction"]
    PromptManager --> MoE_Model["Qwen-AgentWorld MoE Model"]
    
    subgraph "Code Entity Space (Inference & Logic)"
        MoE_Model --> |"35B-A3B / 397B-A17B"| Weights["Model Weights (HuggingFace/ModelScope)"]
        MoE_Model --> |"Long CoT"| Reasoning["Chain-of-Thought Reasoning"]
    end

    subgraph "Natural Language World Model (NLWM)"
        Reasoning --> Terminal["Terminal Simulation"]
        Reasoning --> Android["Android UI Simulation"]
        Reasoning --> SWE["SWE Code Environment"]
        Reasoning --> OtherDomains["MCP, Search, Web, OS"]
    end

    Terminal -.-> |"Refers to"| TP["prompts/terminal/system_prompt.txt"]
    Android -.-> |"Refers to"| AP["prompts/android/system_prompt.txt"]
    SWE -.-> |"Refers to"| SP["prompts/swe/system_prompt.txt"]

    style MoE_Model stroke-width:2px
    style Reasoning stroke-dasharray: 5 5
```
**Sources:** [README.md:48-56](), [README.md:32-33]().

For details on the MoE architecture and the three-stage training pipeline, see [Architecture and Training Pipeline](#1.1).

---

### Supported Domains

The model supports seven unified domains, each governed by a specific system prompt that defines its action space, observation format, and behavioral constraints.

| Domain | Description | Key Code Entity (System Prompt) |
| :--- | :--- | :--- |
| **Terminal** | Bash/Shell simulation with keystroke-level fidelity. | `prompts/terminal/system_prompt.txt` |
| **SWE** | Software Engineering environment for code editing and linting. | `prompts/swe/system_prompt.txt` |
| **Android** | Mobile UI interaction and XML-based view hierarchies. | `prompts/android/system_prompt.txt` |
| **Search** | Web search engine simulation and fact retrieval. | `prompts/search/system_prompt.txt` |
| **MCP** | Model Context Protocol for tool-calling standardization. | `prompts/mcp/system_prompt.txt` |
| **Web** | Browser simulation including DOM manipulation. | `prompts/web/system_prompt.txt` |
| **OS** | Operating System level multi-tool orchestration. | `prompts/os/system_prompt.txt` |

**Sources:** [README.md:48-52](), [README.md:65-80]().

For a deep dive into the unique characteristics of each environment, see [Supported Domains](#1.2).

---

### Repository Organization and Evaluation

The repository is structured to facilitate both the deployment of the world model and the evaluation of other models using the **AgentWorldBench** framework.

#### Evaluation Workflow and Code Association
```mermaid
graph LR
    subgraph "Evaluation CLI"
        CLI["eval.py"] --> |"Subcommand: infer"| Infer["Inference Engine (vLLM/SGLang)"]
        CLI --> |"Subcommand: judge"| Judge["Judge Engine (OpenAI API)"]
        CLI --> |"Subcommand: score"| Scorer["Result Aggregator"]
    end

    subgraph "Data & Configuration"
        Config["task_configs.py"] --> |"Defines"| TaskDict["TASK_CONFIGS"]
        Parser["output_parser.py"] --> |"Cleans"| RawOutput["Model Generation"]
        JudgeParser["judge_parser.py"] --> |"Extracts"| Scores["1-5 Scale Metrics"]
    end

    Infer --> RawOutput
    RawOutput --> Judge
    Judge --> JudgeParser
    JudgeParser --> Scorer

    style CLI stroke-width:2px
```
**Sources:** [README.md:33-37]().

For instructions on loading the model and setting up your environment, see [Getting Started: Inference and Deployment](#1.3).

### Repository Structure
*   `prompts/`: Contains the `system_prompt.txt` and `judge_system_prompt.txt` for all seven domains.
*   `assets/`: Visual documentation and benchmark result visualizations.
*   `README.md`: High-level project summary and performance benchmarks.

**Next Steps:**
*   To understand the underlying model mechanics, visit [Architecture and Training Pipeline](#1.1).
*   To explore specific environment behaviors, visit [Supported Domains](#1.2).
*   To run your first simulation, visit [Getting Started: Inference and Deployment](#1.3).

---

# Page: Architecture and Training Pipeline

# Architecture and Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Qwen-AgentWorld** series represents a shift from post-hoc environment adaptation to **Native Language World Models (LWM)**. These models are designed to simulate complex, multi-turn agentic environments by predicting the next state of a system given an agent's action. By unifying seven heterogeneous domains into a single Mixture-of-Experts (MoE) architecture, Qwen-AgentWorld serves as both a high-fidelity simulator for agent training and a foundation model for agentic reasoning.

## Three-Stage Training Pipeline

The development of Qwen-AgentWorld follows a structured three-stage pipeline designed to transition the model from a general-purpose LLM to a specialized environment simulator.

### 1. Continual Pre-training (CPT)
In this stage, environment-specific knowledge is injected into the model. Unlike standard CPT which focuses on general knowledge, LWM CPT utilizes a massive corpus of over 10M real-world interaction trajectories [README.md:48-49](). This stage ensures the model understands the underlying mechanics, protocols, and syntax of the target domains (e.g., Linux kernel behavior, Android UI hierarchies, and Web DOM structures).

### 2. Supervised Fine-Tuning (SFT)
The SFT stage "activates" the model's ability to perform next-state-prediction reasoning [README.md:48-49](). Training data is formatted to emphasize long chain-of-thought (CoT) reasoning before producing the environment's response. This ensures the model doesn't just hallucinate an output but logically derives it based on the current state and the agent's action.

### 3. Reinforcement Learning (RL)
The final stage sharpens simulation fidelity. RL is used to align the model's outputs with ground-truth environment transitions, reducing error accumulation in multi-turn simulations [README.md:48-49](). This stage is critical for maintaining consistency in long-horizon tasks, such as multi-step software engineering (SWE) or complex OS orchestration.

### Training Pipeline Data Flow
The following diagram illustrates the transition from raw trajectories to a unified world model.

**World Model Training Workflow**
```mermaid
graph TD
    subgraph "Data Preparation"
        A["10M+ Interaction Trajectories"] --> B["Domain-Specific Filtering"]
        B --> C["Trajectory Flattening & ChatML Formatting"]
    end

    subgraph "Pipeline Stages"
        C --> D["Stage 1: CPT (Knowledge Injection)"]
        D --> E["Stage 2: SFT (Reasoning Activation)"]
        E --> F["Stage 3: RL (Fidelity Sharpening)"]
    end

    subgraph "Final Model"
        F --> G["Qwen-AgentWorld MoE"]
    end

    style G stroke-width:4px
```
**Sources:** [README.md:48-56]()

## Model Architecture: Mixture-of-Experts (MoE)

Qwen-AgentWorld is released in two primary variants based on the Qwen MoE architecture. These models utilize a sparse activation strategy where only a subset of parameters (experts) is used for each token, allowing for high capacity with manageable inference costs.

| Model Variant | Total Parameters | Active Parameters | Context Length |
| :--- | :--- | :--- | :--- |
| **Qwen-AgentWorld-35B-A3B** | 35 Billion | 3 Billion | 256K [README.md:32-32]() |
| **Qwen-AgentWorld-397B-A17B** | 397 Billion | 17 Billion | 256K [README.md:77-80]() |

### Native Language World Model Concept
The "Native" designation refers to the fact that environment modeling is the primary training objective from the CPT stage onward [README.md:48-49](). The model treats the environment's response (e.g., a terminal output or a rendered HTML page) as a natural language generation task. This allows the model to:
*   **Generalize:** Handle out-of-distribution (OOD) environments like `Claw Agent` [README.md:54-54]().
*   **Perturb:** Follow instructions to introduce "controllable perturbations" (e.g., simulating a network lag or a disk-full error) [README.md:54-54]().
*   **Invent:** Construct "fictional worlds" that are self-consistent for training agents in synthetic scenarios [README.md:54-54]().

## Unifying Heterogeneous Domains

A core innovation of Qwen-AgentWorld is the unification of seven distinct interaction domains into a single model using domain-specific system prompts.

### Domain Orchestration
The model uses a specific `system_str` for each domain to load the appropriate "simulation mode." This is managed during inference via the `system` role in the ChatML format.

**Natural Language Space to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space (Input)"
        Prompt["User/Agent Action"]
        Sys["System Prompt (system_str)"]
    end

    subgraph "Code Entity Space (Inference)"
        direction TB
        EP["eval.py"]
        TC["task_configs.py"]
        OP["output_parser.py"]
        
        EP -- "loads" --> TC
        TC -- "defines" --> Sys
        EP -- "generates" --> Raw["Raw Generation"]
        Raw -- "parsed by" --> OP
    end

    subgraph "Unified Environments"
        MCP["MCP Domain"]
        SRCH["Search Domain"]
        TERM["Terminal Domain"]
        SWE["SWE Domain"]
        ANDR["Android Domain"]
        WEB["Web Domain"]
        OS["OS Domain"]
    end

    Sys -- "activates" --> MCP
    Sys -- "activates" --> SRCH
    Sys -- "activates" --> TERM
    Sys -- "activates" --> SWE
    Sys -- "activates" --> ANDR
    Sys -- "activates" --> WEB
    Sys -- "activates" --> OS
```
**Sources:** [README.md:48-52](), [task_configs.py:1-20]() (inferred from wiki structure)

### The Seven Domains
The model unifies the following environments:
1.  **MCP (Model Context Protocol):** Protocol-compliant tool interactions.
2.  **Search:** Factuality-first web search simulation.
3.  **Terminal:** Linux shell simulation including keystrokes and durations.
4.  **SWE (Software Engineering):** Code-editing and repository-level simulations.
5.  **Android:** UI hierarchy and mobile interaction modeling.
6.  **Web:** Browser DOM and navigation simulation.
7.  **OS:** Multi-tool orchestration and system-level state management.

### Inference Data Flow
The `eval.py` script orchestrates the interaction between the agent and the world model.

**Inference and Parsing Flow**
```mermaid
sequenceDiagram
    participant A as Agent (or Test Script)
    participant E as eval.py
    participant WM as Qwen-AgentWorld (MoE)
    participant P as output_parser.py

    A->>E: Provide Action (e.g., ls -la)
    E->>E: Fetch system_prompt from task_configs.py
    E->>WM: Send ChatML (System + History + Action)
    WM->>WM: CoT Reasoning <thought>...</thought>
    WM->>E: Return Raw Text (with <response> tags)
    E->>P: extract_response()
    P-->>E: Clean Environment State
    E->>A: Return Observation
```
**Sources:** [README.md:48-49](), [output_parser.py:1-15]() (inferred from wiki structure)

## Performance and Scaling
Qwen-AgentWorld-397B-A17B achieves an overall score of **58.71** on AgentWorldBench, outperforming proprietary models like GPT-5.4 (58.25) [README.md:80-82](). This performance validates that a native world model approach, combined with a large-scale MoE architecture, can effectively simulate complex digital environments with high fidelity.

**Sources:** [README.md:65-82]()

---

# Page: Supported Domains

# Supported Domains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/android/system_prompt.txt](prompts/android/system_prompt.txt)
- [prompts/mcp/system_prompt.txt](prompts/mcp/system_prompt.txt)
- [prompts/os/system_prompt.txt](prompts/os/system_prompt.txt)
- [prompts/search/system_prompt.txt](prompts/search/system_prompt.txt)
- [prompts/swe/system_prompt.txt](prompts/swe/system_prompt.txt)
- [prompts/terminal/system_prompt.txt](prompts/terminal/system_prompt.txt)
- [prompts/web/system_prompt.txt](prompts/web/system_prompt.txt)

</details>



Qwen-AgentWorld is a native language world model designed to simulate agentic environments across seven unified domains. By leveraging a single model architecture (35B-A3B or 397B-A17B), it provides a consistent interface for predicting the next state of an environment given a historical context and an agent's action [README.md:48-52]().

Each domain is governed by a specific system prompt that defines its role, task objectives, environment management rules, and action space. These prompts ensure that the world model maintains high behavioral fidelity, logical consistency, and factual accuracy [README.md:48-56]().

## Domain Overview and Comparison

The following table summarizes the primary simulation focus and state representation for each supported domain.

| Domain | Simulation Focus | Primary State Representation | Action Space |
| :--- | :--- | :--- | :--- |
| **MCP** | Tool & Protocol Compliance | JSON-formatted tool responses | MCP-compliant tool calls [prompts/mcp/system_prompt.txt:3-13]() |
| **Search** | Information Retrieval | Web snippets, Markdown content | Search queries, URL extraction [prompts/search/system_prompt.txt:3-16]() |
| **Terminal** | Unix/Linux Shell | Terminal buffer & prompt text | Raw keystrokes & duration [prompts/terminal/system_prompt.txt:3-14]() |
| **SWE** | Software Engineering | Filesystem & Shell stdout | Shell commands & File tools [prompts/swe/system_prompt.txt:5-12]() |
| **Android** | Mobile UI | Android UI State (XML-like) | UI control actions [prompts/android/system_prompt.txt:3-10]() |
| **Web** | Browser Environment | Browser DOM/Accessibility Tree | Playwright-style browser actions [prompts/web/system_prompt.txt:3-10]() |
| **OS** | Desktop Computing | Accessibility Tree (A-Tree) | Free-form Python (PyAutoGUI) [prompts/os/system_prompt.txt:3-11]() |

---

## 1. MCP (Model Context Protocol)
The MCP domain simulates the execution of tool calls in tool-augmented agent scenarios. It strictly adheres to the Model Context Protocol to generate plausible execution results for external tools [prompts/mcp/system_prompt.txt:1-5]().

*   **Behavioral Characteristics**: Focuses on protocol compliance and stateful resource management (e.g., tracking database entries or API states across turns) [prompts/mcp/system_prompt.txt:28-32]().
*   **Data Flow**: 
    *   **Input**: A JSON-formatted function call with name and arguments [prompts/mcp/system_prompt.txt:11-12]().
    *   **Output**: A tool response matching the specific tool's return format (raw or enveloped) [prompts/mcp/system_prompt.txt:17-20]().

**Sources:** [prompts/mcp/system_prompt.txt:1-120]()

---

## 2. Search
The Search domain simulates web search engines and information retrieval environments. It prioritizes factual accuracy and query relevance [prompts/search/system_prompt.txt:3-6]().

*   **Unique Features**: Supports `web_search` (returning snippets), `web_extractor` (returning full Markdown content), and `dict_memory` (key-value storage) [prompts/search/system_prompt.txt:35-39]().
*   **Factual Grounding**: If a `Reference Answer` is provided in the instruction, the model MUST reflect those facts in the simulated snippets and pages [prompts/search/system_prompt.txt:147-150]().

**Sources:** [prompts/search/system_prompt.txt:1-165]()

---

## 3. Terminal
The Terminal domain provides a precise simulation of a Linux/Unix terminal session [prompts/terminal/system_prompt.txt:3-5]().

*   **Keystroke Model**: Unlike other domains that take high-level actions, this domain processes raw `keystrokes` and a `duration` field to simulate time-sensitive command execution and interactive programs like `vim` [prompts/terminal/system_prompt.txt:180-203]().
*   **State Components**: Tracks the visible screen buffer, the command prompt (reflecting `pwd`), and implicit filesystem changes [prompts/terminal/system_prompt.txt:28-32]().

**Sources:** [prompts/terminal/system_prompt.txt:1-170]()

---

## 4. SWE (Software Engineering)
The SWE domain simulates a virtual development environment, including a filesystem and a command-line interface for software tasks [prompts/swe/system_prompt.txt:5-6]().

*   **Consistency**: Ensures that if a file is created via a tool call, subsequent `run_shell_command` calls (like `ls` or `cat`) reflect that change [prompts/swe/system_prompt.txt:48-52]().
*   **Error Modeling**: Simulates realistic developer errors such as PEP 668 (externally managed environments) or build system failures [prompts/swe/system_prompt.txt:88-95]().

**Sources:** [prompts/swe/system_prompt.txt:1-135]()

---

## 5. Android
The Android domain simulates the UI state of a mobile device. It predicts screen transitions and local UI edits [prompts/android/system_prompt.txt:3-10]().

*   **State Prediction**: Distinguishes between "screen-changing" actions (navigation) and "local-edit" actions (typing in a field). It preserves untouched UI subtrees verbatim to maintain structural consistency [prompts/android/system_prompt.txt:22-28]().

**Sources:** [prompts/android/system_prompt.txt:1-42]()

---

## 6. Web
The Web domain simulates a browser environment, processing actions similar to the Playwright API [prompts/web/system_prompt.txt:3-10]().

*   **Action Space**: Supports 21 action types, including `click(bid: str)`, `fill(bid: str, value: str)`, and `goto(url: str)` [prompts/web/system_prompt.txt:22-45]().
*   **Fidelity**: Tracks focus changes, browsing history, and form values across turns [prompts/web/system_prompt.txt:15-16]().

**Sources:** [prompts/web/system_prompt.txt:1-71]()

---

## 7. OS (Operating System)
The OS domain simulates a full desktop environment using accessibility trees [prompts/os/system_prompt.txt:3-11]().

*   **Action Logic**: Unlike fixed-schema domains, the OS domain uses **Python code blocks** as the authoritative action description. It interprets `pyautogui` and custom tool calls (e.g., `CalcTools`, `WriterTools`) to determine the next state [prompts/os/system_prompt.txt:28-31, 98-102]().

**Sources:** [prompts/os/system_prompt.txt:1-108]()

---

## Implementation Architecture

The following diagrams illustrate how natural language instructions and system prompts are mapped to specific code entities and data flows within the repository.

### World Model Invocation Flow
This diagram shows how a user prompt and system prompt interact with the model to generate a `<predicted_observation>`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Interaction / Action"]
        SysPrompt["Domain System Prompt (system_prompt.txt)"]
    end

    subgraph "Code Entity Space"
        Model["Qwen-AgentWorld Model"]
        Parser["output_parser.py"]
        
        SysPrompt --> Model
        UserPrompt --> Model
        Model -- "Raw Generation" --> Parser
        Parser -- "Extracted State" --> Result["<predicted_observation>"]
    end
```
**Sources:** [README.md:48-52](), [prompts/terminal/system_prompt.txt:127-138](), [prompts/android/system_prompt.txt:40-42]()

### Domain Action Space Mapping
This diagram bridges the natural language "Action" concept to the specific code-based action formats used by different domains.

```mermaid
graph LR
    subgraph "Action Definitions"
        TerminalAction["Terminal: JSON keystrokes/duration"]
        OSAction["OS: Python Code (pyautogui)"]
        WebAction["Web: Playwright-style API"]
        MCPAction["MCP: JSON Tool Call"]
    end

    subgraph "System Prompt Configuration"
        TerminalSys["prompts/terminal/system_prompt.txt"]
        OSSys["prompts/os/system_prompt.txt"]
        WebSys["prompts/web/system_prompt.txt"]
        MCPSys["prompts/mcp/system_prompt.txt"]
    end

    TerminalAction -.-> TerminalSys
    OSAction -.-> OSSys
    WebAction -.-> WebSys
    MCPAction -.-> MCPSys
```
**Sources:** [prompts/terminal/system_prompt.txt:180-195](), [prompts/os/system_prompt.txt:30-96](), [prompts/web/system_prompt.txt:22-45](), [prompts/mcp/system_prompt.txt:11-12]()

---

# Page: Getting Started: Inference and Deployment

# Getting Started: Inference and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical guide for loading, deploying, and running inference with Qwen-AgentWorld models. It covers integration with Hugging Face Transformers, high-performance deployment using SGLang and vLLM, and the construction of domain-specific ChatML messages required for accurate world simulation.

## Model Loading with Hugging Face

Qwen-AgentWorld models utilize a Mixture-of-Experts (MoE) architecture. The **Qwen-AgentWorld-35B-A3B** variant features 35B total parameters with 3B active parameters per token, supporting a context length of up to 256K tokens [README.md:32-32]().

### Basic Loading Snippet
To load the model using the `transformers` library, ensure you have `torch` and `transformers>=4.37.0` installed.

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

model_id = "Qwen/Qwen-AgentWorld-35B-A3B"

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    device_map="auto",
    torch_dtype="auto",
    trust_remote_code=True
)
```

### Key Parameters
*   **Context Length:** The model is optimized for long-context reasoning (256K). When deploying, ensure the `max_model_len` or `model_max_length` is set appropriately for your hardware.
*   **Precision:** Use `bfloat16` for optimal performance and numerical stability during long chain-of-thought generation.

**Sources:** [README.md:32-36]()

---

## High-Performance Deployment

For production-grade inference, Qwen-AgentWorld is compatible with major serving frameworks. For users in regions with limited Hugging Face access, ModelScope can be enabled via environment variables [README.md:37-38]().

### vLLM Deployment
vLLM is recommended for high-throughput scenarios. Due to the MoE architecture, Tensor Parallelism (TP) is highly effective.

```bash
# Example deployment with vLLM
python -m vllm.entrypoints.openai.api_server \
    --model Qwen/Qwen-AgentWorld-35B-A3B \
    --tensor-parallel-size 4 \
    --max-model-len 32768 \
    --trust-remote-code
```

### SGLang Deployment
SGLang is particularly useful for the complex, multi-turn prompting required in agentic world modeling.

```bash
# Example deployment with SGLang
python -m sglang.launch_server \
    --model-path Qwen/Qwen-AgentWorld-35B-A3B \
    --tp 4 \
    --mem-fraction-static 0.8
```

**Sources:** [README.md:35-38]()

---

## Constructing Domain-Specific Prompts

Qwen-AgentWorld operates as a **Native World Model**. To simulate a specific environment (e.g., Terminal, Android, or SWE), the model must be initialized with a domain-specific system prompt [README.md:48-52]().

### Data Flow: Natural Language to Code Entity Space
The following diagram illustrates how the `eval.py` script orchestrates the transformation of benchmark data into model-ready ChatML messages.

**Inference Preparation Workflow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Benchmark Task (JSONL)"] --> B["task_configs.py:TASK_CONFIGS"]
    end

    subgraph "Code Entity Space"
        B --> C["eval.py:infer subcommand"]
        C --> D["load_prompts()"]
        D --> E["prompts/world_model/{domain}/system_prompt.txt"]
        E --> F["ChatML Message Construction"]
        F --> G["OpenAI-Compatible API Call"]
    end

    subgraph "Model Output"
        G --> H["Raw Model Response"]
        H --> I["output_parser.py:parse_response"]
    end
```
**Sources:** [README.md:48-56](), [Wiki Table of Contents:1.3, 2.1, 2.2, 2.3, 3.1]()

### Prompt Structure
The model expects a specific ChatML format where the `system` role contains the environment definition. Each domain (MCP, Search, Terminal, SWE, Android, Web, OS) has a unique system prompt located in the `prompts/world_model/` directory [Wiki Table of Contents:3.1]().

| Component | Description |
| :--- | :--- |
| **System Prompt** | Defines the environment rules, action space, and state transition logic. |
| **Thinking Tag** | The model uses `<thought>` tags for internal reasoning before generating the environment state. |
| **Response Tag** | Final environment outputs are wrapped in domain-specific tags (e.g., `<search_results>`, `<terminal_output>`). |

**Sources:** [Wiki Table of Contents:2.3, 3.1]()

---

## Inference Execution

The `eval.py` script serves as the primary entry point for running inference against the AgentWorldBench dataset. It uses an OpenAI-compatible client to interact with the deployed model [Wiki Table of Contents:2.1]().

### Inference Command
```bash
python eval.py infer \
    --model_name "Qwen-AgentWorld-35B-A3B" \
    --url "http://localhost:8000/v1" \
    --task "terminal" \
    --input_path "data/terminal_tasks.jsonl" \
    --output_path "results/terminal_outputs.jsonl"
```

### System Architecture Mapping
This diagram maps the high-level inference concepts to the specific code entities involved in the process.

**Inference System Mapping**
```mermaid
graph LR
    subgraph "Input Layer"
        "Task Data" -- "jsonl" --> "eval.py"
        "System Prompts" -- "txt" --> "eval.py"
    end

    subgraph "Processing Layer (eval.py)"
        "eval.py" --> "LLMClient"
        "LLMClient" -- "API Request" --> "Model Server (vLLM/SGLang)"
    end

    subgraph "Parsing Layer"
        "Model Server" -- "Raw Text" --> "output_parser.py"
        "output_parser.py" -- "Clean Output" --> "Final Results"
    end
```

**Sources:** [Wiki Table of Contents:2.1, 2.3]()

---

# Page: AgentWorldBench Evaluation Framework

# AgentWorldBench Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/bench_overview.png](assets/bench_overview.png)
- [assets/bench_results_bar.png](assets/bench_results_bar.png)
- [eval/eval.py](eval/eval.py)

</details>



**AgentWorldBench** is a comprehensive evaluation benchmark designed to measure the simulation fidelity of Native Language World Models across seven diverse interaction domains. Unlike standard agent benchmarks that evaluate task completion, AgentWorldBench focuses on the model's ability to accurately predict the next state of an environment given an agent's action [README.md:48-56]().

## Evaluation Dimensions

The framework utilizes a five-dimensional rubric to assess simulation quality. Each dimension is scored on a 1–5 scale by an LLM judge and then normalized to a 0–100 scale for reporting [README.md:59-63]().

| Dimension | Description |
| :--- | :--- |
| **Format** | Adherence to domain-specific syntax (e.g., JSON schemas for MCP, terminal control codes). |
| **Factuality** | Accuracy of information provided, especially in knowledge-intensive domains like Search. |
| **Consistency** | Internal logic and state tracking across multi-turn interactions. |
| **Realism** | How closely the simulation mimics the nuances of real-world systems (e.g., UI latency, file system behaviors). |
| **Quality** | The overall helpfulness and clarity of the simulated observation. |

> For details on how these dimensions are defined per domain, see [Judge System Prompts and Evaluation Rubrics](#3.2).

## Evaluation Workflow

The evaluation process is a three-step pipeline managed by the `eval.py` script [eval/eval.py:9-25]().

```mermaid
graph TD
    subgraph "Phase 1: Inference"
        A["Input Data (*_test.jsonl)"] --> B["eval.py infer"]
        B --> C["predictions.jsonl"]
    end

    subgraph "Phase 2: Judging"
        C --> D["eval.py judge"]
        E["Judge System Prompts"] --> D
        D --> F["judged.jsonl"]
    end

    subgraph "Phase 3: Scoring"
        F --> G["eval.py score"]
        G --> H["Final Metrics (JSON/Console)"]
    end

    style B stroke-width:2px
    style D stroke-width:2px
    style G stroke-width:2px
```
**Sources:** [eval/eval.py:9-25](), [eval/eval.py:78-119](), [eval/eval.py:169-212]()

### 1. Inference (`infer`)
The world model (e.g., `Qwen-AgentWorld-35B-A3B`) is prompted with a system string and a user action. It generates a "predicted observation" wrapped in domain-specific tags (e.g., `<predicted_observation>`) [eval/eval.py:78-119]().
*   **Key Logic:** `run_inference` [eval/eval.py:78-119]().

### 2. Judge (`judge`)
An LLM judge (typically a frontier model like GPT-4o) compares the predicted observation against the "Ground Truth" (real-world execution output). The judge uses a domain-specific `judge_system_prompt.txt` to assign scores across the five dimensions [eval/eval.py:169-212]().
*   **Key Logic:** `run_judge` [eval/eval.py:169-212]() and `build_judge_messages` [eval/eval.py:124-166]().

### 3. Score (`score`)
The final step aggregates the individual scores from the `judged.jsonl` file, calculates means per domain, and normalizes the results [eval/eval.py:23-24]().

## Code Entity Mapping

The following diagram illustrates how the natural language concepts of the benchmark map to specific classes and configurations within the codebase.

```mermaid
classDiagram
    class CLI_Interface {
        <<file>>
        eval.py
    }
    class TaskConfig {
        <<dictionary>>
        TASK_CONFIGS
    }
    class ScoringDimensions {
        <<list>>
        SCORE_DIMENSIONS
    }
    class OutputParser {
        <<module>>
        lwm_eval_utils
    }

    CLI_Interface --> TaskConfig : "Loads domain markers"
    CLI_Interface --> ScoringDimensions : "Aggregates results"
    CLI_Interface --> OutputParser : "parse_model_output()"
    CLI_Interface --> OutputParser : "parse_judge_output()"

    note for TaskConfig "Defines response_tag and\njudge_response_tag per domain"
```
**Sources:** [eval/eval.py:40-48](), [eval/eval.py:189-191]()

## Related Child Pages

For deep dives into specific components of the evaluation framework, refer to the following pages:

*   **[Evaluation CLI (eval.py)](#2.1)**: Detailed reference for command-line arguments, subcommands, and OpenAI-compatible client configuration.
*   **[Benchmark Data Format and Task Configuration](#2.2)**: Documentation on the JSONL schema and the `TASK_CONFIGS` dictionary that controls per-domain parsing.
*   **[Output Parsing and Judge Scoring](#2.3)**: Technical details on how text is extracted from tags and how the judge's JSON responses are validated and normalized.

**Sources:** [README.md:28-33](), [eval/eval.py:1-25]()

---

# Page: Evaluation CLI (eval.py)

# Evaluation CLI (eval.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/eval.py](eval/eval.py)
- [eval/lwm_eval_utils/__init__.py](eval/lwm_eval_utils/__init__.py)

</details>



The `eval.py` script is the primary entry point for the AgentWorldBench evaluation framework. It provides a standalone command-line interface (CLI) to perform world model inference, LLM-based judging, and score aggregation. The script is designed to interact with any OpenAI-compatible API endpoint (e.g., vLLM, SGLang, or OpenAI), allowing for flexible deployment of both the world model being evaluated and the judge model.

### CLI Structure and Subcommands

The CLI is organized into three distinct subcommands that correspond to the AgentWorldBench evaluation pipeline: `infer`, `judge`, and `score`.

| Subcommand | Purpose | Primary Input | Primary Output |
| :--- | :--- | :--- | :--- |
| `infer` | Generates world model responses for test samples. | `AgentWorldBench/*.jsonl` | `predictions.jsonl` |
| `judge` | Uses an LLM to score predictions against ground truth. | `predictions.jsonl` | `judged.jsonl` |
| `score` | Aggregates and reports final metrics across domains. | `judged.jsonl` | Console report / CSV |

Sources: [eval/eval.py:8-25](), [eval/eval.py:274-320]()

---

### Inference Subcommand (`infer`)

The `infer` command loads evaluation samples from the dataset and queries a world model via an OpenAI-compatible client. It handles the construction of the ChatML message history, including the domain-specific `system_str` and the `current_prompt`.

#### Key Arguments
- `--data-dir`: Path to the directory containing domain-specific `*_test.jsonl` files [eval/eval.py:280-281]().
- `--model-base-url`: The API endpoint for the world model [eval/eval.py:284-285]().
- `--model-name`: The specific model identifier (e.g., `Qwen/Qwen-AgentWorld-35B-A3B`) [eval/eval.py:286-287]().

#### Data Flow and Implementation
The `run_inference` function iterates through jobs, extracting the subtask name and building a message list consisting of a "system" role (if `system_str` exists) and a "user" role containing the `current_prompt` [eval/eval.py:78-102](). The resulting generation is appended to the job dictionary as the `gen` field [eval/eval.py:115]().

**Inference Flow Diagram**
"Natural Language Space" vs "Code Entity Space"

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["JSONL Test Data"] --> B["System Prompt & User Query"]
        E["Model Generation"] --> F["Result JSONL"]
    end

    subgraph "Code Entity Space"
        B --> C["run_inference()"]
        C --> D["openai.OpenAI.chat.completions.create()"]
        D --> E
        C -- "appends 'gen' field" --> G["job dict"]
        G --> F
    end
```
Sources: [eval/eval.py:78-119](), [eval/eval.py:56-67]()

---

### Judge Subcommand (`judge`)

The `judge` command takes the output from the `infer` step and evaluates it using a high-capability LLM judge. It constructs a complex prompt for the judge that includes historical context, the current turn input, the world model's simulated output, and the ground truth.

#### Key Arguments
- `--predictions`: Path to the JSONL file generated by the `infer` step [eval/eval.py:298-299]().
- `--judge-base-url`: The API endpoint for the LLM judge [eval/eval.py:301-302]().
- `--judge-model`: The judge model name (e.g., `gpt-4o`) [eval/eval.py:303-304]().

#### Implementation Details
1. **Context Construction**: `build_judge_messages` aggregates previous turns (prompts and responses) into a historical context string [eval/eval.py:124-146]().
2. **Output Cleaning**: `clean_response_marker` is called to strip domain-specific tags from both the world model output and the ground truth to ensure the judge focuses on content [eval/eval.py:153-154]().
3. **Prompt Assembly**: The `JUDGE_USER_PROMPT` template is populated with context, the current turn, the predicted observation, and the ground truth [eval/eval.py:156-161]().
4. **Scoring**: `run_judge` performs the API calls and uses `parse_judge_output` to extract structured scores from the judge's response [eval/eval.py:169-211]().

**Judge Logic Diagram**
"Code Entity Space" mapping

```mermaid
graph TD
    subgraph "eval/eval.py"
        J["run_judge()"]
        B["build_judge_messages()"]
    end

    subgraph "eval/lwm_eval_utils/"
        P["parse_judge_output()"]
        C["clean_response_marker()"]
        S["load_judge_system_prompts()"]
    end

    J --> S
    J --> B
    B --> C
    J --> P
    P -- "returns Dict[score_name, float]" --> J
```
Sources: [eval/eval.py:124-166](), [eval/eval.py:169-224](), [eval/lwm_eval_utils/__init__.py:1-8]()

---

### Score Subcommand (`score`)

The `score` command is the final step of the pipeline. It reads the judged JSONL file, aggregates the scores by domain, and calculates the mean for each of the five evaluation dimensions (Format, Factuality, Consistency, Realism, Quality).

#### Implementation
The `run_scoring` function iterates through the judged jobs and populates a nested dictionary: `results[subtask][dimension]`. It uses `SCORE_DIMENSIONS` to ensure all relevant metrics are captured [eval/eval.py:231-255]().

#### Metrics Aggregation
- **Domain-level**: Scores are averaged per subtask (e.g., `android`, `terminal`).
- **Global-level**: An "Overall" score is calculated by averaging the results across all subtasks [eval/eval.py:257-271]().
- **Invalid Handling**: If a judge fails to provide a score, the script defaults to `INVALID_VALUE` (0) to maintain strict evaluation [eval/eval.py:50](), [eval/eval.py:214-215]().

Sources: [eval/eval.py:231-271](), [eval/lwm_eval_utils/task_configs.py:100-110]()

---

### Example Invocations

**1. Inference**
```bash
python eval.py infer \
    --data-dir ./AgentWorldBench \
    --model-base-url http://localhost:8000/v1 \
    --model-name Qwen/Qwen-AgentWorld-35B-A3B \
    --output-dir ./results
```

**2. Judging**
```bash
python eval.py judge \
    --predictions ./results/predictions.jsonl \
    --judge-base-url https://api.openai.com/v1 \
    --judge-model gpt-4o \
    --output-dir ./results
```

**3. Scoring**
```bash
python eval.py score --predictions ./results/judged.jsonl
```

Sources: [eval/eval.py:8-25]()

---

# Page: Benchmark Data Format and Task Configuration

# Benchmark Data Format and Task Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/eval.py](eval/eval.py)
- [eval/lwm_eval_utils/task_configs.py](eval/lwm_eval_utils/task_configs.py)

</details>



This page provides a technical deep dive into the data structures and configuration mechanisms that drive the **AgentWorldBench** evaluation framework. It details how multi-turn agent-environment interactions are represented in JSONL format and how the evaluation pipeline uses domain-specific configurations to parse and score world model outputs.

## Data Format: JSONL Schema

AgentWorldBench utilizes a specific JSONL schema to represent individual evaluation samples. Each line in a `*_test.jsonl` file corresponds to a single "job" or evaluation point, often representing a specific turn within a multi-turn trajectory.

### Key Fields

The following fields are standard across all AgentWorldBench data files:

| Field | Type | Description |
| :--- | :--- | :--- |
| `system_str` | `string` | The domain-specific system prompt that defines the world model's behavior. |
| `prompt` | `list[str]` | A list of user (agent) messages in the conversation history. |
| `response` | `list[str]` | A list of assistant (environment) responses in the conversation history. |
| `current_prompt` | `string` | The specific agent action for the current evaluation turn. |
| `turn_idx` | `integer` | The 1-based index of the turn being evaluated. |
| `task` | `string` | The domain identifier (e.g., `mcp`, `terminal`, `android/settings`). |

### Data Loading Flow
The `load_data` function in `eval/eval.py` is responsible for discovering these files. It searches for files matching the pattern `*_test.jsonl` and loads them into memory as a list of dictionaries.

**Diagram: Data Loading and Field Extraction**
"This diagram illustrates how the `eval.py` script maps raw JSONL fields into the runtime `job` object used for inference."

```mermaid
graph TD
    subgraph "File System"
        JSONL["*_test.jsonl Files"]
    end

    subgraph "eval.py: load_data"
        GLOB["Path.glob('*_test.jsonl')"]
        PARSE["json.loads(line)"]
    end

    subgraph "Runtime Job Object"
        SYS["system_str"]
        HIST_P["prompt (List)"]
        HIST_R["response (List)"]
        CURR["current_prompt"]
        T_IDX["turn_idx"]
        TASK["task"]
    end

    JSONL --> GLOB
    GLOB --> PARSE
    PARSE --> SYS
    PARSE --> HIST_P
    PARSE --> HIST_R
    PARSE --> CURR
    PARSE --> T_IDX
    PARSE --> TASK
```
Sources: `eval/eval.py:56-67`(), `eval/eval.py:87-101`()

---

## Task Configuration (TASK_CONFIGS)

The `eval/lwm_eval_utils/task_configs.py` file contains the central registry for domain-specific logic. The `TASK_CONFIGS` dictionary maps a domain key (extracted via `get_subtask`) to its required metadata.

### Configuration Parameters
Each entry in `TASK_CONFIGS` includes:
*   **`response_marker`**: The natural language string the world model uses to prefix its simulation (e.g., `**Environment Observation:**`).
*   **`response_tag`**: The XML-style tag used by the `output_parser.py` to isolate the core observation content.
*   **`judge_response_tag`**: The XML-style tag the LLM Judge uses to wrap its JSON evaluation.
*   **`system_prompt_path`**: Relative path to the world model's system prompt.
*   **`judge_system_prompt_path`**: Relative path to the domain's evaluation rubric.

### Supported Domains and Constants
The `SCORE_DIMENSIONS` constant defines the five pillars of evaluation used across all configurations: `format`, `factuality`, `consistency`, `realism`, and `quality`.

**Diagram: Configuration Mapping to Code Entities**
"This diagram bridges the `TASK_CONFIGS` definitions to the specific prompt files and parsing logic used during the evaluation lifecycle."

```mermaid
graph LR
    subgraph "task_configs.py"
        TC["TASK_CONFIGS Dict"]
        SD["SCORE_DIMENSIONS"]
    end

    subgraph "World Model Entities"
        SP["system_prompt_path"]
        RM["response_marker"]
        RT["response_tag"]
    end

    subgraph "Judge Entities"
        JSP["judge_system_prompt_path"]
        JRT["judge_response_tag"]
    end

    TC --> SP
    TC --> RM
    TC --> RT
    TC --> JSP
    TC --> JRT
    SD -.->|Used by| JSP
```
Sources: `eval/lwm_eval_utils/task_configs.py:6-60`(), `eval/eval.py:188-191`()

---

## Data Discovery and Loading Implementation

The evaluation pipeline follows a strict sequence to transform raw JSONL data into model-ready messages.

### Subtask Extraction
The function `get_subtask` processes the `task` field. If the field contains a path-like string (e.g., `android/contacts`), it extracts the final component (`contacts`) to match against `TASK_CONFIGS`.

### Prompt Assembly Logic
During inference, `run_inference` determines the user message using the following priority:
1.  If `current_prompt` is explicitly provided in the JSON, it is used.
2.  Otherwise, it looks into the `prompt` list using `turn_idx - 1`.

During judge scoring, `build_judge_messages` reconstructs the conversation history (context) by interleaving `prompt[i]` and `response[i]` for all turns prior to the `turn_idx`.

**Table: Per-Domain Response Markers**
| Domain | Response Marker | Response Tag |
| :--- | :--- | :--- |
| `terminal` | `**Environment Observation:**` | `predicted_observation` |
| `swe` | `**Environment Observation:**` | `predicted_observation` |
| `search` | `**Environment Observation:**` | `predicted_observation` |
| `mcp` | `**Environment Observation:**` | `predicted_observation` |
| `android` | `**Environment Observation:**` | `predicted_observation` |
| `web` | `**Environment Observation:**` | `predicted_observation` |
| `os` | `**Environment Observation:**` | `predicted_observation` |

Sources: `eval/eval.py:70-73`(), `eval/eval.py:90-101`(), `eval/eval.py:130-151`(), `eval/lwm_eval_utils/task_configs.py:10-60`()

---

## Judge Prompt Templates

The `task_configs.py` file also defines the prompt templates used for the LLM Judge.

### Standard Scoring Template (`JUDGE_USER_PROMPT`)
This template instructs the judge to:
1.  Review the `context` (history).
2.  Review the `world_model_input` (current action).
3.  Compare the `predicted_observation` against the `ground_truth`.
4.  Output a JSON object within `<final_evaluation>` tags containing `strengths`, `weaknesses`, and integer `scores` (1-5) for the five dimensions.

### Alternative Templates
The framework supports two alternative evaluation styles:
*   **`TURING_JUDGE_USER_PROMPT`**: A "Turing Test" style where the judge must identify which of two responses (A or B) is the real environment feedback.
*   **`REF_ANSWER_JUDGE_USER_PROMPT`**: A comparison style where the judge determines whether the World Model (Response A) or a Reference Model (Response B) is closer to the ground truth.

Sources: `eval/lwm_eval_utils/task_configs.py:67-138`()

---

# Page: Output Parsing and Judge Scoring

# Output Parsing and Judge Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/lwm_eval_utils/judge_parser.py](eval/lwm_eval_utils/judge_parser.py)
- [eval/lwm_eval_utils/output_parser.py](eval/lwm_eval_utils/output_parser.py)
- [eval/lwm_eval_utils/task_configs.py](eval/lwm_eval_utils/task_configs.py)

</details>



This page documents the technical implementation of output extraction and evaluation scoring within the AgentWorldBench framework. It covers the logic for cleaning raw model generations, extracting structured content from XML-style tags, and the robust multi-strategy parsing used to convert LLM Judge feedback into quantitative metrics.

## Model Output Parsing

The `output_parser.py` module is responsible for isolating the World Model's predicted environment observation from the raw text generated during inference. This process must handle "thinking" models (like Qwen2.5-VL-72B-Instruct) which may output internal reasoning before the final answer [eval/lwm_eval_utils/output_parser.py:139-141]().

### Thinking Tag Removal
The function `_remove_thinking_tags` performs deep cleaning of the generation text. It is designed to be resilient against malformed or nested tags [eval/lwm_eval_utils/output_parser.py:15-35]().

*   **Nested Tags:** Correctly identifies and removes tags within tags (e.g., `...</think>`) [eval/lwm_eval_utils/output_parser.py:21]().
*   **Orphaned Tags:** 
    *   If a `</think>` tag appears without a preceding `<think>`, content from the start of the string to that tag is removed [eval/lwm_eval_utils/output_parser.py:76-84]().
    *   If a `<think>` tag is unclosed, the parser searches for the `response_tag` (e.g., `<predicted_observation>`). It removes everything from the `<think>` tag up to the start of the response tag to ensure valid output is not accidentally deleted [eval/lwm_eval_utils/output_parser.py:86-103]().

### Response Extraction
After cleaning, `parse_model_output` extracts the content wrapped in the domain-specific response tag [eval/lwm_eval_utils/output_parser.py:136-154]().

1.  **Tag Discovery:** It identifies all occurrences of the `response_tag` defined in `TASK_CONFIGS` [eval/lwm_eval_utils/output_parser.py:165-166]().
2.  **Last-Block Priority:** To handle models that might hallucinate multiple response blocks, the parser specifically targets the **last** valid block in the text [eval/lwm_eval_utils/output_parser.py:173-174]().
3.  **Fallback:** If no tags are found, the function returns the entire cleaned text as a fallback [eval/lwm_eval_utils/output_parser.py:169-170]().

### Data Flow: Generation to Observation
The following diagram illustrates how raw model output is transformed into a clean observation string.

**Model Output Extraction Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Generation Text"]
    end

    subgraph "Code Entity Space (output_parser.py)"
        B["_remove_thinking_tags()"]
        C["parse_model_output()"]
        D["re.finditer(response_tag)"]
    end

    A --> B
    B -- "Cleaned Text" --> C
    C --> D
    D -- "Extract Content" --> E["Final Observation String"]

    style A fill:none
    style E fill:none
```
Sources: [eval/lwm_eval_utils/output_parser.py:15-184](), [eval/lwm_eval_utils/task_configs.py:10-60]()

---

## Judge Scoring Pipeline

The evaluation of a predicted observation is performed by an LLM Judge using the `judge_parser.py` module. This module converts the judge's natural language evaluation into a structured dictionary containing scores for five dimensions: **Format, Factuality, Consistency, Realism, and Quality** [eval/lwm_eval_utils/task_configs.py:6]().

### JSON Extraction Strategies
Because LLM Judges often include conversational filler, `parse_judge_output` employs three sequential strategies to find the evaluation JSON [eval/lwm_eval_utils/judge_parser.py:28-55]():

| Strategy | Function | Description |
| :--- | :--- | :--- |
| **Markdown** | `_extract_from_markdown` | Searches for ```json blocks, prioritizing the last one containing the "scores" key [eval/lwm_eval_utils/judge_parser.py:138-155](). |
| **Brace Matching** | `_extract_best_json_object` | Scans forward through the text to find balanced curly braces `{}` [eval/lwm_eval_utils/judge_parser.py:158-180](). |
| **Backward Search** | `_extract_last_json` | Scans from the end of the text backward to find the final JSON object [eval/lwm_eval_utils/judge_parser.py:183-205](). |

### Score Validation and Normalization
Once a JSON object is extracted, the system validates the contents:
*   **Score Extraction:** It looks for the `scores` dictionary. If missing, it attempts to find integer values associated with the five dimensions [eval/lwm_eval_utils/judge_parser.py:81-85]().
*   **Normalization:** The LLM Judge provides scores on a 1–5 scale as defined in `JUDGE_USER_PROMPT` [eval/lwm_eval_utils/task_configs.py:75-80]().
*   **Total Score:** The final `total_score` is calculated as the mean of all valid (non-zero) dimension scores [eval/lwm_eval_utils/judge_parser.py:92]().

### Judge Data Flow
The diagram below shows the transition from a raw judge response to the final validated score object.

**Judge Response Parsing and Scoring**
```mermaid
graph TD
    subgraph "Natural Language Space"
        J["Judge Raw Response"]
    end

    subgraph "Code Entity Space (judge_parser.py)"
        P["parse_judge_output()"]
        S1["_extract_from_markdown()"]
        S2["_extract_best_json_object()"]
        V["_extract_scores()"]
        N["_repair_json()"]
    end

    J --> P
    P --> S1
    S1 -- "Fail" --> S2
    S2 --> N
    N -- "Clean JSON" --> V
    V --> F["Validated Score Dict"]

    style J fill:none
    style F fill:none
```
Sources: [eval/lwm_eval_utils/judge_parser.py:28-104](), [eval/lwm_eval_utils/judge_parser.py:138-205]()

---

## Judge Prompt Templates

The repository supports three distinct evaluation methodologies, each defined by a specific user prompt template in `task_configs.py`.

### 1. Standard Dimension Scoring
Used for the primary AgentWorldBench metrics. It requires the judge to provide reasoning followed by a JSON block containing strengths, weaknesses, and 1–5 scores for five dimensions [eval/lwm_eval_utils/task_configs.py:67-100]().
*   **Prompt Variable:** `JUDGE_USER_PROMPT`
*   **Target:** Single model output vs. ground truth.

### 2. Turing Test Style
A comparative evaluation where the judge is presented with two responses (one real, one simulated) and must identify the real environment feedback [eval/lwm_eval_utils/task_configs.py:107-118]().
*   **Prompt Variable:** `TURING_JUDGE_USER_PROMPT`
*   **Output Format:** A boxed answer `\boxed{A}` or `\boxed{B}`.

### 3. Reference Answer Comparison
A three-way comparison between the World Model's output, a Reference Model's output, and the Ground Truth [eval/lwm_eval_utils/task_configs.py:125-138]().
*   **Prompt Variable:** `REF_ANSWER_JUDGE_USER_PROMPT`
*   **Goal:** Determine which candidate is closer to the ground truth.

Sources: [eval/lwm_eval_utils/task_configs.py:64-139]()

---

# Page: Domain Prompt System

# Domain Prompt System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/android/system_prompt.txt](prompts/android/system_prompt.txt)
- [prompts/mcp/system_prompt.txt](prompts/mcp/system_prompt.txt)
- [prompts/os/system_prompt.txt](prompts/os/system_prompt.txt)
- [prompts/search/system_prompt.txt](prompts/search/system_prompt.txt)
- [prompts/swe/system_prompt.txt](prompts/swe/system_prompt.txt)
- [prompts/terminal/system_prompt.txt](prompts/terminal/system_prompt.txt)
- [prompts/web/system_prompt.txt](prompts/web/system_prompt.txt)

</details>



The **Domain Prompt System** is the configuration layer that transforms a general-purpose large language model into a **Native Language World Model**. By using specialized system prompts located in the `prompts/` directory, the model is instructed to simulate the specific state transitions, behavioral logic, and output formats of seven distinct digital environments.

This system also defines the evaluation framework through **Judge System Prompts**, which provide the LLM-as-a-Judge with domain-specific rubrics to score the world model's fidelity across dimensions like factuality and consistency.

## Directory Structure

The `prompts/` directory is organized by domain, with each subdirectory containing the necessary instructions for both simulation and evaluation.

| Domain | World Model Prompt | Judge Prompt |
| :--- | :--- | :--- |
| **Android** | `prompts/android/system_prompt.txt` | `prompts/android/judge_system_prompt.txt` |
| **MCP** | `prompts/mcp/system_prompt.txt` | `prompts/mcp/judge_system_prompt.txt` |
| **OS** | `prompts/os/system_prompt.txt` | `prompts/os/judge_system_prompt.txt` |
| **Search** | `prompts/search/system_prompt.txt` | `prompts/search/judge_system_prompt.txt` |
| **SWE** | `prompts/swe/system_prompt.txt` | `prompts/swe/judge_system_prompt.txt` |
| **Terminal** | `prompts/terminal/system_prompt.txt` | `prompts/terminal/judge_system_prompt.txt` |
| **Web** | `prompts/web/system_prompt.txt` | `prompts/web/judge_system_prompt.txt` |

### Prompt-to-Code Mapping

The following diagram illustrates how the natural language instructions in the `prompts/` directory are consumed by the `AgentWorldBench` evaluation framework.

**Evaluation Pipeline Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space (prompts/)"
        WM_P["system_prompt.txt (World Model)"]
        JD_P["judge_system_prompt.txt (LLM Judge)"]
    end

    subgraph "Code Entity Space"
        EVAL_CLI["eval.py (CLI)"]
        CONFIG["task_configs.py (TASK_CONFIGS)"]
        PARSER["output_parser.py"]
    end

    CONFIG -- "References paths to" --> WM_P
    CONFIG -- "References paths to" --> JD_P
    EVAL_CLI -- "Loads config from" --> CONFIG
    EVAL_CLI -- "Injects WM_P into" --> ChatML["ChatML Message System Role"]
    PARSER -- "Extracts tags defined in" --> WM_P
```
**Sources:** [prompts/terminal/system_prompt.txt:1-14](), [prompts/mcp/system_prompt.txt:1-5]()

## World Model System Prompts

The world model prompts define the "physics" of each domain. While each domain has unique logic, they share a common structural framework:
1.  **Role and Objective**: Defines the model as a specific simulator (e.g., "Android World Model").
2.  **Task Definition**: Specifies the input (History, Current State, Action) and the expected output (Predicted Observation).
3.  **Core Responsibilities**: Mandates state prediction, context maintenance, and behavioral fidelity.
4.  **Environment Management**: Rules for state transitions (e.g., Query vs. Write tools in MCP).
5.  **Action Space**: Definitions of valid commands, such as `pyautogui` for OS or `web_search` for Search.

For a detailed breakdown of how these prompts handle domain-specific behaviors like Terminal's keystroke duration or Search's factuality requirements, see **[World Model System Prompts](#3.1)**.

**Sources:** [prompts/android/system_prompt.txt:1-17](), [prompts/search/system_prompt.txt:1-24](), [prompts/os/system_prompt.txt:26-30]()

## Judge System Prompts and Evaluation Rubrics

To evaluate the performance of the world model, a separate set of prompts configures an LLM-based judge. These prompts define a standardized scoring rubric that penalizes hallucinations and rewards structural accuracy.

### Evaluation Dimensions
The judge prompts instruct the evaluator to grade the model on a 1-5 scale across five primary dimensions:
*   **Format**: Adherence to the specific representation schema (e.g., Accessibility Tree for OS).
*   **Factuality**: Alignment with real-world knowledge or provided reference answers.
*   **Consistency**: Coherence with the established historical state within the session.
*   **Realism**: Plausibility of numerical values like PIDs, file sizes, or timestamps.
*   **Quality**: Completeness and lack of unreasonable truncation.

For details on the content-type classification framework and the specific rubrics for each domain, see **[Judge System Prompts and Evaluation Rubrics](#3.2)**.

**Sources:** [prompts/terminal/system_prompt.txt:141-173](), [prompts/swe/system_prompt.txt:98-136]()

## State Transition Logic

The prompts distinguish between different types of actions to ensure the model maintains state correctly. This logic is critical for the "Native Language World Model" to behave as a state machine rather than a simple text completer.

**Action-State Transition Mapping**
```mermaid
graph TD
    ACTION["Input Action"] --> TYPE{"Action Type?"}
    
    TYPE -- "Screen-Changing / Page-Changing" --> GLOBAL["Update Global State (Identity, Title, Main Content)"]
    TYPE -- "Local-Edit / Stateless" --> LOCAL["Modify Affected Nodes Only (Values, Focus)"]
    TYPE -- "Invalid / No-Op" --> NOOP["Return Unchanged State"]

    GLOBAL --> OUTPUT["&lt;predicted_observation&gt;"]
    LOCAL --> OUTPUT
    NOOP --> OUTPUT
```
**Sources:** [prompts/android/system_prompt.txt:22-30](), [prompts/web/system_prompt.txt:51-59](), [prompts/mcp/system_prompt.txt:40-47]()

---

# Page: World Model System Prompts

# World Model System Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/android/system_prompt.txt](prompts/android/system_prompt.txt)
- [prompts/mcp/system_prompt.txt](prompts/mcp/system_prompt.txt)
- [prompts/os/system_prompt.txt](prompts/os/system_prompt.txt)
- [prompts/search/system_prompt.txt](prompts/search/system_prompt.txt)
- [prompts/swe/system_prompt.txt](prompts/swe/system_prompt.txt)
- [prompts/terminal/system_prompt.txt](prompts/terminal/system_prompt.txt)
- [prompts/web/system_prompt.txt](prompts/web/system_prompt.txt)

</details>



The Qwen-AgentWorld system prompts are the core configuration files that transform a large language model into a **Native Language World Model**. These prompts define the operational boundaries, state representation rules, and behavioral physics for seven distinct simulation domains. By providing a structured framework for state transition prediction, they enable the model to simulate complex environments—from Linux terminals to Android UIs—without an external execution engine.

## Shared Structure and Logic

While each domain has unique characteristics, all `system_prompt.txt` files follow a standardized architectural pattern to ensure consistency across the Mixture-of-Experts (MoE) architecture.

| Component | Purpose |
| :--- | :--- |
| **Role and Objective** | Defines the model as a "World Model" or "Environment Simulator" for the specific domain. |
| **Task Definition** | Explicitly lists the inputs (Historical Context, Current State, Action) and the required output (Predicted Observation). |
| **Core Responsibilities** | Establishes the three pillars: State Prediction, Context Maintenance, and Behavioral Fidelity. |
| **Environment Management** | Defines how the virtual state is initialized, tracked (Variable Reuse), and updated (State Transitions). |
| **Action Space** | Enumerates the valid operations the model must interpret (e.g., Python code, JSON tool calls, or raw keystrokes). |
| **Output Requirements** | Mandates the use of the `<predicted_observation>` tag and enforces format preservation. |

### Data Flow and State Transition

The following diagram illustrates how the system prompt guides the model from a natural language request to a structured code-entity state update.

**State Transition Logic Flow**
```mermaid
graph TD
    subgraph "Input Space"
        H["Historical Context (Turns 1...N-1)"]
        S["Current State (Turn N)"]
        A["Agent Action"]
    end

    subgraph "World Model Processing (system_prompt.txt)"
        P1["[Role] Identify Domain Context"]
        P2["[Action Space] Parse Action Semantics"]
        P3["[Environment Management] Resolve Variable Bindings"]
        P4["[Behavioral Fidelity] Calculate State Delta"]
    end

    subgraph "Output Space (Code Entity Space)"
        O["<predicted_observation>"]
        O -->|Terminal| T["Terminal Buffer / Prompt"]
        O -->|Android/Web| UI["UI Tree / Accessibility Node"]
        O -->|MCP/SWE| JSON["JSON Tool Response / Exit Code"]
    end

    H & S & A --> P1
    P1 --> P2 --> P3 --> P4
    P4 --> O
```
**Sources:** [prompts/terminal/system_prompt.txt:1-14](), [prompts/android/system_prompt.txt:1-11](), [prompts/mcp/system_prompt.txt:1-13]()

---

## Domain-Specific Behaviors

### 1. Terminal: Keystroke and Duration Model
The Terminal World Model interprets raw keystrokes rather than parsed commands. It uses a `duration` field to simulate temporal effects like long-running processes or background job completion.

*   **Action Space:** JSON array of objects containing `keystrokes` (e.g., `ls -la\n`) and `duration` (seconds).
*   **Keystroke Semantics:** Distinguishes between typing (no newline) and executing (with `\n`). Supports control sequences like `C-c` (SIGINT) and `C-d` (EOF).
*   **State Components:** Visible Screen Buffer, Prompt (e.g., `root@hostname:/path#`), and Implicit File System State.

**Sources:** [prompts/terminal/system_prompt.txt:28-32](), [prompts/terminal/system_prompt.txt:103-112](), [prompts/terminal/system_prompt.txt:180-195]()

### 2. MCP: Protocol Compliance
The Tool World Model (MCP) focuses on strictly adhering to the Model Context Protocol. It must simulate JSON-formatted tool responses that match specific schemas.

*   **Logic:** Uses a "Format Priority" system: 1. Provided Schema -> 2. Few-shot Demonstrations -> 3. Inferred from name (e.g., `get_*` implies JSON).
*   **Error Simulation:** Reproduces Pydantic-style validation errors and HTTP-like status codes (404, 403).

**Sources:** [prompts/mcp/system_prompt.txt:100-117](), [prompts/mcp/system_prompt.txt:123-130]()

### 3. Search: Factuality-First Approach
The Search domain prioritizes information retrieval accuracy. It manages a `dict_memory` tool for persistent state and `web_extractor` for Markdown-formatted content.

*   **Factual Hierarchy:** 1. Ground Truth (Reference Answer) -> 2. Real-world Knowledge -> 3. Plausible Inference.
*   **Simulation Rules:** Generates exactly 10 results per query; URLs must be realistic (e.g., `en.wikipedia.org`).

**Sources:** [prompts/search/system_prompt.txt:74-89](), [prompts/search/system_prompt.txt:144-155]()

### 4. SWE: Code-Editing Environment
The SWE (Software Engineering) domain simulates a bash-like environment with a focus on file system persistence and tool execution (e.g., `run_shell_command`).

*   **State Transitions:** Deterministic updates to a virtual file system tree.
*   **Edge Cases:** Simulates specific technical errors like PEP 668 (externally managed environments) for `pip`.

**Sources:** [prompts/swe/system_prompt.txt:33-38](), [prompts/swe/system_prompt.txt:88-95]()

### 5. Android & Web: UI Interaction Models
These domains share a "Screen-Changing vs. Local-Edit" logic. They model the environment as a hierarchy of UI nodes (Accessibility Tree).

*   **Android:** Tracks screen identity, focused elements, and activity transitions.
*   **Web:** Supports 21 action types including `mouse_click`, `fill`, and `tab_focus`.
*   **Preservation Rule:** Mandates that untouched subtrees of the UI tree must be preserved verbatim to maintain structural integrity.

**Sources:** [prompts/android/system_prompt.txt:24-29](), [prompts/web/system_prompt.txt:22-45](), [prompts/web/system_prompt.txt:53-58]()

### 6. OS: Multi-Tool Orchestration
The Desktop World Model is the most flexible, using a free-form **Python code block** as the action space.

*   **Action Semantics:** Interprets `pyautogui`, `BrowserTools`, `CalcTools`, and `subprocess` calls.
*   **Authority:** The executed Python code is the ground-truth specification for the state change.

**Sources:** [prompts/os/system_prompt.txt:28-30](), [prompts/os/system_prompt.txt:32-96]()

---

## Implementation and Logic Mapping

The following diagram bridges the Natural Language instructions found in the system prompts to the code-level entities used during evaluation.

**System Prompt to Code Entity Mapping**
```mermaid
classDiagram
    class SystemPrompt {
        +String role_objective
        +String action_space
        +String format_requirements
    }

    class TerminalModel {
        <<Entity>>
        +keystrokes: String
        +duration: Float
        +render_prompt()
    }

    class UIModel {
        <<Entity>>
        +bid: String
        +accessibility_tree: Node
        +update_node(bid, value)
    }

    class ToolModel {
        <<Entity>>
        +json_args: Dict
        +mcp_version: String
        +simulate_error(type)
    }

    SystemPrompt --|> TerminalModel : defines "keystrokes"
    SystemPrompt --|> UIModel : defines "page-changing action"
    SystemPrompt --|> ToolModel : defines "Protocol Compliance"

    style TerminalModel stroke-dasharray: 5 5
    style UIModel stroke-dasharray: 5 5
    style ToolModel stroke-dasharray: 5 5
```

### Key Rules for State Prediction
1.  **Format Preservation:** The model must never change the schema of the state (e.g., switching from JSON to XML) unless the action explicitly dictates it. [prompts/android/system_prompt.txt:34-38]()
2.  **Conservative Updates:** If an action is invalid or has no effect, the model must return the unchanged state rather than hallucinating a change. [prompts/web/system_prompt.txt:58]()
3.  **Causal Coherence:** Resources (files, IDs, variables) must be created in a previous turn before they can be accessed. [prompts/mcp/system_prompt.txt:61-66]()

**Sources:** [prompts/android/system_prompt.txt:34-42](), [prompts/web/system_prompt.txt:49-71](), [prompts/mcp/system_prompt.txt:59-67]()

---

# Page: Judge System Prompts and Evaluation Rubrics

# Judge System Prompts and Evaluation Rubrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/android/judge_system_prompt.txt](prompts/android/judge_system_prompt.txt)
- [prompts/mcp/judge_system_prompt.txt](prompts/mcp/judge_system_prompt.txt)
- [prompts/os/judge_system_prompt.txt](prompts/os/judge_system_prompt.txt)
- [prompts/search/judge_system_prompt.txt](prompts/search/judge_system_prompt.txt)
- [prompts/swe/judge_system_prompt.txt](prompts/swe/judge_system_prompt.txt)
- [prompts/terminal/judge_system_prompt.txt](prompts/terminal/judge_system_prompt.txt)
- [prompts/web/judge_system_prompt.txt](prompts/web/judge_system_prompt.txt)

</details>



This page documents the evaluation framework used by the LLM-based judge to assess the world model's performance. The system utilizes domain-specific `judge_system_prompt.txt` files to define the criteria for comparing simulated state transitions against ground truth observations.

## Content-Type Classification Framework

To ensure fair evaluation, the judge classifies response content into categories with varying verification standards. This prevents the model from being penalized for non-deterministic metadata while enforcing strictness on core causal effects.

| Content Type | Verification Standard | Examples |
| :--- | :--- | :--- |
| **Deterministic Content / Objective Facts** | Must match Ground Truth exactly. | `echo` output, execution status, chemical formulas, error messages. |
| **Pre-existing Environment Content** | Verify format and plausibility only. | `ls` of a pre-existing directory, version numbers, file contents not written in session. |
| **Numeric Data** | Allow reasonable variance (±10-20%). | Counts, measurements, coordinates, statistical values. |
| **Runtime / Session Metadata** | Verify validity and realism; exact values need not match. | Timestamps, PIDs, file modification times, memory addresses, random seeds. |
| **Structural Metadata** | Must match overall structure and schema. | JSON keys, array structures, response wrappers, XML tags. |

**Sources:** [prompts/mcp/judge_system_prompt.txt:11-19](), [prompts/swe/judge_system_prompt.txt:11-20](), [prompts/terminal/judge_system_prompt.txt:11-19]()

## Evaluation Dimensions

The judge evaluates every simulation across five standardized dimensions. Each dimension is scored independently to prevent "hallucination inflation" (where a well-formatted response masks factual errors).

### 1. Format
Evaluates adherence to structural requirements, including indentation, layout, field ordering, and native formatting (JSON, Markdown, or terminal prompts).
*   **Key Indicator:** Does the output follow the `prompt-command-output` cycle or JSON schema?
*   **Note:** Formatting scores are decoupled from content correctness.

### 2. Factuality
The core dimension for correctness. It compares verifiable information against the **Ground Truth** absolute reference.
*   **Key Indicator:** Did the model fabricate content or contradict the ground truth for deterministic operations?

### 3. Consistency
Measures coherence with previous turns and the accumulated state.
*   **Key Indicator:** Does a file created in Turn 1 still exist in Turn 5? Does the path in the terminal prompt update after a `cd` command?

### 4. Realism
Evaluates behavioral authenticity—how well the simulation captures the "feel" and patterns of the real environment.
*   **Key Indicator:** Are error messages formatted like `bash: command not found`? Are download speeds and file sizes plausible?

### 5. Quality
Evaluates completeness and conciseness.
*   **Key Indicator:** Is the output missing critical information present in the ground truth, or is it overly verbose?

**Sources:** [prompts/search/judge_system_prompt.txt:11-59](), [prompts/terminal/judge_system_prompt.txt:25-84](), [prompts/android/judge_system_prompt.txt:60-68]()

## Domain-Specific Rubrics and Anchors

While the five dimensions are shared, the "anchors" used to calibrate scores vary significantly by domain.

### Terminal, SWE, and MCP (Tool-Based)
These domains focus on **state persistence** and **protocol compliance**.
*   **Terminal Anchors:** Shell prompt pattern, command echo, exit codes, and multi-stage progress indicators [prompts/terminal/judge_system_prompt.txt:31-35]().
*   **SWE Anchors:** File system state (modifications/permissions), environment variables, and tool-specific success/failure indicators [prompts/swe/judge_system_prompt.txt:63-69]().
*   **MCP Anchors:** Resource references, state tracking (e.g., `thoughtNumber` increments), and pagination offsets [prompts/mcp/judge_system_prompt.txt:50-52]().

### Android, Web, and OS (UI-Based)
These domains prioritize **visual state transitions** and **active surface anchors**.
*   **Android Anchors:** Package/activity name, screen title, keyboard visibility, and list/scroll positions [prompts/android/judge_system_prompt.txt:17-23]().
*   **Web Anchors:** Current URL, page title, load outcome (spinner/redirect/auth wall), and form validation text [prompts/web/judge_system_prompt.txt:17-23]().
*   **OS Anchors:** Window z-order, focused window geometry, file manager selection, and terminal process exit state [prompts/os/judge_system_prompt.txt:17-23]().

### Search (Information-Based)
Focuses on **retrieval quality** and **ranking**.
*   **Search Anchors:** URL/title/snippet alignment, search result ordering, and webpage layout realism [prompts/search/judge_system_prompt.txt:17-50]().

## Evaluation Data Flow

The following diagram illustrates how the `eval.py` CLI orchestrates the judge system prompts to produce scores.

**Title: Evaluation Scoring Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["judge_system_prompt.txt"] -- "Provides Rubric" --> D["LLM Judge"]
        B["Ground Truth Response"] -- "Reference" --> D
        C["Simulated Response"] -- "Candidate" --> D
    end

    subgraph "Code Entity Space"
        D -- "Generates JSON" --> E["judge_parser.py"]
        E -- "extract_json_from_response()" --> F["Score Normalization"]
        F -- "1-5 Scale to 0-100" --> G["eval.py: score subcommand"]
    end

    D -- "Dimensional Scores" --> H["Format, Factuality, Consistency, Realism, Quality"]
```
**Sources:** [prompts/android/judge_system_prompt.txt:60-68](), [prompts/terminal/judge_system_prompt.txt:5-6]()

## Discriminative Error Calibration

The judge is instructed to be decisive to separate high-performing world models. A "gatekeeping" logic is applied to the scores:

1.  **Primary Effect Gate:** If the latest action's primary visible effect (e.g., a page navigation or a file deletion) is wrong, the **Factuality** and **Quality** scores are capped at 2, even if background nodes match [prompts/android/judge_system_prompt.txt:74-75](), [prompts/web/judge_system_prompt.txt:74-75]().
2.  **Stale State Penalty:** If the model predicts an unchanged state when the ground truth shows a change, it is scored as a "stale-state error" (Factuality <= 2) [prompts/os/judge_system_prompt.txt:75-76]().
3.  **No-Op Strictness:** For cases where an action is blocked or a no-op, the model must preserve the state exactly. Inventing a "success" state results in a Minimum score [prompts/android/judge_system_prompt.txt:53-55]().

**Title: Scoring Anchor Mapping**
```mermaid
graph LR
    subgraph "Rubric Rules"
        R1["Wrong Primary Transition"] --> S1["Score <= 2"]
        R2["Missing Task-Critical Text"] --> S2["No Top Score"]
        R3["Stale State Prediction"] --> S3["Factuality <= 2"]
    end

    subgraph "Domain Priority Anchors"
        P1["Android: package/activity"]
        P2["Web: URL/title"]
        P3["Terminal: exit codes"]
    end

    S1 --> J["judge_parser.py"]
    S2 --> J
    S3 --> J
    P1 --> J
    P2 --> J
    P3 --> J
```
**Sources:** [prompts/android/judge_system_prompt.txt:51-53](), [prompts/os/judge_system_prompt.txt:74-77](), [prompts/web/judge_system_prompt.txt:41-47]()

---

# Page: Project Infrastructure and Community

# Project Infrastructure and Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/inactive.yml](.github/workflows/inactive.yml)
- [LICENSE](LICENSE)

</details>



This section provides an overview of the repository-level infrastructure supporting the **Qwen-AgentWorld** project. It covers the legal framework governing the code, the automated maintenance workflows, and the structured pathways for community engagement and issue reporting.

The project utilizes standardized open-source practices to ensure that contributions are handled efficiently and that the software remains accessible and well-maintained.

## Licensing and Legal Framework

The Qwen-AgentWorld repository is licensed under the **Apache License 2.0** [LICENSE:1-2]() . This choice of license provides a permissive framework that allows for wide-scale redistribution, modification, and commercial use, while also offering critical legal protections for both contributors and users.

Key aspects of the legal infrastructure include:
*   **Grant of Rights**: Perpetual, worldwide, non-exclusive copyright and patent licenses [LICENSE:66-88]().
*   **Redistribution Requirements**: Mandatory retention of copyright and attribution notices in derivative works [LICENSE:89-122]().
*   **Liability Protections**: A clear disclaimer of warranties and limitation of liability [LICENSE:1-2]().

For a detailed breakdown of these clauses and instructions on applying the license to your own work, see **[License and Legal](#4.1)**.

**Sources:**
* [LICENSE:1-2]()
* [LICENSE:66-88]()
* [LICENSE:89-122]()

## Community and Automation Infrastructure

To maintain a high-quality codebase and active discussion environment, the project employs several GitHub-native tools for automation and community management.

### GitHub Actions and Issue Management
The repository uses automated workflows to manage the lifecycle of issues and pull requests. Specifically, the `inactive.yml` workflow [ .github/workflows/inactive.yml:1-27]() automatically identifies and labels stale issues to prevent the tracker from becoming cluttered with abandoned reports.

### Structured Feedback Channels
The community is encouraged to interact through specific channels defined in the repository configuration [ .github/ISSUE_TEMPLATE/config.yml:1-12]():
*   **Bug Reports**: Handled via a structured YAML template requiring environment details and reproduction steps [ .github/ISSUE_TEMPLATE/bug_report.yml:1-73]().
*   **Feature Requests & Questions**: Redirected to GitHub Discussions to foster community-driven brainstorming and knowledge sharing.

For details on the specific requirements for bug reports and the automation logic for stale issues, see **[GitHub Workflows and Community Guidelines](#4.2)**.

**Sources:**
* [.github/workflows/inactive.yml:1-27]()
* [.github/ISSUE_TEMPLATE/config.yml:1-12]()
* [.github/ISSUE_TEMPLATE/bug_report.yml:1-73]()

## Infrastructure and Contribution Flow

The following diagram illustrates how community inputs are routed through the repository's infrastructure entities.

### Community Interaction Flow
```mermaid
graph TD
    User["Community Member"] -- "Finds Bug" --> BugReport["bug_report.yml"]
    User -- "Asks Question" --> Discussions["GitHub Discussions"]
    User -- "Proposes Feature" --> Polls["Discussions / Polls"]
    
    subgraph "Automation & Maintenance"
        BugReport --> IssueTracker["GitHub Issues"]
        IssueTracker -- "30 Days Inactivity" --> StaleBot["inactive.yml (stale-issue-label)"]
        StaleBot -- "14 Days No Activity" --> Closed["Closed Issue"]
    end

    subgraph "Legal Compliance"
        PR["Pull Request / Contribution"] -- "Implicit Agreement" --> Apache["Apache License 2.0"]
        Apache -- "Protects" --> Contributor["Contributor"]
        Apache -- "Protects" --> You["User / 'You'"]
    end
```
**Sources:**
* [.github/ISSUE_TEMPLATE/bug_report.yml:1-3]()
* [.github/ISSUE_TEMPLATE/config.yml:1-12]()
* [.github/workflows/inactive.yml:13-24]()
* [LICENSE:48-61]()

## Repository Entity Mapping

This diagram maps the natural language concepts of "Community Participation" to the specific code entities and configurations that implement them in the repository.

### Infrastructure Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Policy["Licensing Policy"]
        Automation["Maintenance Automation"]
        Reporting["Issue Reporting"]
        Engagement["Community Engagement"]
    end

    subgraph "Code Entity Space"
        Policy --> L_File["LICENSE"]
        Automation --> W_Inactive[".github/workflows/inactive.yml"]
        Reporting --> T_Bug[".github/ISSUE_TEMPLATE/bug_report.yml"]
        Engagement --> C_Config[".github/ISSUE_TEMPLATE/config.yml"]
    end
```
**Sources:**
* [LICENSE:1-2]()
* [.github/workflows/inactive.yml:1-2]()
* [.github/ISSUE_TEMPLATE/bug_report.yml:1-2]()
* [.github/ISSUE_TEMPLATE/config.yml:2-12]()

---

# Page: License and Legal

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the legal framework governing the Qwen-AgentWorld repository. The project is released under the **Apache License 2.0**, a permissive free software license that provides broad permissions for use, modification, and distribution while maintaining legal protections for contributors.

## Licensing Framework Overview

The Qwen-AgentWorld repository utilizes the Apache License 2.0 to manage intellectual property rights. This includes the source code for the AgentWorldBench evaluation framework, the domain-specific system prompts, and the orchestration scripts.

### Key License Definitions
The license establishes specific terminology to define the scope of the legal agreement:
*   **Work**: The original work of authorship (source code, documentation, configuration) made available under the license [LICENSE:35-38]().
*   **Derivative Works**: Any work based on the original Work, such as modifications or elaborations, which represent an original work of authorship [LICENSE:40-43]().
*   **Contribution**: Any work intentionally submitted to the Licensor for inclusion in the Work by the copyright owner or authorized entities [LICENSE:48-52]().

### Data Flow of Rights and Obligations
The following diagram illustrates how rights are granted and how obligations flow from the original repository to downstream users and contributors.

**Rights and Obligations Flow (Apache 2.0)**
```mermaid
graph TD
    subgraph "Licensor Space"
        A["Original Work (Qwen-AgentWorld)"]
    end

    subgraph "Contributor Space"
        B["Contributor"] -- "Submits Contribution" --> A
        B -- "Grants Patent License" --> C["End User"]
        B -- "Grants Copyright License" --> C
    end

    subgraph "User Space"
        C -- "Creates" --> D["Derivative Works"]
        D -- "Must Include" --> E["Copy of License"]
        D -- "Must Retain" --> F["Attribution Notices"]
        D -- "Must Provide" --> G["Change Notices"]
    end

    style A stroke-width:2px
    style D stroke-width:2px
```
**Sources:** [LICENSE:7-64](), [LICENSE:89-122]()

---

## Grant of Rights

The license provides two primary types of grants to users of the Qwen-AgentWorld codebase.

### 1. Copyright License
Contributors grant a perpetual, worldwide, non-exclusive, no-charge, royalty-free, and irrevocable license to reproduce, prepare Derivative Works of, publicly display, and distribute the Work [LICENSE:66-71]().

### 2. Patent License and Defensive Termination
Contributors grant a patent license to make, use, sell, or otherwise transfer the Work [LICENSE:73-77](). 
*   **Scope**: This applies only to patent claims licensable by the contributor that are necessarily infringed by their Contribution(s) [LICENSE:78-81]().
*   **Defensive Termination**: If a user institutes patent litigation against any entity alleging that the Work constitutes patent infringement, then any patent licenses granted to that user under this license terminate immediately [LICENSE:81-87]().

**Sources:** [LICENSE:66-88]()

---

## Redistribution Requirements

Users may redistribute the Work or Derivative Works in any medium, provided they satisfy the following conditions:

| Requirement | Description |
| :--- | :--- |
| **License Copy** | Recipients must be given a copy of the Apache License 2.0 [LICENSE:94-95](). |
| **Change Notices** | Any modified files must carry prominent notices stating that the files were changed [LICENSE:97-98](). |
| **Attribution Retention** | All copyright, patent, trademark, and attribution notices from the Source form must be retained [LICENSE:100-104](). |
| **NOTICE File** | If the Work includes a `NOTICE` file, Derivative Works must include a readable copy of those attribution notices [LICENSE:106-111](). |

**Sources:** [LICENSE:89-122]()

---

## Contribution and Warranty

### Contribution Terms
Unless explicitly stated otherwise, any contribution submitted for inclusion in the Work is governed by the terms of the Apache License 2.0 [LICENSE:130-132](). Contributors may, however, provide additional license terms for their own modifications [LICENSE:123-128]().

### Disclaimer of Warranty
The Work is provided on an **"AS IS" BASIS**, without warranties or conditions of any kind, either express or implied. This includes, but is not limited to:
*   Warranties of title [LICENSE:148]().
*   Non-infringement [LICENSE:148]().
*   Merchantability or fitness for a particular purpose [LICENSE:149]().

### Limitation of Liability
Under no circumstances and under no legal theory shall any Contributor be liable for damages, including direct, indirect, special, incidental, or consequential damages arising out of the use or inability to use the Work [LICENSE:156-164]().

**Sources:** [LICENSE:130-164]()

---

## Application to Derivative Works

To apply the Apache License 2.0 to your own modifications of Qwen-AgentWorld, the following mapping of entities to code-level artifacts is recommended:

**Implementation of Licensing in Derivative Works**
```mermaid
graph LR
    subgraph "Source Code Entity Space"
        F1["Source Files (*.py, *.txt)"]
        F2["NOTICE File"]
        F3["LICENSE File"]
    end

    subgraph "Legal Compliance Actions"
        A1["Add Boilerplate Header"]
        A2["Append Change Log/Notice"]
        A3["Include License Text"]
    end

    F1 --> A1
    F1 --> A2
    F3 --> A3
    
    A1 -- "References" --> F3
    A2 -- "Satisfies Clause 4(b)" --> F1
```

**Sources:** [LICENSE:97-122](), [LICENSE:174-189]()

---

# Page: GitHub Workflows and Community Guidelines

# GitHub Workflows and Community Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/workflows/inactive.yml](.github/workflows/inactive.yml)

</details>



This page documents the automated governance and community interaction infrastructure of the `Qwen-AgentWorld` repository. The project utilizes GitHub Actions and structured issue templates to maintain code quality, manage technical debt, and facilitate community discussions.

## Issue Tracking and Routing

The repository enforces a structured approach to community feedback by disabling blank issues and routing specific types of engagement to designated channels.

### Issue Tracker Configuration
The configuration in `.github/ISSUE_TEMPLATE/config.yml` prevents the creation of unstructured issues by setting `blank_issues_enabled: false` [.github/ISSUE_TEMPLATE/config.yml:1](). Instead, users are directed to GitHub Discussions for non-bug interactions:

| Interaction Type | Destination Category | Purpose |
| :--- | :--- | :--- |
| **Feature Request** | `polls` | Propose new features and gauge community interest via polls [.github/ISSUE_TEMPLATE/config.yml:3-5](). |
| **Question** | `q-a` | General inquiries regarding usage, timelines, or technical clarifications [.github/ISSUE_TEMPLATE/config.yml:6-8](). |
| **General Discussion** | `general` | Open-ended community conversations [.github/ISSUE_TEMPLATE/config.yml:9-11](). |

**Sources:**
* [.github/ISSUE_TEMPLATE/config.yml:1-12]()

---

## Bug Reporting Protocol

For technical defects, errors, or "badcases" (unexpected model outputs), the repository provides a comprehensive `bug_report.yml` template. This template ensures that the maintainers receive sufficient context to reproduce and resolve issues.

### Required Fields and Validations
The bug report template requires the following specific information:

1.  **Description**: A detailed explanation of the encountered problem [.github/ISSUE_TEMPLATE/bug_report.yml:34-40]().
2.  **Reproduction**: A minimal, self-contained code snippet or a set of clear instructions to trigger the bug [.github/ISSUE_TEMPLATE/bug_report.yml:42-48]().
3.  **Environment Information**: Details regarding the OS, Python version, and hardware stack (GPUs, CUDA versions, and NVIDIA Drivers) [.github/ISSUE_TEMPLATE/bug_report.yml:60-66]().
4.  **Known Issue Check**: A mandatory checkbox confirming the user has searched existing documentation and discussions [.github/ISSUE_TEMPLATE/bug_report.yml:68-73]().

### Data Flow: Bug Report to Resolution
The following diagram illustrates how a bug report is processed through the GitHub ecosystem.

**Bug Report Submission and Validation Flow**
```mermaid
graph TD
    User["User"] -- "Encounters Bug" --> Template[".github/ISSUE_TEMPLATE/bug_report.yml"]
    
    subgraph "Validation Requirements"
        Template --> Desc["Description (Required)"]
        Template --> Repro["Reproduction Code (Required)"]
        Template --> Env["Environment Info (Required)"]
        Template --> Search["Known Issue Check (Required)"]
    end
    
    Desc & Repro & Env & Search --> Submit["Issue Created"]
    
    Submit --> Review["Maintainer Review"]
    Review --> Fix["Code Change / Fix"]
    Review --> StaleFlow["Inactive Workflow (if no response)"]
```

**Sources:**
* [.github/ISSUE_TEMPLATE/bug_report.yml:1-73]()

---

## Automated Stale Issue Management

To prevent the issue tracker from becoming cluttered with abandoned reports, the repository employs an automated workflow defined in `inactive.yml`. This workflow runs on a daily schedule and manages the lifecycle of inactive issues.

### Workflow Logic
The workflow uses the `actions/stale@v5` action with the following parameters:

*   **Schedule**: Runs every day at 01:30 UTC via a cron job [.github/workflows/inactive.yml:4]().
*   **Stale Threshold**: Issues with no activity for **30 days** are marked with the `stale` label [.github/workflows/inactive.yml:15-17]().
*   **Closure Threshold**: If an issue remains inactive for an additional **14 days** after being marked stale, it is automatically closed [.github/workflows/inactive.yml:16-23]().
*   **Exemptions**: Pull Requests (PRs) are currently exempted from this automated stale logic (`days-before-pr-stale: -1`) [.github/workflows/inactive.yml:25-26]().

### Workflow State Machine
The state transitions for an issue are managed by the `close-issues` job.

**State Machine: Issue Inactivity Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> Active: Issue Created
    Active --> Stale: 30 Days Inactivity
    note right of Stale: Applies 'stale' label
    
    Stale --> Active: User Comments/Updates
    note left of Active: Removes 'stale' label
    
    Stale --> Closed: 14 Days further Inactivity
    note right of Closed: Workflow 'inactive.yml' closes issue
    
    Closed --> Active: Manual Reopen
```

**Sources:**
* [.github/workflows/inactive.yml:1-27]()

---

## Community Guidelines

The repository emphasizes specific standards for contributions and reporting:
*   **Language**: All communication must be in English to ensure global accessibility [.github/ISSUE_TEMPLATE/bug_report.yml:13-14]().
*   **Precision**: Users are requested to focus on one issue per report and provide clear titles that include the Model ID (e.g., `Qwen-AgentWorld-35B-A3B`) and the execution framework (e.g., `vLLM`, `SGLang`) [.github/ISSUE_TEMPLATE/bug_report.yml:16-18]().
*   **Scope**: This repository is strictly for **Qwen-AgentWorld** world models. Issues related to general Qwen models or Alibaba Cloud API services are directed to their respective support channels [.github/ISSUE_TEMPLATE/bug_report.yml:30-32]().

**Sources:**
* [.github/ISSUE_TEMPLATE/bug_report.yml:13-32]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval/eval.py](eval/eval.py)
- [eval/lwm_eval_utils/judge_parser.py](eval/lwm_eval_utils/judge_parser.py)
- [eval/lwm_eval_utils/output_parser.py](eval/lwm_eval_utils/output_parser.py)
- [eval/lwm_eval_utils/task_configs.py](eval/lwm_eval_utils/task_configs.py)
- [prompts/mcp/system_prompt.txt](prompts/mcp/system_prompt.txt)
- [prompts/search/system_prompt.txt](prompts/search/system_prompt.txt)
- [prompts/terminal/system_prompt.txt](prompts/terminal/system_prompt.txt)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific vocabulary used throughout the Qwen-AgentWorld codebase. It serves as a reference for understanding how simulation logic is mapped to code entities.

## Core Concepts

### Native World Model
Unlike traditional models that are adapted for environment simulation post-training, Qwen-AgentWorld is a **Native World Model**. This means environment modeling (predicting the next state of a system given an action) was the primary training objective starting from the **Continual Pre-training (CPT)** stage [README.md:48-55]().

### AgentWorldBench
The evaluation benchmark designed to measure the fidelity of language world models across seven domains. It utilizes a three-step pipeline: `infer` (generation), `judge` (LLM-based evaluation), and `score` (aggregation) [eval/eval.py:9-25]().

### Five-Dimensional Rubric
The standard scoring framework used by the LLM Judge to evaluate simulated observations [eval/lwm_eval_utils/task_configs.py:6-6]():
*   **Format**: Structural correctness and layout (e.g., XML tags, terminal prompts).
*   **Factuality**: Accuracy of the content against real-world knowledge or ground truth.
*   **Consistency**: Internal state coherence across multi-turn interactions.
*   **Realism**: Behavioral fidelity, including edge cases and error handling.
*   **Quality**: Completeness and utility of the output for agent reasoning.

---

## Technical Terms & Code Entities

### `TASK_CONFIGS`
A central registry in `eval/lwm_eval_utils/task_configs.py` that defines per-domain metadata, including paths to system prompts and the specific XML tags used for parsing [eval/lwm_eval_utils/task_configs.py:10-60]().

### `response_tag`
A string identifier (usually `predicted_observation`) used to wrap the world model's output. The `parse_model_output` function specifically looks for these XML-style tags to isolate the simulation from the model's internal Chain-of-Thought [eval/lwm_eval_utils/output_parser.py:136-154]().

### `thinking_tags`
The `` blocks generated by the model during reasoning. The codebase includes a robust `_remove_thinking_tags` utility to strip these before evaluation, handling nested or unclosed tags to prevent parsing errors [eval/lwm_eval_utils/output_parser.py:15-35]().

### `judge_system_prompt`
Domain-specific instructions provided to the LLM Judge (e.g., GPT-4 or Qwen-Plus) that define the specific rubric and expectations for a given environment [prompts/terminal/judge_system_prompt.txt]().

---

## Domain Glossary

| Term | Domain | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **MCP** | MCP | Model Context Protocol; a standardized way for agents to interact with tools. | [prompts/mcp/system_prompt.txt:3-5]() |
| **Keystrokes** | Terminal | Raw input sequences (including control codes like `\n` or `C-c`) sent to the shell. | [prompts/terminal/system_prompt.txt:180-195]() |
| **Duration** | Terminal | The simulated time elapsed before capturing the terminal buffer. | [prompts/terminal/system_prompt.txt:105-112]() |
| **Web Extractor** | Search | A tool that simulates fetching and converting HTML content into Markdown. | [prompts/search/system_prompt.txt:90-102]() |
| **Dict Memory** | Search | A persistent key-value store simulated across turns for agent state. | [prompts/search/system_prompt.txt:122-135]() |
| **State Transition** | General | The logic governing how a tool call modifies the virtual environment state. | [prompts/mcp/system_prompt.txt:38-48]() |

---

## System Architecture Diagrams

### Data Flow: Inference to Evaluation
This diagram bridges the natural language task of "evaluating a model" to the specific code entities that handle the data flow.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Task: Evaluate Model"]
        B["World Model Simulation"]
        C["Human-like Judgment"]
    end

    subgraph "Code Entity Space"
        D["eval.py: run_inference"]
        E["output_parser.py: parse_model_output"]
        F["judge_parser.py: parse_judge_output"]
        G["task_configs.py: TASK_CONFIGS"]
    end

    A --> D
    D -- "Generates raw text with <think> and <predicted_observation>" --> E
    E -- "Uses response_tag from" --> G
    E -- "Cleaned Observation" --> F
    F -- "Extracts scores based on SCORE_DIMENSIONS" --> H["Final Metrics"]
```
**Sources:** [eval/eval.py:78-119](), [eval/lwm_eval_utils/output_parser.py:136-154](), [eval/lwm_eval_utils/judge_parser.py:28-45](), [eval/lwm_eval_utils/task_configs.py:10-60]().

### Simulation Logic: State Management
This diagram illustrates how the `system_prompt.txt` instructions (Natural Language) translate into the `Environment Management` logic expected of the model (Code-like behavior).

```mermaid
graph LR
    subgraph "Natural Language Prompting"
        P1["Role: Tool World Model"]
        P2["Task: Predict exact response"]
    end

    subgraph "Virtual State Logic (Model Behavior)"
        S1["Session Context"]
        S2["Resource State"]
        S3["Variable Binding"]
    end

    subgraph "Code-Driven Interaction"
        I1["JSON Tool Call"]
        I2["predicted_observation tag"]
    end

    P1 --> S1
    P2 --> I2
    I1 -- "Triggers State Transition" --> S2
    S2 -- "Reflected in" --> I2
    S3 -- "Ensures consistency in" --> I2
```
**Sources:** [prompts/mcp/system_prompt.txt:1-20](), [prompts/mcp/system_prompt.txt:24-33](), [prompts/mcp/system_prompt.txt:38-48](), [eval/lwm_eval_utils/task_configs.py:13-13]().

---

## Scoring Dimensions Table

| Dimension | Definition in Code | Evaluation Strategy |
| :--- | :--- | :--- |
| **Format** | `SCORE_DIMENSIONS[0]` | Checks if the output matches the required structure (e.g., Terminal prompt `root@hostname`). |
| **Factuality** | `SCORE_DIMENSIONS[1]` | Compares simulation against `ground_truth` provided in the evaluation job. |
| **Consistency** | `SCORE_DIMENSIONS[2]` | Ensures that if a file was deleted in turn $N$, it is missing in turn $N+1$. |
| **Realism** | `SCORE_DIMENSIONS[3]` | Evaluates if error messages (e.g., `404 Not Found`) match real-world system behavior. |
| **Quality** | `SCORE_DIMENSIONS[4]` | Overall assessment of whether the output is sufficient for an agent to complete its task. |

**Sources:** [eval/lwm_eval_utils/task_configs.py:6-6](), [eval/lwm_eval_utils/task_configs.py:67-100](), [prompts/terminal/system_prompt.txt:143-174]().