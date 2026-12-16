<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-VLA · page 4 Benchmarks and Evaluation · fetched 2026-11-18 -->

# Benchmarks and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The evaluation strategy for **Qwen-VLA** focuses on validating its capabilities as a **unified generalist model**. Unlike traditional approaches that require per-task or per-platform fine-tuning, Qwen-VLA is trained once on a heterogeneous mix of embodied data and evaluated across diverse simulation and real-world environments without per-benchmark adaptation [README.md:57-61]().

The evaluation covers two primary domains:
1.  **Simulation Benchmarks:** Focused on manipulation (LIBERO, RoboCasa, Simpler-WidowX, RoboTwin) and vision-language navigation (R2R, RxR) [README.md:63-66]().
2.  **Real-World Evaluation:** Conducted on the ALOHA bimanual platform, testing both in-domain proficiency and out-of-distribution (OOD) robustness against specialized baselines [README.md:79-82]().

### Unified Evaluation Framework

Qwen-VLA utilizes **Embodiment-Aware Prompt Conditioning** to switch between different evaluation suites. By simply modifying the text prompt (e.g., specifying the robot embodiment), the same set of weights can generate appropriate action trajectories for different hardware configurations and task requirements [README.md:51-53]().

The following diagram illustrates the relationship between the unified model and the various evaluation platforms:

**Qwen-VLA Unified Evaluation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Prompt["'Embodiment-Aware Prompt'"]
        Instr["'Task Instruction'"]
    end

    subgraph "Code Entity Space: Unified Model"
        QwenVLA["Qwen-VLA Generalist"]
        Backbone["Qwen3.5-4B Backbone"]
        Decoder["1.15B DiT Action Decoder"]
    end

    subgraph "Evaluation Platforms"
        ALOHA["'ALOHA Bimanual'"]
        WidowX["'Simpler-WidowX'"]
        GR1["'RoboCasa-GR1'"]
        VLN["'R2R / RxR Navigation'"]
    end

    Prompt --> QwenVLA
    Instr --> QwenVLA
    QwenVLA --> Backbone
    Backbone --> Decoder
    Decoder -- "Unified Action Space" --> ALOHA
    Decoder -- "Unified Action Space" --> WidowX
    Decoder -- "Unified Action Space" --> GR1
    Decoder -- "Trajectory Prediction" --> VLN
```
Sources: [README.md:41-43](), [README.md:49-51]()

---

### Simulation Benchmarks

Simulation evaluation spans a wide variety of tasks, from kitchen manipulation to indoor navigation. A key finding is that the **Qwen-VLA-Instruct** version significantly outperforms the **Qwen-VLA-Base** across all metrics, particularly in complex manipulation tasks like RoboTwin-Hard [README.md:63-66]().

| Benchmark | Domain | Primary Metric | Qwen-VLA-Instruct Result |
| :--- | :--- | :--- | :--- |
| **LIBERO** | Manipulation | Success Rate | 97.9 |
| **RoboCasa-GR1** | Kitchen Tasks | Success Rate | 56.7 |
| **Simpler-WidowX** | Pick & Place | Success Rate | 73.7 |
| **RoboTwin-Hard** | Complex Bimanual | Success Rate | 87.2 |
| **R2R** | Navigation | Oracle Success (OS) | 69.0 |

For a detailed breakdown of simulation results, including OOD generalization on `SimplerEnv-OOD` and `DOMINO`, see **[Simulation Benchmarks](#4.1)**.

Sources: [README.md:63-66](), [README.md:71-74]()

---

### Real-World Evaluation (ALOHA Platform)

The real-world evaluation focuses on the **ALOHA bimanual platform**. Qwen-VLA is compared against task-specific specialists like **GR00T N1.6** and **π₀.₅**. 

The results demonstrate the critical role of the **Progressive Training Recipe**. Specifically, the version of Qwen-VLA with pretraining (`w/ pretrain`) shows a massive performance jump compared to the version trained only on task-specific data (`w/o pretrain`), particularly in OOD scenarios such as changes in background or object instances [README.md:89-90](), [README.md:98-99]().

**Comparison of Specialist vs. Generalist Performance**
```mermaid
graph LR
    subgraph "Specialist Models (Per-Task)"
        GR00T["GR00T N1.6"]
        PI05["pi_0.5"]
    end

    subgraph "Generalist Model (All-in-One)"
        QVLA["Qwen-VLA-aloha (w/ pretrain)"]
    end

    subgraph "Evaluation Metrics"
        ID["'In-Domain Avg: 83.6%'"]
        OOD["'OOD Avg: 76.9%'"]
    end

    QVLA --> ID
    QVLA --> OOD
    GR00T -.-> ID
    PI05 -.-> ID
```
Sources: [README.md:81-82](), [README.md:90-100]()

For detailed real-world success rates across specific axes like `Color`, `Instance`, and `Instruction`, see **[Real-World Evaluation (ALOHA Platform)](#4.2)**.

Sources: [README.md:85-90](), [README.md:94-99]()

---

