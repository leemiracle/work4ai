<!-- source: DeepWiki mcp.deepwiki.com · repo dramaclaw/dramaclaw · page 7 AI Agents and Verification · fetched 2026-11-12 -->

# AI Agents and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx
- frontend/src/__tests__/routes/beats-main-ui-contract.test.ts
- frontend/src/components/episode/beat-workbench/sketch-section.tsx
- frontend/src/routes/_app/projects.$project/episodes.$episode/beats.lazy.tsx
- src/novelvideo/agents/asset_compiler.py
- tests/test_asset_compiler_prop_planning.py

</details>



The AI Agent and Verification layer provides the cognitive and quality-assurance backbone of the DramaClaw production pipeline. This subsystem transitions from raw creative intent to structured assets by employing a multi-agent orchestration pattern powered by `PydanticAI`, followed by a rigorous multi-stage verification gate to ensure visual and narrative consistency.

## Overview

The system architecture separates the "Generative" phase (AI Agents) from the "Evaluative" phase (Verification). Agents are responsible for drafting scripts, planning episode structures, and identifying required assets like props and identities. The verification subsystem then subjects these outputs—specifically visual sketches and renders—to automated quality checks, including color consistency, continuity, and AI-driven object detection.

### Core Workflow
1.  **Agent Planning**: Agents analyze the story graph and manuscripts to produce structured plans (e.g., Prop Requirements).
2.  **Execution**: Tasks are dispatched to generate visual or textual assets.
3.  **Verification**: Outputs are passed through "Quality Gates" (e.g., `SketchVisualGate`) to ensure they meet project standards.
4.  **Convergence**: Results are logged in the **Convergence Log** to track the evolution of asset quality over time.

---

## AI Agents

The `novelvideo.agents` package implements specialized agents that handle specific domains of the production lifecycle. These agents utilize the **Model Gateway** to route requests to various LLMs while enforcing strict output schemas via Pydantic.

### Key Agents and Responsibilities
| Agent | File Reference | Responsibility |
| :--- | :--- | :--- |
| **Asset Compiler** | [src/novelvideo/agents/asset_compiler.py:1-28]() | Plans episode-specific props and scenes (derived/base) from scene blocks. |
| **Script Writer** | [src/novelvideo/agents/script_writer.py]() | Converts novel manuscripts into beat-by-beat screenplays. |
| **Episode Planner** | [src/novelvideo/agents/episode_planner.py]() | Breaks down the story graph into logical episode units. |
| **Identity Planner** | [src/novelvideo/agents/identity_planner.py]() | Establishes visual consistency for characters across episodes. |

For detailed documentation on agent implementations and prompt engineering, see **[AI Agents](#7.1)**.

---

## Verification and Quality Gates

Verification ensures that the stochastic nature of AI generation does not introduce "hallucinations" or inconsistencies (e.g., a character's clothing changing color between beats). This is managed via the `verification` subsystem, which acts as a synchronous or asynchronous gate before assets are promoted to the project library.

### Verification Pipeline
The following diagram illustrates how the `SketchSection` UI component interacts with the verification backend during the sketch promotion process.

**Sketch Promotion and Verification Flow**
```mermaid
graph TD
    subgraph "Frontend (React Space)"
        UI["SketchSection [frontend/src/components/episode/beat-workbench/sketch-section.tsx]"]
        Pool["usePoolSelect [frontend/src/lib/queries/sketches.ts]"]
    end

    subgraph "Backend (Verification Space)"
        Gate["SketchVisualGate [src/novelvideo/verification/visual_gate.py]"]
        ColorV["SketchColorVerifier [src/novelvideo/verification/color_verifier.py]"]
        DetV["IdentityDetection [src/novelvideo/verification/ai_detection.py]"]
        Log["ConvergenceLog [src/novelvideo/verification/convergence.py]"]
    end

    UI -- "Select Candidate" --> Pool
    Pool -- "Trigger Verification" --> Gate
    Gate -- "Verify Palette" --> ColorV
    Gate -- "Detect Characters" --> DetV
    ColorV -- "Log Result" --> Log
    DetV -- "Log Result" --> Log
    Log -- "Return Score" --> UI
```
*Sources: [frontend/src/components/episode/beat-workbench/sketch-section.tsx:100-132](), [src/novelvideo/agents/asset_compiler.py:70-95]()*

### Quality Gate Types
*   **Sketch Visual Gate**: Evaluates the composition and technical quality of generated sketches.
*   **Consistency Verifier**: Compares new generations against the "Identity Portrait" to ensure character likeness.
*   **AI Detection**: Uses specialized models to locate and verify `detected_identities` and `detected_props` within a frame [frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx:150-158]().

For details on scoring algorithms and the convergence log, see **[Verification and Quality Gates](#7.2)**.

---

## Technical Integration: Asset Planning

A primary touchpoint between Agents and Verification is the `AssetCompiler`. It extracts `PropRequirement` objects from text, which are later used by the `SketchSection` to highlight detected items in the UI.

**Asset Extraction Logic**
```python
# Example of Agent Output Validation
class BlockPropRequirements(BaseModel):
    requirements: list[PropRequirement] = Field(...)
    
    @model_validator(mode="after")
    def validate_props(self, info: ValidationInfo):
        # Ensures prop_name exists in the source text to prevent hallucinations
        # [src/novelvideo/agents/asset_compiler.py:76-95]
```

### Data Flow: Text to Entity
The system bridges the "Natural Language Space" of the novel to the "Code Entity Space" of the database.

| Source Text (NL) | Agent Entity (Code) | Database Table |
| :--- | :--- | :--- |
| "陆辰举着强光手电" | `PropRequirement(prop_name="强光手电")` | `novel_props` |
| "深夜的地下室" | `DerivedSceneRequirement(label="深夜")` | `novel_scenes` |

*Sources: [src/novelvideo/agents/asset_compiler.py:47-60](), [tests/test_asset_compiler_prop_planning.py:143-175]()*

---

## Related Components
- **[Production Pipeline](#3)**: The high-level workflow that invokes these agents.
- **[Model Gateway and Provider Routing](#2.2)**: The infrastructure agents use to communicate with LLMs.
- **[Task Backend and Async Execution](#5)**: How verification jobs are scheduled and monitored.

**Sources:**
- `frontend/src/components/episode/beat-workbench/sketch-section.tsx`
- `src/novelvideo/agents/asset_compiler.py`
- `tests/test_asset_compiler_prop_planning.py`
- `frontend/src/__tests__/components/episode/beat-workbench/sketch-section.test.tsx`

---

