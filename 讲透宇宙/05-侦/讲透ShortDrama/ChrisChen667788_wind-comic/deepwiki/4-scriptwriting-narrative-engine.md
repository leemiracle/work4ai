<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 4 Scriptwriting & Narrative Engine · fetched 2026-11-12 -->

# Scriptwriting & Narrative Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/projects/[id]/timeline/route.ts](app/api/projects/[id]/timeline/route.ts)
- components/nodes/storyboard-node.tsx
- components/project/cinema-timeline.tsx
- components/project/continuity-console.tsx
- components/project/emotion-rhythm-chart.tsx
- components/project/pacing-chart.tsx
- components/project/shot-workshop-tab.tsx
- lib/hook-audit.ts
- lib/language-detect.ts
- lib/mckee-skill.ts
- lib/narration-timeline.ts
- lib/pacing-audit.ts
- lib/shot-enums.ts
- lib/subtitle-burn.ts
- lib/timeline-tracks.ts
- lib/video-export.ts
- lib/writer-enhance.ts
- services/kling.service.ts
- services/lipsync-providers.ts
- services/minimax.service.ts
- tests/v12-13-0-action-pacing.test.ts
- tests/v12-134-language-select.test.ts
- tests/v12-142-shot-enums.test.ts
- tests/v12-179-180-lang-quality.test.ts
- tests/v12-212-lipsync-subtitle.test.ts
- tests/v12-215-realtest-findings.test.ts
- tests/v12-225-agent-contracts.test.ts
- tests/v12-6-0-beat-sheet.test.ts
- tests/v3-1-timeline-tracks.test.ts
- tests/v3-5-subtitle-burn.test.ts
- tests/v3-5-video-export.test.ts
- tests/v6-2-4-narration-timeline.test.ts
- types/agents.ts

</details>



The Scriptwriting & Narrative Engine is the creative core of Wind Comic, responsible for transforming a high-level premise or existing script into a structured, cinematically viable screenplay. It leverages the **McKee methodology** to ensure dramatic tension and utilizes a multi-pass **Writer Agent** to generate detailed shot-by-shot instructions, including the high-precision **MicroBeat** system for video generation.

## Narrative Methodology

The engine is built on the storytelling principles of Robert McKee (Expectation Gap, Subtext) and Richard Walter [lib/mckee-skill.ts:1-9](). It focuses on three core pillars:
1.  **Expectation Gap**: The engine ensures that every scene contains a gap between a character's intent and the actual result, driving the narrative forward [lib/mckee-skill.ts:61-62]().
2.  **Character Paradox**: Characters are defined by internal contradictions (e.g., "a pacifist forced into war") rather than flat archetypes [lib/mckee-skill.ts:64-65]().
3.  **Sensory Writing**: Prompts are engineered to include "Five-Senses" descriptions (lighting, atmosphere, soundscape, smell) to provide rich context for downstream visual agents [lib/mckee-skill.ts:103-113]().

### Natural Language to Code Entity Space

The following diagram illustrates how narrative concepts are mapped to specific code structures and data models used by the agents.

**Diagram: Narrative-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Premise["Premise / Idea"]
        Conflict["Dramatic Conflict"]
        Visuals["Sensory Description"]
        Dialogue["Subtextual Dialogue"]
    end

    subgraph "Code Entity Space"
        DP["DirectorPlan (types/agents.ts)"]
        SS["ScriptShot (types/agents.ts)"]
        MB["MicroBeat (types/agents.ts)"]
        LD["LanguageDirective (lib/language-detect.ts)"]
    end

    Premise -->|Orchestrated by| DP
    Conflict -->|Assigned as| BeatFunction["BeatFunction (hook, reverse, cliffhanger)"]
    BeatFunction --> SS
    Visuals -->|Structured into| MB
    Dialogue -->|Processed by| LD
    MB -->|Part of| SS
```
Sources: [types/agents.ts:87-164](), [lib/language-detect.ts:97-111](), [lib/mckee-skill.ts:68-124]()

---

## The Writer Agent

The **Writer Agent** (`AgentRole.WRITER`) is responsible for the transition from story structure to technical 분경 (storyboard) data [types/agents.ts:4](). It operates in a multi-pass generation mode to ensure cinematic quality.

### MicroBeat Sequences
To solve the "static character" problem in AI video generation, the engine uses **MicroBeats**. Instead of a single static description, a `ScriptShot` is broken down into 2-4 segments with explicit timestamps (e.g., "0-2s: character looks up", "2-5s: character smiles") [types/agents.ts:85-116]().

| Field | Purpose | Example |
| :--- | :--- | :--- |
| `ts` | Display timestamp | "0-2s" |
| `action` | Verb-heavy movement chain | "Lunges forward, sword gleaming" |
| `camera` | Cinematic lens/movement | "CU, low-angle, push-in" |
| `speedRamp` | Pacing control | "0.2x slow-mo on impact" |

For details on the generation logic and cinematic laws, see **[McKee Methodology & Writer Agent](#4.1)**.

Sources: [types/agents.ts:90-116](), [types/agents.ts:148-149]()

---

## Pacing & Narrative Audit

The system includes an automated "Critic" layer that analyzes the generated script for dramatic effectiveness before any assets are rendered.

### Pacing Audit System
The `pacing-audit.ts` module calculates a **Conflict Score** and **Reversal Density** [4.2]. It checks for "flat" sections where no narrative movement occurs. This data is visualized in the **Cinema Timeline** via the `PacingChart` and `EmotionRhythmChart` [components/project/pacing-chart.tsx]().

### Hook & Cliffhanger Audit
The `hook-audit.ts` evaluates the opening shot against strategies like `mystery`, `flashforward`, or `action` [lib/mckee-skill.ts:75](). It also ensures every episode ends with a `cliffhanger` beat function to maximize viewer retention [types/agents.ts:88]().

**Diagram: Script Validation Flow**
```mermaid
sequenceDiagram
    participant W as Writer Agent
    participant A as Audit Engine (lib/pacing-audit.ts)
    participant D as Director Console
    
    W->>A: Submit ScriptShot[]
    A->>A: calculateEmotionTemperature()
    A->>A: detectHookStrategy()
    A->>A: checkDialogueCoverage()
    A-->>D: Return Scores (Conflict, Pacing, Rhythm)
    D->>D: Render PacingChart (components/project/pacing-chart.tsx)
```
Sources: [lib/mckee-skill.ts:17-18](), [types/agents.ts:130-151](), [app/api/projects/[id]/timeline/route.ts:87-90]()

For details on analytical tools and thresholds, see **[Pacing Audit & Narrative Analysis](#4.2)**.

---

## Multilingual Support

The engine supports 9+ languages through a "Honest Downgrade" policy [lib/language-detect.ts:10-31](). 

*   **Language Directives**: Injected into LLM prompts to lock dialogue and narration to the target language while keeping `visualPrompt` in English for better compatibility with video models like Kling or Minimax [lib/language-detect.ts:97-111]().
*   **Lip-Sync Constraints**: Since most lip-sync models (Kling, Sync.so) are optimized for `zh` and `en`, the system automatically downgrades other languages to "none" or "approximate" to avoid uncanny valley effects [lib/language-detect.ts:75-78](), [services/lipsync-providers.ts:64-66]().

Sources: [lib/language-detect.ts:21-31](), [tests/v12-179-180-lang-quality.test.ts:9-16]()

---

## Child Pages

*   **[McKee Methodology & Writer Agent](#4.1)**: Deep dive into the storytelling framework, the Seventh Law cinematic lock, and the two-pass Writer agent implementation.
*   **[Pacing Audit & Narrative Analysis](#4.2)**: Technical details on the scoring algorithms, the Cinema Timeline's analytical charts, and the Hook/Cliffhanger validation logic.

---

