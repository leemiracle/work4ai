<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/drama-skills · page 8 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/ci.yml
- .gitignore
- CHANGELOG.md
- README.md
- README_EN.md
- docs/comic-drama-workflow.md
- evaluations/README.md
- evaluations/content-quality-config.json
- evaluations/content-quality-judge-prompt.md
- evaluations/content_quality_gate.py
- examples/README.md
- skills/short-drama-assets/SKILL.md
- skills/short-drama-assets/scripts/asset_check.py
- skills/short-drama-image-prompts/SKILL.md
- skills/short-drama-image-prompts/scripts/image_prompt_check.py
- skills/short-drama-produce/SKILL.md
- skills/short-drama-produce/references/adapter-contract.md
- skills/short-drama-produce/scripts/production_tool.py
- skills/short-drama-produce/scripts/provider_adapters.py
- skills/short-drama-review/scripts/review_check.py
- skills/short-drama-storyboard/SKILL.md
- skills/short-drama-storyboard/references/comic-keyframe-lexicon.md
- skills/short-drama-video-prompts/SKILL.md
- skills/short-drama-video-prompts/references/review-and-fixtures.md
- skills/short-drama-video-prompts/scripts/motion_timing_check.py
- skills/short-drama-write/SKILL.md
- skills/short-drama-write/assets/voice-record-sheet.jsonl.md
- skills/short-drama/SKILL.md
- skills/short-drama/assets/dashboard/app.js
- skills/short-drama/assets/dashboard/index.html
- skills/short-drama/assets/dashboard/styles.css
- skills/short-drama/references/creator-documents.md
- skills/short-drama/references/knowhow-index.md
- skills/short-drama/references/runtime-preflight.md
- skills/short-drama/scripts/creator_markdown_check.py
- skills/short-drama/scripts/dashboard_server.py
- skills/short-drama/scripts/project_tool.py
- tests/test_confirmed_production.py
- tests/test_content_quality_gate.py
- tests/test_creator_first_golden.py
- tests/test_dashboard_server.py
- tests/test_provider_adapters.py
- tests/test_shipping_boundaries.py
- tests/test_simple_lifecycle.py
- tests/test_structural_validators.py
- tests/test_suite_anatomy.py

</details>



This glossary provides technical definitions and code pointers for terms, abbreviations, and concepts specific to the `drama-skills` codebase. It serves as a reference for onboarding engineers to understand the mapping between the domain language of short-drama production and the underlying implementation.

## 1. Core Concepts & Workflow Terms

### Creator-First
A philosophy and project structure introduced in `v0.6.0` that prioritizes five canonical Markdown files as the source of truth, replacing the previous JSON-heavy structured pipeline.
*   **Implementation**: Controlled by `project_tool.py` and visualized in the Dashboard.
*   **Sources**: [CHANGELOG.md:189-194](), [README.md:15-18]()

### The Five Creator Documents
The canonical Markdown files that represent the complete state of an episode.
1.  **剧本.md** (`Screenplay`): Performable dialogue and scenes.
2.  **视觉设定.md** (`Visual Assets`): Characters, locations, and props.
3.  **分镜.md** (`Storyboard`): Shot definitions and frozen keyframes.
4.  **图片提示词.md** (`Image Prompts`): Stable prompt entries for assets.
5.  **视频提示词.md** (`Video Prompts`): Motion specs and music intentions.
*   **Sources**: [skills/short-drama/scripts/project_tool.py:43-49](), [tests/test_creator_first_golden.py:19-25]()

### Continuity Lock (跨镜一致性锁)
A structural invariant used to freeze specific visual facts (colors, materials) across different shots and prompts.
*   **Prefix**: `LOCK-`
*   **Implementation**: Verified by `creator_markdown_check.py`.
*   **Sources**: [CHANGELOG.md:67-74](), [skills/short-drama-storyboard/SKILL.md:43-43]()

### Stage Contract
A set of rules defining the boundaries, inputs, and outputs of each creative stage.
*   **Sources**: [skills/short-drama-write/SKILL.md:57-57](), [skills/short-drama-assets/SKILL.md:58-58]() (Note: file references within the skill directories).

---

## 2. ID Prefixes & Reference System

The system uses a strict ID prefixing convention to ensure traceability across the five documents.

| Prefix | Entity Type | Defined In | Referenced By |
| :--- | :--- | :--- | :--- |
| `EP-` | Episode | `short-drama.json` | All files |
| `SC-` | Scene | `剧本.md` | `分镜.md` |
| `CHAR-` | Character | `视觉设定.md` | `图片提示词.md`, `分镜.md` |
| `LOC-` | Location | `视觉设定.md` | `图片提示词.md`, `分镜.md` |
| `PROP-` | Prop | `视觉设定.md` | `图片提示词.md`, `分镜.md` |
| `IMG-` | Image Prompt Entry | `图片提示词.md` | `分镜.md`, `production_tool.py` |
| `SHOT-` | Storyboard Shot | `分镜.md` | `视频提示词.md` |
| `MOTION-` | Video Prompt Entry | `视频提示词.md` | `production_tool.py` |
| `REF-` | Input Reference Image | User Input / Production | `分镜.md`, `视频提示词.md` |

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between the creative terminology used by producers and the specific code entities that manage them.

**Diagram: Creative Space to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Creative Space (Markdown)"
        A["剧本 (Screenplay)"] -- "SC-ID" --> B["分镜 (Storyboard)"]
        C["视觉设定 (Assets)"] -- "CHAR/LOC/PROP-ID" --> D["图片提示词 (Image Prompts)"]
        B -- "SHOT-ID" --> E["视频提示词 (Video Prompts)"]
    end

    subgraph "Code Entity Space (Python/JS)"
        F["project_tool.py"] -- "manages" --> G["short-drama.json"]
        H["screenplay_index.py"] -- "indexes" --> A
        I["creator_markdown_check.py"] -- "validates links" --> A
        I -- "validates links" --> B
        I -- "validates links" --> C
        I -- "validates links" --> D
        I -- "validates links" --> E
        J["production_tool.py"] -- "consumes" --> D
        J -- "consumes" --> E
        K["app.js (Dashboard)"] -- "renders" --> G
    end

    A -.-> H
    D -.-> J
    E -.-> J
```
**Sources**: [skills/short-drama/scripts/project_tool.py:37-49](), [skills/short-drama-write/scripts/screenplay_index.py:1-5](), [skills/short-drama-produce/scripts/production_tool.py:15-20]()

---

## 3. Production & Media Logic

### Adapter Contract
A standardized interface for external media generation providers. It prevents the core logic from being coupled to specific APIs like OpenAI or MiniMax.
*   **Implementation**: `provider_adapters.py`
*   **Sources**: [skills/short-drama-produce/scripts/provider_adapters.py:1-10](), [skills/short-drama-produce/SKILL.md:89-92]()

### Production Gate (The 4-Step Process)
To prevent unintended API costs, every production task must pass through:
1.  **Prepare**: Generate a job JSON and preview.
2.  **Confirm**: User provides a `CONFIRM <ID> <code>` token.
3.  **Run**: Execute the adapter.
4.  **Audit**: Verify local files against the job record.
*   **Sources**: [skills/short-drama-produce/SKILL.md:32-40](), [skills/short-drama-produce/scripts/production_tool.py:1-10]()

### Frozen Keyframe (冻结关键帧)
A static image prompt representing the *start* of a video shot, used to ensure visual continuity before motion begins.
*   **Sources**: [skills/short-drama-storyboard/SKILL.md:10-10](), [skills/short-drama-storyboard/SKILL.md:32-32]()

---

## 4. Technical Infrastructure

### Project Layout
The standard directory structure enforced by `project_tool.py`.
*   **Inputs** (`输入/`): Immutable source materials.
*   **Episodes** (`剧集/`): Per-episode creative work.
*   **Bible** (`设定集/`): Project-wide visual and story rules.
*   **Sources**: [skills/short-drama/scripts/project_tool.py:71-79]()

### Dashboard Architecture
The local web interface for creators, built as a single-page application (SPA).

**Diagram: Dashboard Data Flow**
```mermaid
sequenceDiagram
    participant C as Creator (Browser)
    participant F as app.js (Frontend)
    participant B as dashboard_server.py (Backend)
    participant P as project_tool.py (Contract)
    participant FS as Filesystem (.md / .json)

    C->>F: Select Project
    F->>B: GET /api/projects
    B->>P: discover()
    P->>FS: Read short-drama.json
    B-->>F: Project List
    F->>B: GET /api/file?path=剧本.md
    B->>FS: Read File (with SHA-256 check)
    B-->>F: File Content + Version
    C->>F: Edit & Save
    F->>B: POST /api/file (Content + Old SHA)
    B->>FS: Atomic Write (if SHA matches)
```
**Sources**: [skills/short-drama/scripts/dashboard_server.py:1-28](), [tests/test_dashboard_server.py:79-90](), [skills/short-drama/scripts/project_tool.py:134-143]()

### Reference Implementation (ResolvedRef)
A common code block duplicated across validation scripts (e.g., `image_prompt_check.py`, `motion_timing_check.py`) to resolve upstream artifact references without creating a shared library dependency.
*   **Sources**: [skills/short-drama-image-prompts/scripts/image_prompt_check.py:18-38]()

---

## 5. Domain Jargon

| Term | Meaning | Code Pointer |
| :--- | :--- | :--- |
| **Face-slapping (打脸)** | A common short-drama trope involving a status reversal. | [README.md:80-80]() |
| **Look Development (Lookdev)** | The process of defining the visual style and "look" of the project. | [skills/short-drama-image-prompts/SKILL.md:58-58]() |
| **Production Sheet** | A combined prompt for multiple assets (e.g., character + props). | [skills/short-drama-image-prompts/SKILL.md:57-57]() |
| **V-O / O-S / SFX** | Script tags for Voice-Over, Off-Screen, and Sound Effects. | [skills/short-drama-write/SKILL.md:15-16]() |
| **Modality** | The type of media being generated (image, video, tts, music). | [skills/short-drama-produce/SKILL.md:86-87]() |

**Sources**:
- [CHANGELOG.md:1-120]()
- [README.md:1-187]()
- [skills/short-drama-write/SKILL.md:1-90]()
- [skills/short-drama-assets/SKILL.md:1-70]()
- [skills/short-drama-storyboard/SKILL.md:1-83]()
- [skills/short-drama-image-prompts/SKILL.md:1-70]()
- [skills/short-drama-video-prompts/SKILL.md:1-79]()
- [skills/short-drama-produce/SKILL.md:1-141]()
- [skills/short-drama/scripts/project_tool.py:1-224]()
- [skills/short-drama-image-prompts/scripts/image_prompt_check.py:1-200]()
- [tests/test_creator_first_golden.py:1-212]()
- [tests/test_dashboard_server.py:1-184]()