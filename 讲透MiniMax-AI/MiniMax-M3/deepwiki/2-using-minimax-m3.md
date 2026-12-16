<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M3 · page 2 Using MiniMax-M3 · fetched 2026-12-14 -->

# Using MiniMax-M3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



MiniMax-M3 is designed for versatile deployment, ranging from high-performance managed cloud environments to specialized local self-hosted setups. This page provides a high-level overview of the available access methods and the core parameters required to optimize the model's performance.

MiniMax-M3 is a native multimodal Mixture-of-Experts (MoE) model featuring ~428B total parameters and ~23B activated parameters [README.md:20-20](). It supports a 1M-token context window powered by MiniMax Sparse Attention (MSA) [README.md:24-24]().

### Access Method Overview

The following diagram illustrates the two primary pathways for interacting with MiniMax-M3: the managed **Cloud Path** via MiniMax platforms and the **Self-Hosted Path** using open-source inference frameworks.

**MiniMax-M3 Access Ecosystem**
```mermaid
graph TD
    subgraph "Cloud Path (Managed)"
        A["MiniMax Agent (agent.minimax.io)"] --> C["MiniMax-M3 Model"]
        B["MiniMax API (platform.minimax.io)"] --> C
    end

    subgraph "Self-Hosted Path (Local)"
        D["Hugging Face / ModelScope"] -- "hf download" --> E["Local Model Weights"]
        E --> F["Inference Frameworks"]
        F --> G["SGLang"]
        F --> H["vLLM"]
        F --> I["KTransformers"]
        F --> J["Transformers (minimax_m3_vl)"]
        F --> K["unsloth"]
    end

    C --- L["Natural Language Space"]
    G --- L
    H --- L
    I --- L
    J --- L
    K --- L
```
Sources: [README.md:7-15](), [README.md:44-45](), [README.md:54-70]()

---

## Hosted Access: API & Agent

For users seeking immediate access without infrastructure overhead, MiniMax provides hosted interfaces. These platforms support the model's advanced reasoning capabilities and native multimodality.

### Reasoning Modes
A key feature of the hosted MiniMax-M3 is the `thinking` parameter, which controls the model's internal reasoning process [README.md:47-47]():
*   **`enabled`**: Reasoning is always active for complex problem-solving [README.md:48-48]().
*   **`adaptive`**: The model autonomously decides when reasoning steps are necessary [README.md:49-49]().
*   **`disabled`**: Minimizes latency for straightforward tasks [README.md:50-50]().

For detailed implementation guides and platform-specific features, see **[Hosted Access: API & Agent](#2.1)**.

Sources: [README.md:44-50]()

---

## Local Deployment & Inference Frameworks

MiniMax-M3 supports local execution across several leading inference engines. This is the recommended path for developers requiring data sovereignty or custom integration into local pipelines.

### Deployment Workflow
The deployment process typically involves downloading weights from Hugging Face or ModelScope and configuring a supported backend [README.md:54-58]().

**Local Inference Architecture**
```mermaid
graph LR
    subgraph "Model Assets"
        Weights["MiniMaxAI/MiniMax-M3"]
    end

    subgraph "Inference Framework Space"
        SGL["SGLang"]
        VLM["vLLM"]
        KT["KTransformers (kt-kernel)"]
        HF["Transformers (minimax_m3_vl)"]
    end

    Weights --> SGL
    Weights --> VLM
    Weights --> KT
    Weights --> HF

    SGL --> Out["Output Tokens"]
    VLM --> Out
    KT --> Out
    HF --> Out
```
Sources: [README.md:57-57](), [README.md:62-70]()

### Recommended Hyperparameters
Regardless of the framework chosen, the following inference parameters are recommended for optimal output quality [README.md:74-74]():
*   **Temperature**: `1.0`
*   **Top_p**: `0.95`
*   **Top_k**: `40`

For step-by-step setup instructions and framework-specific recipes, see **[Local Deployment & Inference Frameworks](#2.2)**.

Sources: [README.md:60-74]()

---

