<!-- source: DeepWiki mcp.deepwiki.com · repo esengine/DeepSeek-Reasonix · extra page Composer, Queue & Prompt Surfaces · fetched 2026-11-19 -->

# Composer, Queue & Prompt Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/frontend-next/perf/queue-layout.mjs](desktop/frontend-next/perf/queue-layout.mjs)
- [desktop/frontend-next/perf/queue.mjs](desktop/frontend-next/perf/queue.mjs)
- [desktop/frontend-next/perf/reask.mjs](desktop/frontend-next/perf/reask.mjs)
- [desktop/frontend-next/perf/web-access.mjs](desktop/frontend-next/perf/web-access.mjs)
- [desktop/frontend-next/src/actions.test.ts](desktop/frontend-next/src/actions.test.ts)
- [desktop/frontend-next/src/i18n/compaction_why.ts](desktop/frontend-next/src/i18n/compaction_why.ts)
- [desktop/frontend-next/src/i18n/en_composer.ts](desktop/frontend-next/src/i18n/en_composer.ts)
- [desktop/frontend-next/src/port/fixture.ts](desktop/frontend-next/src/port/fixture.ts)
- [desktop/frontend-next/src/styles/compaction-live.css](desktop/frontend-next/src/styles/compaction-live.css)
- [desktop/frontend-next/src/styles/mono.test.ts](desktop/frontend-next/src/styles/mono.test.ts)
- [desktop/frontend-next/src/styles/worktree-setup.css](desktop/frontend-next/src/styles/worktree-setup.css)
- [desktop/frontend-next/src/styles/worktree.css](desktop/frontend-next/src/styles/worktree.css)
- [desktop/frontend-next/src/ui/Completion.highlight.interaction.test.tsx](desktop/frontend-next/src/ui/Completion.highlight.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Completion.tsx](desktop/frontend-next/src/ui/Completion.tsx)
- [desktop/frontend-next/src/ui/Composer.interaction.test.tsx](desktop/frontend-next/src/ui/Composer.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Composer.tsx](desktop/frontend-next/src/ui/Composer.tsx)
- [desktop/frontend-next/src/ui/Composer.worktree.interaction.test.tsx](desktop/frontend-next/src/ui/Composer.worktree.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Menu.tsx](desktop/frontend-next/src/ui/Menu.tsx)
- [desktop/frontend-next/src/ui/Nav.icons.interaction.test.tsx](desktop/frontend-next/src/ui/Nav.icons.interaction.test.tsx)
- [desktop/frontend-next/src/ui/Nav.tsx](desktop/frontend-next/src/ui/Nav.tsx)
- [desktop/frontend-next/src/ui/Providers.test.tsx](desktop/frontend-next/src/ui/Providers.test.tsx)
- [desktop/frontend-next/src/ui/Queue.tsx](desktop/frontend-next/src/ui/Queue.tsx)
- [desktop/frontend-next/src/ui/ServiceMark.tsx](desktop/frontend-next/src/ui/ServiceMark.tsx)
- [desktop/frontend-next/src/ui/SettingsNav.tsx](desktop/frontend-next/src/ui/SettingsNav.tsx)
- [desktop/frontend-next/src/ui/SettingsPageStyle.tsx](desktop/frontend-next/src/ui/SettingsPageStyle.tsx)
- [desktop/frontend-next/src/ui/SlottedView.tsx](desktop/frontend-next/src/ui/SlottedView.tsx)
- [desktop/frontend-next/src/ui/WorktreeChip.tsx](desktop/frontend-next/src/ui/WorktreeChip.tsx)
- [desktop/frontend-next/src/ui/WorktreeSetupPage.tsx](desktop/frontend-next/src/ui/WorktreeSetupPage.tsx)
- [desktop/frontend-next/src/ui/cards/ApprovalCard.test.tsx](desktop/frontend-next/src/ui/cards/ApprovalCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/ApprovalCard.tsx](desktop/frontend-next/src/ui/cards/ApprovalCard.tsx)
- [desktop/frontend-next/src/ui/cards/AskCard.tsx](desktop/frontend-next/src/ui/cards/AskCard.tsx)
- [desktop/frontend-next/src/ui/cards/CompactionCard.test.tsx](desktop/frontend-next/src/ui/cards/CompactionCard.test.tsx)
- [desktop/frontend-next/src/ui/cards/CompactionCard.tsx](desktop/frontend-next/src/ui/cards/CompactionCard.tsx)
- [desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx](desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx)
- [desktop/frontend-next/src/ui/cards/RewindControl.interaction.test.tsx](desktop/frontend-next/src/ui/cards/RewindControl.interaction.test.tsx)
- [desktop/frontend-next/src/ui/cards/RewindControl.tsx](desktop/frontend-next/src/ui/cards/RewindControl.tsx)
- [desktop/frontend-next/src/ui/cards/UserCard.tsx](desktop/frontend-next/src/ui/cards/UserCard.tsx)
- [desktop/frontend-next/src/ui/fitHeight.ts](desktop/frontend-next/src/ui/fitHeight.ts)
- [desktop/frontend-next/src/ui/modelmenu.test.ts](desktop/frontend-next/src/ui/modelmenu.test.ts)
- [desktop/frontend-next/src/ui/modelmenu.ts](desktop/frontend-next/src/ui/modelmenu.ts)
- [desktop/frontend-next/src/ui/navrail.interaction.test.tsx](desktop/frontend-next/src/ui/navrail.interaction.test.tsx)
- [desktop/frontend-next/src/ui/pane-view.interaction.test.tsx](desktop/frontend-next/src/ui/pane-view.interaction.test.tsx)
- [desktop/frontend-next/src/ui/primitives.test.ts](desktop/frontend-next/src/ui/primitives.test.ts)
- [desktop/frontend-next/src/ui/queue.test.tsx](desktop/frontend-next/src/ui/queue.test.tsx)
- [desktop/frontend-next/src/ui/settingPages.test.ts](desktop/frontend-next/src/ui/settingPages.test.ts)
- [desktop/frontend-next/src/ui/settingPages.ts](desktop/frontend-next/src/ui/settingPages.ts)
- [desktop/frontend-next/src/ui/settings-pages.interaction.test.tsx](desktop/frontend-next/src/ui/settings-pages.interaction.test.tsx)
- [desktop/frontend-next/src/ui/userrow.interaction.test.tsx](desktop/frontend-next/src/ui/userrow.interaction.test.tsx)
- [desktop/frontend-next/src/ui/window-title.interaction.test.tsx](desktop/frontend-next/src/ui/window-title.interaction.test.tsx)
- [desktop/frontend-next/src/ui/workspaceDirectory.ts](desktop/frontend-next/src/ui/workspaceDirectory.ts)
- [desktop/frontend-next/src/ui/worktree-composer.interaction.test.tsx](desktop/frontend-next/src/ui/worktree-composer.interaction.test.tsx)
- [desktop/frontend-next/tools/ui-census/certified.mjs](desktop/frontend-next/tools/ui-census/certified.mjs)
- [desktop/frontend-next/tools/ui-census/sites.mjs](desktop/frontend-next/tools/ui-census/sites.mjs)
- [docs/MODEL_DISPLAY_ALIASES.md](docs/MODEL_DISPLAY_ALIASES.md)
- [docs/SESSION_WORKTREES.md](docs/SESSION_WORKTREES.md)
- [docs/workspace-preparation.md](docs/workspace-preparation.md)
- [internal/assembly/boot/model_alias_test.go](internal/assembly/boot/model_alias_test.go)
- [internal/contract/eventwire/approval.go](internal/contract/eventwire/approval.go)
- [internal/contract/tool/approval_scope.go](internal/contract/tool/approval_scope.go)
- [internal/frontend/acp/origin_approval_test.go](internal/frontend/acp/origin_approval_test.go)
- [internal/frontend/serve/provider_model_alias_failure_test.go](internal/frontend/serve/provider_model_alias_failure_test.go)
- [internal/frontend/serve/provider_model_alias_remote_test.go](internal/frontend/serve/provider_model_alias_remote_test.go)
- [internal/frontend/serve/rewind_count_test.go](internal/frontend/serve/rewind_count_test.go)
- [internal/frontend/tui/origin_approval_test.go](internal/frontend/tui/origin_approval_test.go)
- [internal/runtime/agent/checkpoint_mutation.go](internal/runtime/agent/checkpoint_mutation.go)
- [internal/runtime/agent/checkpoint_mutation_test.go](internal/runtime/agent/checkpoint_mutation_test.go)
- [internal/runtime/agent/compact_failure_code_test.go](internal/runtime/agent/compact_failure_code_test.go)
- [internal/runtime/agent/compaction_failure.go](internal/runtime/agent/compaction_failure.go)
- [internal/runtime/agent/origin_flow_test.go](internal/runtime/agent/origin_flow_test.go)
- [internal/runtime/agent/origin_ledger.go](internal/runtime/agent/origin_ledger.go)
- [internal/runtime/agent/origin_ledger_test.go](internal/runtime/agent/origin_ledger_test.go)
- [internal/runtime/agent/origin_match.go](internal/runtime/agent/origin_match.go)
- [internal/session/control/checkpoint_invalidation_test.go](internal/session/control/checkpoint_invalidation_test.go)
- [internal/session/control/turn_checkpoint_event_test.go](internal/session/control/turn_checkpoint_event_test.go)
- [internal/state/checkpoint/checkpoint.go](internal/state/checkpoint/checkpoint.go)
- [internal/state/checkpoint/checkpoint_test.go](internal/state/checkpoint/checkpoint_test.go)
- [internal/state/checkpoint/metadata.go](internal/state/checkpoint/metadata.go)
- [internal/state/checkpoint/rewind_count_test.go](internal/state/checkpoint/rewind_count_test.go)
- [internal/state/checkpoint/types.go](internal/state/checkpoint/types.go)
- [internal/state/checkpoint/unreadable.go](internal/state/checkpoint/unreadable.go)
- [release-notes/studio/unreleased/14719-graphics-on-window-page.md](release-notes/studio/unreleased/14719-graphics-on-window-page.md)

</details>



This leaf page details the implementation of primary prompt input surfaces, draft preservation, completion and slash argument engines, asynchronous message queues, decision surfaces (`AskCard`, `ApprovalCard`, `UserCard`), rewind controls, markdown rendering, and worktree setup chips within the Reasonix Studio frontend (`desktop/frontend-next/`).

---

## 1. Composer & Drafts Management

The `Composer` component (`desktop/frontend-next/src/ui/Composer.tsx`) governs task intake, text input states, chip injection (attachments, long pastes, blockquotes), model selection parameters, and transport actions (`Send` vs. `Steer`). Draft persistence across sessions is managed by `useDraft`.

### Key Mechanisms & Data Flow
- **Draft Persistence**: Unsent messages are stored locally, partitioned by workspace root, session path, and host to prevent cross-session contamination `[desktop/frontend-next/src/ui/Composer.interaction.test.tsx:116-116]()`.
- **Submission Guard**: `submittingRef` and local `submitting` state lock input elements during active transport transactions `[desktop/frontend-next/src/ui/Composer.tsx:86-103]()`.
- **Model Menu Integration**: `modelMenu` (`desktop/frontend-next/src/ui/modelmenu.ts`) structures vendor accounts, service marks, and aliases into pickable menu items `[desktop/frontend-next/src/ui/modelmenu.ts:28-48]()`.

```mermaid
graph TD
    User([User Prompt Input]) -->|Types text or drops files| ComposerComp["desktop/frontend-next/src/ui/Composer.tsx: Composer()"]
    ComposerComp -->|Reads/Writes Draft State| DraftHook["desktop/frontend-next/src/ui/useDraft.ts: useDraft()"]
    ComposerComp -->|Resolves Model & Groups| ModelMenu["desktop/frontend-next/src/ui/modelmenu.ts: modelMenu()"]
    ComposerComp -->|Submits Turn/Steer| AgentPort["desktop/frontend-next/src/port/port.ts: AgentPort.submit()"]

    subgraph "Code Entity Space"
        ComposerComp
        DraftHook
        ModelMenu
        AgentPort
    end

    Sources: desktop/frontend-next/src/ui/Composer.tsx:82-120, desktop/frontend-next/src/ui/modelmenu.ts:28-66
```
*Sources: `desktop/frontend-next/src/ui/Composer.tsx:82-120`, `desktop/frontend-next/src/ui/modelmenu.ts:28-66`*

Sources: `desktop/frontend-next/src/ui/Composer.tsx:1-137`, `desktop/frontend-next/src/ui/modelmenu.ts:1-66`

---

## 2. Completion Popup & Slash Arguments

The completion subsystem (`desktop/frontend-next/src/ui/Completion.tsx`) tracks caret positions to supply autocomplete options for file references (`@`), builtins, commands, skills, and MCP prompts `[desktop/frontend-next/src/ui/Completion.tsx:1-36]().

### Heuristics & Execution Flow
- **Trigger Gate**: `mightComplete` evaluates whether text starts with `/` or contains `@`/`#` to avoid unnecessary kernel roundtrips `[desktop/frontend-next/src/ui/Completion.tsx:34-36]()`.
- **Mid-line Slash Extraction**: `midSlash` computes tokens preceding the cursor when a slash appears mid-line, scoping results to valid chip arguments `[desktop/frontend-next/src/ui/Completion.tsx:41-46]()`.
- **State Hook**: `useCompletion` synchronizes active selections, handles keyboard navigation (`move`, `hover`), and decides whether Enter commits completion or triggers message submission `[desktop/frontend-next/src/ui/Completion.tsx:98-181]()`.

Sources: `desktop/frontend-next/src/ui/Completion.tsx:1-181`

---

## 3. Message Queue & Steering

The `Queue` component (`desktop/frontend-next/src/ui/Queue.tsx`) manages items waiting for kernel dispatch or injected as live-turn steer commands `[desktop/frontend-next/src/ui/Queue.tsx:1-49]()`.

### Queue States & Inline Editing
- **State Filtering**: Items where state is `running` or `steer_consumed` are filtered out of the waiting queue view via `taken()` `[desktop/frontend-next/src/ui/Queue.tsx:35-53]()`.
- **Retry Safety**: `RETRY_SAFE` guards against re-sending unapplied steers (`steer_unapplied`), preventing duplicated side effects `[desktop/frontend-next/src/ui/Queue.tsx:44-48]()`.
- **Inline Text Editing**: Un-dispatched items support inline editing via dynamic text areas using `useFitHeight` `[desktop/frontend-next/src/ui/Queue.tsx:110-154]()`.

Sources: `desktop/frontend-next/src/ui/Queue.tsx:1-159`

---

## 4. AskCard, ApprovalCard & UserCard Decision Surfaces

Interactive decision surfaces block or request input from the user during agent execution loops.

### AskCard (`AskCard.tsx`)
`AskCard` manages multi-question interactive inquiries from the agent, supporting single-choice, multi-choice, and custom "Other" options with free-text note fields `[desktop/frontend-next/src/ui/cards/AskCard.tsx:25-51]()`.

### ApprovalCard (`ApprovalCard.tsx`)
`ApprovalCard` gates tool executions, plan exits (`exit_plan_mode`), and write scope extensions (`extend_write_paths`) `[desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:10-22]()`.

```mermaid
graph TD
    KernelApprovalEvent([Kernel Tool Gate Event]) -->|Emits Approval Item| ApprovalCardComp["desktop/frontend-next/src/ui/cards/ApprovalCard.tsx: ApprovalCard()"]
    ApprovalCardComp -->|Maps Reason Code| ReasonMapper["desktop/frontend-next/src/ui/cards/ApprovalCard.tsx: approvalReason()"]
    ApprovalCardComp -->|Triggers Verdict Action| DecideFunc["desktop/frontend-next/src/ui/cards/ApprovalCard.tsx: decide()"]
    DecideFunc -->|Invokes RPC| AgentPortApprove["desktop/frontend-next/port/port.ts: onApprove()"]

    subgraph "Code Entity Space"
        ApprovalCardComp
        ReasonMapper
        DecideFunc
        AgentPortApprove
    end

    Sources: desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:82-122, desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx:21-36
```
*Sources: `desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:82-122`, `desktop/frontend-next/src/ui/cards/PromptCards.interaction.test.tsx:21-36`*

- **Explicit Safety Reasons**: Maps `reasonCode` values (e.g., `dynamic_bash`, `computer_use`) to localized explanations warning users of indirect or high-privilege operations `[desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:27-34]()`.
- **Full Access Escalation**: Requires secondary confirmation before enabling auto-approval bypass modes (`onFullAccess`) `[desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:123-131]()`.

Sources: `desktop/frontend-next/src/ui/cards/AskCard.tsx:1-156`, `desktop/frontend-next/src/ui/cards/ApprovalCard.tsx:1-147`, `desktop/frontend-next/src/ui/cards/UserCard.tsx:1-152`

---

## 5. Rewind Controls & Worktree Setup Chips

The user transcript items and workspace initialization integrate specialized control surfaces.

### Rewind Controls (`UserCard.tsx` & `RewindControl.tsx`)
`UserCard` supports message editing and checkpoint rewinds. When a user modifies a prior turn, `onResend` triggers a state adjustment, dropping subsequent history records `[desktop/frontend-next/src/ui/cards/UserCard.tsx:70-79]()`.

### Worktree Setup Chips & Page
Workspace initialization relies on `useWorktreeSetup` and `WorktreeSetupPage` (`desktop/frontend-next/src/ui/WorktreeSetupPage.tsx`), rendering branch selection chips and tracking setup phases (`prep`, `checkout`, `bind`) before releasing the composer `[desktop/frontend-next/src/ui/Composer.tsx:87-90]()`.

Sources: `desktop/frontend-next/src/ui/cards/UserCard.tsx:31-152`, `desktop/frontend-next/src/ui/Composer.tsx:82-114`

---

## 6. Markdown Rendering Pipeline

The Markdown rendering engine (`desktop/frontend-next/src/ui/Markdown.tsx`) processes untrusted model output using `react-markdown` paired with security sanitization and optional extension plugins `[desktop/frontend-next/src/ui/Markdown.tsx:1-32]()`.

### Pipeline Configuration
- **Sanitization Schema**: Extends `rehype-sanitize` default schemas to allow semantic styling elements (`mark`, `sub`, `sup`, `kbd`) while stripping scripts and unsafe navigators `[desktop/frontend-next/src/ui/Markdown.tsx:11-25]()`.
- **Lazy Plugin Loading**: Dynamically loads plugins like `KaTeX` (`rehype-katex`), syntax highlighters (`rehype-highlight`), and gemoji plugins on-demand `[desktop/frontend-next/src/ui/Markdown.tsx:34-98]()`.
- **Fence Balancing**: Automatically appends closing fences to streaming markdown blocks lacking termination, preventing syntax bleeding across render cycles `[desktop/frontend-next/src/ui/Markdown.tsx:100-106]()`.

Sources: `desktop/frontend-next/src/ui/Markdown.tsx:1-158`, `desktop/frontend-next/package.json:1-60`

---

