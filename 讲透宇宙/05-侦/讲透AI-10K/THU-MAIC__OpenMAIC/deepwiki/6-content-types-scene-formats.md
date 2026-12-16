<!-- source: DeepWiki mcp.deepwiki.com · repo THU-MAIC/OpenMAIC · page 6 Content Types & Scene Formats · fetched 2026-11-19 -->

# Content Types & Scene Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/document-store/validators.ts](lib/document-store/validators.ts)
- [lib/pbl/legacy/read.ts](lib/pbl/legacy/read.ts)
- [lib/pbl/v2/types.ts](lib/pbl/v2/types.ts)
- [lib/types/stage.ts](lib/types/stage.ts)
- [lib/types/widgets.ts](lib/types/widgets.ts)
- [packages/@openmaic/dsl/scripts/gen-schema.mjs](packages/@openmaic/dsl/scripts/gen-schema.mjs)
- [packages/@openmaic/dsl/src/pbl.ts](packages/@openmaic/dsl/src/pbl.ts)
- [packages/@openmaic/generation/src/outline-types.ts](packages/@openmaic/generation/src/outline-types.ts)
- [tests/document-store/persistence.test.ts](tests/document-store/persistence.test.ts)
- [tests/generation/diagram-node-constraints.test.ts](tests/generation/diagram-node-constraints.test.ts)
- [tests/pbl/v2/types.test.ts](tests/pbl/v2/types.test.ts)

</details>



This page provides an overview of OpenMAIC's educational content types and their underlying scene format structures. It describes the primary scene types—Slides, Quiz, Interactive, and Project-Based Learning (PBL)—highlighting their distinct roles in assembling a modern interactive classroom. Each scene type encapsulates specific content models and interaction paradigms suited to different pedagogical needs.

For full technical details on the generation pipeline producing these scenes and their runtime execution, see [Classroom Generation Pipeline](#3.1) and [Playback Engine & Actions](#3.3).

---

## Overview

OpenMAIC organizes classroom content into **scenes**, which are discrete units of educational material within a `Stage` (classroom or course) [lib/types/stage.ts:1-120](). Each scene models a page or step in the lesson and includes both **content** and optional **actions** governing behavior during playback.

The system supports primary scene types defined by the contract and app extensions [lib/types/stage.ts:12-36]():

| Scene Type     | Purpose                       | Key Features                                                 |
|----------------|-------------------------------|--------------------------------------------------------------|
| **Slides**     | Content presentation          | Rich visual/text elements, narration with TTS, spotlights, and laser pointer actions |
| **Quiz**       | Assessment                   | Structured questions (single/multiple choice, short answer), AI grading, feedback |
| **Interactive**| Hands-on learning            | Self-contained HTML simulations with embedded widgets like physics engines, diagrams, games, code editors |
| **PBL**        | Project-based collaborative work | Role assignment, issue boards, AI-guided Q&A and judging, learner state persistence, MCP tool integration |

Each of these content types is implemented as a discriminated union variant in the scene's `content` payload, tightly structured and validated by the `@openmaic/dsl` contract and app types [lib/types/stage.ts:80-90](), [packages/@openmaic/dsl/scripts/gen-schema.mjs:15-20](), [packages/@openmaic/dsl/src/pbl.ts:152-164]().

---

## Scene Type Taxonomy

The following diagram bridges natural language concepts of classroom content with the precise code entities representing scenes and their content inside the core type definitions. 

### Natural Language to Code Entity Space: Scene Structure

```mermaid
graph TB
    Classroom["Stage (classroom/course) [AppScene type]"]
    
    Classroom --> Scenes["scenes: AppScene[] array"]
    
    Scenes --> SlidesScene["AppScene (type='slide')"]
    Scenes --> QuizScene["AppScene (type='quiz')"]
    Scenes --> InteractiveScene["AppScene (type='interactive')"]
    Scenes --> PBLScene["AppScene (type='pbl')"]
    
    SlidesScene --> SlidesContent["SlideContent (canvas, elements)"]
    SlidesScene --> Actions["actions: Action[] (e.g. spotlight, speech)"]
    
    QuizScene --> QuizContent["QuizContent (questions, answers)"]
    
    InteractiveScene --> InteractiveContent["InteractiveContent (html, url, widgetConfig)"]
    
    PBLScene --> PBLContent["PBLContent / PBLProjectV2 (roles, milestones, chat, issue boards)"]
```

This structure is implemented in the generic `AppScene` type and related discriminated unions [lib/types/stage.ts:80-112](), [packages/@openmaic/dsl/scripts/gen-schema.mjs:15-20]().

Sources:  
[lib/types/stage.ts:1-120](),  
[packages/@openmaic/dsl/src/pbl.ts:1-205]().

---

## Common Scene Structure

All scenes implement a core interface with shared fields such as `id`, `title`, `order`, `type`, and `content`. The `content` field discriminates subtypes and shapes the scene payload precisely.

```mermaid
classDiagram
    class AppScene {
        <<interface>>
        +string id
        +string stageId
        +SceneType type
        +string title
        +number order
        +SceneContent content
        +Action[] actions
    }
    
    class SlideContent {
        +type: "slide"
        +Slide canvas
    }
    
    class QuizContent {
        +type: "quiz"
        +QuizQuestion[] questions
    }
    
    class InteractiveContent {
        +type: "interactive"
        +string? url
        +string? html
        +WidgetConfig? widgetConfig
    }
    
    class PBLContent {
        +type: "pbl"
        +PBLV3Reference? projectV3
        +PBLProject? projectV2
        +object? projectConfig
    }
    
    AppScene --> SlideContent : content if type = "slide"
    AppScene --> QuizContent : content if type = "quiz"
    AppScene --> InteractiveContent : content if type = "interactive"
    AppScene --> PBLContent : content if type = "pbl"
```

The above contract ensures consistent data shape for the UI renderer, player engine, and data stores [lib/types/stage.ts:80-112](), [lib/types/widgets.ts:202-208](), [packages/@openmaic/dsl/src/pbl.ts:152-164](). Actions are optional and specify verbs or interactions tied to scene elements.

Sources:  
[lib/types/stage.ts:1-112](),  
[lib/types/widgets.ts:202-208](),  
[packages/@openmaic/dsl/src/pbl.ts:1-205]().

---

## Scene Generation & Storage

Scenes are created and manipulated during the generation pipeline that converts a classroom outline into a concrete `Stage` document. The utility `makeScene` consolidates scene objects from their content and metadata [lib/types/stage.ts:144-149]().

Before persistence, scenes are normalized and validated against the strict contract defined by `@openmaic/dsl` and app-layer validators, ensuring data consistency and preventing runtime errors [lib/document-store/validators.ts:28-110]().

### Natural Language to Code Entity Space: Scene Storage & Validation

```mermaid
graph LR
    DocStore["DocumentStore (@openmaic/storage)"]
    Validator["validateAppScene(scene)"]
    SceneRouter["SceneType routing (slide/quiz/interactive/pbl)"]
    Generator["Scene generator (makeScene)"]
    
    Generator --> DocStore
    DocStore --> Validator
    Validator --> SceneRouter
```

This workflow promotes a robust and modular system where scene content can be composed, checked, and used confidently by downstream components [lib/types/stage.ts:144-149](), [lib/document-store/validators.ts:28-110]().

Sources:  
[lib/types/stage.ts:144-149](),  
[lib/document-store/validators.ts:28-110]().

---

## Scene Content Elements by Type

OpenMAIC supports four primary scene content types. Each type has specific structures, features, and typical use cases.

### Slides Scenes

Slides are rich multimedia presentation pages composed of various elements such as text boxes, shapes, images, tables, and charts. They support special playback actions like TTS narration, spotlighting elements, and laser pointer gestures to enhance engagement.

For detailed explanation of slide structure, elements, playback actions, and the rendering pipeline, see [Slides Scenes](#6.1). The contract types are defined in `@openmaic/dsl` and re-exported via `lib/types/stage.ts` [lib/types/stage.ts:23-36]().

### Quiz Scenes

Quizzes provide interactive knowledge checks with support for question types including single-choice, multiple-choice, and short-answer formats. AI grading evaluates answers and returns feedback to learners dynamically.

For comprehensive details on quiz question modeling, grading logic, and feedback mechanisms, see [Quiz Scenes](#6.2).

### Interactive Scenes

Interactive scenes embed self-contained HTML-based simulations or applets, enabling hands-on exploration of concepts through physics simulations, flowcharts, code editors, 3D visualizations, and more [lib/types/widgets.ts:202-208](). These are rendered within an iframe sandbox by the runtime to maintain isolation and security.

For specifics on the interactive content format, supported widget types, and iframe runtime hosting/pooling, see [Interactive Scenes](#6.3). The base types reside in `@openmaic/dsl` and `lib/types/widgets.ts` [lib/types/widgets.ts:5-10](), [lib/types/widgets.ts:202-208]().

### Project-Based Learning (PBL)

PBL scenes support role-based collaborative projects featuring issue boards, microtask workflows, and AI agents acting as Instructor, Simulator, and Evaluator to assist learners [lib/pbl/v2/types.ts:1-50](). The PBL v2 runtime manages learner state, task drain, hydration, and document persistence to enable long-term project tracking.

For in-depth documentation of PBL scene structure, roles, milestones, tools, and session management, see [Project-Based Learning (PBL) v2](#6.4). Furthermore, the advanced workflow is detailed in [Project-Based Learning (PBL) v3 Runtime](#6.5). The rich types and logic are defined in `@openmaic/dsl` and `@/lib/pbl/v2/types` [packages/@openmaic/dsl/src/pbl.ts:1-205](), [lib/pbl/v2/types.ts:1-100]().

---

## Summary

OpenMAIC's scene format design provides a flexible yet rigorously structured foundation for delivering diverse pedagogical content within interactive classrooms. Scenes are first-class citizens in the platform, encapsulating presentation, assessment, interactivity, and collaborative learning.

For detailed technical specifications and implementation, please consult the respective child pages dedicated to each scene type.

| Scene Type | Child Page Reference            |
|------------|--------------------------------|
| Slides     | [Slides Scenes](#6.1)           |
| Quiz       | [Quiz Scenes](#6.2)             |
| Interactive| [Interactive Scenes](#6.3)      |
| PBL v2     | [Project-Based Learning (PBL) v2](#6.4) |
| PBL v3     | [Project-Based Learning (PBL) v3 Runtime](#6.5) |

Sources:  
[lib/types/stage.ts:1-120](),  
[lib/types/widgets.ts:1-208](),  
[lib/document-store/validators.ts:28-110](),  
[packages/@openmaic/dsl/src/pbl.ts:1-205](),  
[lib/pbl/v2/types.ts:1-100]()

---

