<!-- source: DeepWiki mcp.deepwiki.com · repo yc-software/qm · page 12 Private Fork Workflow · fetched 2026-11-13 -->

# Private Fork Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [adrs/.gitkeep](adrs/.gitkeep)

</details>



QM is designed to be customized by organizations while maintaining a strict boundary between the shared **core** and organization-specific **layers**. A **private fork** is a standalone private repository that begins as a clone of `qm`, where all customizations are confined to the `deploy/layers/<org>/` directory [README.md:125-132](). This model allows engineers and agents to read the entire codebase together while keeping proprietary logic private and the core byte-identical to upstream.

This page provides a high-level overview of how to maintain this fork using specialized agent skills and Git strategies.

### The Fork Model and Layer Boundary

The primary rule of a private fork is the **layer boundary**. Every file outside of `deploy/layers/<org>/` is considered core (including `src/`, `plugins/`, `cli/`, `docs/`, and CI configurations) and should remain identical to the upstream repository at `yc-software/qm` [.claude/skills/update-qm/SKILL.md:8-12]().

#### Forking Strategy
A private fork should be created as a plain clone, not via GitHub's fork button. This ensures:
1. The repository can be made private even if the upstream is public [README.md:149-151]().
2. The object networks remain disconnected, preventing organization commits from being fetchable by SHA from the public repository [README.md:151-153]().

### Workflow Integration

The following diagram illustrates the relationship between the private fork, the upstream repository, and the specialized skills used to manage them.

**Private Fork Synchronization Architecture**
```mermaid
graph TD
  subgraph Upstream ["Upstream"]
    U_Main["main"]
  end

  subgraph Fork ["Private Fork"]
    F_Main["main"]
    F_Layer["deploy/layers/org"]
    F_Core["Core Files"]
    SyncBranch["sync-upstream"]
    TopicBranch["topic-branch"]
  end

  U_Main -- "update-qm" --> SyncBranch
  SyncBranch -- "PR" --> F_Main
  
  F_Main -- "upstream-pr" --> TopicBranch
  TopicBranch -- "PR" --> U_Main

  style F_Layer stroke-dasharray:5,5
```
Sources: [.claude/skills/update-qm/SKILL.md:8-17](), [.claude/skills/upstream-pr/SKILL.md:8-20]()

### Key Skills

#### update-qm: Syncing from Upstream
The `update-qm` skill is used to pull the latest features and fixes from the upstream core into the private fork. It follows a merge-never-rebase policy to preserve the fork's published history [.claude/skills/update-qm/SKILL.md:36-39]().

*   **Conflict Resolution:** Conflicts are only expected if the private fork has improperly edited core files. The resolution process involves moving those customizations into the organization's layer or preparing an upstream contribution [.claude/skills/update-qm/SKILL.md:59-67]().
*   **Verification:** The skill mandates running `npm run typecheck`, `npm test`, and `cli/bin/qm.ts check` to ensure compatibility with new deployment contract versions [.claude/skills/update-qm/SKILL.md:80-93]().

For details, see [update-qm: Syncing from Upstream](#12.1).

#### upstream-pr: Contributing Back to Upstream
When a fix or generic capability is developed within a private fork, the `upstream-pr` skill manages the process of contributing it back to the core while preventing Data Loss Prevention (DLP) leaks.

*   **Scrubbing Process:** The skill performs a multi-stage audit, scanning for organization identifiers, internal paths, and unauthorized binaries [.claude/skills/upstream-pr/SKILL.md:76-84]().
*   **Clean History:** It enforces cutting branches directly from `upstream/main` and cherry-picking specific commits to ensure no organizational history is leaked [.claude/skills/upstream-pr/SKILL.md:53-70]().

For details, see [upstream-pr: Contributing Back to Upstream](#12.2).

### Technical Constraints and Safety

To maintain the integrity of the private fork, several operations are strictly prohibited to avoid repository divergence or accidental exposure.

| Action | Risk |
| :--- | :--- |
| `git push --mirror` | Deletes organization-specific branches in the destination [.claude/skills/update-qm/SKILL.md:125-127](). |
| `git rebase main` | Rewrites history, breaking clones and deployment tracking [.claude/skills/update-qm/SKILL.md:38-39](). |
| Deleting upstream sides of conflicts | Silently diverges core, leading to larger conflicts later [.claude/skills/update-qm/SKILL.md:132-134](). |
| Using `gh` without `--repo` | May target the upstream repository for PRs or issue edits [.claude/skills/update-qm/SKILL.md:107-110](). |

**Code Entity to System Mapping**
```mermaid
graph LR
  subgraph CLI ["CLI Tooling"]
    QM_CLI["cli/bin/qm.ts"]
  end

  subgraph Skill ["Skill Definitions"]
    UpdateSkill[".claude/skills/update-qm/SKILL.md"]
    UpstreamSkill[".claude/skills/upstream-pr/SKILL.md"]
  end

  subgraph Config ["Contract & Config"]
    LayerConfig["deploy/layers/org/qm.config.jsonc"]
    LayerReadme["deploy/layers/README.md"]
  end

  UpdateSkill -- "Validates via" --> QM_CLI
  QM_CLI -- "Checks" --> LayerConfig
  UpstreamSkill -- "Defines boundary by" --> LayerReadme
```
Sources: [.claude/skills/update-qm/SKILL.md:87-93](), [.claude/skills/upstream-pr/SKILL.md:19-20]()

### Child Pages
- [update-qm: Syncing from Upstream](#12.1)
- [upstream-pr: Contributing Back to Upstream](#12.2)

---

