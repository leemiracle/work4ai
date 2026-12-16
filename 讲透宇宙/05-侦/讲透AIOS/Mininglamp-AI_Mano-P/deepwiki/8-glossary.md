<!-- source: DeepWiki mcp.deepwiki.com · repo Mininglamp-AI/Mano-P · page 8 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [pics/Benchmark_Overview.png](pics/Benchmark_Overview.png)
- [pics/OS-World-Verified-Specialized-Model.png](pics/OS-World-Verified-Specialized-Model.png)
- [pics/Online-Mind2Web.png](pics/Online-Mind2Web.png)
- [pics/mano-action.jpeg](pics/mano-action.jpeg)

</details>



This page provides technical definitions for codebase-specific terms, acronyms, and domain concepts utilized within the Mano-P project. It bridges the gap between high-level functional descriptions and the underlying implementation details found in the source code.

## 1. Core System Terms

| Term | Definition | Code Pointers |
|:---|:---|:---|
| **Mano-P** | The project name; "Mano" (Spanish for "hand") and "P" (Person/Party). A GUI-VLA agent designed for edge devices. | [README.md:36-40](), [README_CN.md:36-40]() |
| **GUI-VLA** | Graphical User Interface - Vision Language Action. A model architecture that processes visual screenshots and text to output executable GUI actions. | [README.md:40-41](), [README_CN.md:40-41]() |
| **Edge Mode** | Local inference execution on hardware (e.g., Apple M4 or USB Compute Stick) without sending data to external servers. | [README.md:59-62](), [README_CN.md:59-62]() |
| **Cloud Mode** | Inference performed via `mano.mininglamp.com` when local resources are unavailable or insufficient. | [README.md:41-42](), [README_CN.md:41-42]() |
| **Mano-Skill** | The integration interface layer allowing external agents (like Claude Code) to invoke Mano-P capabilities. | [README.md:41-42](), [README_CN.md:41-42]() |

### System Entity Mapping
The following diagram maps high-level system components to their respective code representations and deployment targets.

**Diagram: System Architecture to Code Mapping**
```mermaid
graph TD
    subgraph "Inference Layer"
        [Mano-VLA-Model] --> |"w4a16 Quantization"| [Mano-SDK]
        [Mano-SDK] --> |"Local Inference"| [Apple-M4-Chip]
        [Mano-SDK] --> |"Compute Stick"| [USB-4.0-Port]
    end

    subgraph "Client Execution Layer"
        [mano-cua] --> |"CLI Entry"| [Mano-Skill]
        [mano-client] --> |"Python SDK"| [Mano-Skill]
        [ClawHub] --> |"Agent Plugin"| [mano-cua]
    end

    [Mano-Skill] --> |"Task Request"| [Mano-SDK]
    [Mano-SDK] --> |"Visual Feedback"| [GSPruning-Algorithm]
```
Sources: [README.md:40-43](), [README.md:53-54](), [README_CN.md:40-43](), [README_CN.md:53-54]()

---

## 2. Training & Optimization Concepts

### Mano-Action
A bidirectional self-reinforcement learning framework. It operates on the principle of cycle consistency between text descriptions and visual actions.
*   **Text → Action**: Grounding natural language instructions into precise UI coordinates.
*   **Action → Text**: Describing performed actions to maintain semantic state.
*   **Pipeline**: Consists of three stages: SFT (Supervised Fine-Tuning) → Offline RL → Online RL.

### GSPruning (Global Spatial Pruning)
An optimization algorithm used to reduce the number of visual tokens processed by the model.
*   **Implementation**: Identifies "semantic outliers" (critical UI elements like buttons/icons) while preserving spatial anchor points.
*   **Impact**: Achieves 75–87.5% token reduction and 2–3× throughput speedup.

**Diagram: GSPruning Data Flow**
```mermaid
graph LR
    [Raw-Screenshot] --> [Spatial-Anchor-Detection]
    [Raw-Screenshot] --> [Semantic-Outlier-ID]
    [Spatial-Anchor-Detection] & [Semantic-Outlier-ID] --> [GSPruning-Engine]
    [GSPruning-Engine] --> |"Reduced Tokens"| [VLA-Inference-Loop]
    [VLA-Inference-Loop] --> [Action-Output]
```
Sources: [README.md:53-54](), [README_CN.md:53-54](), [pics/Online-Mind2Web.png:1-13]()

---

## 3. Benchmarks & Evaluation Metrics

The codebase evaluates performance across several specialized benchmarks.

### GUI & Navigation Benchmarks
*   **OSWorld**: A benchmark for open-ended computer tasks. Mano-P 1.0-72B achieved a #1 ranking with a 58.2% success rate. [README.md:58-59](), [pics/OS-World-Verified-Specialized-Model.png:1-25]()
*   **WebRetriever**: Evaluates web navigation and information retrieval. Mano-P uses the **NavEval** metric. [README.md:59-60](), [pics/WebRetriever.png:1-132]()
*   **Mind2Web**: Evaluation of web-based agents across different domains. [pics/Online-Mind2Web.png:1-23]()

### Perception & Cognition Metrics
Used primarily in the `Video-SME-2`, `MIT1003`, and `SalECI` benchmarks [README_CN.md:139-163]():
*   **CA (Category Accuracy)**: Accuracy in identifying UI element categories.
*   **CV (Category Value)**: F1 scores and accuracy for value extraction.
*   **PAR (Position/Action/Reasoning)**: Metrics for grounding actions.
*   **Saliency Metrics**:
    *   **KL (Kullback-Leibler Divergence)**: Lower is better.
    *   **CC (Correlation Coefficient)**: Higher is better.
    *   **NSS (Normalized Scanpath Saliency)**: Measures correspondence between saliency maps and fixations.

---

## 4. Technical Acronyms

| Acronym | Full Term | Context in Mano-P |
|:---|:---|:---|
| **CUA** | Computer Use Automation | General automation of desktop/OS tasks. |
| **BUA** | Browser Use Automation | Specialized automation within web browsers. |
| **SFT** | Supervised Fine-Tuning | The first stage of the Mano-Action training pipeline. |
| **RL** | Reinforcement Learning | Used in Offline/Online stages to refine agent decision-making. |
| **w4a16** | 4-bit Weight, 16-bit Activation | The mixed-precision quantization scheme used for edge deployment. |

Sources: [README.md:53-54](), [README.md:60-61](), [README_CN.md:40-41](), [README_CN.md:53-54]()