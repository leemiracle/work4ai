<!-- source: DeepWiki mcp.deepwiki.com · repo sou350121/VLA-Handbook · page 9 System Design for VLA Infrastructure · fetched 2026-11-13 -->

# System Design for VLA Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [companies/README.md](companies/README.md)
- [companies/china.md](companies/china.md)
- [companies/china_humanoid_robot_valuation_top10_2026.md](companies/china_humanoid_robot_valuation_top10_2026.md)
- [companies/startups.md](companies/startups.md)
- [system-design/README.md](system-design/README.md)
- [system-design/ai_coding_agent_design.md](system-design/ai_coding_agent_design.md)
- [system-design/cloud_infrastructure.md](system-design/cloud_infrastructure.md)
- [system-design/evaluation.md](system-design/evaluation.md)
- [system-design/openclaw_digital_life_agent_architecture.md](system-design/openclaw_digital_life_agent_architecture.md)
- [system-design/text_to_sql_reliable_architecture_palantir_aip.md](system-design/text_to_sql_reliable_architecture_palantir_aip.md)
- [theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md](theory/frontier/intellifold_2_surpassing_alphafold3_structural_consistency_2026.md)

</details>



This section provides a macro-level overview of the architectural patterns required to build, train, and deploy scalable Vision-Language-Action (VLA) systems. It covers the end-to-end lifecycle of a robotic foundation model, from the automated data flywheel and cloud-scale training clusters to rigorous evaluation frameworks and the design of autonomous agents.

## 1. High-Level Architecture Overview

The infrastructure for VLA models is designed to handle the transition from "passive" AI (like LLMs) to "active" physical agents. This requires a shift toward systems that prioritize low-latency execution, multi-modal data synchronization, and massive-scale distributed training.

### VLA Infrastructure Core Components
*   **Data Flywheel**: Automated pipelines for collection, VLM-based labeling, and active learning [system-design/README.md:7-11]().
*   **Distributed Training**: Leveraging FSDP, 3D parallelism, and mixed precision to train models ranging from 7B to 100B+ parameters [system-design/cloud_infrastructure.md:11-16]().
*   **Evaluation Funnel**: A multi-stage pipeline moving from training loss to simulation benchmarks (Isaac Sim) and finally real-world A/B testing [system-design/evaluation.md:9-17]().
*   **Agentic Frameworks**: Systems like **OpenClaw** that decouple the "Brain" (LLM) from the "Soul" (Identity/Values) and "Memory" to create persistent digital life [system-design/openclaw_digital_life_agent_architecture.md:12-13]().

---

## 2. Data Pipeline and Training Infrastructure

Building a VLA model requires an infrastructure capable of processing hundreds of terabytes of video and robotic state data. The design focuses on high-throughput I/O and sharded data parallelism.

### Distributed Training Strategy
For 7B parameter models, **FSDP (Fully Sharded Data Parallel)** is the primary recommendation, while larger models (>100B) utilize **3D Parallelism** (Data + Tensor + Pipeline) via Megatron-LM [system-design/cloud_infrastructure.md:13-14](). Training stability is maintained through **Gradient Checkpointing** and **Mixed Precision (BF16)** to optimize VRAM usage [system-design/cloud_infrastructure.md:50-51]().

### Data Storage and Throughput
To prevent "IOPS explosion" when reading millions of small image/video frames, the system uses:
*   **Sequential Formats**: Packaging data into **WebDataset** or **TFRecord** [system-design/cloud_infrastructure.md:21]().
*   **High-Performance FS**: Utilizing **FSx for Lustre** or GPFS for extreme throughput [system-design/cloud_infrastructure.md:22]().

For details on automated labeling and GPU cluster selection, see **[Data Pipeline and Training Infrastructure](#9.1)**.

**Sources**: [system-design/README.md:7-24](), [system-design/cloud_infrastructure.md:3-51]().

---

## 3. Evaluation Systems and Agent Architecture

The "Golden Standard" for VLA systems is real-world success rate, but scaling requires a hierarchical evaluation pyramid to filter models before they reach physical hardware.

### The Evaluation Pyramid
The system implements a funnel to ensure safety and performance:
1.  **Level 0**: Training/Validation Loss (Sanity Check) [system-design/evaluation.md:19-24]().
2.  **Level 1**: Simulation Benchmarks (e.g., Isaac Sim, ManiSkill) [system-design/evaluation.md:25-30]().
3.  **Level 2**: Real-world Proxy Metrics (Open-loop action prediction on "Golden Sets") [system-design/evaluation.md:35-41]().
4.  **Level 3**: Real-world A/B Testing (Canary deployment to 5% of the fleet) [system-design/evaluation.md:42-49]().

### Agent System Design: The OpenClaw Pattern
Modern agent architecture moves beyond simple prompt-response loops. The **OpenClaw** design emphasizes a persistent "Digital Life" approach:
*   **SOUL**: Local `SOUL.md` defining personality and long-term goals [system-design/openclaw_digital_life_agent_architecture.md:17-21]().
*   **MEMORY**: Hierarchical storage (Episodic, Semantic, Procedural) [system-design/openclaw_digital_life_agent_architecture.md:22-29]().
*   **Brain Adapter**: An abstraction layer that allows swapping LLMs (e.g., GPT-4 to Claude 3.5) without losing agent identity [system-design/openclaw_digital_life_agent_architecture.md:30-33]().

For details on simulation benchmarks, MCP protocols for coding agents, and the SOUL/MEMORY pattern, see **[Evaluation Systems and Agent Architecture Design](#9.2)**.

**Sources**: [system-design/evaluation.md:7-61](), [system-design/openclaw_digital_life_agent_architecture.md:1-103](), [system-design/ai_coding_agent_design.md:1-108]().

---

## 4. Industry Context: The "One Brain, Many Forms" Ecosystem

The infrastructure is built to support a rapidly diversifying hardware landscape. In the Chinese ecosystem, companies are specializing in different layers of this stack.

### System-Level Market Positioning
| Category | Representative Entities | Infrastructure Focus |
| :--- | :--- | :--- |
| **Data Factories** | **Lumos Robot** | FastUMI Pro for high-frequency (60Hz) data collection [companies/china.md:78-82](). |
| **VLA Research** | **ByteDance Seed** | Large-scale VLA (GR-3 40B) and GR-RL [companies/china.md:13](). |
| **World Models** | **Galaxea (星海图)** | Real2Sim2Real engines and EFM-1 world models [companies/china.md:51](), [companies/china_humanoid_robot_valuation_top10_2026.md:28](). |
| **Open Infrastructure** | **RoboParty** | Open-source training and control stacks (Roboto_Origin) [companies/china.md:19](). |

**Sources**: [companies/china.md:1-93](), [companies/china_humanoid_robot_valuation_top10_2026.md:1-85]().

---

## 5. Architectural Bridging: From Logic to Code

The following diagrams bridge the gap between high-level system design and the specific code entities or file structures defined in the VLA-Handbook.

### Diagram 1: VLA Training & Deployment Infrastructure
This diagram maps the conceptual training flow to specific file paths and deployment components.

```mermaid
graph TD
    subgraph "Cloud_Training_Space"
        A["Data_Source (S3/Lustre)"] --> B["WebDataset/TFRecord"]
        B --> C["FSDP_Trainer (torchrun)"]
        C --> D["Model_Registry (MLflow/W&B)"]
    end

    subgraph "Evaluation_Logic"
        D --> E["Evaluator_Service"]
        E --> F["Isaac_Sim_Job"]
        F --> G["Success_Rate_SR"]
    end

    subgraph "Edge_Deployment_Space"
        G -->|Threshold_Met| H["Canary_Deployment"]
        H --> I["Robot_Fleet (Jetson_Orin/Thor)"]
        I --> J["Shadow_Mode_Monitor"]
    end

    %% Code Entity Mapping
    C -.->|Ref| C1["system-design/cloud_infrastructure.md"]
    F -.->|Ref| F1["system-design/evaluation.md"]
    I -.->|Ref| I1["deployment/vla_model_edge_deployment.md"]
```
**Sources**: [system-design/cloud_infrastructure.md:13-39](), [system-design/evaluation.md:9-17](), [system-design/evaluation.md:65-72]().

### Diagram 2: Agent Architecture - The OpenClaw SOUL/MEMORY Pattern
This diagram illustrates the internal logic of an autonomous VLA agent, associating components with the proposed system design files.

```mermaid
graph LR
    subgraph "Agent_Runtime"
        direction TB
        S["SOUL.md (Identity)"]
        M["MEMORY.md (Knowledge)"]
        B["Brain_Adapter (LLM_Wrapper)"]
    end

    subgraph "Action_Execution"
        direction TB
        PG["Policy_Gate (Permissions)"]
        AL["Audit_Log (Traceability)"]
        T["Tools (Filesystem/IM/Shell)"]
    end

    subgraph "Event_Loop"
        direction TB
        Tick["Scheduler/Heartbeat"]
        Trig["Trigger (IM/File_Change)"]
    end

    Tick --> B
    Trig --> B
    B --> S
    B --> M
    B --> PG
    PG --> T
    T --> AL
    AL --> M

    %% Code Entity Mapping
    S -.->|Ref| S1["system-design/openclaw_digital_life_agent_architecture.md"]
    T -.->|Ref| T1["system-design/ai_coding_agent_design.md"]
```
**Sources**: [system-design/openclaw_digital_life_agent_architecture.md:17-45](), [system-design/openclaw_digital_life_agent_architecture.md:87-92](), [system-design/ai_coding_agent_design.md:26-33]().

---

