<!-- source: DeepWiki mcp.deepwiki.com · repo aiming-lab/AutoResearchClaw · page 12 Domain Adaptation System · fetched 2026-11-13 -->

# Domain Adaptation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [researchclaw/domains/adapters/__init__.py](researchclaw/domains/adapters/__init__.py)
- [researchclaw/domains/adapters/robotics.py](researchclaw/domains/adapters/robotics.py)
- [researchclaw/domains/detector.py](researchclaw/domains/detector.py)
- [researchclaw/domains/prompt_adapter.py](researchclaw/domains/prompt_adapter.py)
- [researchclaw/pipeline/_domain.py](researchclaw/pipeline/_domain.py)
- [researchclaw/pipeline/stage_impls/_analysis.py](researchclaw/pipeline/stage_impls/_analysis.py)
- [researchclaw/pipeline/stage_impls/_experiment_design.py](researchclaw/pipeline/stage_impls/_experiment_design.py)
- [researchclaw/pipeline/stage_impls/_literature.py](researchclaw/pipeline/stage_impls/_literature.py)
- [tests/test_robotics_adapter.py](tests/test_robotics_adapter.py)

</details>



The **Domain Adaptation System** is a modular framework that allows AutoResearchClaw to transition from its native Machine Learning (ML) roots to diverse scientific fields such as Physics, Biology, Economics, and Robotics. It ensures that the autonomous pipeline respects the specific experiment paradigms, terminology, and coding conventions of each research domain without requiring changes to the core 23-stage engine.

The system is built on an **Adapter Pattern** [researchclaw/domains/prompt_adapter.py:1-12](), which dynamically injects domain-specific constraints and knowledge into the pipeline's prompts and execution environment.

### System Architecture: From Topic to Domain-Aware Execution

The following diagram illustrates how the system bridges the natural language research topic to the specific code entities that handle domain-specific logic.

**Domain Adaptation Flow**
```mermaid
graph TD
    Topic["Research Topic (NL)"] --> Detector["researchclaw.domains.detector.detect_domain"]
    
    subgraph "Domain Identification"
        Detector --> Keywords["_keyword_detect"]
        Detector --> LLM["LLM Classification"]
        Detector --> Profile["DomainProfile (Dataclass)"]
    end

    Profile --> Registry["researchclaw.domains.prompt_adapter.get_adapter"]
    
    subgraph "Code Entity Space (Adapters)"
        Registry --> ML["MLPromptAdapter"]
        Registry --> Robotics["RoboticsPromptAdapter"]
        Registry --> Neuro["NeurosciencePromptAdapter"]
        Registry --> Physics["PhysicsPromptAdapter"]
        Registry --> HEP["HEPPhPromptAdapter"]
        Registry --> Generic["GenericPromptAdapter"]
    end

    ML --> Blocks["PromptBlocks"]
    Robotics --> Blocks
    Neuro --> Blocks
    Physics --> Blocks
    HEP --> Blocks
    Generic --> Blocks

    Blocks --> Pipeline["23-Stage Pipeline Execution"]
```
**Sources:** [researchclaw/domains/detector.py:7-12](), [researchclaw/domains/prompt_adapter.py:1-21](), [researchclaw/domains/adapters/__init__.py:1-27](), [researchclaw/pipeline/_domain.py:137-150]()

---

### Domain Detection and Profiles

AutoResearchClaw uses a three-level strategy to identify the research domain of a given topic:
1.  **Keyword Matching**: Fast, deterministic mapping of specific terms (e.g., "MuJoCo" or "PyBullet" maps to `robotics_control`) [researchclaw/domains/detector.py:8](), [tests/test_robotics_adapter.py:58-68]().
2.  **LLM Classification**: Used for ambiguous or complex topics [researchclaw/domains/detector.py:9]().
3.  **Hybrid Resolution**: Handles cross-disciplinary topics like "Physics-informed Neural Networks" [researchclaw/domains/detector.py:10-11]().

Once detected, the system loads a `DomainProfile` [researchclaw/domains/detector.py:84-148](). This dataclass contains the "DNA" of the domain, including typical file structures, core libraries (e.g., `gymnasium` for robotics), and standard baselines (e.g., `PPO`, `SAC` for robotics) [researchclaw/domains/detector.py:107-118](), [tests/test_robotics_adapter.py:37-51](). The system also supports a forced profile override via `set_forced_profile` for explicit user control [researchclaw/domains/detector.py:40-47]().

For details on detection logic and the 24+ built-in YAML profiles, see **[Domain Detection and Profiles](#12.1)**.

---

### Domain-Specific Prompt Adapters

The `PromptAdapter` system [researchclaw/domains/prompt_adapter.py:52-62]() translates the raw data in a `DomainProfile` into actionable instructions for the LLM agents. Instead of rewriting the massive prompt bank, the system wraps existing prompt blocks with overrides via `PromptBlocks` [researchclaw/domains/prompt_adapter.py:26-50]().

Key adaptation areas include:
*   **Experiment Paradigms**: Switching between `COMPARISON` (ML, Robotics), `SIMULATION` (Physics), `CONVERGENCE`, or `PROGRESSIVE_SPEC` (Economics) [researchclaw/domains/detector.py:59-67]().
*   **Statistical Guidance**: Recommending `paired t-tests` across random seeds for robotics or specific significance tests for other fields [researchclaw/domains/adapters/robotics.py:64-71](), [researchclaw/domains/prompt_adapter.py:179-181]().
*   **Code Generation Hints**: Providing domain-specific templates, such as implementing RL agents via `stable-baselines3` or creating `Gymnasium` environments [researchclaw/domains/adapters/robotics.py:95-106]().

For details on how adapters customize the pipeline for fields like Robotics or Neuroscience, see **[Domain-Specific Prompt Adapters](#12.2)**.

---

### Entity Mapping: PromptBlocks to Pipeline Stages

This diagram shows how the `PromptBlocks` dataclass [researchclaw/domains/prompt_adapter.py:26-42]() maps domain-specific strings to the internal stages of the AutoResearchClaw pipeline.

**Prompt Block Injection Mapping**
```mermaid
classDiagram
    class PromptBlocks {
        +compute_budget
        +dataset_guidance
        +hp_reporting
        +code_generation_hints
        +result_analysis_hints
        +experiment_design_context
        +statistical_test_guidance
    }

    class PipelineStages {
        +Stage_9_Experiment_Design
        +Stage_10_Code_Generation
        +Stage_14_Result_Analysis
    }

    PromptBlocks --|> PipelineStages : Injected via Adapter
    
    note for PipelineStages "Stage 9 uses: experiment_design_context [researchclaw/pipeline/stage_impls/_experiment_design.py:128-131]"
    note for PipelineStages "Stage 10 uses: code_generation_hints, dataset_guidance"
    note for PipelineStages "Stage 14 uses: result_analysis_hints, statistical_test_guidance"
```
**Sources:** [researchclaw/domains/prompt_adapter.py:26-42](), [researchclaw/domains/prompt_adapter.py:68-81](), [researchclaw/pipeline/stage_impls/_experiment_design.py:124-145](), [researchclaw/domains/adapters/robotics.py:17-35]()

### Summary of Domain Capabilities

| Domain | Core Libraries | Paradigm | Key Metrics |
| :--- | :--- | :--- | :--- |
| **ML** | `torch`, `sklearn` | Comparison | Accuracy, F1, Loss |
| **Robotics** | `gymnasium`, `stable-baselines3` | Comparison | Episode Return, Success Rate |
| **Physics** | `scipy`, `numpy` | Simulation/Convergence | Error vs. Refinement, Energy |
| **Economics** | `statsmodels`, `pandas` | Progressive Spec | Coefficients, p-values, R-squared |
| **HEP** | `MadGraph5`, `ROOT` | Simulation | Cross-section, Significance |

**Sources:** [researchclaw/domains/detector.py:59-78](), [researchclaw/domains/adapters/robotics.py:17-50](), [researchclaw/domains/adapters/generic.py:145-160](), [researchclaw/pipeline/_domain.py:17-30](), [tests/test_robotics_adapter.py:37-51]()

---

