<!-- source: DeepWiki mcp.deepwiki.com · repo Mininglamp-AI/Mano-P · page 5 Benchmark Performance · fetched 2026-11-16 -->

# Benchmark Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/Benchmark_Overview.png](pics/Benchmark_Overview.png)

</details>



Mano-P 1.0 is evaluated across a comprehensive suite of benchmarks to validate its capabilities in GUI grounding, autonomous agent execution, visual perception, and context learning. These evaluations range from specialized GUI-focused tasks to broad multimodal reasoning.

The performance results highlight Mano-P's leadership in the field, specifically its #1 ranking on the OSWorld benchmark for specialized GUI models and its state-of-the-art performance on the WebRetriever protocol.

### Benchmark Ecosystem Overview

The evaluation of Mano-P is categorized into three primary domains, as illustrated in the project's [Benchmark Overview image](pics/Benchmark_Overview.png). These domains reflect the model's transition from raw perception to complex, multi-step action execution.

#### Benchmark Domain Relationship
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserTask["User Task Description"]
    end

    subgraph "Mano-P Reasoning Loop"
        Think["Think (Reasoning)"]
        Act["Act (Action Generation)"]
        Verify["Verify (State Check)"]
    end

    subgraph "Code Entity Space"
        Benchmark_Grounding["GUI Grounding Benchmarks"]
        Benchmark_CUA["CUA/BUA (OSWorld, WebRetriever)"]
        Benchmark_Perception["Perception & Cognition (Video-SME-2)"]
        Benchmark_CL["Context Learning (CL-bench)"]
    end

    UserTask --> Think
    Think --> Act
    Act --> Verify
    Verify -- "Success/Failure" --> Think

    Act --> Benchmark_Grounding
    Act --> Benchmark_CUA
    Think --> Benchmark_Perception
    Think --> Benchmark_CL
```
Sources: [README.md:53-54](), [README_CN.md:53-54]()

---

### Evaluation Categories

#### 1. GUI Grounding and CUA/BUA Benchmarks
This category evaluates the model's ability to translate high-level commands into precise mouse and keyboard actions across various operating systems and web environments.
*   **OSWorld**: Mano-P 1.0-72B achieved a **58.2% success rate**, ranking **#1** among specialized GUI agent models [README.md:58]().
*   **WebRetriever**: Mano-P 1.0 scored **41.7 NavEval**, outperforming Gemini 2.5 Pro and Claude 4.5 Computer Use [README.md:59]().
*   **GUI Grounding**: High-precision coordinate prediction for UI elements [README_CN.md:105-111]().

For details, see [GUI Grounding and CUA/BUA Benchmarks](#5.1).

#### 2. Perception, Cognition, and Saliency Benchmarks
These benchmarks focus on the model's "eyes"—its ability to understand visual hierarchies, identify important UI regions (saliency), and reason about video-based temporal changes.
*   **Video-SME-2**: Evaluates CA, CV, PAR, and Saliency metrics across different protocols [README_CN.md:139-163]().
*   **Saliency Benchmarks**: Includes MIT1003 and SalECI, measuring how well the model identifies human-centric visual focus points.

For details, see [Perception, Cognition, and Saliency Benchmarks](#5.2).

#### 3. Context Learning Benchmark
This evaluates the model's ability to adapt to new information or environments within a single session without retraining.
*   **CL-bench**: Performance on the Tencent-Hunyuan CL-bench for continual/context learning [README_CN.md:237-238]().

For details, see [Context Learning Benchmark](#5.3).

---

### Technical Performance on Edge Hardware

Beyond task accuracy, Mano-P is benchmarked for its efficiency on local hardware. This ensures that the "AI for Personal" vision is achievable on consumer-grade devices like the Mac mini or MacBook.

| Metric | Hardware | Value |
| :--- | :--- | :--- |
| **Prefill Speed** | Apple M4 Pro | 476 tokens/s |
| **Decode Speed** | Apple M4 Pro | 76 tokens/s |
| **Peak Memory** | Apple M4 Pro | 4.3 GB |
| **Quantization** | N/A | w4a16 (Mixed Precision) |

Sources: [README.md:60-61](), [README_CN.md:60-61]()

### Data Flow to Benchmarks
The following diagram bridges the high-level benchmark categories to the specific training stages and data types described in the [Mano Technical Report](https://arxiv.org/abs/2509.17336).

```mermaid
graph LR
    subgraph "Training Pipeline"
        SFT["Stage I: SFT"]
        OffRL["Stage II: Offline RL"]
        OnRL["Stage III: Online RL"]
    end

    subgraph "Benchmark Suites"
        Grounding["GUI Grounding"]
        OSWorld["OSWorld (CUA)"]
        VideoSME["Video-SME-2"]
        CLBench["CL-bench"]
    end

    SFT --> Grounding
    SFT --> VideoSME
    OffRL --> OSWorld
    OnRL --> OSWorld
    OnRL --> CLBench

    style OSWorld stroke-width:4px
```
Sources: [README.md:53-54](), [README_CN.md:53-54](), [README_CN.md:134-238]()

---

