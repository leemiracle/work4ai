<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M3 · page 4 Glossary · fetched 2026-12-14 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/01-bug-report.yml](.github/ISSUE_TEMPLATE/01-bug-report.yml)
- [.github/ISSUE_TEMPLATE/02-capability-request.yml](.github/ISSUE_TEMPLATE/02-capability-request.yml)
- [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml](.github/ISSUE_TEMPLATE/03-benchmark-gap.yml)
- [.github/ISSUE_TEMPLATE/04-deployment.yml](.github/ISSUE_TEMPLATE/04-deployment.yml)
- [README.md](README.md)
- [figures/efficiency_gqa_vs_msa.png](figures/efficiency_gqa_vs_msa.png)

</details>



This glossary provides technical definitions for model architecture components, inference parameters, benchmarking terms, and GitHub project management labels specific to the MiniMax-M3 ecosystem. It serves as a central reference for engineers and contributors to ensure consistent terminology across the codebase and community discussions.

## Model Architecture & Core Technology

The MiniMax-M3 architecture is a Mixture-of-Experts (MoE) model designed for native multimodality and extreme context lengths.

| Term | Definition | Implementation Detail |
| :--- | :--- | :--- |
| **MiniMax Sparse Attention (MSA)** | A high-performance sparse attention operator designed for million-token contexts. | Replaces standard Attention/GQA to reduce compute/memory footprint. [README.md:32-34]() |
| **Native Multimodality** | A training approach where the model undergoes mixed-modality training from the first step. | Enables semantic fusion across text, image, and video. [README.md:23-23]() |
| **MoE (Mixture-of-Experts)** | A sparse model architecture where only a subset of parameters is activated per token. | M3 has ~428B total parameters with ~23B activated parameters. [README.md:20-20]() |
| **Context Scaling** | The ability of the model to maintain performance and efficiency as input length increases. | M3 supports up to 1M tokens. [README.md:20-20]() |

### Technology Mapping: Attention Mechanisms
The following diagram illustrates the relationship between the conceptual "Natural Language Space" of user requirements and the "Code Entity Space" of the MSA implementation.

**Title: MSA Implementation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space (Requirements)"
        REQ1["1M Token Context"]
        REQ2["High Decoding Speed"]
        REQ3["Low Memory Footprint"]
    end

    subgraph "Code Entity Space (Implementation)"
        MSA_OP["MiniMax Sparse Attention (MSA)"]
        GQA_COMP["GQA (Baseline Comparison)"]
        EFF_FIG["figures/efficiency_gqa_vs_msa.png"]
    end

    REQ1 --> MSA_OP
    REQ2 --> MSA_OP
    REQ3 --> MSA_OP
    MSA_OP -.->|Performance Benchmark| GQA_COMP
    GQA_COMP -.->|Visualized in| EFF_FIG
```
**Sources:** [README.md:24-38](), [figures/efficiency_gqa_vs_msa.png:1-1]()

## Inference & Deployment Terms

### Reasoning Modes
MiniMax-M3 introduces a `thinking` parameter to control internal reasoning processes during inference [README.md:47-47]().

*   **`enabled`**: Reasoning is always active for every request. [README.md:48-48]()
*   **`adaptive`**: The model autonomously decides if a query requires additional reasoning steps. [README.md:49-49]()
*   **`disabled`**: Reasoning is bypassed to prioritize low latency and high throughput. [README.md:50-50]()

### Inference Frameworks
The following identifiers are used to categorize deployment paths in issue reports and documentation:

*   **SGLang**: Optimized serving framework with a specific MiniMax-M3 cookbook. [README.md:62-62](), [.github/ISSUE_TEMPLATE/04-deployment.yml:11-11]()
*   **vLLM**: High-throughput serving engine using specific M3 recipes. [README.md:64-64](), [.github/ISSUE_TEMPLATE/04-deployment.yml:12-12]()
*   **minimax_m3_vl**: The Hugging Face Transformers implementation identifier for M3. [README.md:66-66]()
*   **kt-kernel**: The KTransformers kernel used for local M3 acceleration. [README.md:68-68]()
*   **NVIDIA NIM**: A deployment path supported for enterprise inference. [.github/ISSUE_TEMPLATE/04-deployment.yml:14-14]()

### Recommended Hyperparameters
Standard values for optimal model performance:
*   `temperature`: 1.0 [README.md:74-74]()
*   `top_p`: 0.95 [README.md:74-74]()
*   `top_k`: 40 [README.md:74-74]()

**Sources:** [README.md:47-74](), [.github/ISSUE_TEMPLATE/04-deployment.yml:7-17]()

## GitHub Workflow & Project Labels

The repository uses specific labels and templates to triage feedback between the current stable version (M2.7) and the next-generation M3.

### Workflow Labels
| Label | Description | Associated Template |
| :--- | :--- | :--- |
| `m2.7-feedback` | Used for bugs, regressions, or performance gaps identified in the M2.7 model. | `01-bug-report.yml`, `03-benchmark-gap.yml`, `04-deployment.yml` |
| `m3-wishlist` | Used for feature requests or capabilities that should be prioritized for M3 development. | `02-capability-request.yml` |
| `bug` | Confirmed technical errors or regressions. | `01-bug-report.yml` |
| `enhancement` | Requests for new features or improved capabilities. | `02-capability-request.yml` |
| `evaluation` | Reports concerning model scores on specific datasets. | `03-benchmark-gap.yml` |

### System Feedback Mapping
This diagram maps the user-facing feedback categories to the internal GitHub issue entities.

**Title: Feedback Triage Mapping**
```mermaid
graph LR
    subgraph "User Feedback Space"
        B_REP["Bug Report"]
        C_REQ["Capability Request"]
        E_GAP["Evaluation Gap"]
        D_ISS["Deployment Issue"]
    end

    subgraph "GitHub Entity Space"
        T01["01-bug-report.yml"]
        T02["02-capability-request.yml"]
        T03["03-benchmark-gap.yml"]
        T04["04-deployment.yml"]
        L_FB["m2.7-feedback"]
        L_WL["m3-wishlist"]
    end

    B_REP --> T01
    C_REQ --> T02
    E_GAP --> T03
    D_ISS --> T04

    T01 --> L_FB
    T03 --> L_FB
    T04 --> L_FB
    T02 --> L_WL
```
**Sources:** [.github/ISSUE_TEMPLATE/01-bug-report.yml:1-4](), [.github/ISSUE_TEMPLATE/02-capability-request.yml:1-4](), [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:1-4](), [.github/ISSUE_TEMPLATE/04-deployment.yml:1-4]()

## Benchmarking & Capability Areas

The repository tracks performance across several high-horizon agentic and professional domains.

*   **SWE / VIBE / NL2Repo**: Software engineering benchmarks focusing on code generation and repository-level understanding. [.github/ISSUE_TEMPLATE/02-capability-request.yml:17-17]()
*   **GDPval / Word / Excel**: Professional workload benchmarks for evaluating document and data processing. [.github/ISSUE_TEMPLATE/02-capability-request.yml:18-18]()
*   **Agent Harness / Agent Teams**: Benchmarks for multi-step reasoning and multi-agent coordination. [.github/ISSUE_TEMPLATE/02-capability-request.yml:15-15]()
*   **Toolathon / SWE-Pro**: Specific evaluation sets mentioned for tracking performance gaps. [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:10-10]()

**Sources:** [README.md:25-25](), [.github/ISSUE_TEMPLATE/02-capability-request.yml:11-26](), [.github/ISSUE_TEMPLATE/03-benchmark-gap.yml:6-12]()