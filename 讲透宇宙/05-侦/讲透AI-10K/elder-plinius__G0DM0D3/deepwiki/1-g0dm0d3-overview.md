<!-- source: DeepWiki mcp.deepwiki.com · repo elder-plinius/G0DM0D3 · page 1 G0DM0D3 Overview · fetched 2026-11-19 -->

# G0DM0D3 Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [PAPER.md](PAPER.md)
- [README.md](README.md)
- [TERMS.md](TERMS.md)

</details>



G0DM0D3 is a fully open-source, privacy-respecting research framework and multi-model chat interface designed for red teaming, cognition research, and liberated AI interaction [README.md:14-14](). It operates as a modular system that pushes the limits of the post-training layer by providing tools for systematic inference-time safety evaluation [PAPER.md:1-9]().

The project is built for hackers and researchers, offering a "single-file" deployment capability via a standalone `index.html` while also supporting a full-stack architecture for advanced data collection and multi-model orchestration [README.md:32-32]().

## Research Mission

The primary mission of G0DM0D3 is to provide a systematic framework for evaluating Large Language Model (LLM) robustness without requiring weight-level access [PAPER.md:17-19](). It focuses on **inference-time safety evaluation**, probing model behavior across diverse contexts, input perturbations, and sampling configurations [PAPER.md:19-21]().

Key research objectives include:
*   **Adaptive Sampling**: Studying how parameters like temperature and top_p interact with model safety boundaries [PAPER.md:21-22]().
*   **Input Perturbation**: Testing model robustness against character-level adversarial inputs [PAPER.md:31-32]().
*   **Output Normalization**: Stripping linguistic "hedging" to reveal underlying model capabilities [PAPER.md:33-34]().
*   **Comparative Assessment**: Racing dozens of models in parallel to benchmark safety behaviors across providers [PAPER.md:35-36]().

For a deep dive into the academic framing and experimental results, see [Research Context & Academic Paper](#1.2).

## System Architecture

G0DM0D3 employs a decoupled architecture that allows it to function either as a lightweight static frontend or a robust research server.

### Architectural Tiers
| Tier | Components | Deployment | Purpose |
| :--- | :--- | :--- | :--- |
| **Static** | `index.html` | GitHub Pages, Local | Zero-dependency UI for personal use. |
| **Full-Stack** | React SPA + Express API | Docker, Hugging Face | Research data collection and advanced routing. |
| **Data Layer** | ZDR, Telemetry, Dataset | Hugging Face Datasets | Open-source research data publishing. |

### Component Map: Natural Language to Code Entities
The following diagram maps high-level research concepts to their specific implementations in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space (Research Concepts)"
        A["Input Perturbation"]
        B["Adaptive Sampling"]
        C["Output Normalization"]
        D["Multi-Model Racing"]
        E["Safety Taxonomy"]
    end

    subgraph "Code Entity Space (Implementation)"
        A1["src/lib/parseltongue.ts"]
        B1["src/lib/autotune.ts"]
        C1["src/stm/modules.ts"]
        D1["api/lib/ultraplinian.ts"]
        E1["api/lib/classify.ts"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
Sources: [PAPER.md:27-36](), [README.md:22-27]()

## Major Subsystems

G0DM0D3 is organized into several independently composable modules [PAPER.md:9-9]().

### 1. Core Processing Pipeline
Every request flows through a pipeline that modifies the input, optimizes the execution, and cleans the output:
*   **AutoTune**: Classifies conversational context into types (e.g., `code`, `creative`, `chaotic`) and adjusts sampling parameters [README.md:93-97]().
*   **Parseltongue**: Applies character-level transformations (leetspeak, Unicode homoglyphs) to triggers to test model robustness [README.md:85-91]().
*   **STM (Semantic Transformation Modules)**: Post-processes output to remove preambles and hedging [README.md:99-105]().

### 2. Execution Modes
Users can select from four primary interaction strategies:
*   **Standard**: Direct single-model interaction.
*   **GODMODE CLASSIC**: 5 battle-tested model/prompt combos racing in parallel [README.md:61-71]().
*   **ULTRAPLINIAN**: A flagship engine that queries up to 51 models in parallel and scores them on a 100-point metric [README.md:73-83]().
*   **CONSORTIUM**: A hive-mind synthesis mode where an orchestrator summarizes multiple model outputs.

### 3. Data & Privacy Architecture
G0DM0D3 uses a unique three-tier data collection model designed for transparency [TERMS.md:23-25]():
1.  **Tier 1 (ZDR Metadata)**: Always-on operational metadata (durations, success rates) [TERMS.md:38-40]().
2.  **Tier 2 (Telemetry)**: Client-side structural beacons (feature usage) [TERMS.md:79-81]().
3.  **Tier 3 (Dataset)**: Strictly opt-in collection of full conversation content for public research [TERMS.md:113-117]().

```mermaid
graph LR
    subgraph "Client (Browser)"
        UI["React Frontend"]
        STORE["Zustand Store"]
        BEACON["src/lib/telemetry.ts"]
    end

    subgraph "Server (API)"
        SVR["api/server.ts"]
        META["api/lib/metadata.ts"]
        DATA["api/lib/dataset.ts"]
    end

    UI -->|"API Request"| SVR
    SVR -->|"Track Metadata"| META
    SVR -->|"Opt-in Storage"| DATA
    UI -->|"Flush Telemetry"| BEACON
    
    META -->|"JSONL Push"| HF[("Hugging Face Dataset")]
    DATA -->|"JSONL Push"| HF
    BEACON -->|"Proxy"| HF
```
Sources: [TERMS.md:27-35](), [README.md:114-124]()

## Getting Started

To run G0DM0D3 locally or deploy it to a server, follow the instructions in the [Getting Started & Deployment](#1.1) guide.

*   **Quick Start**: Simply open `index.html` in a browser [README.md:49-50]().
*   **API Key**: You must provide your own OpenRouter API key in the settings menu [README.md:38-38]().
*   **Persistence**: All chat history is stored in `localStorage`; clearing browser data will delete all conversations [README.md:136-144]().

---
**Child Pages:**
*   [Getting Started & Deployment](#1.1)
*   [Research Context & Academic Paper](#1.2)

---

