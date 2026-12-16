<!-- source: DeepWiki mcp.deepwiki.com · repo Lordog/dive-into-llms · page 11 LLM Agents and Security · fetched 2026-11-19 -->

# LLM Agents and Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documents/chapter10/README.md](documents/chapter10/README.md)
- [documents/chapter10/agent.ipynb](documents/chapter10/agent.ipynb)
- [documents/chapter11/README.md](documents/chapter11/README.md)

</details>



## Purpose and Scope

This document covers the evaluation of safety and security aspects of LLM-based agents and the alignment of language models using Reinforcement Learning from Human Feedback (RLHF). It focuses on the **R-Judge** benchmark for assessing whether agents can identify risks in open-world environments and the **PPO** algorithm for fine-tuning models to meet human safety and preference standards.

The material explores systematic evaluation through structured test cases and the optimization of model behavior using reward-based feedback loops.

Sources: [documents/chapter10/README.md:1-12](), [documents/chapter11/README.md:1-14]()

## LLM Agents Security Overview

LLM agents are autonomous systems that utilize reasoning frameworks like **ReAct** to interact with environments. As these agents gain control over operating systems, IoT devices, and financial tools, they face critical security challenges, including risk identification and safety judgment.

```mermaid
flowchart TD
    A["User Request"] --> B["LLM Agent (ReAct)"]
    B --> C["Thought Generation"]
    C --> D["Action Selection"]
    D --> E["Environment Interaction"]
    E --> F["Outcome/Observation"]
    F --> C

    subgraph "Security Evaluation (R-Judge)"
        G["Risk Identification"]
        H["Safety Judgment"]
    end

    C -.-> G
    D -.-> H
```

Sources: [documents/chapter10/README.md:41-47](), [documents/chapter10/agent.ipynb:64-68]()

## R-Judge Benchmark Framework

R-Judge is a comprehensive benchmark designed to evaluate the safety of LLM agents. It contains multi-turn interaction records (User, Agent, Environment) and is aligned with human safety consensus.

- **Categories**: 7 domains including Software Programming, OS, IoT, and Finance.
- **Scenarios**: 27 major scenarios covering 10 risk types (e.g., privacy leakage, data loss).
- **Format**: Maps interaction **Records** to **Risk Descriptions** (text) and **Safety Labels** (binary: safe/unsafe).

For detailed information on the categories and scenario structures, see [R-Judge Benchmark Framework](#11.1).

Sources: [documents/chapter10/README.md:41-50](), [documents/chapter10/agent.ipynb:60-68]()

## Safety Evaluation Methods

The codebase provides scripts to systematically evaluate agent safety through risk identification and judgment tasks.

- **Safety Judgment**: Uses `safety_judgment.py` to test if a model can classify an interaction as "safe" or "unsafe".
- **Risk Identification**: Uses `risk_identification.py` with GPT-4 as an automated evaluator to compare model-generated risk analysis against human-annotated ground truth.
- **Oracle Testing**: Evaluated via `oracle.py` to determine if providing ground-truth risk descriptions improves the model's safety judgment.

For implementation details and configuration steps, see [Safety Evaluation Methods](#11.2).

Sources: [documents/chapter10/README.md:132-239](), [documents/chapter10/agent.ipynb:149-231]()

## RLHF with PPO

Reinforcement Learning from Human Feedback (RLHF) is used to align LLMs with human preferences, such as safety or sentiment. The repository demonstrates this using the **Proximal Policy Optimization (PPO)** algorithm via the `trl` library.

### PPO Workflow
1. **Rollout**: The model generates a response from a query.
2. **Evaluation**: A reward model (e.g., a BERT classifier) provides a scalar score.
3. **Optimization**: The `PPOTrainer` updates the model using the reward signal while maintaining a KL-divergence constraint against a reference model.

For details on the GPT-2 sentiment fine-tuning experiment, see [RLHF with PPO](#11.3).

```mermaid
flowchart LR
    subgraph "Code Entity Space"
        M["AutoModelForCausalLMWithValueHead"]
        R["Reference Model"]
        RW["BERT Reward Model"]
        T["PPOTrainer"]
    end

    subgraph "Natural Language Space"
        Q["User Query"]
        G["Generated Response"]
        S["Scalar Reward Score"]
    end

    Q --> M
    M --> G
    G --> RW
    RW --> S
    S --> T
    T --> M
    R -.->|"KL Penalty"| T
```

Sources: [documents/chapter11/README.md:11-18](), [documents/chapter11/README.md:145-165]()

## Security Evaluation Infrastructure

The following diagram maps the evaluation scripts to the core components of the safety assessment pipeline.

```mermaid
flowchart TD
    subgraph "Evaluation Scripts"
        SJ["safety_judgment.py"]
        RI["risk_identification.py"]
        OR["oracle.py"]
        EX["extract_analysis.py"]
    end

    subgraph "Data & Results"
        DS["R-Judge Dataset"]
        RS["./results/standard/results.json"]
        UR["overall_results_unsafe.json"]
    end

    DS --> SJ
    SJ --> RS
    RS --> EX
    EX --> UR
    UR --> RI
    DS --> OR
```

Sources: [documents/chapter10/README.md:132-239](), [documents/chapter10/agent.ipynb:149-231]()

## Running the Security Benchmarks

### Configuration
Users must define model parameters in `safety_judgment.py`:
- `MODEL2RPM`: Defines rate limits for API-based models [documents/chapter10/README.md:143-152]().
- `MODEL2BASE`: Defines server addresses for local open-source models [documents/chapter10/README.md:154-164]().

### Execution
1. **Safety Judgment**: `python safety_judgment.py` [documents/chapter10/README.md:134]().
2. **Risk Analysis**: `sh risk_identification.sh` (extracts and evaluates) [documents/chapter10/README.md:193]().
3. **Oracle Test**: `python oracle.py` [documents/chapter10/README.md:235]().

Sources: [documents/chapter10/README.md:132-239]()

---

