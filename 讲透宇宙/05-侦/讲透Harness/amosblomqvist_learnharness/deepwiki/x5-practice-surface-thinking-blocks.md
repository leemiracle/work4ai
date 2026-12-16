<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · extra page Practice Surface & Thinking Blocks · fetched 2026-11-13 -->

# Practice Surface & Thinking Blocks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/ai-elements/message.tsx](components/ai-elements/message.tsx)
- [components/ai-elements/reasoning.tsx](components/ai-elements/reasoning.tsx)
- [components/answered-card.tsx](components/answered-card.tsx)
- [components/phase-divider.tsx](components/phase-divider.tsx)
- [components/practice-cards.tsx](components/practice-cards.tsx)
- [components/practice-dock.tsx](components/practice-dock.tsx)
- [components/reading-thinking.tsx](components/reading-thinking.tsx)
- [components/thinking-block.tsx](components/thinking-block.tsx)
- [tests/chat-input-performance.test.tsx](tests/chat-input-performance.test.tsx)
- [tests/reading-thinking-field.test.tsx](tests/reading-thinking-field.test.tsx)
- [tests/render-cards.test.tsx](tests/render-cards.test.tsx)
- [tests/render-phase-divider.test.tsx](tests/render-phase-divider.test.tsx)
- [tests/render-practice-surface.test.tsx](tests/render-practice-surface.test.tsx)
- [tests/render-streaming-math.test.tsx](tests/render-streaming-math.test.tsx)

</details>



This page details the technical implementation of the practice surface components and thinking structures within the LearnHarness client UI. It covers transcript recording cards (`ProblemCard` and `ConcludeCard`), the unified `ThinkingBlock` component, the `ReadingThinkingField`, and monochrome phase transition markers (`PhaseChip` and `PhaseDivider`).

---

## 1. Practice Transcript Cards (`ProblemCard` & `ConcludeCard`)

The practice transcript cards provide persistent, quiet records of practice sessions within the chat stream. They separate the problem statement from its conclusion and final solution reveal.

### ProblemCard
`ProblemCard` renders the posed problem statement [components/practice-cards.tsx:58-73](). It is permanently open with no collapse controls or chevrons. Crucially, the internal problem commitment (such as the private model solution) is never rendered in this card—only the public statement is displayed.

### ConcludeCard
`ConcludeCard` displays the outcome of a practice problem, an optional verdict, and the committed model solution as its visual hero [components/practice-cards.tsx:96-158](). 
- Outcomes are mapped via `OUTCOME_LABEL` and styled with specific tone colors via `OUTCOME_CHIP` [components/practice-cards.tsx:75-94]().
- If an outcome is marked as `"dismissed"`, the card collapses into a single muted line [components/practice-cards.tsx:111-117]().
- The model solution (`part.reveal`) is displayed verbatim below a divider, treating the solution commitment as the card's focal point [components/practice-cards.tsx:139-151]().

```mermaid
graph TD
    ProblemCallInput["Problem Call Input"] --> ProblemCard["ProblemCard (components/practice-cards.tsx:58)"]
    ConcludeCallInput["Conclude Call Input"] --> ConcludeCard["ConcludeCard (components/practice-cards.tsx:96)"]
    ConcludeCard --> OUTCOME_CHIP["OUTCOME_CHIP (components/practice-cards.tsx:88)"]
    ConcludeCard --> SolutionHero["Model Solution Hero"]
```
*Figure 1: Bridging natural language concepts of problem/conclusion records to their respective code entities.*

Sources: `components/practice-cards.tsx:1-159`, `tests/render-practice-surface.test.tsx:32-158`

---

## 2. Unified Thinking Blocks & Global Toggle (`ThinkingBlock`, `⌘T`)

The `ThinkingBlock` component establishes a single visual language across all surfaces where learner thinking is rendered (such as practice traces, reading channels, and quiz answers) [components/thinking-block.tsx:8-20]().

### Visual Geometry & Rail Mechanics
- **Rail Geometry**: User thinking is distinguished by a left mono rail (`border-l-[calc(3ch-14px)] border-muted-foreground/30`) that matches three character widths of the mono heading font, aligning chevrons vertically with agent response rows [components/thinking-block.tsx:94-114]().
- **Authorship Bands**: Outside of cards, user thinking rows use full-width card-color bands (`bg-card`) with tight vertical padding (`py-1 pl-[14px] pr-4`) to mark user authorship against transparent agent prose. Rows rendered inside existing cards skip the band (`inCard = true`) [components/thinking-block.tsx:107-114]().

### The ⌘T Global Toggle Store
Global visibility is controlled via a module-scope store [components/thinking-block.tsx:40-66]():
- `allUserThinkingOpen`: A module-level tri-state boolean (`null | boolean`) tracking global override state.
- `currentUserThinkingOpen()`: Resolves current visibility, defaulting to `true` for transcript rows.
- `setAllUserThinkingOpen(open)`: Broadcasts state updates to all active subscriptions (`userThinkingListeners`).
- `ThinkingBlock` subscribes on mount via `useEffect`, allowing late-mounting components to instantly sync with the global toggle state [components/thinking-block.tsx:86-92]().

```mermaid
graph TD
    UserAction_CmdT["User Cmd+T Shortcut"] --> setAllUserThinkingOpen["setAllUserThinkingOpen (components/thinking-block.tsx:58)"]
    setAllUserThinkingOpen --> userThinkingListeners["userThinkingListeners Set (components/thinking-block.tsx:45)"]
    userThinkingListeners --> subscribeUserThinking["subscribeUserThinking (components/thinking-block.tsx:63)"]
    subscribeUserThinking --> ThinkingBlock["ThinkingBlock (components/thinking-block.tsx:69)"]
```
*Figure 2: Global ⌘T event flow mapping user keyboard shortcuts to the module-scope thinking store and component subscribers.*

Sources: `components/thinking-block.tsx:1-135`

---

## 3. Reading-Thinking Field

The `ReadingThinkingField` provides a secondary text input that mounts during the teach-phase while a check waits behind its reveal [components/reading-thinking.tsx:6-20]().

- **Dictation Claim**: While the check is unrevealed, `ReadingThinkingField` claims the dictation target via `useDictationTarget`, ensuring dictated reading thoughts flow into this separate channel rather than the quiz input [components/reading-thinking.tsx:40-48]().
- **Scrollbar Fix**: The textarea uses explicit vertical padding (`py-0.5`) to absorb font metrics discrepancies (e.g., Source Sans 3 font box height versus `lh-input` line boxes) preventing persistent 1px scrollbars in Chromium [components/reading-thinking.tsx:60-68]().
- **Keyboard Navigation**: Pressing `Enter` (without Shift, or with Meta/Ctrl) while the check is closed triggers `onOpen()`, revealing the pending check after flushing any active dictation stream [components/reading-thinking.tsx:78-88]().

Sources: `components/reading-thinking.tsx:1-103`, `tests/reading-thinking-field.test.tsx:1-23`

---

## 4. Phase Presentation (`PhaseChip` & `PhaseDivider`)

Phase advancement through `probe`, `plan`, and `teach` is presented through monochrome headers and transcript boundaries [components/phase-divider.tsx:1-25]().

### PhaseChip
`PhaseChip` renders a label-only flat tag in the session header [components/phase-divider.tsx:41-52](). Colors and decorative status dots have been retired in favor of clean uppercase typography (`CHIP_LABEL`, [components/phase-divider.tsx:28-32]()).

### PhaseDivider
`PhaseDivider` renders a monochrome dotted transcript boundary where the session enters a new phase [components/phase-divider.tsx:62-77]().
- For plan phases, it inspects tree payloads to compute and display node counts (e.g., `"Plan · 3 nodes"` via `planNodeCount`, [components/phase-divider.tsx:84-93]()).
- For `probe` phases, it returns `null` because phases only advance forward [components/phase-divider.tsx:63]().

Sources: `components/phase-divider.tsx:1-93`, `tests/render-phase-divider.test.tsx:1-163`

---

