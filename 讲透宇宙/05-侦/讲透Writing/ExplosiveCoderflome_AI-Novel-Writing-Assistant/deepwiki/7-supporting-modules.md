<!-- source: DeepWiki mcp.deepwiki.com · repo ExplosiveCoderflome/AI-Novel-Writing-Assistant · page 7 Supporting Modules · fetched 2026-11-12 -->

# Supporting Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- client/src/api/styleEngine.ts
- client/src/pages/antiAiRules/AntiAiRulesPage.tsx
- client/src/pages/bookAnalysis/BookAnalysisPage.tsx
- client/src/pages/bookAnalysis/bookAnalysis.types.ts
- client/src/pages/bookAnalysis/bookAnalysis.utils.ts
- client/src/pages/bookAnalysis/components/BookAnalysisDetailPanel.tsx
- client/src/pages/bookAnalysis/components/BookAnalysisSectionCard.tsx
- client/src/pages/bookAnalysis/components/BookAnalysisSidebar.tsx
- client/src/pages/bookAnalysis/hooks/bookAnalysisWorkspace.types.ts
- client/src/pages/bookAnalysis/hooks/useBookAnalysisWorkspace.ts
- client/src/pages/writingFormula/WritingFormulaPage.tsx
- client/src/pages/writingFormula/components/WritingFormulaEditorPanel.tsx
- client/src/pages/writingFormula/components/WritingFormulaSidebar.tsx
- client/src/pages/writingFormula/writingFormula.utils.ts
- server/src/prompting/prompts/style/style.promptSchemas.ts
- server/src/prompting/prompts/style/style.prompts.ts
- server/src/routes/styleEngine.ts
- server/src/routes/styleEngineExtraction.ts
- server/src/services/styleEngine/AntiAiRuleService.ts
- server/src/services/styleEngine/StyleProfileService.ts
- server/src/services/styleEngine/helpers.ts
- server/tests/style-engine.test.js
- shared/types/styleEngine.ts

</details>



Supporting modules provide the creative foundation and structural constraints necessary for the AI Director and Pipeline to generate high-quality, consistent narrative content. These auxiliary systems manage long-term assets like world rules, character traits, and stylistic preferences that persist across multiple volumes and chapters.

## System Relationship Overview

The following diagram illustrates how supporting modules interface with the core novel generation flow and the data layer.

**Supporting Module Integration Map**
```mermaid
graph TD
    subgraph "Creative Foundation (Code Entity Space)"
        WM["WorldService / NovelWorldSliceService"]
        CS["CharacterPreparationService / CharacterLibrary"]
        SE["StyleProfileService / StyleBindingService"]
        GM["GenreService / StoryModeService"]
    end

    subgraph "Core Generation Pipeline"
        DP["NovelDirectorService"]
        CR["ChapterRuntimeCoordinator"]
    end

    subgraph "Data Persistence (Prisma)"
        DB[("prisma.styleProfile / prisma.antiAiRule")]
    end

    WM -->|Context Injection| DP
    CS -->|Cast Constraints| CR
    SE -->|StyleContract / AntiAi| CR
    GM -->|Structural Logic| DP
    
    WM & CS & SE & GM <--> DB
```
**Sources:** [server/src/routes/styleEngine.ts:7-14](), [server/tests/style-engine.test.js:5-15](), [shared/types/styleEngine.ts:99-107]()

---

## 7.1 World Building
The World Building module manages the physical and metaphysical rules of the story universe. It utilizes `WorldService` to define axioms and layered generation (e.g., geography, magic systems, history). The `NovelWorldSliceService` handles "slices" of the world relevant to specific novels, ensuring consistency while allowing for local overrides.

*   **Key Components:** `WorldService`, `NovelWorldSliceService`, `WorldWorkspace` (UI).
*   **For details, see [World Building](#7.1).**

---

## 7.2 Character System
The Character System acts as a central repository for all story participants. It goes beyond simple metadata by using `CharacterPreparationService` to enforce quality gates (like preventing abstract names) and `CharacterDynamicsService` to track evolving relationships (`RelationState`) and timelines.

*   **Key Components:** `CharacterLibrary`, `CharacterPreparationService`, `NovelCharacterPanel`.
*   **For details, see [Character System](#7.2).**

---

## 7.3 Style Engine & Writing Formula
This module governs the "voice" of the AI. It allows users to extract styles from existing text via `StyleDetectionService` [server/src/routes/styleEngine.ts:21]() and apply them through `StyleProfile` objects. The `StyleBindingService` [server/tests/style-engine.test.js:9]() manages how these profiles are associated with novels or specific tasks. The `StyleCompiler` [server/tests/style-engine.test.js:5]() assembles these rules into a `StyleContract` used by the LLM prompts [shared/types/styleEngine.ts:99-107]().

*   **Key Components:** `StyleProfileService`, `StyleRewriteService`, `AntiAiRuleService`, `WritingFormulaPage` [client/src/pages/writingFormula/WritingFormulaPage.tsx:50]().
*   **For details, see [Style Engine & Writing Formula](#7.3).**

**Sources:** [server/src/routes/styleEngine.ts:16-23](), [shared/types/styleEngine.ts:249-260](), [server/src/prompting/prompts/style/style.prompts.ts:92-100]()

---

## 7.4 Book Analysis
The Book Analysis module uses a CQRS pattern to deconstruct existing works into actionable insights. It breaks down documents into eight key sections (e.g., `plot_structure`, `character_system`, `style_technique`) and can publish these findings to Novel Knowledge or use them to generate new `StyleProfile` assets [client/src/api/styleEngine.ts:143-152]().

*   **Key Components:** `BookAnalysisService`, `BookAnalysisPage` [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:6](), `BookAnalysisDetailPanel` [client/src/pages/bookAnalysis/components/BookAnalysisDetailPanel.tsx:61]().
*   **For details, see [Book Analysis](#7.4).**

**Sources:** [client/src/pages/bookAnalysis/hooks/useBookAnalysisWorkspace.ts:39-63](), [shared/types/bookAnalysis.ts:1-20]() (implied by imports in [client/src/pages/bookAnalysis/hooks/bookAnalysisWorkspace.types.ts:1-9]())

---

## 7.5 Story Modes & Genres
This module provides the structural taxonomy for the assistant. `GenreService` manages a hierarchical tree of genres, while `StoryModeService` defines the `StoryModeProfile`—a set of constraints including `coreDrive`, `conflictCeiling`, and `mandatorySignals` that guide the LLM's plotting logic.

*   **Key Components:** `GenreManagementPage`, `StoryModeManagementPage`.
*   **For details, see [Story Modes & Genres](#7.5).**

---

## Technical Mapping: Style & Analysis Entities

The following table maps style and analysis modules to their primary code entry points and data models.

| Module | Primary Service | Frontend Entry Point | Prisma Model |
| :--- | :--- | :--- | :--- |
| **Style Engine** | `StyleProfileService` [server/src/routes/styleEngine.ts:12]() | `WritingFormulaPage.tsx` [client/src/pages/writingFormula/WritingFormulaPage.tsx:50]() | `StyleProfile`, `StyleBinding` |
| **Anti-AI Rules** | `AntiAiRuleService` [server/src/routes/styleEngine.ts:18]() | `AntiAiRulesPage.tsx` [client/src/pages/antiAiRules/AntiAiRulesPage.tsx:35]() | `AntiAiRule` |
| **Book Analysis** | `BookAnalysisService` | `BookAnalysisPage.tsx` [client/src/pages/bookAnalysis/BookAnalysisPage.tsx:6]() | `BookAnalysis`, `BookAnalysisSection` |
| **Extraction** | `StyleExtractionTaskService` [server/tests/style-engine.test.js:8]() | `WritingFormulaCreateDialog.tsx` | `Task` (type: style_extraction) |

**Sources:** [server/src/routes/styleEngine.ts:16-23](), [client/src/api/styleEngine.ts:21-46](), [client/src/pages/bookAnalysis/hooks/bookAnalysisWorkspace.types.ts:32-54]()

---

