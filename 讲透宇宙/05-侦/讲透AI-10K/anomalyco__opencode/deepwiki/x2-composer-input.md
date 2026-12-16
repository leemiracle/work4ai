<!-- source: DeepWiki mcp.deepwiki.com · repo anomalyco/opencode · extra page Composer & Input · fetched 2026-11-19 -->

# Composer & Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/app/component-tests/components-lab.spec.ts](packages/app/component-tests/components-lab.spec.ts)
- [packages/app/component-tests/composer.spec.ts](packages/app/component-tests/composer.spec.ts)
- [packages/app/component-tests/session-question-dock.spec.ts](packages/app/component-tests/session-question-dock.spec.ts)
- [packages/app/e2e/regression/composer.spec.ts](packages/app/e2e/regression/composer.spec.ts)
- [packages/app/e2e/regression/session-queue.spec.ts](packages/app/e2e/regression/session-queue.spec.ts)
- [packages/app/e2e/regression/timeline-geometry.spec.ts](packages/app/e2e/regression/timeline-geometry.spec.ts)
- [packages/app/e2e/regression/timeline-stream.spec.ts](packages/app/e2e/regression/timeline-stream.spec.ts)
- [packages/app/e2e/utils/timeline.ts](packages/app/e2e/utils/timeline.ts)
- [packages/app/src/components-lab/browser.tsx](packages/app/src/components-lab/browser.tsx)
- [packages/app/src/components-lab/catalog.ts](packages/app/src/components-lab/catalog.ts)
- [packages/app/src/components-lab/inspector.css](packages/app/src/components-lab/inspector.css)
- [packages/app/src/composer/adapter.ts](packages/app/src/composer/adapter.ts)
- [packages/app/src/composer/attachments/attachments.ts](packages/app/src/composer/attachments/attachments.ts)
- [packages/app/src/composer/attachments/destination.ts](packages/app/src/composer/attachments/destination.ts)
- [packages/app/src/composer/attachments/upload-machine.ts](packages/app/src/composer/attachments/upload-machine.ts)
- [packages/app/src/composer/attachments/uploads.test.ts](packages/app/src/composer/attachments/uploads.test.ts)
- [packages/app/src/composer/attachments/uploads.tsx](packages/app/src/composer/attachments/uploads.tsx)
- [packages/app/src/composer/commands.tsx](packages/app/src/composer/commands.tsx)
- [packages/app/src/composer/composer-touch.stories.tsx](packages/app/src/composer/composer-touch.stories.tsx)
- [packages/app/src/composer/composer.stories.tsx](packages/app/src/composer/composer.stories.tsx)
- [packages/app/src/composer/composer.tsx](packages/app/src/composer/composer.tsx)
- [packages/app/src/composer/editor/editor.css](packages/app/src/composer/editor/editor.css)
- [packages/app/src/composer/editor/editor.tsx](packages/app/src/composer/editor/editor.tsx)
- [packages/app/src/composer/editor/interaction.ts](packages/app/src/composer/editor/interaction.ts)
- [packages/app/src/composer/editor/mention-search-machine.test.ts](packages/app/src/composer/editor/mention-search-machine.test.ts)
- [packages/app/src/composer/editor/mention-search-machine.ts](packages/app/src/composer/editor/mention-search-machine.ts)
- [packages/app/src/composer/machine.test.ts](packages/app/src/composer/machine.test.ts)
- [packages/app/src/composer/machine.ts](packages/app/src/composer/machine.ts)
- [packages/app/src/composer/model.ts](packages/app/src/composer/model.ts)
- [packages/app/src/composer/submit.test.ts](packages/app/src/composer/submit.test.ts)
- [packages/app/src/composer/submit.ts](packages/app/src/composer/submit.ts)
- [packages/app/src/home/home.standalone.stories.tsx](packages/app/src/home/home.standalone.stories.tsx)
- [packages/app/src/home/route.tsx](packages/app/src/home/route.tsx)
- [packages/app/src/new-session/composer-adapter.ts](packages/app/src/new-session/composer-adapter.ts)
- [packages/app/src/session/composer/activity-chips.css](packages/app/src/session/composer/activity-chips.css)
- [packages/app/src/session/composer/activity-chips.stories.tsx](packages/app/src/session/composer/activity-chips.stories.tsx)
- [packages/app/src/session/composer/activity-chips.tsx](packages/app/src/session/composer/activity-chips.tsx)
- [packages/app/src/session/composer/adapter.ts](packages/app/src/session/composer/adapter.ts)
- [packages/app/src/session/composer/composer-docks.stories.tsx](packages/app/src/session/composer/composer-docks.stories.tsx)
- [packages/app/src/session/composer/controller.ts](packages/app/src/session/composer/controller.ts)
- [packages/app/src/session/composer/queue-machine.test.ts](packages/app/src/session/composer/queue-machine.test.ts)
- [packages/app/src/session/composer/queue-machine.ts](packages/app/src/session/composer/queue-machine.ts)
- [packages/app/src/session/composer/queue-panel.stories.tsx](packages/app/src/session/composer/queue-panel.stories.tsx)
- [packages/app/src/session/composer/queue-panel.tsx](packages/app/src/session/composer/queue-panel.tsx)
- [packages/app/src/session/composer/queue.test.ts](packages/app/src/session/composer/queue.test.ts)
- [packages/app/src/session/composer/queue.ts](packages/app/src/session/composer/queue.ts)
- [packages/app/src/session/composer/region.tsx](packages/app/src/session/composer/region.tsx)
- [packages/app/src/session/composer/session-composer-region.tsx](packages/app/src/session/composer/session-composer-region.tsx)
- [packages/app/src/session/composer/shell-panel-machine.test.ts](packages/app/src/session/composer/shell-panel-machine.test.ts)
- [packages/app/src/session/composer/shell-panel-machine.ts](packages/app/src/session/composer/shell-panel-machine.ts)
- [packages/app/src/session/composer/shell-panel.ts](packages/app/src/session/composer/shell-panel.ts)
- [packages/app/src/session/composer/spring-height.tsx](packages/app/src/session/composer/spring-height.tsx)
- [packages/app/src/session/handoff-machine.test.ts](packages/app/src/session/handoff-machine.test.ts)
- [packages/app/src/session/handoff-machine.ts](packages/app/src/session/handoff-machine.ts)
- [packages/app/src/session/handoff.ts](packages/app/src/session/handoff.ts)
- [packages/app/src/session/question-switch.stories.tsx](packages/app/src/session/question-switch.stories.tsx)
- [packages/app/src/session/requests/question-controller.ts](packages/app/src/session/requests/question-controller.ts)
- [packages/app/src/session/requests/question-machine.test.ts](packages/app/src/session/requests/question-machine.test.ts)
- [packages/app/src/session/requests/question-machine.ts](packages/app/src/session/requests/question-machine.ts)
- [packages/app/src/session/requests/question-state.ts](packages/app/src/session/requests/question-state.ts)
- [packages/app/src/session/requests/question-switch-machine.test.ts](packages/app/src/session/requests/question-switch-machine.test.ts)
- [packages/app/src/session/requests/question-switch-machine.ts](packages/app/src/session/requests/question-switch-machine.ts)
- [packages/app/src/session/requests/session-elicitation-dock.css](packages/app/src/session/requests/session-elicitation-dock.css)
- [packages/app/src/session/requests/session-question-dock-classic.tsx](packages/app/src/session/requests/session-question-dock-classic.tsx)
- [packages/app/src/session/requests/session-question-dock-experimental.tsx](packages/app/src/session/requests/session-question-dock-experimental.tsx)
- [packages/app/src/session/requests/session-question-dock.tsx](packages/app/src/session/requests/session-question-dock.tsx)
- [packages/app/src/session/requests/session-request-tree.test.ts](packages/app/src/session/requests/session-request-tree.test.ts)
- [packages/app/src/session/requests/session-request-tree.ts](packages/app/src/session/requests/session-request-tree.ts)
- [packages/app/src/session/session-screen.stories.tsx](packages/app/src/session/session-screen.stories.tsx)
- [packages/app/src/session/story-model.tsx](packages/app/src/session/story-model.tsx)
- [packages/app/src/settings/providers/account-name.tsx](packages/app/src/settings/providers/account-name.tsx)
- [packages/app/src/settings/workspaces/project-row.tsx](packages/app/src/settings/workspaces/project-row.tsx)
- [packages/app/test-browser/composer-attachment-errors.test.tsx](packages/app/test-browser/composer-attachment-errors.test.tsx)
- [packages/app/test-browser/composer-attachment-ownership.test.tsx](packages/app/test-browser/composer-attachment-ownership.test.tsx)
- [packages/app/test-browser/composer-submit-loading.test.ts](packages/app/test-browser/composer-submit-loading.test.ts)
- [packages/core/src/file-retention.ts](packages/core/src/file-retention.ts)
- [packages/core/src/mime.ts](packages/core/src/mime.ts)
- [packages/core/src/session/command.ts](packages/core/src/session/command.ts)
- [packages/core/src/session/inbox.ts](packages/core/src/session/inbox.ts)
- [packages/core/src/session/prompt.ts](packages/core/src/session/prompt.ts)
- [packages/core/src/tool-output.ts](packages/core/src/tool-output.ts)
- [packages/core/src/tool/plugin/mcp-resource.ts](packages/core/src/tool/plugin/mcp-resource.ts)
- [packages/core/test/config/snapshot.test.ts](packages/core/test/config/snapshot.test.ts)
- [packages/core/test/config/tool-output.test.ts](packages/core/test/config/tool-output.test.ts)
- [packages/core/test/mime.test.ts](packages/core/test/mime.test.ts)
- [packages/core/test/shell-cleanup.test.ts](packages/core/test/shell-cleanup.test.ts)
- [packages/core/test/tool-output.test.ts](packages/core/test/tool-output.test.ts)
- [packages/session-ui/src/components/question-prompt-experimental.css](packages/session-ui/src/components/question-prompt-experimental.css)
- [packages/session-ui/src/components/question-prompt.css](packages/session-ui/src/components/question-prompt.css)
- [packages/stories/mocks/app/context/server-current.tsx](packages/stories/mocks/app/context/server-current.tsx)
- [packages/ui/src/components/rolling-number.css](packages/ui/src/components/rolling-number.css)
- [packages/ui/src/components/rolling-number.tsx](packages/ui/src/components/rolling-number.tsx)
- [packages/ui/src/forms/inline-input/inline-input.css](packages/ui/src/forms/inline-input/inline-input.css)

</details>



## Purpose and Scope

The Composer & Input subsystem provides the rich prompt editing interface used across both the new session screen and active session views in OpenCode (`packages/app`). It handles complex prompt composition elements including markdown token parsing, `@`-mentions for files and resources, `/`-commands, drag-and-drop file attachments, multi-modal image previews, client-side command dispatch, queue management for prompts, activity chips, and implements an extensible adapter pattern (`ComposerAdapter`). This pattern unifies session creation workflows with active session prompt steering.

This page covers the implementation details of the prompt composer editor (`[packages/app/src/composer/editor/editor.tsx:104-190]()`), the submit pipeline (`[packages/app/src/composer/submit.ts:74-185]()`), queue mechanics (`[packages/app/src/session/composer/queue.ts:35-121]()`), dropzone file handling, mentions, activity chips (`[packages/app/src/session/composer/activity-chips.tsx:51-172]()`), and adapter integrations shared between the new-session and session screens.

Sources: `[packages/app/src/composer/editor/editor.tsx:104-190]()`, `[packages/app/src/composer/submit.ts:74-185]()`, `[packages/app/src/session/composer/queue.ts:35-121]()`, `[packages/app/src/session/composer/activity-chips.tsx:51-172]()`

---

## Adapter Pattern & Model Architecture

The composer logic is decoupled from specific persistence or session backends via the `ComposerAdapter` interface, allowing reuse in both new session drafting and live session steering.

- **New Session Adapter**: Implemented to prepare a session draft in a worktree, initialize backend state using resolved directories, and start the session upon submitting the first prompt.
- **Active Session Adapter**: Interfaces directly with an active session model (`[packages/app/src/session/composer/region.tsx:58-92]()`), enabling live steering of the AI with queued or immediate prompts.

At runtime, a common **composer model** is instantiated via `createComposerModel` (`[packages/app/src/composer/model.ts:49-110]()`) to manage prompt state, selection, and control mechanisms.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      NL1["New Session Draft"]
      NL2["Worktree & Session Creation"]
      NL3["Active Session"]
      NL4["Live Prompt Steering & Queueing"]
      NL1 --> NL2
      NL3 --> NL4
    end

    subgraph "Code_Entity_Space"
      CE1["createNewSessionComposerAdapter\n(packages/app/src/new-session/composer-adapter.ts)"]
      CE2["createSessionComposerAdapter\n(packages/app/src/session/composer/adapter.ts)"]
      CE3["createComposerModel\n(packages/app/src/composer/model.ts)"]
      CE4["createComposerSubmit\n(packages/app/src/composer/submit.ts)"]
      CE5["createSessionQueue\n(packages/app/src/session/composer/queue.ts)"]
    end

    NL1 --> CE1
    NL3 --> CE2
    CE1 --> CE3
    CE2 --> CE3
    CE3 --> CE4
    NL4 --> CE5
```

*Diagram 1: Bridging Session Lifecycles to Composer Adapters and Controllers*

Sources: `[packages/app/src/composer/model.ts:49-110]()`, `[packages/app/src/session/composer/region.tsx:58-92]()`, `[packages/app/src/composer/submit.ts:74-185]()`

---

## Editor Component & Interaction State Machine

The user-facing prompt composition is managed by the `ComposerEditor` component (`[packages/app/src/composer/editor/editor.tsx:104-190]()`). This SolidJS component renders:

- A `contenteditable` div where rich markdown-like prompt text is edited.
- Attachments as badges/cards inline or below.
- A horizontally scrollable toolbar with model selectors, agent picks, delivery mode toggles, and attachment triggers.
- Popover overlays for commands and mention suggestions.

The editor's interaction state is managed by `createComposerEditor` (`[packages/app/src/composer/editor/interaction.ts:93-176]()`), which implements a deterministic state machine balancing draft prompt text, popover context (mentions and commands), and attachment drag-and-drop. It leverages filtering helpers (`useFilteredList` `[packages/app/src/composer/editor/interaction.ts:4]()`) to provide reactive, asynchronously updated suggestion lists scoped by user input.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
      UI1["Type Normal Text"]
      UI2["Press '@' Mention Context"]
      UI3["Press '/' Command Menu"]
      UI4["Drag and Drop Files / Images"]
      UI1 --> UI2
      UI1 --> UI3
      UI1 --> UI4
    end

    subgraph "Code_Entity_Space"
      CS1["createComposerEditor\n(packages/app/src/composer/editor/interaction.ts)"]
      CS2["transitionComposer\n(packages/app/src/composer/suggestions/machine.ts)"]
      CS3["useFilteredList\n(packages/app/src/composer/editor/interaction.ts)"]
      CS4["ComposerEditor\n(packages/app/src/composer/editor/editor.tsx)"]
    end

    UI2 --> CS1
    UI3 --> CS1
    CS1 --> CS2
    CS2 --> CS3
    CS3 --> CS4
```

*Diagram 2: Input Events Mapped to Editor State Machine and Popovers*

Sources: `[packages/app/src/composer/editor/editor.tsx:104-190]()`, `[packages/app/src/composer/editor/interaction.ts:4]`, `[packages/app/src/composer/editor/interaction.ts:93-176]()`

---

## Submit Pipeline & Delivery Modes

Prompt submission is orchestrated by `createComposerSubmit` (`[packages/app/src/composer/submit.ts:74-185]()`). This function handles:

1. **Client-Side Slash Commands**: If the input prompt matches a local slash command, it intercepts and executes it entirely on the client without admitting the prompt to the session timeline. `[packages/app/src/composer/submit.ts:132-143]()`
2. **Prompt Cloning & Blob Resolution**: The current prompt content is cloned to avoid mutating the draft, with all inline image blobs resolved to blob URLs for optimistic rendering. `[packages/app/src/composer/submit.ts:96-118]()`
3. **Session Handoff & Dispatching**:
   - If attached to an active session adapter, it directly calls the session's prompt API, managing handoff state. `[packages/app/src/composer/submit.ts:90-94]()`
   - If a new session draft adapter, it starts the session by creating the session in the backend and sending the prompt. `[packages/app/src/composer/submit.ts:169-180]()`
4. **Delivery Modes**:
   - `"steer"`: Interrupts or guides ongoing AI generation immediately.
   - `"queue"`: Adds prompts to a queue waiting for previous ones to complete.
   - `"shell"`: Executes shell commands immediately without queueing.

Sources: `[packages/app/src/composer/submit.ts:74-185]()`

---

## Queueing & Pending Prompts

The system supports multi-prompt queueing for active sessions with an ongoing AI task. Queue management is encapsulated in `createSessionQueue` (`[packages/app/src/session/composer/queue.ts:35-121]()`).

Key capabilities include:
- **Reordering**: The queue is mutable, allowing users to reprioritize or edit prompts before sending.
- **Editing Queued Prompts**: Queued inbox items can be modified transactionally through mutation APIs. `[packages/app/src/session/composer/queue.ts:142-151]()`
- **Undoing & Cancelling**: Pending inbox items can be cancelled (`[packages/app/src/session/composer/queue.ts:150-155]()`), restoring prompt text and context back into the active composer.

Sources: `[packages/app/src/session/composer/queue.ts:35-121]()`, `[packages/app/src/session/composer/queue.ts:142-155]()`

---

## Mentions, Dropzone & Activity Chips

The editor supports `@` mentions to inject references to files, workspaces, skills, and agents (`[packages/app/src/composer/editor/interaction.ts:177-185]()`). Mention completion is managed via filtered lists driven in `createComposerEditor` (`[packages/app/src/composer/editor/interaction.ts:93-176]()`).

Additionally, active background work (such as subagents or running shell tasks) is summarized above the composer using `SessionActivityChips` (`[packages/app/src/session/composer/activity-chips.tsx:51-172]()`), rendering elapsed runtimes and stop controls.

Sources: `[packages/app/src/composer/editor/interaction.ts:93-176]`, `[packages/app/src/composer/editor/interaction.ts:177-185]`, `[packages/app/src/session/composer/activity-chips.tsx:51-172]`

---

## Integration Summary

The composer editor, submission logic, and queueing layers integrate closely with the session SDK, model and agent selectors, local draft stores, and the new session workspace resolution workflow.

Sources: `[packages/app/src/composer/model.ts:49-110]()`, `[packages/app/src/composer/submit.ts:74-185]()`

---

