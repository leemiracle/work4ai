<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · page 5 Trail Cloud: Brains, Learnings and Sync · fetched 2026-11-19 -->

# Trail Cloud: Brains, Learnings and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/brain/autopush.ts](src/brain/autopush.ts)
- [src/brain/claude-md.ts](src/brain/claude-md.ts)
- [src/brain/context-files.ts](src/brain/context-files.ts)
- [src/brain/link.ts](src/brain/link.ts)
- [src/brain/pull.ts](src/brain/pull.ts)
- [src/brain/signup.ts](src/brain/signup.ts)
- [src/brain/watch-trail.ts](src/brain/watch-trail.ts)
- [test/brain-signup.test.ts](test/brain-signup.test.ts)
- [test/brain-trail-watch.test.ts](test/brain-trail-watch.test.ts)

</details>



## Purpose and Scope
This section covers the team memory layer of `graft`, connecting local deterministic code graphs to remote cloud "brains" hosted on Trail (`https://app.trailhq.com` and `https://agents.nanonets.com`) [src/brain/signup.ts:35](), [src/brain/link.ts:21](). Trail Cloud aggregates rules mined from repository history, developer notes, cross-repository workspaces, and synchronized agent instruction files (`CLAUDE.md`, Cursor rules, skills). 

As a parent page, this section provides a high-level architectural overview. Detailed mechanics are delegated to the child pages:
- [Brain Linking and Signup Handoff](#5.1)
- [Push, Pull and Watch](#5.2)
- [Notes, Learnings and Workspaces](#5.3)

---

## 5.1. Brain Linking and Signup Handoff

When a developer runs `graft trail push` on an unlinked repository, `graft` initiates an in-terminal signup flow rather than failing [src/brain/signup.ts:10-15](). It binds a temporary loopback HTTP server to `127.0.0.1` on an OS-assigned port [src/brain/signup.ts:17,88-137](), opens the browser to Trail's onboarding flow carrying the repository name and callback port [src/brain/signup.ts:10-13,74-84](), and listens for a cryptographically secure state-checked callback containing the `brainId` and read token [src/brain/signup.ts:17-20,109-132]().

Once received, credentials are persisted locally in the git-ignored `.graft/config.json` via `writeLink()` [src/brain/link.ts:77-99](), and rule sets are cached locally at `brain-rules.json` to ensure `graft ask` operations never block on network I/O [src/brain/link.ts:4-8,107-117](). Rules are fetched periodically governed by strict TTLs (`RULES_TTL_MS` and `EMPTY_RULES_TTL_MS`) [src/brain/link.ts:24-36]().

### Diagram: Brain Signup and Loopback Handoff

```mermaid
graph TD
    UserCLI["CLI Command: graft trail push"] --> StartHandoff["src/brain/signup.ts:startHandoff()"]
    StartHandoff --> LocalServer["Loopback HTTP Server (127.0.0.1:0)"]
    StartHandoff --> Browser["Browser: app.trailhq.com/get-started"]
    Browser --> Auth["Trail Auth0 / Brain Creation"]
    Auth --> Callback["HTTP GET /graft/callback?state=&brain=&token="]
    Callback --> LocalServer
    LocalServer --> ValidateState["src/brain/signup.ts:sameState()"]
    ValidateState --> WriteLink["src/brain/link.ts:writeLink()"]
    WriteLink --> ConfigStorage[".graft/config.json"]
```

*Sources: [src/brain/signup.ts:1-161](), [src/brain/link.ts:1-99]()*

For details, see [Brain Linking and Signup Handoff](#5.1).

---

## 5.2. Push, Pull and Watch

The synchronization subsystem bridges local worktrees with remote Trail brains through three primary verbs: push, pull, and watch.

- **Push**: `graft trail push` uploads repository digests and history extracts to the Trail backend to mine architectural rules and context updates.
- **Pull**: `graft trail pull` updates local agent instruction files. It coordinates root `CLAUDE.md` updates [src/brain/claude-md.ts:1-16]() with broader context file synchronization (`AGENTS.md`, folder `CLAUDE.md`, Cursor rules, and Claude skills) [src/brain/context-files.ts:1-15](), ensuring only files read by active agents (`readByWired`) are modified [src/brain/context-files.ts:79-84]().
- **Watch**: `graft trail watch` and its underlying snapshot readers (`readTrailSnapshot`) poll Trail asynchronously to report pending suggestions or settled accepted changes without blocking interactive sessions [src/brain/watch-trail.ts:1-124](). Background updates are safely managed via daily automated pushes (`graft trail autopush`) [src/brain/autopush.ts:1-33]().

### Diagram: Pull and Synchronization Architecture

```mermaid
graph TD
    PullCLI["CLI Command: graft trail pull"] --> GatherPull["src/brain/pull.ts:gatherPull()"]
    GatherPull --> FetchClaude["src/brain/claude-md.ts:fetchAcceptedChanges()"]
    GatherPull --> FetchContext["src/brain/context-files.ts:fetchContextFiles()"]
    FetchClaude --> ApplyChanges["src/brain/claude-md.ts:applyChanges()"]
    FetchContext --> PlanFiles["src/brain/context-files.ts:planContextFile()"]
    ApplyChanges --> Disk["Local Filesystem"]
    PlanFiles --> Disk
    GatherPull --> MarkApplied["src/brain/claude-md.ts:markApplied()"]
```

*Sources: [src/brain/pull.ts:1-158](), [src/brain/claude-md.ts:1-73](), [src/brain/context-files.ts:1-117](), [src/brain/watch-trail.ts:101-124]() *

For details, see [Push, Pull and Watch](#5.2).

---

## 5.3. Notes, Learnings and Workspaces

Beyond structured rules and prompt instruction files, Trail Cloud manages unstructured team knowledge and multi-repository workspaces. 

- **Notes & Learnings (`src/notes`)**: Manages ask-notes, branch-specific context, cold-start facts, git metadata history (`git-facts`), repository trails, and session-cost metrics.
- **Workspace Sync (`src/cloud`)**: Handles cross-repository workspace synchronization, proactive team nudges, and skill folding.
- **Multi-Repo Workflows**: Enables CLI utilities to query and traverse knowledge graphs spanning multiple organizational repositories simultaneously.

### Diagram: Notes and Workspace State Integration

```mermaid
graph TD
    UserQuery["Coding Agent Query / graft ask"] --> NotesLayer["src/notes:ask-notes"]
    NotesLayer --> GitFacts["src/notes:git-facts"]
    NotesLayer --> SessionCost["src/notes:session-cost"]
    WorkspaceSync["src/cloud:workspace-sync"] --> CrossRepo["Multi-Repo Workspaces"]
    CrossRepo --> SkillFolding["src/skills:folding"]
```

*Sources: [src/brain/link.ts:39-48](), [src/brain/watch-trail.ts:30-54]()*

For details, see [Notes, Learnings and Workspaces](#5.3).

---

