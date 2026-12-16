# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/a1_benchmarks_altair_grid.svg](assets/a1_benchmarks_altair_grid.svg)

</details>



**Agents-A1** is a 35B Mixture-of-Experts (MoE) agentic model designed to achieve performance comparable to trillion-parameter systems by scaling the **agent horizon**. Rather than simply increasing parameter counts, the project focuses on scaling long-horizon trajectories and heterogeneous agent abilities.

The repository provides the model weights, technical reports, and a comprehensive evaluation framework covering six distinct domains: long-horizon search, engineering, scientific research, instruction following, general agentic tasks, and scientific agentic tasks.

## Key Capabilities

*   **Agentic Reasoning**: Decomposes complex tasks into sub-steps, plans ahead, and adapts strategies based on intermediate observations [README.md:38-38]().
*   **Native Tool Use**: Supports function calling for seamless interaction with search engines, Python interpreters, and specialized scientific APIs [README.md:39-39]().
*   **Long-Horizon Context**: Trained on agentic trajectories with an average length of **45K tokens**, enabling high coherence in extended workflows [README.md:31-31]().
*   **Heterogeneous Expertise**: Unifies specialized knowledge across six domains through a multi-teacher distillation process [README.md:31-31]().

## System Architecture Highlights

Agents-A1 utilizes a **35B-A3B MoE architecture** [README.md:31-31](). The development process follows a three-stage training recipe to bridge the gap between base model capabilities and specialized agentic performance.

### Training Pipeline
1.  **Full-Domain SFT**: Aligns the base model with general agentic behaviors.
2.  **Domain Teacher Training**: Develops specialized expertise in specific vertical domains.
3.  **Multi-Teacher Distillation**: Uses **Salient Vocabulary Alignment** to transfer knowledge from multiple domain teachers into a single deployable student model.

For a deep dive into the MoE structure and the distillation process, see [Model Architecture & Training](#1.1).

### Natural Language to Code Entity Mapping
The following diagram illustrates how high-level agent concepts map to specific code entities and data structures within the repository.

**Diagram: Concept to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agentic Trajectory"]
        B["Tool Execution"]
        C["Model Evaluation"]
    end

    subgraph "Code Entity Space"
        A1["Long-horizon Knowledge-Action Infrastructure"]
        B1["evaluation/search/tools/"]
        C1["evaluation/run_inference.py"]
    end

    A -- "Implemented via" --> A1
    B -- "Defined in" --> B1
    C -- "Orchestrated by" --> C1
```
Sources: [README.md:31-31](), [evaluation/search/run_inference.py:1-20]()

## Benchmark Performance

Agents-A1 delivers competitive performance against frontier models like GPT-5.5 and DeepSeek-V4-pro. It achieves State-of-the-Art (SOTA) results on several benchmarks, particularly in scientific reasoning and instruction following.

| Category | Benchmark | Agents-A1 Score | Comparison |
| :--- | :--- | :--- | :--- |
| **Search** | Seal0 | **56.36** | 🥇 Overall SOTA |
| **Science** | HiPhO | **46.4** | 🥇 Overall SOTA |
| **Science** | FrontierScience-Olympiad | **79.0** | 🥇 Overall SOTA |
| **Instruction** | IFEval | **94.8** | 🥇 Overall SOTA |
| **General Agent** | GAIA | **96.04** | 🟢 Best in 35B Class |

For a full breakdown of metrics and comparison tables, see [Benchmark Performance](#1.2).

## Repository Organization

The repository is structured to separate the model's core logic from the extensive evaluation suites used to validate its performance.

**Diagram: Repository Structure & Entity Flow**
```mermaid
graph TD
    subgraph "Root"
        R["README.md"]
        L["LICENSE"]
    end

    subgraph "Evaluation Framework"
        E["evaluation/"]
        S["evaluation/search/"]
        T["evaluation/tools/"]
    end

    subgraph "Assets & Docs"
        D["docs/"]
        AS["assets/"]
    end

    R -- "References" --> AS
    E -- "Contains" --> S
    E -- "Contains" --> T
```
Sources: [README.md:1-50](), [assets/a1_benchmarks_altair_grid.svg:1-10]()

## Deployment & Usage

The model is compatible with high-throughput inference engines like **SGLang** and **vLLM**. It supports multi-GPU tensor parallelism and specific reasoning/tool-call parsers to handle its agentic outputs.

For setup instructions and recommended sampling parameters, see [Deployment & Inference](#1.3).

---
**Sources:**
* [README.md:1-151]()
* [LICENSE:1-131]()
* [assets/a1_benchmarks_altair_grid.svg:1-5]()

---

# Page: Model Architecture & Training

# Model Architecture & Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a deep dive into the technical specifications of **Agents-A1**, a 35B Mixture-of-Experts (MoE) model designed to achieve trillion-parameter performance through agent-horizon scaling. It details the three-stage training recipe, the salient vocabulary alignment technique, and the infrastructure supporting long-horizon agentic trajectories.

## 35B-A3B Mixture-of-Experts Architecture

Agents-A1 is built upon a Mixture-of-Experts (MoE) architecture with a total of 35B parameters, utilizing an "A3B" (Active 3B) configuration where only a fraction of parameters are active during inference [README.md:31-32](). This architecture allows the model to maintain the computational efficiency of a 3B-class model while benefiting from the specialized knowledge capacity of a 35B-class model.

### Key Architectural Highlights
*   **Active Parameter Scaling**: While the total capacity is 35B, the MoE routing mechanism ensures high-speed inference, making it suitable for local deployment on consumer-grade hardware [README.md:23-25]().
*   **Long-Context Window**: The architecture is optimized for extended conversations and document processing, supporting the dense information required for multi-turn agentic reasoning [README.md:40-41]().
*   **Native Tool Integration**: The model is architected to handle function calling and tool-use natively, allowing it to interface with code interpreters, search engines, and sandboxed environments [README.md:38-40]().

---

## Three-Stage Training Recipe

The model's performance is derived from a specialized training pipeline that unifies six heterogeneous domains (Search, Engineering, Science, Instruction Following, General Agents, and Scientific Agents) into a single student model [README.md:31-32]().

### Stage 1: Full-Domain Supervised Fine-Tuning (SFT)
The base model undergoes full-domain SFT to align it with broad agentic behaviors. This stage focuses on basic instruction following and the fundamental structure of tool-calling (e.g., generating JSON payloads or specific thought-action-observation loops) [README.md:31-32]().

### Stage 2: Domain Teacher Training
Specialized teacher models are trained for each specific domain. These teachers capture deep expertise in niche areas like molecular screening, materials science, and complex software engineering. These models serve as the high-accuracy "oracles" for the final distillation phase [README.md:31-32]().

### Stage 3: Multi-Teacher Domain-Routed On-Policy Distillation
The final student model is trained using a multi-teacher approach. This involves:
1.  **On-Policy Distillation**: The student generates trajectories which are then evaluated and corrected by the domain-specific teachers.
2.  **Domain Routing**: The training process routes specific tasks to the corresponding teacher to ensure the student learns the optimal reasoning path for each domain.
3.  **Salient Vocabulary Alignment**: A technique used to improve knowledge transfer efficiency by aligning the probability distributions of the student and teacher models over the most critical tokens in the agentic trajectory [README.md:31-32]().

### Training Data Flow
The following diagram illustrates the transition from raw domain data to the final unified agentic model.

**Diagram: Training Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Stage_1:_Base_Alignment"
        A["General_SFT_Data"] --> B["Base_MoE_Model"]
        B --> C["Aligned_Base_Agent"]
    end

    subgraph "Stage_2:_Specialization"
        D1["Search_Data"] --> E1["Search_Teacher"]
        D2["Engineering_Data"] --> E2["Engineering_Teacher"]
        D3["Science_Data"] --> E3["Science_Teacher"]
    end

    subgraph "Stage_3:_Distillation"
        C --> F["Student_Model_(Agents-A1)"]
        E1 -- "On-Policy_Feedback" --> F
        E2 -- "On-Policy_Feedback" --> F
        E3 -- "On-Policy_Feedback" --> F
        F -- "Salient_Vocab_Alignment" --> F
    end

    style F stroke-width:4px
```
*Sources: [README.md:31-32]()*

---

## Long-Horizon Knowledge-Action Infrastructure

Agents-A1 scales the "agent horizon" by producing and learning from trajectories that average **45K tokens** in length [README.md:31-32](). This infrastructure connects four critical components:
1.  **External Knowledge**: Retrieved via search engines and documentation.
2.  **Actions**: Function calls and code execution.
3.  **Observations**: Environment feedback (e.g., shell output, search results).
4.  **Verifier Outcomes**: Success/failure signals from automated judgers or unit tests.

### Knowledge-Action Logic
The model uses a `MultiTurnReactAgent` logic to navigate these long horizons. It decomposes complex tasks into sub-steps, plans ahead, and adapts based on the `observation` received from the environment.

**Diagram: Long-Horizon Agent Loop**
```mermaid
sequenceDiagram
    participant LLM as "Agents-A1 (LLM)"
    participant Tool as "Tool_Dispatcher"
    participant Env as "Environment (Sandbox/Search)"

    rect "Long-Horizon Trajectory (Avg 45K Tokens)"
    LLM->>LLM: "Reasoning / Planning"
    LLM->>Tool: "Action (e.g., execute_code)"
    Tool->>Env: "Execute in Sandbox"
    Env-->>Tool: "Observation (Stdout/Error)"
    Tool-->>LLM: "Observation Feedback"
    LLM->>LLM: "Self-Correction / Verification"
    end
    LLM->>User: "Final Answer"
```
*Sources: [README.md:31-32](), [README.md:38-41]()*

---

## Salient Vocabulary Alignment

To bridge the gap between the "Natural Language Space" (where instructions are given) and the "Code Entity Space" (where tools are executed), Agents-A1 employs **Salient Vocabulary Alignment**. This ensures that the model's internal representations of tool names, API parameters, and code symbols are precisely aligned with the teacher models' expertise.

| Feature | Description |
| :--- | :--- |
| **Target** | High-entropy tokens critical for agentic success (e.g., tool names, specific API arguments). |
| **Mechanism** | Minimizes KL-divergence between student and teacher distributions specifically on "salient" tokens. |
| **Benefit** | Reduces hallucinations in tool calls and improves syntax accuracy in code generation. |

**Diagram: Vocabulary Alignment Bridge**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        A["User_Prompt"] --> B["Intent_Parsing"]
    end

    subgraph "Salient_Alignment_Layer"
        B --> C{"Salient_Token_Selection"}
        C -- "High_Probability" --> D["Teacher_Distribution"]
        C -- "Optimization" --> E["Student_Distribution"]
    end

    subgraph "Code_Entity_Space"
        E --> F["tool_call: google_search"]
        E --> G["tool_call: execute_code"]
        E --> H["tool_call: visit_page"]
    end

    D -. "KL_Divergence_Loss" .-> E
```
*Sources: [README.md:31-32](), [README.md:38-40]()*

---

## Summary of Heterogeneous Domains
The training recipe unifies specialized knowledge from the following domains into the 35B student:

1.  **Long-horizon Search**: Browsing and multi-step information retrieval.
2.  **Engineering**: Code generation, patching, and repository-level reasoning.
3.  **Scientific Research**: Reasoning through Olympiad-level science and research papers.
4.  **Instruction Following**: Strict adherence to multi-constraint prompts.
5.  **General Agentic Tasks**: Everyday assistant tasks and planning.
6.  **Scientific Agentic Tasks**: Using specialized tools like `MatTools` or `MolBench`.

*Sources: [README.md:31-32](), [README.md:45-48]()*

---

# Page: Benchmark Performance

# Benchmark Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/a1_benchmarks_altair_grid.svg](assets/a1_benchmarks_altair_grid.svg)
- [docs/assets/a1_benchmarks_altair_grid.svg](docs/assets/a1_benchmarks_altair_grid.svg)

</details>



Agents-A1 is evaluated across six heterogeneous domains to demonstrate its capabilities in long-horizon reasoning, specialized tool use, and instruction following. Despite its 35B parameter class, it achieves performance parity with trillion-parameter frontier models like GPT-5.5 and DeepSeek-V4-pro [README.md:45-48]().

## Performance Summary Visualization

The following visualization illustrates the performance of Agents-A1 across the evaluation suite, highlighting its State-of-the-Art (SOTA) achievements and its position relative to comparable models.

**Agents-A1 Benchmark Grid**
![Agents-A1 Benchmark Overview](./assets/a1_benchmarks_altair_grid.svg)
*Sources: [assets/a1_benchmarks_altair_grid.svg:1-5]() / [docs/assets/a1_benchmarks_altair_grid.svg:1-5]()*

## Domain-Specific Results

### 1. Long-Horizon Search
This domain evaluates the agent's ability to navigate the web, summarize information, and solve complex multi-step queries using tools like `google_search` and web page visitations [README.md:85-87]().

| Benchmark | Comparable (~35B) | Larger-scale (Frontier) | Agents-A1 (Ours) |
| :--- | :---: | :---: | :---: |
| **BrowseComp** | 74.1 (Nex-N2) | **84.4 (GPT-5.5)** | 75.51 🟢 |
| **XBench-DS-2510** | 82.0 (Nex-N2) | **90.0 (Kimi-K2.6)** | 86.0 🟢 |
| **Seal0** | 49.55 (Nex-N2) | 54.95 (DeepSeek-V4) | **56.36 🥇** |
| **GAIA** | 82.52 (Nex-N2) | **98.06 (DeepSeek-V4)** | 96.04 🟢 |

*Sources: [README.md:89-135]()*

### 2. Engineering & Scientific Research
These benchmarks test the model's proficiency in coding (SciCode) and advanced scientific reasoning (HLE, HiPhO, FrontierScience) [README.md:138-142]().

| Benchmark | Comparable (~35B) | Larger-scale (Frontier) | Agents-A1 (Ours) |
| :--- | :---: | :---: | :---: |
| **SciCode** | 37.7 (Qwen3.5) | **56.1 (GPT-5.5)** | 44.33 🟢 |
| **HLE w/ tools** | 30.1 (Qwen3.6) | **50.5 (GPT-5.5)** | 47.6 🟢 |
| **HiPhO** | 22.1 (Qwen3.6) | 43.6 (DeepSeek-V4) | **46.4 🥇** |
| **FrontierScience-Olympiad** | 56.5 (Nex-N2) | 75.0 (Kimi-K2.6) | **79.0 🥇** |
| **FrontierScience-Research** | 18.0 (Qwen3.6) | 38.0 (DeepSeek-V4) | **40.0 🥇** |

*Sources: [README.md:142-151]()*

### 3. Instruction Following & Agentic Tasks
Evaluates the model's adherence to complex constraints and its reliability in interactive environments [README.md:41-42]().

| Benchmark | Comparable (~35B) | Larger-scale (Frontier) | Agents-A1 (Ours) |
| :--- | :---: | :---: | :---: |
| **IFBench** | 70.2 (Nex-N2) | 78.5 (DeepSeek-V4) | **80.6 🥇** |
| **IFEval** | 85.4 (Qwen3.6) | 92.1 (GPT-5.5) | **94.8 🥇** |
| **MolBench-bind** | 44.2 (Qwen3.5) | **60.1 (Kimi-K2.6)** | 56.8 🟢 |

*Sources: [README.md:45-52]()*

## Data Flow & Evaluation Logic

The evaluation process involves a multi-turn interaction loop where the agent generates thoughts, selects tools, and processes observations.

**Evaluation Trajectory Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query / Benchmark Prompt"]
        ThoughtProcess["Chain-of-Thought Reasoning"]
    end

    subgraph "Code Entity Space"
        Agent["MultiTurnReactAgent Class"]
        ToolRegistry["Tool Dispatcher"]
        PythonTool["SandboxFusion (Python Interpreter)"]
        SearchTool["google_search (Serper API)"]
        WebTool["web_visit (Jina API)"]
    end

    UserQuery --> Agent
    Agent --> ThoughtProcess
    ThoughtProcess --> ToolRegistry
    ToolRegistry --> PythonTool
    ToolRegistry --> SearchTool
    ToolRegistry --> WebTool
    
    PythonTool -- "Observation" --> Agent
    SearchTool -- "Observation" --> Agent
    WebTool -- "Observation" --> Agent
    
    Agent -- "Final Answer" --> Judger["LLM Judger / Metric Aggregator"]
```
*Sources: [README.md:31-33]()*

## Infrastructure and Scaling

The benchmark performance is a direct result of the **Long-Horizon Knowledge-Action Infrastructure**. This system produces agentic trajectories with an average length of **45K tokens**, enabling the model to learn from extended reasoning paths [README.md:31]().

**Training Pipeline Architecture**
```mermaid
graph LR
    subgraph "Knowledge-Action Infrastructure"
        Trajectories["45K Token Trajectories"]
        ExternalKnowledge["External Knowledge"]
        Verifier["Verifier Outcomes"]
    end

    subgraph "Three-Stage Recipe"
        SFT["Stage 1: Full-domain SFT"]
        Teacher["Stage 2: Domain-level Teacher Training"]
        Distill["Stage 3: Multi-teacher On-policy Distillation"]
    end

    subgraph "Model Entities"
        Student["Agents-A1 (35B-A3B MoE)"]
        SalientVocab["Salient Vocabulary Alignment"]
    end

    Trajectories --> SFT
    ExternalKnowledge --> Teacher
    Verifier --> Teacher
    SFT --> Teacher
    Teacher --> Distill
    SalientVocab --> Distill
    Distill --> Student
```
*Sources: [README.md:31-32]()*

## Key Performance Drivers
*   **Mixture-of-Experts (MoE)**: Utilizes a 35B-A3B architecture to maintain efficiency while scaling specialized abilities [README.md:31]().
*   **Domain-Routed Distillation**: Uses multiple teacher models to transfer domain-specific expertise into a single student model [README.md:31]().
*   **Salient Vocabulary Alignment**: Improves the efficiency of knowledge transfer during the distillation phase [README.md:31]().

*Sources: [README.md:31-32]()*

---

# Page: Deployment & Inference

# Deployment & Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a technical guide for deploying the Agents-A1 model using high-performance inference frameworks. Agents-A1 is a 35B Mixture-of-Experts (MoE) model [README.md:31-31]() designed for long-horizon agentic tasks, requiring specific configurations for context handling, tensor parallelism, and tool-call parsing.

## Deployment Overview

Agents-A1 can be deployed using standard LLM inference engines that support MoE architectures and function calling. The recommended frameworks are **SGLang** and **vLLM**, which provide optimized kernels for the 35B-A3B architecture.

### GPU Requirements
Due to the 35B parameter count (with approximately 3B active parameters per token in the MoE configuration), the model requires significant VRAM for both weights and KV cache, especially when handling long-horizon trajectories that average **45K tokens** [README.md:31-31]().

| Configuration | Minimum VRAM | Recommended Setup |
| :--- | :--- | :--- |
| FP16 / BF16 | ~80GB | 2x A100 (80GB) or 4x A100 (40GB) |
| AWQ / GPTQ Quantized | ~24GB - 40GB | 1x A100 (40GB) or 1x RTX 3090/4090 |

Sources: [README.md:25-31]()

## Inference Infrastructure

The inference pipeline bridges the gap between the model's raw output and the agent's environment. For agentic tasks, the deployment must support the model's ability to decompose complex tasks and adapt strategies based on intermediate observations [README.md:38-39]().

### Data Flow and System Architecture

The following diagram illustrates the data flow from the user request through the inference engine to the tool execution environment.

**Agents-A1 Inference and Tool Loop**
```mermaid
graph TD
    User["User Request"] --> Orchestrator["run_inference.py"]
    Orchestrator --> Agent["MultiTurnReactAgent"]
    
    subgraph "Inference Engine (SGLang/vLLM)"
        Agent --> Engine["LLM Engine"]
        Engine --> Model["Agents-A1 (35B-A3B)"]
        Model --> Parser["Reasoning/Tool Parser"]
    end
    
    Parser --> Decision{"Action Required?"}
    Decision -- "Yes" --> Dispatcher["Tool Dispatcher"]
    Decision -- "No" --> Final["Final Answer"]
    
    subgraph "Tool Environment"
        Dispatcher --> Search["google_search (Serper)"]
        Dispatcher --> Visit["web_page_visit (Jina)"]
        Dispatcher --> Python["Python Interpreter"]
    end
    
    Search --> Observation["Observation"]
    Visit --> Observation
    Python --> Observation
    Observation --> Agent
```
Sources: [README.md:31-41]()

## Configuration & Parameters

### 1. Model Parallelism
For the 35B model, Tensor Parallelism (TP) is required to distribute the MoE layers across multiple GPUs. 
* **SGLang/vLLM Command**: Use `--tp 2` or `--tp 4` depending on available hardware.
* **Context Length**: Set `--max-model-len` to at least 65,536 to accommodate the long-horizon trajectories (average 45K tokens) [README.md:31-31]().

### 2. Sampling Parameters
To ensure stable agentic reasoning and precise instruction following [README.md:41-41](), the following sampling parameters are recommended:

| Parameter | Recommended Value | Purpose |
| :--- | :--- | :--- |
| `temperature` | 0.0 - 0.3 | High precision for tool calls and reasoning. |
| `top_p` | 0.95 | Maintains diversity while filtering low-probability tokens. |
| `max_tokens` | 4096 | Sufficient for complex reasoning steps. |
| `stop` | `["<|im_end|>", "<|observation|>"]` | Standard chat templates and agent loop breaks. |

### 3. Tool Call Parsing
Agents-A1 natively supports function calling [README.md:39-39](). The deployment must handle the transition from "Reasoning" (Chain-of-Thought) to "Action" (JSON or specific tool syntax).

**Code Entity Association**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Task["'Find the melting point of Gallium'"]
        Plan["'I need to search for... then... '"]
    end

    subgraph "Code Entity Space"
        ModelOutput["LLM Output Stream"]
        Parser["Parser (in MultiTurnReactAgent)"]
        ToolCall["google_search(query='...')"]
        
        ModelOutput --> Parser
        Parser --> ToolCall
    end

    Task -.-> Plan
    Plan -.-> ModelOutput
```
Sources: [README.md:38-39]()

## Deployment Steps (vLLM Example)

1.  **Install Dependencies**: Ensure `vllm >= 0.5.0` is installed to support the latest MoE optimizations.
2.  **Launch Server**:
    ```bash
    python -m vllm.entrypoints.openai.api_server \
        --model InternScience/Agents-A1 \
        --tensor-parallel-size 2 \
        --max-model-len 65536 \
        --trust-remote-code
    ```
3.  **Inference Integration**: The model is compatible with the OpenAI Chat Completions API. When using the `MultiTurnReactAgent`, point the base URL to your local deployment.

## Performance Optimization

*   **Quantization**: For lower VRAM environments, use the AWQ or GPTQ variants released in the [Agents-A1 collection](https://huggingface.co/collections/InternScience/agents-a1) [README.md:25-25]().
*   **KV Cache Management**: Given the long context (average 45K tokens), utilize `flash-attn` and SGLang's RadixAttention to cache common prefixes in multi-turn agent conversations.
*   **Salient Vocabulary Alignment**: During deployment, ensure the tokenizer matches the one used during the multi-teacher distillation stage to maintain knowledge transfer efficiency [README.md:31-31]().

Sources: [README.md:25-31]()

---

# Page: Evaluation Framework

# Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/IF/README.md](evaluation/IF/README.md)
- [evaluation/MLE/README.md](evaluation/MLE/README.md)
- [evaluation/Science/README.md](evaluation/Science/README.md)
- [evaluation/Search/README.md](evaluation/Search/README.md)
- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



The Agents-A1 evaluation framework is an open-source suite designed to benchmark autonomous agents across five distinct domains: long-horizon search, scientific tool-use, instruction following, machine learning engineering, and scientific research. The codebase is primarily located in the `evaluation/` directory and provides standardized pipelines for inference, tool interaction, and automated judging.

### Evaluation Domain Overview

The framework partitions agent capabilities into specialized evaluation tracks, each utilizing specific datasets and toolsets.

| Domain | Benchmarks | Primary Tooling |
| :--- | :--- | :--- |
| **Long-Horizon Search** | GAIA, BrowseComp, SEAL, XBench | Web Search, Web Read, Python Interpreter |
| **Scientific Tools** | MatTools, MolBench, τ²-Bench, VitaBench | Domain-specific APIs (Materials, Chemistry, Retail) |
| **Instruction Following** | IFBench, IFEval, LongBench-v2 | Chain-of-Thought reasoning |
| **MLE Engineering** | MLE-bench Lite | Filesystem, GPU execution, Solution Tree |
| **Scientific Research** | HLE, HiPhO, FrontierScience (O/R) | Search, Scholar, Code, Visit |

**Sources:**
- [evaluation/Search/README.md:5-12]()
- [evaluation/Tools/README.md:11-17]()
- [evaluation/IF/README.md:5-7]()
- [evaluation/MLE/README.md:21-23]()
- [evaluation/Science/README.md:5-8]()

---

### Core Components & Orchestration

The framework bridges the "Natural Language Space" (user questions/goals) to the "Code Entity Space" (tool execution and environment interaction) through a ReAct-based loop.

#### System Architecture Diagram
The following diagram illustrates how the `run_inference.py` orchestrator manages the agentic loop and tool dispatching.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Dataset JSONL (Question/Answer)"]
        Judge["LLM Judger (evaluate.py)"]
    end

    subgraph "Inference Orchestrator"
        Runner["run_inference.py"]
        Pool["ThreadPoolExecutor"]
        Agent["MultiTurnReactAgent"]
    end

    subgraph "Code Entity Space (Tools)"
        T1["tool_search.py (Serper API)"]
        T2["tool_visit.py (Jina API)"]
        T3["tool_python.py (SandboxFusion)"]
    end

    Input --> Runner
    Runner --> Pool
    Pool --> Agent
    Agent -- "Tool Calls" --> T1
    Agent -- "Tool Calls" --> T2
    Agent -- "Tool Calls" --> T3
    T1 -- "Observation" --> Agent
    T2 -- "Observation" --> Agent
    T3 -- "Observation" --> Agent
    Agent -- "Final Prediction" --> Judge
```

**Sources:**
- [evaluation/Search/README.md:134-140]()
- [evaluation/Search/README.md:142-146]()

---

### Evaluation Domains

#### 1. Long-Horizon Search Evaluation
This domain focuses on the agent's ability to perform multi-step deep research using web-based tools. It supports benchmarks like **GAIA** and **BrowseComp**. The pipeline uses a `MultiTurnReactAgent` that can perform up to 300 LLM calls per run to solve complex queries.

For details, see [Long-Horizon Search Evaluation](#2.1).

**Sources:**
- [evaluation/Search/README.md:1-13]()
- [evaluation/Search/README.md:138-138]()

#### 2. Scientific Agentic Tools Evaluation
This suite evaluates the model's proficiency in using specialized scientific libraries and interactive environments. It includes **MatTools** (materials science), **MolBench** (molecular optimization), **τ²-Bench** (conversational tools), and **VitaBench** (interactive tasks).

For details, see [Scientific Agentic Tools Evaluation](#2.2).

**Sources:**
- [evaluation/Tools/README.md:1-17]()

#### 3. Instruction Following Evaluation
Focuses on the model's strict adherence to formatting and constraint-based instructions using **IFEval**, **IFBench**, and **LongBench-v2**. These evaluations typically use a temperature of 1.0 and a repetition penalty of 1.0 to align with standard benchmark protocols.

For details, see [Instruction Following Evaluation](#2.3).

**Sources:**
- [evaluation/IF/README.md:1-61]()

#### 4. Machine Learning Engineering Evaluation
The MLE domain uses **MLE-bench Lite** (22 Kaggle competitions) to test the agent's ability to perform end-to-end data science. The harness utilizes a unique "Solution Tree" approach where the agent can author, patch, and execute code iteratively over a 12-hour budget.

#### MLE Tool-to-Entity Mapping
This diagram shows the relationship between agent actions and the underlying engineering harness entities.

```mermaid
graph LR
    subgraph "Agent Actions"
        A1["write_full_code"]
        A2["patch_code"]
        A3["execute_code"]
        A4["analyze"]
    end

    subgraph "Harness Entities"
        E1["Root Node"]
        E2["Child Node"]
        E3["Observation (stdout/metrics)"]
        E4["Sub-agent Context"]
    end

    A1 --> E1
    A2 --> E2
    A3 --> E3
    A4 --> E4
```

For details, see [Machine Learning Engineering Evaluation](#2.4).

**Sources:**
- [evaluation/MLE/README.md:88-100]()
- [evaluation/MLE/README.md:107-123]()

#### 5. Scientific Research Evaluation
This domain evaluates high-level scientific reasoning using **HLE** (Human-Level English), **HiPhO**, and **FrontierScience**. Agents are provided with a standardized set of four tool types: `search`, `visit`, `code`, and `scholar`.

For details, see [Scientific Research Evaluation](#2.5).

**Sources:**
- [evaluation/Science/README.md:1-71]()

---

# Page: Long-Horizon Search Evaluation

# Long-Horizon Search Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Search/.env.example](evaluation/Search/.env.example)
- [evaluation/Search/README.md](evaluation/Search/README.md)
- [evaluation/Search/datasets/README.md](evaluation/Search/datasets/README.md)
- [evaluation/Search/inference/agent.py](evaluation/Search/inference/agent.py)
- [evaluation/Search/inference/multimodal.py](evaluation/Search/inference/multimodal.py)
- [evaluation/Search/inference/prompt.py](evaluation/Search/inference/prompt.py)
- [evaluation/Search/inference/run_inference.py](evaluation/Search/inference/run_inference.py)
- [evaluation/Search/inference/run_inference.sh](evaluation/Search/inference/run_inference.sh)
- [evaluation/Search/requirements.txt](evaluation/Search/requirements.txt)
- [evaluation/Search/run.sh](evaluation/Search/run.sh)

</details>



The Long-Horizon Search Evaluation framework is designed to assess the capabilities of deep-research agents in conducting multi-turn, tool-augmented investigations. It employs a ReAct (Reasoning + Acting) loop where agents interact with external search engines, web browsers, and code execution environments to solve complex, open-domain, and specialized academic queries.

## Framework Overview

The framework orchestrates a complete lifecycle from dataset preparation to automated judging. It supports both local inference via vLLM and remote inference through OpenAI-compatible APIs.

### Search Evaluation Workflow
The diagram below illustrates the flow from raw datasets to final metrics.

**Search Evaluation Data Flow**
```mermaid
graph TD
    subgraph "Dataset Preparation"
        A["Raw Benchmarks (GAIA, SEAL, etc.)"] --> B["standardized_data.jsonl"]
    end

    subgraph "Inference Pipeline (inference/)"
        B --> C["run_inference.py (Orchestrator)"]
        C --> D["MultiTurnReactAgent (agent.py)"]
        D -- "Tool Calls" --> E["Search Tools"]
        E -- "Observation" --> D
        D -- "LLM Request" --> F["vLLM / Remote API"]
        F -- "Response" --> D
    end

    subgraph "Evaluation (judger/)"
        D --> G["iterN.jsonl (Results)"]
        G --> H["evaluate.py"]
        H -- "Judge Prompt" --> I["LLM Judger (GPT-4o)"]
        I --> J["Pass@k Metrics"]
    end
```
**Sources:** [evaluation/Search/README.md:1-13](), [evaluation/Search/inference/run_inference.py:17-48](), [evaluation/Search/run.sh:50-89]()

---

## Supported Benchmarks

The framework evaluates agents across several high-difficulty datasets, each targeting different aspects of search and comprehension.

| Benchmark | Description | Key Code Identifier |
| :--- | :--- | :--- |
| **GAIA** | General AI Assistant tasks requiring tool use and reasoning. | `gaia` |
| **BrowseComp** | Web browsing comprehension in English and Chinese. | `browsecomp_en_full` / `browsecomp_zh` |
| **SEAL** | Search-augmented evaluation focusing on factual accuracy. | `seal-0` |
| **Xbench** | Cross-lingual deep search challenges. | `xbench-deepsearch` |

For BrowseComp, the framework implements a specific "retry@5" strategy: if an answer is not found within the context limit or max tool calls (300), the context is discarded and a new round begins, up to 5 times.

**Sources:** [evaluation/Search/README.md:5-13](), [evaluation/Search/run.sh:67-75](), [evaluation/Search/datasets/README.md:1-7]()

---

## Dataset Preparation

Benchmarks must be converted into a standardized JSONL format. Each record requires `question` and `answer` fields. For multimodal tasks, a `file_name` field references local assets.

**Standardized Record Structure:**
```json
{
  "question": "What is the capital of France?",
  "answer": "Paris",
  "file_name": "images/map.png"
}
```
For the **SEAL-0** dataset, an `effective_year` field is recommended to ensure the agent answers based on facts correct at the time of the question's creation.

**Sources:** [evaluation/Search/datasets/README.md:11-37]()

---

## Inference Pipeline

The inference system is managed by `run_inference.py`, which utilizes a `ThreadPoolExecutor` to handle concurrent questions. Each thread instantiates a `MultiTurnReactAgent`.

### Agent Execution Loop
The agent follows a multi-turn loop defined in `MultiTurnReactAgent._run`:
1.  **Reasoning**: The agent generates a thought process (captured in `<think>` tags).
2.  **Tool Dispatch**: If a tool call is parsed, it executes via `TOOL_MAP`.
3.  **Observation**: Tool outputs are appended to the message history.
4.  **Termination**: The loop ends when the agent provides an answer in `<answer>` tags, reaches `MAX_LLM_CALL_PER_RUN` (default 100-300), or hits the 150-minute timeout.

For details, see [Search Inference Pipeline](#2.1.1).

**Sources:** [evaluation/Search/inference/agent.py:60-183](), [evaluation/Search/inference/run_inference.py:136-150]()

---

## Tool Integrations

The agent is equipped with three primary tools to interact with the world. These tools are defined in `agent.py` and mapped via `TOOL_CLASS`.

**Tool-to-Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Search["'google_search'"]
        Visit["'read_page'"]
        Python["'PythonInterpreter'"]
    end

    subgraph "Code Entity Space"
        Search --> T1["Search (tool_search.py)"]
        Visit --> T2["Visit (tool_visit.py)"]
        Python --> T3["PythonInterpreter (tool_python.py)"]
    end

    T1 -- "API" --> Serper["Serper API"]
    T2 -- "API" --> Jina["Jina API"]
    T3 -- "Server" --> SF["SandboxFusion"]
```

*   **Google Search**: Uses Serper API to retrieve web and Scholar results.
*   **Web Read**: Uses Jina API for content extraction and an LLM for summarization based on a `goal`.
*   **Python Interpreter**: Executes code in a sandboxed environment via `SandboxFusion`.

For details, see [Search Tools](#2.1.2).

**Sources:** [evaluation/Search/inference/agent.py:30-35](), [evaluation/Search/inference/prompt.py:5-62](), [evaluation/Search/inference/tool_python.py:1-10]()

---

## Judger & Metrics System

After inference, `evaluate.py` processes the `iterN.jsonl` output files. It uses an LLM-based judger (typically GPT-4o) to compare the agent's `prediction` against the ground truth `answer`.

The system calculates:
*   **Pass@k**: Success rate across multiple rollouts.
*   **Termination Status**: Tracks why runs ended (e.g., `answer`, `timeout`, `exceed_calls`).

For details, see [Search Judger & Metrics](#2.1.3).

**Sources:** [evaluation/Search/README.md:103-130](), [evaluation/Search/run.sh:77-83](), [evaluation/Search/.env.example:57-62]()

---

# Page: Search Inference Pipeline

# Search Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Search/inference/agent.py](evaluation/Search/inference/agent.py)
- [evaluation/Search/inference/multimodal.py](evaluation/Search/inference/multimodal.py)
- [evaluation/Search/inference/prompt.py](evaluation/Search/inference/prompt.py)
- [evaluation/Search/inference/run_inference.py](evaluation/Search/inference/run_inference.py)
- [evaluation/Search/inference/run_inference.sh](evaluation/Search/inference/run_inference.sh)

</details>



The Search Inference Pipeline is the core execution engine for long-horizon search and research tasks in Agents-A1. It implements a multi-turn ReAct (Reasoning + Acting) loop that allows the model to interact with external tools, handle multimodal inputs (images), and manage long-context information gathering.

## Orchestration Logic

The pipeline is orchestrated by `run_inference.py`, which manages dataset loading, parallel execution, and result persistence. It supports both local vLLM deployment and remote API endpoints.

### Parallelism and Distributed Execution
The orchestrator uses a `ThreadPoolExecutor` to process multiple questions concurrently, with the degree of parallelism controlled by the `--max-workers` argument [evaluation/Search/inference/run_inference.py:8](). For distributed environments, it supports dataset splitting via `--total-splits` and `--worker-split`, allowing multiple nodes to process distinct subsets of the data [evaluation/Search/inference/run_inference.py:78-82]().

### Local vs. Remote Modes
The pipeline is initiated via `run_inference.sh`, which handles environment setup:
*   **Remote Mode**: If `AGENT_API_BASE_URL` is set, it skips local server setup and routes requests to the specified endpoint [evaluation/Search/inference/run_inference.sh:44-64]().
*   **Local Mode**: It starts a `vllm serve` instance with specific configurations for reasoning and tool-calling (`--reasoning-parser qwen3`, `--tool-call-parser qwen3_coder`) [evaluation/Search/inference/run_inference.sh:79-88]().

### Inference Orchestration Flow
The following diagram illustrates how the natural language request is transformed into code entities and managed through the parallel execution harness.

**Natural Language to Code Entity Mapping: Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Find the melting point of Gallium'"]
        DatasetFile["GAIA / SEAL Dataset (.jsonl)"]
        Parallelism["Concurrent Execution"]
    end

    subgraph "Code Entity Space"
        Orchestrator["run_inference.py"]
        WorkerPool["ThreadPoolExecutor (max_workers)"]
        AgentInstance["MultiTurnReactAgent"]
        ResultStorage["iter{i}.jsonl"]
    end

    DatasetFile -->|Loads| Orchestrator
    UserQuery -->|Input to| Orchestrator
    Orchestrator -->|Spawns| WorkerPool
    WorkerPool -->|Instantiates| AgentInstance
    Parallelism -.->|Implemented by| WorkerPool
    AgentInstance -->|Saves Result| ResultStorage
```
**Sources:** [evaluation/Search/inference/run_inference.py:8-32](), [evaluation/Search/inference/run_inference.sh:152-165]()

---

## Multi-Turn ReAct Agent

The `MultiTurnReactAgent` (extending `FnCallAgent`) is the primary class responsible for the reasoning loop [evaluation/Search/inference/agent.py:60]().

### The Multi-Turn Loop
The agent executes a `while` loop that continues until a final answer is found, a maximum number of LLM calls is reached (`MAX_LLM_CALL_PER_RUN`, default 100), or a timeout occurs (150 minutes) [evaluation/Search/inference/agent.py:28, 166-174]().

1.  **Reasoning Extraction**: The agent extracts reasoning content from the LLM response, supporting multiple keys like `reasoning_content` or `reasoning` depending on the provider [evaluation/Search/inference/agent.py:44-57]().
2.  **Tool Dispatch**: If the LLM produces `tool_calls`, the agent iterates through them, looks up the corresponding tool in `TOOL_MAP`, and executes the call [evaluation/Search/inference/agent.py:182, 35]().
3.  **Observation Feedback**: The result of the tool execution (the "observation") is appended to the message history, and the loop repeats [evaluation/Search/inference/agent.py:185-190]().

### Context Overflow Handling
To prevent context window exhaustion during long research sessions, the agent monitors token counts using the model's local tokenizer [evaluation/Search/inference/agent.py:66-68, 129-138](). If the token count exceeds a threshold, the agent can summarize or prune history (implemented via `qwen_agent` base logic) to maintain the conversation flow.

### Multimodal Processing
The pipeline supports visual inputs through `multimodal.py`. If a dataset item includes a `file_name`, `build_user_message` converts the image to a base64-encoded data URL and constructs a multipart message [evaluation/Search/inference/multimodal.py:166-190](). It also includes static checks to ensure the model configuration (`config.json`) actually supports vision before attempting the call [evaluation/Search/inference/multimodal.py:114-123]().

**Natural Language to Code Entity Mapping: Agent Loop**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Reasoning["'I need to search for X'"]
        Action["'Searching Google...'"]
        Observation["'Result: X is Y'"]
    end

    subgraph "Code Entity Space"
        Agent["MultiTurnReactAgent._run()"]
        CallServer["call_server()"]
        ToolMap["TOOL_MAP"]
        VisitTool["Visit()"]
        SearchTool["Search()"]
        PythonTool["PythonInterpreter()"]
    end

    Reasoning -->|Handled by| CallServer
    Action -->|Resolved via| ToolMap
    ToolMap -->|Dispatches to| VisitTool
    ToolMap -->|Dispatches to| SearchTool
    ToolMap -->|Dispatches to| PythonTool
    Observation -->|Appended to| Agent
```
**Sources:** [evaluation/Search/inference/agent.py:30-35](), [evaluation/Search/inference/agent.py:140-190](), [evaluation/Search/inference/multimodal.py:174-184]()

---

## Tool Dispatch and Registration

The pipeline integrates three primary tools defined in `prompt.py` and mapped in `agent.py` [evaluation/Search/inference/prompt.py:5-62](), [evaluation/Search/inference/agent.py:30-35]():

| Tool Name | Class | Purpose |
| :--- | :--- | :--- |
| `google_search` | `Search` | Web search via Serper API. |
| `read_page` | `Visit` | Webpage content extraction and summarization via Jina API. |
| `PythonInterpreter` | `PythonInterpreter` | Code execution in a sandboxed environment. |

### Tool Execution Flow
When the LLM generates a tool call, the `MultiTurnReactAgent` performs the following steps:
1.  **Parse**: Extract function name and arguments from the LLM's JSON output.
2.  **Validate**: Ensure the tool exists in `TOOL_MAP`.
3.  **Execute**: Call the `run()` method of the tool class.
4.  **Format**: Convert the tool output into a string message for the next LLM turn.

**Sources:** [evaluation/Search/inference/agent.py:35](), [evaluation/Search/inference/prompt.py:5-62]()

## Data Flow Diagram

The following diagram details the data flow from the initial question through the iterative ReAct loop.

**Inference Data Flow**
```mermaid
sequenceDiagram
    participant O as run_inference.py
    participant A as MultiTurnReactAgent
    participant LLM as vLLM / OpenAI API
    participant T as Tools (Search/Visit/Python)

    O->>A: _run(item, planning_port)
    loop Until <answer> or Max Calls
        A->>LLM: call_server(messages, tools)
        LLM-->>A: Thought + Tool Call
        A->>T: Dispatch Tool (args)
        T-->>A: Observation (Result)
        A->>A: Append Observation to Messages
    end
    A-->>O: Final Answer + Message History
    O->>O: Save to iter{i}.jsonl
```
**Sources:** [evaluation/Search/inference/run_inference.py:145-151](), [evaluation/Search/inference/agent.py:166-190]()

---

# Page: Search Tools

# Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Search/inference/tool_python.py](evaluation/Search/inference/tool_python.py)
- [evaluation/Search/inference/tool_search.py](evaluation/Search/inference/tool_search.py)
- [evaluation/Search/inference/tool_visit.py](evaluation/Search/inference/tool_visit.py)

</details>



This page provides a technical deep dive into the three core agent tools utilized by Agents-A1 for long-horizon search and reasoning tasks. These tools bridge the gap between the model's internal reasoning and external data/execution environments.

The search toolset consists of:
1.  **google_search**: High-concurrency web search via the Serper API.
2.  **read_page**: Web content extraction via Jina Reader and goal-oriented summarization.
3.  **PythonInterpreter**: Secure code execution via the SandboxFusion infrastructure.

## Tool Registration and Architecture

All tools inherit from `BaseTool` or `BaseToolWithFileAccess` and are registered using the `@register_tool` decorator, allowing the `MultiTurnReactAgent` to dispatch calls dynamically based on the model's output.

### Data Flow: Natural Language to Tool Execution

The following diagram illustrates how a natural language request from the model is translated into code entity execution.

**Tool Dispatch Sequence**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Agents-A1)"
    participant Agent as "MultiTurnReactAgent"
    participant Registry as "Tool Registry (@register_tool)"
    participant Tool as "Search/Visit/Python Classes"
    participant API as "External Service (Serper/Jina/Sandbox)"

    LLM->>Agent: Generate Tool Call (JSON/Markdown)
    Agent->>Registry: Lookup tool by "name"
    Registry-->>Agent: Return Tool Instance
    Agent->>Tool: call(params) [evaluation/Search/inference/tool_*.py]
    Tool->>API: HTTP Request / RPC
    API-->>Tool: Raw Response (JSON/HTML/Stdout)
    Tool->>Tool: Process/Format (Markdown/Summary)
    Tool-->>Agent: Formatted String
    Agent-->>LLM: Observation: [Result]
```
Sources: [evaluation/Search/inference/tool_search.py:16-18](), [evaluation/Search/inference/tool_visit.py:26-28](), [evaluation/Search/inference/tool_python.py:31-33]()

---

## Google Search Tool (`google_search`)

The `google_search` tool interacts with the Serper API to retrieve organic search results and "Answer Box" snippets.

### Implementation Details
- **Class**: `Search` [evaluation/Search/inference/tool_search.py:17-108]()
- **Multi-Query Support**: The `call` method accepts an array of queries, executing them sequentially and concatenating results with a `=======` separator [evaluation/Search/inference/tool_search.py:118-122]().
- **Localization**: The tool detects Chinese characters in the query to toggle between China-based (`gl: "cn"`, `hl: "zh-cn"`) and US-based (`gl: "us"`, `hl: "en"`) search parameters [evaluation/Search/inference/tool_search.py:43-56]().
- **Pagination**: It automatically fetches up to 5 pages of results to ensure a comprehensive result set [evaluation/Search/inference/tool_search.py:61-91]().

### Configuration
| Variable | Description |
| :--- | :--- |
| `SERPER_KEY_ID` | API key for `google.serper.dev`. [evaluation/Search/inference/tool_search.py:9]() |

Sources: [evaluation/Search/inference/tool_search.py:9-124]()

---

## Web Page Visit Tool (`read_page`)

The `read_page` tool fetches full webpage content and uses a secondary LLM call to summarize it based on the agent's specific goal.

### Implementation Details
- **Class**: `Visit` [evaluation/Search/inference/tool_visit.py:27-185]()
- **Content Fetching**: Uses the Jina Reader API (`https://r.jina.ai/`) to convert HTML into clean, LLM-friendly text [evaluation/Search/inference/tool_visit.py:123-127]().
- **Summarization Pipeline**:
    1.  Fetch content via `jina_readpage` [evaluation/Search/inference/tool_visit.py:112-141]().
    2.  Truncate content to 95,000 tokens using `tiktoken` to fit context windows [evaluation/Search/inference/tool_visit.py:17-23]().
    3.  Call a summarization LLM using `EXTRACTOR_PROMPT` to filter for the user's `goal` [evaluation/Search/inference/tool_visit.py:157-158]().
- **Error Handling**: Implements a retry logic with progressive truncation if the summarization LLM fails or returns empty results [evaluation/Search/inference/tool_visit.py:159-175]().

### Configuration
| Variable | Description |
| :--- | :--- |
| `JINA_API_KEYS` | API key for Jina Reader. [evaluation/Search/inference/tool_visit.py:113]() |
| `SUMMARY_API_KEY` | API key for the summarization LLM. [evaluation/Search/inference/tool_visit.py:80]() |
| `SUMMARY_MODEL_NAME` | Model identifier for summarization (e.g., GPT-4o). [evaluation/Search/inference/tool_visit.py:82]() |

Sources: [evaluation/Search/inference/tool_visit.py:13-185]()

---

## Python Interpreter Tool (`PythonInterpreter`)

The `PythonInterpreter` provides a sandboxed environment for code execution, essential for mathematical verification and data processing.

### Implementation Details
- **Class**: `PythonInterpreter` [evaluation/Search/inference/tool_python.py:32-156]()
- **Sandbox Infrastructure**: Relies on `SandboxFusion` endpoints. It supports multiple endpoints for load balancing and redundancy, sampled randomly per attempt [evaluation/Search/inference/tool_python.py:22-28](), [evaluation/Search/inference/tool_python.py:84]().
- **Execution Flow**:
    1.  Receives raw Python source code.
    2.  Sends a `RunCodeRequest` to a `SandboxFusion` endpoint via the `run_code` function [evaluation/Search/inference/tool_python.py:87]().
    3.  Captures `stdout`, `stderr`, and handles `TimeoutError` [evaluation/Search/inference/tool_python.py:90-95]().
- **Retry Logic**: The tool attempts execution up to 5 times across available endpoints before returning a failure [evaluation/Search/inference/tool_python.py:81-112]().

### Code-to-Sandbox Mapping
The following diagram maps the internal Python classes to the external sandbox execution flow.

**Sandbox Execution Architecture**
```mermaid
graph TD
    subgraph "Inference Environment"
        PI["PythonInterpreter Class [tool_python.py]"]
        ENV["os.environ['SANDBOX_FUSION_ENDPOINT']"]
    end

    subgraph "SandboxFusion Service"
        SF_API["run_code() API"]
        SB1["Sandbox Instance 1"]
        SB2["Sandbox Instance 2"]
    end

    PI -- "1. Reads endpoints" --> ENV
    PI -- "2. Randomly selects" --> SF_API
    SF_API -- "3. RunCodeRequest" --> SB1
    SF_API -- "3. RunCodeRequest" --> SB2
    SB1 -- "4. stdout/stderr" --> PI
```
Sources: [evaluation/Search/inference/tool_python.py:22-28](), [evaluation/Search/inference/tool_python.py:81-87](), [evaluation/Search/inference/tool_python.py:138-140]()

### Configuration
| Variable | Description |
| :--- | :--- |
| `SANDBOX_FUSION_ENDPOINT` | Comma-separated list of SandboxFusion server URLs. [evaluation/Search/inference/tool_python.py:27-28]() |

Sources: [evaluation/Search/inference/tool_python.py:21-45](), [evaluation/Search/inference/tool_python.py:68-117]()

---

# Page: Search Judger & Metrics

# Search Judger & Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Search/judger/README.md](evaluation/Search/judger/README.md)
- [evaluation/Search/judger/aggregation.py](evaluation/Search/judger/aggregation.py)
- [evaluation/Search/judger/constants.py](evaluation/Search/judger/constants.py)
- [evaluation/Search/judger/data_loading.py](evaluation/Search/judger/data_loading.py)
- [evaluation/Search/judger/evaluate.py](evaluation/Search/judger/evaluate.py)
- [evaluation/Search/judger/judge.py](evaluation/Search/judger/judge.py)
- [evaluation/Search/judger/metric_utils.py](evaluation/Search/judger/metric_utils.py)
- [evaluation/Search/judger/prompt.py](evaluation/Search/judger/prompt.py)
- [evaluation/Search/judger/run_stats.py](evaluation/Search/judger/run_stats.py)
- [evaluation/Search/judger/schemas.py](evaluation/Search/judger/schemas.py)

</details>



The Search Judger system is a multi-round evaluation framework designed to assess the performance of agents on long-horizon search benchmarks like GAIA, SEAL, and BrowseComp. It utilizes LLM-based judging to determine answer equivalence, calculates standard agentic metrics (Pass@k), and aggregates detailed execution statistics such as tool usage and token consumption.

## System Architecture

The evaluation process is orchestrated by `evaluate.py`, which coordinates data loading, parallel LLM judging, and metric calculation. The system is designed to handle multiple "rollouts" (iterations) of the same dataset to provide statistically robust performance measures.

### Evaluation Data Flow

The diagram below illustrates the flow from raw inference results to final aggregated metrics.

**Search Evaluation Orchestration**
```mermaid
graph TD
    subgraph "Input Space"
        A1["iter1.jsonl"]
        A2["iter2.jsonl"]
        AN["iterN.jsonl"]
    end

    subgraph "Code Entity Space (evaluate.py)"
        B["process_single_round()"]
        C["resolve_judge()"]
        D["concurrent.futures.ThreadPoolExecutor"]
        E["call_llm_judge()"]
        F["aggregate_results()"]
        G["calculate_pass_at_k()"]
    end

    subgraph "External Judger"
        H["LLM Judge (GPT-4o/Gemini/o3-mini)"]
    end

    A1 & A2 & AN --> B
    B --> D
    C --> E
    D --> E
    E <--> H
    E --> F
    F --> G
    G --> I["Final Metrics (Pass@N, Best Pass@1)"]
```
Sources: [evaluation/Search/judger/evaluate.py:23-148](), [evaluation/Search/judger/data_loading.py:6-20](), [evaluation/Search/judger/aggregation.py:4-25]()

## LLM-Based Judger

Because search benchmarks often involve open-ended or complex formatting, the system uses high-capability LLMs as judges. The `judge.py` module maps specific datasets to optimized prompts and judge models.

### Dataset-Specific Configurations

| Dataset | Default Judge Model | Prompt Variable |
| :--- | :--- | :--- |
| `gaia` | `gpt-4o` | `JUDGE_PROMPT_GAIA` |
| `seal-0` | `gpt-4.1` | `JUDGE_PROMPT_SEAL` |
| `browsecomp` | `gpt-4o-2024-08-06` | `JUDGE_PROMPT_BROWSECOMP_OFFICIAL` |
| `xbench-deepsearch` | `google/gemini-2.0-flash-001` | `JUDGE_PROMPT_XBENCH` |
| `hle` | `openai/o3-mini` | `JUDGE_PROMPT_HLE` |

Sources: [evaluation/Search/judger/judge.py:66-92](), [evaluation/Search/judger/README.md:32-38]()

### Judgement Logic
The `call_llm_judge` function formats a prompt containing the question, the gold answer, and the model's prediction [evaluation/Search/judger/judge.py:95-120](). It handles different response formats:
*   **Standard Text**: Uses `_complete_text` via `litellm` [evaluation/Search/judger/judge.py:137-145]().
*   **Structured JSON**: Uses OpenAI's `.parse()` method with Pydantic models like `ExtractedAnswer` for HLE [evaluation/Search/judger/judge.py:154-173]() or `extracted_answer_format_for_confidence` for BrowseComp [evaluation/Search/judger/judge.py:176-188]().
*   **Regex Extraction**: Specifically for XBench to find conclusions in Chinese [evaluation/Search/judger/judge.py:148-151]().

## Metrics and Aggregation

The system calculates three primary accuracy metrics to evaluate agent reliability across multiple attempts.

### Core Metrics
*   **Pass@N**: The percentage of questions where *at least one* of the N rollouts was judged correct [evaluation/Search/judger/aggregation.py:33-45]().
*   **Best Pass@1**: The highest accuracy achieved by any single rollout iteration [evaluation/Search/judger/aggregation.py:48-58]().
*   **Avg. Pass@N**: The mean accuracy across all N rollouts [evaluation/Search/judger/aggregation.py:61-72]().

### Run Statistics
The `run_stats.py` module parses the `messages` list in each result to extract behavioral data:
*   **Tool Usage**: Counts calls to `google_search`, `read_page`/`visit`, and other tools [evaluation/Search/judger/run_stats.py:90-130]().
*   **Token Consumption**: Calculates tokens for reasoning (thinking) and final answers using `tiktoken` or local tokenizers [evaluation/Search/judger/run_stats.py:18-23]().
*   **Termination Analysis**: Categorizes why a trajectory ended (e.g., `answered`, `max_turns_reached`, `max_tokens_reached`) [evaluation/Search/judger/data_loading.py:23-40]().

**Metric Calculation Logic**
```mermaid
classDiagram
    class Aggregator {
        +aggregate_results(rounds)
        +calculate_pass_at_k(query_results, k)
        +calculate_best_pass_at_1(query_results)
        +calculate_avg_pass_at_n(query_results)
    }
    class RunStats {
        +aggregate_statistics(round_files)
        +single_round_statistics(input_file)
        +calculate_enhanced_statistics(results, items)
    }
    class MetricUtils {
        +exact_match()
        +number_near()
        +date_near()
    }
    Aggregator ..> RunStats : "provides context for"
    RunStats ..> MetricUtils : "uses for sub-metrics"
```
Sources: [evaluation/Search/judger/aggregation.py:1-73](), [evaluation/Search/judger/run_stats.py:25-47](), [evaluation/Search/judger/metric_utils.py:57-150]()

## Implementation Details

### Data Preprocessing
Before judging, `process_single_round` strips the `APPENDED_TEXT` (instructions for `<think>` and `<answer>` tags) from the questions to ensure the judge LLM only sees the original query [evaluation/Search/judger/data_loading.py:15-20]().

### Parallel Execution
To handle large datasets and multiple rollouts efficiently, `evaluate.py` uses a `ThreadPoolExecutor` with `max_workers=10` to call the LLM judges concurrently [evaluation/Search/judger/evaluate.py:57-71]().

### Scored Output
For every input `iterN.jsonl`, the judger produces an `iterN_scored.jsonl` file. Each entry is updated with:
*   `is_correct`: Boolean result of the judgement.
*   `judgement`: The raw string explanation from the judge LLM.
Sources: [evaluation/Search/judger/evaluate.py:83-93]()

### Usage Example
```bash
python evaluate.py \
    --input-folder ./results/agents-a1-35b/ \
    --dataset gaia \
    --rollout-count 3
```
Sources: [evaluation/Search/judger/README.md:15-23]()

---

# Page: Scientific Agentic Tools Evaluation

# Scientific Agentic Tools Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/README.md](evaluation/Tools/README.md)
- [evaluation/Tools/mattools/README.md](evaluation/Tools/mattools/README.md)

</details>



The Scientific Agentic Tools Evaluation suite provides a comprehensive framework for assessing the capabilities of AI agents in specialized technical domains and interactive environments. This evaluation layer focuses on materials science, molecular chemistry, conversational service automation, and multi-tool interactive task completion.

The repository follows a code-first, open-source release structure. It includes benchmark runners, wrappers, and lightweight task configurations, while intentionally excluding large binary fixtures, model oracle pickles, and private local artifacts [evaluation/Tools/README.md:3-7]().

## Directory Layout and Benchmarks

The evaluation suite is organized into four primary benchmark directories and a shared scripts folder for orchestration.

| Path | Benchmark | Description |
| :--- | :--- | :--- |
| `tau2/` | **τ²-Bench** | Evaluates conversational agents in complex service domains like airline and retail [evaluation/Tools/README.md:13](). |
| `mattools/` | **MatTools** | Benchmarks LLMs on materials science tool use against the `pymatgen` corpus [evaluation/Tools/README.md:14](). |
| `molbench/` | **MolBench / MolClaw** | Assesses molecular screening, optimization, and chemical property prediction [evaluation/Tools/README.md:15](). |
| `vita/` | **VitaBench** | Tests interactive task completion across delivery, in-store, and OTA domains [evaluation/Tools/README.md:16](). |
| `scripts/` | **Wrappers** | Thin launchers that resolve paths and call native benchmark entrypoints [evaluation/Tools/README.md:17](). |

### Evaluation Architecture: From Natural Language to Code Execution

The following diagram illustrates how the evaluation suite bridges high-level scientific queries into executable code entities and sandbox environments.

**Tool Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Scientific Query"]
        TaskJSON["Task JSON Configs"]
    end

    subgraph "Code Entity Space (evaluation/Tools/)"
        Wrapper["scripts/run_*.sh Wrapper"]
        Runner["Benchmark Runner (e.g., run_tau2.sh)"]
        Agent["Agents-A1 Model"]
        Tools["Tool Corpus (pymatgen, 66-Tool Env)"]
    end

    subgraph "Execution & Evaluation"
        Sandbox["Docker Sandbox / Gymnasium"]
        Evaluator["Judger / Rubric-based Evaluator"]
    end

    UserQuery --> Wrapper
    TaskJSON --> Wrapper
    Wrapper --> Runner
    Runner --> Agent
    Agent -- "Tool Calls" --> Tools
    Tools -- "Execution" --> Sandbox
    Sandbox -- "Results" --> Evaluator
```
Sources: [evaluation/Tools/README.md:9-17](), [evaluation/Tools/mattools/README.md:10-15]().

## Common Environment Variables

The evaluation suite uses a standardized set of environment variables to configure model endpoints and execution parameters across different benchmarks [evaluation/Tools/README.md:48-57]().

| Variable | Meaning | Default |
| :--- | :--- | :--- |
| `MODEL` | The primary agent model being evaluated. | `Agents-A1` |
| `USER_MODEL` | The model used to simulate user interactions (τ², Vita). | `deepseek-v3.2` |
| `EVALUATOR_MODEL` | The model used as a judge/evaluator (Vita). | `deepseek-v3.2` |
| `PYTHON_BIN` | The path to the Python executable. | `python` |
| `OPENAI_API_KEY` | API key for OpenAI-compatible runners. | - |
| `ANTHROPIC_AUTH_TOKEN`| Token for Claude Code runners (MatTools). | - |

Sources: [evaluation/Tools/README.md:48-57]().

## Benchmark Overview

### MatTools Benchmark
MatTools focuses on materials science. It utilizes the `pymatgen` source code as a read-only corpus for agents to generate functions and solve material property questions [evaluation/Tools/mattools/README.md:14-15]().
*   **Key Components:** Claude Code read-only runner, Docker sandbox, and `result_analysis.py` for function evaluation [evaluation/Tools/mattools/README.md:10-13]().
*   **Details:** For more information, see [MatTools Benchmark](#2.2.1).

### MolBench / MolClaw Benchmark
This benchmark evaluates molecular screening and optimization. It supports direct baseline runners and ChemCoTBench oracle-based evaluations [evaluation/Tools/README.md:15]().
*   **Requirements:** Requires external oracle pickle artifacts for full ChemCoTBench evaluation [evaluation/Tools/README.md:27-30]().
*   **Details:** For more information, see [MolBench / MolClaw Benchmark](#2.2.2).

### τ²-Bench (Conversational Agent Evaluation)
τ²-Bench uses a dual-control simulation framework to test agents in realistic service domains like airline, retail, and telecom [evaluation/Tools/README.md:13]().
*   **Interface:** Uses a Gymnasium-based interface for environment interaction [evaluation/Tools/README.md:102-108]().
*   **Details:** For more information, see [τ²-Bench (Conversational Agent Evaluation)](#2.2.3).

### VitaBench (Interactive Task Evaluation)
VitaBench provides a versatile environment with 66 tools to test interactive tasks in delivery, in-store, and OTA (Online Travel Agency) domains [evaluation/Tools/README.md:16]().
*   **Evaluation:** Uses a rubric-based sliding window evaluator to score model performance [evaluation/Tools/README.md:52]().
*   **Details:** For more information, see [VitaBench (Interactive Task Evaluation)](#2.2.4).

## Code-Only Release Structure

To maintain a lightweight repository, several large artifacts are excluded and must be restored for full evaluation [evaluation/Tools/README.md:19-33]().

**Artifact Management**
```mermaid
graph LR
    subgraph "Included in Repo"
        A["Benchmark Runners"]
        B["Lightweight Task JSONs"]
        C["Wrapper Scripts"]
    end

    subgraph "External Artifacts (Not Included)"
        D["VASP/Q-Chem Fixtures"]
        E["ChemCoTBench Oracle Pickles"]
        F["Generated Simulation Caches"]
    end

    A --> G["Evaluation Run"]
    B --> G
    C --> G
    D -.-> G
    E -.-> G
    F -.-> G
```
Sources: [evaluation/Tools/README.md:19-33](), [evaluation/Tools/mattools/README.md:3-6]().

### Restoration Requirements
*   **MatTools:** Vendored `pymatgen` fixture data and large images are removed; only the code-only subset is provided [evaluation/Tools/README.md:24-26]().
*   **MolBench:** Oracle pickle files located at `molbench/molbench/eval/ChemCoTBench/baseline_and_eval/oracle/` must be restored from official sources [evaluation/Tools/README.md:27-30]().
*   **τ²/VitaBench:** While task JSONs are included, generated simulations and build directories are excluded [evaluation/Tools/README.md:31-32]().

Sources: [evaluation/Tools/README.md:19-33]().

---

# Page: MatTools Benchmark

# MatTools Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/mattools/Dockerfile](evaluation/Tools/mattools/Dockerfile)
- [evaluation/Tools/mattools/README.md](evaluation/Tools/mattools/README.md)
- [evaluation/Tools/mattools/pyproject.toml](evaluation/Tools/mattools/pyproject.toml)
- [evaluation/Tools/mattools/requirements.txt](evaluation/Tools/mattools/requirements.txt)
- [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py](evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py)
- [evaluation/Tools/mattools/src/call_llms.py](evaluation/Tools/mattools/src/call_llms.py)
- [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py](evaluation/Tools/mattools/src/claude_cli_test/build_agent.py)
- [evaluation/Tools/mattools/src/defects_doc/api_overview.txt](evaluation/Tools/mattools/src/defects_doc/api_overview.txt)
- [evaluation/Tools/mattools/src/docker_sandbox.py](evaluation/Tools/mattools/src/docker_sandbox.py)
- [evaluation/Tools/mattools/src/json_handler.py](evaluation/Tools/mattools/src/json_handler.py)

</details>



The **MatTools** benchmark is a specialized materials-science evaluation suite designed to test the capabilities of Large Language Models (LLMs) in using domain-specific tools and reasoning over complex scientific codebases [evaluation/Tools/mattools/README.md:1-6](). It primarily focuses on the `pymatgen` ecosystem, challenging agents to generate functional Python code that solves real-world materials science problems [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:1-10]().

## System Architecture

The MatTools framework consists of a read-only source corpus, a question-segmentation dataset, and a multi-modal execution environment including RAG-based agents and a Claude Code agent runner.

### Data Flow & Execution Pipeline

The benchmark operates by providing an agent with a natural language question and access to a vendored version of the `pymatgen` source code. The agent must then produce a zero-argument Python function that returns a dictionary of results [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:74-80]().

#### MatTools Inference Sequence
The following diagram illustrates the flow from question ingestion to result extraction using the Claude Code runner.

"MatTools Inference Flow"
```mermaid
sequenceDiagram
    participant Orchestrator as "run_mattools.sh"
    participant Runner as "claude_cli_test/build_agent.py"
    participant Claude as "Claude Code (CLI)"
    participant Corpus as "pymatgen Source"

    Orchestrator->>Runner: Start Inference Job
    Runner->>Runner: load_questions_path_from_directories()
    loop For each Question
        Runner->>Claude: build_prompt(question)
        Note right of Claude: Allowed Tools: Read, Grep, Glob
        Claude->>Corpus: Inspect API / Source
        Corpus-->>Claude: Code Context
        Claude-->>Runner: stream-json (stdout)
        Runner->>Runner: extract_stream_json_text()
        Runner->>Runner: extract_response()
        Runner->>Runner: Save JSONL Contract
    end
```
Sources: [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:33-54](), [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:100-118](), [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:120-164]()

## Core Components

### 1. Claude Code Read-Only Runner
The primary evaluation path uses `Claude Code` in a "method1" read-only configuration [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:1-10](). This allows the agent to use tools like `Read`, `Grep`, and `Glob` to navigate the `pymatgen` source tree without modifying the environment [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:41-54]().

*   **Instruction Set**: The `METHOD1_READ_ONLY_INSTRUCTIONS` explicitly forbids shell commands or file creation, forcing the model to rely on static analysis [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:81-97]().
*   **Output Format**: The runner extracts content from `stream-json` events provided by the Claude CLI [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:120-145]().

### 2. RAG Agent Testbed
In addition to the agentic CLI runner, MatTools includes a `RAG_agent_test` module that uses `LangGraph` and `Chroma` for vector-based retrieval of code segments [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:8-12]().

*   **State Management**: Uses a `TypedDict` class `State` to track `question`, `context`, and `retriever_type` [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:133-138]().
*   **Retrieval Modes**: Supports multiple retrieval strategies including `retrieve` (raw code), `retrieve_doc` (documentation), and `retrieve_llm_doc` (LLM-generated summaries) [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:140-173]().

### 3. Docker Sandbox Execution
To safely evaluate the generated code, MatTools provides a `DockerSandbox` class [evaluation/Tools/mattools/src/docker_sandbox.py:8-12]().

*   **Environment**: The `Dockerfile` defines a Python 3.11 environment pre-loaded with scientific libraries like `numpy`, `ase`, `pymatgen`, and `phonopy` [evaluation/Tools/mattools/Dockerfile:8-25]().
*   **Execution Logic**: The `execute_file` method serializes function parameters using `pickle`, injects them into the container, and executes a wrapper script to capture the output [evaluation/Tools/mattools/src/docker_sandbox.py:58-123]().

"Code Entity to Execution Space"
```mermaid
graph TD
    subgraph "Local Code Space"
        QA["question.txt"]
        BLD["build_agent.py"]
        SRC["tool_source_code/pymatgen"]
    end

    subgraph "Docker Sandbox (mat-tool-ben)"
        WRAP["wrapper.py"]
        PKL["params.pkl"]
        MAIN["main.py"]
    end

    BLD -- "build_prompt" --> QA
    BLD -- "execute_file()" --> WRAP
    BLD -- "pickle.dumps()" --> PKL
    WRAP -- "import" --> MAIN
    MAIN -- "returns dict" --> WRAP
    WRAP -- "json.dumps" --> STDOUT["stdout/stderr"]
    STDOUT -- "logs" --> BLD
```
Sources: [evaluation/Tools/mattools/src/docker_sandbox.py:58-69](), [evaluation/Tools/mattools/src/docker_sandbox.py:125-157](), [evaluation/Tools/mattools/Dockerfile:1-30]()

## Implementation Details

### Evaluator Contract Format
The benchmark enforces a strict JSONL contract for evaluation. Every successful run must produce a JSON line with the following keys:
| Key | Description |
| :--- | :--- |
| `question_file_path` | Path to the source question segment [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:6]() |
| `function` | The complete string of the generated Python function [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:6]() |
| `function_name` | The exact name of the generated function [evaluation/Tools/mattools/src/claude_cli_test/build_agent.py:6]() |

### Data Structures

| File/Class | Responsibility |
| :--- | :--- |
| `JsonFileProcessor` | Handles extraction of `md_content` and code metadata from pre-processed JSON corpora [evaluation/Tools/mattools/src/json_handler.py:5-7](). |
| `MatToolBenLogger` | Custom logger for tracking benchmark progress and token usage [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:4](). |
| `load_chat_llm` | Factory function in `call_llms.py` that initializes `ChatOpenAI` or `ChatGoogleGenerativeAI` instances based on environment variables [evaluation/Tools/mattools/src/call_llms.py:59-86](). |

Sources: [evaluation/Tools/mattools/src/json_handler.py:18-47](), [evaluation/Tools/mattools/src/call_llms.py:14-58](), [evaluation/Tools/mattools/src/RAG_agent_test/build_agent.py:93-131]()

## Setup and Usage

### Environment Configuration
MatTools requires several environment variables for different runners:
*   `MATTOOLS_MODEL`: The target model name (e.g., `Agents-A1`) [evaluation/Tools/mattools/README.md:44]().
*   `CLAUDE_BIN`: Path to the Claude Code executable [evaluation/Tools/mattools/README.md:45]().
*   `OPENAI_API_KEY` / `GEMINI_API_KEY` / `DEEPSEEK_OFFICIAL`: Provider-specific keys [evaluation/Tools/mattools/src/call_llms.py:29-55]().

### Execution Commands
The benchmark is typically orchestrated via the `run_mattools.sh` script:
```bash
# Parser self-test (no LLM calls)
./scripts/run_mattools.sh --parser-self-test

# Standard inference run
MATTOOLS_LIMIT=6 MATTOOLS_MAX_PROCESS=2 ./scripts/run_mattools.sh
```
Sources: [evaluation/Tools/mattools/README.md:31-64]()

---

# Page: MolBench / MolClaw Benchmark

# MolBench / MolClaw Benchmark

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



This page documents the **MolBench / MolClaw** benchmark suite within the Agents-A1 evaluation framework. MolBench is designed to evaluate LLM agents on molecular screening, property prediction, and optimization tasks, utilizing both direct baseline runners and agentic workflows (e.g., Claude Code).

## Overview

The MolBench implementation in this repository provides a code-first evaluation harness for molecular science tasks. It supports multiple evaluation configurations, including the **ChemCoTBench** oracle-based evaluation and the **MolClaw** molecular screening tasks.

### Key Capabilities
- **Molecular Screening (MS):** Evaluating the model's ability to identify molecules with specific properties.
- **Direct Baseline Runner:** A lightweight inference loop for OpenAI-compatible endpoints.
- **Claude Code Agent Runner:** Integration for long-horizon agentic task execution using the Claude CLI.
- **Property Prediction:** Benchmarking accuracy in predicting chemical behaviors based on molecular structures.

[evaluation/Tools/README.md:155-157]()

---

## System Architecture

The benchmark operates through a wrapper script that orchestrates environment variables, configuration files, and the underlying Python evaluation logic.

### Data Flow Diagram

The following diagram illustrates the flow from configuration to result generation.

**MolBench Execution Flow**
```mermaid
graph TD
    subgraph "Configuration Space"
        CONFIG["baseline_molbench-ms-2.yaml"]
        ENV["Environment Variables<br/>(MODEL, OPENAI_API_KEY)"]
    end

    subgraph "Code Entity Space"
        WRAPPER["run_molbench.sh"]
        RUNNER["molbench/eval/direct_baseline.py"]
        CLAUDE_RUNNER["molbench/eval/claude_agent_runner.py"]
        ORACLE["ChemCoTBench Oracle"]
    end

    subgraph "Output Space"
        RESULTS["molbench/results/agent_prediction/"]
    end

    ENV --> WRAPPER
    CONFIG --> WRAPPER
    WRAPPER --> RUNNER
    WRAPPER --> CLAUDE_RUNNER
    RUNNER --> RESULTS
    CLAUDE_RUNNER --> RESULTS
    ORACLE -.->|Optional Artifact| RUNNER
```
**Sources:** [evaluation/Tools/README.md:181-199](), [evaluation/Tools/README.md:15-15]()

---

## Implementation Details

### 1. Direct Baseline Runner
The direct baseline runner is a lightweight script designed for rapid testing against OpenAI-compatible APIs. It processes molecular tasks defined in YAML configuration files.

- **Entrypoint:** `run_molbench.sh`
- **Primary Dependencies:** `rdkit`, `scikit-learn`, `networkx`, `pandas`.
- **Inference Logic:** It utilizes a standard request loop to prompt the model for molecular properties or screening decisions and compares them against ground truth data.

[evaluation/Tools/README.md:166-171]()

### 2. ChemCoTBench Oracle Requirements
A significant component of the MolBench suite is the **ChemCoTBench** (Chemical Chain-of-Thought Benchmark). This specific evaluation requires external oracle artifacts that are not bundled in the main repository due to size.

- **Artifact Path:** `molbench/molbench/eval/ChemCoTBench/baseline_and_eval/oracle/`
- **Format:** Pickle (`.pkl`) files.
- **Requirement:** If these files are missing, the evaluator will trigger an explicit setup error during execution.

[evaluation/Tools/README.md:27-30](), [evaluation/Tools/README.md:194-197]()

### 3. Claude Code Agent Runner
For tasks requiring agentic tool use (such as searching chemical databases or executing code snippets for molecular analysis), the benchmark integrates with the Claude CLI.

- **Mechanism:** The runner launches the `claude` binary to solve complex molecular optimization problems.
- **Environment:** Requires `ANTHROPIC_AUTH_TOKEN` and optionally `ANTHROPIC_BASE_URL` if using a proxy.

[evaluation/Tools/README.md:55-56](), [evaluation/Tools/README.md:133-139]()

---

## Configuration and Execution

### Configuration Files
Benchmarks are driven by YAML files located in `molbench/config/`. These files define the task subset (e.g., MS-1, MS-2) and the parameters for evaluation.

| Configuration File | Task Type |
| :--- | :--- |
| `baseline_molbench-ms-1.yaml` | Molecular Screening Subset 1 |
| `baseline_molbench-ms-2.yaml` | Molecular Screening Subset 2 |

[evaluation/Tools/README.md:191-191]()

### Execution Commands
The `run_molbench.sh` script serves as the primary interface.

**Standard Baseline Run:**
```bash
export MODEL=Agents-A1
export OPENAI_API_KEY=<YOUR_API_KEY>
../scripts/run_molbench.sh
```
[evaluation/Tools/README.md:181-186]()

**Custom Configuration Run:**
```bash
MOLBENCH_CONFIG=config/baseline_molbench-ms-2.yaml ../scripts/run_molbench.sh
```
[evaluation/Tools/README.md:190-191]()

---

## Component Interaction Map

This diagram bridges the Natural Language concepts of "Molecular Screening" to the specific code entities used in the benchmark.

**Natural Language to Code Mapping**
```mermaid
classDiagram
    class "Molecular Screening" {
        +Task: MS-1 / MS-2
        +Library: RDKit
    }
    class "Direct Runner" {
        +File: direct_baseline.py
        +Input: YAML Config
    }
    class "Agentic Runner" {
        +File: claude_agent_runner.py
        +Binary: claude_bin
    }
    class "Evaluator" {
        +Oracle: ChemCoTBench
        +Output: agent_prediction/
    }

    "Molecular Screening" --> "Direct Runner" : uses
    "Molecular Screening" --> "Agentic Runner" : uses
    "Direct Runner" --> "Evaluator" : feeds
    "Agentic Runner" --> "Evaluator" : feeds
```
**Sources:** [evaluation/Tools/README.md:155-164](), [evaluation/Tools/README.md:194-199]()

## Directory Structure Summary

| Path | Description |
| :--- | :--- |
| `molbench/` | Root directory for MolBench evaluation code. |
| `molbench/config/` | YAML configuration files for different benchmark tasks. |
| `molbench/results/` | Target directory for inference outputs (ignored by git). |
| `molbench/molbench/eval/` | Core evaluation logic and ChemCoTBench oracle directory. |

[evaluation/Tools/README.md:15-15](), [evaluation/Tools/README.md:198-199]()

---

# Page: τ²-Bench (Conversational Agent Evaluation)

# τ²-Bench (Conversational Agent Evaluation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



τ²-Bench is a comprehensive benchmark designed to evaluate conversational agents in realistic, multi-turn, tool-use scenarios. It employs a dual-control simulation framework where a **Service Agent** (the model under test) interacts with a **User Simulator** across three distinct domains: airline, retail, and telecom. Unlike static datasets, τ²-Bench requires agents to manage long-horizon goals, handle complex tool constraints, and maintain state across extended dialogues.

### Purpose and Scope
The framework evaluates the "reliability" and "helpfulness" of agents by measuring their ability to complete tasks using domain-specific APIs while adhering to business logic and user preferences. The repository provides the core simulation logic, task definitions, and evaluation scripts, while excluding large synthetic-task and SFT-generation files to maintain a lightweight footprint [evaluation/Tools/README.md:13-13]().

---

## 1. System Architecture & Data Flow

The τ²-Bench architecture is centered around a **Dual-Agent Simulation**. The `Service Agent` uses the model being evaluated (e.g., `Agents-A1`), while the `User Simulator` typically uses a strong baseline model (e.g., `deepseek-v3.2`) to provide consistent and challenging user behaviors [evaluation/Tools/README.md:51-51](), [evaluation/Tools/README.md:85-86]().

### Orchestration Sequence
The simulation follows a synchronous loop where the User Simulator initiates a request, and the Service Agent responds by either calling a tool or providing a natural language response.

1.  **Initialization**: The orchestrator loads a task from the domain-specific JSON file.
2.  **Environment Setup**: A Gymnasium-based environment is initialized with the target domain's API definitions and state.
3.  **Interaction Loop**:
    *   **User Turn**: The User Simulator generates a prompt based on the task goal.
    *   **Agent Turn**: The Service Agent processes the prompt. It may perform multiple tool calls (e.g., `search_flights`, `book_ticket`) before replying.
    *   **Observation**: The environment returns the results of tool executions to the Service Agent.
4.  **Termination**: The loop ends when the task is completed or the maximum turn limit is reached.
5.  **Evaluation**: The final state of the environment and the conversation logs are analyzed to determine task success.

### Code-to-Entity Mapping (Simulation Flow)

The following diagram maps the logical simulation steps to the code-level orchestration handled by the wrapper scripts and the underlying `tau2` package.

**Simulation Orchestration Diagram**
```mermaid
sequenceDiagram
    participant W as "run_tau2.sh (Wrapper)"
    participant O as "tau2.evaluator (Orchestrator)"
    participant A as "Service Agent (Agents-A1)"
    participant E as "Gymnasium Env (tau2.envs)"
    participant U as "User Simulator (deepseek-v3.2)"

    W->>O: "Launch with TAU2_DOMAIN and TAU2_AGENT_LLM"
    O->>E: "reset(domain_tasks.json)"
    loop Task Execution
        O->>U: "generate_user_prompt(goal)"
        U-->>O: "User Message"
        O->>A: "forward(User Message + Context)"
        loop Tool Use
            A->>E: "step(tool_call)"
            E-->>A: "observation (JSON)"
        end
        A-->>O: "Final Agent Response"
    end
    O->>O: "calculate_metrics(state, logs)"
    O->>W: "Write results to tau2/data/simulations/"
```
**Sources:** [evaluation/Tools/README.md:93-110]()

---

## 2. Evaluation Domains

τ²-Bench covers three domains, each with its own set of tools and business logic constraints:

| Domain | Description | Key Tools/APIs |
| :--- | :--- | :--- |
| **Airline** | Flight booking, cancellations, and upgrades. | `search_flights`, `get_ticket_info`, `update_seat` |
| **Retail** | Order tracking, returns, and inventory queries. | `check_order_status`, `list_products`, `initiate_return` |
| **Telecom** | Plan management, data top-ups, and billing. | `get_usage_details`, `change_plan`, `pay_bill` |

**Sources:** [evaluation/Tools/README.md:13-13](), [evaluation/Tools/README.md:93-93]()

---

## 3. Implementation Details

### Gymnasium Interface
The benchmark utilizes the OpenAI Gymnasium interface to standardize interactions between the agent and the domain APIs. Each domain is treated as an environment where:
*   **Action Space**: The set of available API calls for that domain.
*   **Observation Space**: The text-based results of API calls and the current conversation history.
*   **State**: The underlying database (e.g., user account info, flight schedules) that persists throughout the session.

### Configuration and CLI
The framework is highly configurable via environment variables, allowing for fine-grained control over the evaluation run.

**Key Configuration Variables:**
*   `TAU2_DOMAIN`: Sets the evaluation domain (`airline`, `retail`, or `telecom`) [evaluation/Tools/README.md:93-93]().
*   `TAU2_NUM_TASKS`: Number of tasks to run from the dataset [evaluation/Tools/README.md:94-94]().
*   `TAU2_AGENT_LLM`: The model ID for the Service Agent [evaluation/Tools/README.md:97-97]().
*   `TAU2_AGENT_LLM_ARGS`: JSON string containing LiteLLM arguments like `temperature`, `api_key`, and `api_base` [evaluation/Tools/README.md:105-105]().

**Command Structure:**
```bash
# Execute a retail domain evaluation with 10 tasks
TAU2_DOMAIN=retail \
TAU2_NUM_TASKS=10 \
TAU2_NUM_TRIALS=1 \
TAU2_MAX_CONCURRENCY=2 \
TAU2_AGENT_LLM="Agents-A1" \
../scripts/run_tau2.sh
```
**Sources:** [evaluation/Tools/README.md:92-100]()

---

## 4. Code Structure & Components

The following diagram bridges the high-level concepts to the specific file structure and code entities within the `evaluation/Tools/tau2` directory.

**τ²-Bench Entity Relationship Diagram**
```mermaid
classDiagram
    class WrapperScript {
        "scripts/run_tau2.sh"
        +run_inference()
        +check_data()
    }
    class Orchestrator {
        "tau2.evaluator"
        +run_task_loop()
        +aggregate_results()
    }
    class DomainEnv {
        "tau2.envs.Tau2Env"
        +step(action)
        +reset()
        +get_api_specs()
    }
    class AgentWrapper {
        "tau2.agents.LLMAgent"
        +call_llm()
        +parse_tool_calls()
    }

    WrapperScript --> Orchestrator : "invokes"
    Orchestrator --> DomainEnv : "manages state"
    Orchestrator --> AgentWrapper : "queries agent"
    DomainEnv --> TaskJSON : "loads from tau2/data/"
    AgentWrapper --> LiteLLM : "uses for API calls"
```
**Sources:** [evaluation/Tools/README.md:13-13](), [evaluation/Tools/README.md:102-108](), [evaluation/Tools/README.md:110-110]()

### Key Functions and Classes
*   **`run_tau2.sh`**: The primary entry point for evaluation. It resolves paths, sets environment defaults, and calls the native τ²-Bench runner [evaluation/Tools/README.md:17-17](), [evaluation/Tools/README.md:87-88]().
*   **`tau2/` Package**: Contains the core logic for the environments, including API implementations for airline, retail, and telecom [evaluation/Tools/README.md:13-13]().
*   **Data Handling**: Tasks are loaded from JSON files. Results and logs are written to `tau2/data/simulations/`, which are excluded from version control to prevent bloat [evaluation/Tools/README.md:110-110]().

---

## 5. Submission and Leaderboard
The output of the simulation is a set of JSON logs containing the full interaction history and final environment state. These logs are used to calculate:
1.  **Task Success Rate**: The percentage of tasks where the agent successfully achieved the user's goal.
2.  **API Reliability**: The frequency of valid vs. invalid tool calls.
3.  **Efficiency**: The number of turns taken to complete the task.

For leaderboard submission, the aggregated results from `tau2/data/simulations/` are formatted into the standard τ²-Bench submission schema.

**Sources:** [evaluation/Tools/README.md:110-110]()

---

# Page: VitaBench (Interactive Task Evaluation)

# VitaBench (Interactive Task Evaluation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



VitaBench is a comprehensive evaluation framework designed to assess the interactive capabilities of agents across complex, multi-turn service domains. It features a high-fidelity simulation environment with 66 specialized tools and a rubric-based sliding window evaluator to measure task success in delivery, in-store, and OTA (Online Travel Agency) scenarios.

## Overview and Architecture

VitaBench operates as a dual-agent simulation where a **User Simulator** interacts with the **Target Agent** (e.g., Agents-A1) to complete specific tasks. The environment provides a rich set of tools that allow the agent to query databases, manage orders, and process transactions.

### Data Flow and System Components

The evaluation process follows a structured pipeline from configuration loading to rubric-based judging.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskJSON["task.json (Task Descriptions)"]
        UserSim["User Simulator (LLM)"]
        Evaluator["Rubric Evaluator (LLM)"]
    end

    subgraph "Code Entity Space"
        Config["models.yaml (Model Configs)"]
        VitaRunner["run_vita.sh (Entrypoint)"]
        Environment["Vita Environment (66 Tools)"]
        ModelWrapper["src/vita/models.py"]
    end

    VitaRunner --> Config
    VitaRunner --> TaskJSON
    UserSim <-- "Dialogue" --> ModelWrapper
    ModelWrapper -- "Tool Calls" --> Environment
    Environment -- "Observation" --> ModelWrapper
    ModelWrapper --> Evaluator
    Evaluator -- "Final Score" --> Results["Evaluation Metrics"]
```

Sources: [evaluation/Tools/README.md:201-216](), [evaluation/Tools/README.md:230-238]()

## Domain and Tool Environment

VitaBench evaluates agents across three primary service domains, supported by a unified toolset.

| Domain | Description | Example Tasks |
| :--- | :--- | :--- |
| **Delivery** | Food and package logistics | Tracking orders, modifying delivery addresses, handling refunds. |
| **In-store** | Physical retail assistance | Inventory checks, membership management, in-store navigation. |
| **OTA** | Online Travel Agency | Flight bookings, hotel cancellations, itinerary adjustments. |

### Tool Integration
The environment provides **66 tools** that the agent must invoke using standard tool-calling protocols. These tools interface with simulated backends for:
*   **User Management:** Fetching profile details and membership status.
*   **Order Management:** Creating, updating, and canceling service requests.
*   **Search & Retrieval:** Querying product catalogs, flight schedules, or store locations.

Sources: [evaluation/Tools/README.md:243-245](), [evaluation/Tools/README.md:1-16]()

## Configuration and Implementation

VitaBench uses a YAML-based configuration system to manage different LLM providers for the agent, user simulator, and evaluator.

### Model Configuration (`models.yaml`)
Models are defined in `src/vita/models.yaml` (templated from `models_example.yaml`). This file specifies the API base URLs, keys, and specific parameters for each model entity.

```mermaid
classDiagram
    class VitaModelConfig {
        +String model_name
        +String api_base
        +String api_key
        +Float temperature
    }
    class VitaRunner {
        +VITA_DOMAIN
        +VITA_LANGUAGE
        +VITA_NUM_TASKS
        +run()
    }
    VitaRunner --> VitaModelConfig : loads via VITA_MODEL_CONFIG_PATH
```

### Key Execution Variables
The framework relies on environment variables to control the evaluation scope:
*   `MODEL`: The target agent being evaluated (e.g., `Agents-A1`).
*   `USER_MODEL`: The LLM driving the user simulation (defaults to `deepseek-v3.2`).
*   `EVALUATOR_MODEL`: The LLM responsible for rubric-based scoring (defaults to `deepseek-v3.2`).
*   `VITA_DOMAIN`: Comma-separated list of domains (`delivery,instore,ota`).

Sources: [evaluation/Tools/README.md:50-57](), [evaluation/Tools/README.md:203-208](), [evaluation/Tools/README.md:233-238]()

## Evaluation Protocol

VitaBench utilizes a **rubric-based sliding window evaluator**. Unlike simple string matching, the evaluator analyzes the entire interaction trace against a set of task-specific rubrics.

1.  **Interaction:** The Target Agent and User Simulator engage in a multi-turn dialogue until the task is completed or the turn limit is reached.
2.  **Trace Logging:** All tool calls, observations, and dialogue turns are recorded.
3.  **Rubric Scoring:** The `EVALUATOR_MODEL` reviews the logs. It checks for:
    *   **Goal Completion:** Did the agent fulfill the user's primary request?
    *   **Constraint Adherence:** Did the agent follow domain-specific rules (e.g., verifying identity before a refund)?
    *   **Tool Accuracy:** Were the correct tools used with valid parameters?

Sources: [evaluation/Tools/README.md:16-17](), [evaluation/Tools/README.md:235-236]()

## Execution Commands

### Installation
VitaBench requires a dedicated environment due to its specific tool dependencies.

```bash
cd evaluation/Tools/vita
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp src/vita/models_example.yaml src/vita/models.yaml
# Edit src/vita/models.yaml with provider details
```

### Running Evaluation
The wrapper script `run_vita.sh` orchestrates the process.

```bash
# Set configuration paths
export VITA_MODEL_CONFIG_PATH="$PWD/src/vita/models.yaml"
export MODEL=Agents-A1
export USER_MODEL=deepseek-v3.2
export EVALUATOR_MODEL=deepseek-v3.2

# Execute full evaluation across all domains
../scripts/run_vita.sh
```

Sources: [evaluation/Tools/README.md:209-216](), [evaluation/Tools/README.md:233-238]()

---

# Page: Instruction Following Evaluation

# Instruction Following Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/IF/.gitkeep](evaluation/IF/.gitkeep)
- [evaluation/IF/README.md](evaluation/IF/README.md)

</details>



This section documents the evaluation framework for Instruction Following (IF) and Context Learning within the Agents-A1 repository. The evaluation suite focuses on the model's ability to adhere to complex constraints, handle long-context reasoning, and follow multi-layered instructions across three primary benchmarks: **IFBench**, **IFEval**, and **LongBench-v2**.

## Overview of IF Evaluation Domain

The instruction following evaluation is situated within the `evaluation/IF/` directory [evaluation/IF/.gitkeep:1-1](). Unlike the agentic search or scientific tool domains, which rely on internal orchestration scripts, the IF domain leverages established external benchmarks to ensure comparability with state-of-the-art models like Qwen3.5.

### Evaluation Workflow

The evaluation process follows a standardized pipeline:
1.  **Dataset Acquisition**: Fetching source data from official repositories (AllenAI, Google Research, THU-NLP).
2.  **Inference**: Executing model completions using specific sampling parameters optimized for the Agents-A1 architecture.
3.  **Post-Processing**: Extracting answers (specifically for Chain-of-Thought outputs in LongBench).
4.  **Scoring**: Running official evaluation scripts to calculate accuracy and constraint-satisfaction metrics.

The following diagram illustrates the relationship between the evaluation datasets and the inference configuration:

**Instruction Following Data Flow**
```mermaid
graph TD
    subgraph "External_Benchmarks"
        IFB["IFBench (AllenAI)"]
        IFE["IFEval (Google)"]
        LB["LongBench-v2 (THU)"]
    end

    subgraph "Agents-A1_Inference_Logic"
        Params["Inference Parameters (Qwen3.5 Aligned)"]
        CoT["Chain-of-Thought Prompting"]
        Trunc["128K Token Truncation"]
    end

    subgraph "Evaluation_Execution"
        OfficialScripts["Official Eval Scripts"]
        Results["Accuracy / Constraint Metrics"]
    end

    IFB --> Params
    IFE --> Params
    LB --> Params
    Params --> CoT
    CoT --> Trunc
    Trunc --> OfficialScripts
    OfficialScripts --> Results
```
**Sources:** [evaluation/IF/README.md:1-61]()

---

## Benchmark Protocols

### 1. IFBench
IFBench is utilized to evaluate the model's performance on a wide array of instruction-following tasks provided by AllenAI [evaluation/IF/README.md:9-12]().

*   **Source**: [https://github.com/allenai/IFBench](https://github.com/allenai/IFBench)
*   **Focus**: Evaluating fine-grained instruction following across diverse categories.

### 2. IFEval
IFEval (Instruction Following Evaluation) focuses on "verifiable instructions," such as "write more than 400 words" or "do not use the word 'the'." [evaluation/IF/README.md:25-28]().

*   **Source**: [Google Research IFEval](https://github.com/google-research/google-research/tree/master/instruction_following_eval)
*   **Metric**: Strict constraint satisfaction rate.

### 3. LongBench-v2
LongBench-v2 is used to assess context learning and long-context information retrieval [evaluation/IF/README.md:42-49]().

*   **Source**: [THUDM/LongBench](https://github.com/THUDM/LongBench)
*   **Dataset**: [HuggingFace LongBench-v2](https://huggingface.co/datasets/THUDM/LongBench-v2)
*   **Protocol**:
    *   **Chain-of-Thought (CoT)**: Prompting is configured to use CoT reasoning before providing the final answer [evaluation/IF/README.md:61-61]().
    *   **Context Management**: Inputs are truncated to a maximum of **128K tokens** where necessary to fit within the model's primary context window [evaluation/IF/README.md:61-61]().
    *   **Extraction**: Final answers are extracted from the CoT response to report accuracy over the full dataset [evaluation/IF/README.md:61-61]().

**Sources:** [evaluation/IF/README.md:9-61]()

---

## Inference Configuration

To maintain consistency with leading models and ensure fair benchmarking, Agents-A1 uses inference parameters aligned with the Qwen3.5 standard across all three IF benchmarks [evaluation/IF/README.md:16-23]().

### Sampling Parameters
The following parameters are applied during the generation phase for IFBench, IFEval, and LongBench-v2:

| Parameter | Value | Description |
| :--- | :--- | :--- |
| `temperature` | `1.0` | Controls randomness in generation [evaluation/IF/README.md:18-18]() |
| `top_p` | `0.95` | Nucleus sampling threshold [evaluation/IF/README.md:19-19]() |
| `top_k` | `20` | Limits vocabulary to top K tokens [evaluation/IF/README.md:20-20]() |
| `min_p` | `0.0` | Minimum probability threshold [evaluation/IF/README.md:21-21]() |
| `presence_penalty` | `1.5` | Penalty for new tokens based on existing presence [evaluation/IF/README.md:22-22]() |
| `repetition_penalty`| `1.0` | Penalty for repeating tokens [evaluation/IF/README.md:23-23]() |

**Inference Parameter Mapping**
```mermaid
classDiagram
    class InferenceConfiguration {
        +float temperature: 1.0
        +float top_p: 0.95
        +int top_k: 20
        +float min_p: 0.0
        +float presence_penalty: 1.5
        +float repetition_penalty: 1.0
    }
    class BenchmarkRunner {
        +apply_params(InferenceConfiguration)
        +run_ifbench()
        +run_ifeval()
        +run_longbench_v2()
    }
    class LongContextHandler {
        +truncate_context(int 128000)
        +enable_cot(bool true)
        +extract_final_answer()
    }

    BenchmarkRunner --> InferenceConfiguration : "uses"
    BenchmarkRunner --> LongContextHandler : "invokes for LongBench"
```
**Sources:** [evaluation/IF/README.md:15-58](), [evaluation/IF/README.md:61-61]()

---

# Page: Machine Learning Engineering Evaluation

# Machine Learning Engineering Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/MLE/.gitkeep](evaluation/MLE/.gitkeep)
- [evaluation/MLE/README.md](evaluation/MLE/README.md)

</details>



The Machine Learning Engineering (MLE) evaluation domain assesses the model's ability to navigate the full lifecycle of a data science project, from raw data inspection to competitive model submission [evaluation/MLE/README.md:3-6](). Unlike short-turn tool tasks, MLE involves an open-ended solution space where the quality of an agent's work is only verifiable after a complete training and grading cycle [evaluation/MLE/README.md:8-12]().

## MLE-bench Lite

The benchmark utilized is **MLE-bench Lite**, a curated subset of OpenAI's MLE-bench consisting of 22 Kaggle competitions [evaluation/MLE/README.md:21-23](). These competitions cover diverse data modalities:

| Modality | Examples from Benchmark |
| :--- | :--- |
| **Tabular** | `new-york-city-taxi-fare-prediction`, `tabular-playground-series-dec-2021` |
| **Vision** | `aerial-cactus-identification`, `histopathologic-cancer-detection` |
| **NLP** | `jigsaw-toxic-comment-classification-challenge`, `spooky-author-identification` |
| **Audio** | `mlsp-2013-birds` |
| **Time-series** | `tabular-playground-series-may-2022` |

Each competition includes the original dataset, a task description, and a local grader that utilizes held-out private answers to map performance to the real Kaggle leaderboard [evaluation/MLE/README.md:24-25]().

Sources: [evaluation/MLE/README.md:21-53]()

## Evaluation Protocol

Agents are evaluated under a constrained compute budget to simulate real-world engineering limitations:
*   **Hardware**: Single NVIDIA H200 GPU [evaluation/MLE/README.md:62]().
*   **Time**: 12-hour wall-clock budget per run [evaluation/MLE/README.md:63]().
*   **Replication**: Each competition is executed across 3 seeds, with the average reported [evaluation/MLE/README.md:65-66]().
*   **Metric**: The primary metric is the **Medal Rate**, defined as the fraction of tasks where the agent's submission achieves a Gold, Silver, or Bronze medal based on official Kaggle thresholds [evaluation/MLE/README.md:73-75]().

### Inference Configuration
Sampling parameters are aligned with the Qwen3.5 standard to ensure consistency:
*   `temperature`: 1.0
*   `top_p`: 0.95
*   `top_k`: 20
*   `presence_penalty`: 1.5
*   `repetition_penalty`: 1.0

Sources: [evaluation/MLE/README.md:60-87]()

## Agentic Harness & Solution Tree

The MLE evaluation uses a specialized agentic harness that treats the engineering process as a search problem across a **Solution Tree**. Each node in this tree represents a candidate solution or a specific iteration of the code [evaluation/MLE/README.md:90-91]().

### Solution Tree State Machine
The harness manages transitions between solution states through specific tool calls:

1.  **Root Creation**: `write_full_code` creates a new root node, representing a fresh line of attack or a different model architecture [evaluation/MLE/README.md:110]().
2.  **Branching**: `patch_code` applies localized edits to an existing node, spawning a child node while preserving the history of the parent [evaluation/MLE/README.md:111]().
3.  **Observation**: `execute_code` runs the script associated with a node, capturing `stdout`, `exceptions`, and validation metrics [evaluation/MLE/README.md:112]().
4.  **Pruning**: `invalidate_node` marks nodes as untrustworthy (e.g., due to data leakage or overfitting) to remove them from ranking [evaluation/MLE/README.md:117]().

### Harness Architecture Diagram
The following diagram illustrates the relationship between the Agentic Harness, the Solution Tree, and the tool interface.

"MLE Harness Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Reasoning Loop"]
        B["Solution Strategy"]
        C["Analysis Report"]
    end

    subgraph "Code Entity Space"
        H["Agentic Harness"]
        T["Solution Tree"]
        
        subgraph "Tool Interface"
            T1["write_full_code"]
            T2["patch_code"]
            T3["execute_code"]
            T4["analyze"]
            T5["update_answer"]
        end
        
        N1["Root Node (Script V1)"]
        N2["Child Node (Script V1.1)"]
        OBS["Observations (stdout/metrics)"]
    end

    A --> B
    B --> T1
    B --> T2
    T1 --> N1
    T2 --> N2
    N1 --> T3
    T3 --> OBS
    OBS --> H
    H --> T
    T4 --> C
    C --> A
    T5 --> FIN["Final Kaggle Submission"]
```
Sources: [evaluation/MLE/README.md:88-124]()

## Tool Interface Detail

The harness provides a compact action space categorized by functional role:

### Code & Execution Tools
| Tool Name | Technical Role |
| :--- | :--- |
| `write_full_code` | Initializes a new script; generates a root node in the solution tree [evaluation/MLE/README.md:110](). |
| `patch_code` | Performs incremental diff-based edits; creates child nodes [evaluation/MLE/README.md:111](). |
| `execute_code` | Executes Python code; extracts validation metrics and submission validity [evaluation/MLE/README.md:112](). |
| `execute_bash` | Provides environment access for `pip install`, GPU status checks, and file system navigation [evaluation/MLE/README.md:113](). |

### Navigation & Memory Tools
| Tool Name | Technical Role |
| :--- | :--- |
| `list_nodes` | Returns a metric-ranked listing of all nodes in the solution tree [evaluation/MLE/README.md:115](). |
| `select_node` | Loads a specific node's code, plan, and execution history into the context [evaluation/MLE/README.md:116](). |
| `update_answer` | Designates a specific node's output as the official submission for the grader [evaluation/MLE/README.md:118](). |
| `write_notes` | Appends to a persistent notebook that survives context compaction/truncation [evaluation/MLE/README.md:121](). |

### The `analyze` Sub-Agent
To handle the 12-hour horizon, the harness includes an `analyze` tool. This spawns an isolated sub-agent with its own context window to perform deep-dive data exploration or result post-mortems [evaluation/MLE/README.md:123](). It returns a structured report to the main agent, preventing the main context from being overwhelmed by raw data logs [evaluation/MLE/README.md:96-99]().

### Data Flow for Submission
The following diagram traces the flow from a code edit to a graded submission.

"MLE Data Flow and Grading"
```mermaid
sequenceDiagram
    participant Agent as "Agentic Loop"
    participant Harness as "Harness (Solution Tree)"
    participant Env as "Execution Sandbox (H200)"
    participant Grader as "MLE-bench Grader"

    Agent->>Harness: patch_code (Edit Script)
    Harness->>Harness: Create Child Node
    Agent->>Harness: execute_code
    Harness->>Env: Run Python Script
    Env-->>Harness: Return stdout & submission.csv
    Harness-->>Agent: Provide Validation Metric
    Agent->>Harness: update_answer (Node ID)
    Harness->>Grader: Commit submission.csv
    Grader-->>Agent: Final Kaggle Score/Medal
```
Sources: [evaluation/MLE/README.md:90-124]()

---

# Page: Scientific Research Evaluation

# Scientific Research Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/Science/.gitkeep](evaluation/Science/.gitkeep)
- [evaluation/Science/README.md](evaluation/Science/README.md)

</details>



The Scientific Research evaluation domain for Agents-A1 focuses on assessing the model's ability to perform high-level reasoning, solve complex olympiad-level problems, and conduct research-oriented tasks using a tool-augmented framework. This domain covers four primary benchmarks: **HLE (Humanity’s Last Exam) with tools**, **HiPhO (High School Physics Olympiad)**, **FrontierScience-Olympiad (FS-O)**, and **FrontierScience-Research (FS-R)**.

## Overview of Scientific Benchmarks

The evaluation framework utilizes a unified tool-augmented reasoning pipeline for Agents-A1 across all scientific benchmarks [evaluation/Science/README.md:70-71](). This approach ensures that the model can leverage external knowledge and computational capabilities to solve problems that are beyond the scope of pure parametric memory.

### Supported Datasets

| Benchmark | Source | Description |
| :--- | :--- | :--- |
| **HLE w/ tools** | `cais/hle` | High-difficulty questions across diverse scientific and humanities fields. |
| **HiPhO** | `SciYu/HiPhO` | High School Physics Olympiad problems requiring deep physical intuition. |
| **FS-O** | `openai/frontierscience` | Frontier science problems at the Olympiad level. |
| **FS-R** | `openai/frontierscience` | Frontier science problems focused on research-level inquiry. |

**Sources:** [evaluation/Science/README.md:12-16](), [evaluation/Science/README.md:29-32](), [evaluation/Science/README.md:43-46](), [evaluation/Science/README.md:57-60]()

## Tool-Augmented Reasoning Framework

For Agents-A1, the scientific evaluation is conducted using a standardized set of four tool types. This framework allows the agent to interact with the external world to verify facts, perform complex calculations, and retrieve academic literature.

### Standardized Toolset
1.  **Search**: Used for general information retrieval via search engines.
2.  **Visit**: Used for accessing and parsing specific web page content.
3.  **Code**: A Python interpreter for numerical simulations, data analysis, and symbolic mathematics.
4.  **Scholar**: A specialized tool for searching and retrieving academic papers and scientific citations.

**Sources:** [evaluation/Science/README.md:19-19](), [evaluation/Science/README.md:70-71]()

### Data Flow and Tool Interaction
The following diagram illustrates the interaction between the Agents-A1 model and the scientific evaluation environment.

**Scientific Agent Reasoning Loop**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Scientific Question (HLE/HiPhO/FS)"]
        Thought["Internal Reasoning (CoT)"]
        FinalAnswer["Final Scientific Conclusion"]
    end

    subgraph "Code Entity Space"
        ToolDispatcher["Agent Tool Dispatcher"]
        SearchTool["google_search / serper"]
        VisitTool["jina_reader / visit"]
        CodeTool["python_interpreter / sandbox"]
        ScholarTool["academic_search / scholar"]
    end

    Input --> Thought
    Thought --> ToolDispatcher
    ToolDispatcher --> SearchTool
    ToolDispatcher --> VisitTool
    ToolDispatcher --> CodeTool
    ToolDispatcher --> ScholarTool
    
    SearchTool --> Thought
    VisitTool --> Thought
    CodeTool --> Thought
    ScholarTool --> Thought
    
    Thought --> FinalAnswer
```
**Sources:** [evaluation/Science/README.md:19-19](), [evaluation/Science/README.md:70-71]()

## Inference Parameters

To ensure reproducibility and fair comparison, specific inference parameters are mandated for each benchmark. While baseline models typically use their official reported scores, Agents-A1 and comparative baselines like Qwen3.5 are evaluated using the following configurations.

### HLE w/ Tools Parameters
The parameters for HLE are aligned with standard high-performance reasoning configurations [evaluation/Science/README.md:21-26]().

| Parameter | Value |
| :--- | :--- |
| `temperature` | 1.0 |
| `top_p` | 0.95 |
| `top_k` | 20 |

### Unified Scientific Parameters (HiPhO, FS-O, FS-R)
A unified set of hyperparameters is applied to the physics and frontier science benchmarks to maintain consistency across the scientific reasoning evaluation [evaluation/Science/README.md:50-54](), [evaluation/Science/README.md:64-68](), [evaluation/Science/README.md:70-71]().

| Parameter | Value |
| :--- | :--- |
| `temperature` | 0.6 |
| `top_p` | 0.95 |

**Sources:** [evaluation/Science/README.md:21-26](), [evaluation/Science/README.md:36-40](), [evaluation/Science/README.md:50-54](), [evaluation/Science/README.md:64-68]()

## Implementation Details

The evaluation infrastructure is organized under the `evaluation/Science/` directory [evaluation/Science/.gitkeep:1-1](). 

### Evaluation Execution Flow
The execution logic bridges the gap between the dataset samples and the agentic tool calls.

**Inference Execution Logic**
```mermaid
sequenceDiagram
    participant D as Dataset (HuggingFace)
    participant A as Agents-A1 Model
    participant T as Tool Framework (Search/Code/Scholar)
    participant E as Evaluator

    D->>A: Load Scientific Prompt
    loop Agent Reasoning
        A->>A: Generate Thought
        A->>T: Call Tool (e.g., python_interpreter)
        T-->>A: Return Observation (Result/Error)
    end
    A->>E: Submit Final Answer
    E->>E: Compare with Ground Truth
    Note over E: Metrics: Accuracy / Pass@1
```
**Sources:** [evaluation/Science/README.md:19-19](), [evaluation/Science/README.md:70-71]()

### Comparison Methodology
For benchmarks like HLE, where Agents-A1 (based on the Qwen architecture) is compared against other models, the framework requires that the baseline models are also evaluated using the same tool-augmented pipeline (search, visit, code, scholar) if official tool-use results are unavailable [evaluation/Science/README.md:19-19](). This ensures the evaluation measures the model's ability to *use* tools effectively rather than just the strength of the tools themselves.

**Sources:** [evaluation/Science/README.md:1-71]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.nojekyll](docs/.nojekyll)
- [docs/assets/InternScience_logo.png](docs/assets/InternScience_logo.png)
- [docs/index.html](docs/index.html)

</details>



The Agents-A1 project maintains a technical documentation website hosted via GitHub Pages. This site serves as the primary landing page for the project, providing high-level performance visualizations, model specifications, and quick access to model weights on HuggingFace and ModelScope.

### Documentation Infrastructure

The site is built as a static web project located within the `docs/` directory of the repository. It utilizes a custom-styled `index.html` with a modern, responsive CSS grid and flexbox layout to present benchmark data and architectural highlights.

#### Build and Deployment Flow
The documentation is deployed using GitHub Pages. The presence of the `.nojekyll` file [docs/.nojekyll:1-1]() ensures that GitHub's Jekyll build engine is bypassed, allowing the site to serve the raw HTML and assets directly from the `docs/` folder.

#### Code to Documentation Mapping
The following diagram illustrates how the documentation assets and configuration files relate to the rendered site components.

**Documentation Site Components**
```mermaid
graph TD
    subgraph "Repository Structure (Code Space)"
        ROOT["/"]
        DOCS["docs/"]
        ASSETS["docs/assets/"]
        LOGOS["docs/assets/model_logos/"]
        CONFIG[".nojekyll"]
        INDEX["index.html"]
    end

    subgraph "Documentation Site (Natural Language Space)"
        LANDING["Landing Page"]
        BRANDING["Project Branding"]
        VISUALS["Benchmark Charts"]
        PROVIDER["Model Provider Icons"]
    end

    ROOT --> DOCS
    DOCS --> CONFIG
    DOCS --> INDEX
    DOCS --> ASSETS
    ASSETS --> LOGOS

    INDEX -.->|"Defines Layout"| LANDING
    CONFIG -.->|"Enables Static Hosting"| LANDING
    ASSETS -.->|"InternScience_logo.png"| BRANDING
    ASSETS -.->|"a1_benchmarks_altair_grid.svg"| VISUALS
    LOGOS -.->|"DeepSeek/OpenAI/etc."| PROVIDER
```
Sources: [docs/.nojekyll:1-1](), [docs/index.html:1-122]()

---

### Site Structure & Configuration
The documentation site is organized to provide a seamless transition from high-level marketing/overview content to deep technical evaluation details. The configuration relies on standard web technologies (HTML5/CSS3) without heavy framework dependencies to ensure fast loading and easy maintenance.

For details, see [Documentation Site Structure & Configuration](#3.1).

| File | Role |
| :--- | :--- |
| `index.html` | Main entry point; defines the hero section, metrics grid, and navigation [docs/index.html:1-242](). |
| `.nojekyll` | Prevents GitHub Pages from ignoring files starting with underscores [docs/.nojekyll:1-1](). |
| `assets/` | Stores all visual media including the main logo and benchmark SVGs. |

Sources: [docs/index.html:1-242](), [docs/.nojekyll:1-1]()

---

### Documentation Assets & Model Logos
The site uses a variety of static assets to communicate performance and compatibility. This includes the `InternScience` branding and a comprehensive collection of logos for compared models (e.g., DeepSeek, Qwen, GPT-4o).

For details, see [Documentation Assets & Model Logos](#3.2).

**Asset Mapping to UI Elements**
```mermaid
graph LR
    subgraph "Asset Files"
        IS_LOGO["InternScience_logo.png"]
        BENCH_SVG["a1_benchmarks_altair_grid.svg"]
        ML_LOGOS["model_logos/*.png"]
    end

    subgraph "UI Sections (index.html)"
        HEADER["Site Header & Favicon"]
        HERO["Hero Visual (Altair Grid)"]
        COMP["Comparison Tables"]
    end

    IS_LOGO -->|"link[rel=icon]"| HEADER
    BENCH_SVG -->|".hero::before background"| HERO
    ML_LOGOS -->|"img tags"| COMP
```
Sources: [docs/index.html:11-11](), [docs/index.html:101-113](), [docs/assets/InternScience_logo.png:1-3]()

**Key Assets:**
*   **Branding:** The `InternScience_logo.png` is used for the site favicon and header [docs/index.html:11-11]().
*   **Visualizations:** The `a1_benchmarks_altair_grid.svg` provides the background visualization for the hero section [docs/index.html:108-108]().
*   **Model Logos:** A dedicated directory contains icons for various LLM providers used in benchmarking comparisons.

Sources: [docs/index.html:1-143](), [docs/assets/InternScience_logo.png:1-3]()

---

# Page: Documentation Site Structure & Configuration

# Documentation Site Structure & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.nojekyll](docs/.nojekyll)
- [docs/index.html](docs/index.html)

</details>



This page details the implementation and organizational structure of the Agents-A1 documentation website. The site is designed as a static, high-performance landing page and technical resource hub hosted via GitHub Pages. It serves as the primary entry point for researchers and engineers to access model weights, benchmark results, and evaluation protocols.

## Directory Layout & File Roles

The documentation source is contained within the `docs/` directory. The structure is flat to ensure simple path resolution for static assets and to facilitate rapid deployment without a complex build pipeline.

| File/Directory | Role | Implementation Detail |
| :--- | :--- | :--- |
| `docs/index.html` | **Main Entry Point** | Single-page application (SPA) style layout containing the hero section, benchmark visualizations, and resource links. |
| `docs/.nojekyll` | **Deployment Config** | Empty file that signals GitHub Pages to bypass the Jekyll processing engine. |
| `docs/assets/` | **Static Assets** | Stores logos, SVG visualizations, and provider icons used across the site. |

### The `.nojekyll` Configuration
The presence of `docs/.nojekyll` [docs/.nojekyll:1-2]() is critical for the deployment pipeline. By default, GitHub Pages uses Jekyll to process site files. Since the Agents-A1 documentation uses a custom structure and may include directories starting with underscores (common in documentation tools), the `.nojekyll` file ensures that the GitHub Pages server treats the `docs/` directory as a plain static file server, preventing unexpected file exclusions or processing errors.

Sources: [docs/.nojekyll:1-2](), [docs/index.html:1-11]()

---

## Landing Page Architecture (`index.html`)

The `index.html` file is a self-contained document using modern CSS (Flexbox, Grid, and CSS Variables) to create a responsive technical dashboard.

### Core Implementation Details
*   **Styling**: Uses a `:root` block to define a strict color palette including `--teal` (#0f9f9a), `--blue` (#2563eb), and `--panel` (#ffffff) [docs/index.html:13-25]().
*   **Typography**: Implements a system font stack for cross-platform consistency, prioritizing `-apple-system` and `Segoe UI` [docs/index.html:34-35]().
*   **Header**: A sticky navigation bar (`.site-header`) with `backdrop-filter: blur(12px)` for a modern UI feel [docs/index.html:45-53]().

### Data Flow: Asset Integration
The landing page integrates several external and internal resources. The following diagram illustrates how the `index.html` file references various system entities and external platforms.

**Diagram: Documentation Resource Mapping**
```mermaid
graph TD
    subgraph "Local Codebase (docs/)"
        INDEX["index.html"]
        LOGO["assets/InternScience_logo.png"]
        BENCH_SVG["assets/a1_benchmarks_altair_grid.svg"]
    end

    subgraph "External Entities"
        HF["Hugging Face Model Hub"]
        MS["ModelScope"]
        GH["GitHub Repository"]
    end

    INDEX -- "Favicon & Branding" --> LOGO
    INDEX -- "Visual Results" --> BENCH_SVG
    INDEX -- "href (hf-link)" --> HF
    INDEX -- "href (ms-link)" --> MS
    INDEX -- "href (nav-cta)" --> GH
```
Sources: [docs/index.html:11](), [docs/index.html:108](), [docs/index.html:211-222]()

---

## Site Organization & Visual Hierarchy

The site is organized into functional zones defined by CSS classes in `index.html`.

### 1. Hero Section (`.hero`)
The hero section serves as the primary "Natural Language Space" to "Code Entity Space" bridge, translating high-level model capabilities into specific links for deployment and inference.
*   **Benchmark Background**: Uses `a1_benchmarks_altair_grid.svg` as a CSS background element to immediately showcase model performance [docs/index.html:101-113]().
*   **Call to Action (CTA)**: Defined by `.btn` classes, providing direct paths to the model weights on Hugging Face (`.hf-link`) and ModelScope (`.ms-link`) [docs/index.html:208-222]().

### 2. Metric Dashboard (`.hero-meta`)
This section displays high-level technical specifications using a 3-column grid layout [docs/index.html:233-242]().

**Diagram: Entity Specification Flow**
```mermaid
graph LR
    subgraph "Model Metadata (index.html)"
        M1["35B MoE Architecture"]
        M2["128K Context Length"]
        M3["Agentic Specialization"]
    end

    subgraph "System Capabilities"
        S1["Long-Horizon Search"]
        S2["Scientific Research"]
        S3["Tool-Use Reasoning"]
    end

    M1 --> S3
    M2 --> S1
    M3 --> S2
```

### 3. Navigation (`.nav`)
The navigation bar provides deep links to different sections of the documentation and external resources. It uses a flexbox layout with a `nav-links` container [docs/index.html:54-71]().

Sources: [docs/index.html:89-113](), [docs/index.html:193-222](), [docs/index.html:233-242]()

---

## Technical Summary Table

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Responsive Max Width** | `1160px` via `--maxw` variable | [docs/index.html:24]() |
| **Theming** | Light mode with teal/blue accents | [docs/index.html:13-25]() |
| **Social Metadata** | OpenGraph tags for `og:title` and `og:type` | [docs/index.html:8-10]() |
| **Interactive Elements** | CSS transitions on `.btn:hover` | [docs/index.html:228-232]() |

Sources: [docs/index.html:1-242]()

---

# Page: Documentation Assets & Model Logos

# Documentation Assets & Model Logos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/InternScience_logo.png](docs/assets/InternScience_logo.png)
- [docs/assets/a1_benchmarks_altair_grid.svg](docs/assets/a1_benchmarks_altair_grid.svg)
- [docs/assets/model_logos/deepseek.svg](docs/assets/model_logos/deepseek.svg)
- [docs/assets/model_logos/kimi.png](docs/assets/model_logos/kimi.png)
- [docs/assets/model_logos/openai.svg](docs/assets/model_logos/openai.svg)
- [docs/assets/model_logos/ours.svg](docs/assets/model_logos/ours.svg)
- [docs/assets/model_logos/qwen.svg](docs/assets/model_logos/qwen.svg)
- [docs/assets/model_logos/stepfun.svg](docs/assets/model_logos/stepfun.svg)

</details>



This page catalogs the static visual assets used across the Agents-A1 documentation site. These assets include the primary project branding, data visualization components for benchmarks, and a standardized set of provider logos used to represent baseline models in comparative analysis.

## Core Branding & Visualization

The repository maintains high-resolution branding and complex SVG visualizations to support technical reporting and documentation.

### InternScience Logo
The primary identity for the project is stored as a high-density PNG file. It is used in the documentation header and landing pages.
*   **Path:** `docs/assets/InternScience_logo.png` [docs/assets/InternScience_logo.png:1-30]()

### Benchmark Visualization
To represent model performance across the six evaluation domains (Search, Engineering, Science, etc.), the documentation uses a complex SVG grid. This asset is generated to show comparative performance metrics in a compact, scalable format.
*   **Path:** `docs/assets/a1_benchmarks_altair_grid.svg` [docs/assets/a1_benchmarks_altair_grid.svg:1-5]()
*   **Technical Note:** The SVG contains embedded base64 image data for model icons, specifically using the InternLM/ours logo as a reference point within the visualization [docs/assets/a1_benchmarks_altair_grid.svg:5]().

**Sources:**
*   [docs/assets/InternScience_logo.png:1-30]()
*   [docs/assets/a1_benchmarks_altair_grid.svg:1-5]()

---

## Model Provider Logos

The `docs/assets/model_logos/` directory contains icons for the various LLM providers used during benchmarking and distillation. These assets ensure visual consistency when comparing Agents-A1 against other state-of-the-art models.

### Catalog of Assets

| Provider | File Path | Format |
| :--- | :--- | :--- |
| **InternLM (Ours)** | `docs/assets/model_logos/ours.svg` | SVG |
| **DeepSeek** | `docs/assets/model_logos/deepseek.svg` | SVG |
| **OpenAI** | `docs/assets/model_logos/openai.svg` | SVG |
| **Qwen** | `docs/assets/model_logos/qwen.svg` | SVG |
| **StepFun** | `docs/assets/model_logos/stepfun.svg` | SVG |
| **Kimi** | `docs/assets/model_logos/kimi.png` | PNG |

### Implementation Details

*   **Vector Consistency:** Most logos are provided in SVG format to allow for CSS-based scaling and color manipulation (using `fill="currentColor"`) within the documentation's UI components [docs/assets/model_logos/ours.svg:1](), [docs/assets/model_logos/deepseek.svg:1]().
*   **Internal Branding:** The `ours.svg` file represents the InternLM architecture that powers Agents-A1 [docs/assets/model_logos/ours.svg:1]().
*   **Gradient Definitions:** Some logos, such as Qwen and StepFun, utilize internal `<radialGradient>` and `<linearGradient>` definitions to maintain brand fidelity [docs/assets/model_logos/qwen.svg:6-13](), [docs/assets/model_logos/stepfun.svg:1]().

**Sources:**
*   [docs/assets/model_logos/ours.svg:1]()
*   [docs/assets/model_logos/deepseek.svg:1]()
*   [docs/assets/model_logos/openai.svg:1]()
*   [docs/assets/model_logos/qwen.svg:1-15]()
*   [docs/assets/model_logos/stepfun.svg:1]()
*   [docs/assets/model_logos/kimi.png:1-39]()

---

## Asset Integration Architecture

The following diagrams illustrate how static assets are mapped from the filesystem to the conceptual entities used in the documentation and benchmark reports.

### Documentation Asset Mapping
This diagram bridges the physical files in `docs/assets/` to their functional roles in the documentation system.

```mermaid
graph TD
    subgraph "Filesystem (Code Entity Space)"
        A1_LOGO["docs/assets/InternScience_logo.png"]
        BENCH_SVG["docs/assets/a1_benchmarks_altair_grid.svg"]
        MODEL_DIR["docs/assets/model_logos/"]
    end

    subgraph "Documentation Site (Natural Language Space)"
        SITE_HEADER["Site Branding"]
        PERF_VIS["Performance Visualization"]
        COMP_TABLE["Model Comparison Tables"]
    end

    A1_LOGO --> SITE_HEADER
    BENCH_SVG --> PERF_VIS
    MODEL_DIR --> COMP_TABLE
```
**Sources:**
*   [docs/assets/InternScience_logo.png:1-5]()
*   [docs/assets/a1_benchmarks_altair_grid.svg:1-5]()
*   [docs/assets/model_logos/ours.svg:1]()

### Model Logo Resolution Flow
This diagram shows how specific model identifiers in the benchmark code or documentation relate to the SVG/PNG assets.

```mermaid
graph LR
    subgraph "Provider Identifiers"
        ID_OURS["internlm-a1 / ours"]
        ID_DS["deepseek-v3"]
        ID_OAI["gpt-4o"]
        ID_QWEN["qwen-2.5-max"]
    end

    subgraph "Static Assets"
        FILE_OURS["docs/assets/model_logos/ours.svg"]
        FILE_DS["docs/assets/model_logos/deepseek.svg"]
        FILE_OAI["docs/assets/model_logos/openai.svg"]
        FILE_QWEN["docs/assets/model_logos/qwen.svg"]
    end

    ID_OURS -.-> FILE_OURS
    ID_DS -.-> FILE_DS
    ID_OAI -.-> FILE_OAI
    ID_QWEN -.-> FILE_QWEN
```
**Sources:**
*   [docs/assets/model_logos/ours.svg:1]()
*   [docs/assets/model_logos/deepseek.svg:1]()
*   [docs/assets/model_logos/openai.svg:1]()
*   [docs/assets/model_logos/qwen.svg:1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evaluation/IF/README.md](evaluation/IF/README.md)
- [evaluation/MLE/README.md](evaluation/MLE/README.md)
- [evaluation/Science/README.md](evaluation/Science/README.md)
- [evaluation/Search/README.md](evaluation/Search/README.md)
- [evaluation/Search/inference/agent.py](evaluation/Search/inference/agent.py)
- [evaluation/Search/judger/judge.py](evaluation/Search/judger/judge.py)
- [evaluation/Tools/README.md](evaluation/Tools/README.md)

</details>



This page provides definitions and technical context for codebase-specific terms, abbreviations, and domain concepts utilized in the **Agents-A1** repository. It serves as a reference for onboarding engineers to understand the architectural components, evaluation metrics, and external service integrations.

## Core Architectural Terms

### Agent Horizon
The "horizon" refers to the maximum length and complexity of agentic trajectories the model can handle while maintaining coherence. Agents-A1 scales this to an average of **45K tokens** [README.md:31-31](). This is achieved via a long-horizon knowledge-action infrastructure that integrates external knowledge, observations, and verifier outcomes [README.md:31-31]().

### Multi-Teacher Domain-Routed On-Policy Distillation
A training stage where knowledge is transferred from specialized domain-level teacher models to a unified student model [README.md:31-31](). It utilizes **Salient Vocabulary Alignment** to improve transfer efficiency across six heterogeneous domains [README.md:31-31]().

### Solution Tree Navigation (MLE)
In Machine Learning Engineering tasks, the agent treats optimization as a growing tree of solution nodes [evaluation/MLE/README.md:90-94]().
*   **Root Node**: Created by `write_full_code` when starting a fresh line of attack [evaluation/MLE/README.md:110-110]().
*   **Child Node**: Created by `patch_code` for incremental refinement [evaluation/MLE/README.md:111-111]().
*   **Observation**: Attached to a node after `execute_code`, including stdout, metrics, and artifacts [evaluation/MLE/README.md:93-94]().

### Multi-Turn ReAct Loop
The reasoning framework used in the search evaluation pipeline, following a "Reasoning + Acting" cycle [evaluation/Search/README.md:3-3]().

**Natural Language to Code Entity Space: Search Inference**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Question"]
        B["Tool Execution"]
        C["Reasoning Chain"]
        D["Final Answer"]
    end

    subgraph "Code Entity Space (evaluation/Search/)"
        direction LR
        E["MultiTurnReactAgent"] --> F["call_server()"]
        F --> G["OpenAI Client"]
        E --> H["TOOL_MAP"]
        H --> I["Visit()"]
        H --> J["Search()"]
        H --> K["PythonInterpreter()"]
        E --> L["_extract_reasoning()"]
        E --> M["<answer> tags"]
    end

    A -.-> E
    B -.-> H
    C -.-> L
    D -.-> M
```
**Sources:** [evaluation/Search/README.md:134-138](), [evaluation/Search/inference/agent.py:30-35](), [evaluation/Search/inference/agent.py:44-57](), [evaluation/Search/inference/agent.py:60-60]()

## Benchmark Definitions

### Long-Horizon Search Benchmarks
| Term | Definition | Source |
| :--- | :--- | :--- |
| **GAIA** | General AI Assistant benchmark focusing on tasks requiring tool use and multi-modality. | [evaluation/Search/README.md:7-7]() |
| **BrowseComp** | Web browsing comprehension benchmark. Uses a `retry@5` strategy and 300-call limit. | [evaluation/Search/README.md:8-13]() |
| **SEAL-0** | Search-augmented evaluation benchmark. | [evaluation/Search/README.md:10-10]() |
| **XBench** | Cross-lingual deep search benchmark (English/Chinese). | [evaluation/Search/README.md:11-11]() |

### Scientific & Engineering Benchmarks
| Term | Definition | Source |
| :--- | :--- | :--- |
| **MLE-bench Lite** | 22 Kaggle competitions spanning vision, NLP, and tabular data to test ML engineering. | [evaluation/MLE/README.md:21-23]() |
| **HLE w/ tools** | Humanity's Last Exam; evaluated using a tool-augmented pipeline (search, visit, code, scholar). | [evaluation/Science/README.md:10-19]() |
| **HiPhO / FS-O / FS-R** | Frontier science benchmarks (Olympiad and Research levels) using unified inference parameters. | [evaluation/Science/README.md:27-70]() |
| **MatTools** | Materials science benchmark utilizing a `pymatgen` source corpus. | [evaluation/Tools/README.md:14-14]() |
| **$\tau^2$-Bench** | Conversational agent evaluation across airline, retail, and telecom domains. | [evaluation/Tools/README.md:13-13]() |

## Tooling & Infrastructure Components

### External Services
*   **Serper**: Provides the backend for the `google_search` and `scholar` tools [evaluation/Search/README.md:37-37]().
*   **Jina**: Used for web page content extraction and markdown conversion in `tool_visit.py` [evaluation/Search/README.md:38-38]().
*   **SandboxFusion**: A sandboxed environment for executing Python code safely via `tool_python.py` [evaluation/Search/README.md:39-39]().

### MLE Harness Tools
The `evaluation/MLE/` harness defines specific code-manipulation tools:
*   `write_full_code`: Creates a new script [evaluation/MLE/README.md:110-110]().
*   `patch_code`: Applies localized edits [evaluation/MLE/README.md:111-111]().
*   `analyze`: Spawns a sub-agent for isolated data investigation [evaluation/MLE/README.md:123-123]().
*   `write_notes`: Persistent memory that survives context compaction [evaluation/MLE/README.md:121-121]().

**Natural Language to Code Entity Space: Evaluation Judger**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Judge Model Selection"]
        B["Correctness Logic"]
        C["Dataset-Specific Rubric"]
    end

    subgraph "Code Entity Space (evaluation/Search/judger/)"
        D["resolve_judge()"]
        E["is_correct_judgement()"]
        F["call_llm_judge()"]
        
        subgraph "Internal Parsers"
            G["_judge_xbench()"]
            H["_judge_hle()"]
            I["_judge_browsecomp()"]
        end
    end

    A --> D
    B --> E
    C --> F
    F --> G
    F --> H
    F --> I
```
**Sources:** [evaluation/Search/judger/judge.py:62-63](), [evaluation/Search/judger/judge.py:66-92](), [evaluation/Search/judger/judge.py:95-135]()

## Metrics & Parameters

### Inference Hyperparameters
The codebase frequently refers to "Qwen3.5 aligned" parameters [evaluation/IF/README.md:16-24]():
*   `temperature`: Typically 1.0 for IF/MLE and 0.6 for Search/Science [evaluation/IF/README.md:18-18](), [evaluation/Search/inference/agent.py:97-97]().
*   `presence_penalty`: Set to 1.5 to reduce repetition in long-horizon tasks [evaluation/IF/README.md:22-22]().
*   `top_k`: Usually set to 20 [evaluation/IF/README.md:20-20]().

### Performance Metrics
*   **Medal Rate**: The primary metric for MLE-bench, representing the fraction of tasks earning a Kaggle gold, silver, or bronze medal [evaluation/MLE/README.md:75-75]().
*   **Pass@k**: Used in search benchmarks (specifically `retry@5` for BrowseComp) [evaluation/Search/README.md:13-13]().
*   **SOTA**: "State of the Art" performance, claimed for Agents-A1 on Seal-0, HiPhO, and IFEval [README.md:47-47]().

**Sources:**
* [README.md:31-31]()
* [README.md:47-47]()
* [evaluation/Search/README.md:3-39]()
* [evaluation/Search/inference/agent.py:30-102]()
* [evaluation/Search/judger/judge.py:62-135]()
* [evaluation/MLE/README.md:21-123]()
* [evaluation/IF/README.md:16-24]()
* [evaluation/Science/README.md:10-70]()
* [evaluation/Tools/README.md:13-14]()