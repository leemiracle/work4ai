<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Git Actions Control · fetched 2026-11-19 -->

# Git Actions Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/src/components/DiffPanelShell.tsx](apps/web/src/components/DiffPanelShell.tsx)
- [apps/web/src/components/GitActionsControl.logic.test.ts](apps/web/src/components/GitActionsControl.logic.test.ts)
- [apps/web/src/components/GitActionsControl.logic.ts](apps/web/src/components/GitActionsControl.logic.ts)
- [apps/web/src/components/GitActionsControl.tsx](apps/web/src/components/GitActionsControl.tsx)
- [apps/web/src/components/ProjectScriptsControl.tsx](apps/web/src/components/ProjectScriptsControl.tsx)
- [apps/web/src/components/RightPanelSheet.browser.test.tsx](apps/web/src/components/RightPanelSheet.browser.test.tsx)
- [apps/web/src/components/RightPanelSheet.tsx](apps/web/src/components/RightPanelSheet.tsx)
- [apps/web/src/components/ui/alert-dialog.tsx](apps/web/src/components/ui/alert-dialog.tsx)
- [apps/web/src/components/ui/command.tsx](apps/web/src/components/ui/command.tsx)
- [apps/web/src/components/ui/dialog.tsx](apps/web/src/components/ui/dialog.tsx)
- [apps/web/src/components/ui/sheet.tsx](apps/web/src/components/ui/sheet.tsx)
- [apps/web/src/components/ui/skeleton.tsx](apps/web/src/components/ui/skeleton.tsx)
- [apps/web/src/components/ui/toast.tsx](apps/web/src/components/ui/toast.tsx)
- [apps/web/src/components/ui/toastHelpers.ts](apps/web/src/components/ui/toastHelpers.ts)
- [apps/web/src/rightPanelLayout.ts](apps/web/src/rightPanelLayout.ts)
- [packages/client-runtime/src/state/git.ts](packages/client-runtime/src/state/git.ts)
- [packages/client-runtime/src/state/gitActions.ts](packages/client-runtime/src/state/gitActions.ts)
- [packages/client-runtime/src/state/vcs.test.ts](packages/client-runtime/src/state/vcs.test.ts)
- [packages/client-runtime/src/state/vcs.ts](packages/client-runtime/src/state/vcs.ts)

</details>



## Purpose and Scope

The `GitActionsControl` component facilitates advanced Git operations directly within the application's header interface, offering intelligent quick actions (`resolveQuickAction`), contextual menus (`buildMenuItems`), and workflows encompassing file selection, default branch protection, and stacked Git operations (`useGitStackedAction`) with progress and toast notifications [apps/web/src/components/GitActionsControl.tsx:1-129]().

Sources: [apps/web/src/components/GitActionsControl.tsx:1-129]()

---

## Component Architecture & Data Flow

`GitActionsControl` is a composite React component melding UI controls, internal state, and custom hooks interfacing with backend VCS services [apps/web/src/components/GitActionsControl.tsx:83-100](). 

The mapping between natural language requirements and concrete code entities across the frontend component space, logic layers, and backend contracts is illustrated below.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["QuickActionResolver"]
        NL2["MenuBuilder"]
        NL3["ActionExecutor"]
    end
    
    subgraph "CodeEntitySpace"
        CE1["resolveQuickAction apps/web/src/components/GitActionsControl.logic.ts"]
        CE2["buildMenuItems apps/web/src/components/GitActionsControl.logic.ts"]
        CE3["useGitStackedAction apps/web/src/state/sourceControlActions.ts"]
    end
    
    subgraph "BackendContractSpace"
        BC1["client.vcs.onStatus"]
        BC2["client.git.runStackedAction"]
    end
    
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE3 --> BC2
```

Sources: [apps/web/src/components/GitActionsControl.tsx:83-100](), [apps/web/src/components/GitActionsControl.logic.ts:64-113]()

---

## Quick Action Resolution

The quick action button dynamically adjusts its label, icon, and enabled state based on the current `VcsStatusResult` and running operations via `resolveQuickAction` [apps/web/src/components/GitActionsControl.logic.ts:158-224]().

### Decision Matrix

| Repository State | Selected Quick Action | Code Symbol / Action Kind |
|------------------|-----------------------|---------------------------|
| Dirty working tree, no open PR | Commit, push & PR | `commit_push_pr` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Dirty working tree, open PR exists | Commit & push | `commit_push` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Clean, ahead of remote, no open PR | Push & create PR | `create_pr` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Clean, ahead, open PR present | Push | `push` [apps/web/src/components/GitActionsControl.logic.ts:1-212]() |
| Clean but behind remote branch | Pull | `run_pull` [apps/web/src/components/GitActionsControl.logic.ts:32-38]() |

Sources: [apps/web/src/components/GitActionsControl.logic.ts:158-224]()

---

## Menu Actions and Terminology

Dropdown menu items are generated using `buildMenuItems`, incorporating change request terminology resolved by `changeRequestTerminologyFor` [apps/web/src/components/GitActionsControl.logic.ts:108-115]().

### Menu Item Definition

```mermaid
graph TD
    StatusInput["VcsStatusResult"] --> BuildMenu["buildMenuItems apps/web/src/components/GitActionsControl.logic.ts"]
    BuildMenu --> Terminology["changeRequestTerminologyFor"]
    Terminology --> Items["GitActionMenuItem[]"]
    Items --> Commit["CommitItem"]
    Items --> Push["PushItem"]
    Items --> PR["CreatePRItem"]
```

Sources: [apps/web/src/components/GitActionsControl.logic.ts:108-115](), [apps/web/src/components/GitActionsControl.logic.ts:116-175]()

---

## Commit Workflow and File Selection

Initiating a commit opens a dialog where changed files can be filtered via `filePaths` in stacked actions [apps/web/src/components/GitActionsControl.tsx:1-129](). The selection of files for tracking and inclusion is processed safely against server contracts [apps/web/src/components/GitActionsControl.tsx:144-151]().

Sources: [apps/web/src/components/GitActionsControl.tsx:1-151]()

---

## Stacked Action Execution and Progress Feedback

Long-running actions stream update events [apps/web/src/components/GitActionsControl.tsx:88-94](). Progress is presented to the user via toasts managed by `toastManager` [apps/web/src/components/ui/toast.tsx:105]() and `resolveGitActionProgressPresentation` [apps/web/src/components/GitActionsControl.logic.ts:61-91](). The `formatGitActionElapsed` function [apps/web/src/components/GitActionsControl.logic.ts:93-106]() formats elapsed durations for progress displays.

```mermaid
graph TD
    subgraph "UIComponentLayer"
        GAC["GitActionsControl apps/web/src/components/GitActionsControl.tsx"]
    end
    subgraph "ActionHookLayer"
        UGA["useGitStackedAction apps/web/src/state/sourceControlActions.ts"]
    end
    subgraph "PresentationLogicLayer"
        GAP["resolveGitActionProgressPresentation apps/web/src/components/GitActionsControl.logic.ts"]
        FGE["formatGitActionElapsed apps/web/src/components/GitActionsControl.logic.ts"]
    end
    subgraph "NotificationLayer"
        TM["toastManager apps/web/src/components/ui/toast.tsx"]
    end
    GAC --> UGA
    UGA --> GAP
    GAC --> FGE
    GAP --> TM
    FGE --> TM
```

Sources: [apps/web/src/components/GitActionsControl.tsx:88-94](), [apps/web/src/components/GitActionsControl.logic.ts:61-106](), [apps/web/src/components/ui/toast.tsx:105]()

---

## Default Branch Protection

Protected branch behavior is governed by `requiresDefaultBranchConfirmation` and `resolveDefaultBranchActionDialogCopy` [apps/web/src/components/GitActionsControl.tsx:54-56](). These utilities determine if confirmation prompts are required before mutating default branches.

Sources: [apps/web/src/components/GitActionsControl.tsx:54-56](), [apps/web/src/components/GitActionsControl.logic.ts:17-20]()

---

## Service Contracts

Type safety across VCS boundaries is enforced using shared schemas and type definitions imported directly from contracts [apps/web/src/components/GitActionsControl.tsx:3-21]().

Sources: [apps/web/src/components/GitActionsControl.tsx:3-21]()

---

