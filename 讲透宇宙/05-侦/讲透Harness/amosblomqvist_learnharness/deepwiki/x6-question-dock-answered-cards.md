<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · extra page Question Dock & Answered Cards · fetched 2026-11-13 -->

# Question Dock & Answered Cards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/answered-card.tsx](components/answered-card.tsx)
- [components/chat.tsx](components/chat.tsx)
- [components/composer.tsx](components/composer.tsx)
- [components/dictation.tsx](components/dictation.tsx)
- [components/practice-cards.tsx](components/practice-cards.tsx)
- [components/practice-dock.tsx](components/practice-dock.tsx)
- [components/question-dock.tsx](components/question-dock.tsx)
- [components/thinking-block.tsx](components/thinking-block.tsx)
- [src/core/pending.ts](src/core/pending.ts)
- [tests/pending-authority.test.ts](tests/pending-authority.test.ts)
- [tests/pending-question-form.test.tsx](tests/pending-question-form.test.tsx)
- [tests/render-cards.test.tsx](tests/render-cards.test.tsx)
- [tests/render-composer.test.tsx](tests/render-composer.test.tsx)
- [tests/render-practice-surface.test.tsx](tests/render-practice-surface.test.tsx)
- [tests/reveal-arrival.test.ts](tests/reveal-arrival.test.ts)

</details>



### Purpose and Scope
This section covers the technical architecture of the interactive question components within the client UI. The **Question Dock** acts as a dynamic replacement for the standard chat composer when the agent invokes structured pedagogical probes, quizzes, explain prompts, or user queries (`quiz`, `probe`, `ask_user_question`, `explain`, `recall`) [components/question-dock.tsx:64-66](). Once submitted, these interactions render as permanent historical ledger entries via the **AnsweredCard** component [components/answered-card.tsx:23-24]().

---

## 1. Interaction State Machines & Tool Types

The question dock manages multiple interaction modes depending on the tool name emitted by the agent model. The component maps incoming tool execution payloads into canonical categories (`quiz`, `explain`, `ask`) [components/question-dock.tsx:121-134]() while preserving the tool's original identity for presentation labels [components/question-dock.tsx:117]().

```mermaid
graph TD
    A["AgentToolCall"] --> B{{"canonical === 'quiz'?"}}
    B -->|Yes| C["parseQuizInput(input)"]
    B -->|No| D{{"canonical === 'explain'?"}}
    D -->|Yes| E["parseExplainInput(input)"]
    D -->|No| F["parseAskInput(input)"]
    
    C --> G["QuestionDockForm"]
    E --> G
    F --> G
    
    G --> H["LearnerSelection"]
    H --> I["buildAnswer()"]
    I --> J["addToolOutputServerSync"]
    J --> K["AnsweredCard"]

    subgraph "Code Entity Space"
    C["parseQuizInput"]
    E["parseExplainInput"]
    F["parseAskInput"]
    G["QuestionDock"]
    I["buildAnswer"]
    K["AnsweredCard"]
    end
```
*Sources: [components/question-dock.tsx:112-164](), [src/core/question-core.ts:1-18](), [tests/render-cards.test.tsx:140-167]()*

The state machine handles collapsible bar transformations (`QuestionDockBar`) when the learner scrolls away or when an unrevealed teach-phase check awaits interaction [components/question-dock.tsx:64-75](). The expanded form remains mounted in the DOM (hidden via CSS classes rather than unmounted) to ensure half-completed selections survive scroll navigation [components/question-dock.tsx:58-61](). If parsing fails, the dock safely falls back to `MalformedQuestion` [components/question-dock.tsx:135-137]().

Sources: [components/question-dock.tsx:59-164](), [tests/render-cards.test.tsx:140-167]()

---

## 2. The Thinking Field & Learner Voice

The question dock embeds a labeled reasoning canvas known as the **Thinking Field** (`YOUR THINKING`), functioning as the transfer channel for meta-cognitive feedback [components/question-dock.tsx:43-49](). Unlike the chat composer where `Enter` submits text, the thinking field treats `Enter` as a newline insertion (`⇧↵ newline`) and requires explicit button clicks for submission, encouraging unstructured brain-dumping during problem-solving [tests/render-cards.test.tsx:146-153]().

```mermaid
graph TD
    A["QuestionDockFormMount"] --> B["EvaluatePhase"]
    B -->|ProbePhase| C["ProbeThinkingField"]
    B -->|TeachPhase| D["TeachThinkingField"]
    C --> E["DictationClaimIntegration"]
    D --> E
    E --> F["SubmitAnswerAction"]

    subgraph "Code Entity Space"
    C["QuestionDockForm"]
    D["QuestionDockForm"]
    E["useDictationTarget"]
    F["onSubmit"]
    end
```
*Sources: [components/question-dock.tsx:42-57](), [tests/render-cards.test.tsx:146-153](), [components/answered-card.tsx:48-55]*

The thinking field scales dynamically according to the session phase (`phase = "probe"` vs `phase = "teach"`) [components/question-dock.tsx:87-89](). Dictation support (`dictationClaim`) allows speech-to-text integration, deferring speech focus during unrevealed reading pauses [components/question-dock.tsx:90-94](). Compaction states (`compactionRunning`) disable submission when server-side compaction gates are active [components/question-dock.tsx:95-99]().

Sources: [components/question-dock.tsx:42-88](), [tests/render-cards.test.tsx:140-153]()

---

## 3. Confidence Rail & Selection Models

When answering questions, learners interact with option lists and confidence metrics. Single-select and multi-select options are normalized through pure utility functions in `src/core/question-core.ts` [src/core/question-core.ts:25-72]().

```mermaid
graph TD
    A["RawToolArguments"] --> B["normalizeOptions"]
    B --> C["resolveCorrect"]
    C --> D["ConfidenceRail"]
    D --> E["toggleOption / toggleOther"]
    E --> F["buildAnswer"]

    subgraph "src/core/question-core.ts"
    B["normalizeOptions"]
    C["resolveCorrect"]
    E["toggleOption"]
    F["buildAnswer"]
    end
```
*Sources: [src/core/question-core.ts:25-156](), [components/question-dock.tsx:10-38](), [components/confidence-rail.tsx:1-40]*

- **Confidence Rail**: Provides discrete certainty stops (`CONFIDENCE_STOPS`) linked to color mappings (`CONFIDENCE_COLORS`, `confidenceRailStyle`) [components/question-dock.tsx:16-17](), [components/confidence-rail.tsx:41]().
- **Other Option Row**: Implements an editable inline text input alongside standard options (`toggleOther`), allowing custom answers without discarding selected radio/checkbox states [components/question-dock.tsx:27-28]().

Sources: [src/core/question-core.ts:25-72](), [components/question-dock.tsx:10-38]()

---

## 4. Answered Rendering & Grading (`AnsweredCard`)

Once a question output is submitted via `addToolOutput`, the UI renders an immutable `AnsweredCard` projection reflecting the historical outcome [components/answered-card.tsx:23-24]().

```mermaid
graph TD
    A["SavedAnswerData"] --> B["answerForPresentation"]
    B --> C{{"isQuiz / isExplain / isAsk"}}
    C -->|Quiz| D["GlyphMark Check/X"]
    C -->|Ask| E["Plain Accent Record"]
    C -->|Explain| F["Model Graded Reveal"]
    D --> G["ThinkingBlock Lift"]
    E --> G
    F --> G

    subgraph "Code Entity Space"
    B["answerForPresentation"]
    D["GlyphMark"]
    G["ThinkingBlock"]
    end
```
*Sources: [components/answered-card.tsx:23-57](), [tests/render-cards.test.tsx:81-138]()*

| Question Type | Grading Behavior | Visual Indication |
| :--- | :--- | :--- |
| **Quiz** | Graded locally against `correctIndices` | Green/Red border highlights, `GlyphMark` check/cross SVG icons [components/answered-card.tsx:34-37](), [components/answered-card.tsx:120-132]() |
| **Ask** | Ungraded preference collection | Standard accent borders, no verdict chips [components/answered-card.tsx:17-18]() |
| **Explain / Recall** | Graded subsequently by model response | Revelation of committed correct answers without client-side verdict chips [components/answered-card.tsx:19-21]() |

The `AnsweredCard` also elevates pre-question reasoning by projecting lifted `readingThinking` content into a unified `ThinkingBlock` located directly above the card component [components/answered-card.tsx:55-57]().

Sources: [components/answered-card.tsx:1-153](), [tests/render-cards.test.tsx:81-138]()

---

