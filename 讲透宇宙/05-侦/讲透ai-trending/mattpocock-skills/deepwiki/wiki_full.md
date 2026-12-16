# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [GLOSSARY.md](GLOSSARY.md)
- [README.md](README.md)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)
- [skills/productivity/README.md](skills/productivity/README.md)

</details>



## Purpose and Scope

The `mattpocock/skills` repository is a collection of Markdown-based, modular capabilities for coding agents, including Claude Code, Codex, and GitHub Copilot. Its stated aim is to provide small, adaptable skills that work with different models, rather than a monolithic framework that owns the whole development process. [README.md:11-19]()

This page introduces the repository’s skill buckets and composable approach. For installation instructions, see [Getting Started and Installation](#1.1). For maintainer conventions and release details, see [Repository Conventions and Release Pipeline](#1.2).

Sources: [README.md:11-19]()

## Skill Taxonomy and Buckets

Skills are grouped into repository buckets. The `engineering/` bucket covers code work, while `productivity/` contains general workflow tools. `in-progress/` holds public beta skills that are excluded from the plugin and top-level README until they graduate; the repository also has `misc/` and `deprecated/` buckets. [skills/engineering/README.md:1-3](), [skills/productivity/README.md:1-3](), [skills/in-progress/README.md:1-5]()

| Bucket | High-level role |
|---|---|
| `engineering/` | Skills for code work. [skills/engineering/README.md:1-3]() |
| `productivity/` | General workflow tools that are not code-specific. [skills/productivity/README.md:1-3]() |
| `in-progress/` | Public beta skills, excluded from the plugin and top-level README until they graduate. [skills/in-progress/README.md:1-5]() |
| `misc/` | A repository bucket for miscellaneous skills. |
| `deprecated/` | A repository bucket for deprecated skills. |

Sources: [skills/engineering/README.md:1-3](), [skills/productivity/README.md:1-3](), [skills/in-progress/README.md:1-5]()

## Composable Skills over Monolithic Workflows

The repository favors small skills that can be adapted and combined over a single framework that prescribes an entire process. Its engineering skills include steps for clarifying intent, producing specifications and tickets, implementing work, and testing it; `ask-matt` describes how these skills fit into larger flows. [README.md:17-19](), [skills/engineering/README.md:9-18](), [skills/engineering/ask-matt/SKILL.md:13-34]()

### Skill Execution Pipeline

This example connects a natural-language goal to named skill files and an implementation practice. The sequence is illustrative; the repository describes flows as paths through skills, rather than requiring every task to follow one fixed pipeline. [skills/engineering/ask-matt/SKILL.md:13-34]()

```mermaid
---
title: "NaturalLanguageToSkillFiles"
---
graph LR
    UserIntent["User intent"] --> AskMatt["ask-matt"]
    AskMatt --> Grill["grill-with-docs"]
    Grill --> ToSpec["to-spec"]
    ToSpec --> ToTickets["to-tickets"]
    ToTickets --> Implement["implement"]
    Implement --> TDD["tdd"]
    TDD --> CodeChange["Code change"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:13-34](), [skills/engineering/README.md:9-18]()

### Language to Entity Mapping

The repository’s shared vocabulary can connect domain language to concrete documents and skills. For example, the README describes using `GLOSSARY.md` to capture a project’s terms, and the engineering index identifies `domain-modeling` as a skill that builds and sharpens that domain model. [README.md:136-156](), [skills/engineering/README.md:30]()

```mermaid
---
title: "DomainLanguageToRepositoryEntities"
---
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        DomainTerms["Project domain terms"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Glossary["GLOSSARY.md"]
        DomainModeling["skills/engineering/domain-modeling/SKILL.md"]
        GrillWithDocs["skills/engineering/grill-with-docs/SKILL.md"]
        ADRs["ADRs"]
    end
    DomainTerms --> Glossary
    Glossary --> DomainModeling
    DomainModeling --> GrillWithDocs
    GrillWithDocs --> ADRs
```

Sources: [README.md:136-156](), [skills/engineering/README.md:10,30]()

### Child Pages

The child pages explain how to consume the skills and how the repository is maintained:

- **[Getting Started and Installation](#1.1)** — Claude Code plugin installation, `npx skills@latest add mattpocock/skills`, per-skill beta installation, and local symlink workflows.
- **[Repository Conventions and Release Pipeline](#1.2)** — Maintainer rules, documentation standards, decision records, and the changesets and release pipeline.

Sources: [README.md:25-29](), [README.md:89-99](), [skills/in-progress/README.md:3-9]()

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/adr/0002-ship-as-a-claude-code-plugin.md](.agents/adr/0002-ship-as-a-claude-code-plugin.md)
- [.agents/install-block.md](.agents/install-block.md)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.out-of-scope/setup-skill-verify-mode.md](.out-of-scope/setup-skill-verify-mode.md)
- [README.md](README.md)
- [scripts/link-skills.sh](scripts/link-skills.sh)
- [scripts/list-skills.sh](scripts/list-skills.sh)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)

</details>



## Purpose and Scope

This page explains how to install and consume the skills using managed agent plugins, the `skills.sh` installer, individual skill installs for in-progress betas, or a maintainer-only local symlink workflow. The plugin and `skills.sh` routes are mutually exclusive: choose one per agent to avoid installing every skill twice [.agents/install-block.md:119-121](). The symlink script is for repository maintainers, not a supported installer [scripts/link-skills.sh:4-6]().

Sources: [.agents/install-block.md:119-121](), [scripts/link-skills.sh:4-6]()

## Installation Routes and Managed Plugin Systems

The repository supports managed plugin installations that update without requiring a user to run an update command, as well as `skills.sh` installs that copy editable files and require manual updates [.agents/install-block.md:5-18](). The Claude Code plugin manifest lists explicit skill-directory paths, allowing the plugin to select the promoted skills from the bucketed repository layout [.agents/adr/0002-ship-as-a-claude-code-plugin.md:7-11](). The repository marketplace manifest identifies `mattpocock-skills` and points its plugin source at the repository root [.claude-plugin/marketplace.json:1-12]().

**Diagram: Installation choices mapped to repository entities**

```mermaid
graph TD
    "ClaudeCodeInstall"["claude plugin install mattpocock-skills@claude-plugins-official"] --> "PluginManifest"[".claude-plugin/plugin.json"]
    "CodexMarketplace"["codex plugin marketplace add mattpocock/skills"] --> "MarketplaceManifest"[".claude-plugin/marketplace.json"]
    "SkillsShInstall"["npx skills@latest add mattpocock/skills"] --> "SkillsDirectories"["skills/"]
    "PluginManifest" --> "PromotedSkills"["Promoted skill paths"]
    "MarketplaceManifest" --> "PluginSource"["source: ./"]
```

Sources: [.agents/install-block.md:24-47](), [.claude-plugin/plugin.json:21-49](), [.claude-plugin/marketplace.json:8-12]()

### Agent-Specific Installation Commands

The canonical install instructions distinguish managed routes from manual-update routes. The table summarizes the supported route and update behavior listed in `.agents/install-block.md` [.agents/install-block.md:5-18]().

| Agent | Route | Update behavior |
|---|---|---|
| Claude Code | `@claude-plugins-official` | Updates itself by default [.agents/install-block.md:11-14]() |
| Codex | `@mattpocock` marketplace | Updates itself at startup by default [.agents/install-block.md:13-14]() |
| GitHub Copilot CLI | `@mattpocock` marketplace | Updates itself after a one-time `autoUpdate: true` opt-in [.agents/install-block.md:15]() |
| VS Code | Chat: Install Plugin From Source | Updates daily by default [.agents/install-block.md:16]() |
| Gemini CLI | `gemini skills install` | Copies skills; rerun the install commands to update [.agents/install-block.md:17](), [.agents/install-block.md:74-87]() |
| Other agents or editable files | `skills.sh` | Manual updates; run `npx skills@latest update` and rerun `add` to pick up new skills [.agents/install-block.md:18](), [.agents/install-block.md:89-101]() |

- **Claude Code:** Install the plugin from the official marketplace. It updates itself by default [.agents/install-block.md:24-34]().

  `claude plugin install mattpocock-skills@claude-plugins-official`

- **Codex:** Add the repository marketplace, then install `mattpocock-skills` from it. The managed route updates at startup [.agents/install-block.md:36-47]().

  `codex plugin marketplace add mattpocock/skills`  
  `codex plugin add mattpocock-skills@mattpocock`

- **GitHub Copilot CLI:** Add the marketplace and install the plugin. For automatic updates, add the documented `extraKnownMarketplaces` entry with `autoUpdate: true` to `~/.copilot/settings.json` [.agents/install-block.md:49-68](). **VS Code:** Run **Chat: Install Plugin From Source** and enter the repository source; the documented route updates daily [.agents/install-block.md:70]().
- **Gemini CLI:** Install the `engineering` and `productivity` buckets separately. Rerun both commands to update [.agents/install-block.md:74-87]().
- **Other agents or editable files:** Use `skills.sh`; specify an agent with `-a`, or omit it to choose interactively. When prompted to select skills, include `setup-matt-pocock-skills` [.agents/install-block.md:89-101]().

Sources: [.agents/install-block.md:5-18](), [.agents/install-block.md:24-101]()

## Per-Skill Installs and In-Progress Betas

Use the single-skill form of `skills.sh` when installing an individual skill. The canonical commands install or update a named skill [.agents/install-block.md:103-117]().

- Install: `npx skills@latest add mattpocock/skills --skill=<name>` [.agents/install-block.md:105-109]()
- Update: `npx skills@latest update <name>` [.agents/install-block.md:111-115]()

The `in-progress/` bucket is public for beta feedback, but its skills are excluded from the plugin and top-level README until they graduate to a stable bucket. Install one directly by name with the `--skill=<name>` option [skills/in-progress/README.md:1-9](). For example, the README specifies `npx skills@latest add mattpocock/skills --skill=<name>` [skills/in-progress/README.md:5-9]().

The local maintainer symlink workflow differs from these user-facing beta installs: it includes `in-progress/`, while excluding `deprecated/` and `misc/` [scripts/link-skills.sh:18-31]().

Sources: [.agents/install-block.md:103-117](), [skills/in-progress/README.md:1-9](), [scripts/link-skills.sh:18-31]()

## Local Symlink Workflow

`scripts/link-skills.sh` is a development-only maintainer script. It links skill directories from the checkout into `~/.claude/skills` for Claude Code and `~/.agents/skills` for Codex and other Agent Skills-compatible harnesses. Because these are symlinks into the repository, pulling repository changes updates the linked skill files without a separate copy step [scripts/link-skills.sh:4-16]().

**Diagram: `scripts/link-skills.sh` flow mapped to code entities**

```mermaid
graph TD
    "Maintainer"["Run scripts/link-skills.sh"] --> "Repo"["REPO"]
    "Repo" --> "FindSkills"["find REPO/skills -name SKILL.md"]
    "FindSkills" --> "BucketFilters"["Exclude deprecated/ and misc/"]
    "BucketFilters" --> "Destinations"["DESTS: ~/.claude/skills and ~/.agents/skills"]
    "Destinations" --> "SymlinkGuard"["readlink -f DEST"]
    "SymlinkGuard" --> "RepoTargetCheck"{"DEST resolves inside REPO?"}
    "RepoTargetCheck" -->|"Yes"| "Abort"["Exit 1"]
    "RepoTargetCheck" -->|"No"| "LinkSkills"["ln -sfn src target"]
    "LinkSkills" --> "LinkedSkill"["DEST/name → src"]
```

Sources: [scripts/link-skills.sh:8-16](), [scripts/link-skills.sh:18-31](), [scripts/link-skills.sh:33-61]()

### `scripts/link-skills.sh` Implementation

The script resolves the repository root from its own location and declares the two harness skill directories as destinations [scripts/link-skills.sh:15-16](). It discovers `SKILL.md` files under `skills/`, skipping `node_modules`, `deprecated/`, and `misc/`, then records each skill directory’s basename and source path [scripts/link-skills.sh:18-31](). Consequently, `in-progress/` skills are included in this local workflow [scripts/link-skills.sh:18-31]().

For each destination, the script checks whether the destination itself is a symlink that resolves into the repository. If it is, the script reports an error and exits rather than creating per-skill links inside the repository’s own `skills/` tree [scripts/link-skills.sh:33-46](). Otherwise, it creates the destination directory, removes an existing target only if that target is a non-symlink, and creates or replaces the skill symlink with `ln -sfn` [scripts/link-skills.sh:48-61]().

Sources: [scripts/link-skills.sh:15-31](), [scripts/link-skills.sh:33-61]()

### `scripts/list-skills.sh` Utility

`scripts/list-skills.sh` resolves the repository root, changes to that directory, and prints the paths of discovered `SKILL.md` files in sorted order. Its `find` expression excludes `node_modules`; unlike `scripts/link-skills.sh`, it does not filter out particular skill buckets [scripts/list-skills.sh:1-7]().

Sources: [scripts/list-skills.sh:1-7]()

---

# Page: Repository Conventions and Release Pipeline

# Repository Conventions and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/adr/0001-explicit-setup-pointer-only-for-hard-dependencies.md](.agents/adr/0001-explicit-setup-pointer-only-for-hard-dependencies.md)
- [.agents/writing-docs.md](.agents/writing-docs.md)
- [.changeset/README.md](.changeset/README.md)
- [.changeset/config.json](.changeset/config.json)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/idea.yml](.github/ISSUE_TEMPLATE/idea.yml)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [.github/workflows/needs-info.yml](.github/workflows/needs-info.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/triage-label.yml](.github/workflows/triage-label.yml)
- [.gitignore](.gitignore)
- [.out-of-scope/frozen-misc-skills.md](.out-of-scope/frozen-misc-skills.md)
- [.out-of-scope/harness-name-collisions.md](.out-of-scope/harness-name-collisions.md)
- [.out-of-scope/mainstream-issue-trackers-only.md](.out-of-scope/mainstream-issue-trackers-only.md)
- [.out-of-scope/native-question-tool.md](.out-of-scope/native-question-tool.md)
- [.out-of-scope/new-skills.md](.out-of-scope/new-skills.md)
- [.out-of-scope/subagent-recursion.md](.out-of-scope/subagent-recursion.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [SCOPE.md](SCOPE.md)
- [docs/engineering/resolving-merge-conflicts.md](docs/engineering/resolving-merge-conflicts.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/check-frontmatter.mjs](scripts/check-frontmatter.mjs)
- [scripts/sync-plugin-version.mjs](scripts/sync-plugin-version.mjs)

</details>



## Purpose and scope

This page documents maintainer conventions for bucket membership, manifests, routing, and human-facing docs, along with the repository’s decision records, issue intake, local skill linking, and Changesets-based release process. [CLAUDE.md:1-25](), [.agents/writing-docs.md:1-19](), [.github/workflows/release.yml:1-37]()

Sources: [CLAUDE.md:1-25](), [.agents/writing-docs.md:1-19](), [.github/workflows/release.yml:1-37]()

## Repository Conventions

The repository uses bucket membership to determine which skills are promoted and shipped. Maintainers must keep bucket contents consistent with the README, plugin manifest, and docs rules. [CLAUDE.md:1-17]()

Sources: [CLAUDE.md:1-17]()

### Skill Buckets and Promotion

Skills are organized under `skills/` into five buckets. `engineering/` is for daily code work, `productivity/` for daily non-code workflow tools, `misc/` for rarely used skills that are not promoted, `in-progress/` for public beta skills seeking feedback that are not shipped in the plugin, and `deprecated/` for skills no longer used. [CLAUDE.md:1-7]()

The promoted buckets are `engineering/` and `productivity/`. Every skill in either bucket must be listed in the top-level `README.md` and in the `skills` array of `.claude-plugin/plugin.json`. Skills in `misc/`, `in-progress/`, and `deprecated/` must appear in neither place. [CLAUDE.md:9-9]()

Each skill listed in the top-level README must link its name to its `SKILL.md`. Each bucket has its own README listing every skill with a one-line description and a link to its `SKILL.md`. The promoted bucket READMEs and top-level README group entries by invocation mode; non-promoted bucket READMEs use a flat list. [CLAUDE.md:13-15]()

| Bucket | Promotion status | Top-level README and plugin manifest | Human-facing docs |
| --- | --- | --- | --- |
| `engineering/` | Promoted | Required | Required |
| `productivity/` | Promoted | Required | Required |
| `misc/` | Not promoted | Excluded | None |
| `in-progress/` | Not promoted | Excluded | None |
| `deprecated/` | Not promoted | Excluded | None |

The README, plugin manifest, and docs requirements are stated in `CLAUDE.md`; the docs standard confirms that only the two promoted buckets receive docs pages. [CLAUDE.md:9-17](), [.agents/writing-docs.md:1-7]()

Sources: [CLAUDE.md:1-17](), [.agents/writing-docs.md:1-7]()

### Manifest, Router, and Documentation Synchronization

Changes to a skill can affect multiple repository artifacts. Maintainers should treat these artifacts as a consistency set rather than updating only the skill file. [CLAUDE.md:9-23]()

- **Plugin manifest:** `.claude-plugin/plugin.json` contains the promoted set shipped by the Claude Code plugin. The repository’s marketplace is `.claude-plugin/marketplace.json`. Run `claude plugin validate . --strict` after changing either manifest. [CLAUDE.md:9-11]()
- **README indexes:** Keep top-level and bucket README entries consistent with the skill files and promotion rules. Names link to each skill’s `SKILL.md`; promoted bucket READMEs and the top-level README separate user-invoked and model-invoked skills. [CLAUDE.md:9-15]()
- **`ask-matt` router:** `ask-matt` maps user-reachable skills and their relationships. Whenever a user-reachable skill is added, renamed, removed, or changes how it fits into a flow, re-read and update `skills/engineering/ask-matt/SKILL.md`. Otherwise the router can omit a new skill or route to a stale one. [CLAUDE.md:21-21]()
- **Docs:** Add or re-sync the human-facing page when a promoted skill is added, renamed, or changes behaviour. The docs tree mirrors the `engineering/` and `productivity/` skill folders. [CLAUDE.md:17-17](), [.agents/writing-docs.md:3-7]()
- **Local links:** Run `scripts/link-skills.sh` to (re)link skills outside `deprecated/` and `misc/` into the local harness skill directories. Re-run it after adding, removing, or renaming a skill. [CLAUDE.md:23-23]()

**Title for diagram: Natural Language Rules and Code Entity Synchronization**

```mermaid
graph TD
    CLAUDE["CLAUDE.md"] -->|"promotion and sync rules"| PLUGIN[".claude-plugin/plugin.json"]
    CLAUDE -->|"router update rule"| ROUTER["skills/engineering/ask-matt/SKILL.md"]
    CLAUDE -->|"docs update rule"| WRITING[".agents/writing-docs.md"]
    PLUGIN -->|"promoted skill set"| SKILL["skills/engineering/<skill>/SKILL.md"]
    SKILL -->|"human-facing counterpart"| DOCS["docs/engineering/<skill>.md"]
    SKILL -->|"indexed by name"| README["README.md"]
    WRITING -->|"page requirements"| DOCS
    ROUTER -->|"maps user-reachable skills"| SKILL
```

Sources: [CLAUDE.md:9-23](), [.agents/writing-docs.md:3-17]()

### Prose Standard: No Em-Dashes

The repository forbids em-dashes in prose. The rule applies to `SKILL.md` files, docs, README files, `CHANGELOG.md`, ADRs, changesets, and code comments. Rewrite the sentence using punctuation or a conjunction that fits its meaning; do not replace the character mechanically. [CLAUDE.md:25-25]()

Sources: [CLAUDE.md:25-25]()

## Documentation Authoring Standard

`.agents/writing-docs.md` defines the authoring standard for human-facing pages for promoted skills. A docs page orients a reader to one skill and its place in the wider system; it is not a copy of `SKILL.md`. [CLAUDE.md:17-17](), [.agents/writing-docs.md:3-7]()

- **Location and publication:** Pages live at `docs/<bucket>/<skill-name>.md`. The published slug is `skills-<skill-name>` regardless of bucket. Links must be absolute because repository-relative links do not work after publication. [CLAUDE.md:17-17](), [.agents/writing-docs.md:3-11]()
- **Page shape:** The fixed frame includes `What it does`, `When to reach for it`, and `Where it fits`. The standard also calls for `Common questions` and `It's working if`. `Prerequisites` and free-form sections are included only when useful for the particular skill. [ .agents/writing-docs.md:13-17]()
- **What it does:** Write one or two plain-language paragraphs, starting with the skill’s job and stating its defining constraint. [ .agents/writing-docs.md:23-26]()
- **When to reach for it:** Explain invocation mode and the trigger boundary, including a sibling skill where that distinction helps the reader choose. [ .agents/writing-docs.md:27-33]()
- **Common questions:** Find real questions before writing this section. The standard identifies the personal wiki, repository issues, and `CHANGELOG.md` as sources, and says to keep the question count honest to the evidence. [ .agents/writing-docs.md:44-56]()
- **Archived pages:** If a promoted skill is removed outright, keep its page and open it with an archived notice naming the removal version and any replacement. A skill that is not promoted does not receive a docs page. [CLAUDE.md:17-17](), [.agents/writing-docs.md:3-9]()

The docs page has no H1 because the published page derives its title from the slug. The page must not duplicate install commands, which are supplied by the site’s install widget. [.agents/writing-docs.md:11-19]()

Sources: [CLAUDE.md:17-17](), [.agents/writing-docs.md:3-19](), [.agents/writing-docs.md:23-56]()

## Architectural Decision Records and Out-of-Scope Decisions

Decision records make repository choices and boundaries explicit. `.agents/adr/` contains ADRs, including the decision to ship as a Claude Code plugin and the decision about when setup pointers are warranted. [CLAUDE.md:11-11](), [.agents/adr/0001-explicit-setup-pointer-only-for-hard-dependencies.md:1-1]()

The `.out-of-scope/` directory records rejected concepts and the reasons for rejecting them. `SCOPE.md` directs contributors to review these records before filing an issue. Examples include frozen misc skills, new skills, question limits, subagent recursion, and the restriction to mainstream issue tracker integrations. [SCOPE.md:20-31]()

The issue tracker boundary is concrete: `setup-matt-pocock-skills` supports GitHub through `gh`, GitLab through `glab`, and local Markdown issues under `.scratch/`. Other trackers are out of scope for first-class templates because each backend adds CLI and maintenance surface. The setup skill can instead record an “Other” workflow as prose in the user’s `docs/agents/issue-tracker.md`. [.out-of-scope/mainstream-issue-trackers-only.md:1-17]()

Sources: [CLAUDE.md:11-11](), [SCOPE.md:20-31](), [.out-of-scope/mainstream-issue-trackers-only.md:1-17](), [.agents/adr/0001-explicit-setup-pointer-only-for-hard-dependencies.md:1-1]()

## GitHub Issue Templates and Workflows

Issue forms distinguish bug reports from proposed changes and direct questions to GitHub Discussions. Blank issues are disabled. The configuration points questions to Q&A, new-skill ideas and donations to Ideas, and scope questions to `SCOPE.md`. [.github/ISSUE_TEMPLATE/config.yml:1-14]()

- **Bug reports:** `.github/ISSUE_TEMPLATE/bug.yml` asks for the skill, version or commit, harness and version, model and effort, reproduction, and expected behaviour. It requests one problem per issue and a duplicate search. It also directs installer problems with `npx skills` elsewhere and notes that bugs in `skills/misc/` are not fixed. [.github/ISSUE_TEMPLATE/bug.yml:1-10](), [.github/ISSUE_TEMPLATE/bug.yml:11-62]()
- **Ideas and feedback:** `.github/ISSUE_TEMPLATE/idea.yml` is for a change to an existing skill grounded in a real failure. The form asks the reporter to check `SCOPE.md` and `.out-of-scope/`, identify the skill, describe what went wrong, and propose the smallest fix. It states that new skills are not accepted and misc skills are frozen. [.github/ISSUE_TEMPLATE/idea.yml:1-45]()
- **Scope bar:** An idea stays open only if it describes an observed failure in a real session and fits the repository’s philosophy. Hypothetical improvements, config options, harness-specific branches, and personal workflow changes do not meet that bar. [SCOPE.md:5-12]()
- **Triage policy:** Issues that cannot yet be judged receive one round of questions and the `needs-info` label; without a reply in 14 days, they are closed. Rejections close as “not planned.” [SCOPE.md:33-35]()

Sources: [.github/ISSUE_TEMPLATE/config.yml:1-14](), [.github/ISSUE_TEMPLATE/bug.yml:1-62](), [.github/ISSUE_TEMPLATE/idea.yml:1-45](), [SCOPE.md:5-12](), [SCOPE.md:33-35]()

## Release Pipeline and Local Linking

Local skill linking makes repository skills available to harnesses through symlinks. The release workflow uses Changesets to prepare version updates on `main`, and the package scripts synchronize the plugin version with the package version. [CLAUDE.md:23-23](), [package.json:11-15](), [.github/workflows/release.yml:1-37]()

Sources: [CLAUDE.md:23-23](), [package.json:11-15](), [.github/workflows/release.yml:1-37]()

### Local Skill Linking

Run `scripts/link-skills.sh` to link skills outside `deprecated/` and `misc/` into `~/.claude/skills` and `~/.agents/skills`. The links point into the repository, so changes pulled into the checkout are reflected by the local installs. Re-run the script after adding, removing, or renaming a skill. [CLAUDE.md:23-23]()

Sources: [CLAUDE.md:23-23](), [scripts/link-skills.sh:1-62]()

### Automated Release Workflow

The root `package.json` defines the release-related scripts: `changeset` invokes Changesets, `version` runs `changeset version` followed by `node scripts/sync-plugin-version.mjs`, and `check-plugin-version` runs the sync script with `--check`. [package.json:11-15]()

The GitHub Actions release workflow runs on pushes to `main`. It checks out the repository, sets up Node.js 22, installs dependencies with `npm ci`, and invokes `changesets/action@v1`. The action uses `npm run version` for versioning and `npx changeset tag` as its publish command, with the commit and pull request titled `chore: version skills`. [.github/workflows/release.yml:1-37]()

**Title for diagram: Changesets Release and Plugin Version Synchronization**

```mermaid
graph TD
    PUSH["Push to main"] --> RELEASE[".github/workflows/release.yml"]
    RELEASE --> INSTALL["npm ci"]
    INSTALL --> ACTION["changesets/action@v1"]
    ACTION --> VERSION["npm run version"]
    VERSION --> CHANGESET["changeset version"]
    CHANGESET --> SYNC["scripts/sync-plugin-version.mjs"]
    SYNC --> PACKAGE["package.json version"]
    SYNC --> PLUGIN[".claude-plugin/plugin.json version"]
    ACTION --> PR["chore: version skills pull request"]
    ACTION --> TAG["npx changeset tag"]
```

Sources: [.github/workflows/release.yml:1-37](), [package.json:11-15](), [scripts/sync-plugin-version.mjs:1-41]()

In operational order:

1. A push to `main` starts the release workflow. [.github/workflows/release.yml:3-6]()
2. The workflow installs dependencies and runs the Changesets action. [.github/workflows/release.yml:18-30]()
3. The action invokes `npm run version`, which runs `changeset version` and then `scripts/sync-plugin-version.mjs`. [.github/workflows/release.yml:29-33](), [package.json:11-14]()
4. The sync script uses the package version to keep the plugin manifest version aligned. The `check-plugin-version` script provides a check-mode entry point. [scripts/sync-plugin-version.mjs:1-41](), [package.json:13-15]()
5. The workflow configures the action to create a version pull request and use `npx changeset tag` as its publish command. [.github/workflows/release.yml:29-37]()

Sources: [.github/workflows/release.yml:3-37](), [package.json:11-15](), [scripts/sync-plugin-version.mjs:1-41]()

---

# Page: Skills Framework

# Skills Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/writing-docs.md](.agents/writing-docs.md)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/engineering/resolving-merge-conflicts.md](docs/engineering/resolving-merge-conflicts.md)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)

</details>



## Purpose and Scope

Skills are modular capabilities for coding agents, organized under `skills/` in buckets such as `engineering/`, `productivity/`, `misc/`, `in-progress/`, and `deprecated/`. The repository distinguishes the promoted `engineering/` and `productivity/` buckets from the others, which are not included in the default plugin distribution [CLAUDE.md:1-10](). Skills are intended to be small, adaptable, and composable rather than a single workflow that takes control of the process [README.md:15-19]().

This page gives a high-level view of skill structure, discovery, invocation, and distribution. For details, see the child pages:

- [Skill Invocation Model](#2.1) — User-invoked and model-invoked skills, their metadata, and invocation rules.
- [Plugin Manifest and Deployment](#2.2) — Plugin manifests, distribution buckets, and local skill linking.
- [Writing Skills and Docs for Agents](#2.3) — Agent-facing skill guidance and human-facing documentation.
- [Ask-Matt Router, Flows and Phase Boundaries](#2.4) — The router’s role in connecting skills to workflows.

Sources: [CLAUDE.md:1-10](), [README.md:15-19]()

---

## Skill Directory Structure

A skill is organized around a `SKILL.md` file. The repository’s invocation conventions use its frontmatter, while Codex-specific invocation policy is configured in `agents/openai.yaml` [CLAUDE.md:19-20](), [skills/engineering/README.md:5-8](). Skills may also have supporting material; for example, the `writing-for-agents` skill is associated with `SKILL-MECHANICS.md` in the child-page scope. Supporting files provide detail without changing the skill’s role as the main entry point.

Title: Skill Materials and Agent Metadata

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        USER["User or agent needs a capability"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DIR["skills/engineering/"]
        ENTRY["SKILL.md"]
        FRONTMATTER["SKILL.md frontmatter"]
        POLICY["agents/openai.yaml"]
        REFS["Reference files"]
    end

    USER --> DIR
    DIR --> ENTRY
    ENTRY --> FRONTMATTER
    ENTRY --> POLICY
    ENTRY --> REFS
```

Sources: [CLAUDE.md:19-20](), [skills/engineering/README.md:5-8](), [.agents/writing-docs.md:1-7]()

| Material | Role |
|---|---|
| `SKILL.md` | Skill entry point, including invocation-related frontmatter conventions [CLAUDE.md:19-21](). |
| `agents/openai.yaml` | Codex invocation policy can be expressed with `policy.allow_implicit_invocation` [CLAUDE.md:19](). |
| Reference files | Additional skill-specific guidance; their use depends on the skill. The repository’s documentation standard distinguishes the skill from its human-facing docs page [ .agents/writing-docs.md:1-5 ](). |

Sources: [CLAUDE.md:19-21](), [.agents/writing-docs.md:1-5]()

---

## Skill Selection and Discovery

Skills are divided into user-invoked and model-invoked groups. User-invoked skills are reachable only when explicitly requested by the human; model-invoked skills can be selected by the agent when a task fits. The repository documents this distinction in its skill indexes and requires corresponding invocation metadata [CLAUDE.md:15-20](), [skills/engineering/README.md:5-8,21-24]().

Title: Natural-Language Request to Skill Entry Point

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        REQUEST["User describes a task"]
        TRIGGER["Skill description and trigger conventions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        INDEX["skills/engineering/README.md"]
        ROUTER["skills/engineering/ask-matt/SKILL.md"]
        TARGET["skills/engineering/diagnosing-bugs/SKILL.md"]
    end

    REQUEST --> TRIGGER
    TRIGGER --> INDEX
    INDEX --> ROUTER
    ROUTER --> TARGET
```

Sources: [skills/engineering/README.md:5-32](), [CLAUDE.md:19-21]()

The `ask-matt` skill is the router for user-reachable skills and their relationships. Its map must stay aligned with additions, removals, renames, and changes to how skills fit into the flows [CLAUDE.md:21](). For details on routing and workflow boundaries, see [Ask-Matt Router, Flows and Phase Boundaries](#2.4).

Title: Router and Promoted Skill Distribution

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HUMAN["Human asks which skill or flow fits"]
        ROUTING["Router maps the request"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ASK["skills/engineering/ask-matt/SKILL.md"]
        MANIFEST[".claude-plugin/plugin.json"]
        ENGINEERING["skills/engineering/"]
        PRODUCTIVITY["skills/productivity/"]
    end

    HUMAN --> ROUTING
    ROUTING --> ASK
    ASK --> ENGINEERING
    ASK --> PRODUCTIVITY
    MANIFEST --> ENGINEERING
    MANIFEST --> PRODUCTIVITY
```

Sources: [CLAUDE.md:9,21](), [skills/engineering/README.md:9-34](), [.claude-plugin/plugin.json:21-49]()

---

## Invocation Model and Routing

The two invocation modes are governed by metadata: user-invoked skills use `disable-model-invocation: true` and `policy.allow_implicit_invocation: false`; model-invoked skills are reachable by the model or the user [CLAUDE.md:19](). The engineering index describes the user-invoked set as reachable only when typed, and the model-invoked set as model- or user-reachable [skills/engineering/README.md:5-8,21-24]().

For details on invocation hierarchies, trigger conventions, and which skills may invoke one another, see [Skill Invocation Model](#2.1). For details on the router and workflow relationships, see [Ask-Matt Router, Flows and Phase Boundaries](#2.4).

Sources: [CLAUDE.md:19-21](), [skills/engineering/README.md:5-24]()

---

## Distribution and Deployment

The Claude Code plugin ships the promoted skills from `engineering/` and `productivity/`; the manifest lists those skills explicitly. The repository’s rules exclude `misc/`, `in-progress/`, and `deprecated/` skills from the plugin set and the top-level README [CLAUDE.md:9-10](), [.claude-plugin/plugin.json:21-49](). In-progress skills are public betas, but must be installed individually rather than through the plugin [skills/in-progress/README.md:1-9]().

For details on manifests, marketplace configuration, and local linking, see [Plugin Manifest and Deployment](#2.2).

Sources: [CLAUDE.md:9-11](), [.claude-plugin/plugin.json:21-49](), [skills/in-progress/README.md:1-9]()

---

# Page: Skill Invocation Model

# Skill Invocation Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/invocation.md](.agents/invocation.md)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [AGENTS.md](AGENTS.md)
- [package-lock.json](package-lock.json)
- [scripts/check-frontmatter.mjs](scripts/check-frontmatter.mjs)
- [skills/engineering/ask-matt/agents/openai.yaml](skills/engineering/ask-matt/agents/openai.yaml)
- [skills/engineering/grill-with-docs/SKILL.md](skills/engineering/grill-with-docs/SKILL.md)
- [skills/engineering/triage/SKILL.md](skills/engineering/triage/SKILL.md)

</details>



## Purpose and Scope

This page describes how skills are classified by who can invoke them, how the repository represents that distinction for Claude Code and Codex, and how skills are allowed to call one another. The repository’s invocation guidance applies across its `SKILL.md` files and requires the two harnesses to agree on whether a skill is user-invoked or model-invoked. [.agents/invocation.md:3-10]()

Sources: [.agents/invocation.md:3-10]()

---

## Invocation Taxonomy

The invocation distinction is about who can reach a skill: the human alone, or the human and the model. A skill’s `description` should match its audience and invocation mode. [.agents/invocation.md:3-6]()

### User-Invoked Skills

A user-invoked skill is reachable only when the human types its name. It is not available for another skill or the model to invoke. [.agents/invocation.md:5,8-9]()

- **Claude Code frontmatter:** Set `disable-model-invocation: true`. [.agents/invocation.md:5]()
- **Codex policy:** Set `policy.allow_implicit_invocation: false` in the skill’s `agents/openai.yaml`. [.agents/invocation.md:5,10]()
- **Description:** Write a concise, human-facing summary for someone browsing slash commands. Omit trigger lists such as “Use when the user says…”. [.agents/invocation.md:5]()

### Model-Invoked Skills

A model-invoked skill is reachable by either the model or the human. This is the default when the skill omits `disable-model-invocation` and the `policy` block from `agents/openai.yaml`. [.agents/invocation.md:6]()

- **Description:** Keep model-facing trigger phrasing, such as “Use when the user wants…”, “mentions…”, or “asks for…”, to help the model decide when the skill applies. [.agents/invocation.md:6]()
- **Selection test:** Ask whether the model could usefully reach for the skill autonomously. Reuse alone is not a reason to make a skill model-invoked. [.agents/invocation.md:6]()

Sources: [.agents/invocation.md:3-6]()

---

## Implementation and Data Flow

Invocation mode is expressed in each skill’s `SKILL.md` frontmatter and its companion `agents/openai.yaml`. The repository guidance specifies matching settings across Claude Code and Codex; it does not describe these settings as inputs to a plugin-manifest generation step. [.agents/invocation.md:5-10]()

**Diagram: Natural-language requests and invocation metadata**

```mermaid
graph TD
    subgraph "Natural Language Space"
        HUMAN["Human types skill name"]
        REQUEST["User describes a task"]
        CLAUDE["Claude Code"]
        CODEX["Codex"]
        TOOL["Skill tool"]
    end

    subgraph "Code Entity Space"
        GUARD["disable-model-invocation: true"]
        POLICY["policy.allow_implicit_invocation: false"]
        USER_SKILL["skills/engineering/grill-with-docs/SKILL.md"]
        MODEL_SKILL["model-invoked skill SKILL.md"]
        OPENAI["agents/openai.yaml"]
        GUIDANCE[".agents/invocation.md"]
    end

    GUIDANCE -->|"specifies Claude Code setting"| GUARD
    GUIDANCE -->|"specifies Codex setting"| POLICY
    GUARD --> USER_SKILL
    POLICY --> OPENAI
    HUMAN -->|"explicit user invocation"| CLAUDE
    HUMAN -->|"explicit user invocation"| CODEX
    REQUEST -->|"autonomous selection allowed by default"| CLAUDE
    REQUEST -->|"autonomous selection allowed by default"| CODEX
    CLAUDE -->|"may invoke when eligible"| MODEL_SKILL
    CODEX -->|"may invoke when eligible"| MODEL_SKILL
    CLAUDE -->|"human-invoked skill can call eligible dependencies"| TOOL
    TOOL --> MODEL_SKILL
```

The diagram shows the documented configuration and invocation relationships: the user-invocation guards are specified separately for Claude Code and Codex, and a user-invoked skill can use the Skill tool to call a model-invoked dependency. [.agents/invocation.md:5-10,14-22]()

Sources: [.agents/invocation.md:5-10,14-22](), [skills/engineering/grill-with-docs/SKILL.md:1-7]()

---

## Dependency Rules and Tool Invocation

Skill dependencies are operative instructions to invoke another skill. The repository convention is to name the **Skill tool** and the target skill, rather than relying on cross-folder file links or a bare slash-command mention. [.agents/invocation.md:14-18]()

### The Invocation Invariants

1. A user-invoked skill may invoke a **model-invoked** skill. [.agents/invocation.md:8]()
2. A user-invoked skill cannot invoke another **user-invoked** skill. This applies even when naming the target to the Skill tool. [.agents/invocation.md:8,22]()
3. A model-invoked skill cannot invoke a **user-invoked** skill. If a workflow depends on one, instruct the human to run it. [.agents/invocation.md:22]()

### Calling Convention

- State the dependency as an explicit instruction to call the Skill tool with the named skill. Do not substitute a deep `../other-skill/FILE.md` reference or a bare `/skill` mention for an operative invocation. Naming the tool makes the intended invocation explicit and avoids assuming a particular harness’s slash-command syntax. [.agents/invocation.md:16]()
- The Skill tool takes one skill per call. If a step needs two skills, instruct the agent to make two calls. [.agents/invocation.md:20]()
- A user-invoked skill cannot be reached by another skill. For a prerequisite such as `setup-matt-pocock-skills`, instruct the human to run the command rather than telling the agent to invoke it with the Skill tool. [.agents/invocation.md:22]()
- A skill name mentioned for a human to choose from, such as in router prose, is not itself an invocation. The convention applies to operative instructions that tell the agent to run another skill. [.agents/invocation.md:18]()

For example, `grill-with-docs` explicitly instructs the agent to call the Skill tool twice, once for `grilling` and once for `domain-modeling`. [.agents/invocation.md:20](), [skills/engineering/grill-with-docs/SKILL.md:7](). The `triage` skill also calls for the Skill tool twice when grilling is needed. [skills/engineering/triage/SKILL.md:74-76]()

**Diagram: Dependency calls across invocation modes**

```mermaid
graph LR
    subgraph "Natural Language Space"
        HUMAN["Human"]
        USER_COMMAND["Human runs user-invoked skill"]
        INSTRUCTION["Operative instruction"]
        SKILL_TOOL["Skill tool call"]
    end

    subgraph "Code Entity Space"
        GUIDE[".agents/invocation.md"]
        GRILL_DOCS["skills/engineering/grill-with-docs/SKILL.md"]
        TRIAGE["skills/engineering/triage/SKILL.md"]
        MODEL_TARGET["Model-invoked target skill"]
        USER_TARGET["User-invoked target skill"]
    end

    GUIDE -->|"defines call convention"| SKILL_TOOL
    GRILL_DOCS -->|"calls twice: grilling and domain-modeling"| SKILL_TOOL
    TRIAGE -->|"calls twice when grilling is needed"| SKILL_TOOL
    INSTRUCTION --> SKILL_TOOL
    SKILL_TOOL -->|"permitted target"| MODEL_TARGET
    SKILL_TOOL -.->|"forbidden target"| USER_TARGET
    HUMAN --> USER_COMMAND
    USER_COMMAND -->|"may then call model-invoked skill"| SKILL_TOOL
    USER_COMMAND -.->|"must not invoke another user-invoked skill"| USER_TARGET
```

Sources: [.agents/invocation.md:8,14-22](), [skills/engineering/grill-with-docs/SKILL.md:7](), [skills/engineering/triage/SKILL.md:74-76]()

---

## Description Conventions and OpenAI Metadata

Every skill has an `agents/openai.yaml` alongside its `SKILL.md`. The YAML supplies Codex UI metadata, including `interface.display_name` and `interface.short_description`; for a user-invoked skill, it also sets `policy.allow_implicit_invocation: false`. That policy is paired with `disable-model-invocation: true` in the frontmatter. [.agents/invocation.md:5,10]()

| Feature | Model-invoked | User-invoked |
| :--- | :--- | :--- |
| **Who can invoke** | Model or human [.agents/invocation.md:6]() | Human only [.agents/invocation.md:5,8]() |
| **Description audience** | Model; retain rich trigger phrasing [.agents/invocation.md:6]() | Human browsing slash commands; omit trigger lists [.agents/invocation.md:5]() |
| **Claude Code frontmatter** | Omit `disable-model-invocation` [.agents/invocation.md:6]() | Set `disable-model-invocation: true` [.agents/invocation.md:5]() |
| **Codex policy** | Omit the `policy` block [.agents/invocation.md:6]() | Set `policy.allow_implicit_invocation: false` [.agents/invocation.md:5,10]() |

The repository’s `ask-matt` metadata illustrates a Codex UI description and the user-invocation policy setting. [skills/engineering/ask-matt/agents/openai.yaml:1-5]()

**Diagram: Map invocation language to repository configuration**

```mermaid
graph LR
    subgraph "Natural Language Space"
        HUMAN["Human browsing slash commands"]
        MODEL["Model matching a user request"]
        TOOL_CALL["Explicit Skill tool call"]
    end

    subgraph "Code Entity Space"
        INVOCATION[".agents/invocation.md"]
        GRILL_DOCS["skills/engineering/grill-with-docs/SKILL.md"]
        TRIAGE["skills/engineering/triage/SKILL.md"]
        ASK_OPENAI["skills/engineering/ask-matt/agents/openai.yaml"]
        DISABLE["disable-model-invocation: true"]
        ALLOW["policy.allow_implicit_invocation: false"]
        DESCRIPTION["description"]
    end

    INVOCATION -->|"defines mode and description conventions"| DESCRIPTION
    INVOCATION -->|"pairs Claude Code guard with Codex policy"| DISABLE
    INVOCATION -->|"pairs Claude Code guard with Codex policy"| ALLOW
    GRILL_DOCS -->|"contains skill frontmatter"| DESCRIPTION
    ASK_OPENAI -->|"contains Codex metadata and policy"| ALLOW
    HUMAN -->|"reads human-facing summary"| DESCRIPTION
    MODEL -->|"uses rich triggers for eligible skills"| DESCRIPTION
    TRIAGE -->|"operative dependency example"| TOOL_CALL
    GRILL_DOCS -->|"explicitly asks for two calls"| TOOL_CALL
```

Sources: [.agents/invocation.md:5-10,14-20](), [skills/engineering/grill-with-docs/SKILL.md:1-7](), [skills/engineering/triage/SKILL.md:74-76](), [skills/engineering/ask-matt/agents/openai.yaml:1-5]()

---

# Page: Plugin Manifest and Deployment

# Plugin Manifest and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/adr/0002-ship-as-a-claude-code-plugin.md](.agents/adr/0002-ship-as-a-claude-code-plugin.md)
- [.agents/install-block.md](.agents/install-block.md)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [scripts/link-skills.sh](scripts/link-skills.sh)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)

</details>



## Purpose and Scope

This document details the technical infrastructure used to manage, deploy, and validate the skills in this repository. It covers the `.claude-plugin/plugin.json` manifest structure [.claude-plugin/plugin.json:1-50](), the `.claude-plugin/marketplace.json` fallback [.claude-plugin/marketplace.json:1-23](), the promoted versus non-promoted bucket taxonomy [.agents/adr/0002-ship-as-a-claude-code-plugin.md:7-17](), the canonical install block defined in [.agents/install-block.md]() [.agents/install-block.md:1-121](), and the local symlink deployment script `scripts/link-skills.sh` along with its recursion guard and plugin validation mechanics [scripts/link-skills.sh:1-62]().

Sources: [.claude-plugin/plugin.json:1-50](), [.claude-plugin/marketplace.json:1-23](), [scripts/link-skills.sh:1-62](), [.agents/install-block.md:1-121](), [.agents/adr/0002-ship-as-a-claude-code-plugin.md:1-53]()

---

## Plugin Manifests and Marketplace Architecture

The `.claude-plugin/plugin.json` file acts as the central registry for the repository. It defines the active surface area of the toolkit by explicitly listing paths to individual skill directories [`./skills/engineering/...`, `./skills/productivity/...`] [.claude-plugin/plugin.json:21-49](). This manifest allows the repository to function as a native Claude Code plugin, enabling users to subscribe to the skills as a managed, read-only bundle [.agents/adr/0002-ship-as-a-claude-code-plugin.md:3-5]().

### Manifest Schema and Version Synchronization
The manifest contains a JSON object with structural keys including `name` (`mattpocock-skills`) [.claude-plugin/plugin.json:2](), `version` (which tracks `package.json`) [.agents/adr/0002-ship-as-a-claude-code-plugin.md:27-29](), and `skills` (an array of explicit directory strings) [.claude-plugin/plugin.json:21-49](). Version synchronization across the release pipeline is automated by scripts that keep `.claude-plugin/plugin.json` aligned with `package.json` [.agents/adr/0002-ship-as-a-claude-code-plugin.md:27-29]().

### Marketplace Integration
The repository includes `.claude-plugin/marketplace.json` to allow the codebase to function as its own single-plugin marketplace [.claude-plugin/marketplace.json:1-23](). While promoted skills are published through Claude Code's official marketplace (`claude-plugins-official`), `marketplace.json` remains as a fallback mechanism for installing unreleased commits or forks [.agents/adr/0002-ship-as-a-claude-code-plugin.md:30-35]().

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        PLUGIN_JSON[".claude-plugin/plugin.json"]
        MARKETPLACE_JSON[".claude-plugin/marketplace.json"]
        VERSION_SYNC["scripts/sync-plugin-version.mjs"]
    end

    subgraph "Natural_Language_Space"
        RELEASE_PIPELINE["Release Pipeline and Version Bump"]
        CONSUMER_DISTRIBUTION["Consumer Distribution and Marketplace Resolution"]
    end

    VERSION_SYNC -->|"updates version field"| PLUGIN_JSON
    PLUGIN_JSON -->|"defines active plugin surface"| RELEASE_PIPELINE
    MARKETPLACE_JSON -->|"enables local marketplace add"| CONSUMER_DISTRIBUTION
    RELEASE_PIPELINE -->|"publishes plugin release"| CONSUMER_DISTRIBUTION
```

Sources: [.claude-plugin/plugin.json:1-50](), [.claude-plugin/marketplace.json:1-23](), [.agents/adr/0002-ship-as-a-claude-code-plugin.md:1-53]()

---

## Promoted vs Non-Promoted Bucket Taxonomy

Skills are organized into bucket folders under `skills/`. The distinction between promoted and non-promoted buckets controls what ships inside the plugin manifest and local packaging routines [.agents/adr/0002-ship-as-a-claude-code-plugin.md:7-17]().

| Bucket | Purpose | Promotion Status |
| :--- | :--- | :--- |
| `engineering/` | Daily code work | **Promoted** [skills/engineering/README.md:1-34]() |
| `productivity/` | Daily non-code workflow tools | **Promoted** [.claude-plugin/plugin.json:42-48]() |
| `misc/` | Kept around but rarely used | Not Promoted [scripts/link-skills.sh:18-21]() |
| `in-progress/` | Beta: public on purpose, feedback wanted | Not Promoted [skills/in-progress/README.md:1-4]() |
| `deprecated/` | No longer used | Not Promoted [scripts/link-skills.sh:18-21]() |

Every skill in `engineering/` or `productivity/` must have an entry in `.claude-plugin/plugin.json`'s `skills` array [.claude-plugin/plugin.json:21-49](). Skills in `misc/`, `in-progress/`, and `deprecated/` must be excluded from the plugin manifest [.agents/adr/0002-ship-as-a-claude-code-plugin.md:7-17]().

Sources: [.claude-plugin/plugin.json:21-49](), [.agents/adr/0002-ship-as-a-claude-code-plugin.md:7-17](), [skills/in-progress/README.md:1-4](), [scripts/link-skills.sh:18-21]()

---

## Canonical Installation via .agents/install-block.md

Installation instructions across documentation files are standardized through [.agents/install-block.md]() [.agents/install-block.md:1-4](). 

*   **Claude Code Users**: Because `mattpocock-skills` is registered in Claude Code's official marketplace (`claude-plugins-official`), installation is executed via `claude plugin install mattpocock-skills@claude-plugins-official` [.agents/install-block.md:24-34()]. Updates are handled automatically by the host harness [.agents/install-block.md:12-19()].
*   **Codex and Copilot Users**: Users rely on marketplace management commands such as `codex plugin marketplace add mattpocock/skills` [.agents/install-block.md:36-72()].
*   **Other Agents (skills.sh)**: Non-managed harnesses consume skills via `npx skills@latest add mattpocock/skills` [.agents/install-block.md:89-101()].

The plugin subscription model and the editable `skills.sh` approach are mutually exclusive, as installing both duplicates skill execution surfaces [.agents/install-block.md:119-122()].

Sources: [.agents/install-block.md:1-121]()

---

## Local Symlink Deployment and Recursion Guard

For maintainers managing local development workflows, `scripts/link-skills.sh` links repository skills into local agent directories (`~/.claude/skills` and `~/.agents/skills`) [scripts/link-skills.sh:1-16()].

### Script Implementation and Recursion Guard
The script collects all `SKILL.md` files while explicitly filtering out `deprecated/` and `misc/` directories, though `in-progress/` skills are included for active developer feedback [scripts/link-skills.sh:18-31()]. To prevent recursive pollution of the repository working copy when a destination folder is incorrectly symlinked, `scripts/link-skills.sh` runs a safety check using `readlink -f` [scripts/link-skills.sh:37-46()].

```mermaid
graph TD
    subgraph "Code_Entity_Space"
        REPO_VAR["REPO=$(cd dirname $0/.. && pwd)"]
        FIND_EXEC["find $REPO/skills -name SKILL.md -not -path '*deprecated*' -not -path '*misc*'"]
        DEST_CHECK["readlink -f $DEST"]
        MATCH_GUARD{"Resolved path matches REPO?"}
        ERROR_EXIT["exit 1 (error: DEST is a symlink into this repo)"]
        LN_EXEC["ln -sfn $src $target"]
    end

    subgraph "Natural_Language_Space"
        SAFETY_CHECK["Prevent Working Copy Recursion Pollution"]
        TARGET_DESTINATIONS["Link to ~/.claude/skills and ~/.agents/skills"]
    end

    REPO_VAR -->|"sets root context"| FIND_EXEC
    FIND_EXEC -->|"discovers valid skill folders"| DEST_CHECK
    DEST_CHECK -->|"inspects target symlink destination"| MATCH_GUARD
    MATCH_GUARD -->|"Yes"| ERROR_EXIT
    MATCH_GUARD -->|"No"| LN_EXEC
    LN_EXEC --> TARGET_DESTINATIONS
    ERROR_EXIT --> SAFETY_CHECK
```

Sources: [scripts/link-skills.sh:1-62]()

---

## Plugin Validation

Maintainers must validate schema and path integrity by executing `claude plugin validate . --strict` after touching either `.claude-plugin/plugin.json` or `.claude-plugin/marketplace.json` [.agents/adr/0002-ship-as-a-claude-code-plugin.md:11-11](). This validation command checks that every declared skill path resolves correctly to a directory containing a valid `SKILL.md` file, ensuring that the published plugin bundle remains free of broken references or unauthorized non-promoted inclusions.

Sources: [.claude-plugin/plugin.json:1-50](), [.claude-plugin/marketplace.json:1-23](), [.agents/adr/0002-ship-as-a-claude-code-plugin.md:1-53]()

---

# Page: Writing Skills and Docs for Agents

# Writing Skills and Docs for Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/writing-docs.md](.agents/writing-docs.md)
- [.out-of-scope/lazy-load-writing-for-agents.md](.out-of-scope/lazy-load-writing-for-agents.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/engineering/resolving-merge-conflicts.md](docs/engineering/resolving-merge-conflicts.md)
- [docs/productivity/writing-for-agents.md](docs/productivity/writing-for-agents.md)
- [skills/productivity/writing-for-agents/SKILL-MECHANICS.md](skills/productivity/writing-for-agents/SKILL-MECHANICS.md)
- [skills/productivity/writing-for-agents/SKILL.md](skills/productivity/writing-for-agents/SKILL.md)
- [skills/productivity/writing-for-agents/agents/openai.yaml](skills/productivity/writing-for-agents/agents/openai.yaml)

</details>



## Purpose and Scope

This page specifies the mechanics and authoring guidelines implemented by the `writing-for-agents` skill and its companion `skills/productivity/writing-for-agents/SKILL-MECHANICS.md`, as well as the human-facing documentation template enforced by `.agents/writing-docs.md`. It covers information hierarchy, progressive disclosure, leading words, no-op pruning, failure modes, and the management of archived documentation for retired skills.

Sources:
* [skills/productivity/writing-for-agents/SKILL.md:1-8]()
* [.agents/writing-docs.md:1-59]()

---

## Skill Architecture and Invocation Mechanics

The `writing-for-agents` skill governs how instructions are parsed by coding agents, ensuring uniform process execution across sessions [docs/productivity/writing-for-agents.md:3-3](). When authoring skills, the YAML frontmatter in `skills/productivity/writing-for-agents/SKILL.md` and file layout dictate whether a capability operates under model-driven discovery or strict manual invocation [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:5-12]().

### The Two Loads

Authoring decisions constantly balance two fundamental constraints:
*   **Context Load**: The token cost of always-loaded material resident in the agent window, such as skill descriptions in frontmatter or global instructions in `AGENTS.md` or `CLAUDE.md` [skills/productivity/writing-for-agents/SKILL.md:24-24]().
*   **Cognitive Load**: The human cost of tracking which documents exist and when to invoke them [skills/productivity/writing-for-agents/SKILL.md:25-25]().

Sources:
* [skills/productivity/writing-for-agents/SKILL.md:20-28]()

### Invocation Taxonomy

Skills choose between two execution modes via frontmatter flags configured in `skills/productivity/writing-for-agents/SKILL-MECHANICS.md`:

| Invocation Mode | YAML Frontmatter Configuration | Context Load | Cognitive Load | Discoverability |
| :--- | :--- | :--- | :--- | :--- |
| **Model-Invoked** | Omit `disable-model-invocation` (retains `description`) [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:9-9]() | High (description stays in context) [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:9-9]() | Low (agent discovers it) [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:9-9]() | Autonomous & cross-skill invocation [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:9-9]() |
| **User-Invoked** | `disable-model-invocation: true` (description becomes human-facing) [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:10-10]() | Zero (stripped from context) [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:10-10]() | High (human acts as index) [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:10-10]() | Manual invocation only (`/<skill-name>`) [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:10-10]() |

Title: Invocation Taxonomy and Context Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        ModelDiscovery["Model Discovery Trigger"]
        HumanInvocation["Human Manual Invocation"]
    end

    subgraph Code_Entity_Space
        FrontmatterModel["skills/productivity/writing-for-agents/SKILL.md: description field present"]
        FrontmatterUser["skills/productivity/writing-for-agents/SKILL-MECHANICS.md: disable-model-invocation: true"]
        ContextWindow["Agent Context Window: Constant Token Cost"]
        HumanIndex["Human Memory Index: Zero Token Cost"]
    end

    ModelDiscovery --> FrontmatterModel
    FrontmatterModel --> ContextWindow
    HumanInvocation --> FrontmatterUser
    FrontmatterUser --> HumanIndex
```
Sources:
* [skills/productivity/writing-for-agents/SKILL.md:20-28]()
* [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:5-15]()

---

## Information Hierarchy and Progressive Disclosure

Documents are structured into a ranked ladder of accessibility, preventing context bloat while ensuring necessary reference material is retrievable [skills/productivity/writing-for-agents/SKILL.md:29-37]().

1.  **In-file Step**: Ordered executable instructions (`1. Do X`, `2. Then Y`) [skills/productivity/writing-for-agents/SKILL.md:33-33]().
2.  **In-file Reference**: Flat peer sets of rules, definitions, or parameters consulted on demand [skills/productivity/writing-for-agents/SKILL.md:34-34]().
3.  **Disclosed Reference**: Secondary markdown files (such as `skills/productivity/writing-for-agents/SKILL-MECHANICS.md`) reached via context pointers and loaded dynamically [skills/productivity/writing-for-agents/SKILL.md:35-35]().

Title: Information Hierarchy and File Layout Mapping
```mermaid
graph TD
    subgraph Natural_Language_Space
        ExecutionFlow["Agent Execution Flow"]
        OnDemand["On-Demand Consultation"]
        ExternalLoading["External Context Loading"]
    end

    subgraph Code_Entity_Space
        SKILLMarkdown["skills/productivity/writing-for-agents/SKILL.md: Ordered Markdown Steps"]
        InFileRef["skills/productivity/writing-for-agents/SKILL.md: In-File Reference Sections"]
        MechanicsMarkdown["skills/productivity/writing-for-agents/SKILL-MECHANICS.md: Disclosed Reference File"]
    end

    ExecutionFlow --> SKILLMarkdown
    OnDemand --> InFileRef
    ExternalLoading --> MechanicsMarkdown
```
Sources:
* [skills/productivity/writing-for-agents/SKILL.md:29-39]()
* [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:1-4]()

### Co-location and Sprawl Prevention
*   **Co-location**: Keeping definitions, rules, and caveats for a single concept grouped under one heading rather than fragmented across files [skills/productivity/writing-for-agents/SKILL.md:41-41]().
*   **Sprawl**: The failure mode where a document becomes excessively long, thinning attention. Cured by progressive disclosure and branching [skills/productivity/writing-for-agents/SKILL.md:43-43]().

Sources:
* [skills/productivity/writing-for-agents/SKILL.md:40-44]()

---

## Core Levers of Predictability

### Leading Words
A **leading word** is a compact concept existing in model pretraining (such as *tight*, *red*, *tracer bullet*, or *fog of war*) that anchors behavior across execution and invocation pointers in minimal tokens [skills/productivity/writing-for-agents/SKILL.md:63-65]().

### Completion Criteria and Legwork
Every instruction sequence terminates in a completion criterion with two properties:
*   **Clarity**: Binary checkability preventing **premature completion** (stopping before genuine execution is complete) [skills/productivity/writing-for-agents/SKILL.md:47-49]().
*   **Demand**: Exhaustiveness standards that drive internal search and validation (**legwork**) without requiring verbose procedural steps [skills/productivity/writing-for-agents/SKILL.md:50-50]().

### Pruning and No-Op Detection
The primary authoring operation is deletion. A **no-op** instruction explains what the model already knows, consuming context tokens while altering no behavior [docs/productivity/writing-for-agents.md:5-5](). Instructions must be evaluated against duplication, sediment, and sprawl [skills/productivity/writing-for-agents/SKILL.md:30-30]().

Sources:
* [skills/productivity/writing-for-agents/SKILL.md:45-64]()
* [docs/productivity/writing-for-agents.md:5-6]()

---

## Failure Modes and Router Skills

### Common Failure Modes
*   **Premature Completion**: Vague completion thresholds leading to truncated agent runs [skills/productivity/writing-for-agents/SKILL.md:49-49]().
*   **No-op Bloat**: Explanatory text that does not enforce constraints or change control flow [docs/productivity/writing-for-agents.md:5-5]().
*   **Duplication**: Repeating definitions or constraints across multiple sections [skills/productivity/writing-for-agents/SKILL.md:41-41]().

### Router Skills
When user-invoked skills proliferate, a **router skill** (such as [`ask-matt`](./skills/engineering/ask-matt/SKILL.md)) aggregates invocation knowledge into a single user-invoked entry point, reducing human cognitive load without adding persistent context load to autonomous agent turns [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:20-22]().

Sources:
* [skills/productivity/writing-for-agents/SKILL.md:40-70]()
* [skills/productivity/writing-for-agents/SKILL-MECHANICS.md:20-22]()
* [docs/productivity/writing-for-agents.md:5-48]()

---

## Human-Facing Documentation Standards

Human-facing documentation pages for promoted skills (published at `https://aihero.dev/skills-<skill-name>`) follow a strict structural template defined in `.agents/writing-docs.md` to minimize cognitive load [.agents/writing-docs.md:3-5]().

### Page Structure and Fixed Sections
*   **Absolute Links**: All hyperlinks use absolute URLs (`https://aihero.dev/skills-<name>` or `https://github.com/mattpocock/skills/...`) [.agents/writing-docs.md:9-9]().
*   **No Install Commands**: Install widgets are rendered automatically by the platform template [.agents/writing-docs.md:19-19]().
*   **What it does**: Concise definition leading with the skill's one-sentence job and defining constraint [.agents/writing-docs.md:23-25]().
*   **When to reach for it**: Explicit invocation mode and trigger boundaries [.agents/writing-docs.md:28-32]().
*   **Common questions**: Real questions sourced from issues, repositories, and changelogs, ordered by frequency [.agents/writing-docs.md:44-57]().
*   **It's working if**: Observable success criteria [.agents/writing-docs.md:58-58]().

### Archived Pages for Removed Skills
When a promoted skill is removed (such as `docs/engineering/resolving-merge-conflicts.md`), its documentation page is retained as an **archived page** [.agents/writing-docs.md:7-8](). The content remains accessible, prefixed with a blockquote notice specifying the removal version and recommended migration path, preserving URL validity across releases [.agents/writing-docs.md:7-8]().

Sources:
* [.agents/writing-docs.md:1-59]()
* [docs/engineering/resolving-merge-conflicts.md:1-8]()

---

# Page: Ask-Matt Router, Flows and Phase Boundaries

# Ask-Matt Router, Flows and Phase Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/ask-matt.md](docs/engineering/ask-matt.md)
- [skills/engineering/ask-matt/PHASE-BOUNDARIES.md](skills/engineering/ask-matt/PHASE-BOUNDARIES.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/productivity/README.md](skills/productivity/README.md)

</details>



## Purpose and scope

This page explains the `ask-matt` router: how it maps a situation to a workflow, how the main idea-to-ship flow and its on-ramps connect, and how to choose what happens to session context at a phase boundary. The router recommends a next step; it does not run that step. [docs/engineering/ask-matt.md:1-6]()

Sources: [docs/engineering/ask-matt.md:1-6]()

## Overview and Router Mechanics

`ask-matt` is a hand-maintained map of skills in this repository. It takes a natural-language description of the current situation and recommends a skill or sequence, including where human decisions belong. It is not an automated scan of installed skills, and it does not route to skills from other authors. [docs/engineering/ask-matt.md:1-6]()

The skill is user-invoked: its frontmatter sets `disable-model-invocation: true`, and the documentation says to invoke it by typing `/ask-matt`. It recommends and stops; the user types the suggested next command. [skills/engineering/ask-matt/SKILL.md:1-5]()[docs/engineering/ask-matt.md:7-10]()

Before describing a skill’s behavior or recommending that a step be skipped, the router instructs the agent to read that skill’s `SKILL.md`; its summaries are for orientation only. This matters because the router’s map is maintained by hand and can lag behind the skills it describes. [skills/engineering/ask-matt/SKILL.md:11]()[docs/engineering/ask-matt.md:49-53]()

The router only knows promoted skills in this repository. It does not install them, and tracker-dependent recommendations such as `/triage`, `/to-spec`, `/to-tickets`, and `/implement` assume that an issue tracker has been configured. [docs/engineering/ask-matt.md:19-23]()

Sources: [skills/engineering/ask-matt/SKILL.md:1-11]()[docs/engineering/ask-matt.md:1-10]()[docs/engineering/ask-matt.md:19-23]()[docs/engineering/ask-matt.md:49-53]()

## The Main Flow: Idea to Ship

The main flow takes an idea through clarification, optional prototyping, planning when needed, implementation, review, and retrospective. It is a path through skills rather than a fixed sequence that every task must follow. [skills/engineering/ask-matt/SKILL.md:13-17]()[docs/engineering/ask-matt.md:25-33]()

**Diagram: Natural-language situations mapped to router skills and code entities**

```mermaid
graph TD
    UserSituation["Idea to build"] --> AskMatt["/ask-matt"]
    AskMatt --> GrillWithDocs["/grill-with-docs"]
    GrillWithDocs --> WorkingDirectory{"Working directory?"}
    WorkingDirectory -->|"No"| GrillMe["/grill-me"]
    WorkingDirectory -->|"Yes"| SettledInConversation{"Can conversation settle every question?"}
    GrillMe --> SettledInConversation
    SettledInConversation -->|"No; runnable answer needed"| HandoffOut["/handoff"]
    HandoffOut --> Prototype["/prototype"]
    Prototype --> HandoffBack["/handoff"]
    HandoffBack --> MainThread["Original idea thread"]
    SettledInConversation -->|"Yes"| MultiSession{"Multi-session build?"}
    MultiSession -->|"Yes"| ToSpec["/to-spec"]
    ToSpec --> ToTickets["/to-tickets"]
    ToTickets --> Implement["/implement per ticket"]
    ToTickets --> ImplementSpec["/implement-spec"]
    MultiSession -->|"No"| ImplementNow["/implement in same context"]
    Implement --> TDD["/tdd"]
    ImplementSpec --> TDD
    ImplementNow --> TDD
    TDD --> CodeReview["/code-review"]
    CodeReview --> PR["/pr"]
    PR --> Retro["/retro"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:13-34]()[docs/engineering/ask-matt.md:25-33]()

1. **Clarify the idea.** In a working directory, start with `/grill-with-docs`, which is stateful and retains what it learns in `GLOSSARY.md` and ADRs. Without a working directory, use `/grill-me` instead. Both use the `/grilling` primitive. [skills/engineering/ask-matt/SKILL.md:19]()

2. **Prototype if discussion cannot settle a question.** If a question needs a runnable answer, such as one about state, business logic, or a UI, use `/handoff` to start a fresh session against the prototype’s directory, run `/prototype`, then use `/handoff` to return what was learned to the original idea thread. [skills/engineering/ask-matt/SKILL.md:20-23]()

3. **Choose whether planning must span sessions.** For a multi-session build, `/to-spec` turns the thread into a specification, then `/to-tickets` splits it into tracer-bullet tickets with blocking edges. Work those tickets individually with `/implement`, clearing context between tickets, or use `/implement-spec` to execute the task graph across its ready frontier and land work on one integration branch. For a build that does not span sessions, use `/implement` in the current context. [skills/engineering/ask-matt/SKILL.md:24-28]()

   On a local tracker, the router describes one ticket file per feature under `.scratch/<feature>/issues/`, worked blockers-first by hand. On a real tracker, blocking edges are native links, so tickets whose blockers are done can be picked up. [skills/engineering/ask-matt/SKILL.md:25-27]()

4. **Build, review, and close.** Implementation is driven by `/tdd` one red-green slice at a time, then closed with `/code-review`, which reviews the diff on Standards and Spec axes. `/implement` runs these per ticket; `/implement-spec` has its implementers drive `/tdd` and runs one review over the integration branch. When the work goes up as a pull request, `/pr` shapes its body. `/retro` closes the loop by examining the session and suggesting improvements to the agent’s environment rather than the code. [skills/engineering/ask-matt/SKILL.md:30-34]()

5. **Preserve context through planning.** The router says to keep grilling, specification, and ticket creation in one unbroken context window, without compacting or clearing before `/to-tickets`. Each `/implement` then starts fresh from its ticket. Run `/retro` in the session it examines, before clearing, or point it at that session’s log afterward. [skills/engineering/ask-matt/SKILL.md:36-38]()

Sources: [skills/engineering/ask-matt/SKILL.md:13-40]()[docs/engineering/ask-matt.md:25-33]()

## On-Ramps

On-ramps begin with a situation that generates work, then merge into the main flow. They are not interchangeable entry points: each addresses a different kind of incoming work. [skills/engineering/ask-matt/SKILL.md:42-54]()[docs/engineering/ask-matt.md:29-33]()

**Diagram: Natural-language on-ramps mapped to code entities and flow handoffs**

```mermaid
graph TD
    IncomingIssues["Bugs or requests from others"] --> Triage["/triage"]
    Triage --> AgentReadyIssues["Agent-ready issues"]
    AgentReadyIssues --> Implement["/implement"]
    ExistingBug["Something is broken"] --> DiagnosingBugs["/diagnosing-bugs"]
    DiagnosingBugs --> TightFeedbackLoop["Reproduce with a command that goes red"]
    TightFeedbackLoop --> RegressionTest["Fix with regression test"]
    RegressionTest --> Retro["/retro"]
    RegressionTest --> ImproveArchitecture["/improve-codebase-architecture when a seam is missing"]
    FoggyLargeEffort["Huge or foggy effort"] --> Wayfinder["/wayfinder"]
    Wayfinder --> DecisionTickets["Decision tickets on issue tracker"]
    DecisionTickets --> MapClears["Map clears"]
    MapClears --> ToSpec["/to-spec"]
    ToSpec --> ToTickets["/to-tickets"]
    ToTickets --> Implement
```

Sources: [skills/engineering/ask-matt/SKILL.md:42-54]()[docs/engineering/ask-matt.md:29-33]()

- **Incoming issues → `/triage`.** Triage moves externally created bugs and feature requests through triage roles to produce agent-ready issues that `/implement` can pick up. Do not triage tickets produced by `/to-tickets`; those are already agent-ready. [skills/engineering/ask-matt/SKILL.md:46-48]()

- **A difficult bug → `/diagnosing-bugs`.** For bugs that resist an initial look, intermittent flakes, or regressions, this route requires a tight feedback loop: one command that already fails on the bug. It then fixes the issue with a regression test. Run `/retro` in the same session after the fix; if the underlying finding is that the code lacks a good seam for a test, the router points to `/improve-codebase-architecture`. [skills/engineering/ask-matt/SKILL.md:50]()

- **A large, foggy effort → `/wayfinder`.** Wayfinder charts a shared map of decision tickets and resolves decisions until the route to the destination becomes clear. It produces decisions rather than deliverables. Once the map clears, hand off to `/to-spec`, then `/to-tickets` and implementation. Do not skip directly to implementation unless the effort turns out to be genuinely small, because doing so discards the map’s linked detail. [skills/engineering/ask-matt/SKILL.md:52-54]()

Sources: [skills/engineering/ask-matt/SKILL.md:42-54]()[docs/engineering/ask-matt.md:29-33]()

## Codebase Health and Standalone Categories

Codebase health is upkeep rather than feature work. `/improve-codebase-architecture` surveys the codebase for deepening opportunities; choosing one generates an idea that can re-enter the main flow at `/grill-with-docs`. The router distinguishes this survey from `/codebase-design`, the place to design a chosen opportunity. [skills/engineering/ask-matt/SKILL.md:56-60]()

The router’s categories also include **standalones**, which sit outside the main flow and are used on their own. The documentation names `/prototype`, `/to-questionnaire`, and a research run as examples. Separately, `/domain-modeling` and `/codebase-design` are described as vocabulary references that run beneath other skills; reach for them directly when terminology, rather than process, is the problem. [docs/engineering/ask-matt.md:25-33]()[skills/engineering/ask-matt/SKILL.md:62-65]()

Sources: [skills/engineering/ask-matt/SKILL.md:56-65]()[docs/engineering/ask-matt.md:25-33]()

## Phase Boundaries and `PHASE-BOUNDARIES.md`

A **phase** is a chunk of work inside a session, such as grilling, implementation, or QA. Its definition is intentionally fuzzy: a phase ends when the work feels done. The decision about context belongs at the boundary between phases, not mid-phase. Mid-phase, continue or split remaining work into subagents; compacting mid-phase risks losing the thread. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:1-5]()

The router points to `skills/engineering/ask-matt/PHASE-BOUNDARIES.md` for the ordered decision tree. At a boundary, apply the questions in order and take the first “yes.” [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:17-21]()

**Diagram: `PHASE-BOUNDARIES.md` decision tree mapped to context actions**

```mermaid
graph TD
    Boundary["PHASE-BOUNDARIES.md phase boundary"]
    Boundary --> ContinueQuestion{"Can next phase use this session as primary source, or fit within smart zone?"}
    ContinueQuestion -->|"Yes"| Continue["Continue in current session"]
    ContinueQuestion -->|"No"| ClearQuestion{"Is all previous context irrelevant?"}
    ClearQuestion -->|"Yes"| Clear["/clear"]
    ClearQuestion -->|"No"| HandoffQuestion{"Must work travel to another harness, directory, colleague, or side task?"}
    HandoffQuestion -->|"Yes"| Handoff["/handoff"]
    HandoffQuestion -->|"No"| SubagentQuestion{"Can task run AFK without steering?"}
    SubagentQuestion -->|"Yes"| Subagent["Subagent"]
    SubagentQuestion -->|"No"| Compact["/compact"]
```

Sources: [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:17-40]()

| Order | Option | Decision rule |
|---:|---|---|
| 1 | **Continue** | Continue if the next phase needs the current phase as a primary source, or if there is enough smart zone for the next phase to fit. This keeps the full session available. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:19-22]() |
| 2 | **`/clear`** | Clear if everything in the session—exploration, decisions, and dead ends—is disposable. Clearing relevant context loses the reasoning behind the work. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:23-25]() |
| 3 | **`/handoff`** | Use handoff only when work must travel: for a new harness, a new directory or repository, a colleague, or a side task forked mid-phase. Its purpose is portability. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:27-34]() |
| 4 | **Subagent** | Delegate when the task is sufficiently scoped to run without the user steering it. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:36]() |
| 5 | **`/compact`** | If none of the earlier options applies, compact. It summarizes context to seed a fresh session, and is the default rather than the first choice. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:38-40]() |

Every option other than **Continue** turns the session as a primary source into a secondary source. A secondary source is lossier but has less noise and more room to move. This is why the decision tree checks first whether continuing is viable. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:42-51]()

Sources: [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:1-5]()[skills/engineering/ask-matt/PHASE-BOUNDARIES.md:17-51]()

## Smart-Zone Context Management

The router describes the smart zone as the approximate window—about 150k tokens on state-of-the-art models—within which the model still reasons sharply. If a session approaches that limit before `/to-tickets`, do not continue with degraded reasoning: compact at the nearest phase boundary and carry on. [skills/engineering/ask-matt/SKILL.md:36-41]()

The phase-boundary guide uses smart-zone capacity as part of its first decision: continue when the next phase fits within the remaining smart zone, unless the next phase needs the current session as a primary source. If neither condition supports continuing, proceed through the remaining ordered choices rather than compacting automatically. [skills/engineering/ask-matt/PHASE-BOUNDARIES.md:19-21]()[skills/engineering/ask-matt/PHASE-BOUNDARIES.md:27-40]()

Sources: [skills/engineering/ask-matt/SKILL.md:36-41]()[skills/engineering/ask-matt/PHASE-BOUNDARIES.md:19-21]()[skills/engineering/ask-matt/PHASE-BOUNDARIES.md:27-40]()

---

# Page: Planning and Specification Skills

# Planning and Specification Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/productivity/grilling.md](docs/productivity/grilling.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/productivity/README.md](skills/productivity/README.md)
- [skills/productivity/grilling/SKILL.md](skills/productivity/grilling/SKILL.md)

</details>



## Purpose and Scope

This section covers the planning skills that turn an idea into agreed written work: interviewing to clarify decisions, mapping large efforts, exploring questions that need a runnable answer, researching open questions, and converting settled thinking into specifications and tickets. The skills fit together as a flow, with different entry points depending on how much uncertainty and scope the work has. [skills/engineering/ask-matt/SKILL.md:13-27]()

For details on each topic, see [The Grilling Primitive](#3.1), [Grill-With-Docs and Grill-Me](#3.2), [Wayfinder: Mapping Large Efforts](#3.3), [To-Spec and To-Tickets](#3.4), [Prototyping](#3.5), and [Research](#3.6).

Sources: [skills/engineering/ask-matt/SKILL.md:13-27]()

---

## Planning Pipeline and Code Entity Mapping

The planning flow connects a natural-language idea to named skills and written artifacts. The paths below show the flow at a high level; for the skill mechanisms and artifacts, see the linked child pages. [skills/engineering/ask-matt/SKILL.md:15-27]()

**Diagram: Planning Flow from Natural Language to Code Entities**

```mermaid
graph TD
    Idea["Loose idea"] --> GrillWithDocs["/grill-with-docs"]
    Idea --> GrillMe["/grill-me"]
    GrillWithDocs --> Grilling["/grilling"]
    GrillMe --> Grilling
    Grilling --> Decisions["Agreed decisions"]
    Decisions --> Wayfinder["/wayfinder"]
    Decisions --> ToSpec["/to-spec"]
    Wayfinder --> ToSpec
    ToSpec --> ToTickets["/to-tickets"]
    ToTickets --> ScratchIssues[".scratch/<feature>/issues/"]
    ToTickets --> Tracker["Issue tracker"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:19-27]()

---

## The Grilling Primitive

`grilling` is the shared interview mechanism for stress-testing a plan, decision, or idea. It models decisions as a design tree and asks questions in rounds: each round covers the current frontier of decisions whose prerequisites are settled. The agent finds facts, including through sub-agents when needed; the user makes decisions. [skills/productivity/grilling/SKILL.md:6-8](), [skills/productivity/grilling/SKILL.md:24-30]()

Questions use `❓` and recommendations use `➡️`; the session should not move to action until the user confirms that the understanding is shared. The primitive is used directly or through wrapper skills such as `grill-with-docs`, `grill-me`, and `wayfinder`. For details, see [The Grilling Primitive](#3.1). [skills/productivity/grilling/SKILL.md:10-30](), [docs/productivity/grilling.md:9-19]()

Sources: [skills/productivity/grilling/SKILL.md:6-30](), [docs/productivity/grilling.md:9-19]()

---

## Grill-With-Docs and Grill-Me

The wrapper choice depends on whether the conversation has a working directory and should leave a persistent record. `grill-with-docs` is the stateful option for work in a repository; `grill-me` provides the interview without that repository-based record. Both use the `grilling` primitive. [skills/engineering/ask-matt/SKILL.md:19-19](), [docs/productivity/grilling.md:13-19]()

For details on vocabulary, ADRs, multi-context repositories, and downstream handoffs, see [Grill-With-Docs and Grill-Me](#3.2).

Sources: [skills/engineering/ask-matt/SKILL.md:19-19](), [docs/productivity/grilling.md:13-19]()

---

## Wayfinder: Mapping Large Efforts

`wayfinder` is an on-ramp for efforts too large or uncertain to hold in one session. It charts a shared map of decision tickets and resolves them to make the route forward clearer. When the map clears, the flow hands off to `/to-spec` rather than directly building from the map. [skills/engineering/ask-matt/SKILL.md:52-54]()

For details on map structure, ticket types, map state, and handoff, see [Wayfinder: Mapping Large Efforts](#3.3).

Sources: [skills/engineering/ask-matt/SKILL.md:52-54]()

---

## Ticket and Specification Mapping to Code Space

The map-to-specification path turns decisions into a buildable plan, then divides that plan into tickets. Local tickets live under `.scratch/<feature>/issues/`; real trackers can represent blocking relationships as native links. [skills/engineering/ask-matt/SKILL.md:25-27]()

**Diagram: Wayfinder and Ticket Pipeline Entities**

```mermaid
graph TD
    DecisionTickets["/wayfinder decision tickets"] --> ToSpec["/to-spec"]
    ToSpec --> Spec["Specification"]
    Spec --> ToTickets["/to-tickets"]
    ToTickets --> LocalIssues[".scratch/<feature>/issues/"]
    ToTickets --> TrackerLinks["Issue tracker blocking links"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:25-27]()

---

## To-Spec and To-Tickets

For multi-session builds, `/to-spec` turns the settled conversation into a specification, and `/to-tickets` splits that work into tracer-bullet tickets with blocking edges. Tickets can be worked individually with `/implement` or as a task graph with `/implement-spec`. [skills/engineering/ask-matt/SKILL.md:24-30]()

For details on specification issues, ticket structure, and local `.scratch/` versus tracker workflows, see [To-Spec and To-Tickets](#3.4).

Sources: [skills/engineering/ask-matt/SKILL.md:24-30]()

---

## Prototyping

When conversation cannot settle a question that needs a runnable answer—such as a question about state, business logic, or a UI—the main flow can detour through `/prototype`. The router describes this as throwaway code, with `/handoff` carrying context into and back out of the prototype work. [skills/engineering/ask-matt/SKILL.md:19-23](), [docs/productivity/grilling.md:13-19]()

For details on prototype branches, walkthroughs, and how findings feed back into planning, see [Prototyping](#3.5).

Sources: [skills/engineering/ask-matt/SKILL.md:19-23](), [docs/productivity/grilling.md:13-19]()

---

## Research

Research is covered as a planning skill alongside wayfinding and prototyping. For details on its delegation model, cited output, shelf-life considerations, and relationship to wayfinder tickets, see [Research](#3.6).

Sources: [skills/engineering/ask-matt/SKILL.md:52-54]()

---

# Page: The Grilling Primitive

# The Grilling Primitive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.out-of-scope/question-limits.md](.out-of-scope/question-limits.md)
- [docs/productivity/grilling.md](docs/productivity/grilling.md)
- [skills/productivity/grilling/SKILL.md](skills/productivity/grilling/SKILL.md)

</details>



## Purpose and scope

`grilling` is the model-invoked interview loop for stress-testing a plan, decision, or idea before acting on it. It organizes decisions into a design tree, asks questions in rounds based on the current frontier, and waits for the user to confirm shared understanding before work proceeds. This page covers the primitive and the skills that wrap it; wrapper-specific workflows are outside its scope. [docs/productivity/grilling.md:1-3]()

Sources: `[docs/productivity/grilling.md:1-3]()`

## Core Concepts: Design Tree, Frontier, and Rounds

The grilling loop is organized around three concepts: a design tree represents the decisions under discussion, the frontier identifies which decisions can be asked about now, and a round asks the current frontier as a group. [docs/productivity/grilling.md:23-25]() The skill’s instructions specify that the user answers before the frontier is recomputed for the next round. [skills/productivity/grilling/SKILL.md:6-8]()

Sources: `[docs/productivity/grilling.md:23-25]()`; `[skills/productivity/grilling/SKILL.md:6-8]()`

### Design Tree

The **design tree** models the subject as decisions with other decisions hanging off them. [docs/productivity/grilling.md:3]() In the skill instructions, each decision branches into the decisions that hang off it. [skills/productivity/grilling/SKILL.md:6]()

Sources: `[docs/productivity/grilling.md:3]()`; `[skills/productivity/grilling/SKILL.md:6]()`

### Frontier

The **frontier** is the set of decisions whose prerequisites are settled; these are the questions the agent can ask without guessing at answers to earlier questions. [docs/productivity/grilling.md:5]() As answers settle decisions, the frontier moves outward and can include newly unblocked questions. [docs/productivity/grilling.md:5]()

The frontier is selected by the agent’s judgment, not computed from an explicit graph. Consequently, the agent can put questions in the same round that should have been separated by a dependency; the user can point this out so the affected branch is reopened in a later round. [docs/productivity/grilling.md:31]()

Sources: `[docs/productivity/grilling.md:5]()`; `[docs/productivity/grilling.md:31]()`

### Rounds

A **round** asks the whole current frontier, then waits for the user’s answers before the next round. [skills/productivity/grilling/SKILL.md:7-8]() Questions that depend on one another belong in different rounds: the dependent question waits until the prerequisite decision is settled. [docs/productivity/grilling.md:5]()

The rounds are therefore neither one-question-at-a-time interviewing nor asking every conceivable question at once. The documented example notes that thirteen questions may take about three rounds, rather than thirteen, when their dependencies allow them to be asked together. [docs/productivity/grilling.md:5]()

Sources: `[skills/productivity/grilling/SKILL.md:7-8]()`; `[docs/productivity/grilling.md:5]()`

### Natural Language Space to Code Entity Space: Grilling Architecture

The concepts in the grilling interview map to the primitive’s skill instructions and its human-facing explanation. The files describe the same design tree, frontier, and rounds in agent-facing and documentation-facing forms. [skills/productivity/grilling/SKILL.md:6-8](); [docs/productivity/grilling.md:3-5]()

**Concepts mapped to repository files**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Tree["Design tree"]
        Frontier["Frontier"]
        Rounds["Rounds"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Skill["skills/productivity/grilling/SKILL.md"]
        Docs["docs/productivity/grilling.md"]
    end
    Tree --> Skill
    Frontier --> Skill
    Rounds --> Skill
    Tree --> Docs
    Frontier --> Docs
    Rounds --> Docs
```

Sources: `[skills/productivity/grilling/SKILL.md:6-8]()`; `[docs/productivity/grilling.md:3-5]()`

## Facts vs. Decisions and Sub-Agent Fact-Finding

The skill distinguishes facts, which the agent should find, from decisions, which belong to the user. [skills/productivity/grilling/SKILL.md:28-30]()

Sources: `[skills/productivity/grilling/SKILL.md:28-30]()`

### Facts

Finding facts is the agent’s job, not the user’s. [skills/productivity/grilling/SKILL.md:28]() When a frontier question needs information from the environment, such as the filesystem or tools, the instructions say to dispatch a sub-agent with a fresh context window to find it. [skills/productivity/grilling/SKILL.md:28]()

Fact-finding does not hold up unrelated questions in the frontier. Questions downstream of an outstanding exploration wait for its result; the rest of the frontier can be asked while the sub-agent is working. [skills/productivity/grilling/SKILL.md:28]()

Sources: `[skills/productivity/grilling/SKILL.md:28]()`

### Decisions

Decisions are the user’s to make: the agent presents them and waits for the user’s answers. [skills/productivity/grilling/SKILL.md:28]() The skill explicitly treats an agent answering its own decisions as a failure of the interview contract. [docs/productivity/grilling.md:29]()

Sources: `[skills/productivity/grilling/SKILL.md:28]()`; `[docs/productivity/grilling.md:29]()`

### Sub-Agent Fact-Finding Execution Flow

The diagram summarizes the stated behavior: environmental facts are delegated, user decisions are presented and awaited, and unresolved fact-finding blocks only dependent questions. [skills/productivity/grilling/SKILL.md:28]()

**Fact-finding and decision flow**

```mermaid
flowchart TD
    Start["Assess frontier question"] --> Type{"Fact or decision?"}
    Type -->|"Fact"| Dispatch["Dispatch sub-agent with fresh context"]
    Dispatch --> Explore["Find environmental fact"]
    Explore --> Report["Return fact"]
    Type -->|"Decision"| Present["Present decision to user"]
    Present --> Wait["Wait for user answer"]
    Report --> Dependency{"Does a question depend on this?"}
    Dependency -->|"Yes"| Unblock["Reassess dependent questions"]
    Dependency -->|"No"| Continue["Continue current frontier"]
    Wait --> Reassess["Recompute frontier after answers"]
    Unblock --> Reassess
    Continue --> Reassess
```

Sources: `[skills/productivity/grilling/SKILL.md:26-28]()`

## Question Formatting and Recommendations

A round uses a consistent question format so users can answer by question number rather than quoting each question. [skills/productivity/grilling/SKILL.md:10-22](); [docs/productivity/grilling.md:27]()

Each question has a `❓` marker, a number and title, and a body that may include multiple paragraphs or choices. The agent’s recommended answer appears on a separate line beginning with `➡️`. Consecutive questions are separated by `---`. [skills/productivity/grilling/SKILL.md:10-22]()

The question should be worded so that answering “yes” accepts the recommended answer. [skills/productivity/grilling/SKILL.md:24]() The documentation notes a known mismatch that can still occur: sometimes the recommendation argues against the question as worded. In that case, the user should answer the recommendation and say so. [docs/productivity/grilling.md:27]()

Sources: `[skills/productivity/grilling/SKILL.md:10-24]()`; `[docs/productivity/grilling.md:27]()`

## Confirmation Gate and Session Completion

An empty frontier means the branches have been visited and no questions remain in the design tree; it does **not** authorize the agent to act. [skills/productivity/grilling/SKILL.md:30]() The agent must wait for the user to confirm that they have reached a shared understanding before acting on the result. [skills/productivity/grilling/SKILL.md:30]()

The documentation warns that some runs may skip this gate, especially on weaker or faster models. It describes explicitly telling the agent not to implement without permission as a reliable safeguard when that happens. [docs/productivity/grilling.md:60-61]()

Sources: `[skills/productivity/grilling/SKILL.md:30]()`; `[docs/productivity/grilling.md:60-61]()`

## Wrapping Skills and Ecosystem Integration

`grilling` is the grilling family’s model-invoked skill; users can type `/grilling`, but the documentation says that it is usually run by a skill the user invoked. [docs/productivity/grilling.md:9-11]() The primitive provides the interview mechanism. Wrappers add workflow context or downstream outputs. [docs/productivity/grilling.md:33-41]()

| Need | Wrapper or entry point |
| --- | --- |
| Plain interview | `/grilling` |
| Interview without a working directory, under a name the agent will not invoke by itself | `grill-me` |
| Interview in a working directory that writes `GLOSSARY.md` and ADRs as it goes | `grill-with-docs` |
| Map an effort too large for one session and run grilling inside decision tickets | `wayfinder` |
| Explore a question that talking cannot settle, such as how something should look or feel | `prototype`, then return to the discussion |
| Add an interview to a custom skill | Invoke `/grilling` from that skill |

These entry points and roles are described in the grilling documentation. [docs/productivity/grilling.md:9-19]()

**Natural Language Space to Code Entity Space: Grilling Wrappers**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Plain["Plain interview"]
        NoDirectory["Interview without working directory"]
        WorkingDirectory["Interview with project documentation"]
        LargeEffort["Large effort mapped into decision tickets"]
        VisualQuestion["Question requiring a prototype"]
        Custom["Custom skill requiring an interview"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        Primitive["skills/productivity/grilling/SKILL.md"]
        GrillMe["grill-me"]
        GrillWithDocs["grill-with-docs"]
        Wayfinder["wayfinder"]
        Prototype["prototype"]
    end
    Plain --> Primitive
    NoDirectory --> GrillMe
    WorkingDirectory --> GrillWithDocs
    LargeEffort --> Wayfinder
    VisualQuestion --> Prototype
    Custom --> Primitive
```

The primitive and wrapper relationships shown here reflect the roles named in the grilling documentation; this diagram does not imply that wrapper implementation files were inspected. [docs/productivity/grilling.md:9-19]()

Sources: `[docs/productivity/grilling.md:9-19]()`

The reference table in the documentation separates the primitive’s responsibility from wrapper-specific guidance: tree and frontier mechanics, rounds, question format, and facts versus decisions belong here; `grill-me` covers session handling, `grill-with-docs` covers what becomes glossary vocabulary or an ADR, and the wrapper pages provide their respective details. [docs/productivity/grilling.md:33-41]()

Sources: `[docs/productivity/grilling.md:33-41]()`

### Sequential Questioning and Question Limits

Round-based questioning is the default, but the documentation describes one-question-at-a-time grilling as a supported preference. A user can add `When grilling, ask one question at a time.` to global `CLAUDE.md` to request it. [docs/productivity/grilling.md:45-52]()

The documentation also says the former `/batch-grill-me` behavior was moved into `grilling`; it is not a separate skill. [docs/productivity/grilling.md:54-55]() Grilling does not enforce a maximum question count. The out-of-scope record rejects a configurable cap or hard ceiling because sessions should continue until branches are resolved; users can instead stop, ask for a summary, or steer the model to wrap up. [.out-of-scope/question-limits.md:1-14]()

Sources: `[docs/productivity/grilling.md:45-55]()`; `[.out-of-scope/question-limits.md:1-14]()`

---

# Page: Grill-With-Docs and Grill-Me

# Grill-With-Docs and Grill-Me

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/invocation.md](.agents/invocation.md)
- [docs/engineering/grill-with-docs.md](docs/engineering/grill-with-docs.md)
- [docs/productivity/grill-me.md](docs/productivity/grill-me.md)
- [skills/engineering/diagnosing-bugs/SKILL.md](skills/engineering/diagnosing-bugs/SKILL.md)
- [skills/engineering/grill-with-docs/SKILL.md](skills/engineering/grill-with-docs/SKILL.md)
- [skills/engineering/tdd/SKILL.md](skills/engineering/tdd/SKILL.md)
- [skills/engineering/triage/SKILL.md](skills/engineering/triage/SKILL.md)
- [skills/productivity/grill-me/SKILL.md](skills/productivity/grill-me/SKILL.md)

</details>



This page covers two core grilling skills: the stateful `grill-with-docs` skill and the stateless `grill-me` skill [docs/engineering/grill-with-docs.md:3-5](), [docs/productivity/grill-me.md:3-5](). Both skills leverage the underlying `grilling` primitive to conduct a structured, round-based interview, but they differ significantly in their statefulness, repository integration, output artifacts, and intended use cases [docs/engineering/grill-with-docs.md:3-5](), [docs/productivity/grill-me.md:71-74]().

Sources: [docs/engineering/grill-with-docs.md:3-5](), [docs/productivity/grill-me.md:3-5]()

## Stateful Grill-With-Docs

The `grill-with-docs` skill is a specialized engineering workflow designed to stress-test implementation plans against a project's existing domain model and architectural history [docs/engineering/grill-with-docs.md:1-3](). It facilitates a relentless interview process where the agent challenges the user's plan to ensure alignment with documented decisions in `GLOSSARY.md` and Architectural Decision Records (ADRs) [docs/engineering/grill-with-docs.md:3-5]().

### Purpose and Scope

The primary goal of `grill-with-docs` is to prevent domain drift and architectural erosion. It is a **stateful** skill [docs/engineering/grill-with-docs.md:5](); while other grilling skills leave the session in the user's head, this one persists resolved terms and decisions directly to disk [docs/engineering/grill-with-docs.md:5]().

The skill's `SKILL.md` acts as a thin delegation wrapper that invokes the Skill tool for both `grilling` and `domain-modeling` [skills/engineering/grill-with-docs/SKILL.md:1-7]():
1. **`grilling`**: Supplies the interview structure, frontier computation, and round-based questioning [docs/engineering/grill-with-docs.md:27]().
2. **`domain-modeling`**: Supplies the writing logic, vocabulary enforcement, and ADR generation rules [docs/engineering/grill-with-docs.md:27]().

Sources: [skills/engineering/grill-with-docs/SKILL.md:1-7](), [docs/engineering/grill-with-docs.md:1-27]()

### When to Reach for It

`grill-with-docs` is explicitly invoked by the user via `/grill-with-docs`, as it has `disable-model-invocation: true` set in its frontmatter [docs/engineering/grill-with-docs.md:9](), [skills/engineering/grill-with-docs/SKILL.md:4](). It is recommended for:
* The start of a change in a repository when the plan is still fuzzy and terminology is not settled [docs/engineering/grill-with-docs.md:11]().
* Single-session planning for a change that can be settled within one session [docs/engineering/grill-with-docs.md:16]().
* Aiming at an entire repository with no domain docs to establish initial project vocabulary [docs/engineering/grill-with-docs.md:18]().

It is distinct from `grill-me` (which requires no working directory) and `wayfinder` (which handles multi-session planning for large efforts) [docs/engineering/grill-with-docs.md:13-21]().

Sources: [skills/engineering/grill-with-docs/SKILL.md:1-5](), [docs/engineering/grill-with-docs.md:9-21]()

### Documentation Formats and the Three ADR Gates

The skill maintains a paper trail consisting of glossary terms and architectural decisions [docs/engineering/grill-with-docs.md:29-37]():
* **`GLOSSARY.md` Vocabulary**: Terms are recorded inline the moment they resolve during the interview [docs/engineering/grill-with-docs.md:5,35](). The glossary holds the project's own words, ensuring shared understanding across humans and agents [docs/engineering/grill-with-docs.md:41]().
* **ADRs under `docs/adr/`**: Decisions that meet strict criteria are written to `docs/adr/` [docs/engineering/grill-with-docs.md:36](). A decision must pass **all three ADR gates** to qualify:
  1. **Hard to reverse**: Significant cost to change later [docs/engineering/grill-with-docs.md:36]().
  2. **Surprising without context**: The choice is not the obvious default [docs/engineering/grill-with-docs.md:36]().
  3. **Real trade-off**: A deliberate choice was made between valid alternatives [docs/engineering/grill-with-docs.md:36]().

Sources: [docs/engineering/grill-with-docs.md:5-36]()

### Multi-Context Repositories and GLOSSARY-MAP.md

In larger multi-context repositories, a root `GLOSSARY-MAP.md` file maps specific repository paths to their corresponding bounded contexts [docs/engineering/grill-with-docs.md:25](). When resolved terms are written, `grill-with-docs` consults this map to route terms to the correct regional `GLOSSARY.md` rather than a single monolithic root glossary [docs/engineering/grill-with-docs.md:25]().

Sources: [docs/engineering/grill-with-docs.md:25]()

### Natural Language to Code Entity Mapping: Grill-With-Docs Execution

```mermaid
graph TD
    UserInput["UserSlashCommand:/grill-with-docs"] --> SkillFile["skills/engineering/grill-with-docs/SKILL.md"]
    
    subgraph "CodeEntitySpace"
        SkillFile --> GrillingPrimitive["skills/productivity/grilling/SKILL.md"]
        SkillFile --> DomainModeling["skills/engineering/domain-modeling/SKILL.md"]
    end

    subgraph "FilesystemArtifacts"
        DomainModeling --> RootGlossary["GLOSSARY.md"]
        DomainModeling --> MapCheck{"GLOSSARY-MAP.md exists?"}
        MapCheck -- "Yes" --> SubGlossary["path/to/context/GLOSSARY.md"]
        DomainModeling --> ADRCheck{"Passes 3 Gates?"}
        ADRCheck -- "Yes" --> ADRFile["docs/adr/NNNN-slug.md"]
    end
```
Sources: [skills/engineering/grill-with-docs/SKILL.md:1-7](), [docs/engineering/grill-with-docs.md:25-36]()

---

## Stateless Grill-Me

The `grill-me` skill is a **stateless** grilling skill designed to sharpen a loose idea into a committed plan through a structured interview [docs/productivity/grill-me.md:3-5](). It writes no files and leaves no workspace behind, existing solely to refine the idea in the user's head [docs/productivity/grill-me.md:5]().

### Purpose and Scope

`grill-me` requires no repository, workspace, or setup, and the subject does not have to be code [docs/productivity/grill-me.md:72](). People use it for business decisions, writing outlines, and determining what to do next [docs/productivity/grill-me.md:72](). 

It is invoked explicitly by typing `/grill-me`, carrying `disable-model-invocation: true` in its frontmatter [docs/productivity/grill-me.md:9](), [skills/productivity/grill-me/agents/openai.yaml:4-5](). It should be started in a fresh conversation rather than on top of an existing agent-written plan [docs/productivity/grill-me.md:9]().

Sources: [docs/productivity/grill-me.md:3-72](), [skills/productivity/grill-me/agents/openai.yaml:1-5]()

### The Interview Mechanics and Grillable Boundaries

`grill-me` operates in **rounds** [docs/productivity/grill-me.md:3](). Each round presents the entire **frontier**—every question whose prerequisites have already been settled—ensuring the agent never asks something dependent on an unanswered question [docs/productivity/grill-me.md:3]().

When hitting **ungrillable** questions (such as subjective UI feel or open-ended design forms requiring visual feedback), grilling stops; the user builds a throwaway version using the `prototype` skill and returns to answer in one line [docs/productivity/grill-me.md:33-35]().

Sources: [docs/productivity/grill-me.md:3-35]()

### Natural Language to Code Entity Mapping: Grill-Me Execution

```mermaid
graph TD
    UserInput["UserSlashCommand:/grill-me"] --> SkillFile["skills/productivity/grill-me/SKILL.md"]
    
    subgraph "CodeEntitySpace"
        SkillFile --> GrillingPrimitive["skills/productivity/grilling/SKILL.md"]
    end

    subgraph "StatelessExecution"
        GrillingPrimitive --> FrontierLoop["Compute Frontier & Rounds"]
        FrontierLoop --> ActiveConversation["Interactive Chat Session"]
    end

    ActiveConversation -- "No Disk Writes" --> UserMind["Sharper Idea in User Head"]
```
Sources: [docs/productivity/grill-me.md:3-5](), [skills/productivity/grill-me/agents/openai.yaml:1-5]()

---

## When to Use Each and Downstream Handoffs

Choosing between `grill-me`, `grill-with-docs`, and `wayfinder` depends entirely on context and session scope [docs/engineering/grill-with-docs.md:13-21](), [docs/productivity/grill-me.md:13-18]().

| Feature | `grill-me` | `grill-with-docs` |
| :--- | :--- | :--- |
| **Statefulness** | Stateless (writes no files) [docs/productivity/grill-me.md:5]() | Stateful (writes `GLOSSARY.md` and ADRs) [docs/engineering/grill-with-docs.md:5]() |
| **Environment** | Any environment or non-code topic [docs/productivity/grill-me.md:72]() | Inside an active code repository [docs/engineering/grill-with-docs.md:16]() |
| **Primary Output** | Clarified idea in the user's mind [docs/productivity/grill-me.md:5]() | Persistent domain vocabulary and ADRs [docs/engineering/grill-with-docs.md:35-36]() |
| **Invocation** | `/grill-me` (user-invoked) [docs/productivity/grill-me.md:9]() | `/grill-with-docs` (user-invoked) [docs/engineering/grill-with-docs.md:9]() |

### Downstream Handoffs

Neither grilling skill produces a complete software specification [docs/engineering/grill-with-docs.md:39](). Most decisions agreed upon during a grilling session exist solely within the active context window [docs/engineering/grill-with-docs.md:39](). 
* To transition a grilled session into actionable engineering work, hand the conversation directly to the `to-spec` skill rather than clearing the context [docs/engineering/grill-with-docs.md:39](), [docs/productivity/grill-me.md:65]().
* When the effort exceeds a single session, hand off to `wayfinder` instead [docs/engineering/grill-with-docs.md:21]().
* When uncertain which flow applies, use the `ask-matt` router skill for guidance [docs/productivity/grill-me.md:76]().

Sources: [docs/engineering/grill-with-docs.md:13-55](), [docs/productivity/grill-me.md:13-76]()

---

# Page: Wayfinder: Mapping Large Efforts

# Wayfinder: Mapping Large Efforts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/wayfinder.md](docs/engineering/wayfinder.md)
- [skills/engineering/wayfinder/SKILL.md](skills/engineering/wayfinder/SKILL.md)

</details>



The purpose of this page is to detail the **Wayfinder** skill (`skills/engineering/wayfinder/SKILL.md`), a stateful planning primitive designed to chart massive efforts across multiple agent sessions using a shared decision map on an issue tracker [skills/engineering/wayfinder/SKILL.md:1-8](). Scope includes the map artifact structure, ticket types, fog-of-war and frontier dynamics, claim/assign locking mechanisms, bootstrap versus resume flows, early exit criteria, and the downstream handoff to `/to-spec`.

Sources: [skills/engineering/wayfinder/SKILL.md:1-8]()

## The Map Artifact

The **Map** is the canonical artifact of a wayfinder effort, physically represented as a single issue on the project's tracker labeled `wayfinder:map` [skills/engineering/wayfinder/SKILL.md:20-21](). It acts as an **index, not a store**; individual decisions live entirely within their respective child tickets, while the map indexes them with brief gists and links [skills/engineering/wayfinder/SKILL.md:22-23]().

### Map Structure
The map body conforms to a strict template layout defined in `skills/engineering/wayfinder/SKILL.md`:

| Section | Purpose |
| :--- | :--- |
| **Destination** | One or two lines defining what reaching the end of the map looks like (spec, decision, or migration) [skills/engineering/wayfinder/SKILL.md:32-34](). |
| **Notes** | Domain context, standing preferences, and mandatory skills for every session [skills/engineering/wayfinder/SKILL.md:36-39](). |
| **Decisions so far** | An index listing closed tickets with a one-line answer gist and reference link [skills/engineering/wayfinder/SKILL.md:40-45](). |
| **Not yet specified** | The **Fog of War**: in-scope unknowns that cannot yet be phrased as tickets [skills/engineering/wayfinder/SKILL.md:46-48](). |
| **Out of scope** | Work ruled beyond the destination; closed items that never graduate [skills/engineering/wayfinder/SKILL.md:50-53](). |

Sources: [skills/engineering/wayfinder/SKILL.md:20-53](), [docs/engineering/wayfinder.md:30-38]()

## Ticket Types and HITL/AFK Classification

Every ticket is a child issue carrying a `wayfinder:<type>` label [skills/engineering/wayfinder/SKILL.md:57-65](). Tickets resolve decisions rather than execute build tasks [skills/engineering/wayfinder/SKILL.md:11-13](). They are categorized by interaction model into **HITL** (Human-In-The-Loop) or **AFK** (Away-From-Keyboard) execution [skills/engineering/wayfinder/SKILL.md:75]().

| Type | Mode | Description | Resolution Mechanism |
| :--- | :--- | :--- | :--- |
| **Research** | AFK | Reading external documentation or APIs to surface facts [skills/engineering/wayfinder/SKILL.md:77](). | `/research` subagent invocation [skills/engineering/wayfinder/SKILL.md:77](). |
| **Prototype** | HITL | Raising discussion fidelity via rough artifacts or stubs [skills/engineering/wayfinder/SKILL.md:78](). | `/prototype` skill [skills/engineering/wayfinder/SKILL.md:78](). |
| **Grilling** | HITL | Conversational decision-making (default case) [skills/engineering/wayfinder/SKILL.md:79](). | `/grilling` plus `/domain-modeling` [skills/engineering/wayfinder/SKILL.md:79](). |
| **Task** | Either | Manual prerequisite work that unblocks a decision [skills/engineering/wayfinder/SKILL.md:80](). | Agent (AFK) or human checklist (HITL) [skills/engineering/wayfinder/SKILL.md:80](). |

Sources: [skills/engineering/wayfinder/SKILL.md:73-81](), [docs/engineering/wayfinder.md:42-53]()

## Technical Implementation and Data Flow

Wayfinder bridges Natural Language intent to Code Entity structures and issue tracker primitives.

Title: "Wayfinder System Architecture"
```mermaid
graph TD
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        UserIntent["UserIntent: Migrate DB to Postgres"]
        DestinationDef["Destination: Unified Schema Spec"]
    end

    subgraph CodeEntitySpace["CodeEntitySpace"]
        WF_SKILL["skills/engineering/wayfinder/SKILL.md"]
        WF_CONFIG["skills/engineering/wayfinder/agents/openai.yaml"]
        TRACKER_DOC["docs/agents/issue-tracker.md"]
    end

    subgraph TrackerArtifacts["TrackerArtifacts"]
        MAP_ISSUE["Issue: wayfinder:map"]
        CHILD_TICKET["Issue: wayfinder:research | prototype | grilling | task"]
        DEP_LINK["Native Tracker Dependency Link"]
    end

    UserIntent --> WF_SKILL
    WF_SKILL -->|Reads Config| WF_CONFIG
    WF_SKILL -->|Resolves Tracker| TRACKER_DOC
    WF_SKILL -->|Initializes| MAP_ISSUE
    MAP_ISSUE -->|Spawns Children| CHILD_TICKET
    CHILD_TICKET -->|Enforces Frontier| DEP_LINK
```
Sources: [skills/engineering/wayfinder/SKILL.md:20-26](), [skills/engineering/wayfinder/SKILL.md:65](), [skills/engineering/wayfinder/agents/openai.yaml:1-5]()

## Operational Lifecycle

### Bootstrap vs Resume Modes and No-Fog Early Exit
Wayfinder operates in two primary execution modes:
*   **Bootstrap Mode:** Initial invocation where the agent engages the user to define the destination and scaffold the `wayfinder:map` issue [skills/engineering/wayfinder/SKILL.md:7-9](). If bootstrap analysis reveals **no fog of war** and the effort fits into a single session, it executes a **no-fog early exit**, recommending `/grill-with-docs` or direct implementation instead [docs/engineering/wayfinder/SKILL.md:11-16]().
*   **Resume Mode:** When resuming an existing effort, the session loads the map at low resolution, queries open unblocked child issues, and identifies the current frontier [skills/engineering/wayfinder/SKILL.md:29]().

Sources: [skills/engineering/wayfinder/SKILL.md:7-9](), [docs/engineering/wayfinder.md:11-16]()

### Claiming and Locking
To prevent race conditions across concurrent sessions, a session must **claim** a ticket before starting work [skills/engineering/wayfinder/SKILL.md:67-68](). Claiming is performed by setting the issue assignee to the active developer [skills/engineering/wayfinder/SKILL.md:67-68](). Unassigned open tickets remain unclaimed [skills/engineering/wayfinder/SKILL.md:67-68]().

Sources: [skills/engineering/wayfinder/SKILL.md:67-68]()

### The Frontier and Fog of War
*   **The Frontier:** The set of open, unblocked, and unclaimed child issues representing the immediate boundary of known work [skills/engineering/wayfinder/SKILL.md:69]().
*   **Fog of War:** In-scope unknowns listed under `## Not yet specified` [skills/engineering/wayfinder/SKILL.md:46-48](). Resolving frontier tickets clears the fog ahead, graduating specifiable items into new child tickets [skills/engineering/wayfinder/SKILL.md:84]().

Sources: [skills/engineering/wayfinder/SKILL.md:46-48](), [skills/engineering/wayfinder/SKILL.md:69](), [skills/engineering/wayfinder/SKILL.md:84]()

Title: "Wayfinder Execution Lifecycle"
```mermaid
sequenceDiagram
    participant U as "User"
    participant S as "skills/engineering/wayfinder/SKILL.md"
    participant T as "Issue Tracker"

    U->>S: "/wayfinder"
    alt "Bootstrap Mode"
        S->>U: "Define Destination & Notes"
        alt "No Fog / Single Session"
            S->>U: "Early Exit: Switch to grill-with-docs"
        else "Multi-Session Effort"
            S->>T: "Create wayfinder:map Issue"
        end
    else "Resume Mode"
        S->>T: "Query Open Unblocked Child Issues"
        S->>T: "Assign Ticket (Claim Lock)"
        S->>U: "Execute Ticket (HITL / AFK)"
        S->>T: "Close Ticket & Update Decisions So Far"
    end
```
Sources: [skills/engineering/wayfinder/SKILL.md:20-84](), [docs/engineering/wayfinder.md:11-38]()

## Handoff to To-Spec

Wayfinder strictly adheres to a planning-only mandate: tickets resolve decisions rather than implement features [skills/engineering/wayfinder/SKILL.md:11-14](). Once all decision tickets are cleared, Wayfinder concludes and hands off execution to downstream specification workflows, typically invoking `/to-spec` to consolidate the decisions into a formal specification issue [docs/engineering/wayfinder/SKILL.md:18]().

Sources: [skills/engineering/wayfinder/SKILL.md:11-14](), [docs/engineering/wayfinder.md:18]()

---

# Page: To-Spec and To-Tickets

# To-Spec and To-Tickets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/to-spec.md](docs/engineering/to-spec.md)
- [docs/engineering/to-tickets.md](docs/engineering/to-tickets.md)
- [docs/productivity/handoff.md](docs/productivity/handoff.md)
- [skills/engineering/to-spec/SKILL.md](skills/engineering/to-spec/SKILL.md)
- [skills/engineering/to-tickets/SKILL.md](skills/engineering/to-tickets/SKILL.md)
- [skills/in-progress/claude-handoff/SKILL.md](skills/in-progress/claude-handoff/SKILL.md)
- [skills/productivity/handoff/SKILL.md](skills/productivity/handoff/SKILL.md)

</details>



## Purpose and Scope

This page describes the `to-spec` and `to-tickets` skills: how `to-spec` turns an already-settled conversation into a specification issue, and how `to-tickets` breaks a plan, spec, or conversation into tracer-bullet tickets with blocking edges. The skills can publish to a configured real issue tracker or, where supported, use local Markdown files under `.scratch/`. [skills/engineering/to-spec/SKILL.md:7-19](), [skills/engineering/to-tickets/SKILL.md:7-9](), [skills/engineering/to-tickets/SKILL.md:58-67](), [docs/engineering/to-spec.md:21-23](), [docs/engineering/to-tickets.md:23-24]()

Sources: [skills/engineering/to-spec/SKILL.md:7-19](), [skills/engineering/to-tickets/SKILL.md:7-9](), [skills/engineering/to-tickets/SKILL.md:58-67](), [docs/engineering/to-spec.md:21-23](), [docs/engineering/to-tickets.md:23-24]()

## To-Spec: From Conversation to Specification

The `to-spec` skill takes the current conversation and codebase understanding and produces a spec. It does not interview the user: the decisions are expected to have been made already, and the spec records them rather than introducing new ones. [skills/engineering/to-spec/SKILL.md:7-9](), [docs/engineering/to-spec.md:3-6]()

The spec is a durable decision record for work that will outlast a single context window. It captures the solution shape, decisions, and deliberate exclusions so a fresh session can continue without relying on the original conversation. [docs/engineering/to-spec.md:24-28]()

Sources: [skills/engineering/to-spec/SKILL.md:7-9](), [docs/engineering/to-spec.md:3-6](), [docs/engineering/to-spec.md:24-28]()

### When to Reach for It

`to-spec` is explicitly user-invoked: its frontmatter sets `disable-model-invocation: true`. Use it when work is settled but too large for one session; for work that fits in one context window, the documented path is to use `implement` and skip the spec. If decisions are not settled, use `grill-with-docs` first. [skills/engineering/to-spec/SKILL.md:1-9](), [docs/engineering/to-spec.md:7-18]()

| Where you are | What to run |
| :--- | :--- |
| You have not decided what to build | `grill-with-docs` first. [docs/engineering/to-spec.md:13-15]() |
| Decisions are settled and the work fits in one context window | Use `implement`; skip the spec. [docs/engineering/to-spec.md:13-16]() |
| Decisions are settled and the work spans several sessions | Run `/to-spec`, then `to-tickets`. [docs/engineering/to-spec.md:13-17]() |
| A `wayfinder` map has cleared | Run `/to-spec #<map_issue>` to collapse the map into a spec. [docs/engineering/to-spec.md:17-18]() |

Sources: [skills/engineering/to-spec/SKILL.md:1-9](), [docs/engineering/to-spec.md:7-18]()

### Process

The `to-spec` skill’s process is to explore the repository if needed, sketch and confirm testing seams, then write and publish the spec. It asks the user to confirm the seams, but does not conduct a new interview about the feature’s decisions. [skills/engineering/to-spec/SKILL.md:11-19]()

1. **Explore the repository.** Understand the codebase, use the project’s domain glossary vocabulary, and respect ADRs in the relevant area. [skills/engineering/to-spec/SKILL.md:13-14]()
2. **Sketch testing seams.** Prefer existing seams, choose the highest seam possible, propose new seams only where needed, and check the proposed seams with the user. [skills/engineering/to-spec/SKILL.md:15-18]()
3. **Write and publish.** Fill out the spec template and publish the spec to the configured tracker with the `ready-for-agent` triage label. [skills/engineering/to-spec/SKILL.md:19-19]()

The spec is intended to be a snapshot, not a continuously maintained implementation plan. The documentation cautions that implementation can make it go out of date, and identifies the project glossary and ADRs—not the spec—as the place for lasting knowledge. [docs/engineering/to-spec.md:53-55]()

Sources: [skills/engineering/to-spec/SKILL.md:11-19](), [docs/engineering/to-spec.md:53-55]()

### Specification Template

The skill’s template structures the spec around user-facing problem and solution, recorded decisions, testing, scope, and supplementary notes. [skills/engineering/to-spec/SKILL.md:21-75]()

| Section | Purpose |
| :--- | :--- |
| **Problem Statement** | Describe the user’s problem from the user’s perspective. [skills/engineering/to-spec/SKILL.md:23-26]() |
| **Solution** | Describe the solution from the user’s perspective. [skills/engineering/to-spec/SKILL.md:27-30]() |
| **User Stories** | Provide a numbered list in the form “As an `<actor>`, I want a `<feature>`, so that `<benefit>`.” The template asks for extensive coverage of the feature. [skills/engineering/to-spec/SKILL.md:31-42]() |
| **Implementation Decisions** | Record decisions such as modules and interfaces, technical clarifications, architecture, schema changes, API contracts, and specific interactions. Generally avoid specific file paths and code snippets; a prototype-derived snippet is an exception when it captures a decision more precisely than prose. [skills/engineering/to-spec/SKILL.md:43-57]() |
| **Testing Decisions** | Describe good tests, the modules to test, and relevant prior art. The template emphasizes testing external behavior rather than implementation details. [skills/engineering/to-spec/SKILL.md:59-66]() |
| **Out of Scope** | Record what this spec does not include. [skills/engineering/to-spec/SKILL.md:67-70]() |
| **Further Notes** | Add other relevant notes. [skills/engineering/to-spec/SKILL.md:71-74]() |

Sources: [skills/engineering/to-spec/SKILL.md:21-75]()

### Seams and Testing

Before writing the spec, `to-spec` proposes the seams where the feature will be tested. It prefers existing seams, aims for the highest seam that can cover the change, and identifies one seam as the ideal when possible. The user confirms whether the proposed seams match their expectations. [skills/engineering/to-spec/SKILL.md:15-18](), [docs/engineering/to-spec.md:30-33]()

The documented downstream relationship is that `tdd` works at seams agreed in advance, while `code-review` reviews the diff against the spec. This makes seam agreement part of the specification handoff, rather than a detail deferred until implementation. [docs/engineering/to-spec.md:33-34]()

Sources: [skills/engineering/to-spec/SKILL.md:15-18](), [docs/engineering/to-spec.md:30-34]()

### Prerequisites

`to-spec` publishes its result as an issue, so the repository must have a tracker and triage-label vocabulary configured by `setup-matt-pocock-skills`. The documentation describes both real trackers and local Markdown files under `.scratch/` as supported tracker arrangements. [docs/engineering/to-spec.md:20-23]()

Sources: [docs/engineering/to-spec.md:20-23]()

### Spec Generation and Publishing Pipeline

**Diagram: From settled conversation to spec issue**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        conversation["Settled conversation"]
        repo_context["Codebase understanding"]
        glossary_adrs["GLOSSARY.md and ADRs"]
        seams["Proposed testing seams"]
    end

    subgraph "Code Entity Space"
        to_spec["skills/engineering/to-spec/SKILL.md"]
        template["spec-template"]
        tracker["Configured issue tracker"]
        spec_issue["Published spec issue"]
    end

    conversation --> to_spec
    repo_context --> to_spec
    glossary_adrs --> to_spec
    to_spec --> seams
    seams -->|"User confirms"| to_spec
    to_spec --> template
    template --> tracker
    tracker -->|"ready-for-agent label"| spec_issue
```

Sources: [skills/engineering/to-spec/SKILL.md:7-19](), [skills/engineering/to-spec/SKILL.md:21-75](), [docs/engineering/to-spec.md:3-6](), [docs/engineering/to-spec.md:20-34]()

## To-Tickets: From Specification to Tracer-Bullet Tickets

`to-tickets` turns a plan, spec, or current conversation into tickets. Each ticket is a tracer bullet: a narrow but complete path through the relevant layers, intended to be demoable or verifiable on its own and sized for a fresh context window. Each ticket declares which other tickets block it. [skills/engineering/to-tickets/SKILL.md:7-9](), [skills/engineering/to-tickets/SKILL.md:25-38](), [docs/engineering/to-tickets.md:3-6]()

Sources: [skills/engineering/to-tickets/SKILL.md:7-9](), [skills/engineering/to-tickets/SKILL.md:25-38](), [docs/engineering/to-tickets.md:3-6]()

### When to Reach for It

`to-tickets` is explicitly user-invoked: its frontmatter sets `disable-model-invocation: true`. It can work from a spec or plan, or directly from the current conversation. If the work fits in one context window, the documented alternative is `implement`; if decisions are not settled, use `grill-with-docs` and then `to-spec`. [skills/engineering/to-tickets/SKILL.md:1-4](), [docs/engineering/to-tickets.md:7-17]()

| Where you are | What to run |
| :--- | :--- |
| A spec issue exists and the work spans several sessions | Run `/to-tickets`, optionally providing the spec issue reference. [docs/engineering/to-tickets.md:11-14]() |
| The plan is only in the current conversation | Run `/to-tickets`; a spec is not required. [docs/engineering/to-tickets.md:13-14]() |
| The change fits in one context window | Use `implement`; skip ticket decomposition. [docs/engineering/to-tickets.md:14-15]() |
| Decisions are not settled | Run `grill-with-docs`, then `to-spec`. [docs/engineering/to-tickets.md:15-16]() |
| A `wayfinder` map has cleared | Run `to-spec` first to collapse the map, then `/to-tickets`. [docs/engineering/to-tickets.md:16-17]() |

Tickets produced by this skill are considered agent-ready by construction, so the documentation says not to run `triage` over them. [docs/engineering/to-tickets.md:19-20]()

Sources: [skills/engineering/to-tickets/SKILL.md:1-4](), [docs/engineering/to-tickets.md:7-20]()

### Prerequisites

`to-tickets` publishes to a configured tracker and expects the issue tracker and triage-label vocabulary to have been provided. If they have not, its instructions direct the user to run `/setup-matt-pocock-skills`. The documentation describes real trackers and local Markdown files under `.scratch/` as supported options. [skills/engineering/to-tickets/SKILL.md:11-11](), [docs/engineering/to-tickets.md:21-24]()

Sources: [skills/engineering/to-tickets/SKILL.md:11-11](), [docs/engineering/to-tickets.md:21-24]()

### Process

The skill defines five steps from gathering context through publishing the approved breakdown. [skills/engineering/to-tickets/SKILL.md:13-67]()

1. **Gather context.** Work from the conversation. If the user supplies a spec path, issue number, or URL, fetch and read its full body and comments. [skills/engineering/to-tickets/SKILL.md:15-17]()
2. **Explore the codebase (optional).** If needed, learn the current code state, use domain glossary vocabulary, respect relevant ADRs, and look for prefactoring opportunities. [skills/engineering/to-tickets/SKILL.md:19-24]()
3. **Draft vertical slices.** Each ticket should cover a narrow but complete path through the change, be independently demoable or verifiable, and fit a fresh context window. Do prefactoring first. [skills/engineering/to-tickets/SKILL.md:25-38]()
4. **Quiz the user.** Present a numbered proposal showing each ticket’s title, blockers, and delivered behavior. Ask whether the granularity and edges are right and whether tickets should be merged or split. Iterate until approved. [skills/engineering/to-tickets/SKILL.md:42-56]()
5. **Publish.** Publish approved tickets in dependency order to the configured tracker. Local files use text blocking edges; real trackers use native blocking relationships where available, with a “Blocked by” field as a fallback. [skills/engineering/to-tickets/SKILL.md:58-67]()

Sources: [skills/engineering/to-tickets/SKILL.md:13-67]()

### Ticket Structure and Storage Layout

The storage shape differs by tracker, but the skill calls for one ticket per artifact and makes blocker information explicit—either in the ticket text or through native tracker relationships. [skills/engineering/to-tickets/SKILL.md:58-67]()

Sources: [skills/engineering/to-tickets/SKILL.md:58-67]()

#### Local `.scratch/` Layout vs Real Trackers

| Backend | Storage and dependency representation |
| :--- | :--- |
| **Local Markdown** | Write one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`. Number tickets from `01` in dependency order; each ticket’s “Blocked by” field lists its blocking ticket numbers and titles. [skills/engineering/to-tickets/SKILL.md:60-63]() |
| **Real issue tracker** | Publish one issue per ticket, blockers first so their identifiers are available. Use the tracker’s native blocking relationship where it has one; otherwise list blockers in “Blocked by.” If the source was an existing issue, make each ticket its sub-issue using the tracker’s documented operation. [skills/engineering/to-tickets/SKILL.md:60-64]() |

For local tickets, the template includes a ticket number and title, the end-to-end behavior to build, blockers (or an explicit “None”), a `ready-for-agent` status, and acceptance-criteria checkboxes. For tracker issues, the template includes an optional parent reference, “What to build,” acceptance criteria, and a text “Blocked by” section only when blockers are not represented as native edges. [skills/engineering/to-tickets/SKILL.md:69-103]()

The skill says not to close or modify the parent issue. It also says to avoid specific file paths and code snippets in tickets because they go stale; a prototype-derived snippet is allowed when it captures a decision more precisely than prose. [skills/engineering/to-tickets/SKILL.md:65-67](), [skills/engineering/to-tickets/SKILL.md:105-105]()

Sources: [skills/engineering/to-tickets/SKILL.md:60-67](), [skills/engineering/to-tickets/SKILL.md:69-105]()

#### Ticket Data Flow and Storage Architecture

**Diagram: Conversation or spec to tracker artifacts**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        conversation["Plan or current conversation"]
        spec["Specification and decisions"]
        code_context["Codebase and domain context"]
        approval["Approved ticket breakdown"]
    end

    subgraph "Code Entity Space"
        to_tickets["skills/engineering/to-tickets/SKILL.md"]
        local_template["local-ticket-template"]
        issue_template["issue-template"]
        local_path[".scratch/<feature-slug>/issues/<NN>-<slug>.md"]
        real_tracker["Configured real issue tracker"]
    end

    conversation --> to_tickets
    spec --> to_tickets
    code_context --> to_tickets
    to_tickets -->|"Drafts and quizzes"| approval
    approval --> to_tickets
    to_tickets --> local_template
    to_tickets --> issue_template
    local_template --> local_path
    issue_template --> real_tracker
```

Sources: [skills/engineering/to-tickets/SKILL.md:15-24](), [skills/engineering/to-tickets/SKILL.md:42-67](), [skills/engineering/to-tickets/SKILL.md:69-103]()

#### Ticket Body Components

The local and issue templates share the goal of specifying end-to-end delivered behavior and verifiable acceptance criteria. Their blocker representation depends on the tracker: local tickets use text; real trackers may use native edges and omit the text section. [skills/engineering/to-tickets/SKILL.md:69-103]()

| Component | Meaning |
| :--- | :--- |
| **What to build** | The end-to-end behavior the ticket makes work, described from the user’s perspective rather than as a layer-by-layer implementation list. [skills/engineering/to-tickets/SKILL.md:73-73](), [skills/engineering/to-tickets/SKILL.md:90-92]() |
| **Blocked by** | The tickets that must complete first, or “None (can start immediately).” The issue template omits this section when blockers are native edges. [skills/engineering/to-tickets/SKILL.md:38-38](), [skills/engineering/to-tickets/SKILL.md:75-75](), [skills/engineering/to-tickets/SKILL.md:99-101]() |
| **Acceptance criteria** | Checkboxes describing outcomes to verify. [skills/engineering/to-tickets/SKILL.md:79-80](), [skills/engineering/to-tickets/SKILL.md:94-97]() |
| **Status / label** | The local template specifies `ready-for-agent` as the ticket status. For real trackers, the skill says to apply the `ready-for-agent` triage label unless instructed otherwise. [skills/engineering/to-tickets/SKILL.md:63-63](), [skills/engineering/to-tickets/SKILL.md:77-77]() |
| **Parent** | For a tracker ticket derived from an existing issue, refer to the parent issue; otherwise omit the section. [skills/engineering/to-tickets/SKILL.md:84-88]() |

Sources: [skills/engineering/to-tickets/SKILL.md:38-38](), [skills/engineering/to-tickets/SKILL.md:63-63](), [skills/engineering/to-tickets/SKILL.md:69-103]()

### Tracer Bullet Methodology

A tracer-bullet ticket is a narrow, complete path through the change’s layers, rather than a ticket for one layer in isolation. Each slice should be independently demoable or verifiable and fit in a fresh context window. [skills/engineering/to-tickets/SKILL.md:27-38](), [docs/engineering/to-tickets.md:25-28]()

**Diagram: One ticket spans the relevant layers**

```mermaid
flowchart TB
    ticket["Tracer-bullet ticket"]
    schema["Schema"]
    api["API"]
    ui["UI"]
    tests["Tests"]
    verify["Demoable or verifiable outcome"]

    ticket --> schema
    ticket --> api
    ticket --> ui
    ticket --> tests
    schema --> verify
    api --> verify
    ui --> verify
    tests --> verify
```

Sources: [skills/engineering/to-tickets/SKILL.md:27-38](), [docs/engineering/to-tickets.md:25-28]()

### Vertical Slices vs Horizontal Slices

The skill favors vertical slices: a thin path through every relevant layer that delivers a behavior, rather than a sequence of tickets that each implement one layer and leave integration until later. [skills/engineering/to-tickets/SKILL.md:29-36](), [docs/engineering/to-tickets.md:25-28]()

A completed vertical slice should have a meaningful demo or verification result. If there is no answer to “what can I demo when this is done?”, the documentation warns that the ticket may be a horizontal slice instead. [skills/engineering/to-tickets/SKILL.md:31-33](), [docs/engineering/to-tickets.md:61-62]()

#### Vertical Slice Rules

The skill gives these constraints for slices: [skills/engineering/to-tickets/SKILL.md:29-36]()

- Cover a narrow but complete path through the layers involved, rather than one layer alone. [skills/engineering/to-tickets/SKILL.md:29-32]()
- Make each completed slice demoable or verifiable on its own. [skills/engineering/to-tickets/SKILL.md:32-32]()
- Size each ticket to fit in one fresh context window. [skills/engineering/to-tickets/SKILL.md:33-33]()
- Do any necessary prefactoring first. [skills/engineering/to-tickets/SKILL.md:34-34]()

Sources: [skills/engineering/to-tickets/SKILL.md:29-36]()

### Blocking Edges and the Frontier

A blocking edge names a ticket that must complete before another ticket can start. A ticket with no blockers can start immediately. For a real tracker, any ticket whose blockers are all done is on the **frontier** and can be picked up; local Markdown tickets preserve the dependency information in text and are worked manually. [skills/engineering/to-tickets/SKILL.md:38-38](), [skills/engineering/to-tickets/SKILL.md:62-65](), [docs/engineering/to-tickets.md:33-42]()

Tickets are published in dependency order, blockers first. That makes the blocking identifiers available when later tickets are created. The skill describes producing the ticket artifacts; running the work, whether sequentially or in parallel, is not the skill’s job. [skills/engineering/to-tickets/SKILL.md:60-65](), [docs/engineering/to-tickets.md:35-42]()

**Diagram: Blocking edges establish the work frontier**

```mermaid
flowchart LR
    ticket_01["Ticket 01"]
    ticket_02["Ticket 02"]
    ticket_03["Ticket 03"]
    ticket_04["Ticket 04"]
    frontier["Frontier: blockers are done"]

    ticket_01 -->|"blocks"| ticket_02
    ticket_01 -->|"blocks"| ticket_03
    ticket_02 -->|"blocks"| ticket_04
    ticket_03 -->|"blocks"| ticket_04
    ticket_01 --> frontier
```

Sources: [skills/engineering/to-tickets/SKILL.md:38-38](), [skills/engineering/to-tickets/SKILL.md:58-65](), [docs/engineering/to-tickets.md:33-42]()

### Wide-Refactor Exception

The tracer-bullet rule has an exception for a **wide refactor**: one mechanical change whose blast radius spans the codebase, such that an individual change can break many call sites and no vertical slice can land green. The skill sequences this work as **expand–contract**. [skills/engineering/to-tickets/SKILL.md:40-40](), [docs/engineering/to-tickets.md:44-54]()

1. **Expand:** Add the new form beside the old so existing callers continue to work. [skills/engineering/to-tickets/SKILL.md:40-40]()
2. **Migrate:** Move call sites in batches sized by blast radius. Each batch ticket is blocked by the expand step; the old form remains available while callers migrate. [skills/engineering/to-tickets/SKILL.md:40-40]()
3. **Contract:** Remove the old form after no callers remain. This ticket is blocked by every migration batch. [skills/engineering/to-tickets/SKILL.md:40-40]()

If even migration batches cannot remain green independently, the skill allows them to share an integration branch and block a final integrate-and-verify ticket. [skills/engineering/to-tickets/SKILL.md:40-40]()

Sources: [skills/engineering/to-tickets/SKILL.md:40-40](), [docs/engineering/to-tickets.md:44-54]()

---

# Page: Prototyping

# Prototyping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/prototype.md](docs/engineering/prototype.md)
- [skills/engineering/prototype/LOGIC.md](skills/engineering/prototype/LOGIC.md)
- [skills/engineering/prototype/SKILL.md](skills/engineering/prototype/SKILL.md)
- [skills/engineering/prototype/UI.md](skills/engineering/prototype/UI.md)

</details>



## Purpose and scope

The `prototype` skill builds throwaway code to answer a specific technical or design question before committing to a final implementation [skills/engineering/prototype/SKILL.md:6-9](). The question determines the artifact: a logic prototype is a single shareable HTML file, while a UI prototype presents several variants on one route [skills/engineering/prototype/SKILL.md:10-18](). Throwaway-first is a constraint on how the prototype is written, not a requirement to delete its evidence: the validated decision is incorporated into the real code, and the prototype is retained on a branch outside `main` [skills/engineering/prototype/SKILL.md:21-26](), [docs/engineering/prototype.md:24-30]().

The skill is useful when talking cannot settle a question, such as whether a state model handles an edge case or which page layout works better [docs/engineering/prototype.md:7-13](). It is not a debugging workflow for an already-built feature that is misbehaving [docs/engineering/prototype.md:11-11]().

Sources: [skills/engineering/prototype/SKILL.md:6-26](), [docs/engineering/prototype.md:7-13]()

## The Two-Branch Approach

The skill selects one of two branches based on the question being answered [skills/engineering/prototype/SKILL.md:10-18]().

| Branch | Question | Artifact |
| :--- | :--- | :--- |
| **Logic** (`LOGIC.md`) | “Does this logic / state model feel right?” | A self-contained HTML file with free-play controls and tabbed guided walkthroughs [skills/engineering/prototype/SKILL.md:12-15](), [skills/engineering/prototype/LOGIC.md:1-5]() |
| **UI** (`UI.md`) | “What should this look like?” | Structurally different variants on one route, switchable with a `?variant=` URL parameter and floating bottom bar [skills/engineering/prototype/SKILL.md:14-17](), [skills/engineering/prototype/UI.md:1-3]() |

Choosing the wrong branch wastes the prototype. If the question is ambiguous and the user is unavailable, the skill recommends using the surrounding code to choose: a backend module suggests logic; a page or component suggests UI. The assumption should be stated at the top of the prototype [skills/engineering/prototype/SKILL.md:17-17]().

### Diagram: Natural Language Intent to Prototype Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        Q1["Does this state model handle the edge case?"]
        Q2["Can someone try the model by pressing buttons?"]
        Q3["What should this page look like?"]
        Q4["Show radically different layout options"]
    end

    subgraph "Code Entity Space"
        SKILL["skills/engineering/prototype/SKILL.md"]
        LOGIC["skills/engineering/prototype/LOGIC.md"]
        HTML["Single self-contained HTML file"]
        MODULE["Pure reducer, state machine, or function set"]
        UI["skills/engineering/prototype/UI.md"]
        PARAM["?variant= URL search parameter"]
        SWITCH["PrototypeSwitcher component"]
    end

    Q1 --> SKILL
    Q2 --> SKILL
    Q3 --> SKILL
    Q4 --> SKILL
    SKILL --> LOGIC
    SKILL --> UI
    LOGIC --> HTML
    LOGIC --> MODULE
    UI --> PARAM
    UI --> SWITCH
```

Sources: [skills/engineering/prototype/SKILL.md:10-18](), [skills/engineering/prototype/LOGIC.md:1-5](), [skills/engineering/prototype/UI.md:1-3]()

---

## Logic Prototypes

The logic branch explores business logic, state transitions, or data shape. Its intended audience can include non-developers who need to try the model directly [skills/engineering/prototype/LOGIC.md:1-5]().

### Implementation Architecture

The logic branch separates the portable logic from the throwaway page around it [skills/engineering/prototype/LOGIC.md:22-37]():

1. **Portable logic module.** Put the logic that answers the question in a small, pure module within a `<script>` block. Its shape may be a reducer, explicit state machine, set of pure functions, or a class/module with a clear method surface, depending on the question [skills/engineering/prototype/LOGIC.md:22-32](). Keep DOM access and button handling out of the logic: the page calls into the module, not the reverse [skills/engineering/prototype/LOGIC.md:33-33]().
2. **Shareable HTML shell.** Use one plain HTML/CSS/JS file with everything inline, no framework, bundler, or server, so the recipient can open it directly [skills/engineering/prototype/LOGIC.md:35-39]().
3. **Visible question and state.** State the question in a visible introduction, then render the relevant state in readable, labelled fields rather than a raw JSON dump [skills/engineering/prototype/LOGIC.md:18-20](), [skills/engineering/prototype/LOGIC.md:41-45]().
4. **Interactive controls.** Provide free-play buttons for actions and tabbed guided walkthroughs. Each walkthrough describes a scenario and gives ordered action buttons; starting one resets to a known initial state so the scenario is repeatable [skills/engineering/prototype/LOGIC.md:45-48]().
5. **Capture the result.** Lift the validated reducer, machine, or function set into the real module; retain the HTML shell as evidence on the prototype branch [skills/engineering/prototype/LOGIC.md:56-58]().

The page re-renders the full relevant state after each action. Walkthroughs should cover useful cases such as the happy path, a difficult edge case, or an action that should be illegal [skills/engineering/prototype/LOGIC.md:43-48]().

### Diagram: Logic Prototype Data Flow

```mermaid
sequenceDiagram
    actor User
    participant HTML as "Single HTML file"
    participant Page as "Page controls and state renderer"
    participant Logic as "Pure reducer, machine, or functions"

    User->>Page: "Click free-play action or walkthrough step"
    Page->>Logic: "Dispatch action or call pure function"
    Logic-->>Page: "Return updated state or result"
    Page->>Page: "Render full labelled state"
    Page-->>User: "Show visible state change"
```

Sources: [skills/engineering/prototype/LOGIC.md:22-48]()

### Logic Branch Constraints

The logic prototype should answer one explicit question, not grow into a general-purpose implementation [skills/engineering/prototype/LOGIC.md:18-20](), [skills/engineering/prototype/LOGIC.md:62-67](). Do not add tests, connect the real database by default, or mix DOM code into the portable logic module [skills/engineering/prototype/LOGIC.md:62-67](). If persistence itself is the question, the shared rules permit using a scratch database or clearly named local file; otherwise, keep state in memory [skills/engineering/prototype/SKILL.md:23-23]().

Sources: [skills/engineering/prototype/LOGIC.md:18-20](), [skills/engineering/prototype/LOGIC.md:60-67](), [skills/engineering/prototype/SKILL.md:23-23]()

---

## UI Prototypes

The UI branch explores what a page should look like by generating several radically different variants on one route [skills/engineering/prototype/UI.md:1-3](). Differences should be structural—such as layout, information hierarchy, or primary affordance—not merely changes in colour or copy [skills/engineering/prototype/UI.md:46-54](). The branch defaults to three variants and caps the set at five [skills/engineering/prototype/UI.md:36-44]().

### Sub-Shapes

1. **Sub-shape A: adjust an existing page (preferred).** Render variants on the existing route, preserving its data fetching, parameters, and authentication; only the rendered subtree changes according to `?variant=` [skills/engineering/prototype/UI.md:18-22](), [skills/engineering/prototype/UI.md:73-73](). This also applies when the new UI naturally belongs inside an existing host page [skills/engineering/prototype/UI.md:22-22]().
2. **Sub-shape B: create a new page (last resort).** Use a throwaway route that follows the project’s routing conventions and is clearly named as a prototype. Use this only when there is no suitable existing page to host the variants [skills/engineering/prototype/UI.md:24-30]().

Both shapes use the same floating switcher [skills/engineering/prototype/UI.md:32-32]().

### Variant Rendering and `PrototypeSwitcher`

Each variant should have a clear component name, such as `VariantA`, `VariantB`, or `VariantC` [skills/engineering/prototype/UI.md:46-54](). The route reads the `variant` search parameter, renders the corresponding variant, and mounts a shared `PrototypeSwitcher` component [skills/engineering/prototype/UI.md:56-76](). In sub-shape A, existing data fetching stays above the switcher; in sub-shape B, the throwaway route mounts the same switcher [skills/engineering/prototype/UI.md:73-76]().

The switcher is a fixed bottom-centre bar with a previous arrow, current variant label, and next arrow [skills/engineering/prototype/UI.md:77-83](). Arrow clicks update the URL through the framework’s router so the selection can be shared and survives reloads. Left and right keyboard arrows also cycle variants, except when an input, textarea, or contenteditable element has focus [skills/engineering/prototype/UI.md:85-92](). The switcher should be hidden in production builds [skills/engineering/prototype/UI.md:87-92]().

### Diagram: Natural Language UI Intent to Route Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        REQ1["Show me several dashboard options"]
        REQ2["I want the header from variant B and sidebar from variant C"]
        REQ3["Keep the real data and page context"]
    end

    subgraph "Code Entity Space"
        ROUTE["Existing host route"]
        PARAM["?variant= URL search parameter"]
        A["VariantA component"]
        B["VariantB component"]
        C["VariantC component"]
        RENDER["Conditional variant rendering"]
        SWITCH["PrototypeSwitcher component"]
        DATA["Existing data fetching, parameters, and auth"]
    end

    REQ1 --> ROUTE
    REQ2 --> A
    REQ2 --> B
    REQ2 --> C
    REQ3 --> DATA
    ROUTE --> PARAM
    PARAM --> RENDER
    DATA --> RENDER
    A --> RENDER
    B --> RENDER
    C --> RENDER
    RENDER --> SWITCH
```

Sources: [skills/engineering/prototype/UI.md:18-22](), [skills/engineering/prototype/UI.md:36-54](), [skills/engineering/prototype/UI.md:56-97]()

### UI Branch Constraints

Use real data and real page density where possible, because an empty route can conceal design problems [skills/engineering/prototype/UI.md:14-30](). Variants should be free to differ in layout; sharing a layout component across them can defeat the comparison [skills/engineering/prototype/UI.md:107-110](). Avoid real mutations: if a variant needs to mutate data, use a stub because this branch is evaluating presentation, not backend behavior [skills/engineering/prototype/UI.md:111-111](). Do not promote prototype code directly to production; fold in the chosen design and remove the switcher and losing variants from `main` [skills/engineering/prototype/UI.md:98-105](), [skills/engineering/prototype/UI.md:112-112]().

Sources: [skills/engineering/prototype/UI.md:14-30](), [skills/engineering/prototype/UI.md:98-112]()

---

## Universal Prototyping Rules and Lifecycle

The shared rules apply to both branches [skills/engineering/prototype/SKILL.md:19-26]():

- **Mark it as a prototype and locate it near its intended use.** Follow the project’s routing convention for throwaway UI routes rather than inventing a new top-level structure [skills/engineering/prototype/SKILL.md:21-21]().
- **Make it trivial to run.** A logic demo is opened by double-clicking its HTML file; a UI prototype starts with one project task-runner command [skills/engineering/prototype/SKILL.md:22-22]().
- **Avoid persistence by default.** Use in-memory state unless persistence is the question being tested [skills/engineering/prototype/SKILL.md:23-23]().
- **Keep the implementation deliberately lightweight.** Skip tests, unnecessary error handling, and abstractions; include only what makes the prototype runnable [skills/engineering/prototype/SKILL.md:24-24]().
- **Surface the state.** Show the full relevant state after each logic action and on each UI variant switch [skills/engineering/prototype/SKILL.md:25-25]().
- **Record both the decision and its evidence.** Incorporate the validated decision into the real code and record the verdict and question in an issue or commit. Commit the runnable prototype to a throwaway branch outside `main`, and leave a context pointer to it on the implementation issue [skills/engineering/prototype/SKILL.md:26-26](), [docs/engineering/prototype.md:24-30]().

The prototype is therefore throwaway in implementation discipline, but it is preserved as a primary source rather than discarded. The answer belongs in the real code and its durable record; the prototype remains on a branch that is not merged into `main` [docs/engineering/prototype.md:24-35]().

### Diagram: Prototype Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Question: "Identify the unresolved question"
    Question --> Logic: "Business logic or state model"
    Question --> UI: "Page appearance or layout"

    state Logic {
        [*] --> DefineQuestion: "Write visible question"
        DefineQuestion --> PureModule: "Isolate portable logic"
        PureModule --> HTML: "Build single-file demo"
        HTML --> Walkthrough: "Exercise actions and scenarios"
    }

    state UI {
        [*] --> DefineVariants: "State plan and choose variant count"
        DefineVariants --> RenderVariants: "Build structurally different variants"
        RenderVariants --> Switcher: "Connect route, URL parameter, and switcher"
    }

    Logic --> Evaluate: "User tries prototype"
    UI --> Evaluate: "User compares variants"
    Evaluate --> RecordAnswer: "Capture verdict and question"
    RecordAnswer --> FoldWinner: "Incorporate validated decision into real code"
    FoldWinner --> PreserveEvidence: "Commit prototype outside main"
    PreserveEvidence --> [*]
```

Sources: [skills/engineering/prototype/SKILL.md:10-26](), [skills/engineering/prototype/LOGIC.md:18-58](), [skills/engineering/prototype/UI.md:34-105](), [docs/engineering/prototype.md:24-30]()

---

## Integration with Grilling, Wayfinder, and Specification Work

A prototype is a way to resolve a concrete question that cannot be settled through conversation alone. The documentation recommends stopping a grilling session when it grows around such a question, building a throwaway version, and using what the user observes to settle it [docs/engineering/prototype.md:7-13](). This keeps the prototype question-led rather than allowing an unresolved design discussion to grow without an artifact [docs/engineering/prototype.md:11-11]().

Wayfinder can bring work to the skill by filing prototype decision tickets on its map [docs/engineering/prototype.md:13-13](). The prototype’s own completion guidance says to record the verdict and question in a durable place, such as an implementation issue, and to link that issue to the prototype branch [skills/engineering/prototype/SKILL.md:26-26](), [docs/engineering/prototype.md:26-30](). The available prototype documentation does not specify a direct call to `to-spec` or a required `to-spec` handoff; it describes recording the decision and incorporating it into real code [skills/engineering/prototype/SKILL.md:26-26](), [docs/engineering/prototype.md:24-30]().

Sources: [docs/engineering/prototype.md:7-13](), [skills/engineering/prototype/SKILL.md:26-26](), [docs/engineering/prototype.md:24-30]()

---

# Page: Research

# Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/research.md](docs/engineering/research.md)
- [skills/engineering/codebase-design/DESIGN-IT-TWICE.md](skills/engineering/codebase-design/DESIGN-IT-TWICE.md)
- [skills/engineering/research/SKILL.md](skills/engineering/research/SKILL.md)

</details>



## Purpose and Scope

The `research` skill delegates investigative reading to a background agent and records the findings in a cited Markdown file. It is intended for questions answered by primary sources, such as official documentation, source code, specifications, and first-party APIs. It produces a document rather than an answer in the active conversation. [docs/engineering/research.md:1-5](), [skills/engineering/research/SKILL.md:1-12]()

Sources: [docs/engineering/research.md:1-5](), [skills/engineering/research/SKILL.md:1-12]()

## Background-Agent Delegation Model

The skill instructs the caller to start a background agent with a fresh context window. That agent investigates the question against primary sources, follows claims back to the source that owns them, writes one Markdown file, and saves it according to the repository’s existing convention—or chooses a sensible location and reports it if no convention exists. [skills/engineering/research/SKILL.md:6-12](), [docs/engineering/research.md:23-30]()

This is delegated legwork, not delegated decision-making: the result is a document for the user or another skill to use when grilling, planning, or designing. The active session can continue while the agent reads. [docs/engineering/research.md:23-26]()

### Diagram: From Research Request to Repository File

```mermaid
flowchart TD
    User["Question requiring research"] --> ResearchSkill["skills/engineering/research/SKILL.md"]
    ResearchSkill --> BackgroundAgent["Background agent with fresh context"]
    BackgroundAgent --> PrimarySources["Primary sources: official docs, source code, specs, first-party APIs"]
    PrimarySources --> Claims["Findings with claims traced to their sources"]
    Claims --> MarkdownFile["Single cited Markdown file"]
    MarkdownFile --> RepoConvention["Repository note convention, or sensible location"]
    RepoConvention --> NextStep["User or later workflow uses the document"]
```

Sources: [skills/engineering/research/SKILL.md:6-12](), [docs/engineering/research.md:23-30]()

### Delegation Risks and Limits

The documented delegation bug is that the spawned background agent may itself spawn another background agent. The skill tells its caller to spin up a background agent but does not restrict the agent type; a `general-purpose` agent with the `Agent` tool can therefore follow the instructions again. The documentation identifies this as an open issue and recommends watching the background-task list and stopping duplicates. [docs/engineering/research.md:27-28](), [docs/engineering/research.md:31-37]()

Delegation can also fail in the opposite direction: global instructions that prohibit re-delegation may cause the background agent to decline the task, leaving the skill without a result. [docs/engineering/research.md:37-37]()

The skill also has no built-in stopping criterion. Scope should therefore be set through a narrow, answerable question; broad prompts can lead to excessive reading or miss the detail that matters. [docs/engineering/research.md:55-58]()

Finally, there is no source allowlist, domain gate, or verification pass. The model decides whether a source fits the named categories, so citations are the practical way to check whether claims lead to the primary source rather than a summary. [docs/engineering/research.md:43-46]()

### Diagram: Delegation Instructions and the Nested-Agent Failure

```mermaid
flowchart TD
    Caller["Skill caller"] --> ResearchSkill["skills/engineering/research/SKILL.md"]
    ResearchSkill --> BackgroundAgent["Background agent"]
    BackgroundAgent --> ReadPrimarySources["Read primary sources"]
    BackgroundAgent --> WriteFile["Write one cited Markdown file"]
    BackgroundAgent -. "May repeat delegation instructions" .-> NestedAgent["Nested background agent"]
    NestedAgent --> DuplicateWork["Overlapping research work"]
    GlobalRule["Global rule forbidding re-delegation"] -. "Can instead cause refusal" .-> BackgroundAgent
```

Sources: [skills/engineering/research/SKILL.md:6-12](), [docs/engineering/research.md:27-28](), [docs/engineering/research.md:33-37]()

## Output Format and Shelf-Life vs. ADRs

Each run produces one Markdown file. The file should follow the repository’s existing convention for research notes; if no convention exists, the agent selects a sensible location and reports it. Claims in the findings are to be cited to their sources. [skills/engineering/research/SKILL.md:10-12](), [docs/engineering/research.md:5-6](), [docs/engineering/research.md:29-30]()

The distinction from an ADR is primarily the shelf life of the content. Research records facts that may change, such as how a library’s authentication works as of a particular time. An ADR records a decision intended to persist. If the output is a decision rather than a fact, the documentation directs the user toward grilling rather than research. [docs/engineering/research.md:21-22]()

| Artifact | What it records | Shelf-life guidance |
| --- | --- | --- |
| Research file | Facts gathered from sources, which may become stale | Treat as temporary; the documentation says stale research can be worse than none. |
| ADR | A durable decision | Keep the decision record. |

The documentation reports that there is no standard home for research files and no automatic reuse of prior findings. A later session will not load an earlier research file unless a human or skill points to it. The file is useful when deliberately carried into the next step, for example by attaching it to a spec, quoting it in a grilling session, or pointing a ticket at it. [docs/engineering/research.md:39-42](), [docs/engineering/research.md:47-49]()

Sources: [docs/engineering/research.md:21-22](), [docs/engineering/research.md:39-49](), [skills/engineering/research/SKILL.md:10-12]()

### Diagram: Research Facts and Durable Decisions

```mermaid
flowchart LR
    PrimarySources["Primary sources"] --> ResearchSkill["research"]
    ResearchSkill --> ResearchFile["Cited Markdown file"]
    ResearchFile --> ExplicitHandoff["Explicitly attach, quote, or reference"]
    ExplicitHandoff --> LaterWork["Later session or workflow"]
    Conversation["Decision made with the user"] --> Grilling["grilling"]
    Grilling --> DurableDecision["ADR"]
```

Sources: [docs/engineering/research.md:11-22](), [docs/engineering/research.md:47-49](), [skills/engineering/research/SKILL.md:10-12]()

## Wayfinder Integration

The research documentation explicitly calls out research tickets created by `/wayfinder` and asks whether the user should resolve them. This connects research to wayfinder’s planning work: a research ticket represents a question requiring investigation, and the research skill’s output is the cited Markdown file that can be pointed to from later work. The available documentation does not specify a separate ticket-resolution protocol. [docs/engineering/research.md:59-60](), [docs/engineering/research.md:47-49]()

Research is the appropriate handoff when a wayfinder task is waiting on an external fact. The documentation distinguishes that from using grilling to make a decision with the user, or `grill-with-docs` to record a durable architectural decision. [docs/engineering/research.md:11-22]()

### Diagram: Wayfinder Research Ticket to Cited Findings

```mermaid
flowchart LR
    Wayfinder["/wayfinder"] --> ResearchTicket["Research ticket"]
    ResearchTicket --> ResearchSkill["/research"]
    ResearchSkill --> BackgroundAgent["Background agent"]
    BackgroundAgent --> PrimarySources["Primary sources"]
    PrimarySources --> CitedMarkdown["Cited Markdown findings"]
    CitedMarkdown --> TicketReference["Ticket or later work points to findings"]
    TicketReference --> NextDecision["Grilling, specification, or design work"]
```

Sources: [docs/engineering/research.md:11-22](), [docs/engineering/research.md:47-49](), [docs/engineering/research.md:59-60](), [skills/engineering/research/SKILL.md:6-12]()

---

# Page: Implementation Skills

# Implementation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/implement.md](docs/engineering/implement.md)
- [skills/engineering/diagnosing-bugs/SKILL.md](skills/engineering/diagnosing-bugs/SKILL.md)
- [skills/engineering/implement/SKILL.md](skills/engineering/implement/SKILL.md)
- [skills/engineering/tdd/SKILL.md](skills/engineering/tdd/SKILL.md)
- [skills/productivity/grill-me/SKILL.md](skills/productivity/grill-me/SKILL.md)

</details>



## Purpose and Scope

This page documents the **Implementation Skills** category, which provides AI agent capabilities for the execution phase of software development. These skills govern code writing practices, interface design decisions, test-driven development, bug diagnosis, and code reviews.

Implementation Skills focus on executing code after planning is complete (see Planning and Specification Skills) and before pull requests and retrospectives wrap up the development lifecycle.

This page provides a high-level overview of the implementation skills. For detailed workflows, see the child pages:
- [Implement and Implement-Spec](#4.1) — The implement skill and task-graph execution via implement-spec.
- [Test-Driven Development](#4.2) — The tdd skill's red-green-refactor loop, test style, and mocking.
- [Diagnosing Bugs and Merge Conflicts](#4.3) — The diagnosing-bugs loop and feedback mechanism.
- [Code Review](#4.4) — The code-review skill's two-axis evaluation.
- [Pull Requests and Retrospectives](#4.5) — PR body architecture and session retrospectives.

Sources: [skills/engineering/tdd/SKILL.md:6-11](), [skills/engineering/implement/SKILL.md:1-8]()

---

## Skill Catalog

The Implementation Skills category contains primary skills used for feature implementation, test-driven development, debugging, and review:

| Skill | File Path | Primary Use Case |
|-------|-----------|------------------|
| `implement` | [skills/engineering/implement/SKILL.md:2-3]() | Implement work based on a spec or set of tickets |
| `implement-spec` | `docs/engineering/implement-spec.md` | Orchestrate implementation of a full spec with multiple tickets |
| `tdd` | [skills/engineering/tdd/SKILL.md:2-3]() | Test-driven development with red-green loop |
| `diagnosing-bugs` | [skills/engineering/diagnosing-bugs/SKILL.md:2-3]() | Disciplined loop for diagnosing and fixing bugs |
| `code-review` | `docs/engineering/code-review.md` | Two-axis evaluation of code against standards and spec |
| `pr` | `docs/engineering/pr.md` | Format a pull request body |
| `retro` | `docs/engineering/retro.md` | Retrospective on a coding session to improve the environment |

Sources: [skills/engineering/tdd/SKILL.md:1-4](), [skills/engineering/implement/SKILL.md:1-5](), [skills/engineering/diagnosing-bugs/SKILL.md:1-4]()

---

## Development Lifecycle Integration

### Workflow Position Diagram

```mermaid
flowchart LR
    subgraph "Planning_Phase"
        to_spec["to-spec"]
        to_tickets["to-tickets"]
    end
    
    subgraph "Implementation_Phase"
        implement_spec["implement-spec"]
        implement["implement"]
        tdd["tdd"]
        diagnosing_bugs["diagnosing-bugs"]
    end
    
    subgraph "Quality_Gates_And_Wrap_Up"
        code_review["code-review"]
        pr["pr"]
        retro["retro"]
    end
    
    to_spec --> to_tickets
    to_tickets --> implement_spec
    to_tickets --> implement
    implement_spec --> implement
    implement --> tdd
    implement_spec --> tdd
    implement --> code_review
    implement_spec --> code_review
    diagnosing_bugs --> implement
    code_review --> pr
    pr --> retro
```

This diagram shows how Implementation Skills integrate into the feature development pipeline:

1. **Planning Phase** produces specs and tickets (`to-spec`, `to-tickets`).
2. **Implementation Phase** uses `implement` for single tickets or `implement-spec` for orchestrating a full spec with multiple tickets. Both drive `tdd` at pre-agreed seams [skills/engineering/implement/SKILL.md:11-11](), [skills/engineering/tdd/SKILL.md:6-9](). `diagnosing-bugs` is used for handling hard failures [skills/engineering/diagnosing-bugs/SKILL.md:1-4]().
3. **Quality Gates and Wrap-up** use `code-review` as the closing step for `implement` and `implement-spec` [skills/engineering/implement/SKILL.md:15-15](). `pr` formats the pull request body, and `retro` provides a post-session improvement loop.

Sources: [skills/engineering/implement/SKILL.md:7-17](), [skills/engineering/tdd/SKILL.md:6-11](), [skills/engineering/diagnosing-bugs/SKILL.md:1-4]()

---

## Skill Overview

### 4.1. Implement and Implement-Spec

The `implement` skill acts as the final execution step in the main flow. It consumes a single ticket plus spec in a fresh context window [docs/engineering/implement.md:41-41](). It drives `tdd` at pre-agreed seams [skills/engineering/implement/SKILL.md:11-11]() and initiates `code-review` upon completion before committing [skills/engineering/implement/SKILL.md:15-17](). It never reopens the plan, focusing solely on execution [docs/engineering/implement.md:5-5]().

For larger efforts, `implement-spec` orchestrates the implementation of an entire spec with multiple tickets. It treats tickets as a task graph with blocking edges, allowing it to identify a ready frontier of tickets that can be worked on in parallel by implementer subagents in their own git worktrees, with all work merged onto a single integration branch.

For details, see [Implement and Implement-Spec](#4.1).

Sources: [skills/engineering/implement/SKILL.md:1-17](), [docs/engineering/implement.md:1-48]()

### 4.2. Test-Driven Development

The `tdd` skill implements a strict red-green-refactor loop [skills/engineering/tdd/SKILL.md:8-9](). It emphasizes testing only at pre-agreed seams (public boundaries) rather than internal implementation details [skills/engineering/tdd/SKILL.md:12-22](). It focuses on vertical slices (tracer bullets) to build concrete behavior test-first [skills/engineering/tdd/SKILL.md:32-33]().

For details on writing good tests and mocking at system boundaries, see [Test-Driven Development](#4.2).

Sources: [skills/engineering/tdd/SKILL.md:1-38]()

### 4.3. Diagnosing Bugs and Merge Conflicts

The `diagnosing-bugs` skill provides a disciplined loop for identifying and fixing hard bugs and performance regressions [skills/engineering/diagnosing-bugs/SKILL.md:1-3](). This involves building a feedback loop, reproducing and minimizing the bug, hypothesizing, instrumenting, fixing with a regression test, cleaning up, and conducting a post-mortem. It covers the HITL bash loop template and can hand off to `improve-codebase-architecture` for systemic issues.

For details, see [Diagnosing Bugs and Merge Conflicts](#4.3).

Sources: [skills/engineering/diagnosing-bugs/SKILL.md:1-111]()

### 4.4. Code Review

The `code-review` skill evaluates changes along two axes: adherence to Standards and fulfillment of the Spec. It employs a parallel sub-agent pipeline and uses fixed-point git diffing to assess changes. It includes phases for spec and standards discovery and aggregates non-merged output.

For details, see [Code Review](#4.4).

Sources: `docs/engineering/code-review.md`

### 4.5. Pull Requests and Retrospectives

The `pr` skill defines the structure for a pull request body, including a visual Summary, Evidence of functionality, and a Merge Danger assessment (categorizing changes as one-way door or two-way door and identifying their blast radius). It is a format reference, not a workflow, and does not open the PR itself.

The `retro` skill performs a retrospective on a coding session to suggest improvements to the agent's environment, rather than the code itself. It identifies moments where the agent struggled and proposes fixes such as navigation pointers, automated checks, or updates to standards for the reviewing agent.

For details, see [Pull Requests and Retrospectives](#4.5).

Sources: `docs/engineering/pr.md`, `docs/engineering/retro.md`

---

# Page: Implement and Implement-Spec

# Implement and Implement-Spec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/implementer-fresh-per-ticket.md](.changeset/implementer-fresh-per-ticket.md)
- [docs/engineering/implement-spec.md](docs/engineering/implement-spec.md)
- [docs/engineering/implement.md](docs/engineering/implement.md)
- [docs/engineering/pr.md](docs/engineering/pr.md)
- [docs/engineering/retro.md](docs/engineering/retro.md)
- [skills/engineering/implement-spec/SKILL.md](skills/engineering/implement-spec/SKILL.md)
- [skills/engineering/implement-spec/agents/openai.yaml](skills/engineering/implement-spec/agents/openai.yaml)
- [skills/engineering/implement/SKILL.md](skills/engineering/implement/SKILL.md)

</details>



This page documents the `implement` skill, which serves as the final execution step in the main development flow [docs/engineering/implement.md:3-5](), and the `implement-spec` skill, which orchestrates the execution of an entire specification across multiple parallel subagents in git worktrees [skills/engineering/implement-spec/SKILL.md:3-27]().

## 1. The `implement` Skill

The `implement` skill is a user-invoked capability designed to transform high-level requirements (PRDs or decomposed issues) into committed code [skills/engineering/implement/SKILL.md:1-3](). It operates as the final stage of the development lifecycle, following the planning and decomposition phases [docs/engineering/implement.md:3-5]().

### 1.1 Role in the Main Flow

The skill is designed to run in a fresh context window to minimize noise and maximize the model's reasoning capacity on the specific task at hand [docs/engineering/implement.md:41-41](). It functions as the execution engine, executing a plan where the spec and architectural seams have already been settled upstream [docs/engineering/implement.md:43-45](). It is explicitly marked with `disable-model-invocation: true`, meaning it must be triggered manually by the user [skills/engineering/implement/SKILL.md:4-4](). This also means no other skill can call it [docs/engineering/implement.md:9-9]().

The `implement` skill never reopens the plan; it does not conduct interviews, clarifying rounds, or propose alternative approaches. Its sole job is to convert the settled input into a commit [docs/engineering/implement.md:5-5]().

Sources: [docs/engineering/implement.md:3-41](), [skills/engineering/implement/SKILL.md:1-5]()

### 1.2 Execution Loop and Data Flow

A single run of `implement` covers one ticket and follows a strict sequence [docs/engineering/implement.md:33-39]():

1. **Context Loading**: Reads the ticket or spec and identifies the **seams** [docs/engineering/implement.md:35-35](). If a ticket reference is passed, it fetches it from the issue tracker and states its title before starting [skills/engineering/implement/SKILL.md:9-10]().
2. **TDD Integration**: Calls the `Skill` tool with `tdd` at pre-agreed seams [skills/engineering/implement/SKILL.md:11-11](), proceeding one red-green slice at a time [docs/engineering/implement.md:36-36]().
3. **Verification**: Performs incremental verification through regular typechecking and individual test file execution [docs/engineering/implement.md:37-37](), [skills/engineering/implement/SKILL.md:13-13]().
4. **Completion**: Runs the full test suite once at the end [docs/engineering/implement.md:38-38](), then calls the `Skill` tool with `code-review` to review the work [skills/engineering/implement/SKILL.md:15-15]().
5. **Persistence**: Commits the finalized work to the current branch [docs/engineering/implement.md:39-39](), [skills/engineering/implement/SKILL.md:17-17]().

Sources: [docs/engineering/implement.md:33-39](), [skills/engineering/implement/SKILL.md:7-17]()

### 1.3 Implementation Strategy Diagram

The following diagram bridges natural language inputs to code execution entities within `implement`.

Title: "Implement Skill Execution Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        TICKET["IssueTicket (#ID)"]
        SPEC["PRD / Spec"]
        CONV["ConversationPlan"]
    end

    subgraph "CodeEntitySpace"
        IMPL["implement skill SKILL.md"]
        TDD_TOOL["tdd skill SKILL.md"]
        TYPECHECK["TypecheckAndTestFiles"]
        FULL_SUITE["FullTestSuiteRun"]
        REVIEW_TOOL["code-review skill SKILL.md"]
        COMMIT["git commit current branch"]
    end

    TICKET --> IMPL
    SPEC --> IMPL
    CONV --> IMPL

    IMPL -->|"Read ticket & seams"| TDD_TOOL
    TDD_TOOL -->|"Drive red-green slices"| TYPECHECK
    TYPECHECK -->|"Run full suite once"| FULL_SUITE
    FULL_SUITE -->|"Review work"| REVIEW_TOOL
    REVIEW_TOOL -->|"Commit changes"| COMMIT

    style IMPL fill:#fff,stroke:#333,stroke-width:2px
    style TDD_TOOL fill:#fff,stroke:#333,stroke-width:2px
    style REVIEW_TOOL fill:#fff,stroke:#333,stroke-width:2px
    style COMMIT fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [skills/engineering/implement/SKILL.md:7-17](), [docs/engineering/implement.md:33-39]()

### 1.4 Pre-agreed Seams

The core concept `implement` relies on is the **seam**: a public boundary at which behavior is observed without needing to inspect internal implementation details [docs/engineering/implement.md:43-44](). Tests are designed to live at these seams, ensuring durability even if the underlying implementation changes [docs/engineering/implement.md:45-46]().

The term "pre-agreed" is crucial. `implement` itself does not agree on seams; it relies on them being established upstream, typically during the `to-spec` phase [docs/engineering/implement.md:47-48](). If seams are not explicitly agreed upon, the `tdd` skill will ask for confirmation. Naming seams in the specification is the recommended way to prevent unguided coding [docs/engineering/implement.md:47-48]().

Sources: [docs/engineering/implement.md:43-48]()

### 1.5 Prerequisites and Limitations

* **Branching**: `implement` commits to the current branch and does not create new ones [docs/engineering/implement.md:27-27]().
* **Tracker Configuration**: If tickets originate from `to-tickets`, the issue tracker must have been configured by `setup-matt-pocock-skills` [docs/engineering/implement.md:29-30]().
* **No Parallel Execution**: `implement` is designed for one invocation per ticket. Running multiple `implement` sessions in parallel within the same checkout is unsupported and risks Git state corruption [docs/engineering/implement.md:56-58]().
* **No Pull Request Creation**: The skill commits directly to the current branch without opening a PR automatically [docs/engineering/implement.md:60-61]().
* **Ticket Closure**: `implement` does not close tickets or mark acceptance criteria as complete [docs/engineering/implement.md:51-54]().
* **Code Review Visibility**: `code-review` operates on `git diff <fixed-point>...HEAD` [docs/engineering/implement.md:63-65]().

Sources: [docs/engineering/implement.md:27-65]()

---

## 2. The `implement-spec` Skill

The `implement-spec` skill implements an entire specification and its associated task graph of tickets in a single run [skills/engineering/implement-spec/SKILL.md:3-13](). It orchestrates multiple implementer subagents in git worktrees against a single integration branch [skills/engineering/implement-spec/SKILL.md:11-27](). It is explicitly marked with `disable-model-invocation: true` in `skills/engineering/implement-spec/agents/openai.yaml` [skills/engineering/implement-spec/agents/openai.yaml:4-5]().

### 2.1 Task Graph Execution

Unlike `implement`, `implement-spec` treats tickets as a **task graph** with blocking relationships [skills/engineering/implement-spec/SKILL.md:13-13](). This exposes a **frontier** of ready tickets whose blockers are complete, enabling parallel execution [skills/engineering/implement-spec/SKILL.md:13-14](). Each subagent starts with a fresh context window to keep communications sparse and focused [skills/engineering/implement-spec/SKILL.md:15-17]().

Title: "Task Graph and Frontier Execution Flow"
```mermaid
graph TD
    subgraph "SpecificationSpace"
        SPEC["SpecFile (to-spec)"]
    end

    subgraph "TaskGraphSpace"
        T1["TicketA"]
        T2["TicketB"]
        T3["TicketC"]
    end

    subgraph "ExecutionSubagents"
        FRONTIER["ReadyFrontier (T1, T2)"]
        SUBAGENT1["ImplementerSubagentT1 (worktree)"]
        SUBAGENT2["ImplementerSubagentT2 (worktree)"]
        MERGER["MergerSubagent"]
        INTEG["IntegrationBranch"]
        REVIEW["code-review skill SKILL.md"]
    end

    SPEC --> T1
    SPEC --> T2
    T1 --> T3
    T2 --> T3
    SPEC --> FRONTIER
    FRONTIER --> SUBAGENT1
    FRONTIER --> SUBAGENT2
    SUBAGENT1 --> MERGER
    SUBAGENT2 --> MERGER
    MERGER --> INTEG
    INTEG --> REVIEW

    style SPEC fill:#fff,stroke:#333,stroke-width:2px
    style INTEG fill:#fff,stroke:#333,stroke-width:2px
    style REVIEW fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [skills/engineering/implement-spec/SKILL.md:13-37](), [skills/engineering/implement-spec/agents/openai.yaml:4-5]()

### 2.2 Execution Steps

The `implement-spec` skill follows a strict sequence of steps [skills/engineering/implement-spec/SKILL.md:20-42]():

1. **Read Spec and Tickets**: Understand the task graph and blocking relationships [skills/engineering/implement-spec/SKILL.md:23-23]().
2. **Optional Exploration**: Run an exploration subagent to save markdown notes outside the repo [skills/engineering/implement-spec/SKILL.md:25-25]().
3. **Create Integration Branch**: Initialize the integration branch and optionally open a draft PR after the first merge [skills/engineering/implement-spec/SKILL.md:27-27]().
4. **Implementer Subagents**: Launch a fresh background implementer subagent in a separate worktree for each ticket [skills/engineering/implement-spec/SKILL.md:29-29](), [.changeset/implementer-fresh-per-ticket.md:1-5](), invoking `tdd` and merging the integration branch tip before reporting completion [skills/engineering/implement-spec/SKILL.md:30-32]().
5. **Merger Subagent**: Merge completed work into the integration branch [skills/engineering/implement-spec/SKILL.md:34-34]().
6. **Advance Frontier**: Kick off more implementer subagents as the frontier updates to maximize concurrency [skills/engineering/implement-spec/SKILL.md:36-36]().
7. **Code Review**: Run `code-review` on the integration branch and fix all issues using a single fresh implementer subagent [skills/engineering/implement-spec/SKILL.md:38-38](), [.changeset/implementer-fresh-per-ticket.md:1-5]().
8. **Finalization**: Mark PR ready or resolve tickets, then report the integration branch [skills/engineering/implement-spec/SKILL.md:40-40]().
9. **Cleanup**: Clean up all implementer subagent worktrees [skills/engineering/implement-spec/SKILL.md:42-42]().

Sources: [skills/engineering/implement-spec/SKILL.md:20-42](), [.changeset/implementer-fresh-per-ticket.md:1-5]()

### 2.3 Prerequisites

* **Issue Tracker**: Configured via `setup-matt-pocock-skills` [skills/engineering/implement-spec/SKILL.md:9-9]().
* **Tickets with Blocking Edges**: Generated by `to-tickets` to establish the task graph [skills/engineering/implement-spec/SKILL.md:13-14]().
* **Subagent Harness**: Capable of executing background subagents in git worktrees [skills/engineering/implement-spec/SKILL.md:19-29]().

Sources: [skills/engineering/implement-spec/SKILL.md:9-29]()

### 2.4 Integration Branch Management

Concurrency in `implement-spec` relies on the **integration branch**. Subagents base their work on this branch and merge its tip before reporting completion, ensuring fast-forward merges when integrating back [skills/engineering/implement-spec/SKILL.md:30-34]().

Sources: [skills/engineering/implement-spec/SKILL.md:30-34]()

### 2.5 Comparison with `implement` and Limitations

`implement-spec` automates multi-ticket spec execution across parallel worktrees, whereas `/implement` handles a single ticket in the current workspace [skills/engineering/implement/SKILL.md:7-17](), [skills/engineering/implement-spec/SKILL.md:29-32](). Considerations include:
* **End-of-Run Review**: Review happens on the integration branch rather than per-ticket [skills/engineering/implement-spec/SKILL.md:38-38]().
* **Fresh Context & Subagents**: Each ticket and the final code-review fix phase uses a dedicated fresh implementer subagent [skills/engineering/implement-spec/SKILL.md:29-38](), [.changeset/implementer-fresh-per-ticket.md:1-5]().
* **Collision Management**: Worktrees isolate files, but concurrent subagents touching shared files require strict dependency ordering on the task graph frontier [skills/engineering/implement-spec/SKILL.md:13-14]().

Sources: [skills/engineering/implement-spec/SKILL.md:13-38](), [.changeset/implementer-fresh-per-ticket.md:1-5]()

---

# Page: Test-Driven Development

# Test-Driven Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/tdd.md](docs/engineering/tdd.md)
- [skills/engineering/diagnosing-bugs/SKILL.md](skills/engineering/diagnosing-bugs/SKILL.md)
- [skills/engineering/tdd/SKILL.md](skills/engineering/tdd/SKILL.md)
- [skills/productivity/grill-me/SKILL.md](skills/productivity/grill-me/SKILL.md)

</details>



## Purpose and scope

The `tdd` skill is a reference for building features or fixing bugs test-first: write a failing test at an agreed seam, add the minimum implementation to pass it, and repeat in vertical slices [skills/engineering/tdd/SKILL.md:6-8](). This parent page summarizes that loop, its planning and tracer-bullet stages, and the handoff for refactoring. It links to child pages for details on [Writing Good Tests](#4.2.1) and [Mocking at System Boundaries](#4.2.2) [skills/engineering/tdd/SKILL.md:16]().

The skill provides rules for a coding session rather than driving that session itself; another skill, such as `implement`, can apply those rules [docs/engineering/tdd.md:5](). The loop is red-green: refactoring is outside the implementation cycle and belongs to the review stage [skills/engineering/tdd/SKILL.md:34-38](), [docs/engineering/tdd.md:31-32]().

Sources: [skills/engineering/tdd/SKILL.md:6-8](), [skills/engineering/tdd/SKILL.md:16](), [skills/engineering/tdd/SKILL.md:34-38](), [docs/engineering/tdd.md:5](), [docs/engineering/tdd.md:31-32]()

## Workflow Overview

The workflow starts by establishing context and agreeing which public seams to test. It then uses one test and one minimal implementation per slice, beginning with a tracer bullet and repeating for the next behavior [skills/engineering/tdd/SKILL.md:10-10](), [skills/engineering/tdd/SKILL.md:18-24](), [skills/engineering/tdd/SKILL.md:32-37](), [docs/engineering/tdd.md:33-35]().

### TDD Workflow Phases

**Diagram: From seam planning to review**

```mermaid
flowchart TD
    Start["Feature or bug"]
    Planning["Planning: read GLOSSARY.md if present; respect ADRs; agree seams"]
    Red["Red: write one failing test at the agreed seam"]
    Green["Green: add only enough code to pass"]
    Next{"More behavior?"}
    Review["Review stage: refactoring is separate from the TDD loop"]
    Done["Complete"]

    Start --> Planning
    Planning --> Red
    Red --> Green
    Green --> Next
    Next -- "Yes" --> Red
    Next -- "No" --> Review
    Review --> Done
```

Sources: [skills/engineering/tdd/SKILL.md:10](), [skills/engineering/tdd/SKILL.md:18-24](), [skills/engineering/tdd/SKILL.md:34-38](), [docs/engineering/tdd.md:31-35]()

### TDD Skill and Supporting Documentation

The skill’s planning, loop, and review guidance connect to shared design vocabulary and supporting references. The `tdd` skill points to `tests.md` for test examples and `mocking.md` for mocking guidelines; it also directs readers to `codebase-design` when interface shape or seam placement is unclear [skills/engineering/tdd/SKILL.md:16-26](). Refactoring is handled in the review stage rather than the red-green loop [skills/engineering/tdd/SKILL.md:38](), [docs/engineering/tdd.md:31-32]().

**Diagram: TDD guidance mapped to repository entities**

```mermaid
flowchart LR
    Planning["Agree public seams"]
    TDD["skills/engineering/tdd/SKILL.md"]
    Tests["skills/engineering/tdd/tests.md"]
    Mocking["skills/engineering/tdd/mocking.md"]
    Design["codebase-design"]
    Review["code-review"]

    Planning --> TDD
    TDD -->|"test examples"| Tests
    TDD -->|"mocking guidelines"| Mocking
    TDD -->|"interface and seam vocabulary"| Design
    TDD -->|"refactoring stage"| Review
```

Sources: [skills/engineering/tdd/SKILL.md:16-26](), [skills/engineering/tdd/SKILL.md:38](), [docs/engineering/tdd.md:31-32]()

## Phase 1: Planning and Seams

Before testing, read `GLOSSARY.md` if it exists so test names and interface vocabulary fit the project’s domain language, and respect relevant ADRs [skills/engineering/tdd/SKILL.md:10](). Name the public boundaries to test and confirm them with the user; the skill says not to write tests at unconfirmed seams [skills/engineering/tdd/SKILL.md:18-24](). When the interface shape itself is uncertain, consult `codebase-design` for shared terms such as module, interface, depth, and seam [skills/engineering/tdd/SKILL.md:26]().

Sources: [skills/engineering/tdd/SKILL.md:10](), [skills/engineering/tdd/SKILL.md:18-26]()

## Phase 2: Tracer Bullet

The first vertical slice is a tracer bullet: one test and a minimal implementation that exercise a path end to end. Its result informs the next cycle; this contrasts with horizontal slicing, where all tests are written before implementation [docs/engineering/tdd.md:33](), [skills/engineering/tdd/SKILL.md:32]().

**Diagram: One tracer-bullet cycle**

```mermaid
sequenceDiagram
    participant TDD as "tdd"
    participant Test as "Test at agreed seam"
    participant Impl as "Minimal implementation"

    TDD->>Test: "Write failing test"
    Test-->>TDD: "Red: expected behavior is missing"
    TDD->>Impl: "Implement only enough to pass"
    Impl-->>TDD: "Green: test passes"
```

Sources: [skills/engineering/tdd/SKILL.md:36-37](), [docs/engineering/tdd.md:33-35]()

## Phase 3: Incremental Loop

After the tracer bullet, repeat one seam, one test, and one minimal implementation at a time [skills/engineering/tdd/SKILL.md:32-37](). Write the failing test first, and do not add speculative functionality for future tests [skills/engineering/tdd/SKILL.md:36-37](). Expected values should come from an independent source, such as a known-good literal, worked example, or specification, rather than being computed the same way as the implementation [skills/engineering/tdd/SKILL.md:31]().

For details on behavior-focused tests and anti-patterns, see [Writing Good Tests](#4.2.1) [skills/engineering/tdd/SKILL.md:12-16]().

Sources: [skills/engineering/tdd/SKILL.md:31-37](), [skills/engineering/tdd/SKILL.md:12-16]()

## Phase 4: Review and Refactor

Refactoring is not part of the red-green implementation loop. The `tdd` skill places it in the review stage, keeping implementation and review as separate activities [skills/engineering/tdd/SKILL.md:38](), [docs/engineering/tdd.md:31-32](). The child page on this topic focuses on test style and mocking; it does not expand on the review workflow.

Sources: [skills/engineering/tdd/SKILL.md:38](), [docs/engineering/tdd.md:31-32]()

## Per-Cycle Checklist and Quality Criteria

Use this high-level checklist for each cycle. The `tdd` skill’s test-style and mocking references provide the detailed guidance [skills/engineering/tdd/SKILL.md:16]():

- **Agreed seam:** Is this a confirmed public boundary? [skills/engineering/tdd/SKILL.md:20-24]()
- **Red first:** Does the test fail before implementation, for the expected behavior? [skills/engineering/tdd/SKILL.md:36]()
- **One slice:** Is this one test and one minimal implementation, without speculative work? [skills/engineering/tdd/SKILL.md:36-37]()
- **Independent expectation:** Does the expected result come from a source independent of the implementation? [skills/engineering/tdd/SKILL.md:31]()
- **Behavior over internals:** Does the test verify behavior through the public interface? [skills/engineering/tdd/SKILL.md:12-14]()
- **Boundary-aware mocks:** Are mocks confined to system boundaries rather than internal collaborators? [docs/engineering/tdd.md:45]()

For details on what makes a test a useful regression guard, see [Writing Good Tests](#4.2.1). For boundary choices and mocking patterns, see [Mocking at System Boundaries](#4.2.2) [skills/engineering/tdd/SKILL.md:16]().

Sources: [skills/engineering/tdd/SKILL.md:12-16](), [skills/engineering/tdd/SKILL.md:20-24](), [skills/engineering/tdd/SKILL.md:31-37](), [docs/engineering/tdd.md:45]()

---

# Page: Writing Good Tests

# Writing Good Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/engineering/tdd/tests.md](skills/engineering/tdd/tests.md)

</details>



## Purpose and Scope

This page explains the guidance in `skills/engineering/tdd/tests.md`: prefer integration-style tests that verify observable behavior through public interfaces over tests coupled to implementation details. It also covers tautological tests and the characteristics the document identifies for good tests. For mocking guidance, see [Mocking at System Boundaries](4.2.2); for the wider TDD workflow, see [Test-Driven Development](4.2). [skills/engineering/tdd/tests.md:1-77]()

Sources: [skills/engineering/tdd/tests.md:1-77]()

---

## Core Philosophy: Behavior vs Implementation

A good test describes **what** the system does, rather than **how** it does it. The tests guidance calls for testing behavior that users or callers care about, using public APIs, and writing tests that survive internal refactors. [skills/engineering/tdd/tests.md:17-23]()

### Decision Tree: Is This a Good Test?

The decision tree summarizes the tests document’s criteria: use the public interface, verify observable behavior, and avoid deriving the expected result using the same logic as the implementation. A test should also survive refactoring without a behavior change. [skills/engineering/tdd/tests.md:17-23]()

```mermaid
flowchart TD
    Start["Test written"]
    Public{"Uses public API only"}
    Behavior{"Verifies observable behavior"}
    Independent{"Expected value is independent"}
    Refactor{"Survives internal refactoring"}
    Good["Good test"]
    Bad["Implementation-detail or tautological test"]

    Start --> Public
    Public -->|"Yes"| Behavior
    Public -->|"No"| Bad
    Behavior -->|"Yes"| Independent
    Behavior -->|"No"| Bad
    Independent -->|"Yes"| Refactor
    Independent -->|"No"| Bad
    Refactor -->|"Yes"| Good
    Refactor -->|"No"| Bad
```

Sources: [skills/engineering/tdd/tests.md:17-23](), [skills/engineering/tdd/tests.md:38-46](), [skills/engineering/tdd/tests.md:63-77]()

---

## Integration-Style Tests

The guidance describes integration-style tests as tests that exercise real interfaces rather than mocking internal parts. Its checkout example creates a cart, adds a product, calls `checkout`, and checks that the result status is `"confirmed"`. [skills/engineering/tdd/tests.md:5-14]()

### Characteristics

| Characteristic | Meaning in the guidance |
|---|---|
| Behavior-focused | Tests behavior users or callers care about. [skills/engineering/tdd/tests.md:17-20]() |
| Public-interface based | Uses the public API rather than internal parts. [skills/engineering/tdd/tests.md:5-5](), [skills/engineering/tdd/tests.md:20-20]() |
| Refactor-resistant | Survives internal refactors that do not change behavior. [skills/engineering/tdd/tests.md:21-21]() |
| Describes what, not how | Names and assertions focus on the behavior rather than implementation steps. [skills/engineering/tdd/tests.md:22-22]() |
| One logical assertion | Keeps the test focused on one logical assertion. [skills/engineering/tdd/tests.md:23-23]() |

Sources: [skills/engineering/tdd/tests.md:5-23]()

### Example: Good Integration Test

The checkout test is a good example because it drives the cart and checkout through their interfaces, then checks the externally visible status rather than asserting how checkout is implemented. [skills/engineering/tdd/tests.md:8-14]()

Sources: [skills/engineering/tdd/tests.md:8-14]()

### System Mapping: Public Interfaces

This diagram connects natural-language behavior to the function names used in the tests document. The checkout behavior is exercised through `createCart`, `cart.add`, and `checkout`; user retrieval is checked by calling `createUser` and then `getUser`. [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:55-60]()

```mermaid
flowchart LR
    CheckoutBehavior["User can check out with valid cart"]
    CreateCart["createCart"]
    AddProduct["cart.add"]
    Checkout["checkout"]
    Confirmed["result.status is confirmed"]

    RetrieveUserBehavior["Created user can be retrieved"]
    CreateUser["createUser"]
    GetUser["getUser"]
    UserName["retrieved.name is Alice"]

    CheckoutBehavior --> CreateCart
    CreateCart --> AddProduct
    AddProduct --> Checkout
    Checkout --> Confirmed

    RetrieveUserBehavior --> CreateUser
    CreateUser --> GetUser
    GetUser --> UserName
```

Sources: [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:55-60]()

---

## Anti-Patterns

### 1. Implementation-Detail Tests

Implementation-detail tests are coupled to internal structure. The document’s checkout example mocks `paymentService` and checks whether `process` was called with the cart total. Its red flags include mocking internal collaborators, testing private methods, asserting on call counts or order, and tests that break after refactoring without a behavior change. [skills/engineering/tdd/tests.md:25-45]()

Sources: [skills/engineering/tdd/tests.md:25-45]()

### 2. External Verification (Bypassing Interface)

The tests guidance flags verification through external means instead of through the interface. Its example contrasts checking a database row directly after `createUser` with checking that the created user can be retrieved by calling `getUser`. [skills/engineering/tdd/tests.md:45-61]()

Sources: [skills/engineering/tdd/tests.md:45-61]()

### 3. Tautological Tests

A tautological test derives its expected value by repeating the implementation’s logic, so the test can pass by construction. The document contrasts recomputing a total by reducing the input items with asserting against the independent literal `15`. [skills/engineering/tdd/tests.md:63-77]()

Sources: [skills/engineering/tdd/tests.md:63-77]()

---

## Regression Guards and Test Longevity

The guidance describes good tests as behavior-focused, based on public APIs, and able to survive internal refactors. It also calls for an independent expected value and one logical assertion per test. Together, these criteria make a test useful as a regression guard: it checks a behavior contract without binding the test to internal structure or reproducing the implementation’s calculation. [skills/engineering/tdd/tests.md:17-23](), [skills/engineering/tdd/tests.md:63-77]()

### Characteristics of a Reliable Regression Guard

- **Survives refactoring:** A test should remain valid through internal changes that do not change behavior. [skills/engineering/tdd/tests.md:21-21]()
- **Checks behavior:** It verifies behavior users or callers care about through a public API. [skills/engineering/tdd/tests.md:19-20]()
- **Uses an independent expected value:** The expected result should not be recomputed using the same logic as the implementation. [skills/engineering/tdd/tests.md:63-77]()
- **Has a focused assertion:** The guidance recommends one logical assertion per test. [skills/engineering/tdd/tests.md:23-23]()

Sources: [skills/engineering/tdd/tests.md:17-23](), [skills/engineering/tdd/tests.md:63-77]()

---

## Code Comparison: Good vs. Bad

The diagram pairs the examples in `tests.md`: assert checkout’s confirmed status rather than a payment-service call; verify a created user through `getUser` rather than a database query; and compare a calculated total with an independent literal rather than a recomputed sum. [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:29-36](), [skills/engineering/tdd/tests.md:47-77]()

```mermaid
flowchart TB
    BadCheckout["checkout calls paymentService.process"]
    GoodCheckout["user can checkout with valid cart"]

    BadUser["createUser saves to database"]
    GoodUser["createUser makes user retrievable"]

    BadTotal["Expected total recomputed from items"]
    GoodTotal["Expected total is independent literal"]

    BadCheckout -->|"Prefer behavior assertion"| GoodCheckout
    BadUser -->|"Prefer public retrieval interface"| GoodUser
    BadTotal -->|"Prefer independent expected value"| GoodTotal
```

Sources: [skills/engineering/tdd/tests.md:8-14](), [skills/engineering/tdd/tests.md:29-36](), [skills/engineering/tdd/tests.md:47-77]()

---

## Summary of Guidelines

| Principle | Guideline |
|---|---|
| **Behavior over implementation** | Test what the system does, not how it does it. [skills/engineering/tdd/tests.md:22-22]() |
| **Public interfaces** | Exercise real interfaces rather than mocking internal parts. [skills/engineering/tdd/tests.md:5-5]() |
| **Observable behavior** | Verify behavior users or callers care about. [skills/engineering/tdd/tests.md:19-20]() |
| **Refactor resistance** | Prefer tests that survive internal refactors. [skills/engineering/tdd/tests.md:21-21]() |
| **Independent expected values** | Do not derive the expected value by repeating the implementation’s calculation. [skills/engineering/tdd/tests.md:63-77]() |
| **Focused tests** | Keep each test to one logical assertion. [skills/engineering/tdd/tests.md:23-23]() |

Sources: [skills/engineering/tdd/tests.md:1-77]()

---

# Page: Mocking at System Boundaries

# Mocking at System Boundaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/engineering/tdd/mocking.md](skills/engineering/tdd/mocking.md)

</details>



## Purpose and Scope

This page documents the guidance in `skills/engineering/tdd/mocking.md`: mock at system boundaries, pass external dependencies into code rather than creating them internally, and design specific operations as independently mockable functions. It also explains how to use seams—the places where behavior can be substituted—to keep mocks at those boundaries. [skills/engineering/tdd/mocking.md:3-23]()

Sources: [skills/engineering/tdd/mocking.md:3-23]()

---

## The Boundary Principle

The guidance is to mock at **system boundaries**: external APIs, databases (sometimes), time and randomness, and the file system (sometimes). It says not to mock your own classes or modules, internal collaborators, or anything you control. [skills/engineering/tdd/mocking.md:3-14]()

### System Boundary Definition

The file identifies these boundary categories and gives their mocking guidance: [skills/engineering/tdd/mocking.md:3-8]()

| Boundary type | Examples or guidance |
|---|---|
| External APIs | Payment and email APIs; listed as a boundary to mock. [skills/engineering/tdd/mocking.md:3-5]() |
| Databases | Sometimes mock; prefer a test database. [skills/engineering/tdd/mocking.md:6-6]() |
| Time and randomness | Listed as boundaries to mock. [skills/engineering/tdd/mocking.md:7-7]() |
| File system | Sometimes mock. [skills/engineering/tdd/mocking.md:8-8]() |

### Internal Collaborators (Do Not Mock)

Do not mock your own classes or modules, internal collaborators, or other components you control. The boundary rule distinguishes those internal components from external dependencies. [skills/engineering/tdd/mocking.md:10-14]()

Sources: [skills/engineering/tdd/mocking.md:3-14]()

---

## Architecture: Mock vs Real Implementation

This diagram maps the guidance’s system-boundary categories to the example operations and dependencies named in `mocking.md`. It illustrates the boundary principle, not a specific application architecture. [skills/engineering/tdd/mocking.md:3-14, 24-34, 41-53]()

**Diagram: Boundary Categories and Named Code Entities**

```mermaid
graph LR
    payment["Payment API"] --> paymentClient["paymentClient"]
    paymentClient --> processPayment["processPayment(order, paymentClient)"]
    email["Email API"] --> externalApi["External API boundary"]
    database["Database"] --> testDB["Prefer test DB"]
    time["Time and randomness"] --> boundary["System boundary"]
    filesystem["File system"] --> boundary
    processPayment --> internal["Internal code"]
    internal -.->|"Do not mock"| internalCollaborators["Your classes, modules, collaborators"]
```

Sources: [skills/engineering/tdd/mocking.md:3-14, 24-34]()

---

## Dependency Injection Patterns

At a system boundary, pass external dependencies into the function that needs them instead of creating them inside that function. The file contrasts `processPayment(order, paymentClient)`, which receives its client as a parameter, with `processPayment(order)`, which constructs a `StripeClient` using `process.env.STRIPE_KEY`. [skills/engineering/tdd/mocking.md:20-34]()

The injected form exposes the dependency at the function boundary; the internally constructed form does not. This makes the external dependency available to substitute when testing the function. [skills/engineering/tdd/mocking.md:20-34]()

**Diagram: Dependency Flow into `processPayment`**

```mermaid
graph LR
    test["Test"] --> mock["Mock paymentClient"]
    production["Production caller"] --> real["Real payment client"]
    mock --> processPayment["processPayment(order, paymentClient)"]
    real --> processPayment
    processPayment --> charge["paymentClient.charge(order.total)"]
```

Sources: [skills/engineering/tdd/mocking.md:20-34]()

---

## SDK-Style Interface Design

At system boundaries, prefer specific functions for external operations over a generic fetcher with conditional logic. The example SDK-style interface has `getUser`, `getOrders`, and `createOrder`; the generic alternative has one `fetch(endpoint, options)` function. [skills/engineering/tdd/mocking.md:37-53]()

### Interface Pattern Comparison

The specific-operation design allows each function to be mocked independently. The guidance identifies four benefits: each mock returns a specific shape, test setup needs no conditional logic, tests make exercised endpoints easier to see, and each endpoint can have its own type safety. [skills/engineering/tdd/mocking.md:55-59]()

| Interface choice | Shape | Testing implication |
|---|---|---|
| SDK-style | Separate operations such as `api.getUser`, `api.getOrders`, and `api.createOrder`. [skills/engineering/tdd/mocking.md:41-47]() | Each operation is independently mockable. [skills/engineering/tdd/mocking.md:42-47]() |
| Generic fetcher | One `api.fetch(endpoint, options)` operation. [skills/engineering/tdd/mocking.md:49-52]() | Mocking requires conditional logic inside the mock. [skills/engineering/tdd/mocking.md:49-53]() |

**Diagram: External Operations as Code Entities**

```mermaid
graph LR
    boundary["External API boundary"] --> api["api"]
    api --> getUser["getUser(id)"]
    api --> getOrders["getOrders(userId)"]
    api --> createOrder["createOrder(data)"]
    api --> genericFetch["fetch(endpoint, options)"]
    getUser --> mock["Operation-specific mock"]
    getOrders --> mock
    createOrder --> mock
    genericFetch --> conditional["Conditional logic in mock"]
```

Sources: [skills/engineering/tdd/mocking.md:37-59]()

### Benefits of the SDK Approach

- **Specific mock shape:** Each mock returns one specific shape. [skills/engineering/tdd/mocking.md:55-56]()
- **Less conditional test setup:** The design avoids conditional logic in test setup. [skills/engineering/tdd/mocking.md:57-57]()
- **Visible operations:** It is easier to see which endpoints a test exercises. [skills/engineering/tdd/mocking.md:58-58]()
- **Per-endpoint type safety:** Each endpoint can have its own type safety. [skills/engineering/tdd/mocking.md:59-59]()

Sources: [skills/engineering/tdd/mocking.md:55-59]()

---

## Seams and Codebase Design

A seam is the place in the design where a dependency can be supplied or an external operation can be isolated from internal code. In the guidance here, dependency injection creates such a point at the function parameter: `processPayment` receives `paymentClient` rather than constructing it internally. [skills/engineering/tdd/mocking.md:20-34]()

The same boundary-oriented approach applies to external APIs: specific operations such as `getUser`, `getOrders`, and `createOrder` provide distinct points for substitution. Mocks therefore belong at the seams around external dependencies, not around internal collaborators that the guidance says not to mock. [skills/engineering/tdd/mocking.md:10-14, 37-59]()

**Diagram: Boundary Seams from External System to Function Interface**

```mermaid
graph LR
    external["External payment system"] --> seam["Injected dependency seam"]
    seam --> paymentClient["paymentClient"]
    paymentClient --> processPayment["processPayment(order, paymentClient)"]
    processPayment --> internal["Internal implementation"]
    test["Test substitute"] --> seam
```

Sources: [skills/engineering/tdd/mocking.md:10-14, 20-34]()

---

## Boundary Mocking Checklist

- [ ] Is the dependency a system boundary, such as an external API, database, time/randomness, or file system? [skills/engineering/tdd/mocking.md:3-8]()
- [ ] If the dependency is a database or file system, have you considered the guidance that it may be preferable not to mock? [skills/engineering/tdd/mocking.md:6-8]()
- [ ] Are your own classes/modules and internal collaborators left unmocked? [skills/engineering/tdd/mocking.md:10-14]()
- [ ] Are external dependencies passed in rather than created inside the function? [skills/engineering/tdd/mocking.md:20-34]()
- [ ] Does the external interface use specific operations rather than a generic fetcher? [skills/engineering/tdd/mocking.md:37-53]()
- [ ] Do specific operations make mock shapes and exercised endpoints clear without conditional mock logic? [skills/engineering/tdd/mocking.md:55-59]()

Sources: [skills/engineering/tdd/mocking.md:3-59]()

---

# Page: Diagnosing Bugs and Merge Conflicts

# Diagnosing Bugs and Merge Conflicts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/writing-docs.md](.agents/writing-docs.md)
- [CLAUDE.md](CLAUDE.md)
- [docs/engineering/diagnosing-bugs.md](docs/engineering/diagnosing-bugs.md)
- [docs/engineering/resolving-merge-conflicts.md](docs/engineering/resolving-merge-conflicts.md)
- [docs/engineering/setup-matt-pocock-skills.md](docs/engineering/setup-matt-pocock-skills.md)
- [docs/engineering/triage.md](docs/engineering/triage.md)
- [skills/engineering/codebase-design/DEEPENING.md](skills/engineering/codebase-design/DEEPENING.md)
- [skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh](skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh)
- [skills/engineering/domain-modeling/ADR-FORMAT.md](skills/engineering/domain-modeling/ADR-FORMAT.md)

</details>



## Purpose and Scope

The `diagnosing-bugs` skill establishes a rigorous, six-phase diagnostic framework for resolving complex defects and performance regressions `[docs/engineering/diagnosing-bugs.md:1-3]`. It prevents coding agents from prematurely guessing root causes by enforcing a mandatory feedback loop gate before any hypothesis generation or code modification can occur `[docs/engineering/diagnosing-bugs.md:4-5]`. Additionally, this page documents the archived guidance for the legacy `resolving-merge-conflicts` skill, which was removed from the plugin in version 1.3.0 `[docs/engineering/resolving-merge-conflicts.md:1-2]`.

Sources: `[docs/engineering/diagnosing-bugs.md:1-5]`, `[docs/engineering/resolving-merge-conflicts.md:1-2]`

---

## The Six-Phase Diagnosis Loop

The diagnosis loop consists of six sequential phases designed to move from symptom observation to a verified, regression-tested fix `[docs/engineering/diagnosing-bugs.md:3]`.

### Phase 1: Build a Feedback Loop
Before any diagnosis begins, the agent must establish a deterministic, fast feedback loop that can go red on the reported bug and green when fixed `[docs/engineering/diagnosing-bugs.md:4-5]`. Ten primary strategies are supported:
1. **Failing Test:** A unit, integration, or end-to-end test targeting the closest module seam `[docs/engineering/diagnosing-bugs.md:28-28]`.
2. **Curl / HTTP Script:** Direct HTTP requests targeting a running development server `[docs/engineering/diagnosing-bugs.md:29-29]`.
3. **CLI Invocation:** Executing a command with fixture inputs and diffing output against a known-good snapshot `[docs/engineering/diagnosing-bugs.md:30-30]`.
4. **Headless Browser Script:** Automated assertions on the DOM, console, or network using a headless browser `[docs/engineering/diagnosing-bugs.md:31-31]`.
5. **Replayed Capture:** Running saved network payloads or event logs through isolated code paths `[docs/engineering/diagnosing-bugs.md:32-32]`.
6. **Throwaway Harness:** A minimal subset of the system executing a single function call `[docs/engineering/diagnosing-bugs.md:33-33]`.
7. **Property / Fuzz Loop:** Randomised input loops for intermittent or edge-case failures `[docs/engineering/diagnosing-bugs.md:34-34]`.
8. **Bisection Harness:** Automated scripts handed to `git bisect run` `[docs/engineering/diagnosing-bugs.md:35-35]`.
9. **Differential Loop:** Comparing the same input across old and new versions `[docs/engineering/diagnosing-bugs.md:36-36]`.
10. **HITL Bash Script:** A human-in-the-loop bash script template (`skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh`) as a final resort `[docs/engineering/diagnosing-bugs.md:37-37]`.

Sources: `[docs/engineering/diagnosing-bugs.md:26-42]`

### Phase 2: Reproduce and Minimise
The agent executes the loop to confirm the symptom and subsequently minimises the scenario so that every remaining element is strictly required to trigger the failure `[docs/engineering/diagnosing-bugs.md:50-50]`.

Sources: `[docs/engineering/diagnosing-bugs.md:50-50]`

### Phase 3: Hypothesise
The agent generates three to five ranked, falsifiable hypotheses before testing any of them `[docs/engineering/diagnosing-bugs.md:51-51]`. Each hypothesis must explicitly predict the outcome of a specific change and is presented for human ranking `[docs/engineering/diagnosing-bugs.md:51-51]`.

Sources: `[docs/engineering/diagnosing-bugs.md:51-51]`

### Phase 4: Instrument
The agent introduces probes one variable at a time, tagging every debug log with a distinct identifier (e.g., `[DEBUG-a4f2]`) to ensure clean removal later `[docs/engineering/diagnosing-bugs.md:52-52]`.

Sources: `[docs/engineering/diagnosing-bugs.md:52-52]`

### Phase 5: Fix with a Regression Test
A regression test is written prior to applying the fix, provided a valid test seam exists `[docs/engineering/diagnosing-bugs.md:55-56]`. If no appropriate seam exists, the lack of testability is recorded as an architectural deficiency rather than bypassed with low-value mocks `[docs/engineering/diagnosing-bugs.md:55-56]`.

Sources: `[docs/engineering/diagnosing-bugs.md:55-56]`

### Phase 6: Cleanup and Post-Mortem
The agent removes all temporary instrumentation logs, discards throwaway harnesses, verifies the regression test passes, and records the correct hypothesis in the commit message `[docs/engineering/diagnosing-bugs.md:53-53]`.

Sources: `[docs/engineering/diagnosing-bugs.md:53-53]`

---

## Data Flow: Natural Language to Code Entity Space

The transition from human bug reports to concrete code modifications and feedback loops is managed through strict validation gates.

### Diagnosis Execution Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReport["UserBugReport"]
        HypothesisList["RankedHypotheses"]
    end

    subgraph "CodeEntitySpace"
        FeedbackLoop["FeedbackLoop (Test/Script)"]
        Probes["InstrumentedProbes"]
        RegressionTest["RegressionTest"]
        CodeFix["CodeFix"]
    end

    UserReport -->|"diagnosing-bugs"| FeedbackLoop
    FeedbackLoop -->|"confirmsSymptom"| HypothesisList
    HypothesisList -->|"drives"| Probes
    Probes -->|"identifiesRootCause"| CodeFix
    CodeFix -->|"guardedBy"| RegressionTest
```

Sources: `[docs/engineering/diagnosing-bugs.md:3-5]`, `[docs/engineering/diagnosing-bugs.md:50-56]`

---

## Human-in-the-Loop (HITL) Bash Script Template

When bugs cannot be isolated through fully automated tests or scripts, the skill utilises `skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh` [skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh:1-44](). The script exposes helper functions `step` and `capture` to interact with the developer via terminal prompts and output parseable environment variables for the agent `[skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh:9-16]`.

### HITL Script Interaction Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        HumanDev["HumanDeveloper"]
        TerminalPrompt["TerminalPrompt"]
    end

    subgraph "CodeEntitySpace"
        Script["hitl-loop.template.sh"]
        StepFunc["step()"]
        CaptureFunc["capture()"]
        EnvOutput["KEY=VALUE Output"]
    end

    Script -->|"invokes"| StepFunc
    StepFunc -->|"renders"| TerminalPrompt
    TerminalPrompt -->|"waitsForEnter"| HumanDev
    Script -->|"invokes"| CaptureFunc
    CaptureFunc -->|"readsInput"| HumanDev
    CaptureFunc -->|"prints"| EnvOutput
```

Sources: `[skills/engineering/diagnosing-bugs/scripts/hitl-loop.template.sh:1-45]`, `[docs/engineering/diagnosing-bugs.md:37-37]`

---

## Architectural Handoff to Improve Codebase Architecture

If the diagnostic loop reveals that no proper test seam exists to isolate the bug or that excessive instrumentation was required due to poor module depth, the agent triggers the `improve-codebase-architecture` skill (`docs/engineering/diagnosing-bugs.md`) `[docs/engineering/diagnosing-bugs.md:22-22]`. This handoff bridges debugging failures with structural refactoring, leveraging principles from `DEEPENING.md` to establish clean module boundaries and dependency injection patterns `[skills/engineering/codebase-design/DEEPENING.md:1-37]`.

Sources: `[docs/engineering/diagnosing-bugs.md:22-22]`, `[skills/engineering/codebase-design/DEEPENING.md:1-37]`

---

## Archived Guidance: Resolving Merge Conflicts

The legacy `resolving-merge-conflicts` skill was retired in version 1.3.0 `[docs/engineering/resolving-merge-conflicts.md:1-2]`. Modern agents resolve merge and rebase conflicts natively without requiring a specialised tool `[docs/engineering/resolving-merge-conflicts.md:1-2]`.

### Key Principles of the Archived Skill
* **Primary Sources Over Flags:** The skill prohibited resolving conflicts blindly using `--ours`, `--theirs`, or manual text deletion `[docs/engineering/resolving-merge-conflicts.md:21-23]`. It mandated tracing each colliding branch back to its primary sources (commit messages, PRs, tickets) to evaluate developer intent `[docs/engineering/resolving-merge-conflicts.md:7-25]`.
* **Prohibition of `--abort`:** The skill forbade aborting merge operations, requiring the agent to drive every conflict through to a completed commit `[docs/engineering/resolving-merge-conflicts.md:39-41]`.
* **Automated Checks:** Automated test suites, typecheckers, and linters were executed prior to finalising the merge commit `[docs/engineering/resolving-merge-conflicts.md:25-25]`.

Sources: `[docs/engineering/resolving-merge-conflicts.md:1-54]`

---

# Page: Code Review

# Code Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/code-review.md](docs/engineering/code-review.md)
- [skills/engineering/code-review/SKILL.md](skills/engineering/code-review/SKILL.md)
- [skills/engineering/improve-codebase-architecture/SKILL.md](skills/engineering/improve-codebase-architecture/SKILL.md)

</details>



The `code-review` skill provides a rigorous, two-axis evaluation of code changes since a fixed point (commit, branch, tag, or merge-base). It is designed to ensure that code is not only technically sound according to repository conventions (**Standards**) but also functionally correct according to the originating requirements (**Spec**) [skills/engineering/code-review/SKILL.md:2-3]().

Sources: [skills/engineering/code-review/SKILL.md:2-3]()

## Evaluation Methodology: The Two-Axis Approach

The skill avoids the "blended verdict" trap where a passing axis masks a failing one. A change may follow every repo convention but implement the wrong feature, or implement the right feature while violating all style guides [docs/engineering/code-review.md:5-6](). By separating these concerns into parallel sub-agents, the skill ensures that reasoning from one axis does not pollute the other [skills/engineering/code-review/SKILL.md:11-11]().

| | Standards | Spec |
| :--- | :--- | :--- |
| **Question** | Is it built right? | Is it the right thing? |
| **Reads** | The repo's documented standards, plus the smell baseline | The originating issue or spec |
| **Reports** | Documented breaches (can be hard), and smells (always judgement calls) | Missing or partial requirements, scope creep, requirements implemented wrongly |
| **Every finding cites** | The standards file and the rule, or the named smell plus the hunk | The line of the spec |

Sources: [skills/engineering/code-review/SKILL.md:8-11](), [docs/engineering/code-review.md:37-43]()

## Pipeline Implementation and Data Flow

The skill follows a structured execution pipeline managed by `skills/engineering/code-review/SKILL.md`: discovery, parallel execution, and non-merged aggregation.

### 1. Fixed-Point Git Diffing
The skill requires a user-supplied "fixed point" (a commit SHA, branch name, tag, `main`, `HEAD~5`, etc.) [skills/engineering/code-review/SKILL.md:19-19](). It captures a three-dot diff using `git diff <fixed-point>...HEAD` to compare against the merge-base, and retrieves commit logs via `git log <fixed-point>..HEAD --oneline` [skills/engineering/code-review/SKILL.md:21-21](). It validates that the ref resolves (`git rev-parse <fixed-point>`) and that the diff is non-empty before spawning any sub-agents [skills/engineering/code-review/SKILL.md:23-23]().

Sources: [skills/engineering/code-review/SKILL.md:17-24]()

### 2. Discovery Phases
*   **Spec Discovery**: The skill searches for requirements in order: issue references in commit messages (`#123`, `Closes #45`, GitLab `!67`) fetched via the tracker doc, a user-passed path, or a spec file under `docs/`, `specs/`, or `.scratch/` [skills/engineering/code-review/SKILL.md:27-31](). If no spec is found, the user is asked; if none exists, the Spec sub-agent is skipped [skills/engineering/code-review/SKILL.md:31-32]().
*   **Standards Discovery**: It searches the repository for documentation on coding conventions, explicitly incorporating `CODING_STANDARDS.md` or `CONTRIBUTING.md` when present [skills/engineering/code-review/SKILL.md:34-36](). Additionally, it enforces a built-in **Smell Baseline** derived from Fowler's *Refactoring* (ch. 3) covering twelve code smells (e.g., Mysterious Name, Duplicated Code, Feature Envy, Data Clumps, Primitive Obsession, Repeated Switches, Shotgun Surgery, Divergent Change, Speculative Generality, Message Chains, Middle Man, Refused Bequest) [skills/engineering/code-review/SKILL.md:38-57](). Documented repository standards always override the baseline [skills/engineering/code-review/SKILL.md:39-40]().

Sources: [skills/engineering/code-review/SKILL.md:25-57]()

### 3. Parallel Sub-Agent Execution
The skill spawns two independent sub-agents in the foreground and aggregates their reports [skills/engineering/code-review/SKILL.md:58-60]().
*   **Standards Sub-Agent**: Evaluates the diff against discovered standards and the smell baseline, distinguishing hard violations from judgement calls [skills/engineering/code-review/SKILL.md:62-66]().
*   **Spec Sub-Agent**: Evaluates the diff against the identified spec, reporting missing requirements, scope creep, and incorrectly implemented behavior with line citations [skills/engineering/code-review/SKILL.md:68-72]().

Sources: [skills/engineering/code-review/SKILL.md:58-74]()

### 4. Aggregation
Findings are presented under separate `## Standards` and `## Spec` headings without cross-axis merging or reranking [skills/engineering/code-review/SKILL.md:76-78](). The report concludes with a one-line summary of findings and the worst issue within each axis [skills/engineering/code-review/SKILL.md:80-80]().

Sources: [skills/engineering/code-review/SKILL.md:76-80]()

### Code Entity Mapping: Review Logic

Title: "Review Execution Flow"
```mermaid
graph TD
    subgraph "GitEntitySpace"
        REF["FixedPointRefOrSHA"]
        DIFF["gitDiffCommand"]
        LOG["gitLogCommand"]
    end

    subgraph "LogicAndDiscovery"
        DISC_SPEC["IdentifySpecSource"]
        DISC_STD["IdentifyStandards"]
        SMELL["SmellBaselineFowler"]
    end

    subgraph "SubAgentPipeline"
        STD_AGENT["StandardsSubAgent"]
        SPEC_AGENT["SpecSubAgent"]
    end

    REF --> DIFF
    REF --> LOG
    LOG --> DISC_SPEC
    DISC_SPEC --> SPEC_AGENT
    DISC_STD --> STD_AGENT
    SMELL --> STD_AGENT
    DIFF --> STD_AGENT
    DIFF --> SPEC_AGENT
    
    STD_AGENT --> AGG["AggregationNonMerged"]
    SPEC_AGENT --> AGG
```
Sources: [skills/engineering/code-review/SKILL.md:15-79](), [docs/engineering/code-review.md:26-34]()

## System Architecture: Natural Language to Code Entities

The following diagrams bridge natural language space to code entity space by mapping high-level user requests and intents to underlying implementation files, configuration documents, and execution primitives.

Title: "Entity Mapping: NL Invocation to Skill Implementation"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REQ_NL["ReviewChangesSinceMain"]
        REVIEW_WIP["ReviewWorkInProgress"]
    end

    subgraph "CodeEntitySpace"
        SKILL_MD["skills/engineering/code-review/SKILL.md"]
        FRONT_MATTER["SKILL.md Frontmatter Definition"]
        PARALLEL_EXEC["skills/engineering/code-review/SKILL.md Spawns Sub-Agents"]
    end

    REQ_NL -- "triggers" --> SKILL_MD
    REVIEW_WIP -- "parsed by" --> FRONT_MATTER
    SKILL_MD -- "invokes" --> PARALLEL_EXEC
```
Sources: [skills/engineering/code-review/SKILL.md:1-13]()

Title: "Entity Mapping: Discovery Phase to Repository Artifacts"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        SPEC_NL["CheckRequirementsCompliance"]
        STD_NL["CheckCodeCleanliness"]
    end

    subgraph "CodeEntitySpace"
        ISSUE_TRK["docs/agents/issue-tracker.md"]
        SPEC_PATHS["docs/ specs/ .scratch/"]
        STD_DOCS["CODING_STANDARDS.md"]
        SMELL_BASE["Fowler Refactoring Chapter 3 Smell Baseline"]
    end

    SPEC_NL -- "fetched via" --> ISSUE_TRK
    SPEC_NL -- "scanned in" --> SPEC_PATHS
    STD_NL -- "checked against" --> STD_DOCS
    STD_NL -- "fallback baseline" --> SMELL_BASE
```
Sources: [skills/engineering/code-review/SKILL.md:25-57](), [docs/engineering/code-review.md:24-33]()

## Known Rough Edges

### Claude Code Name Collision
Claude Code provides its own built-in `/code-review` command focused on hunting runtime bugs, which collides with and is shadowed by this skill when installed via plain file installation [docs/engineering/code-review.md:50-55](). Users often resolve this by removing built-in Claude Code skills or forking the skill to a custom name [docs/engineering/code-review.md:52-57]().

Sources: [docs/engineering/code-review.md:50-57]()

### Sub-Agent Fan-out Bug
Sub-agents are not explicitly restricted from calling skills in their base prompts, which can cause them to recursively re-invoke `/code-review` and spawn expanding numbers of sub-agents [docs/engineering/code-review.md:59-61](). Workarounds involve appending anti-recursion guards to sub-agent briefs [docs/engineering/code-review.md:61-62]().

Sources: [docs/engineering/code-review.md:59-62](), [skills/engineering/code-review/SKILL.md:60-70]()

### Reviewing in the Same Session
Running `code-review` in the same session that authored the code risks confirmation bias because the context window holds the assumptions that shaped the implementation [docs/engineering/code-review.md:63-65](). It is recommended to execute the review in a fresh, independent session [docs/engineering/code-review.md:63-65]().

Sources: [docs/engineering/code-review.md:63-65]()

---

# Page: Pull Requests and Retrospectives

# Pull Requests and Retrospectives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/implement-spec.md](docs/engineering/implement-spec.md)
- [docs/engineering/pr.md](docs/engineering/pr.md)
- [docs/engineering/retro.md](docs/engineering/retro.md)
- [skills/engineering/pr/CREDITS.md](skills/engineering/pr/CREDITS.md)
- [skills/engineering/pr/SKILL.md](skills/engineering/pr/SKILL.md)
- [skills/engineering/pr/agents/openai.yaml](skills/engineering/pr/agents/openai.yaml)
- [skills/engineering/retro/SKILL.md](skills/engineering/retro/SKILL.md)
- [skills/engineering/retro/agents/openai.yaml](skills/engineering/retro/agents/openai.yaml)

</details>



This page documents two skills used around the end of implementation work: `pr`, which defines the structure of a pull request body, and `retro`, which proposes improvements to the agent’s environment based on a coding session. `pr` is a format reference, not a PR-management workflow; `retro` proposes changes but does not apply them automatically. [docs/engineering/pr.md:1-5](), [docs/engineering/retro.md:1-6]()

Sources: [docs/engineering/pr.md:1-5](), [docs/engineering/retro.md:1-6]()

---

## The `pr` Skill: Pull Request Body Architecture

The `pr` skill defines a PR body format with three sections: **Summary**, **Evidence**, and **Merge Danger**. It does not push branches, open PRs, or determine what changes belong in one; it describes the body an agent should write. [docs/engineering/pr.md:1-5](), [skills/engineering/pr/SKILL.md:12-33]()

### What it Does

The body is designed to help reviewers understand a change quickly, before they inspect the diff. Its three sections serve distinct purposes: [docs/engineering/pr.md:17-25](), [skills/engineering/pr/SKILL.md:35-41]()

- **Summary** presents the change using the smallest useful visual, such as pseudocode, a call tree, a component tree, a file tree, a Mermaid diagram, or a shaped diff. Keep explanatory prose brief and place each visual next to the text it supports. [docs/engineering/pr.md:5-5](), [skills/engineering/pr/SKILL.md:39-41](), [skills/engineering/pr/SKILL.md:93-117](), [skills/engineering/pr/SKILL.md:152-156]()
- **Evidence** shows a before-and-after comparison. For visual changes, screenshots are preferred when available; for other changes, use execution-based evidence such as the exact test result or changed console output. A general statement that tests pass is not a before-and-after demonstration. [docs/engineering/pr.md:22-22](), [docs/engineering/pr.md:57-59](), [skills/engineering/pr/SKILL.md:158-164]()
- **Merge Danger** states whether the change is a **one-way door** or a **two-way door**, and identifies its **blast radius**. A two-way door is cheap to reverse; a one-way door involves a destructive action or a hard-to-reverse decision. Blast radius describes what could be affected if the change is wrong. [docs/engineering/pr.md:23-25](), [skills/engineering/pr/SKILL.md:166-170]()

The door classification is intended to make the author’s risk assessment visible for reviewers to challenge. Reviewers should be particularly cautious when the author labels a change as a low-risk two-way door, since rollback does not necessarily reverse external effects or data writes. [docs/engineering/pr.md:25-25](), [docs/engineering/pr.md:29-31]()

Sources: [docs/engineering/pr.md:5-5](), [docs/engineering/pr.md:17-25](), [docs/engineering/pr.md:29-31](), [docs/engineering/pr.md:57-59](), [skills/engineering/pr/SKILL.md:35-41](), [skills/engineering/pr/SKILL.md:93-117](), [skills/engineering/pr/SKILL.md:152-170]()

### When to Reach for It

Invoke `/pr` when a branch is ready for a reviewer-facing PR body, or let the agent use the skill when it is writing one. If code has not yet been reviewed, the documented recommendation is to run `code-review` first. The `pr` skill writes the body only: it does not open the PR, process review comments, or keep the body synchronized as the PR changes. [docs/engineering/pr.md:7-15](), [docs/engineering/pr.md:33-35](), [docs/engineering/pr.md:49-55]()

Sources: [docs/engineering/pr.md:7-15](), [docs/engineering/pr.md:33-35](), [docs/engineering/pr.md:49-55]()

### PR Body Template and Structure

The skill’s template specifies the order and expected content of the three sections. The body should start with **Summary**, without a preamble. The **Evidence** section pairs a before state with an after state, and **Merge Danger** states both the door classification and blast radius. [skills/engineering/pr/SKILL.md:12-33](), [skills/engineering/pr/SKILL.md:35-37](), [docs/engineering/pr.md:65-70]()

| Section | Required information | Guidance |
| --- | --- | --- |
| **Summary** | A visual or concise representation of the change | Choose the smallest view that makes the key point clear. |
| **Evidence** | Before-and-after evidence | Use screenshots for visual changes when practical; otherwise use execution-based evidence. |
| **Merge Danger** | Door classification and blast radius | State whether the change is one-way or two-way, then identify what could be affected. |

[skills/engineering/pr/SKILL.md:15-33](), [skills/engineering/pr/SKILL.md:39-41](), [skills/engineering/pr/SKILL.md:158-170]()

#### Summary Visual Options

The skill offers several ways to represent the change. These are options, not a checklist: use one or more as appropriate, and avoid overwhelming the reviewer with unnecessary visuals. [skills/engineering/pr/SKILL.md:43-51](), [skills/engineering/pr/SKILL.md:53-61](), [skills/engineering/pr/SKILL.md:63-79](), [skills/engineering/pr/SKILL.md:81-93](), [skills/engineering/pr/SKILL.md:143-156]()

| Visual | Best suited to |
| --- | --- |
| **Pseudocode** | Logic or an algorithm |
| **Call tree** | Runtime control flow |
| **Component tree** | UI structure, relevant state, and module boundaries |
| **File tree** | File responsibilities or broad file-layout refactors |
| **Mermaid diagram** | Component interaction, control flow, or data flow |
| **Shaped diff** | Showing what changes when the surrounding structure already exists |

The skill also recommends showing a complete block when most of it is new, when omitted context would hide ownership or ordering, or when the reader needs a copyable target shape. [skills/engineering/pr/SKILL.md:93-141]()

Sources: [skills/engineering/pr/SKILL.md:43-93](), [skills/engineering/pr/SKILL.md:143-156]()

### Diagram: `pr` Request-to-Body Flow

This diagram maps a natural-language request to the skill’s PR-body sections and the resulting review artifact.

```mermaid
flowchart TD
    UserRequest["Request to write a PR body"] --> Skill["skills/engineering/pr/SKILL.md"]
    Skill --> Summary["Summary: smallest useful visual"]
    Skill --> Evidence["Evidence: before and after"]
    Skill --> Danger["Merge Danger: door and blast radius"]
    Summary --> Body["Markdown PR body"]
    Evidence --> Body
    Danger --> Body
    Body --> Reviewer["Reviewer scans the change and risk"]
```

Sources: [docs/engineering/pr.md:1-5](), [docs/engineering/pr.md:17-25](), [skills/engineering/pr/SKILL.md:12-33]()

### Credits

The Summary section’s menu of visuals and its placement guidance are attributed to Dex Horthy’s `show-me` skill. The material is reproduced in the `pr` skill rather than introduced as a runtime dependency, so the skill can be installed independently. [skills/engineering/pr/CREDITS.md:1-3]()

Sources: [skills/engineering/pr/CREDITS.md:1-3]()

---

## The `retro` Skill: Post-Session Improvement Loop

The `retro` skill reviews a coding session and proposes improvements to the agent’s environment for future runs. It uses the current session by default, or a session specified by the user, and grounds its candidates in the session record. It does not directly fix code, and no proposed change is applied until the user chooses a candidate. [docs/engineering/retro.md:1-6](), [skills/engineering/retro/SKILL.md:7-14]()

### What it Does

`retro` is user-invoked: its `SKILL.md` sets `disable-model-invocation: true`, and its OpenAI interface configuration sets `policy.allow_implicit_invocation: false`. Its procedure first calls `writing-for-agents` for the writing style guide, then reads the requested session’s primary sources (defaulting to the current session), identifies improvement candidates, and presents them in severity order. [skills/engineering/retro/SKILL.md:1-14](), [skills/engineering/retro/SKILL.md:25-25](), [skills/engineering/retro/agents/openai.yaml:1-5]()

| Session finding | Candidate improvement |
| --- | --- |
| The agent took too long to find a file or fact | Add a navigation pointer from a file the agent already reads. |
| A mistake could have been caught automatically | Add or wire an automated check, such as linting, typing, tests, a pre-commit hook, or CI. |
| A reviewer missed a judgment-call mistake | Consider a reviewer-facing rule in `CODING_STANDARDS.md`. |
| A steering file is large or contains instructions that change nothing | Move useful steering out of global files or remove no-ops. |
| A tool call was expensive for its result | Streamline or replace the tool. |
| The agent lacked access to necessary information | Consider widening access, such as making development logs available in a file. |

[docs/engineering/retro.md:13-29](), [skills/engineering/retro/SKILL.md:15-23]()

Before recommending an automated check, the procedure reads the repository’s existing check commands and CI workflow. If no pre-commit hook or CI job runs the repository’s lint, typecheck, and test command, that missing guardrail can itself be a finding. Mechanical violations should be enforced by deterministic checks; prose standards are reserved for genuine judgment calls that a check cannot substitute for. [skills/engineering/retro/SKILL.md:17-19](), [docs/engineering/retro.md:29-29]()

`retro` is deliberately a proposal loop, not an automatic environment mutator. The user selects which candidates to adopt, and should verify a proposed check against the repository before allowing it to block merges. Findings should be traceable to specific moments in the session record rather than accepted as generic advice. [docs/engineering/retro.md:33-43](), [skills/engineering/retro/SKILL.md:13-14](), [skills/engineering/retro/SKILL.md:25-25]()

Sources: [docs/engineering/retro.md:1-6](), [docs/engineering/retro.md:13-29](), [docs/engineering/retro.md:33-43](), [skills/engineering/retro/SKILL.md:1-25](), [skills/engineering/retro/agents/openai.yaml:1-5]()

### Implementation vs. Reviewer Context Pressure

The skill separates implementation from review. The implementation agent explores, writes code, and debugs failures, so its context is under greater pressure. The reviewer receives a diff and has more room to apply standards. Accordingly, `retro` directs judgment-call rules toward reviewer-facing standards rather than adding them to `AGENTS.md` or `CLAUDE.md`, which are loaded into agent context broadly and should be used sparingly, usually for navigation pointers. [docs/engineering/retro.md:27-29](), [skills/engineering/retro/SKILL.md:29-43]()

For a mechanical violation, the preferred fix is a deterministic check rather than a prose instruction. For a genuine judgment call, `CODING_STANDARDS.md` is a possible destination; the skill does not ship that file, but proposes creating it if a suitable reviewer rule is needed. [docs/engineering/retro.md:29-29](), [docs/engineering/retro.md:53-55](), [skills/engineering/retro/SKILL.md:18-19](), [skills/engineering/retro/SKILL.md:39-43]()

Sources: [docs/engineering/retro.md:27-29](), [docs/engineering/retro.md:53-55](), [skills/engineering/retro/SKILL.md:18-19](), [skills/engineering/retro/SKILL.md:29-43]()

### Diagram: `retro` Session-to-Improvement Flow

This diagram connects the user’s retrospective request to the skill’s defined procedure and candidate destinations. Candidate changes remain subject to user selection.

```mermaid
flowchart TD
    UserRequest["User invokes /retro"] --> RetroSkill["skills/engineering/retro/SKILL.md"]
    RetroSkill --> StyleGuide["Call writing-for-agents"]
    RetroSkill --> SessionRecord["Read specified session or current session"]
    SessionRecord --> Candidates["Find and rank session-grounded candidates"]
    Candidates --> UserChoice["Present candidates for user selection"]
    UserChoice --> Navigation["Navigation pointer"]
    UserChoice --> Check["Automated check or guardrail"]
    UserChoice --> Standards["Reviewer-facing coding standard"]
    UserChoice --> Access["Improved information access or tool"]
    Navigation --> NextRun["Improved environment for a future run"]
    Check --> NextRun
    Standards --> NextRun
    Access --> NextRun
```

Sources: [skills/engineering/retro/SKILL.md:7-25](), [skills/engineering/retro/SKILL.md:37-44](), [docs/engineering/retro.md:13-29]()

---

## Archived and Removed Skills

The repository outline identifies archived guidance for resolving merge conflicts, but the files provided for this page do not include that archived document or establish which skills have been removed. For that reason, this page does not describe the archived guidance’s behavior or assert a specific removal history. The `pr` documentation does state that `pr` itself does not resolve review comments or manage an open PR; it only writes the body. [docs/engineering/pr.md:49-55]()

Sources: [docs/engineering/pr.md:49-55]()

---

# Page: Design Vocabulary and Codebase Health

# Design Vocabulary and Codebase Health

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/codebase-design.md](docs/engineering/codebase-design.md)
- [docs/engineering/domain-modeling.md](docs/engineering/domain-modeling.md)
- [skills/engineering/code-review/SKILL.md](skills/engineering/code-review/SKILL.md)
- [skills/engineering/improve-codebase-architecture/SKILL.md](skills/engineering/improve-codebase-architecture/SKILL.md)

</details>



## Purpose and scope

This page introduces the shared design vocabulary and domain-language discipline used by engineering skills, then shows how `improve-codebase-architecture` applies those foundations in an ongoing refinement loop. It is a high-level overview; see the child pages for detailed procedures and artifact formats. [docs/engineering/codebase-design.md:1-5]()

Sources: [docs/engineering/codebase-design.md:1-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:7-15]()

---

## Design Vocabulary: The Foundation

The design vocabulary and domain model address different questions: `codebase-design` names the shape of modules and their interfaces, while `domain-modeling` helps a team settle precise terms for the concepts its software represents. The architecture-refinement skill uses both: it relies on the design vocabulary for architectural suggestions and on `GLOSSARY.md` and ADRs to keep those suggestions grounded in the project’s language and prior decisions. [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:11-15]()

Sources: [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:11-15]()

### Codebase Design: Deep Modules and Seams

`codebase-design` defines terms for discussing module shape, including **module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, and **locality**. It is a reference rather than a workflow: it supplies vocabulary and principles that other skills can use when guiding design work. [docs/engineering/codebase-design.md:2-5]()

For details, see [Codebase Design: Deep Modules and Seams](#5.1).

**Design vocabulary and relationships**

```mermaid
graph TD
    Module["Module"]
    Interface["Interface"]
    Depth["Depth"]
    Seam["Seam"]
    Adapter["Adapter"]
    Leverage["Leverage"]
    Locality["Locality"]

    Module --> Interface
    Module --> Depth
    Interface --> Seam
    Seam --> Adapter
    Depth --> Leverage
    Depth --> Locality
```

Sources: [docs/engineering/codebase-design.md:23-46]()

### Domain Modeling, GLOSSARY.md and ADRs

`domain-modeling` actively sharpens a project’s **ubiquitous language**: it challenges vague or conflicting terms and writes settled vocabulary to `GLOSSARY.md` during the conversation. It treats the glossary and ADRs as different artifacts: the glossary records terms, while an ADR is offered only when a decision meets the skill’s criteria. [docs/engineering/domain-modeling.md:1-5](), [docs/engineering/domain-modeling.md:22-44]()

For details, see [Domain Modeling, GLOSSARY.md and ADRs](#5.2).

**Domain vocabulary and decision records**

```mermaid
graph LR
    DomainModeling["domain-modeling"]
    Glossary["GLOSSARY.md"]
    ADRs["docs/adr/"]
    Code["Project code"]

    DomainModeling -->|"Settles terms inline"| Glossary
    DomainModeling -->|"Offers qualifying decisions"| ADRs
    DomainModeling -->|"Cross-references claims"| Code
```

Sources: [docs/engineering/domain-modeling.md:3-5](), [docs/engineering/domain-modeling.md:24-44](), [docs/engineering/domain-modeling.md:46-50]()

---

## Continuous Architectural Refinement

Architectural refinement applies the vocabulary and domain model to codebase friction over time. `improve-codebase-architecture` looks for opportunities to deepen shallow modules, with the stated aims of improving testability and AI navigability. Its process uses the project’s glossary and ADRs as context, then presents candidates for the user to choose before moving into a grilling loop. [skills/engineering/improve-codebase-architecture/SKILL.md:7-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-64]()

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:7-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-64]()

### Improving Codebase Architecture

The skill’s high-level loop is to scope the exploration, inspect the code for friction, present candidate deepening opportunities in an HTML report, and ask the user which candidate to explore. After the user chooses, the skill uses `grilling` to examine the design and `domain-modeling` to keep the domain model current as decisions settle. [skills/engineering/improve-codebase-architecture/SKILL.md:18-35](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

For details, see [Improving Codebase Architecture](#5.3).

**Architectural refinement flow**

```mermaid
graph TD
    Explore["Explore"]
    Scope["Scope with YAGNI"]
    Context["Read GLOSSARY.md and ADRs"]
    Friction["Identify architectural friction"]
    DeletionTest["Apply deletion test"]
    Report["Present candidates in HTML report"]
    Select["User selects candidate"]
    Grill["grilling"]
    Update["domain-modeling updates GLOSSARY.md as needed"]

    Explore --> Scope
    Scope --> Context
    Context --> Friction
    Friction --> DeletionTest
    DeletionTest --> Report
    Report --> Select
    Select --> Grill
    Grill --> Update
```

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:18-35](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

### Bridging Natural Language Space to Code Entities

The glossary gives names to domain concepts; the domain-modeling skill cross-references statements about how those concepts work against project code. The provided documentation does not specify particular domain entities or source-code paths, so the diagram maps the vocabulary and its documented artifacts to the actual skill files rather than inventing application-specific names. [docs/engineering/domain-modeling.md:3-5](), [docs/engineering/domain-modeling.md:24-29](), [docs/engineering/domain-modeling.md:46-50]()

**Natural language to code entity mapping: domain vocabulary**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Term["Settled domain term"]
        Decision["Architectural decision"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        DomainSkill["skills/engineering/domain-modeling/SKILL.md"]
        GlossaryDoc["docs/engineering/domain-modeling.md"]
        AdrPath["docs/adr/"]
    end

    Term -->|"Maintained by"| DomainSkill
    Term -->|"Artifact rules documented in"| GlossaryDoc
    Decision -->|"Recorded under"| AdrPath
```

Sources: [docs/engineering/domain-modeling.md:1-5](), [docs/engineering/domain-modeling.md:24-44]()

`improve-codebase-architecture` connects domain names to architectural suggestions: it directs the skill to use `GLOSSARY.md` vocabulary for domain concepts and `codebase-design` vocabulary for architecture. The diagram links those named vocabulary sources to the actual skill and documentation paths. [skills/engineering/improve-codebase-architecture/SKILL.md:11-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:54-58]()

**Natural language to code entity mapping: architecture vocabulary**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Deepening["Deepening opportunity"]
        ModuleTerms["module, interface, depth, seam"]
        DomainTerms["GLOSSARY.md vocabulary"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ArchitectureSkill["skills/engineering/codebase-design/SKILL.md"]
        DesignDocs["docs/engineering/codebase-design.md"]
        ImprovementSkill["skills/engineering/improve-codebase-architecture/SKILL.md"]
    end

    Deepening -->|"Uses architecture terms from"| ArchitectureSkill
    ModuleTerms -->|"Defined in"| DesignDocs
    DomainTerms -->|"Applied by"| ImprovementSkill
```

Sources: [docs/engineering/codebase-design.md:2-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:11-15](), [skills/engineering/improve-codebase-architecture/SKILL.md:54-58]()

---

Together, these skills supply shared terms for discussing domain concepts and module design, then apply those terms in a user-guided architectural refinement loop. [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

For full technical details, see:
- [Codebase Design: Deep Modules and Seams](#5.1)
- [Domain Modeling, GLOSSARY.md and ADRs](#5.2)
- [Improving Codebase Architecture](#5.3)

Sources: [docs/engineering/codebase-design.md:2-5](), [docs/engineering/domain-modeling.md:1-5](), [skills/engineering/improve-codebase-architecture/SKILL.md:18-27](), [skills/engineering/improve-codebase-architecture/SKILL.md:37-71]()

---

# Page: Codebase Design: Deep Modules and Seams

# Codebase Design: Deep Modules and Seams

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/codebase-design.md](docs/engineering/codebase-design.md)
- [docs/engineering/domain-modeling.md](docs/engineering/domain-modeling.md)
- [skills/engineering/codebase-design/DESIGN-IT-TWICE.md](skills/engineering/codebase-design/DESIGN-IT-TWICE.md)
- [skills/engineering/codebase-design/SKILL.md](skills/engineering/codebase-design/SKILL.md)
- [skills/engineering/domain-modeling/SKILL.md](skills/engineering/domain-modeling/SKILL.md)
- [skills/engineering/research/SKILL.md](skills/engineering/research/SKILL.md)

</details>



## Purpose and Scope

This page documents the `codebase-design` skill’s vocabulary for shaping modules and placing seams. The skill is a reference, not a workflow: it provides shared terms and principles but does not run a design loop, produce an artifact, or ask questions [docs/engineering/codebase-design.md:1-5](). Its aim is to help designers place a small interface around substantial behavior, giving callers leverage and maintainers locality [skills/engineering/codebase-design/SKILL.md:6-8]().

Use `codebase-design` when you know which code you want to reshape and need to reason about its interface or seam. Use `improve-codebase-architecture` to find candidate modules, `domain-modeling` when the problem is domain terminology, and a driver such as grilling when you want the design challenged through a process [docs/engineering/codebase-design.md:7-21](). `DEEPENING.md` and `DESIGN-IT-TWICE.md` extend the vocabulary with guidance for dependency-aware deepening and exploring alternative interfaces [docs/engineering/codebase-design.md:39-46]().

Sources: [docs/engineering/codebase-design.md:1-21](), [docs/engineering/codebase-design.md:39-46](), [skills/engineering/codebase-design/SKILL.md:6-8]()

## Core Glossary

The skill asks designers to use these terms precisely rather than substituting overloaded words such as “component,” “service,” “API,” or “boundary” [skills/engineering/codebase-design/SKILL.md:10-28](). The definitions describe relationships among a module’s interface, implementation, seam, and adapters—not a particular programming language construct [skills/engineering/codebase-design/SKILL.md:97-109]().

| Term | Definition |
| :--- | :--- |
| **Module** | Anything with an interface and an implementation: a function, class, package, or slice spanning tiers. The term is deliberately scale-agnostic [skills/engineering/codebase-design/SKILL.md:14-14](). |
| **Interface** | Everything a caller must know to use the module correctly: its type-level surface, invariants, ordering constraints, error modes, required configuration, and performance characteristics [skills/engineering/codebase-design/SKILL.md:16-16](). |
| **Depth** | Leverage at the interface: how much behavior a caller or test can exercise per unit of interface it must learn. A deep module hides substantial behavior behind a small interface; a shallow module exposes an interface nearly as complex as its implementation [skills/engineering/codebase-design/SKILL.md:20-20](). |
| **Seam** | A place where behavior can be changed without editing the code at that location. It is where the module’s interface lives; choosing its location is a separate design decision from choosing what the module implements [skills/engineering/codebase-design/SKILL.md:22-22](). |
| **Adapter** | A concrete thing that satisfies an interface at a seam. “Adapter” names the role it fills, not what it is made of [skills/engineering/codebase-design/SKILL.md:18-18](), [skills/engineering/codebase-design/SKILL.md:24-24](). |
| **Leverage** | The capability callers get from depth: more behavior for each unit of interface they learn [skills/engineering/codebase-design/SKILL.md:26-26](). |
| **Locality** | The benefit depth gives maintainers: changes, bugs, knowledge, and verification concentrate in one place, so one fix can cover every caller [skills/engineering/codebase-design/SKILL.md:28-28](). |

The skill rejects measuring depth as a ratio of implementation lines to interface lines, because that can reward padding the implementation. It instead defines depth in terms of leverage at the interface [skills/engineering/codebase-design/SKILL.md:20-20](), [skills/engineering/codebase-design/SKILL.md:105-109]().

Sources: [skills/engineering/codebase-design/SKILL.md:10-28](), [skills/engineering/codebase-design/SKILL.md:97-109]()

## Deep vs Shallow Structure

A deep module concentrates substantial behavior behind a small interface; a shallow one exposes a large or complex interface for relatively little hidden behavior. Depth is a property of the interface, not the implementation: a module may contain small, swappable internal parts without exposing those parts to callers [skills/engineering/codebase-design/SKILL.md:30-64](). When designing an interface, ask whether you can reduce its methods, simplify its parameters, or hide more complexity inside the module [skills/engineering/codebase-design/SKILL.md:54-58]().

**Diagram: Deep and shallow module shapes**

```mermaid
graph TD
    subgraph DeepModule["Deep module"]
        SmallInterface["Small interface"]
        DeepImplementation["Substantial behavior hidden inside"]
        SmallInterface --> DeepImplementation
    end
    subgraph ShallowModule["Shallow module"]
        LargeInterface["Large or complex interface"]
        ThinImplementation["Little behavior hidden inside"]
        LargeInterface --> ThinImplementation
    end
```

Sources: [skills/engineering/codebase-design/SKILL.md:30-58](), [docs/engineering/codebase-design.md:29-31]()

## Mapping Concepts to Code Space

The design vocabulary is connected to concrete repository references: the skill defines the terms, the engineering documentation summarizes them, and the supporting files extend the guidance for deepening candidates and alternative interface designs [skills/engineering/codebase-design/SKILL.md:10-28](), [skills/engineering/codebase-design/SKILL.md:111-114](), [docs/engineering/codebase-design.md:23-46]().

**Diagram: Natural-language concepts mapped to code entities**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural language space"]
        DeepModule["Deep module"]
        Seam["Seam"]
        Leverage["Leverage"]
        Locality["Locality"]
        DomainLanguage["Ubiquitous language"]
    end
    subgraph CodeEntitySpace["Code entity space"]
        Skill["skills/engineering/codebase-design/SKILL.md"]
        Docs["docs/engineering/codebase-design.md"]
        Deepening["skills/engineering/codebase-design/DEEPENING.md"]
        DesignTwice["skills/engineering/codebase-design/DESIGN-IT-TWICE.md"]
        DomainSkill["skills/engineering/domain-modeling/SKILL.md"]
        Glossary["GLOSSARY.md"]
    end
    DeepModule --> Skill
    Seam --> Skill
    Leverage --> Docs
    Locality --> Docs
    Deepening --> Skill
    DesignTwice --> Skill
    DomainLanguage --> DomainSkill
    DomainSkill --> Glossary
```

Sources: [skills/engineering/codebase-design/SKILL.md:6-28](), [skills/engineering/codebase-design/SKILL.md:111-114](), [docs/engineering/codebase-design.md:23-46](), [skills/engineering/domain-modeling/SKILL.md:8-8](), [skills/engineering/domain-modeling/SKILL.md:60-64]()

## Deepening Strategies and Dependency Mapping

`DEEPENING.md` is a supporting reference for classifying a deepening candidate’s dependencies into four categories: in-process, local-substitutable, remote-but-owned, and true-external. The skill says the category informs how to test the deepened module across its seam [docs/engineering/codebase-design.md:46-46](). The provided skill content points readers to `DEEPENING.md` for dependency categories, seam discipline, and replace-don’t-layer testing; detailed procedures in that file are not reproduced here [skills/engineering/codebase-design/SKILL.md:111-114]().

| Dependency category | What the category distinguishes |
| :--- | :--- |
| **In-process** | Dependencies that operate within the process [docs/engineering/codebase-design.md:46-46](). |
| **Local-substitutable** | Dependencies for which a local substitute can be used [docs/engineering/codebase-design.md:46-46](). |
| **Remote-but-owned** | Remote dependencies that are owned by the system being designed [docs/engineering/codebase-design.md:46-46](). |
| **True-external** | Dependencies that are external to the system being designed [docs/engineering/codebase-design.md:46-46](). |

This classification is a prompt to make the seam and test strategy explicit; it does not, by itself, prescribe a particular adapter implementation [docs/engineering/codebase-design.md:46-46](). The general seam rule remains: avoid introducing a seam until behavior actually varies across it [skills/engineering/codebase-design/SKILL.md:65-65]().

**Diagram: Dependency categories and code references**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural language space"]
        InProcess["In-process"]
        LocalSubstitutable["Local-substitutable"]
        RemoteOwned["Remote-but-owned"]
        TrueExternal["True-external"]
    end
    subgraph CodeEntitySpace["Code entity space"]
        DeepeningFile["skills/engineering/codebase-design/DEEPENING.md"]
        SkillFile["skills/engineering/codebase-design/SKILL.md"]
        DesignDocs["docs/engineering/codebase-design.md"]
    end
    InProcess --> DeepeningFile
    LocalSubstitutable --> DeepeningFile
    RemoteOwned --> DeepeningFile
    TrueExternal --> DeepeningFile
    DeepeningFile --> SkillFile
    DeepeningFile --> DesignDocs
```

Sources: [docs/engineering/codebase-design.md:46-46](), [skills/engineering/codebase-design/SKILL.md:65-65](), [skills/engineering/codebase-design/SKILL.md:111-114]()

## Principles for Testability

The design vocabulary yields several practical checks:

1. **The interface is the test surface.** Callers and tests should cross the same seam. If a test must reach past the interface, the module may have the wrong shape [skills/engineering/codebase-design/SKILL.md:64-64]().
2. **Apply the deletion test.** Imagine deleting the module. If complexity disappears, the module may be a pass-through. If complexity reappears across its callers, the module was hiding real complexity [skills/engineering/codebase-design/SKILL.md:63-63]().
3. **Require a real seam.** One adapter can indicate a hypothetical seam; two adapters indicate a seam with actual variation. Do not introduce a seam without something varying across it [skills/engineering/codebase-design/SKILL.md:65-65]().
4. **Accept dependencies rather than creating them.** Injecting dependencies makes them available to the module from outside instead of tying the module to dependencies it constructs internally [skills/engineering/codebase-design/SKILL.md:67-81]().
5. **Prefer returned results to hidden side effects where appropriate.** The skill illustrates returning a calculated result as easier to test than mutating input state [skills/engineering/codebase-design/SKILL.md:83-93]().
6. **Keep the surface area small.** Fewer methods and parameters reduce the interface callers must learn and the setup required for tests [skills/engineering/codebase-design/SKILL.md:95-95]().

Sources: [skills/engineering/codebase-design/SKILL.md:62-95]()

## Design It Twice Process

`DESIGN-IT-TWICE.md` is a supporting procedure for cases where the user wants alternative interfaces for a chosen deepening candidate. It is based on the idea that the first design may not be the best, and uses the vocabulary of module, interface, seam, adapter, and leverage [skills/engineering/codebase-design/DESIGN-IT-TWICE.md:1-5](). The process frames the candidate, explores multiple designs in parallel, and compares them on depth, locality, and seam placement [skills/engineering/codebase-design/DESIGN-IT-TWICE.md:7-44]().

1. **Frame the problem space.** Explain the constraints an interface must satisfy, the dependencies it relies on and their categories, and an illustrative sketch. Show the explanation to the user before moving on [skills/engineering/codebase-design/DESIGN-IT-TWICE.md:9-17]().
2. **Spawn sub-agents.** Start at least three agents in parallel with fresh context windows. Give them radically different interface-design constraints, such as minimizing the interface, maximizing flexibility, optimizing for the common caller, or using ports and adapters where applicable [skills/engineering/codebase-design/DESIGN-IT-TWICE.md:19-30](). Each design should describe its interface and usage, what it hides behind the seam, its dependency and adapter strategy, and trade-offs in leverage [skills/engineering/codebase-design/DESIGN-IT-TWICE.md:32-38]().
3. **Present and compare.** Present the designs in sequence, compare depth, locality, and seam placement, then recommend the strongest design or a hybrid [skills/engineering/codebase-design/DESIGN-IT-TWICE.md:40-44]().

**Diagram: Design It Twice sequence**

```mermaid
sequenceDiagram
    participant Main as "Main agent"
    participant User as "User"
    participant Agents as "Parallel sub-agents"
    Main->>User: "Frame constraints and dependencies"
    Main->>Agents: "Request 3 or more distinct interface designs"
    Agents-->>Main: "Return interface, usage, seam, adapters, and trade-offs"
    Main->>User: "Present designs and compare depth, locality, and seam placement"
    Main->>User: "Recommend a design or hybrid"
```

Sources: [skills/engineering/codebase-design/DESIGN-IT-TWICE.md:7-44]()

---

# Page: Domain Modeling, GLOSSARY.md and ADRs

# Domain Modeling, GLOSSARY.md and ADRs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GLOSSARY.md](GLOSSARY.md)
- [skills/engineering/codebase-design/SKILL.md](skills/engineering/codebase-design/SKILL.md)
- [skills/engineering/domain-modeling/GLOSSARY-FORMAT.md](skills/engineering/domain-modeling/GLOSSARY-FORMAT.md)
- [skills/engineering/domain-modeling/SKILL.md](skills/engineering/domain-modeling/SKILL.md)

</details>



This page documents the `domain-modeling` skill (`skills/engineering/domain-modeling/SKILL.md:2-3`), which establishes and maintains a ubiquitous language within a codebase. It covers the active discipline of inline term resolution, the structured format for glossaries (`GLOSSARY-FORMAT.md`), the strict creation gates for Architectural Decision Records (`ADR-FORMAT.md`), and multi-context repository navigation via `GLOSSARY-MAP.md`.

## 1. Domain Modeling: Active Ubiquitous Language Discipline

The `domain-modeling` skill is an active engineering discipline used to build and sharpen a project's domain model [skills/engineering/domain-modeling/SKILL.md:8]. Unlike passive documentation reading, it is invoked when changing or challenging the model: addressing conflicting terms, inventing edge-case scenarios, and recording decisions as they crystallize [skills/engineering/domain-modeling/SKILL.md:8].

### Core Behavioral Rules
During a session, the agent enforces specific behavioral protocols:
*   **Glossary Challenge**: When a user employs a term conflicting with `GLOSSARY.md`, it is immediately challenged [skills/engineering/domain-modeling/SKILL.md:46].
*   **Fuzzy Language Sharpening**: Vague or overloaded terms are split into precise canonical entities (e.g., distinguishing `Customer` from `User`) [skills/engineering/domain-modeling/SKILL.md:49-50].
*   **Concrete Scenarios**: Domain relationships are stress-tested using edge-case scenarios to enforce strict conceptual boundaries [skills/engineering/domain-modeling/SKILL.md:53-54].
*   **Code Cross-Referencing**: Statements about runtime behavior are verified against actual source files (`src/`) to surface contradictions [skills/engineering/domain-modeling/SKILL.md:56-58].
*   **Inline Updates**: Terms are written to `GLOSSARY.md` immediately upon resolution, avoiding batch processing [skills/engineering/domain-modeling/SKILL.md:60-62].

Sources: [skills/engineering/domain-modeling/SKILL.md:6-62]()

---

## 2. Artifact Architecture: GLOSSARY.md and Multi-Context Maps

Repositories adopt either single-context or multi-context structures depending on architectural boundaries [skills/engineering/domain-modeling/SKILL.md:12-38]. 

### Single vs. Multi-Context Layouts
*   **Single Context**: A single `GLOSSARY.md` resides at the repo root alongside `docs/adr/` and `src/` [skills/engineering/domain-modeling/SKILL.md:14-22].
*   **Multi-Context**: A `GLOSSARY-MAP.md` resides at the root, mapping sub-directories (e.g., `src/ordering/`, `src/billing/`) to their respective `GLOSSARY.md` files and context-specific `docs/adr/` paths [skills/engineering/domain-modeling/SKILL.md:24-38].

```
/
├── GLOSSARY-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── GLOSSARY.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── GLOSSARY.md
│       └── docs/adr/
```

### Glossary Formatting Rules
As defined in [skills/engineering/domain-modeling/GLOSSARY-FORMAT.md:1-60](), `GLOSSARY.md` must be entirely devoid of implementation details, general programming concepts, or specs [skills/engineering/domain-modeling/SKILL.md:64-65], [skills/engineering/domain-modeling/GLOSSARY-FORMAT.md:28-30]. Each entry defines what an entity *is* in one or two sentences, paired with an `_Avoid_` directive for rejected synonyms [skills/engineering/domain-modeling/GLOSSARY-FORMAT.md:12-28].

Sources: [skills/engineering/domain-modeling/SKILL.md:12-38](), [skills/engineering/domain-modeling/GLOSSARY-FORMAT.md:1-60]()

---

## 3. Architectural Decision Records (ADRs) and Creation Gates

ADRs record significant structural choices under `docs/adr/` or context-specific paths [skills/engineering/domain-modeling/SKILL.md:17-38]. The agent must exercise restraint, offering ADRs sparingly [skills/engineering/domain-modeling/SKILL.md:66].

### The Three ADR Creation Gates
An ADR is only warranted if **all three** conditions are satisfied simultaneously [skills/engineering/domain-modeling/SKILL.md:68-73]:
1.  **Hard to reverse**: The future cost of altering the decision is high [skills/engineering/domain-modeling/SKILL.md:70].
2.  **Surprising without context**: A future maintainer examining the code will question the rationale [skills/engineering/domain-modeling/SKILL.md:71].
3.  **Real trade-off**: Genuine alternatives existed, and a specific path was chosen for explicit reasons [skills/engineering/domain-modeling/SKILL.md:72].

Sources: [skills/engineering/domain-modeling/SKILL.md:66-74]()

---

## 4. Natural Language Space to Code Entity Space

The following diagrams illustrate how natural language abstractions bridge to concrete code directories and files via the `domain-modeling` artifact structure.

### Diagram: Natural Language Resolution to Directory Structures

```mermaid
graph TD
    NaturalLanguageSpace["NaturalLanguageSpace"] --> TermResolution["TermResolution"]
    TermResolution --> InlineUpdate["InlineUpdateToGlossary"]
    
    SubContextMap["GLOSSARY-MAP.md"] --> MapFile["MapFile"]
    MapFile --> OrderingContext["src/ordering/GLOSSARY.md"]
    MapFile --> BillingContext["src/billing/GLOSSARY.md"]
    
    InlineUpdate --> RootGlossary["/GLOSSARY.md"]
    OrderingContext --> OrderModule["src/ordering/orderService.ts"]
    BillingContext --> BillingModule["src/billing/invoiceService.ts"]
```
Sources: [skills/engineering/domain-modeling/SKILL.md:12-40](), [skills/engineering/domain-modeling/GLOSSARY-FORMAT.md:32-60]()

### Diagram: ADR Gates and Code Seam Enforcement

```mermaid
graph TD
    Discussion["DesignDiscussion"] --> GateCheck{"ThreeADRGates"}
    GateCheck -->|No| SkipADR["SkipADRCreation"]
    GateCheck -->|Yes| CreateADR["CreateDocsAdrSlug"]
    
    CreateADR --> AdrFile["docs/adr/0001-event-sourced-orders.md"]
    AdrFile --> CodeModule["src/ordering/orderRepository.ts"]
```
Sources: [skills/engineering/domain-modeling/SKILL.md:66-74](), [skills/engineering/codebase-design/SKILL.md:20-28]()

---

# Page: Improving Codebase Architecture

# Improving Codebase Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/improve-codebase-architecture.md](docs/engineering/improve-codebase-architecture.md)
- [skills/engineering/code-review/SKILL.md](skills/engineering/code-review/SKILL.md)
- [skills/engineering/improve-codebase-architecture/HTML-REPORT.md](skills/engineering/improve-codebase-architecture/HTML-REPORT.md)
- [skills/engineering/improve-codebase-architecture/SKILL.md](skills/engineering/improve-codebase-architecture/SKILL.md)

</details>



## Purpose and scope

The `improve-codebase-architecture` skill surveys a codebase for **deepening opportunities**: places where a shallow module could become a deep one, increasing testability and AI-navigability by putting more behavior behind a smaller interface [skills/engineering/improve-codebase-architecture/SKILL.md:7-14](). It produces an HTML report and, after the user selects a candidate, grills through the decision; it does not implement the refactor [docs/engineering/improve-codebase-architecture.md:1-7](). The skill is user-invoked rather than model-invoked [skills/engineering/improve-codebase-architecture/SKILL.md:1-5]().  
Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:1-14](), [docs/engineering/improve-codebase-architecture.md:1-7]()

## Architectural vocabulary

The skill uses the `codebase-design` vocabulary when describing architecture: **module**, **interface**, **depth**, **seam**, **adapter**, **leverage**, and **locality** [skills/engineering/improve-codebase-architecture/SKILL.md:11-14](). A deep module hides substantial behavior behind a small, stable interface; a shallow module exposes an interface nearly as complex as its implementation [docs/engineering/improve-codebase-architecture.md:34-37](). Suggestions are expected to use this vocabulary rather than substitute terms such as “component,” “service,” “API,” or “boundary” [skills/engineering/improve-codebase-architecture/SKILL.md:11-14](), [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:106-123]().

| Term | Meaning in this skill |
|---|---|
| **Module** | An element described in terms of its interface and implementation [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:107-112](). |
| **Interface** | The surface exposed to callers; the skill looks for opportunities to make it smaller relative to the implementation [docs/engineering/improve-codebase-architecture.md:35-37](). |
| **Depth** | The amount of behavior hidden behind a small, stable interface [docs/engineering/improve-codebase-architecture.md:35-37](). |
| **Seam** | A place where a module can be separated from connected code; the skill examines whether modules leak across their seams [skills/engineering/improve-codebase-architecture/SKILL.md:29-34](). |
| **Adapter** | A term used when describing a seam and its implementations; the vocabulary gives the rule of thumb “one adapter = hypothetical seam, two = real” [skills/engineering/improve-codebase-architecture/SKILL.md:11-14](). |
| **Leverage** | A benefit to describe in candidate reports, alongside locality and test improvements [skills/engineering/improve-codebase-architecture/SKILL.md:43-50](). |
| **Locality** | A concern in which related behavior and bugs remain together rather than being scattered across calls or modules [skills/engineering/improve-codebase-architecture/SKILL.md:29-34](). |

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:11-14](), [skills/engineering/improve-codebase-architecture/SKILL.md:29-50](), [docs/engineering/improve-codebase-architecture.md:34-40](), [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:106-123]()

## The explore-present-grill pipeline

The skill has three stages: explore for architectural friction, present candidates in an HTML report, then grill through a candidate the user chooses [skills/engineering/improve-codebase-architecture/SKILL.md:16-71](). This ordering is intentional: the report comes before the grilling, and the skill asks the user which candidate they want to explore [skills/engineering/improve-codebase-architecture/SKILL.md:60-65]().

**Diagram: From codebase exploration to a selected candidate**

```mermaid
flowchart LR
    User["User"] --> Scope["User direction or git log --oneline"]
    Scope --> Explore["Step 1: Explore"]
    Glossary["GLOSSARY.md"] --> Explore
    ADRs["docs/adr/"] --> Explore
    Design["codebase-design vocabulary"] --> Explore
    Explore --> Deletion["Deletion test"]
    Deletion --> Report["HTML report"]
    Report --> Select["User selects candidate"]
    Select --> Grill["grilling Skill tool"]
    Grill --> Domain["domain-modeling Skill tool"]
```

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:18-71](), [docs/engineering/improve-codebase-architecture.md:1-8]()

### 1. Explore: YAGNI scoping and friction discovery

Before scanning, the skill scopes the work using a YAGNI filter: deepening pays off when it makes future changes easier, so recently changed areas receive extra attention [skills/engineering/improve-codebase-architecture/SKILL.md:18-24](). If the user names a module, subsystem, or pain point, the skill follows that direction and skips the history-based inference [skills/engineering/improve-codebase-architecture/SKILL.md:20-24](). Otherwise, it examines a substantial stretch of `git log --oneline` to find recurring hot spots; if changes are scattered without a clear hot spot, it widens the scan [skills/engineering/improve-codebase-architecture/SKILL.md:20-24]().

Before exploring the area, it reads `GLOSSARY.md` and relevant ADRs, where present [skills/engineering/improve-codebase-architecture/SKILL.md:25-26](). It then spawns a sub-agent with a fresh context window to explore organically rather than applying a rigid checklist [skills/engineering/improve-codebase-architecture/SKILL.md:27-28](). The exploration looks for friction such as concepts spread across many small modules, shallow modules, extracted pure functions that lack locality, leakage across seams, and code that is untested or hard to test through its interface [skills/engineering/improve-codebase-architecture/SKILL.md:27-34]().

#### The deletion test

A suspected shallow module must pass the deletion test: ask whether deleting it would concentrate complexity or merely move it elsewhere [skills/engineering/improve-codebase-architecture/SKILL.md:35-36](). The documented guide sharpens the decision: only propose the candidate when removing the module would move complexity behind a smaller interface rather than spread it across callers [docs/engineering/improve-codebase-architecture.md:7-8](). This filters out generic cleanup suggestions that do not improve the structure of the code [docs/engineering/improve-codebase-architecture.md:7-8]().

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:18-36](), [docs/engineering/improve-codebase-architecture.md:7-8]()

### 2. Present candidates as an HTML report

After exploration, the skill writes a self-contained HTML file outside the repository, using `$TMPDIR` when set and otherwise `/tmp` (or `%TEMP%` on Windows) [skills/engineering/improve-codebase-architecture/SKILL.md:37-40](). It names the file `architecture-review-<timestamp>.html`, opens it with the platform-appropriate command, and tells the user its absolute path [skills/engineering/improve-codebase-architecture/SKILL.md:37-40](). The guide confirms that the report is a survey artifact: the run does not change code, and the refactor happens later in a separate session [docs/engineering/improve-codebase-architecture.md:3-7]().

The report uses Tailwind and Mermaid from CDNs [skills/engineering/improve-codebase-architecture/SKILL.md:39-42](). Mermaid is intended for graph-shaped relationships such as dependencies and call flows; custom HTML/CSS or SVG visuals are recommended for editorial diagrams such as mass diagrams and cross-sections [skills/engineering/improve-codebase-architecture/SKILL.md:41-42](), [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:1-3](). Each candidate is shown with a before/after visualization [skills/engineering/improve-codebase-architecture/SKILL.md:43-50]().

| Candidate field | Purpose |
|---|---|
| **Files** | Names the files and modules involved [skills/engineering/improve-codebase-architecture/SKILL.md:43-46](). |
| **Problem** | Explains the architectural friction in the current arrangement [skills/engineering/improve-codebase-architecture/SKILL.md:43-48](). |
| **Solution** | Describes the proposed change in plain English [skills/engineering/improve-codebase-architecture/SKILL.md:43-48](). |
| **Benefits** | Connects the candidate to locality, leverage, and testing improvements [skills/engineering/improve-codebase-architecture/SKILL.md:47-50](). |
| **Before/after diagram** | Visualizes the current shallowness and proposed deepening [skills/engineering/improve-codebase-architecture/SKILL.md:41-50](). |
| **Recommendation strength** | Labels the candidate `Strong`, `Worth exploring`, or `Speculative` [skills/engineering/improve-codebase-architecture/SKILL.md:43-52](). |
| **ADR callout** | Flags a relevant ADR conflict when the friction warrants revisiting the decision [skills/engineering/improve-codebase-architecture/SKILL.md:56-57](). |

The report ends with a **Top recommendation** section identifying the candidate to tackle first and why [skills/engineering/improve-codebase-architecture/SKILL.md:52](). Once the report is written, the skill asks which candidate the user wants to explore and explicitly says not to propose interfaces yet [skills/engineering/improve-codebase-architecture/SKILL.md:60-60]().

The HTML-report guide specifies four useful diagram patterns: Mermaid dependency/call-flow graphs, hand-built boxes and arrows, cross-sections for layered shallowness, mass diagrams comparing interface and implementation size, and call-graph collapse [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:57-92](). The report is otherwise static; the documented scaffold uses Tailwind and Mermaid scripts, with Mermaid providing its own rendering behavior [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:94-100]().

**Diagram: Candidate data mapped to report elements**

```mermaid
flowchart TB
    Explore["Explore findings"] --> Candidate["Candidate"]
    Candidate --> Files["Files and modules"]
    Candidate --> Problem["Problem"]
    Candidate --> Solution["Solution"]
    Candidate --> Benefits["Locality, leverage, tests"]
    Candidate --> Visual["Before and after visualization"]
    Candidate --> Strength["Strong, Worth exploring, Speculative"]
    Candidate --> ADR["ADR callout when applicable"]
    Files --> Card["HTML candidate card"]
    Problem --> Card
    Solution --> Card
    Benefits --> Card
    Visual --> Card
    Strength --> Card
    ADR --> Card
    Card --> Top["Top recommendation"]
    Top --> Ask["Ask user which candidate to explore"]
```

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:37-60](), [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:36-55](), [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:57-104]()

### 3. Grill the selected candidate

After the user selects a candidate, the skill calls the `grilling` Skill tool to work through the decision tree [skills/engineering/improve-codebase-architecture/SKILL.md:62-65](). The grilling conversation examines constraints, dependencies, the shape of the deepened module, what belongs behind the seam, and which tests survive [skills/engineering/improve-codebase-architecture/SKILL.md:64-65]().

As decisions crystallize, the skill calls `domain-modeling` to keep the domain model current [skills/engineering/improve-codebase-architecture/SKILL.md:66-69](). If the proposed module name uses a concept absent from `GLOSSARY.md`, it adds the term; if an existing term is clarified, it updates the glossary during the conversation [skills/engineering/improve-codebase-architecture/SKILL.md:68-69]().

The skill does not turn the grilling outcome directly into a code change: the guide describes the output as a decision, followed by the normal `to-spec`, `to-tickets`, and `implement` flow [docs/engineering/improve-codebase-architecture.md:54-56]().

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:62-71](), [docs/engineering/improve-codebase-architecture.md:54-56]()

## Dependency categories and testing considerations

The HTML-report format requires a dependency-category tag for each candidate. It lists four categories—`in-process`, `local-substitutable`, `ports & adapters`, and `mock`—as report labels [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:44-48](). The supplied format guide does not define detailed testing policies for each category, so the labels should not be read as a fixed implementation recipe.

The architecture guidance does provide testing considerations: look for code that is hard to test through its current interface, and describe candidate benefits in terms of how tests would improve [skills/engineering/improve-codebase-architecture/SKILL.md:29-34](), [skills/engineering/improve-codebase-architecture/SKILL.md:43-50](). It also identifies extracted pure functions as a possible locality problem when the real bugs remain in how callers use them [skills/engineering/improve-codebase-architecture/SKILL.md:29-34]().

| Category tag | What the report format establishes |
|---|---|
| `in-process` | A dependency-category label available for candidate cards [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:44-48](). |
| `local-substitutable` | A dependency-category label available for candidate cards [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:44-48](). |
| `ports & adapters` | A dependency-category label available for candidate cards [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:44-48](). |
| `mock` | A dependency-category label available for candidate cards [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:44-48](). |

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:29-50](), [skills/engineering/improve-codebase-architecture/HTML-REPORT.md:40-55]()

## Feedback into domain documentation and decisions

The skill uses existing domain and architecture records as inputs: it reads the project glossary and relevant ADRs before exploring, so candidates use domain terminology and account for recorded decisions [skills/engineering/improve-codebase-architecture/SKILL.md:11-14](), [skills/engineering/improve-codebase-architecture/SKILL.md:25-26]().

During grilling, the skill updates or creates `GLOSSARY.md` when a new domain concept is needed for a deepened module, and sharpens existing glossary terms when the conversation clarifies them [skills/engineering/improve-codebase-architecture/SKILL.md:66-69](). If the user rejects a candidate for a load-bearing reason, the skill offers to record an ADR only when that reason would help future architecture reviews avoid re-suggesting the candidate; it skips ephemeral or self-evident reasons [skills/engineering/improve-codebase-architecture/SKILL.md:70-70]().

A candidate that conflicts with an existing ADR is not automatically suppressed: the skill surfaces it only when the friction is substantial enough to justify reopening the decision, and marks the conflict clearly in the report [skills/engineering/improve-codebase-architecture/SKILL.md:56-57]().

**Diagram: Natural-language decisions and code entities**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Domain["Domain concept"]
        Decision["Load-bearing rejection reason"]
        Friction["Architectural friction"]
    end
    subgraph "Code Entity Space"
        Glossary["GLOSSARY.md"]
        ADR["docs/adr/"]
        Module["Deepened module"]
        Interface["Module interface"]
        Report["architecture-review-<timestamp>.html"]
    end
    Domain --> Glossary
    Domain --> Module
    Friction --> Report
    Report --> Module
    Module --> Interface
    Decision --> ADR
    ADR --> Report
```

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:25-26](), [skills/engineering/improve-codebase-architecture/SKILL.md:54-70](), [docs/engineering/improve-codebase-architecture.md:28-32]()

## Relationship to neighboring skills and workflow

The architecture survey and module design are distinct tasks: use `improve-codebase-architecture` to find a module to work on, and `codebase-design` to design a module already chosen [docs/engineering/improve-codebase-architecture.md:22-25](). The skill itself calls `codebase-design` when the user wants to explore alternative interfaces, using its `design-it-twice` parallel sub-agent pattern [skills/engineering/improve-codebase-architecture/SKILL.md:71-71]().

The guide distinguishes this periodic survey from the main build loop and recommends taking a selected decision through `to-spec`, then `to-tickets`, then `implement` [docs/engineering/improve-codebase-architecture.md:9-20](), [docs/engineering/improve-codebase-architecture.md:54-56](). It also distinguishes adjacent use cases: `wayfinder` for an effort too large to hold in one session, and `diagnosing-bugs` for a specific broken behavior; the latter can hand work back to this skill when the diagnosis is a missing seam [docs/engineering/improve-codebase-architecture.md:22-26]().

**Diagram: Skill names connected to their workflow roles**

```mermaid
flowchart LR
    User["User invokes /improve-codebase-architecture"] --> Improve["improve-codebase-architecture"]
    Improve --> Find["Find a deepening opportunity"]
    Find --> Report["HTML report"]
    Report --> Grill["grilling"]
    Grill --> Glossary["domain-modeling"]
    Grill --> Design["codebase-design"]
    Grill --> Spec["to-spec"]
    Spec --> Tickets["to-tickets"]
    Tickets --> Implement["implement"]
    Broken["Specific broken behavior"] --> Diagnose["diagnosing-bugs"]
    Diagnose --> Improve
    Large["Effort too large for one session"] --> Wayfinder["wayfinder"]
```

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:60-71](), [docs/engineering/improve-codebase-architecture.md:9-26](), [docs/engineering/improve-codebase-architecture.md:54-56]()

## Operational considerations

The report is intended to be opened in a browser and relies on Tailwind and Mermaid CDNs; when network access or security policy blocks those scripts, styling or diagrams may fail to render [skills/engineering/improve-codebase-architecture/SKILL.md:39-42](), [docs/engineering/improve-codebase-architecture.md:64-67](). The guide suggests requesting inline CSS and hand-built SVG instead when CDN loading is unsuitable [docs/engineering/improve-codebase-architecture.md:64-67]().

The documentation also notes that some models may skip the intended report-first interaction and start grilling immediately, and that the skill has no documented no-grill mode [docs/engineering/improve-codebase-architecture.md:60-63](). For multiple candidates, the guide recommends carrying one candidate into a separate session rather than working through several in one conversation, then taking its decision to `/to-spec` [docs/engineering/improve-codebase-architecture.md:68-70]().

Sources: [skills/engineering/improve-codebase-architecture/SKILL.md:37-42](), [docs/engineering/improve-codebase-architecture.md:60-70]()

---

# Page: Repository Setup and Work Intake

# Repository Setup and Work Intake

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/diagnosing-bugs.md](docs/engineering/diagnosing-bugs.md)
- [docs/engineering/setup-matt-pocock-skills.md](docs/engineering/setup-matt-pocock-skills.md)
- [docs/engineering/triage.md](docs/engineering/triage.md)
- [skills/engineering/setup-matt-pocock-skills/SKILL.md](skills/engineering/setup-matt-pocock-skills/SKILL.md)
- [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md](skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md)
- [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md](skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md)
- [skills/engineering/setup-matt-pocock-skills/triage-labels.md](skills/engineering/setup-matt-pocock-skills/triage-labels.md)

</details>



This section provides an overview of the skills designed to configure a repository for the engineering workflow and manage inbound work: `setup-matt-pocock-skills`, issue tracker backends, triage, and the wizard script generator [skills/engineering/setup-matt-pocock-skills/SKILL.md:2-4](). 

For deep technical details, refer to the child pages:
- Repository Setup: See [Repository Setup (setup-matt-pocock-skills)](#6.1)
- Issue Trackers: See [Issue Tracker Backends](#6.2)
- Triage: See [Triage](#6.3)
- Wizard: See [Wizard: Scripting Human-Only Steps](#6.4)

---

## Repository Setup (setup-matt-pocock-skills)

The `setup-matt-pocock-skills` skill initializes a repository to integrate with the engineering skills suite [skills/engineering/setup-matt-pocock-skills/SKILL.md:2-4](). It executes an explore-present-confirm-write lifecycle to configure issue tracking backends, triage label vocabularies, and domain documentation layouts [skills/engineering/setup-matt-pocock-skills/SKILL.md:15-16]().

The initialization procedure writes an `## Agent skills` block into `CLAUDE.md` or `AGENTS.md` and generates configuration records under `docs/agents/` [skills/engineering/setup-matt-pocock-skills/SKILL.md:66-68](), including `triage-labels.md` [skills/engineering/setup-matt-pocock-skills/triage-labels.md:1-12]().

```mermaid
graph TD
    A["UserCommand: /setup-matt-pocock-skills"] --> B["ExplorePhase: SKILL.md"]
    B --> C["PromptPhase: Present Findings"]
    C --> D["WritePhase: CLAUDE.md / AGENTS.md"]
    D --> E["ArtifactGeneration: docs/agents/*.md"]
    
    subgraph "Code Entity Space"
        B
        D
        E
    end
```
*Figure 1: Natural Language to Code Entity mapping for repository setup.*

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:2-16](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:66-68](), [skills/engineering/setup-matt-pocock-skills/triage-labels.md:1-12]()

For details, see [Repository Setup (setup-matt-pocock-skills)](#6.1).

---

## Issue Tracker Backends

The workflow supports mainstream issue tracker backends, configured during the setup phase [skills/engineering/setup-matt-pocock-skills/SKILL.md:40-47](). The supported command surfaces include:
- **GitHub Issues**: Uses the `gh` CLI for creating issues, viewing, labeling, and native issue dependencies [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:3-15]()
- **GitLab Issues**: Uses the `glab` CLI (`glab issue create`, `glab issue view`, `glab issue note`, etc.) [skills/engineering/setup-matt-pocock-skills/SKILL.md:45](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:3-13]()
- **Local Markdown**: Uses structured markdown files under `.scratch/<feature-slug>/` for solo projects or offline work [skills/engineering/setup-matt-pocock-skills/SKILL.md:46]()

```mermaid
graph TD
    A["IssueTrackerChoice"] --> B["GitHubBackend: issue-tracker-github.md"]
    A --> C["GitLabBackend: issue-tracker-gitlab.md"]
    A --> D["LocalMarkdownBackend: scratchDir"]
    
    subgraph "Code Entity Space"
        B
        C
        D
    end
```
*Figure 2: Issue tracker backend selection mapping.*

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:40-47](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:3-15](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:3-13]()

For details, see [Issue Tracker Backends](#6.2).

---

## Triage

The triage skill implements a state machine for processing inbound issues and external pull requests into explicit operational states and roles: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, and `wontfix` [skills/engineering/setup-matt-pocock-skills/triage-labels.md:5-11](). It routes items through verification checks and generates durable agent briefs.

```mermaid
graph TD
    A["InboundIssue"] --> B["State: needs-triage"]
    B --> C["State: needs-info"]
    B --> D["State: ready-for-agent"]
    B --> E["State: ready-for-human"]
    B --> F["State: wontfix"]
    
    subgraph "Triage State Machine"
        B
        C
        D
        E
        F
    end
```
*Figure 3: Triage lifecycle mapping.*

Sources: [skills/engineering/setup-matt-pocock-skills/triage-labels.md:5-11](), [docs/engineering/triage.md:27-38]()

For details, see [Triage](#6.3).

---

## Wizard: Scripting Human-Only Steps

The `wizard` skill generates interactive bash scripts from templates (`template.sh`) to execute manual procedures that require human intervention (e.g., third-party dashboard updates or credential provisioning). It orchestrates helper functions, tracks progress via `TOTAL_STAGES`, and includes fallbacks for CLI operations.

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:1-118]()

For details, see [Wizard: Scripting Human-Only Steps](#6.4).

---

# Page: Repository Setup (setup-matt-pocock-skills)

# Repository Setup (setup-matt-pocock-skills)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agents/triage-labels.md](docs/agents/triage-labels.md)
- [skills/engineering/setup-matt-pocock-skills/SKILL.md](skills/engineering/setup-matt-pocock-skills/SKILL.md)
- [skills/engineering/setup-matt-pocock-skills/domain.md](skills/engineering/setup-matt-pocock-skills/domain.md)
- [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md](skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md)
- [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md](skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md)
- [skills/engineering/setup-matt-pocock-skills/triage-labels.md](skills/engineering/setup-matt-pocock-skills/triage-labels.md)
- [skills/engineering/triage/AGENT-BRIEF.md](skills/engineering/triage/AGENT-BRIEF.md)
- [skills/engineering/triage/OUT-OF-SCOPE.md](skills/engineering/triage/OUT-OF-SCOPE.md)

</details>



## Purpose and scope

`setup-matt-pocock-skills` scaffolds per-repository configuration for the engineering skills: the issue-tracker workflow, triage-label vocabulary when `triage` is installed, and domain-documentation layout and reading rules. It is a prompt-driven skill whose lifecycle is explore, present findings, confirm choices, then write the configuration [skills/engineering/setup-matt-pocock-skills/SKILL.md:7-15](). This page describes that setup lifecycle and the resulting agent instructions and documentation files.

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:7-15]()

---

## The Explore-Present-Confirm-Write Lifecycle

The skill is marked `disable-model-invocation: true`; it is intended to be run explicitly rather than invoked by the model on its own [skills/engineering/setup-matt-pocock-skills/SKILL.md:1-5](). Its setup process is a four-stage lifecycle [skills/engineering/setup-matt-pocock-skills/SKILL.md:15-17]().

1. **Explore.** Inspect repository signals rather than assuming a starting state: remotes and `.git/config`; root `CLAUDE.md` and `AGENTS.md`; glossary and legacy context files; ADR directories; `docs/agents/`; `.scratch/`; whether `triage` is installed; and monorepo indicators such as `pnpm-workspace.yaml`, workspace configuration, or populated packages [skills/engineering/setup-matt-pocock-skills/SKILL.md:19-30](). If legacy `CONTEXT.md` or `CONTEXT-MAP.md` exists, offer to rename it to the glossary equivalent and update names in `docs/agents/domain.md` [skills/engineering/setup-matt-pocock-skills/SKILL.md:25-25]().
2. **Present findings and ask.** Summarize what exists and what is missing, then work through applicable decisions one section at a time. Lead with a recommendation; skip triage-label setup when `triage` is not installed, and skip the multi-context choice when no monorepo signals were found [skills/engineering/setup-matt-pocock-skills/SKILL.md:32-36]().
3. **Confirm and edit.** Present the proposed `## Agent skills` block and the planned `docs/agents/issue-tracker.md`, `docs/agents/domain.md`, and, when applicable, `docs/agents/triage-labels.md` contents. Allow the user to edit the draft before writing [skills/engineering/setup-matt-pocock-skills/SKILL.md:65-72]().
4. **Write.** Select the existing root agent-instructions file according to the precedence rules below, then write the configuration documents using the skill’s seed templates [skills/engineering/setup-matt-pocock-skills/SKILL.md:74-115]().

### Natural Language to Code Entity Mapping: Setup Lifecycle

The diagram connects user-facing setup decisions to the skill’s named files and configuration artifacts [skills/engineering/setup-matt-pocock-skills/SKILL.md:19-30](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:65-115]().

**Diagram: Setup decisions and repository artifacts**

```mermaid
graph TD
    UserIntent["Configure engineering skills for this repository"] --> SetupSkill["setup-matt-pocock-skills"]
    SetupSkill --> Explore["Explore repository state"]
    Explore --> GitSignals["git remote -v and .git/config"]
    Explore --> AgentFiles["CLAUDE.md and AGENTS.md"]
    Explore --> DomainSignals["GLOSSARY.md, GLOSSARY-MAP.md, docs/adr/"]
    Explore --> TriageInstall["triage skill installed?"]
    SetupSkill --> TrackerChoice["Issue tracker choice"]
    TrackerChoice --> TrackerConfig["docs/agents/issue-tracker.md"]
    SetupSkill --> LabelChoice["Triage label vocabulary"]
    TriageInstall --> LabelChoice
    LabelChoice --> LabelConfig["docs/agents/triage-labels.md"]
    SetupSkill --> DomainChoice["Single-context or multi-context"]
    DomainChoice --> DomainConfig["docs/agents/domain.md"]
    SetupSkill --> Confirm["Present draft and confirm"]
    Confirm --> AgentSkillsBlock["## Agent skills in CLAUDE.md or AGENTS.md"]
    Confirm --> TrackerConfig
    Confirm --> DomainConfig
    Confirm --> LabelConfig
```

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:19-30](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:65-115]()

---

## Issue Tracker Backends and Command Surfaces

The setup asks where issues live because skills such as `to-tickets`, `triage`, and `to-spec` need to know whether to use GitHub, GitLab, local Markdown, or another workflow [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-47](). The selected configuration is recorded in `docs/agents/issue-tracker.md` [skills/engineering/setup-matt-pocock-skills/SKILL.md:49-49](). The skill folder supplies GitHub, GitLab, and local-Markdown seed templates [skills/engineering/setup-matt-pocock-skills/SKILL.md:108-115]().

| Backend | Configuration and command surface |
|---|---|
| **GitHub** | Use the `gh` CLI. The supplied conventions cover creating, reading, listing, labeling, commenting on, and closing issues; they also describe native issue dependencies and sub-issues [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:3-17](). |
| **GitLab** | Use the `glab` CLI. The supplied conventions cover issue operations and GitLab merge requests, which use `mr` commands and notes [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:3-15](). |
| **Local Markdown** | Store issues under `.scratch/<feature>/` [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-47](). |
| **Other** | Record the user’s described workflow as freeform prose [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-47](). |

For GitHub or GitLab, the setup requires a reachable repository. If no remote points to the selected host, obtain the repository URL and configure the remote as needed; proceed only once `gh repo view` or `glab repo view` can print the project [skills/engineering/setup-matt-pocock-skills/SKILL.md:51-51]().

The GitHub and GitLab templates default their “PRs as a request surface” setting to off. The setup directs maintainers to leave it off and not raise the choice during setup [skills/engineering/setup-matt-pocock-skills/SKILL.md:49-49](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:21-25](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:17-21]().

### Data Flow: Runtime Issue Tracker Consumption

The setup’s tracker choice is recorded in `docs/agents/issue-tracker.md`, which tells downstream skills how to publish and fetch work [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-49](). GitHub and GitLab templates define concrete CLI conventions; the setup skill identifies local Markdown as a supported `.scratch/<feature>/` option [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:3-17](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:3-15](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-47]().

**Diagram: Tracker configuration dispatch**

```mermaid
graph TD
    WorkflowSkills["to-tickets, triage, to-spec"] --> TrackerInstructions["docs/agents/issue-tracker.md"]
    TrackerInstructions --> GitHubTemplate["issue-tracker-github.md"]
    TrackerInstructions --> GitLabTemplate["issue-tracker-gitlab.md"]
    TrackerInstructions --> LocalMarkdown[".scratch/<feature>/"]
    GitHubTemplate --> GhCLI["gh issue and gh pr"]
    GitLabTemplate --> GlabCLI["glab issue and glab mr"]
```

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-49](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:108-115](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:3-17](), [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:3-15]()

---

## Agent Skills Block and File Layout

The skill writes an `## Agent skills` block into one root instruction file. If `CLAUDE.md` exists, it takes precedence; otherwise, an existing `AGENTS.md` is used. If neither exists, the user chooses which file to create. The skill must not create both files or choose one without asking [skills/engineering/setup-matt-pocock-skills/SKILL.md:74-84]().

The block provides three short pointers: the issue-tracker configuration, the triage-label mapping when triage setup applies, and the domain-documentation layout [skills/engineering/setup-matt-pocock-skills/SKILL.md:86-104](). If an `## Agent skills` section already exists in the selected file, update it in place instead of adding a duplicate; preserve surrounding user-authored sections [skills/engineering/setup-matt-pocock-skills/SKILL.md:82-84](). Omit both the triage sub-block and `docs/agents/triage-labels.md` when `triage` is not installed [skills/engineering/setup-matt-pocock-skills/SKILL.md:103-104]().

The standard configuration layout includes the selected root instruction file and documents under `docs/agents/`. The triage-label document is conditional [skills/engineering/setup-matt-pocock-skills/SKILL.md:65-70](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:86-115]().

| Location | Role |
|---|---|
| `CLAUDE.md` or `AGENTS.md` | Root instructions containing the `## Agent skills` pointers; edit the existing file according to precedence, or ask which to create if neither exists [skills/engineering/setup-matt-pocock-skills/SKILL.md:74-104](). |
| `docs/agents/issue-tracker.md` | Records the selected issue-tracker workflow [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-49](). |
| `docs/agents/domain.md` | Records the domain-documentation layout and consumer rules [skills/engineering/setup-matt-pocock-skills/SKILL.md:61-63](), [skills/engineering/setup-matt-pocock-skills/domain.md:1-11](). |
| `docs/agents/triage-labels.md` | Maps canonical triage roles to tracker labels when `triage` is installed and setup’s label section runs [skills/engineering/setup-matt-pocock-skills/SKILL.md:53-59](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:103-106](). |

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:65-115](), [skills/engineering/setup-matt-pocock-skills/domain.md:1-11]()

---

## Triage Label Vocabulary Mapping

Triage skills use five canonical roles. When `triage` is installed, setup asks whether to keep the default labels; if the user declines, it gathers overrides so the workflow can use existing tracker labels rather than create duplicates [skills/engineering/setup-matt-pocock-skills/SKILL.md:53-59](). The mapping document distinguishes the canonical role from the actual label string and gives each role’s meaning [skills/engineering/setup-matt-pocock-skills/triage-labels.md:1-15]().

| Canonical role | Default tracker label | Meaning |
|---|---|---|
| `needs-triage` | `needs-triage` | A maintainer needs to evaluate the issue [skills/engineering/setup-matt-pocock-skills/triage-labels.md:7-7](). |
| `needs-info` | `needs-info` | The workflow is waiting for more information from the reporter [skills/engineering/setup-matt-pocock-skills/triage-labels.md:8-8](). |
| `ready-for-agent` | `ready-for-agent` | The issue is fully specified and ready for an AFK agent [skills/engineering/setup-matt-pocock-skills/triage-labels.md:9-9](). |
| `ready-for-human` | `ready-for-human` | Human implementation is required [skills/engineering/setup-matt-pocock-skills/triage-labels.md:10-10](). |
| `wontfix` | `wontfix` | The issue will not be actioned [skills/engineering/setup-matt-pocock-skills/triage-labels.md:11-11](). |

When a skill refers to a role, the consumer should use the corresponding tracker label from the mapping. Maintainers can edit the “Label in our tracker” column to match their vocabulary [skills/engineering/setup-matt-pocock-skills/triage-labels.md:13-15](). When label configuration runs for a GitHub or GitLab tracker, setup creates any configured labels that are missing [skills/engineering/setup-matt-pocock-skills/SKILL.md:103-106]().

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:53-59](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:103-106](), [skills/engineering/setup-matt-pocock-skills/triage-labels.md:1-15]()

---

## Domain Documentation Layout

`docs/agents/domain.md` tells engineering skills which domain documents to consult and how to use their vocabulary. Before exploring, consumers read the root `GLOSSARY.md`, or use `GLOSSARY-MAP.md` to find relevant context-specific glossaries, and read ADRs relevant to the area being changed [skills/engineering/setup-matt-pocock-skills/domain.md:1-11]().

The setup defaults to a single-context layout: one root `GLOSSARY.md` and root `docs/adr/`. It offers a multi-context layout only when exploration finds monorepo signals; that layout uses a root `GLOSSARY-MAP.md` pointing to per-context glossaries [skills/engineering/setup-matt-pocock-skills/SKILL.md:30-30](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:61-63]().

| Layout | Glossary | ADR locations |
|---|---|---|
| **Single-context** | Root `GLOSSARY.md` [skills/engineering/setup-matt-pocock-skills/domain.md:15-24]() | Root `docs/adr/` [skills/engineering/setup-matt-pocock-skills/domain.md:15-24]() |
| **Multi-context** | Root `GLOSSARY-MAP.md` points to one `GLOSSARY.md` per context [skills/engineering/setup-matt-pocock-skills/domain.md:26-38]() | Root `docs/adr/` for system-wide decisions, plus context-scoped `src/<context>/docs/adr/` [skills/engineering/setup-matt-pocock-skills/domain.md:26-38]() |

Consumers should use glossary terms consistently and surface conflicts with existing ADRs rather than silently overriding them. If glossary or ADR files do not exist, the instructions say to proceed silently; the `/domain-modeling` skill creates them when terms or decisions are resolved [skills/engineering/setup-matt-pocock-skills/domain.md:11-11](), [skills/engineering/setup-matt-pocock-skills/domain.md:41-51]().

### Natural Language to Code Entity Mapping: Domain Layout

This diagram connects the setup decision—one domain context or several—to the paths consumers use to locate vocabulary and decisions [skills/engineering/setup-matt-pocock-skills/SKILL.md:61-63](), [skills/engineering/setup-matt-pocock-skills/domain.md:5-11](), [skills/engineering/setup-matt-pocock-skills/domain.md:13-39]().

**Diagram: Domain layout and consumer lookup**

```mermaid
graph TD
    MonorepoSignals["pnpm-workspace.yaml, package.json workspaces, or packages/*/src"] --> LayoutDecision["Single-context or multi-context"]
    LayoutDecision --> SingleContext["Single-context"]
    LayoutDecision --> MultiContext["Multi-context"]
    SingleContext --> RootGlossary["/GLOSSARY.md"]
    SingleContext --> RootADR["/docs/adr/"]
    MultiContext --> GlossaryMap["/GLOSSARY-MAP.md"]
    GlossaryMap --> ContextGlossaries["src/<context>/GLOSSARY.md"]
    MultiContext --> SystemADR["/docs/adr/"]
    MultiContext --> ContextADR["src/<context>/docs/adr/"]
    EngineeringSkills["Engineering skills exploring the repo"] --> DomainInstructions["docs/agents/domain.md"]
    DomainInstructions --> RootGlossary
    DomainInstructions --> GlossaryMap
    DomainInstructions --> RootADR
    DomainInstructions --> ContextADR
```

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:30-30](), [skills/engineering/setup-matt-pocock-skills/SKILL.md:61-63](), [skills/engineering/setup-matt-pocock-skills/domain.md:5-11](), [skills/engineering/setup-matt-pocock-skills/domain.md:13-39]()

---

# Page: Issue Tracker Backends

# Issue Tracker Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.out-of-scope/frozen-misc-skills.md](.out-of-scope/frozen-misc-skills.md)
- [.out-of-scope/harness-name-collisions.md](.out-of-scope/harness-name-collisions.md)
- [.out-of-scope/mainstream-issue-trackers-only.md](.out-of-scope/mainstream-issue-trackers-only.md)
- [.out-of-scope/native-question-tool.md](.out-of-scope/native-question-tool.md)
- [.out-of-scope/new-skills.md](.out-of-scope/new-skills.md)
- [skills/engineering/setup-matt-pocock-skills/SKILL.md](skills/engineering/setup-matt-pocock-skills/SKILL.md)
- [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md](skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md)
- [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md](skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md)
- [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md](skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md)
- [skills/engineering/setup-matt-pocock-skills/triage-labels.md](skills/engineering/setup-matt-pocock-skills/triage-labels.md)

</details>



## Purpose and scope

This page documents the three first-class issue tracker backends supported by `setup-matt-pocock-skills`: GitHub with `gh`, GitLab with `glab`, and local Markdown files under `.scratch/`. It covers their command surfaces, conventions, and use by `/wayfinder`, plus the decision not to maintain first-class integrations for other trackers. [skills/engineering/setup-matt-pocock-skills/SKILL.md:9-15]() [.out-of-scope/mainstream-issue-trackers-only.md:1-17]()

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:9-15]() [.out-of-scope/mainstream-issue-trackers-only.md:1-17]()

## Supported Backends

The setup skill asks where a repository tracks work because skills such as `to-tickets`, `triage`, and `to-spec` need a known way to read and write tickets. It recommends GitHub or GitLab when the repository’s remote indicates that host; otherwise, or when the user prefers, it offers local Markdown or an “Other” workflow recorded as prose. The selected configuration is recorded in `docs/agents/issue-tracker.md`. [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-51]()

The three first-class backends have seed templates: `issue-tracker-github.md`, `issue-tracker-gitlab.md`, and `issue-tracker-local.md`. The “Other” option is not a fourth first-class backend: it records the user’s described workflow as freeform prose. [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-49]() [.out-of-scope/mainstream-issue-trackers-only.md:3-9]()

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-51]() [.out-of-scope/mainstream-issue-trackers-only.md:3-9]()

### GitHub

The GitHub backend uses the `gh` CLI for all issue operations. The CLI infers the repository from `git remote -v` when run inside a clone. [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:1-3]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:17-17]()

**Command surface and conventions:**

| Operation | Command or behavior |
|---|---|
| Create | `gh issue create --title "..." --body "..."`; use a heredoc for multi-line bodies. |
| Read | `gh issue view <number> --json number,title,body,labels,comments` |
| List | `gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'`, with appropriate `--label` and `--state` filters |
| Comment | `gh issue comment <number> --body "..."` |
| Apply or remove labels | `gh issue edit <number> --add-label "..."` / `--remove-label "..."` |
| Close | Post the explanation with `gh issue comment <number> --body "..."`, then run `gh issue close <number>` |

[skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:7-15]()

Before the first issue creation in a session, the instructions require checking the target with `gh repo view --json nameWithOwner` and confirming with the user if the target is not their repository. Issues must be filed in the user’s own repository, not `mattpocock/skills`, unless the user owns that repository. [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:19-19]()

**Pull requests as a triage surface:** The template defaults `PRs as a request surface` to `no`. If a repository changes it to `yes`, external PRs can be processed with `gh pr` commands, including viewing, listing, commenting, labeling, and closing. GitHub shares a number space between issues and PRs, so a bare `#42` may refer to either; resolve it with `gh pr view 42`, falling back to `gh issue view 42`. [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:21-31]()

**Wayfinding operations:** `/wayfinder` represents a map as one issue and its tickets as child issues. [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:41-46]()

| Wayfinding operation | GitHub convention |
|---|---|
| Map | Create one issue labelled `wayfinder:map`; its body holds Notes, Decisions-so-far, and Fog. |
| Child ticket | Link it as a GitHub sub-issue and label it `wayfinder:<type>` (`research`, `prototype`, `grilling`, or `task`). Where sub-issues are unavailable, use a task list in the map and put `Part of #<map>` at the top of the child body. |
| Blocking | Prefer native issue dependencies. Use `--blocked-by` when creating or `--add-blocked-by` when editing. Older CLI versions can use the API; where dependencies are unavailable, record `Blocked by: #<n>, #<n>` in the child body. A ticket is unblocked when every blocker is closed. |
| Frontier query | Consider open map children; exclude tickets with an open blocker or an assignee. The first remaining ticket in map order wins. |
| Claim | Assign with `gh issue edit <n> --add-assignee @me`. This is the session’s first write. |
| Resolve | Comment with the answer, close the issue, then append a context pointer (gist + link) to the map’s Decisions-so-far. |

[skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:43-50]()

Sources: [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:1-3]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:7-19]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:21-31]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:41-50]()

### GitLab

The GitLab backend uses the `glab` CLI for all issue operations. Like `gh`, it infers the repository from `git remote -v` when run inside a clone. [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:1-3]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:15-15]()

**Command surface and conventions:**

| Operation | Command or behavior |
|---|---|
| Create | `glab issue create --title "..." --description "..."`; use a heredoc for multi-line descriptions, or `--description -` to open an editor |
| Read | `glab issue view <number> --comments`; use `-F json` for machine-readable output |
| List | `glab issue list -O json`, with appropriate `--label` filters |
| Comment | `glab issue note <number> --message "..."`; GitLab calls comments “notes” |
| Apply or remove labels | `glab issue update <number> --label "..."` / `--unlabel "..."` |
| Close | Post the explanation with `glab issue note <number> --message "..."`, then run `glab issue close <number>` |

[skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:7-15]()

GitLab calls pull requests merge requests. If `MRs as a request surface` is changed from its default `no` to `yes`, external merge requests can be handled with `glab mr` commands. Issue and merge-request number spaces are separate, so `#42` is unambiguous once the maintainer’s intended surface is known. [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:13-13]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:17-27]()

**Wayfinding operations:** `/wayfinder` represents the map as an issue with child tickets. On GitLab tiers with native epics, an epic may instead hold the map; a labelled issue works across tiers. [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:37-42]()

| Wayfinding operation | GitLab convention |
|---|---|
| Map | Create an issue labelled `wayfinder:map`; its body holds Notes, Decisions-so-far, and Fog. |
| Child ticket | Link it to the map with `--linked-issues <map> --link-type relates_to`, put `Part of #<map>` at the top of its description, and use a `wayfinder:<type>` label. |
| Blocking | Prefer native blocking links via the `/blocked_by #<n>` quick action posted as a note. This is a Premium/Ultimate feature; otherwise use a `Blocked by: #<n>, #<n>` line in the description. A ticket is unblocked when every blocker is closed. |
| Frontier query | List the map’s linked issues, keep open issues with a `wayfinder:<type>` label, and exclude tickets with an open blocker or an assignee. |
| Claim | Assign with `glab issue update <n> --assignee @me`. |
| Resolve | Post the answer with `glab issue note`, close the issue, then append a context pointer (gist + link) to the map’s Decisions-so-far. |

[skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:39-46]()

Sources: [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:1-3]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:7-15]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:17-27]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:37-46]()

### Local Markdown

The local backend stores issues and specs as Markdown files under `.scratch/`. It does not use a tracker CLI: skills create, read, and update the files according to the repository’s conventions. [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:1-3]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:13-19]()

**File layout and conventions:**

| Artifact or state | Convention |
|---|---|
| Feature directory | One feature per `.scratch/<feature-slug>/` directory |
| Specification | `.scratch/<feature-slug>/spec.md` |
| Implementation ticket | One file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`; do not combine tickets into one file |
| Triage state | A `Status:` line near the top of each issue file |
| Comments | Append to the bottom of the file under `## Comments` |

[skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:5-11]()

When a skill says to publish to the issue tracker, create a file under `.scratch/<feature-slug>/`, creating the directory if needed. When it says to fetch a ticket, read the referenced file; the user normally provides a path or issue number. [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:13-19]()

**Wayfinding operations:** The map is `.scratch/<effort>/map.md`; each child ticket is a numbered file under `.scratch/<effort>/issues/`. [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:21-30]()

| Wayfinding operation | Local Markdown convention |
|---|---|
| Map | `.scratch/<effort>/map.md`, containing Notes, Decisions-so-far, and Fog |
| Child ticket | `.scratch/<effort>/issues/NN-<slug>.md`; `Type:` records the type and `Status:` records `claimed` or `resolved` |
| Blocking | A `Blocked by: NN, NN` line near the top; a ticket is unblocked when every listed file is resolved |
| Frontier | Scan issue files for open, unblocked, and unclaimed tickets; the first by number wins |
| Claim | Set `Status: claimed` and save before starting work |
| Resolve | Append the answer under `## Answer`, set `Status: resolved`, then append a context pointer to the map’s Decisions-so-far |

[skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:23-30]()

Sources: [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:1-19]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:21-30]()

### Diagram: Tracker Selection and Configuration

```mermaid
flowchart TD
    Start["setup-matt-pocock-skills: Section A"] --> Remote["Inspect git remote -v"]
    Remote --> GH["GitHub remote: propose GitHub"]
    Remote --> GL["GitLab remote: propose GitLab"]
    Remote --> Other["No matching remote or user preference"]
    GH --> Choice["Confirm tracker with user"]
    GL --> Choice
    Other --> Choice
    Choice --> GitHub["GitHub: gh CLI"]
    Choice --> GitLab["GitLab: glab CLI"]
    Choice --> Local["Local Markdown: .scratch/"]
    Choice --> Freeform["Other: describe workflow"]
    GitHub --> Config["Write docs/agents/issue-tracker.md"]
    GitLab --> Config
    Local --> Config
    Freeform --> Config
```

This diagram connects the setup skill’s natural-language choice of tracker to its configured command surface or local file convention. The setup process recommends a host based on the remote, asks the user to choose, and records the result in `docs/agents/issue-tracker.md`. [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-51]()

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:38-51]()

### Diagram: Wayfinding Operations Across Backends

```mermaid
flowchart LR
    Wayfinder["/wayfinder: map, child tickets, frontier, claim, resolve"] --> GitHub["issue-tracker-github.md"]
    Wayfinder --> GitLab["issue-tracker-gitlab.md"]
    Wayfinder --> Local["issue-tracker-local.md"]

    GitHub --> GHMap["gh issue create --label wayfinder:map"]
    GitHub --> GHChild["GitHub sub-issue; wayfinder:type"]
    GitHub --> GHBlock["gh issue --blocked-by; native dependencies"]
    GitHub --> GHClaim["gh issue edit --add-assignee @me"]
    GitHub --> GHResolve["gh issue comment; gh issue close"]

    GitLab --> GLMap["glab issue create --label wayfinder:map"]
    GitLab --> GLChild["linked issue; wayfinder:type"]
    GitLab --> GLBlock["/blocked_by quick action"]
    GitLab --> GLClaim["glab issue update --assignee @me"]
    GitLab --> GLResolve["glab issue note; glab issue close"]

    Local --> LocalMap[".scratch/<effort>/map.md"]
    Local --> LocalChild[".scratch/<effort>/issues/NN-<slug>.md"]
    Local --> LocalBlock["Blocked by: NN, NN"]
    Local --> LocalClaim["Status: claimed"]
    Local --> LocalResolve["Status: resolved; ## Answer"]
```

The diagram maps the shared `/wayfinder` concepts to the backend-specific commands and files documented in each tracker template. [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:41-50]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:37-46]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:21-30]()

Sources: [skills/engineering/setup-matt-pocock-skills/issue-tracker-github.md:41-50]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-gitlab.md:37-46]() [skills/engineering/setup-matt-pocock-skills/issue-tracker-local.md:21-30]()

## Mainstream Trackers Only Scoping Decision

The repository provides first-class templates for exactly three trackers: GitHub (`gh`), GitLab (`glab`), and local Markdown under `.scratch/`. First-class integrations for other trackers—including Jira, Linear, Azure DevOps, Trello, YouTrack, and new agent-focused trackers—are out of scope. [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-49]() [.out-of-scope/mainstream-issue-trackers-only.md:1-9]()

The limit is a maintenance decision, not a popularity ranking. Each backend hard-codes commands, flags, and output parsing into skills; it must continue to work as its CLI changes and be tested against workflows such as `/to-spec`, `/to-tickets`, and `/triage`. The maintainer uses GitHub and can maintain that backend; GitLab is close enough in shape to support, and local Markdown needs no CLI. [ .out-of-scope/mainstream-issue-trackers-only.md:11-15]()

For another tracker, use the setup skill’s “Other” option: describe the workflow in a paragraph, which is recorded as prose in the repository’s `docs/agents/issue-tracker.md`. That configuration belongs to the user’s repository; it is not a maintained first-class backend template. [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-49]() [.out-of-scope/mainstream-issue-trackers-only.md:16-17]()

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-49]() [.out-of-scope/mainstream-issue-trackers-only.md:1-17]()

### Diagram: Mainstream Tracker Scoping Decision

```mermaid
flowchart TD
    Request["Request first-class tracker backend"] --> Supported{"One of the three supported backends?"}
    Supported -->|"Yes"| Backend["Use GitHub gh, GitLab glab, or local .scratch/"]
    Supported -->|"No"| Costs["New backend adds CLI shape and maintenance"]
    Costs --> Testing["Must keep working as CLI evolves"]
    Testing --> Coverage["Must test with /to-spec, /to-tickets, /triage"]
    Coverage --> Other["Use setup-matt-pocock-skills: Other"]
    Other --> Prose["Record described workflow in docs/agents/issue-tracker.md"]
```

This diagram summarizes the scope boundary: the three template-backed options are first-class; other trackers use the user-owned freeform configuration rather than a repository-maintained backend. [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-49]() [.out-of-scope/mainstream-issue-trackers-only.md:3-17]()

Sources: [skills/engineering/setup-matt-pocock-skills/SKILL.md:42-49]() [.out-of-scope/mainstream-issue-trackers-only.md:3-17]()

---

# Page: Triage

# Triage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/invocation.md](.agents/invocation.md)
- [.github/workflows/needs-info.yml](.github/workflows/needs-info.yml)
- [.github/workflows/triage-label.yml](.github/workflows/triage-label.yml)
- [docs/engineering/diagnosing-bugs.md](docs/engineering/diagnosing-bugs.md)
- [docs/engineering/setup-matt-pocock-skills.md](docs/engineering/setup-matt-pocock-skills.md)
- [docs/engineering/triage.md](docs/engineering/triage.md)
- [skills/engineering/grill-with-docs/SKILL.md](skills/engineering/grill-with-docs/SKILL.md)
- [skills/engineering/setup-matt-pocock-skills/domain.md](skills/engineering/setup-matt-pocock-skills/domain.md)
- [skills/engineering/triage/AGENT-BRIEF.md](skills/engineering/triage/AGENT-BRIEF.md)
- [skills/engineering/triage/OUT-OF-SCOPE.md](skills/engineering/triage/OUT-OF-SCOPE.md)
- [skills/engineering/triage/SKILL.md](skills/engineering/triage/SKILL.md)

</details>



## Purpose and Scope

The purpose of the `triage` skill (`skills/engineering/triage/SKILL.md`) is to process inbound issues and external pull requests through a strict state machine of triage roles [docs/engineering/triage.md:3-5](), [skills/engineering/triage/SKILL.md:3-11](). It serves as an un-opinionated intake filter for work originating outside the repository—such as raw bug reports, feature requests, or external contributions—ensuring that items are properly verified, refined via grilling if needed, and converted into structured agent briefs before being handed over to autonomous runners [docs/engineering/triage.md:3-5](), [skills/engineering/triage/SKILL.md:3-11]().

Sources: [docs/engineering/triage.md:3-5](), [skills/engineering/triage/SKILL.md:3-11]()

---

## Triage State Machine

The workflow transitions issues through a set of canonical "state roles" and "category roles". While the actual label strings in a repository may vary based on configuration (mapped via `/setup-matt-pocock-skills`), the logic relies on these internal definitions [skills/engineering/triage/SKILL.md:43-44]().

### Triage Roles

| Role Type | Name | Description |
| :--- | :--- | :--- |
| **Category** | `bug` | Something in the system is broken or malfunctioning [skills/engineering/triage/SKILL.md:28-28](). |
| **Category** | `enhancement` | A request for a new feature or improvement [skills/engineering/triage/SKILL.md:29-29](). |
| **State** | `needs-triage` | The default starting state; requires maintainer evaluation [skills/engineering/triage/SKILL.md:33-33](). |
| **State** | `needs-info` | Blocked waiting for the reporter to provide more details [skills/engineering/triage/SKILL.md:34-34](). |
| **State** | `ready-for-agent` | Fully specified and ready for an autonomous AI agent to implement [skills/engineering/triage/SKILL.md:35-35](). |
| **State** | `ready-for-human` | Requires human intervention (e.g., judgment calls, external access, design decisions, manual testing) [skills/engineering/triage/SKILL.md:36-36](). |
| **State** | `wontfix` | The issue will not be actioned [skills/engineering/triage/SKILL.md:37-37](). |

Every triaged issue must carry exactly one category role and one state role [skills/engineering/triage/SKILL.md:41-41](). For Pull Requests, `ready-for-agent` signifies that an agent should take the next step on the existing diff; `ready-for-human` means it's ready for a human to merge [skills/engineering/triage/SKILL.md:39-40]().

### State Transitions

An unlabeled issue typically enters at `needs-triage` (automated via GitHub workflows such as `.github/workflows/triage-label.yml:18-19]`). From there, it follows a directed path:
- `needs-triage` → `needs-info`, `ready-for-agent`, `ready-for-human`, or `wontfix` [skills/engineering/triage/SKILL.md:45-45]().
- `needs-info` returns to `needs-triage` once the reporter replies [skills/engineering/triage/SKILL.md:45-45](). Stale `needs-info` issues are automatically closed after 14 days without activity via `.github/workflows/needs-info.yml:22-27]().
- The maintainer can override transitions at any time [skills/engineering/triage/SKILL.md:45-45]().

Sources: [skills/engineering/triage/SKILL.md:24-46](), [docs/engineering/triage.md:27-39](), [.github/workflows/triage-label.yml:18-19](), [.github/workflows/needs-info.yml:22-27]()

---

## The Three-Bucket Attention View

When a maintainer invokes `/triage` to see what needs attention, the system queries the issue tracker and organizes results into three priority buckets, sorted oldest first [skills/engineering/triage/SKILL.md:58-59]():

1. **Unlabeled:** Issues that have never been triaged [skills/engineering/triage/SKILL.md:60-60]().
2. **`needs-triage`:** Issues where evaluation is currently in progress [skills/engineering/triage/SKILL.md:61-61]().
3. **`needs-info` (Active):** Issues where the reporter has replied since the last triage notes were posted [skills/engineering/triage/SKILL.md:62-62]().

The system includes external PRs in these buckets (marked with `[PR]`) while ignoring collaborator PRs [skills/engineering/triage/SKILL.md:64-64]().

Sources: [skills/engineering/triage/SKILL.md:48-67](), [docs/engineering/triage.md:59-64]()

---

## Triage Pipeline: Grill-then-Brief

Triaging a specific issue follows a structured pipeline to ensure high-quality specifications.

### 1. Context Gathering & Out-of-Scope Check
The agent reads the full issue or PR (body, comments, labels, author, dates; for a PR, the diff too) [skills/engineering/triage/SKILL.md:70-70](). It performs two codebase checks:
- **Redundancy:** Searching for existing implementations of the requested behavior by domain concept, reporting where it looked. If found, it's an already-implemented `wontfix` [skills/engineering/triage/SKILL.md:70-70]().
- **Prior Rejection:** Reading `.out-of-scope/*.md` and surfacing any that resembles this request [skills/engineering/triage/SKILL.md:70-71](), [skills/engineering/triage/OUT-OF-SCOPE.md:72-76]().

### 2. Recommendation
The agent tells the maintainer its category and state recommendation with reasoning, plus a brief codebase summary relevant to the request (including whether it's already implemented) [skills/engineering/triage/SKILL.md:72-72]().

### 3. Verification
Before any grilling, the agent checks that the claim holds up. For a bug, it reproduces it from the reporter's steps. For a PR, it confirms the diff does what it claims by checking it out and running relevant tests or commands [skills/engineering/triage/SKILL.md:74-75]().

### 4. Grilling
If the request needs fleshing out, the agent calls the `grilling` and `domain-modeling` skills to sharpen domain terms and update `GLOSSARY.md`/ADRs inline as decisions land [skills/engineering/triage/SKILL.md:76-77](). The `domain-modeling` skill creates `GLOSSARY.md` and ADRs lazily when terms or decisions are resolved [skills/engineering/setup-matt-pocock-skills/domain.md:10-12]().

### 5. Application of Outcome
Depending on the final state, the agent performs specific actions:
- **`ready-for-agent`**: Posts an agent brief comment formatted according to `AGENT-BRIEF.md` [skills/engineering/triage/AGENT-BRIEF.md:41-68](), [skills/engineering/triage/SKILL.md:79-79]().
- **`ready-for-human`**: Posts a brief with the same structure as an agent brief, but notes why it can't be delegated (judgment calls, external access, design decisions, manual testing) [skills/engineering/triage/SKILL.md:80-81]().
- **`needs-info`**: Posts triage notes using a specific template to establish "What we've established so far" vs. "What we still need from you" [skills/engineering/triage/SKILL.md:82-82](), [skills/engineering/triage/SKILL.md:92-108]().
- **`wontfix`**: Closes the issue.
    - If **already implemented**: points to where it lives; does not write to `.out-of-scope/` [skills/engineering/triage/SKILL.md:83-84]().
    - If **rejected (bug)**: gives a polite explanation, then closes [skills/engineering/triage/SKILL.md:85-85]().
    - If **rejected (enhancement)**: writes to `.out-of-scope/`, links to it from a comment, then closes [skills/engineering/triage/SKILL.md:86-86](), [skills/engineering/triage/OUT-OF-SCOPE.md:90-97]().
- **`needs-triage`**: Applies the role, with an optional comment if there's partial progress [skills/engineering/triage/SKILL.md:87-87]().

Sources: [skills/engineering/triage/SKILL.md:68-108](), [skills/engineering/triage/OUT-OF-SCOPE.md:70-97](), [skills/engineering/triage/AGENT-BRIEF.md:41-68](), [docs/engineering/triage.md:51-58](), [skills/engineering/setup-matt-pocock-skills/domain.md:10-12]()

---

## Agent Briefs (`AGENT-BRIEF.md`)

An agent brief is the authoritative contract for an AFK (Away From Keyboard) agent, posted as a structured comment on a GitHub issue or PR when it moves to `ready-for-agent` [skills/engineering/triage/AGENT-BRIEF.md:3-3]().

### Design Principles
- **Durability over precision:** Avoid file paths or line numbers that may go stale. Reference types, function signatures, and behavioral contracts instead [skills/engineering/triage/AGENT-BRIEF.md:9-18]().
- **Behavioral, not procedural:** Describe *what* the system should do, not *how* to code it [skills/engineering/triage/AGENT-BRIEF.md:19-27]().
- **Complete acceptance criteria:** Provide concrete, testable checkboxes so the agent knows when it's done [skills/engineering/triage/AGENT-BRIEF.md:28-34]().
- **Explicit scope boundaries:** State what is out of scope to prevent gold-plating [skills/engineering/triage/AGENT-BRIEF.md:35-38]().

### Brief Structure Template
The brief follows a mandatory template defined in `skills/engineering/triage/AGENT-BRIEF.md` [skills/engineering/triage/AGENT-BRIEF.md:41-68]():
- **Category:** `bug` / `enhancement`.
- **Summary:** One-line description of what needs to happen.
- **Current behavior:** Describes what happens now (broken behavior for bugs, status quo for enhancements).
- **Desired behavior:** Describes what should happen after completion.
- **Key interfaces:** Specific types, function signatures, or config shapes.
- **Acceptance criteria:** Checkboxes of testable criteria.
- **Out of scope:** Explicit exclusions.

Sources: [skills/engineering/triage/AGENT-BRIEF.md:1-68](), [docs/engineering/triage.md:57-58]()

---

## The `.out-of-scope/` Documentation System

To maintain institutional memory, rejected feature requests are documented in the `.out-of-scope/` directory (`skills/engineering/triage/OUT-OF-SCOPE.md`) [skills/engineering/triage/OUT-OF-SCOPE.md:3-7]().

### Implementation Details
- **File per Concept:** Files use short, descriptive kebab-case concept names (e.g., `dark-mode.md`), grouping multiple issues requesting the same concept under a single file [skills/engineering/triage/OUT-OF-SCOPE.md:17-17](), [skills/engineering/triage/OUT-OF-SCOPE.md:57-58]().
- **Deduplication:** When a new issue matches an existing concept, the agent appends it to the "Prior requests" list in the existing file rather than duplicating [skills/engineering/triage/OUT-OF-SCOPE.md:93-94]().
- **Substantive Reasoning:** Documentation must capture the *why* (project scope, technical constraints, strategic decisions) rather than temporary circumstances [skills/engineering/triage/OUT-OF-SCOPE.md:60-68]().
- **Rejection vs. Implementation:** Only **enhancements** (not bugs) rejected as `wontfix` are added here. Already-implemented features point to code and are excluded from `.out-of-scope/` to avoid poisoning deduplication checks with false rejections [skills/engineering/triage/OUT-OF-SCOPE.md:84-88]().

Sources: [skills/engineering/triage/OUT-OF-SCOPE.md:1-105](), [docs/engineering/triage.md:41-50]()

---

## System Architecture Diagrams

### Diagram 1: Triage Skill Entity Mapping
This diagram maps natural language triage operations to code entities.

```mermaid
graph TD
    subgraph Natural_Language_Space
        UserCmd["Maintainer: '/triage'"]
        AttentionRequest["'Show me anything that needs my attention'"]
        MoveCmd["'Move #42 to ready-for-agent'"]
    end

    subgraph Code_Entity_Space
        TriageSkill["skills/engineering/triage/SKILL.md"]
        StateRoles["State Roles: needs-triage, ready-for-agent, wontfix"]
        AgentBriefTemplate["skills/engineering/triage/AGENT-BRIEF.md"]
        OutOfScopeSystem["skills/engineering/triage/OUT-OF-SCOPE.md"]
        TriageLabelsConfig["docs/agents/triage-labels.md"]
        TriageLabelWorkflow[".github/workflows/triage-label.yml"]
        NeedsInfoWorkflow[".github/workflows/needs-info.yml"]
        SetupSkill["skills/engineering/setup-matt-pocock-skills/SKILL.md"]
        OpenAIConfig["skills/engineering/triage/agents/openai.yaml"]
    end

    UserCmd --> TriageSkill
    AttentionRequest --> TriageSkill
    MoveCmd --> TriageSkill
    
    TriageSkill -->|"Transitions [SKILL.md:45]"| StateRoles
    TriageSkill -->|"Generates [SKILL.md:79]"| AgentBriefTemplate
    TriageSkill -->|"Writes to [SKILL.md:85]"| OutOfScopeSystem
    TriageSkill -->|"Maps to tracker labels via [SKILL.md:43]"| TriageLabelsConfig
    SetupSkill -->|"Configures [docs/engineering/setup-matt-pocock-skills.md:21]"| TriageLabelsConfig
    TriageLabelWorkflow -->|"Adds needs-triage label [.github/workflows/triage-label.yml:19]"| StateRoles
    NeedsInfoWorkflow -->|"Closes stale needs-info [.github/workflows/needs-info.yml:22]"| StateRoles
    TriageSkill -->|"Defined in [agents/openai.yaml:1-6]"| OpenAIConfig
```
Sources: [skills/engineering/triage/SKILL.md:2-45](), [skills/engineering/triage/AGENT-BRIEF.md:41-68](), [skills/engineering/triage/OUT-OF-SCOPE.md:8-15](), [docs/engineering/setup-matt-pocock-skills.md:21](), [.github/workflows/triage-label.yml:18-19](), [.github/workflows/needs-info.yml:22-27]()

### Diagram 2: Data Flow for Issue Processing
This diagram details the execution pathway from issue parsing to outcome application.

```mermaid
flowchart TD
    Issue["Issue Tracker Data"] --> Context["Gather Context [SKILL.md:70]"]
    Context --> OOSCheck["Check .out-of-scope/*.md [SKILL.md:70]"]
    OOSCheck --> Recommend["Recommend Category & State [SKILL.md:72]"]
    
    Recommend --> ActionChoice{"Maintainer Decision"}
    
    ActionChoice -- "Bug" --> Repro["Verify/Reproduce [SKILL.md:74]"]
    ActionChoice -- "Underspecified" --> Grill["/grilling & /domain-modeling [SKILL.md:76]"]
    ActionChoice -- "Ready" --> Apply["Apply Outcome [SKILL.md:78]"]
    
    Repro --> Apply
    Grill --> Apply
    
    subgraph ApplyOutcome ["Apply Outcome [SKILL.md:78-87]"]
        direction TB
        AgentBrief["Post AGENT-BRIEF.md [SKILL.md:79]"]
        NeedsInfo["Post Triage Notes [SKILL.md:82]"]
        WontFix["Update .out-of-scope/ [SKILL.md:86]"]
    end
    
    Apply --> ApplyOutcome
```
Sources: [skills/engineering/triage/SKILL.md:68-108](), [skills/engineering/triage/OUT-OF-SCOPE.md:70-97](), [skills/engineering/triage/AGENT-BRIEF.md:41-68]()

---

# Page: Wizard: Scripting Human-Only Steps

# Wizard: Scripting Human-Only Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/wizard.md](docs/engineering/wizard.md)
- [skills/engineering/wizard/SKILL.md](skills/engineering/wizard/SKILL.md)
- [skills/engineering/wizard/agents/openai.yaml](skills/engineering/wizard/agents/openai.yaml)
- [skills/engineering/wizard/template.sh](skills/engineering/wizard/template.sh)

</details>



This page documents the `wizard` skill (`skills/engineering/wizard/SKILL.md`), which generates interactive bash scripts from a standard template (`skills/engineering/wizard/template.sh`) to guide humans through manual procedures [docs/engineering/wizard.md:1-4]().

## Purpose and Scope

The `wizard` skill generates an interactive bash script that guides a human, step by step, through manual procedures that cannot be automated by an agent [docs/engineering/wizard.md:1-3](). This includes configuring third-party services, executing one-off migrations, or transitioning a project between states [docs/engineering/wizard.md:1-3](). Rather than presenting static instructions in a chat log where they scroll away, the wizard functions as an executable program that drives the procedure and maintains runtime state [docs/engineering/wizard.md:5-9]().

The agent authors the script based on repository analysis but never executes it [docs/engineering/wizard.md:5-5](). The human runs the script locally, performing actions like clicking dashboards, copying keys, and pressing Enter [docs/engineering/wizard.md:5-6]().

Sources: [docs/engineering/wizard.md:1-6](), [docs/engineering/wizard.md:9-9](), [skills/engineering/wizard/SKILL.md:1-4]()

## When to Reach for It

The `wizard` skill is invoked either explicitly via `/wizard` or automatically when an agent encounters an un-automatable manual barrier, such as minting an API key or clicking through an unfamiliar dashboard [docs/engineering/wizard.md:7-9]().

| Situation | What the wizard does |
| --- | --- |
| A new dev needs multiple services configured before the app boots [docs/engineering/wizard.md:15-15]() | Opens each dashboard in order, captures keys, writes them to `.env` and CI secrets [docs/engineering/wizard.md:15-15]() |
| A one-off migration requires specific sequential switches [docs/engineering/wizard.md:16-16]() | Sequences irreversible steps behind confirmation gates [docs/engineering/wizard.md:16-16]() |
| A project transitions from state A to state B [docs/engineering/wizard.md:17-17]() | Walks through the transition and reports uncompleted actions [docs/engineering/wizard.md:17-17]() |
| Replacing static README instructions [docs/engineering/wizard.md:18-18]() | Generates an executable version that fails visibly when a step goes stale [docs/engineering/wizard.md:18-18]() |

It is distinct from decision-making primitives like `/grill-with-docs` or `/to-spec`; the wizard handles operational execution after decisions are settled [docs/engineering/wizard.md:20-20]().

Sources: [docs/engineering/wizard.md:7-21]()

## Prerequisites and `gh` CLI Fallbacks

Generating a wizard requires no specific prerequisites [docs/engineering/wizard.md:23-24](). The resulting script executes in a `bash` environment and leverages the GitHub CLI (`gh`) when stages require setting repository secrets or variables [docs/engineering/wizard.md:23-24]().

If `gh` is missing or unauthenticated, the script does not fail [docs/engineering/wizard.md:24-25](). Instead, `set_secret` and `set_var` record the skipped action and emit a warning via `warn()`, ensuring the closing summary provides manual fallback instructions [docs/engineering/wizard.md:24-25](), [skills/engineering/wizard/template.sh:155-178]().

Sources: [docs/engineering/wizard.md:23-25](), [skills/engineering/wizard/template.sh:155-178]()

## Stages, Scoping, and Progress (`TOTAL_STAGES`)

A **stage** represents a single, focused task on one screen [docs/engineering/wizard.md:28-28](). To keep instructions concise, the script clears the terminal between stages via `_clear()` [skills/engineering/wizard/template.sh:33-37](). Stages are authored in dependency order, driven by the `TOTAL_STAGES` variable which populates the progress display (`Stage X/Y`) [docs/engineering/wizard.md:28-29](), [skills/engineering/wizard/template.sh:23-57]().

### Scoping the Procedure

Before generating code, the skill inspects repository files to determine required inputs [docs/engineering/wizard.md:30-31](), [skills/engineering/wizard/SKILL.md:16-23]():
* Environment templates: `.env`, `.env.example`, `.env.*` [docs/engineering/wizard.md:30-31](), [skills/engineering/wizard/SKILL.md:20-20]()
* Infrastructure config: `docker-compose*`, framework configurations [docs/engineering/wizard.md:30-31](), [skills/engineering/wizard/SKILL.md:20-20]()
* CI definitions: `.github/workflows/*` (parsing every `secrets.*` and `vars.*` reference) [docs/engineering/wizard.md:30-31](), [skills/engineering/wizard/SKILL.md:20-20]()

Scoping maps each captured value to a specific destination [docs/engineering/wizard.md:32-41]():

| Destination | When |
| --- | --- |
| `.env` only [docs/engineering/wizard.md:36-36]() | Local development requires it; CI does not [docs/engineering/wizard.md:36-36]() |
| GitHub secret [docs/engineering/wizard.md:37-37]() | CI reads it, and it contains sensitive data [docs/engineering/wizard.md:37-37]() |
| GitHub variable [docs/engineering/wizard.md:38-38]() | CI reads it, and it is public [docs/engineering/wizard.md:38-38]() |
| Both `.env` and a secret [docs/engineering/wizard.md:39-39]() | Required by both local dev and CI [docs/engineering/wizard.md:39-39]() |
| Nowhere [docs/engineering/wizard.md:40-40]() | Pure action stage (e.g., flipping a switch or upgrading a plan) [docs/engineering/wizard.md:40-40]() |

Sources: [docs/engineering/wizard.md:28-41](), [skills/engineering/wizard/SKILL.md:16-25]()

## Template Architecture and Library Functions

All wizards are built by copying `skills/engineering/wizard/template.sh` and appending custom stages below the `STAGES` marker [docs/engineering/wizard.md:42-45](), [skills/engineering/wizard/SKILL.md:35-36](). The code above the marker is a fixed library and must never be hand-edited [docs/engineering/wizard.md:42-45](), [skills/engineering/wizard/template.sh:6-8]().

### Key Library Functions

| Function | Role / Implementation Details | Source |
| :------- | :---------------------------- | :----- |
| `_clear()` | Wipes terminal via `tput clear` or ANSI escape codes (`\033[2J\033[3J\033[H`), ensuring only the current step is visible. No-op in non-terminals. | [skills/engineering/wizard/template.sh:33-37]() |
| `banner "Title"` | Displays the opening frame, total stage count, and general operating guidelines, followed by a pause prompt. | [skills/engineering/wizard/template.sh:39-48]() |
| `stage "Name"` | Increments `_STAGE_INDEX`, clears the terminal, and renders the progress header (`▸ Stage X/Y · Name`). | [skills/engineering/wizard/template.sh:50-57]() |
| `say "..."`, `step "..."`, `note "..."`, `warn "..."` | Formatted output primitives for descriptions, browser action items (`•`), dim notes, and yellow warning alerts. | [skills/engineering/wizard/template.sh:59-65]() |
| `open_url URL` | Cross-platform URL opener supporting `wslview`, `explorer.exe`, `xdg-open`, and `open`. | [skills/engineering/wizard/template.sh:66-76]() |
| `pause "msg"` | Blocks execution until the human presses Enter. | [skills/engineering/wizard/template.sh:78-82]() |
| `confirm "question"` | Presents a `y/N` decision gate, returning success if the reply matches `[Yy]`. | [skills/engineering/wizard/template.sh:84-90]() |
| `ask KEY "Prompt"` | Prompts for visible input, offering existing `.env` values as defaults via `_existing()`. Uses Readline wrappers for cursor placement. | [skills/engineering/wizard/template.sh:109-120]() |
| `ask_secret KEY "Prompt"` | Identical to `ask`, but utilizes `read -rs` to suppress terminal echoing for credentials. | [skills/engineering/wizard/template.sh:122-136]() |
| `write_env KEY VALUE` | Upserts `KEY='VALUE'` into `ENV_FILE` idempotently, handling quoting and tracking writes in `WRITTEN_ENV`. | [skills/engineering/wizard/template.sh:138-151]() |
| `set_secret NAME VALUE`, `set_var NAME VALUE` | Sets GitHub repository secrets or variables via `gh secret set` / `gh variable set`, falling back to `SKIPPED` array tracking if `gh` is unavailable. | [skills/engineering/wizard/template.sh:153-178]() |

Sources: [docs/engineering/wizard.md:42-47](), [skills/engineering/wizard/template.sh:33-178]()

## Natural Language Space to Code Entity Space: Scoping & Generation

Diagram: Natural Language Space to Scoping Code Entities
```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        NL1["DiscoverMissingAPIsAndCredentials"]
        NL2["MapLocalVersusCISensitiveRequirements"]
        NL3["TraceDashboardNavigationWorkflows"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CE1[".envAndDockerComposeFiles"]:::file
        CE2[".githubWorkflowsSecretsAndVars"]:::file
        CE3["skills/engineering/wizard/SKILL.md"]:::file
        CE4["skills/engineering/wizard/template.sh"]:::file
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    CE3 --> CE4

    classDef file stroke:#333,stroke-width:2px;
```
Sources: [docs/engineering/wizard.md:30-31](), [skills/engineering/wizard/SKILL.md:18-20]()

## Natural Language Space to Code Entity Space: Execution & Runtime

Diagram: Natural Language Space to Execution Code Entities
```mermaid
graph TD
    subgraph Natural_Language_Space_Exec ["Natural Language Space (Execution)"]
        EX1["DisplayWizardOverviewBanner"]
        EX2["OpenDashboardBrowserURL"]
        EX3["PromptUserForSecretOrVariableInput"]
        EX4["PersistToEnvironmentAndCISystem"]
    end

    subgraph Code_Entity_Space_Exec ["Code Entity Space (template.sh Functions)"]
        FN1["banner()"]:::func
        FN2["open_url()"]:::func
        FN3["ask() / ask_secret()"]:::func
        FN4["write_env() / set_secret() / set_var()"]:::func
    end

    EX1 --> FN1
    EX2 --> FN2
    EX3 --> FN3
    EX4 --> FN4

    classDef func stroke:#333,stroke-width:2px;
```
Sources: [skills/engineering/wizard/template.sh:39-178]()

## Wizard Generation and Execution Data Flow

Diagram: Wizard Generation and Execution Flow
```mermaid
graph TD
    subgraph Agent_Generation ["Agent Generation Phase"]
        A[".env and CI Files"] --> B["Analyze Repo for Missing Values"]
        B --> C["Identify Manual Steps"]
        C --> D["Present Ordered Stage List"]
        D --> E["Generate Bash Script via template.sh"]
        E -- "Static Check: bash -n, shellcheck" --> F["Output Executable Script"]
    end

    subgraph Human_Execution ["Human Execution Phase"]
        F --> G["Run Script ./wizard.sh"]
        G --> H["banner() displays title & stages"]
        H --> I["stage() clears screen & shows progress"]
        I --> J["open_url() launches browser"]
        I --> K["ask_secret() captures input securely"]
        K --> L["write_env() upserts to .env"]
        K --> M["set_secret() writes via gh CLI"]
        I --> N["pause() / confirm() gates progression"]
        N -- "Complete" --> O["Closing Summary & Unresolved Items"]
    end
```
Sources: [docs/engineering/wizard.md:30-39](), [skills/engineering/wizard/SKILL.md:16-44](), [skills/engineering/wizard/template.sh:11-178]()

## Ephemeral by Default

Wizard scripts are ephemeral [docs/engineering/wizard.md:48-52](). For one-off migrations or personal setups, the script can be saved to a scratch or `scripts/` directory, executed, and deleted [docs/engineering/wizard.md:50-52](). Reusable setup paths required by other maintainers should be committed to the repository and linked from the `README` [docs/engineering/wizard.md:53-54]().

Sources: [docs/engineering/wizard.md:48-54]()

## Common Questions

* **Do API keys enter the model's context?** No. The agent generates the script rather than executing it [docs/engineering/wizard.md:57-59](). The script captures secrets locally using hidden terminal entry and writes them directly to `.env` or `gh secret` without communicating with any LLM [docs/engineering/wizard.md:57-59]().
* **Can a user correct a mistyped value mid-run?** Not directly. Stages execute sequentially, so an error requires stopping with `Ctrl-C` and re-running [docs/engineering/wizard.md:61-63](). Re-running is fast because existing `.env` values are offered as defaults, allowing the user to press Enter through correct stages [docs/engineering/wizard.md:61-63]().
* **Does the wizard detect pre-existing setup?** Partially [docs/engineering/wizard.md:67-69](). It inspects `.env` files, framework configs, and CI references to avoid prompting for already-satisfied values, but it cannot query third-party dashboards to verify remote account states [docs/engineering/wizard.md:67-69]().

Sources: [docs/engineering/wizard.md:57-69]()

---

# Page: Productivity Skills

# Productivity Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/to-spec.md](docs/engineering/to-spec.md)
- [docs/productivity/handoff.md](docs/productivity/handoff.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/productivity/README.md](skills/productivity/README.md)
- [skills/productivity/handoff/SKILL.md](skills/productivity/handoff/SKILL.md)

</details>



## Purpose and Scope

The **Productivity** bucket contains general workflow tools rather than code-specific capabilities. Its skills support moving work between sessions, learning across sessions, getting decisions from others, and repairing communication when a message does not land. This page introduces the bucket; for details, see [Handoff](#7.1), [Teach](#7.2), and [To-Questionnaire and Wait-What](#7.3). [skills/productivity/README.md:1-13]()

Sources: [skills/productivity/README.md:1-13]()

## High-Level Workflow Overview

The README classifies `handoff`, `teach`, `to-questionnaire`, and `wait-what` as user-invoked skills: they are reached when explicitly requested, rather than selected implicitly by the model. It also lists `grilling` and `writing-for-agents` as model-invoked skills in this bucket. [skills/productivity/README.md:5-20]()

The four skills covered here address different workflow needs: `handoff` makes active work portable, `teach` supports multi-session learning, `to-questionnaire` structures a decision for someone else to answer, and `wait-what` re-pitches a message in plain English using `GLOSSARY.md` vocabulary. [skills/productivity/README.md:10-13]()

Sources: [skills/productivity/README.md:5-20]()

### Communication and State Management

- **`handoff`** creates a portable document for another agent. It writes to the OS temporary directory, includes suggested skills for the next agent, and references existing artifacts rather than duplicating them. [skills/productivity/handoff/SKILL.md:8-16]()
- **`wait-what`** re-pitches a message in plain English using `GLOSSARY.md` vocabulary when the message does not land. [skills/productivity/README.md:13]()
- **`teach`** uses the current directory as a stateful teaching workspace across multiple sessions. [skills/productivity/README.md:11]()
- **`to-questionnaire`** turns a decision the user cannot answer alone into a Markdown questionnaire for async or meeting-based completion. [skills/productivity/README.md:12]()

Sources: [skills/productivity/README.md:10-13](), [skills/productivity/handoff/SKILL.md:8-16]()

### Planning and Skill Development

The productivity bucket also lists `grill-me`, a user-invoked interview for resolving a plan or design, and `grilling`, its model-invoked counterpart. `writing-for-agents` is a model-invoked skill for writing documents consumed by agents. [skills/productivity/README.md:9,19-20]()

Sources: [skills/productivity/README.md:9,19-20]()

### Mapping Productivity Skills to Code Entities

This diagram connects common user intents to the skill identifiers and files that implement them. [skills/productivity/README.md:5-13](), [skills/productivity/handoff/SKILL.md:8-16]()

**Productivity Intents and Skill Files**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        HandoffIntent["Move work to another session or harness"]
        TeachIntent["Learn a concept across sessions"]
        QuestionnaireIntent["Ask someone else to decide"]
        WaitWhatIntent["A message did not land"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        HandoffSkill["handoff"]
        TeachSkill["teach"]
        QuestionnaireSkill["to-questionnaire"]
        WaitWhatSkill["wait-what"]
        HandoffFile["skills/productivity/handoff/SKILL.md"]
    end
    HandoffIntent --> HandoffSkill
    TeachIntent --> TeachSkill
    QuestionnaireIntent --> QuestionnaireSkill
    WaitWhatIntent --> WaitWhatSkill
    HandoffSkill --> HandoffFile
```
Sources: [skills/productivity/README.md:10-13](), [skills/productivity/handoff/SKILL.md:8-16]()

### Invocation Taxonomy and Flow

The README describes the productivity bucket’s user-invoked skills as explicitly requested, and its model-invoked skills as reachable by the model or user. `handoff` provides a concrete example: its frontmatter sets `disable-model-invocation: true`, and its instructions say to write a handoff document. [skills/productivity/README.md:5-20](), [skills/productivity/handoff/SKILL.md:1-8]()

**Invocation Rules and Handoff Behavior**
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ExplicitRequest["User explicitly requests handoff"]
        ModelSelection["Model selects a model-invoked skill"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        HandoffFrontmatter["handoff SKILL.md frontmatter"]
        HandoffInstruction["handoff instructions"]
        ModelSkills["grilling and writing-for-agents"]
    end
    subgraph Outcome["Outcome"]
        HandoffDocument["Document in OS temporary directory"]
    end
    ExplicitRequest --> HandoffFrontmatter
    HandoffFrontmatter --> HandoffInstruction
    HandoffInstruction --> HandoffDocument
    ModelSelection --> ModelSkills
```
Sources: [skills/productivity/README.md:5-20](), [skills/productivity/handoff/SKILL.md:1-10]()

---

## 7.1 [Handoff](#7.1)

`handoff` writes a summary of the current conversation to the OS temporary directory so a fresh agent can continue the work. It includes a suggested-skills section, references existing artifacts instead of copying them, and redacts sensitive information. [skills/productivity/handoff/SKILL.md:8-16]()

Use it when work needs to travel to another session or destination. It is distinct from `/compact`: the handoff documentation recommends `/compact` for ordinary same-session phase changes and describes `handoff` as useful when work must move to a new harness, directory, colleague, or parallel side task. For details, see [Handoff](#7.1). [docs/productivity/handoff.md:3-5](), [docs/productivity/handoff.md:20-28]()

Sources: [skills/productivity/handoff/SKILL.md:8-16](), [docs/productivity/handoff.md:3-5](), [docs/productivity/handoff.md:20-28]()

---

## 7.2 [Teach](#7.2)

`teach` is a user-invoked skill for teaching a new skill or concept over multiple sessions, using the current directory as a stateful teaching workspace. [skills/productivity/README.md:5-11]()

For the workspace files, learning records, and multi-session learning process, see [Teach](#7.2).

Sources: [skills/productivity/README.md:5-11]()

---

## 7.3 [To-Questionnaire and Wait-What](#7.3)

These user-invoked skills address two distinct communication needs: getting an answer from someone else and making a message easier to understand. [skills/productivity/README.md:5-13]()

### To-Questionnaire

`to-questionnaire` turns a decision the user cannot answer alone into a Markdown questionnaire for async completion or a meeting. For details, see [To-Questionnaire and Wait-What](#7.3). [skills/productivity/README.md:12]()

### Wait-What

`wait-what` re-pitches a message in plain English using `GLOSSARY.md` vocabulary when the message does not land. For details, see [To-Questionnaire and Wait-What](#7.3). [skills/productivity/README.md:13]()

Sources: [skills/productivity/README.md:5-13]()

---

# Page: Handoff

# Handoff

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/engineering/to-spec.md](docs/engineering/to-spec.md)
- [docs/productivity/handoff.md](docs/productivity/handoff.md)
- [skills/productivity/handoff/SKILL.md](skills/productivity/handoff/SKILL.md)
- [skills/productivity/handoff/agents/openai.yaml](skills/productivity/handoff/agents/openai.yaml)

</details>



The `handoff` skill is a user-invoked productivity skill that writes a compact, portable Markdown summary of the current conversation to the operating system’s temporary directory so another agent can continue the work [skills/productivity/handoff/SKILL.md:2-10](), [docs/productivity/handoff.md:3-5, 9]().

## Purpose and Scope

`handoff` is for moving work between contexts that cannot otherwise share the current conversation—for example, to a different harness, directory, colleague, or parallel side task [docs/productivity/handoff.md:11-18, 24-28](). Its purpose is portability, not simply shortening a conversation: the result is a file another agent can read [docs/productivity/handoff.md:3-5, 38-42]().

The skill is explicitly user-invoked: its frontmatter sets `disable-model-invocation: true`, and the documentation says to invoke it with `/handoff` [skills/productivity/handoff/SKILL.md:1-5](), [docs/productivity/handoff.md:9-10](). Its `argument-hint` asks what the next session will be used for; when the user supplies an argument, the skill treats it as the next session’s focus and tailors the document accordingly [skills/productivity/handoff/SKILL.md:4, 16]().

Sources:
- [skills/productivity/handoff/SKILL.md:1-16]()
- [docs/productivity/handoff.md:3-18, 24-28, 38-42]()

## Implementation and Data Flow

The skill’s instructions define the handoff process: summarize the current conversation for a fresh agent, write the document outside the current workspace to the OS temporary directory (`$TMPDIR`, falling back to `/tmp`; `%TEMP%` on Windows), include suggested skills for the receiving agent, avoid copying information already captured in other artifacts, and redact sensitive information [skills/productivity/handoff/SKILL.md:8-16](). The provided skill files specify this behavior as instructions; they do not define a separate handoff implementation function or class [skills/productivity/handoff/SKILL.md:1-16]().

The user’s argument focuses the handoff on the next session’s work, rather than requiring the receiving agent to reconstruct the intended task from a generic summary [skills/productivity/handoff/SKILL.md:4, 16](). The receiving agent should be given the file’s path and asked to read it; the documentation warns against interpolating the summary into a shell command, where characters such as backticks or `$(...)` can cause silent truncation [docs/productivity/handoff.md:50-51]().

**Diagram: Session handoff lifecycle**

```mermaid
flowchart LR
    A["Current conversation"] --> B["/handoff"]
    B --> C["Summarize for next session"]
    C --> D["Redact sensitive information"]
    C --> E["Reference existing artifacts by path or URL"]
    C --> F["Add suggested skills"]
    D --> G["Write Markdown file"]
    E --> G
    F --> G
    G --> H["OS temporary directory"]
    H --> I["Receiving agent reads file by path"]
```

Sources:
- [skills/productivity/handoff/SKILL.md:8-16]()
- [docs/productivity/handoff.md:9-10, 32-35, 45-51]()

The temporary directory is intentional because the handoff is a document in transit, not an artifact intended for ongoing maintenance [docs/productivity/handoff.md:44-45, 56-57](). It is not necessarily durable: some environments clear temporary files between sessions, and a reboot may remove them; for delayed or cross-harness transfers, copy the handoff to durable storage and ensure that referenced files are also accessible there [docs/productivity/handoff.md:47-48]().

Sources:
- [skills/productivity/handoff/SKILL.md:8]()
- [docs/productivity/handoff.md:44-48, 56-57]()

## Document Structure and Artifact Referencing

The handoff should preserve the live thread: what is in flight, why it matters to the next task, and what should happen next [skills/productivity/handoff/SKILL.md:8, 16](), [docs/productivity/handoff.md:30-34, 59-60](). It should not duplicate information already recorded in specs, plans, ADRs, issues, commits, or diffs; reference those artifacts by path or URL instead [skills/productivity/handoff/SKILL.md:12](). This keeps the handoff compact and avoids maintaining competing copies of settled details [docs/productivity/handoff.md:34-35]().

| Content | Handoff treatment |
| --- | --- |
| Current work and next-session focus | Summarize the live thread; use the user’s argument to tailor the document when provided [skills/productivity/handoff/SKILL.md:8, 16](). |
| Suggested skills | Name the skills the next agent should call using the Skill tool [skills/productivity/handoff/SKILL.md:10](). |
| Specs, plans, ADRs, issues, commits, and diffs | Reference by path or URL; do not duplicate their content [skills/productivity/handoff/SKILL.md:12](). |
| Sensitive information | Redact information such as API keys, passwords, and personally identifiable information [skills/productivity/handoff/SKILL.md:14](). |

A handoff can preserve reasoning only insofar as it is relevant to the stated next task. The documentation cautions that unverified assumptions can become false premises when the next agent trusts the handoff without checking them; review the document and mark assumptions as such before passing it on [docs/productivity/handoff.md:59-60]().

Sources:
- [skills/productivity/handoff/SKILL.md:8-16]()
- [docs/productivity/handoff.md:30-35, 59-60]()

## The Suggested-Skills Section

Every handoff must include a **suggested skills** section that names the skills the next agent should call using the Skill tool [skills/productivity/handoff/SKILL.md:10](). This section directs the receiving agent toward relevant capabilities for the stated task, instead of requiring it to rediscover which skills to use [docs/productivity/handoff.md:32]().

Sources:
- [skills/productivity/handoff/SKILL.md:10]()
- [docs/productivity/handoff.md:30-32]()

## Comparison with Compact, Clear, and Forking

Choose the transition based on what needs to survive. `/compact` compresses context and continues in a fresh window within the same workflow; `/clear` empties the window; `/handoff` creates a file that can travel to a different harness, directory, colleague, or side task [docs/productivity/handoff.md:11-20, 38-43]().

| Option | What it preserves | When it fits |
| --- | --- | --- |
| `/compact` | Intent in a compressed context [docs/productivity/handoff.md:38-43]() | Continuing the work in the same harness and directory when a portable file is unnecessary [docs/productivity/handoff.md:20, 38-39](). |
| `/clear` | No previous context [docs/productivity/handoff.md:41-43]() | Starting from nothing when the prior context is disposable [docs/productivity/handoff.md:42](). |
| `/handoff` | Work that needs to move, as a portable file [docs/productivity/handoff.md:28, 38-43]() | Changing harness or directory, sharing work, or forking a side task [docs/productivity/handoff.md:11-18, 24-28](). |
| Forking a session | An exact copy of the context [docs/productivity/handoff.md:53-54]() | A same-machine, same-harness, same-directory fork where copying context is sufficient [docs/productivity/handoff.md:53-54](). |

A handoff is a targeted summary written for a stated next task, whereas a fork inherits an exact copy of the context [docs/productivity/handoff.md:53-54](). If work stays in the same session and no file needs to travel, `/compact` is generally the appropriate choice; the handoff skill is not a more powerful form of compression [docs/productivity/handoff.md:20, 38-39]().

Sources:
- [docs/productivity/handoff.md:11-20, 24-28, 38-43, 53-54]()

## Mapping Natural Language to Code Entities

The user-facing intent “move work to another session” maps to the `/handoff` skill and its instruction to write outside the workspace to the OS temp directory; the task-specific focus maps to the `argument-hint` and argument-handling rule in `SKILL.md` [skills/productivity/handoff/SKILL.md:4, 8, 16](). The skill metadata also marks this operation as user-invoked with `disable-model-invocation: true` [skills/productivity/handoff/SKILL.md:1-5]().

**Diagram: Natural-language intent to handoff skill entities**

```mermaid
flowchart LR
    subgraph N["Natural language space"]
        N1["Move work to another harness"]
        N2["Give the next session a specific focus"]
        N3["Keep existing specification and decision records"]
    end
    subgraph C["Code entity space"]
        C1["skills/productivity/handoff/SKILL.md"]
        C2["argument-hint"]
        C3["disable-model-invocation: true"]
        C4["$TMPDIR or /tmp"]
        C5["Suggested skills section"]
        C6["Reference artifacts by path or URL"]
    end
    N1 --> C1
    C1 --> C3
    C1 --> C4
    N2 --> C2
    C1 --> C5
    N3 --> C6
```

Sources:
- [skills/productivity/handoff/SKILL.md:1-16]()
- [docs/productivity/handoff.md:9-10, 30-35]()

The user-facing choice “stay in this workflow or move the work elsewhere” maps to the documented distinction between `/compact` and `/handoff`: use `/compact` when continuing in the same context, and `/handoff` when a portable document is needed [docs/productivity/handoff.md:20, 38-43](). The handoff file is written to the OS temporary directory and must be opened by path in the new session [skills/productivity/handoff/SKILL.md:8](), [docs/productivity/handoff.md:45-51]().

**Diagram: Session-transition intent to documented entities**

```mermaid
flowchart LR
    subgraph N["Natural language space"]
        N1["Continue in the same harness and directory"]
        N2["Move work to a different harness or directory"]
        N3["Start with no previous context"]
        N4["Give the new agent the handoff"]
    end
    subgraph C["Code and documentation space"]
        C1["/compact"]
        C2["/handoff"]
        C3["/clear"]
        C4["skills/productivity/handoff/SKILL.md"]
        C5["$TMPDIR or /tmp"]
        C6["Read the file by path"]
    end
    N1 --> C1
    N2 --> C2
    N3 --> C3
    C2 --> C4
    C4 --> C5
    N4 --> C6
```

Sources:
- [skills/productivity/handoff/SKILL.md:1-10]()
- [docs/productivity/handoff.md:20, 38-51]()

---

# Page: Teach

# Teach

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/productivity/teach.md](docs/productivity/teach.md)
- [skills/productivity/teach/GLOSSARY-FORMAT.md](skills/productivity/teach/GLOSSARY-FORMAT.md)
- [skills/productivity/teach/LEARNING-RECORD-FORMAT.md](skills/productivity/teach/LEARNING-RECORD-FORMAT.md)
- [skills/productivity/teach/MISSION-FORMAT.md](skills/productivity/teach/MISSION-FORMAT.md)
- [skills/productivity/teach/RESOURCES-FORMAT.md](skills/productivity/teach/RESOURCES-FORMAT.md)
- [skills/productivity/teach/SKILL.md](skills/productivity/teach/SKILL.md)

</details>



The purpose of this page is to document the `teach` productivity skill (`skills/productivity/teach/SKILL.md`), a stateful teaching workspace that guides a user through learning a new topic across multiple sessions via persistent Markdown files, reference sheets, interactive HTML lessons, and structured learning records `[skills/productivity/teach/SKILL.md:8-20]`, `[docs/productivity/teach.md:3-6]`.

## Overview and Purpose

The `teach` skill turns the local directory where it is invoked into a persistent teaching workspace `[skills/productivity/teach/SKILL.md:10-12]`. Rather than relying on transient conversation history or untrusted parametric model knowledge, `teach` maintains a structured file system of goals, vetted resources, glossaries, reusable lesson components, and sequential learning records `[skills/productivity/teach/SKILL.md:12-20]`, `[docs/productivity/teach.md:3-6]`. It is designed for multi-session learning projects where learning *is* the primary objective (e.g., mastering a programming language, learning a framework, studying physics, or acquiring a physical skill) `[docs/productivity/teach.md:11]`.

Sources: `[skills/productivity/teach/SKILL.md:8-20]`, `[docs/productivity/teach.md:3-11]`

## The Teaching Workspace Model

The workspace relies on specific files and directories to persist state across sessions `[skills/productivity/teach/SKILL.md:12-20]`. Workspace paths resolve relative to the directory where `/teach` was invoked, while format specifications are linked from the skill definition `[skills/productivity/teach/SKILL.md:12]`.

### Workspace File Structure

| File/Directory | Purpose | Format Specification |
| :--- | :--- | :--- |
| `MISSION.md` | Captures the concrete real-world goal and "Why" behind the learning. | `[skills/productivity/teach/MISSION-FORMAT.md:1-23]()` |
| `GLOSSARY.md` | Canonical language and compressed definitions understood by the user. | `[skills/productivity/teach/GLOSSARY-FORMAT.md:1-25]()` |
| `RESOURCES.md` | Curated, high-trust sources for Knowledge and Wisdom (communities). | `[skills/productivity/teach/RESOURCES-FORMAT.md:1-23]()` |
| `./learning-records/` | Sequential records (`0001-slug.md`) of non-obvious insights and prior knowledge. | `[skills/productivity/teach/LEARNING-RECORD-FORMAT.md:1-13]()` |
| `./lessons/` | Directory of self-contained HTML files representing units of teaching (`0001-<dash-case-name>.html`). | `[skills/productivity/teach/SKILL.md:48-50]()` |
| `./reference/` | Compressed learnings (cheat sheets, algorithms) in HTML format. | `[skills/productivity/teach/SKILL.md:15-15]()` |
| `./assets/` | Reusable components (CSS, quiz widgets) shared across lessons. | `[skills/productivity/teach/SKILL.md:19-19]()` |
| `NOTES.md` | Scratchpad for user preferences and agent working notes. | `[skills/productivity/teach/SKILL.md:20-20]()` |

Sources: `[skills/productivity/teach/SKILL.md:12-20]`, `[docs/productivity/teach.md:28-37]`

## Knowledge-Skills-Wisdom Philosophy & Fluency vs Storage Strength

The skill operates on a tripartite philosophy of deep learning:
1. **Knowledge**: Acquired from high-quality, high-trust resources tracked in `RESOURCES.md` `[skills/productivity/teach/SKILL.md:26-30]`. Difficulty is minimized during acquisition to protect working memory `[skills/productivity/teach/SKILL.md:97-98]`.
2. **Skills**: Acquired through interactive lessons devised by the agent `[skills/productivity/teach/SKILL.md:27-27]`. Here, desirable difficulty is deployed intentionally via retrieval practice, spacing, and interleaving `[skills/productivity/teach/SKILL.md:41-45]`.
3. **Wisdom**: Derived from community engagement and real-world practice `[skills/productivity/teach/SKILL.md:28-28]`.

The skill explicitly separates **fluency strength** (in-the-moment retrieval giving an illusory sense of mastery) from **storage strength** (long-term retention through retrieval practice and desirable difficulty) `[skills/productivity/teach/SKILL.md:34-41]`.

Sources: `[skills/productivity/teach/SKILL.md:22-46]`, `[docs/productivity/teach.md:40-46]`

## Natural Language Space to Code Entity Space: Initialization

This diagram bridges user intent regarding mission and resources to the underlying state files initialized by the agent.

Title: "Mapping User Intent to Workspace Initialization Files"
```mermaid
graph TD
    UserGoal["UserIntent: \"I want to learn Rust to build a CLI\""] --> AgentEval["AgentInterviewLogic"]
    UserTrustedSource["UserIntent: \"Read Zatsiorsky and Nuckols\""] --> AgentResourceEval["AgentResourceMining"]

    AgentEval --> MissionFile["MISSION.md"]
    AgentResourceEval --> ResourcesFile["RESOURCES.md"]

    subgraph "NaturalLanguageSpace"
        UserGoal
        UserTrustedSource
    end

    subgraph "CodeEntitySpace"
        MissionFile
        ResourcesFile
    end
```

Sources: `[skills/productivity/teach/SKILL.md:14-16]`, `[skills/productivity/teach/MISSION-FORMAT.md:8-12]`, `[skills/productivity/teach/RESOURCES-FORMAT.md:7-16]`

## Implementation and Data Flow: The Multi-Session Learning Loop

The `teach` skill utilizes the local directory as its persistent state machine across multiple sessions `[skills/productivity/teach/SKILL.md:8-10]`. At the start of each session, the agent reads existing artifacts to calculate the **Zone of Proximal Development (ZPD)** `[skills/productivity/teach/SKILL.md:81-90]`.

Title: "Multi-Session Learning Loop Data Flow"
```mermaid
graph TD
    Start["UserInvokesTeachSession"] --> ReadMission["Read MISSION.md"]
    ReadMission --> ReadRecords["Read ./learning-records/*.md"]
    ReadRecords --> ComputeZPD["CalculateZoneOfProximalDevelopment"]
    ComputeZPD --> CheckResources["Inspect RESOURCES.md"]
    CheckResources --> GenerateLesson["GenerateHTML ./lessons/NNNN-slug.html"]
    GenerateLesson --> InteractiveLoop["Execute Interactive Feedback Loop"]
    InteractiveLoop --> WriteRecord["Write ./learning-records/NNNN-slug.md"]
    WriteRecord --> EndSession["SessionEndsPersistedToDisk"]
```

Sources: `[skills/productivity/teach/SKILL.md:8-18]`, `[skills/productivity/teach/SKILL.md:81-90]`

## Natural Language Space to Code Entity Space: Learning Records & Lessons

This diagram maps user comprehension, prior knowledge disclosures, and lesson generation steps onto concrete file outputs in the workspace.

Title: "Mapping Comprehension and Curriculum Needs to Workspace Files"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        DemonstratedMastery["\"I understand ownership now\""]
        PriorKnowledgeDisclosure["\"I already know C++ pointers\""]
        CurriculumNeed["\"Teach me about lifetimes\""]
    end

    subgraph "CodeEntitySpace"
        LearningRecord["./learning-records/0001-ownership.md"]
        LessonHTML["./lessons/0002-lifetimes.html"]
        GlossaryMD["GLOSSARY.md"]
    end

    DemonstratedMastery -->|"captured as"| LearningRecord
    PriorKnowledgeDisclosure -->|"recorded in"| LearningRecord
    CurriculumNeed -->|"generates"| LessonHTML
    DemonstratedMastery -->|"updates term definitions"| GlossaryMD
```

Sources: `[skills/productivity/teach/SKILL.md:17-18]`, `[skills/productivity/teach/LEARNING-RECORD-FORMAT.md:29-37]`, `[skills/productivity/teach/GLOSSARY-FORMAT.md:29-35]`

## Format Specifications

### MISSION.md
`MISSION.md` establishes the "Why" and concrete real-world goals of the workspace `[skills/productivity/teach/MISSION-FORMAT.md:1-3]`.
* **Rules**: Exactly one mission per workspace; push back on vagueness; revise when reality shifts `[skills/productivity/teach/MISSION-FORMAT.md:27-30]`.
* **Structure**: `## Why`, `## Success looks like`, `## Constraints`, `## Out of scope` `[skills/productivity/teach/MISSION-FORMAT.md:10-22]`.

Sources: `[skills/productivity/teach/MISSION-FORMAT.md:1-31]`

### GLOSSARY.md
`GLOSSARY.md` stores compressed domain terminology `[skills/productivity/teach/GLOSSARY-FORMAT.md:1-3]`.
* **Rules**: Add terms only when the user understands them; be opinionated by listing aliases to avoid; keep definitions tight (1-2 sentences) `[skills/productivity/teach/GLOSSARY-FORMAT.md:29-31]`.

Sources: `[skills/productivity/teach/GLOSSARY-FORMAT.md:1-35]`

### LEARNING-RECORD-FORMAT.md
Learning records capture decision-grade insights and steer future sessions, functioning similarly to architectural decision records (ADRs) `[skills/productivity/teach/LEARNING-RECORD-FORMAT.md:5-6]`.
* **Numbering**: Sequentially named `0001-slug.md`, `0002-slug.md` inside `./learning-records/` `[skills/productivity/teach/LEARNING-RECORD-FORMAT.md:3]`.
* **Supersession**: Outdated understandings are marked `Status: superseded by LR-NNNN` rather than deleted `[skills/productivity/teach/LEARNING-RECORD-FORMAT.md:44-46]`.

Sources: `[skills/productivity/teach/LEARNING-RECORD-FORMAT.md:1-47]`

### RESOURCES.md
`RESOURCES.md` curates high-trust external knowledge and communities `[skills/productivity/teach/RESOURCES-FORMAT.md:1-3]`.
* **Rules**: High-trust only; annotate every entry with what it covers and when to use it; group into `## Knowledge` and `## Wisdom (Communities)` `[skills/productivity/teach/RESOURCES-FORMAT.md:27-29]`.

Sources: `[skills/productivity/teach/RESOURCES-FORMAT.md:1-33]`

---

# Page: To-Questionnaire and Wait-What

# To-Questionnaire and Wait-What

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/productivity/to-questionnaire.md](docs/productivity/to-questionnaire.md)
- [docs/productivity/wait-what.md](docs/productivity/wait-what.md)
- [skills/productivity/to-questionnaire/SKILL.md](skills/productivity/to-questionnaire/SKILL.md)
- [skills/productivity/to-questionnaire/agents/openai.yaml](skills/productivity/to-questionnaire/agents/openai.yaml)
- [skills/productivity/wait-what/SKILL.md](skills/productivity/wait-what/SKILL.md)

</details>



## Purpose and Scope

This page covers two user-invoked productivity skills for handling different communication problems. `to-questionnaire` turns a decision that depends on another person’s knowledge into a structured Markdown questionnaire. `wait-what` repairs a message the user did not understand by asking the agent to re-pitch it in plain English, using project vocabulary where available. Both skills disable model invocation, so the agent does not select them on its own. [docs/productivity/to-questionnaire.md:3-5](), [docs/productivity/wait-what.md:3-4](), [skills/productivity/to-questionnaire/SKILL.md:1-5](), [skills/productivity/wait-what/SKILL.md:1-5]()

Sources: [docs/productivity/to-questionnaire.md:3-5](), [docs/productivity/wait-what.md:3-4](), [skills/productivity/to-questionnaire/SKILL.md:1-5](), [skills/productivity/wait-what/SKILL.md:1-5]()

---

## to-Questionnaire

### Purpose and Mechanism

Use `to-questionnaire` when you cannot settle a decision alone because the missing knowledge belongs to someone else. The skill creates a Markdown questionnaire for one recipient, to complete asynchronously or together in a meeting. [docs/productivity/to-questionnaire.md:3-5]()

Its central rule is **grill the send, not the subject**. The skill does not interview the user about the topic they lack knowledge of. Instead, it asks who will receive the questionnaire and what the user needs back. Those answers establish the recipient’s perspective and the knowledge gap the document must address. [skills/productivity/to-questionnaire/SKILL.md:7-14]()

The interview has two exchanges, followed by drafting:

1. **Who is it going to?** Ask about the recipient’s role, expertise, and relationship to the user. This determines the document’s tone and how much background it must provide. [skills/productivity/to-questionnaire/SKILL.md:12]()
2. **What do you need back?** Collect the specific facts or decisions the user needs from that person. [skills/productivity/to-questionnaire/SKILL.md:14]()
3. **Write the questionnaire.** Draft questions that cover each item from the second exchange, save the file as `to-questionnaire-<slug>.md` in the current directory, and report the path. [skills/productivity/to-questionnaire/SKILL.md:16]()

Sources: [docs/productivity/to-questionnaire.md:3-5](), [skills/productivity/to-questionnaire/SKILL.md:7-16]()

### When to Reach for It

Reach for `to-questionnaire` when planning is blocked on information held by one other person, such as a client, domain expert, business-rule owner, or colleague. A common use is to continue a grilling conversation after some unanswered questions prove to be outside the user’s knowledge: run `/to-questionnaire` in that same conversation, take those questions offline, then bring the answers back. [docs/productivity/to-questionnaire.md:11-20]()

| Where the answers reside | Recommended skill |
| --- | --- |
| In your own head, but not yet sharpened | `grill-me` [docs/productivity/to-questionnaire.md:13-15]() |
| In the codebase | `grill-with-docs` [docs/productivity/to-questionnaire.md:15-16]() |
| In someone else’s head | `to-questionnaire` [docs/productivity/to-questionnaire.md:16-17]() |
| Nowhere yet; the question needs something to react to | `prototype` [docs/productivity/to-questionnaire.md:17-18]() |

`to-questionnaire` is about **whose knowledge is needed**, not about asking questions in batches. `grill-me` already asks questions in rounds; use it to sharpen your own thinking, and use `to-questionnaire` to obtain answers from another person. [docs/productivity/to-questionnaire.md:60-61]()

Sources: [docs/productivity/to-questionnaire.md:11-20](), [docs/productivity/to-questionnaire.md:60-61]()

### Implementation and Data Flow

The skill is explicitly invoked with `/to-questionnaire`; its frontmatter disables model invocation, and its OpenAI interface configuration also sets `allow_implicit_invocation: false`. The skill definition supplies the interview and drafting procedure. [skills/productivity/to-questionnaire/SKILL.md:1-16](), [skills/productivity/to-questionnaire/agents/openai.yaml:1-5]()

**Diagram: Natural-language request mapped to `to-questionnaire` code entities**

```mermaid
flowchart TD
    User["User invokes /to-questionnaire"] --> Skill["skills/productivity/to-questionnaire/SKILL.md"]
    Skill --> Recipient["Step 1: Who is it going to?"]
    Skill --> Needs["Step 2: What do you need back?"]
    Recipient --> Draft["Step 3: Draft questionnaire"]
    Needs --> Draft
    Draft --> File["Current directory: to-questionnaire-<slug>.md"]
    OpenAI["skills/productivity/to-questionnaire/agents/openai.yaml"] --> Policy["allow_implicit_invocation: false"]
    Policy --> Skill
```

Sources: [skills/productivity/to-questionnaire/SKILL.md:1-16](), [skills/productivity/to-questionnaire/agents/openai.yaml:1-5]()

In a follow-up to a grilling session, the skill has no separate ingest phase. Running it in the same conversation lets drafting draw on the existing conversation context; in a fresh session, the user must provide the topic again when explaining what they need back. [docs/productivity/to-questionnaire.md:45-46]()

The skill writes a Markdown file in the current directory. It does not send the questionnaire to Slack, an issue tracker, or email; the user handles delivery. [docs/productivity/to-questionnaire.md:29](), [docs/productivity/to-questionnaire.md:57-58]()

Sources: [docs/productivity/to-questionnaire.md:29](), [docs/productivity/to-questionnaire.md:45-46](), [docs/productivity/to-questionnaire.md:57-58]()

### Document Structure

The output is a **discovery questionnaire** for a recipient who has context the user lacks. Questions are ordered most-important-first, because an asynchronous response may provide only one pass. When there are more than a handful of questions, group them under themed headings. [skills/productivity/to-questionnaire/SKILL.md:18-20]()

| Part | Purpose and requirements |
| --- | --- |
| Purpose and addressing | State the decision the questionnaire supports, identify sender and recipient, and explain how answers will be used. [skills/productivity/to-questionnaire/SKILL.md:24-28]() |
| Context | Give a short paragraph that orients someone who does not know the user’s background. [skills/productivity/to-questionnaire/SKILL.md:30-32]() |
| How to answer | Include a deadline and rough effort; invite partial answers and explicit uncertainty such as “I don’t know.” [skills/productivity/to-questionnaire/SKILL.md:34-36]() |
| Questions | Group by theme when needed; ask one idea per question, include an answer stub, and add a one-line _why this matters_ note only if the question could be misread or invite a throwaway answer. [skills/productivity/to-questionnaire/SKILL.md:38-48]() |
| Catch-all | Ask whether there is anything else the recipient thinks the user should know. [skills/productivity/to-questionnaire/SKILL.md:50-52]() |

The document is a flat list of grouped questions, not a branching form. One run creates a questionnaire for one recipient; it does not split questions among multiple people. If different people hold different answers, run the skill separately for each person. [docs/productivity/to-questionnaire.md:41-42](), [docs/productivity/to-questionnaire.md:48-52]()

Sources: [skills/productivity/to-questionnaire/SKILL.md:18-52](), [docs/productivity/to-questionnaire.md:41-42](), [docs/productivity/to-questionnaire.md:48-52]()

---

## wait-What

### Purpose and Mechanism

Invoke `/wait-what` when a message did not land—for example, because it contains unfamiliar jargon, several acronyms, or a decision whose premise was not explained. The skill asks the agent to re-pitch “that,” add context, use ASD-STE100 Simplified Technical English, and use the project’s ubiquitous language from `GLOSSARY.md`. [docs/productivity/wait-what.md:7-11](), [skills/productivity/wait-what/SKILL.md:7]()

The skill definition is intentionally short: its documentation describes it as three lines long, with one precise leading word and no additional concision rules. The design rationale is that a long instruction about verbosity can itself encourage verbose output. [docs/productivity/wait-what.md:5-6]()

Sources: [docs/productivity/wait-what.md:5-11](), [skills/productivity/wait-what/SKILL.md:1-7]()

### The Name is the Mechanism

`wait-what` names the listener’s state rather than prescribing a shorter output. Its leading word, **wait**, signals that the user stopped understanding; the requested response should back up and explain, not merely remove words. The skill says “re-pitch that,” leaving the agent to decide how far back it needs to go rather than limiting the repair to the last message. [docs/productivity/wait-what.md:13-19]()

| Command type | Target | Intended behavior |
| --- | --- | --- |
| Output-focused, such as `/tldr` or `/no-fluff` | The agent’s output | Can produce shorter but less clear fragments. [docs/productivity/wait-what.md:15-17]() |
| Listener-focused, such as `/wait-what` | The user’s comprehension state | Requests the missing context as well as clearer, simpler wording. [docs/productivity/wait-what.md:15-17]() |

Sources: [docs/productivity/wait-what.md:13-19]()

### Context Integration and Data Flow

`wait-what` is explicitly user-invoked: `disable-model-invocation: true` prevents the agent from reaching for it on its own. This is intentional because only the user knows when they have stopped following the conversation. [skills/productivity/wait-what/SKILL.md:1-4](), [docs/productivity/wait-what.md:7-11]()

The skill’s instruction uses project vocabulary from `GLOSSARY.md`; if the repository has more than one glossary, it says to follow `GLOSSARY-MAP.md` to the glossary for the relevant context. The accompanying documentation says the body reuses leading words from global `CLAUDE.md` and the project glossary. If neither a `GLOSSARY.md` nor a relevant `GLOSSARY-MAP.md` is available, the skill still works, but without the domain-vocabulary component. [skills/productivity/wait-what/SKILL.md:7](), [docs/productivity/wait-what.md:21-25]()

**Diagram: Natural-language request mapped to `wait-what` code entities and vocabulary**

```mermaid
flowchart TD
    User["User invokes /wait-what"] --> Skill["skills/productivity/wait-what/SKILL.md"]
    Skill --> Repitch["Re-pitch that message"]
    Claude["CLAUDE.md leading words"] --> Repitch
    Map["GLOSSARY-MAP.md when multiple glossaries exist"] --> Glossary["Context-appropriate GLOSSARY.md"]
    Glossary --> Repitch
    Repitch --> Register["ASD-STE100 Simplified Technical English"]
    Register --> Output["Clearer message with missing context"]
```

Sources: [skills/productivity/wait-what/SKILL.md:1-7](), [docs/productivity/wait-what.md:13-25]()

The repair can be used at any point in a conversation, including inside another skill. It addresses a message after the fact; the documentation identifies `grill-with-docs` as the upfront alternative for building shared language and recording it in `GLOSSARY.md`. [docs/productivity/wait-what.md:34-36]()

Sources: [docs/productivity/wait-what.md:34-36]()

---

## Comparative Summary

| Dimension | `to-questionnaire` | `wait-what` |
| --- | --- | --- |
| **Problem addressed** | A decision depends on knowledge another person holds. [docs/productivity/to-questionnaire.md:3-5]() | The user did not understand an agent message. [docs/productivity/wait-what.md:3-11]() |
| **Invocation** | User invokes `/to-questionnaire`; implicit invocation is disabled. [skills/productivity/to-questionnaire/SKILL.md:1-5](), [skills/productivity/to-questionnaire/agents/openai.yaml:4-5]() | User invokes `/wait-what`; implicit invocation is disabled. [skills/productivity/wait-what/SKILL.md:1-4](), [docs/productivity/wait-what.md:7-9]() |
| **Audience** | One recipient who holds missing knowledge. [docs/productivity/to-questionnaire.md:3-5]() | The user in the current conversation. [docs/productivity/wait-what.md:7-11]() |
| **Output** | `to-questionnaire-<slug>.md` in the current directory. [skills/productivity/to-questionnaire/SKILL.md:16]() | A conversational re-pitch. [docs/productivity/wait-what.md:3](), [skills/productivity/wait-what/SKILL.md:7]() |
| **Best used when** | The next step is to ask another person for facts or decisions. [docs/productivity/to-questionnaire.md:11-20]() | The user notices they have stopped understanding an explanation. [docs/productivity/wait-what.md:7-11]() |

Sources: [docs/productivity/to-questionnaire.md:3-20](), [skills/productivity/to-questionnaire/SKILL.md:1-16](), [docs/productivity/wait-what.md:3-11](), [skills/productivity/wait-what/SKILL.md:1-7](), [skills/productivity/to-questionnaire/agents/openai.yaml:4-5]()

---

# Page: Experimental, Misc and Deprecated Skills

# Experimental, Procedures, and Deprecated Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [skills/deprecated/README.md](skills/deprecated/README.md)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)
- [skills/misc/README.md](skills/misc/README.md)

</details>



This page provides an overview of non-promoted skills located in `skills/in-progress/`, `skills/misc/`, and `skills/deprecated/` [skills/in-progress/README.md:1-3](), [skills/misc/README.md:1-3](), [skills/deprecated/README.md:1-3](). It explains the graduation lifecycle of skills moving from experimental betas to stable core categories, one-off utility buckets, and the retirement policy for deprecated capabilities.

## Skill Lifecycle and Graduation

Skills in this repository follow a structured progression based on stability and maturity:
1. **In-Progress**: Experimental betas located in `skills/in-progress/` [skills/in-progress/README.md:1-3](). These are public for feedback, excluded from `.claude-plugin/plugin.json` and top-level documentation, and require individual installation [skills/in-progress/README.md:3-9]().
2. **Stable (Promoted)**: Core engineering and productivity skills included in the plugin manifest [.claude-plugin/plugin.json:21-49]().
3. **Misc**: One-off utilities and guardrails kept around but not promoted in the default plugin distribution [skills/misc/README.md:1-3]().
4. **Deprecated**: Retired skills. The `skills/deprecated/` bucket is kept clean via a delete-rather-than-archive policy [skills/deprecated/README.md:1-3]().

**Skill Graduation Flow**
```mermaid
graph TD
    subgraph "InProgressSpace"
        A["skills/in-progress/README.md"] --> B["IndividualInstallation"]
    end
    subgraph "CoreSpace"
        B --> C[".claude-plugin/plugin.json"]
    end
    subgraph "RetirementSpace"
        C --> D["skills/deprecated/README.md"]
        D --> E["DeleteRatherThanArchive"]
    end
```
Sources:
- [skills/in-progress/README.md:1-9]()
- [.claude-plugin/plugin.json:21-49]()
- [skills/misc/README.md:1-3]()
- [skills/deprecated/README.md:1-3]()

## In-Progress Skills

Experimental skills in `skills/in-progress/` are public betas that can change or disappear without warning [skills/in-progress/README.md:1-3](). They must be installed individually using `npx skills@latest add mattpocock/skills --skill=<name>` [skills/in-progress/README.md:5-9]().

### 8.1 In-Progress Writing Skills

The writing betas (`writing-fragments`, `writing-beats`, and `writing-shape`) provide a structured pipeline for article creation, from mining raw nuggets in grilling sessions to choose-your-own-adventure beat assembly and paragraph-by-paragraph refinement [skills/in-progress/README.md:12-14]().

For details, see [In-Progress Writing Skills](#8.1).

### 8.2 In-Progress Workflow Skills

Workflow betas like `loop-me` and `claude-handoff` manage stateful workflow execution, checkpoints, and background session handoffs using `claude --bg` [skills/in-progress/README.md:11-15]().

For details, see [In-Progress Workflow Skills](#8.2).

### 8.3 Setup-TS-Deep-Modules

The `setup-ts-deep-modules` skill configures `dependency-cruiser` in TypeScript codebases to enforce deep module boundaries where internal implementation is hidden behind strict entry points [skills/in-progress/README.md:16-16]().

For details, see [Setup-TS-Deep-Modules](#8.3).

### 8.4 Software Factory Vocabulary

The in-progress `software-factory` skill provides a shared vocabulary for designing autonomous agent systems (tasks, triggers, runs, runners) and the service slots it integrates with [skills/in-progress/README.md:17-17]().

For details, see [Software Factory Vocabulary](#8.4).

**In-Progress Skills Architecture**
```mermaid
graph TD
    subgraph "InProgressEntitySpace"
        W1["skills/in-progress/writing-fragments/SKILL.md"]
        W2["skills/in-progress/writing-beats/SKILL.md"]
        W3["skills/in-progress/writing-shape/SKILL.md"]
        L["skills/in-progress/loop-me/SKILL.md"]
        H["skills/in-progress/claude-handoff/SKILL.md"]
        D["skills/in-progress/setup-ts-deep-modules/SKILL.md"]
        S["skills/in-progress/software-factory/SKILL.md"]
    end
    subgraph "Capabilities"
        C1["RawNuggetMining"]
        C2["BeatAssembly"]
        C3["ParagraphRefinement"]
        C4["StatefulWorkflows"]
        C5["BackgroundHandoff"]
        C6["DependencyCruiserEnforcement"]
        C7["SoftwareFactoryVocabulary"]
    end
    W1 --> C1
    W2 --> C2
    W3 --> C3
    L --> C4
    H --> C5
    D --> C6
    S --> C7
```
Sources:
- [skills/in-progress/README.md:11-17]()

## Misc and Deprecated Buckets

### 8.5 Misc and Deprecated Buckets

The `skills/misc/` bucket contains auxiliary utilities such as `git-guardrails-claude-code`, `migrate-to-shoehorn`, `scaffold-exercises`, and `setup-pre-commit` [skills/misc/README.md:5-8](). The `skills/deprecated/` bucket enforces a clean codebase by deleting retired skills rather than archiving them [skills/deprecated/README.md:1-3]().

For details, see [Misc and Deprecated Buckets](#8.5).

**Misc Utilities and Deprecation Workflow**
```mermaid
graph TD
    subgraph "MiscEntitySpace"
        G["skills/misc/git-guardrails-claude-code/SKILL.md"]
        M["skills/misc/migrate-to-shoehorn/SKILL.md"]
        E["skills/misc/scaffold-exercises/SKILL.md"]
        P["skills/misc/setup-pre-commit/SKILL.md"]
    end
    subgraph "Functions"
        F1["BlockDangerousGitCommands"]
        F2["MigrateTypeAssertions"]
        F3["GenerateExerciseStructures"]
        F4["ConfigurePreCommitHooks"]
    end
    subgraph "DeprecationPolicy"
        R["skills/deprecated/README.md"]
        Del["DeleteRatherThanArchive"]
    end
    G --> F1
    M --> F2
    E --> F3
    P --> F4
    R --> Del
```
Sources:
- [skills/misc/README.md:5-8]()
- [skills/deprecated/README.md:1-3]()

---

# Page: In-Progress Writing Skills

# In-Progress Writing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/in-progress/writing-beats/SKILL.md](skills/in-progress/writing-beats/SKILL.md)
- [skills/in-progress/writing-fragments/SKILL.md](skills/in-progress/writing-fragments/SKILL.md)
- [skills/in-progress/writing-shape/SKILL.md](skills/in-progress/writing-shape/SKILL.md)

</details>



This page covers the three experimental writing skills in `skills/in-progress/`: `writing-fragments`, `writing-beats`, and `writing-shape`. Together, they support exploring raw writing material and then shaping it into an article. `writing-fragments` explores without imposing structure; `writing-beats` and `writing-shape` treat exploration as complete and help assemble or refine the material. [skills/in-progress/writing-fragments/SKILL.md:7-18](), [skills/in-progress/writing-beats/SKILL.md:7-19](), [skills/in-progress/writing-shape/SKILL.md:7-15]()

Sources: [skills/in-progress/writing-fragments/SKILL.md:7-18](), [skills/in-progress/writing-beats/SKILL.md:7-19](), [skills/in-progress/writing-shape/SKILL.md:7-15]()

---

## The Writing Pipeline

The skills divide writing work into an exploratory stage and two alternative approaches to assembling an article. `writing-fragments` runs a grilling session and appends unstructured fragments to a single Markdown file. `writing-beats` uses that raw material to build a reader journey one beat at a time. `writing-shape` uses a raw-material file as a read-only input while developing a separate article paragraph by paragraph. [skills/in-progress/writing-fragments/SKILL.md:7-18](), [skills/in-progress/writing-beats/SKILL.md:7-19](), [skills/in-progress/writing-shape/SKILL.md:7-15]()

| Skill | Stage | Core responsibility | Input or output |
| :--- | :--- | :--- | :--- |
| `writing-fragments` | Explore | Interview the user to collect raw fragments without imposing an outline or article structure. | Appends fragments to one Markdown file, separated by horizontal rules. |
| `writing-beats` | Exploit | Assemble raw material into a choose-your-own-adventure sequence of reader-facing beats. | Reads a raw-material file and writes the selected beats to an article file. |
| `writing-shape` | Exploit | Refine an article’s argument and form one paragraph or block at a time. | Reads a raw-material file and writes a separate article file. |

[skills/in-progress/writing-fragments/SKILL.md:7-18](), [skills/in-progress/writing-fragments/SKILL.md:42-69](), [skills/in-progress/writing-beats/SKILL.md:7-19](), [skills/in-progress/writing-shape/SKILL.md:7-26]()

Sources: [skills/in-progress/writing-fragments/SKILL.md:7-18](), [skills/in-progress/writing-fragments/SKILL.md:42-69](), [skills/in-progress/writing-beats/SKILL.md:7-19](), [skills/in-progress/writing-shape/SKILL.md:7-26]()

---

## Writing Fragments (`writing-fragments`)

`writing-fragments` is an exploratory grilling skill. Its goal is to widen the space of possible writing material, not commit to an outline or article structure. It interviews the user about what they want to write, and captures fragments from both sides of the conversation, including the user’s initial prompt. [skills/in-progress/writing-fragments/SKILL.md:7-15]()

On the first write, the file begins with a single H1 working title and nothing else: no metadata, table of contents, or date. If the user has not provided a destination path, the skill asks once and remembers the answer for the session. [skills/in-progress/writing-fragments/SKILL.md:11-18]()

### Data Model & Fragment Specifications

A fragment is a piece of text that might survive into the final article. It must be readable to the author, but it does not need to define its terms or make a self-contained argument for a reader encountering it cold. [skills/in-progress/writing-fragments/SKILL.md:23-25]()

Fragments are deliberately heterogeneous: they can be a sentence, a claim with a justification, a vignette, a code snippet, a half-thought, a quote, a cluster of observations, or a complaint. A leading word—a compact metaphor or coined term that names a recurring idea—is singled out as especially valuable because it can shape the later structure, transitions, and title. [skills/in-progress/writing-fragments/SKILL.md:27-40]()

The data model is a single Markdown file with a working-title H1 followed by fragments in the order they were added. Fragments are delimited by `\n---\n`; the body has no headings or tags, and fragments need not be ordered by topic. The body can use whatever form suits the fragment, including multiple paragraphs, lists, code, or quotations. [skills/in-progress/writing-fragments/SKILL.md:42-69]()

### Read-Before-Write Synchronization Logic

The skill treats user edits between turns as authoritative. Its write protocol is:

1. **Choose the destination.** If the user did not give a path, ask once and remember it for the session. [skills/in-progress/writing-fragments/SKILL.md:11-13]()
2. **Re-read before writing.** Read the file from disk before every write so edits, reordering, or deletions made between turns are preserved. [skills/in-progress/writing-fragments/SKILL.md:73-75]()
3. **Append by default.** Add new fragments without replacing existing content. Edit a specific fragment in place only if the user asks for that kind of change. [skills/in-progress/writing-fragments/SKILL.md:71-78]()
4. **Keep the interaction lightweight.** Append silently rather than asking permission for each fragment; mention additions in passing. [skills/in-progress/writing-fragments/SKILL.md:71-73]()

**Diagram: `writing-fragments` conversation and file synchronization**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User prompt and conversation"]
        UserEdits["User edits between turns"]
    end

    subgraph "CodeEntitySpace"
        FragmentsSkill["skills/in-progress/writing-fragments/SKILL.md"]
        ReadDisk["Re-read file from disk"]
        AppendFragment["Append fragment"]
        FragmentFile["Single Markdown fragment file"]
    end

    UserPrompt --> FragmentsSkill
    FragmentsSkill --> ReadDisk
    UserEdits --> FragmentFile
    FragmentFile --> ReadDisk
    ReadDisk --> AppendFragment
    AppendFragment --> FragmentFile
```

Sources: [skills/in-progress/writing-fragments/SKILL.md:7-18](), [skills/in-progress/writing-fragments/SKILL.md:23-40](), [skills/in-progress/writing-fragments/SKILL.md:42-78]()

Sources: [skills/in-progress/writing-fragments/SKILL.md:7-18](), [skills/in-progress/writing-fragments/SKILL.md:23-40](), [skills/in-progress/writing-fragments/SKILL.md:42-78]()

---

## Writing Beats (`writing-beats`)

`writing-beats` takes a Markdown file of raw material and treats exploration as complete: the material is a fixed pile from which to build a path through the article. If the user has not specified where to save the article, the skill asks once and remembers the path. Like the other two writing skills, it has `disable-model-invocation: true` in its frontmatter. [skills/in-progress/writing-beats/SKILL.md:1-13]()

The skill first settles what the audience already knows, then offers two or three candidate starting beats drawn from the raw material. The user chooses a starting beat; the skill writes only that beat, re-reads the article file from disk, and offers reachable candidates for the next beat. It repeats this one-beat-at-a-time cycle until the journey reaches a natural end. [skills/in-progress/writing-beats/SKILL.md:13-19]()

### Grounding Mechanics

A concept must be grounded before a beat can rely on it. Grounding concerns the concept itself, not just whether the reader has encountered a particular term. When a concept has a name, grounding it means introducing the idea and the term together. [skills/in-progress/writing-beats/SKILL.md:25-27]()

A concept can be grounded as a prerequisite established before the first beat, or introduced by a beat and made available to all later beats. Each beat requires concepts already in the grounded set and can add new concepts to it. [skills/in-progress/writing-beats/SKILL.md:29-35]()

Candidate beats must be reachable from the current grounded set. When presenting candidates, the skill identifies what each beat grounds so the user can see which later paths it opens. If a desired beat depends on a concept not yet grounded, the skill can add a grounding beat or reconsider whether the concept should be a prerequisite. [skills/in-progress/writing-beats/SKILL.md:36-38]()

**Diagram: `writing-beats` narrative choices and article-file synchronization**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawPile["Raw-material Markdown file"]
        Prerequisites["Audience prerequisites"]
        UserChoice["User selects a candidate beat"]
        Article["Article Markdown file"]
    end

    subgraph "CodeEntitySpace"
        BeatsSkill["skills/in-progress/writing-beats/SKILL.md"]
        Grounding["Grounding rules and grounded set"]
        Candidates["Reachable candidate beats"]
        WriteBeat["Write one selected beat"]
        ReRead["Re-read article file from disk"]
    end

    RawPile --> BeatsSkill
    Prerequisites --> Grounding
    BeatsSkill --> Candidates
    Grounding --> Candidates
    Candidates --> UserChoice
    UserChoice --> WriteBeat
    WriteBeat --> Article
    Article --> ReRead
    ReRead --> BeatsSkill
```

Sources: [skills/in-progress/writing-beats/SKILL.md:1-21](), [skills/in-progress/writing-beats/SKILL.md:25-39](), [skills/in-progress/writing-beats/SKILL.md:60-65]()

Sources: [skills/in-progress/writing-beats/SKILL.md:1-21](), [skills/in-progress/writing-beats/SKILL.md:25-39](), [skills/in-progress/writing-beats/SKILL.md:60-65]()

A beat is one move in the reader’s journey: for example, setting a scene, making a point, asking a question, or changing the angle. Its length depends on what the move needs, from a sentence to multiple paragraphs for a self-contained vignette or argument. If a beat needs several paragraphs and multiple subheadings, the skill’s guidance is to split it into separate beats. [skills/in-progress/writing-beats/SKILL.md:40-50]()

The raw-material file is a quarry: the skill may paraphrase, split, recombine, or quote its contents. The journey is complete when the article reaches a natural end, not when every fragment has been used. [skills/in-progress/writing-beats/SKILL.md:52-58]()

Sources: [skills/in-progress/writing-beats/SKILL.md:40-58]()

---

## Writing Shape (`writing-shape`)

`writing-shape` treats its input as a raw-material pile, which may be tidy fragments, prose, or a transcript. It reads that input end-to-end before proceeding and treats it as read-only: the skill produces a separate article document rather than editing the source material. If no article destination is specified, it asks once and remembers the path. [skills/in-progress/writing-shape/SKILL.md:7-15]()

### Format Arguments and Loop Mechanics

The shaping loop begins by agreeing with the user on the concepts the reader knows before the opening. It then proposes two or three candidate openings with different angles and asks the user to pick or combine them. The chosen opening sets what the rest of the article needs to do. [skills/in-progress/writing-shape/SKILL.md:19-24]()

After the opening, the skill asks what the reader needs to hear next. Each new block may rely only on concepts already grounded; as a block introduces concepts, the grounded set expands. The user and skill work through the form of each block, and append each agreed block immediately rather than batching the draft. The user decides when the article is done. [skills/in-progress/writing-shape/SKILL.md:24-26]()

Grounding can come from reader prerequisites or from a previous block. If a needed concept is not grounded, the skill must ground it before relying on it. The skill also balances prerequisites against definitions in the article: requiring too much knowledge can exclude readers, while introducing too much early can weigh down the opening. [skills/in-progress/writing-shape/SKILL.md:28-39]()

This is described as an inverted grilling session: rather than asking what the author is noticing, the skill challenges what the article argues and the order in which the reader needs to hear it. It prompts the user to justify a paragraph’s purpose, cut material that does not earn its place, and repair drift from the opening’s promise. [skills/in-progress/writing-shape/SKILL.md:41-51]()

Format choices are discussed explicitly. The guidance weighs prose against lists, inline material against callouts, repeated structures against tables, quotes against paraphrases, and code blocks against inline code. For example, prose suits argument while lists suit parallel items; a table suits repeated structures with the same fields when they occur three or more times. [skills/in-progress/writing-shape/SKILL.md:59-68]()

The raw-material pile is a quarry, not a script: fragments can be split, merged, paraphrased, and fitted into the article’s voice. If the article needs material that the pile lacks, the skill names the gap and asks the user to supply an example or cut the section. [skills/in-progress/writing-shape/SKILL.md:53-57]()

Before every write, `writing-shape` re-reads the article file from disk to preserve user edits. If the user requests a paragraph rewrite, it edits that paragraph in place and leaves the rest alone. Publishing, platform-specific formatting, and editing the raw-material file are out of scope. [skills/in-progress/writing-shape/SKILL.md:69-77]()

Sources: [skills/in-progress/writing-shape/SKILL.md:7-15](), [skills/in-progress/writing-shape/SKILL.md:19-39](), [skills/in-progress/writing-shape/SKILL.md:41-77]()

---

# Page: In-Progress Workflow Skills

# In-Progress Workflow Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/chief-of-staff-shared-wiki-procedures.md](.changeset/chief-of-staff-shared-wiki-procedures.md)
- [skills/engineering/to-spec/SKILL.md](skills/engineering/to-spec/SKILL.md)
- [skills/in-progress/chief-of-staff/SKILL.md](skills/in-progress/chief-of-staff/SKILL.md)
- [skills/in-progress/claude-handoff/SKILL.md](skills/in-progress/claude-handoff/SKILL.md)
- [skills/in-progress/loop-me/SKILL.md](skills/in-progress/loop-me/SKILL.md)
- [skills/productivity/grilling/agents/openai.yaml](skills/productivity/grilling/agents/openai.yaml)

</details>



This page documents the experimental and in-progress workflow skills housed in the `in-progress/` bucket of the codebase (`skills/in-progress/`). These skills handle stateful workflow specification (`loop-me`), background agent seeding (`claude-handoff`), and long-running strategic session coordination (`chief-of-staff`), alongside a technical review of how `implement-spec` and `retro` graduated out of this bucket into the main engineering suite.

Sources: [skills/in-progress/loop-me/SKILL.md:1-32](), [skills/in-progress/claude-handoff/SKILL.md:1-18](), [skills/in-progress/chief-of-staff/SKILL.md:1-75]()

## Loop-Me: Stateful Workflow Specification

The `loop-me` skill runs a stateful grilling session aimed exclusively at producing implementable workflow specifications (`workflows/*.md`) and vocabulary notes (`NOTES.md`) [skills/in-progress/loop-me/SKILL.md:8-32](). 

### The Loop Lens and Core Vocabulary
The skill operates via the **loop lens**, conceptualizing a user's life and work as nested recurring patterns (loops) that are candidates for automation and delegation [skills/in-progress/loop-me/SKILL.md:10-14](). A workflow is the explicit specification of one such loop [skills/in-progress/loop-me/SKILL.md:14](). 

Key mechanics defined in `skills/in-progress/loop-me/SKILL.md`:
* **Trigger**: The event (e.g., incoming email, new issue) or schedule (e.g., daily timer) that initiates execution [skills/in-progress/loop-me/SKILL.md:20]().
* **Checkpoint**: A human-in-the-loop validation or decision barrier [skills/in-progress/loop-me/SKILL.md:21]().
* **Push Right**: The design principle of deferring checkpoints as far right in the execution flow as possible, executing maximal autonomous work before asking the user for intervention [skills/in-progress/loop-me/SKILL.md:22]().
* **Brief**: A decision-ready summary presented at a checkpoint containing asset links rather than raw output, optimizing for review speed [skills/in-progress/loop-me/SKILL.md:23]().

### Workflow Specification Pipeline

Title: "Loop-Me Specification Pipeline"

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        User["User"]
        LoopLens["Loop Lens Concept"]
        PushRight["Push-Right Principle"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Skill["skills/in-progress/loop-me/SKILL.md"]
        Notes["NOTES.md"]
        Workflows["workflows/*.md"]
    end

    User -->|"Invokes /loop-me"| Skill
    Skill -->|"Reads/Updates"| Notes
    Skill -->|"Relentless Grilling Rounds"| User
    User -->|"Answers Questions"| Skill
    Skill -->|"Generates Workflow Spec"| Workflows
    
    LoopLens -.-> Skill
    PushRight -.-> Workflows
```

Sources: [skills/in-progress/loop-me/SKILL.md:1-32]()

## Claude-Handoff: Seeding Background Agents

The `claude-handoff` skill captures the current conversational context, serializes it to an OS temporary summary file, and programmatically spawns a detached background agent via the Claude CLI [skills/in-progress/claude-handoff/SKILL.md:2-8]().

### Execution Mechanism and Safety Constraints
Invoking `claude-handoff` executes the underlying CLI command pattern `claude --bg --name "<descriptive name>" -- "$(cat <summary file>)"` [skills/in-progress/claude-handoff/SKILL.md:8](). Passing the summary via file input prevents shell expansion of backticks or environment variables [skills/in-progress/claude-handoff/SKILL.md:8]().

Mandatory rules enforced in `skills/in-progress/claude-handoff/SKILL.md`:
* **Naming (`-n`/`--name`)**: A descriptive identifier must be passed to populate the job list and session picker (`claude agents`) [skills/in-progress/claude-handoff/SKILL.md:8-10]().
* **Suggested Skills**: The handoff summary must explicitly list target skills for the next agent via the Skill tool [skills/in-progress/claude-handoff/SKILL.md:12]().
* **Reference by Path**: Content already captured in specs, plans, ADRs, or commits must be referenced by path or URL, never duplicated [skills/in-progress/claude-handoff/SKILL.md:14]().
* **Redaction**: Sensitive details (API keys, passwords, PII) must be stripped prior to serialization since the summary serves as the raw prompt [skills/in-progress/claude-handoff/SKILL.md:16]().

### Claude-Handoff Execution Flow

Title: "Claude-Handoff Execution Flow"

```mermaid
sequenceDiagram
    participant User as "User"
    participant Skill as "skills/in-progress/claude-handoff/SKILL.md"
    participant TempFile as "OS Temp File"
    participant CLI as "Claude CLI (claude --bg)"
    participant Agent as "Background Agent"

    User->>Skill: "Invoke /claude-handoff"
    Skill->>TempFile: "Write Redacted Summary & Suggested Skills"
    Skill->>CLI: "Spawn: claude --bg --name 'desc' -- cat tempfile"
    CLI-->>Agent: "Initialize Session with Prompt"
    CLI-->>Skill: "Return PID / Exit Immediately"
    Skill-->>User: "Handoff Complete (Manage via claude agents)"
```

Sources: [skills/in-progress/claude-handoff/SKILL.md:1-18]()

## Chief-of-Staff: Long-Running Goal Coordination

The `chief-of-staff` skill coordinates subagents and schedules to pursue extended strategic goals within a single session [skills/in-progress/chief-of-staff/SKILL.md:2-7](). 

### Dual-Track Operation and Environment Shaping
The skill explicitly sets `disable-model-invocation: true` [skills/in-progress/chief-of-staff/SKILL.md:4](). The agent operates on two simultaneous tracks [skills/in-progress/chief-of-staff/SKILL.md:9-12]():
1. **Tactical**: Completing immediate tasks efficiently.
2. **Strategic**: Modifying the operational environment to optimize outcomes for all subsequent tasks.

Strategic principles enforced by `skills/in-progress/chief-of-staff/SKILL.md`:
* **Pit of Success**: Constructing constrained APIs, strict linters, and `CODING_STANDARDS.md` files [skills/in-progress/chief-of-staff/SKILL.md:58-63]().
* **Data Source Access**: Ensuring running dev server logs, test databases, and browser preview tools are available [skills/in-progress/chief-of-staff/SKILL.md:64-69]().
* **No Workarounds**: Proactively eliminating one-off hacks and enforcing conventions before building new features [skills/in-progress/chief-of-staff/SKILL.md:70-75]().
* **Sparse Communication via Context Pointers**: Subagents communicate using research notes, previous commits, and pointer references to protect context windows while maintaining active dialogue with the user [skills/in-progress/chief-of-staff/SKILL.md:20-25]().

### Shared LLM Wiki Procedures
`chief-of-staff` maintains persistent tribal knowledge across compaction boundaries by utilizing an interlinked markdown wiki [skills/in-progress/chief-of-staff/SKILL.md:26-33](). Before starting its own wiki structure, it looks for an existing shared wiki [skills/in-progress/chief-of-staff/SKILL.md:28]().

Core wiki operations:
* **Ingest**: Updates every touched page and `index.md` upon learning durable facts [skills/in-progress/chief-of-staff/SKILL.md:36]().
* **Query**: Reads `index.md` and referenced pages prior to making decisions [skills/in-progress/chief-of-staff/SKILL.md:37]().
* **Lint**: Periodically inspects for contradictions, orphan pages, and outdated claims [skills/in-progress/chief-of-staff/SKILL.md:38]().
* **Historical Accuracy**: Never claims to describe the present state without temporal or commit qualification (e.g., citing specific commits like `mattpocock/skills@abc1234`) [skills/in-progress/chief-of-staff/SKILL.md:40-48]().

### Subagent Delegation and Integrated Procedures
Work is distributed to background subagents with fresh context windows [skills/in-progress/chief-of-staff/SKILL.md:20-23](). Procedures from adjacent skills are invoked via relative paths [skills/in-progress/chief-of-staff/SKILL.md:49-55]():
* **Retro (`../retro/SKILL.md`)**: Executed on approximately one in five subagent sessions (prioritizing failed runs), with the chief-of-staff acting on findings directly [skills/in-progress/chief-of-staff/SKILL.md:53]().
* **Large Chunks of Work**: Coordinated through `../to-spec/SKILL.md`, `../to-tickets/SKILL.md`, and `../implement-spec/SKILL.md` [skills/in-progress/chief-of-staff/SKILL.md:54]().

Sources: [skills/in-progress/chief-of-staff/SKILL.md:1-75](), [.changeset/chief-of-staff-shared-wiki-procedures.md:1-5]()

## Graduation of Implement-Spec and Retro

Certain workflow skills originate in the `in-progress/` bucket before graduating to permanent core engineering status once their patterns stabilize. 

### Implement-Spec Graduation
The `implement-spec` skill graduated into `skills/engineering/implement-spec/` to handle task-graph execution, parallel implementer subagents in separate worktrees, and integration branch management.

### Retro Graduation
The `retro` skill graduated into `skills/engineering/retro/` to handle post-session analysis, categorizing improvements across navigation, automated checks, mechanical standards enforcement versus judgement calls, and tool economy.

Sources: [skills/in-progress/chief-of-staff/SKILL.md:1-55](), [.changeset/chief-of-staff-shared-wiki-procedures.md:1-5]()

---

# Page: Setup-TS-Deep-Modules

# Setup-TS-Deep-Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/in-progress/setup-ts-deep-modules/SKILL.md](skills/in-progress/setup-ts-deep-modules/SKILL.md)
- [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs](skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs)

</details>



This wiki page documents the `setup-ts-deep-modules` skill (`skills/in-progress/setup-ts-deep-modules/SKILL.md`), which configures `dependency-cruiser` in TypeScript repositories to enforce strict "deep module" boundaries. The skill ensures that packages expose behavior exclusively through explicit root entry points while keeping internal implementation details encapsulated in subfolders.

## Purpose and Scope

The `setup-ts-deep-modules` skill automates the installation and configuration of `dependency-cruiser` to enforce modular boundaries in TypeScript codebases [skills/in-progress/setup-ts-deep-modules/SKILL.md:9-10](). It is designated as a user-invoked skill with model invocation explicitly disabled (`disable-model-invocation: true`) [skills/in-progress/setup-ts-deep-modules/SKILL.md:4-4](). 

When executed, it inspects the environment, installs the dependency cruiser tool, writes configuration rules based on `PACKAGES_ROOT` and `PACKAGE_INTERNALS`, wires the check into package scripts, scaffolds an example deep module, validates that rules fail on violations, and documents conventions in `README.md` and `CLAUDE.md`/`AGENTS.md`.

Sources:
- [skills/in-progress/setup-ts-deep-modules/SKILL.md:1-5]()
- [skills/in-progress/setup-ts-deep-modules/SKILL.md:9-10]()

---

## Deep Module Shape and Principles

A deep module hides a large amount of behavior behind a small, well-defined public surface [skills/in-progress/setup-ts-deep-modules/SKILL.md:9-10](). In this architecture, a package's public surface consists entirely of its **root files** (entry points), whereas anything located inside subfolders is private implementation [skills/in-progress/setup-ts-deep-modules/SKILL.md:24-25]().

```
src/packages/
  <name>/
    index.ts        ← an entry point (public). Import this from outside.
    client.ts       ← another entry point. Packages may expose SEVERAL.
    lib/            ← implementation: hidden from outside, free to import each other.
    tests/          ← co-located tests + fixtures (a subfolder, so private).
```
[skills/in-progress/setup-ts-deep-modules/SKILL.md:16-22]()

By convention, implementation lives in `lib/` and tests live in `tests/`, but the rule itself is structural: *any* file in *any* subfolder is private [skills/in-progress/setup-ts-deep-modules/SKILL.md:24-25](). Packages are discouraged from using giant barrel files; instead, they should expose multiple small entry points at the root [skills/in-progress/setup-ts-deep-modules/SKILL.md:33-33]().

Sources:
- [skills/in-progress/setup-ts-deep-modules/SKILL.md:9-35]()

---

## Boundary Rules and Configuration

The underlying configuration file `skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs` defines rules set to `error` severity [skills/in-progress/setup-ts-deep-modules/SKILL.md:26-31](), [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:28-74]():

1. **`entrypoint-boundary-from-app`**: Application code or root code outside any package may import a package's entry points (root files) but never anything inside its subfolders [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:29-36]().
2. **`entrypoint-boundary-across-packages`**: A package's own files import each other freely, but external packages may be reached only through their entry points [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:37-48]().
3. **`tests-through-entrypoints`**: Test files (`<pkg>/tests/`) exercise code through entry points or their own test fixtures, but cannot import internal subfolder files of other packages or even their own package internals [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:50-59]().
4. **`tests-folder-is-private`**: A package's `tests/` folder is reachable only from within tests; nothing else may import its fixtures [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:61-67]().
5. **`no-circular`**: Disallows dependency cycles within the configured scope [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:69-74]().

Sources:
- [skills/in-progress/setup-ts-deep-modules/SKILL.md:26-31]()
- [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:28-74]()

---

## Pattern Matching: `PACKAGES_ROOT` and `PACKAGE_INTERNALS`

The configuration relies on path variables defined at the top of `.dependency-cruiser.cjs`:

```javascript
const PACKAGES_ROOT = "src/packages";
const R = PACKAGES_ROOT;
const PACKAGE_INTERNALS = `^${R}/[^/]+/[^/]+/;`;
```
[skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:14-24]()

* `PACKAGES_ROOT` specifies where packages are located (e.g., `src/packages`) [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:14-15]().
* `PACKAGE_INTERNALS` targets any file nested inside a subfolder of a package while intentionally excluding files directly at the package root [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:20-24]().

Title: "Mapping Conceptual Module Boundaries to dependency-cruiser Code Entities"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AppCode["AppRootCode"]
        PkgRoot["PackageRootFiles"]
        PkgSub["PackageSubfolders"]
    end

    subgraph "CodeEntitySpace"
        Config["dependency-cruiser.config.cjs"]
        PackagesRootVar["PACKAGES_ROOT = src/packages"]
        PackageInternalsVar["PACKAGE_INTERNALS = ^${R}/[^/]+/[^/]+/"]
        RuleApp["entrypoint-boundary-from-app"]
        RuleAcross["entrypoint-boundary-across-packages"]
    end

    AppCode -->|"Evaluated By"| RuleApp
    PkgRoot -->|"Allowed Export Surface"| PackagesRootVar
    PkgSub -->|"Targeted By"| PackageInternalsVar
    Config --> PackagesRootVar
    Config --> PackageInternalsVar
    PackageInternalsVar --> RuleApp
    PackageInternalsVar --> RuleAcross
```

Sources:
- [skills/in-progress/setup-ts-deep-modules/SKILL.md:26-31]()
- [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:14-74]()

---

## Installation Lifecycle

The skill executes a 7-step lifecycle to bootstrap dependency-cruiser in a repository:

| Step | Action | Description |
| :--- | :--- | :--- |
| **1** | Detect Environment | Identifies package manager (`pnpm-lock.yaml`, `yarn.lock`, `bun.lockb`, or `npm`), packages root (`src/packages` or `packages`), and checks for existing `.dependency-cruiser.*` configuration [skills/in-progress/setup-ts-deep-modules/SKILL.md:39-44]() |
| **2** | Install Dependency-Cruiser | Installs `dependency-cruiser` as a `devDependency` using the detected package manager [skills/in-progress/setup-ts-deep-modules/SKILL.md:47-51]() |
| **3** | Write Config | Copies `dependency-cruiser.config.cjs` to the repo root as `.dependency-cruiser.cjs` with `PACKAGES_ROOT` adjusted [skills/in-progress/setup-ts-deep-modules/SKILL.md:53-57]() |
| **4** | Wire into Checks | Adds a `lint:boundaries` script (`depcruise <packages-root>`) and folds it into the umbrella check/ci command alongside typechecks [skills/in-progress/setup-ts-deep-modules/SKILL.md:59-65]() |
| **5** | Scaffold Example Package | Creates `<packages-root>/example/` containing an entry point `index.ts`, internal file `lib/impl.ts`, and test file `tests/example.test.ts` [skills/in-progress/setup-ts-deep-modules/SKILL.md:67-77]() |
| **6** | Prove Rules Bite | Verifies that `lint:boundaries` passes on clean code, fails when a test imports `lib/impl` directly, and passes again upon reversion [skills/in-progress/setup-ts-deep-modules/SKILL.md:79-87]() |
| **7** | Document Convention | Writes `<packages-root>/README.md` discouraging barrel files and links to it from `CLAUDE.md` or `AGENTS.md` [skills/in-progress/setup-ts-deep-modules/SKILL.md:89-95]() |

Title: "Setup-TS-Deep-Modules Execution Pipeline and Script Mapping"
```mermaid
graph TD
    subgraph "ExecutionSteps"
        S1["Step1: Detect Environment"]
        S2["Step2: Install dep-cruiser"]
        S3["Step3: Write Config"]
        S4["Step4: Wire lint:boundaries"]
        S5["Step5: Scaffold Example"]
        S6["Step6: Prove Rules Bite"]
        S7["Step7: Document Conventions"]
    end

    subgraph "CodeArtifacts"
        LockFiles["pnpm-lock.yaml / yarn.lock"]
        ConfigCjs[".dependency-cruiser.cjs"]
        LintScript["package.json scripts.lint:boundaries"]
        ExamplePkg["src/packages/example/"]
        DocsReadme["src/packages/README.md & CLAUDE.md"]
    end

    S1 --> LockFiles
    S2 --> S3
    S3 --> ConfigCjs
    S4 --> LintScript
    S5 --> ExamplePkg
    S6 --> LintScript
    S7 --> DocsReadme
```

Sources:
- [skills/in-progress/setup-ts-deep-modules/SKILL.md:37-95]()
- [skills/in-progress/setup-ts-deep-modules/dependency-cruiser.config.cjs:1-95]()

---

# Page: Software Factory Vocabulary

# Software Factory Vocabulary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/software-factory-frontmatter.md](.changeset/software-factory-frontmatter.md)
- [.changeset/software-factory-skill.md](.changeset/software-factory-skill.md)
- [skills/in-progress/software-factory/EXAMPLE-TASKS.md](skills/in-progress/software-factory/EXAMPLE-TASKS.md)
- [skills/in-progress/software-factory/GIT-HOSTS.md](skills/in-progress/software-factory/GIT-HOSTS.md)
- [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md](skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md)
- [skills/in-progress/software-factory/RUNNERS.md](skills/in-progress/software-factory/RUNNERS.md)
- [skills/in-progress/software-factory/SKILL.md](skills/in-progress/software-factory/SKILL.md)
- [skills/in-progress/software-factory/TICKET-TRACKERS.md](skills/in-progress/software-factory/TICKET-TRACKERS.md)

</details>



## Purpose and Scope

The in-progress `software-factory` skill defines shared language for designing a system of agents and the service slots it uses. This page explains its execution vocabulary, service model, design questions, and reference files. The skill is user-invoked: its frontmatter disables model invocation, and its description frames it as a shared language for designing tasks and services [skills/in-progress/software-factory/SKILL.md:1-7](). It is a design vocabulary and set of surveys, not an implementation of an orchestrator or runner [skills/in-progress/software-factory/SKILL.md:7,48-52]()[.changeset/software-factory-skill.md:1-5]().

Sources:
- [skills/in-progress/software-factory/SKILL.md:1-7]()
- [.changeset/software-factory-skill.md:1-5]()

---

## Core Execution Taxonomy

A software factory turns tickets, pull requests, and schedules into merged code on remote infrastructure chosen by the user [skills/in-progress/software-factory/SKILL.md:7](). Its execution model distinguishes a reusable kind of work (`task`), the event that starts an execution (`trigger`), one execution (`run`), and the disposable machine that executes it (`runner`) [skills/in-progress/software-factory/SKILL.md:9-24]().

**Diagram: From design vocabulary to execution entities**

```mermaid
graph TD
    Task["Task: review, explore, implement, ratchet"] -->|"defines"| Run["Run: one task execution"]
    Trigger["Trigger: ticket, git-host event, clock, or run"] -->|"starts"| Run
    Run -->|"executes on"| Runner["Runner: disposable machine"]
    Run -->|"may trigger"| NextRun["Further run"]
```

Sources:
- [skills/in-progress/software-factory/SKILL.md:9-24]()

### Entity Definitions and Avoided Terms

The skill instructs designers to use its canonical terms and name the canonical term when someone reaches for a word listed under “Avoid” [skills/in-progress/software-factory/SKILL.md:7,11-24]().

| Entity | Meaning | Avoid |
|---|---|---|
| **Task** | A kind of work defined once and run many times, such as `review`, `explore`, `implement`, or `ratchet`. It may work on a ticket, a PR, or the codebase as a whole [skills/in-progress/software-factory/SKILL.md:11-13](). | `job`, `workflow`, `action` as names for the task. CI vendor workflow files and jobs wire up a task; they are not the task [skills/in-progress/software-factory/SKILL.md:13](). |
| **Trigger** | The event that starts a run. It may be a change in the ticket tracker or git host, a clock in the orchestrator, or another run [skills/in-progress/software-factory/SKILL.md:15-16](). | The skill specifies no avoided term for `trigger` [skills/in-progress/software-factory/SKILL.md:15-17](). |
| **Run** | One execution of a task on one runner, treated as a black box from trigger to finish [skills/in-progress/software-factory/SKILL.md:18-19](). A run never waits for a human: it ends, and a later human change to the ticket tracker or git host can start a new run [skills/in-progress/software-factory/SKILL.md:19](). | `session` [skills/in-progress/software-factory/SKILL.md:20](). |
| **Runner** | The disposable machine on which a run executes. Nothing on it survives the run; earlier-run memory belongs in the ticket tracker, git host, or orchestrator [skills/in-progress/software-factory/SKILL.md:22-23](). | `server`, `host`, `box`, `compute`, `sandbox` [skills/in-progress/software-factory/SKILL.md:24](). |

Sources:
- [skills/in-progress/software-factory/SKILL.md:7,9-24]()

### Run Boundaries and Memory

The run is the unit of execution: it begins at a trigger, operates on one runner, and ends rather than waiting for a human [skills/in-progress/software-factory/SKILL.md:18-23](). A run can cause more runs directly, through orchestrator logic, or indirectly by changing the ticket tracker or git host [skills/in-progress/software-factory/SKILL.md:19](). The runner is disposable even if the underlying machine is long-lived, so the model places cross-run memory in the ticket tracker, git host, and orchestrator rather than on the runner [skills/in-progress/software-factory/SKILL.md:22-23]().

Sources:
- [skills/in-progress/software-factory/SKILL.md:18-23]()

---

## Service Slots Architecture

A factory design has two halves: the services, each a slot filled by a product, and the tasks whose runs move work through those services [skills/in-progress/software-factory/SKILL.md:48-50](). One product may fill several slots, and one server may host several services [skills/in-progress/software-factory/SKILL.md:64-66]().

**Diagram: Service vocabulary mapped to reference files and design entities**

```mermaid
flowchart LR
    TicketSource["Ticket source"] -->|"creates tickets"| TicketTracker["Ticket tracker"]
    TicketTracker -->|"ticket changes"| Orchestrator["Orchestrator"]
    GitHost["Git host"] -->|"branch, PR, review events"| Orchestrator
    Clock["Clock in orchestrator"] -->|"starts"| Orchestrator
    Orchestrator -->|"starts run on"| Runner["Runner"]
    Runner -->|"logs, traces, status"| Observability["Observability platform"]
    Observability -->|"when it finds a problem"| TicketSource

    TicketTracker -.->|"survey"| TicketTrackersFile["TICKET-TRACKERS.md"]
    GitHost -.->|"survey"| GitHostsFile["GIT-HOSTS.md"]
    Runner -.->|"survey"| RunnersFile["RUNNERS.md"]
    Observability -.->|"survey"| ObservabilityFile["OBSERVABILITY-PLATFORMS.md"]
    Task["Task"] -->|"examples"| ExampleTasksFile["EXAMPLE-TASKS.md"]
```

Sources:
- [skills/in-progress/software-factory/SKILL.md:15-16,26-50,64-82]()
- [skills/in-progress/software-factory/EXAMPLE-TASKS.md:1-3]()

### Slot Specifications

| Slot | Role | Avoid |
|---|---|---|
| **Ticket tracker** | Tickets live here; it is the factory’s human interface. Humans schedule work by filing tickets, communicate with agents in comments, and can trigger runs through ticket changes [skills/in-progress/software-factory/SKILL.md:28-30](). | `issue tracker`, `ticket manager`, `project board` [skills/in-progress/software-factory/SKILL.md:30](). |
| **Ticket source** | Something outside the factory that creates tickets in the ticket tracker, such as a feedback button, monitor, error tracker, or inbox [skills/in-progress/software-factory/SKILL.md:32-34](). | `data source`, `trigger source`, `intake` [skills/in-progress/software-factory/SKILL.md:34](). |
| **Git host** | The place where branches, PRs, and reviews live [skills/in-progress/software-factory/SKILL.md:36-38](). | `code host`, `forge`, `repo` [skills/in-progress/software-factory/SKILL.md:38](). |
| **Orchestrator** | Receives triggers, starts runs on runners, and records which runs are queued, in flight, or finished [skills/in-progress/software-factory/SKILL.md:40-42](). | `dispatcher`, `scheduler`, `control plane` [skills/in-progress/software-factory/SKILL.md:42](). |
| **Observability platform** | Receives runner logs, traces, and status so a human can see what happened inside a run. It is optional when the runner or orchestrator product already provides enough visibility [skills/in-progress/software-factory/SKILL.md:44-46](). A run does not decide based on observability data unless something writes it into the ticket tracker or git host [skills/in-progress/software-factory/SKILL.md:45](). | `observability`, `logs`, `monitoring`, `dashboard` [skills/in-progress/software-factory/SKILL.md:46](). |

Sources:
- [skills/in-progress/software-factory/SKILL.md:26-47]()

---

## Reference Stack Configurations

The skill gives three example service configurations. They illustrate that the slots are conceptual: a single product can fill several of them, and the runner choice can vary by run [skills/in-progress/software-factory/SKILL.md:64-75]()[skills/in-progress/software-factory/RUNNERS.md:5-15]().

| Service slot | All on GitHub | Linear tickets | Own tracker |
|---|---|---|---|
| **Ticket tracker** | GitHub Issues [skills/in-progress/software-factory/SKILL.md:68-70]() | Linear [skills/in-progress/software-factory/SKILL.md:68-70]() | Own app [skills/in-progress/software-factory/SKILL.md:68-70]() |
| **Ticket source** | Feedback button [skills/in-progress/software-factory/SKILL.md:71]() | Feedback button, monitor [skills/in-progress/software-factory/SKILL.md:71]() | Feedback button, monitor [skills/in-progress/software-factory/SKILL.md:71]() |
| **Git host** | GitHub [skills/in-progress/software-factory/SKILL.md:72]() | GitHub [skills/in-progress/software-factory/SKILL.md:72]() | GitHub [skills/in-progress/software-factory/SKILL.md:72]() |
| **Orchestrator** | GitHub Actions [skills/in-progress/software-factory/SKILL.md:73]() | Own server and database [skills/in-progress/software-factory/SKILL.md:73]() | Own app [skills/in-progress/software-factory/SKILL.md:73]() |
| **Runner** | Actions runner [skills/in-progress/software-factory/SKILL.md:74]() | Actions, E2B, Daytona, or a VPS [skills/in-progress/software-factory/SKILL.md:74]() | Own app or sandboxes [skills/in-progress/software-factory/SKILL.md:74]() |
| **Observability platform** | None; Actions run pages suffice [skills/in-progress/software-factory/SKILL.md:75]() | LLM tracing platform [skills/in-progress/software-factory/SKILL.md:75]() | Own app [skills/in-progress/software-factory/SKILL.md:75]() |

Sources:
- [skills/in-progress/software-factory/SKILL.md:64-75]()
- [skills/in-progress/software-factory/RUNNERS.md:5-15]()

### Choosing Slots and Tasks

When choosing a product, the skill directs the designer to read the relevant slot survey for orientation, then research current options. The surveys group products by type and list questions that inform each choice [skills/in-progress/software-factory/SKILL.md:77-84](). The named surveys are `TICKET-TRACKERS.md`, `GIT-HOSTS.md`, `RUNNERS.md`, and `OBSERVABILITY-PLATFORMS.md` [skills/in-progress/software-factory/SKILL.md:77-83](). The design principle is to buy generic services and build the tasks that carry the user’s design; the skill favors an off-the-shelf ticket tracker [skills/in-progress/software-factory/SKILL.md:84]().

Sources:
- [skills/in-progress/software-factory/SKILL.md:77-84]()

---

## Designing and Operating a Factory

A design starts from the user’s problem, not from a preferred factory or product. For common problems, the skill points to `EXAMPLE-TASKS.md` [skills/in-progress/software-factory/SKILL.md:48-52](). Each task should be specified by its trigger, its service reads and writes, what it triggers next, where a human re-enters, and how duplicate work is prevented [skills/in-progress/software-factory/SKILL.md:86-95](). Each ticket source also needs an answer for preventing duplicate ticket filing [skills/in-progress/software-factory/SKILL.md:96]().

### Start Slowly: Accelerators and Brakes

Every trigger accelerates the factory; the skill recommends adding automated triggers one at a time and initially throttling them [skills/in-progress/software-factory/SKILL.md:54-62](). It names three brakes:

- **Automated checks** are deterministic gates such as types, lint, and tests that every run must pass [skills/in-progress/software-factory/SKILL.md:56-59]().
- **Automated review** is a separate run that reviews the diff against codebase standards and, when available, the ticket [skills/in-progress/software-factory/SKILL.md:59]().
- **Human review** means a person reads the PR before merging; findings can inform additional automated checks and sharper review [skills/in-progress/software-factory/SKILL.md:60]().

The initial recommendation is a low trigger rate, human review on every PR, and a cap of a few tries on every loop before a human takes over [skills/in-progress/software-factory/SKILL.md:62]().

Sources:
- [skills/in-progress/software-factory/SKILL.md:48-62]()

### Task Design Checklist

| Question | Design concern |
|---|---|
| What triggers the task? | Identify the event that starts a run [skills/in-progress/software-factory/SKILL.md:88-91](). |
| What does it do, and which services does it read and write? | Specify task behavior and its service interactions [skills/in-progress/software-factory/SKILL.md:90-92](). |
| What does it trigger next? | Make the run chain explicit [skills/in-progress/software-factory/SKILL.md:92](). |
| Where does a human re-enter? | Define when the run ends for human action rather than waiting [skills/in-progress/software-factory/SKILL.md:19,93](). |
| What stops two runs doing the same work? | Include a concurrency or duplicate-work strategy in the design [skills/in-progress/software-factory/SKILL.md:94](). |
| What stops a ticket source filing the same ticket twice? | Specify deduplication for ticket creation [skills/in-progress/software-factory/SKILL.md:96](). |

The design is finished when every service slot names a product—or a deliberate `none` for observability—and every task and ticket source has an answer to its questions [skills/in-progress/software-factory/SKILL.md:98]().

Sources:
- [skills/in-progress/software-factory/SKILL.md:19,86-98]()

---

## Reference Files Breakdown

The skill directory contains a main vocabulary and design guide, service-slot surveys, and example task patterns. The main skill names the four slot surveys, while `EXAMPLE-TASKS.md` provides tasks grouped by the problem they solve [skills/in-progress/software-factory/SKILL.md:50-52,77-83]()[skills/in-progress/software-factory/EXAMPLE-TASKS.md:1-3]().

**Diagram: Natural-language factory concepts mapped to reference-file entities**

```mermaid
flowchart TB
    DesignLanguage["Shared design language"] -->|"canonical terms and design rules"| SkillFile["skills/in-progress/software-factory/SKILL.md"]
    RunnerSlot["Runner slot"] -->|"product types and selection questions"| RunnerFile["skills/in-progress/software-factory/RUNNERS.md"]
    TicketTrackerSlot["Ticket tracker slot"] -->|"tracker types and selection questions"| TrackerFile["skills/in-progress/software-factory/TICKET-TRACKERS.md"]
    GitHostSlot["Git host slot"] -->|"host types, triggers, and gates"| GitFile["skills/in-progress/software-factory/GIT-HOSTS.md"]
    ObservabilitySlot["Observability platform slot"] -->|"hooks and backend types"| ObservabilityFile["skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md"]
    UserProblem["User's problem"] -->|"example task patterns"| ExampleFile["skills/in-progress/software-factory/EXAMPLE-TASKS.md"]
```

Sources:
- [skills/in-progress/software-factory/SKILL.md:1-8,48-52,77-83]()
- [skills/in-progress/software-factory/RUNNERS.md:1-5,65-75]()
- [skills/in-progress/software-factory/TICKET-TRACKERS.md:1-6,62-73]()
- [skills/in-progress/software-factory/GIT-HOSTS.md:1-5,63-75]()
- [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:1-9,63-72]()
- [skills/in-progress/software-factory/EXAMPLE-TASKS.md:1-3]()

### 1. Runners (`RUNNERS.md`)

`RUNNERS.md` distinguishes five runner types by who owns the agent loop and the machine: CI runner, microVM API, bundled agent platform, bring-your-own worker, and own VPS or containers [skills/in-progress/software-factory/RUNNERS.md:5-13](). Runner selection can vary per run; for example, a design may use a CI runner for review and a microVM for implementation [skills/in-progress/software-factory/RUNNERS.md:15]().

| Type | Core model |
|---|---|
| **CI runner** | The agent loop runs inside a CI job on the CI vendor’s machine or the user’s machine; CI may also fill the orchestrator and observability slots [skills/in-progress/software-factory/RUNNERS.md:7-10,17-27](). |
| **MicroVM API** | The orchestrator or runner owns the agent loop, and a provider supplies the machine [skills/in-progress/software-factory/RUNNERS.md:7-10,29-35](). |
| **Bundled agent platform** | The vendor owns the agent loop and machine, and may also fill part of the orchestrator and observability slots [skills/in-progress/software-factory/RUNNERS.md:7-11,37-47](). |
| **Bring-your-own worker** | The vendor owns the agent loop while the user owns the worker machine [skills/in-progress/software-factory/RUNNERS.md:7-12,49-55](). |
| **Own VPS or containers** | The user owns the agent loop and machine; each run uses a fresh container or machine even when the underlying host is long-lived [skills/in-progress/software-factory/RUNNERS.md:7-13,57-63](). |

The survey recommends evaluating how the orchestrator starts a runner, maximum run length and concurrency, cost shape, disposability, and access to networks and secrets [skills/in-progress/software-factory/RUNNERS.md:65-75]().

Sources:
- [skills/in-progress/software-factory/RUNNERS.md:1-15,17-75]()

### 2. Ticket Trackers (`TICKET-TRACKERS.md`)

`TICKET-TRACKERS.md` surveys six tracker types: git-host trackers, agent-native development trackers, open-source development trackers, general work tools, repo-native trackers, and build-your-own trackers [skills/in-progress/software-factory/TICKET-TRACKERS.md:7-60](). The survey is explicitly an orientation aid; it says product features, prices, limits, and betas change, so current options must be researched [skills/in-progress/software-factory/TICKET-TRACKERS.md:1-5]().

| Type | Examples named in the survey |
|---|---|
| **Git-host tracker** | GitHub Issues, GitLab Issues, Forgejo [skills/in-progress/software-factory/TICKET-TRACKERS.md:9-17](). |
| **Agent-native dev tracker** | Linear, Jira, Shortcut, YouTrack [skills/in-progress/software-factory/TICKET-TRACKERS.md:19-28](). |
| **Open-source dev tracker** | Plane, Huly, OpenProject [skills/in-progress/software-factory/TICKET-TRACKERS.md:30-38](). |
| **General work tool** | Notion, Asana, ClickUp, Trello [skills/in-progress/software-factory/TICKET-TRACKERS.md:40-49](). |
| **Repo-native tracker** | Beads, Backlog.md [skills/in-progress/software-factory/TICKET-TRACKERS.md:51-56](). |
| **Build-your-own** | An application with its own ticket database, commonly alongside the orchestrator [skills/in-progress/software-factory/TICKET-TRACKERS.md:58-60](). |

The decision questions cover triggers, routing, human-agent comment threads, identity, native agents, outside filing, and hosting [skills/in-progress/software-factory/TICKET-TRACKERS.md:62-73]().

Sources:
- [skills/in-progress/software-factory/TICKET-TRACKERS.md:1-73]()

### 3. Git Hosts (`GIT-HOSTS.md`)

`GIT-HOSTS.md` groups git hosts into all-in-one platforms, suite git hosts, self-hosted git hosts, review-first and decentralised hosts, agent-native hosts, and git storage for runs [skills/in-progress/software-factory/GIT-HOSTS.md:5-61](). It asks designers to check event triggers, identity, gates, rate limits, and which other service slots a candidate fills [skills/in-progress/software-factory/GIT-HOSTS.md:63-75]().

A durable gotcha called out in the survey is that events caused by GitHub’s built-in `GITHUB_TOKEN` do not start new workflow runs, except for `workflow_dispatch` and `repository_dispatch`; the guide recommends a GitHub App identity when runs need to continue a chain [skills/in-progress/software-factory/GIT-HOSTS.md:77-82]().

Sources:
- [skills/in-progress/software-factory/GIT-HOSTS.md:1-82]()

### 4. Observability Platforms (`OBSERVABILITY-PLATFORMS.md`)

`OBSERVABILITY-PLATFORMS.md` describes five ways to send run data: harness OpenTelemetry (OTel), platform push, SDK wrapper, hook plugin, and gateway [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:7-17](). It divides the slot into a deliberate none, LLM and agent tracing platform, general APM and logging backend, and LLM gateway with request logging [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:19-61]().

| Type | What it is for |
|---|---|
| **None** | Use the runner or orchestrator’s own run view when it supplies enough visibility [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:19-27](). |
| **LLM and agent tracing platform** | Inspect runs as trees of model and tool calls, including token cost, prompts, and sessions [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:29-39](). |
| **General APM and logging backend** | Add agent visibility to an existing logs, metrics, and distributed tracing stack [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:41-51](). |
| **LLM gateway with request logging** | Log model requests and responses through a proxy; pair it with another type if tool calls must be visible [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:53-61](). |

When a run should act on information observed by the platform, the guide says to make the platform a ticket source: a monitor files a ticket, which a run reads [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:5]().

Sources:
- [skills/in-progress/software-factory/OBSERVABILITY-PLATFORMS.md:1-72]()

### 5. Example Tasks (`EXAMPLE-TASKS.md`)

`EXAMPLE-TASKS.md` groups tasks by the problem they solve and describes each task’s trigger, behavior, and next trigger where applicable [skills/in-progress/software-factory/EXAMPLE-TASKS.md:1-3]().

| Problem | Example task pattern |
|---|---|
| Untriaged tickets pile up | An `Explore task` checks claims against the codebase, categorizes the ticket, records findings, and starts an implementer run for easy calls; it does not push [skills/in-progress/software-factory/EXAMPLE-TASKS.md:5-10](). |
| Ready tickets wait for implementation | An `Implementer task` builds a ready ticket until checks pass and opens a draft PR, which triggers automated review [skills/in-progress/software-factory/EXAMPLE-TASKS.md:12-18](). |
| PRs wait for review | An `Automated review task` reviews a PR against standards and its originating ticket; failure triggers rework, while a pass leaves human review before merge [skills/in-progress/software-factory/EXAMPLE-TASKS.md:19-25](). |
| Failed reviews remain unfixed | A `Rework task` fixes only named review findings and pushes; repeated failures eventually leave the PR waiting for a human [skills/in-progress/software-factory/EXAMPLE-TASKS.md:26-31](). |
| Specs are too large for one run | A `Decompose task` splits a spec into dependent tickets; implementer runs select tickets whose dependencies are closed [skills/in-progress/software-factory/EXAMPLE-TASKS.md:33-40](). |
| A stricter check must be migrated | A daily `Ratchet task` fixes one file from an exception list and opens a PR; the migration ends when the list is empty [skills/in-progress/software-factory/EXAMPLE-TASKS.md:42-51](). |
| Bug reports go unread | A feedback button acts as a ticket source, filing reports with the explore label [skills/in-progress/software-factory/EXAMPLE-TASKS.md:53-55](). |
| Production problems are detected late | A monitor files a ticket per problem, comments on an existing open ticket for repeats, and reopens it if the problem persists after a fix merges [skills/in-progress/software-factory/EXAMPLE-TASKS.md:57-59](). |
| The factory’s own runs fail | A `Fix task` files the failed log as a ticket and may propose a PR; its own failure does not trigger another fix run, and the work always receives human review [skills/in-progress/software-factory/EXAMPLE-TASKS.md:61-66](). |
| The codebase drifts | A nightly `Architecture task` scans for refactoring candidates and files one ticket for human selection [skills/in-progress/software-factory/EXAMPLE-TASKS.md:68-73](). |
| The same mistakes recur | A throttled `Retro task` reads a merged PR, its ticket, reviews, and run logs, then proposes instruction changes as a PR [skills/in-progress/software-factory/EXAMPLE-TASKS.md:75-80](). |

Sources:
- [skills/in-progress/software-factory/EXAMPLE-TASKS.md:1-80]()

---

# Page: Misc and Deprecated Buckets

# Misc and Deprecated Buckets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/deprecated/README.md](skills/deprecated/README.md)
- [skills/misc/README.md](skills/misc/README.md)
- [skills/misc/git-guardrails-claude-code/SKILL.md](skills/misc/git-guardrails-claude-code/SKILL.md)
- [skills/misc/git-guardrails-claude-code/scripts/block-dangerous-git.sh](skills/misc/git-guardrails-claude-code/scripts/block-dangerous-git.sh)
- [skills/misc/migrate-to-shoehorn/SKILL.md](skills/misc/migrate-to-shoehorn/SKILL.md)
- [skills/misc/setup-pre-commit/SKILL.md](skills/misc/setup-pre-commit/SKILL.md)

</details>



This page documents the utilities found in the `misc/` bucket and the policy surrounding the `deprecated/` bucket. The `misc/` bucket contains one-off tools that are not part of the main workflow but provide useful functionality, and are frozen against incoming bug reports or feature requests. The `deprecated/` bucket outlines the retirement policy where skills are deleted rather than archived.

## Misc Bucket Utilities

The `misc/` bucket contains a collection of tools that are generally not promoted in the main plugin manifest but are kept for specific, infrequent use cases [skills/misc/README.md:3-3](). As documented in `.out-of-scope/frozen-misc-skills.md`, these skills are **frozen**: bug reports, feature requests, and pull requests against them are closed, as they do not ship in the Claude Code plugin and are unmaintained day-to-day.

Sources: [skills/misc/README.md:1-8]()

### `git-guardrails-claude-code`

This skill sets up a `PreToolUse` hook for Claude Code to prevent the execution of dangerous Git commands [skills/misc/git-guardrails-claude-code/SKILL.md:3-4](). It's designed to safeguard against accidental data loss or repository corruption during agent interactions by intercepting tool execution via `skills/misc/git-guardrails-claude-code/scripts/block-dangerous-git.sh` [skills/misc/git-guardrails-claude-code/SKILL.md:8-9]().

#### Implementation Details

The `git-guardrails-claude-code` skill performs the following steps:
1.  **Scope Selection**: Asks the user whether to install the guardrails for the current project only (`.claude/settings.json`) or globally (`~/.claude/settings.json`) [skills/misc/git-guardrails-claude-code/SKILL.md:23-24]().
2.  **Script Copy**: Copies the `block-dangerous-git.sh` script to the appropriate `.claude/hooks/` directory and makes it executable [skills/misc/git-guardrails-claude-code/SKILL.md:28-35]().
3.  **Hook Configuration**: Adds a `PreToolUse` hook entry to the selected `settings.json` file. This hook executes the `block-dangerous-git.sh` script before any Bash command is run by Claude [skills/misc/git-guardrails-claude-code/SKILL.md:38-79]().
4.  **Customization**: Offers the user the option to customize the list of blocked patterns within the copied script [skills/misc/git-guardrails-claude-code/SKILL.md:83-85]().
5.  **Verification**: Provides a command to test the hook's functionality [skills/misc/git-guardrails-claude-code/SKILL.md:88-95]().

#### Blocked Commands

The `block-dangerous-git.sh` script parses standard JSON input via `jq`, extracting `.tool_input.command` and matching it against `DANGEROUS_PATTERNS` [skills/misc/git-guardrails-claude-code/scripts/block-dangerous-git.sh:3-16]():
*   `git push` (including `--force`)
*   `git reset --hard`
*   `git clean -f` / `git clean -fd`
*   `git branch -D`
*   `git checkout .` / `git restore .`

If a blocked command is matched, the script exits with code `2` and prints a "BLOCKED" message to `stderr` [skills/misc/git-guardrails-claude-code/SKILL.md:92-95](), [skills/misc/git-guardrails-claude-code/scripts/block-dangerous-git.sh:18-23]().

Title: "Git Guardrails Hook Architecture"
```mermaid
graph TD
    A["ClaudeCodeToolUseRequest"] --> B["PreToolUseMatcher"];
    B --> C["blockDangerousGitScript"];
    C --> D["jqParsingOfToolInputCommand"];
    D --> E["DANGEROUS_PATTERNSArrayMatch"];
    E -- Match --> F["ExitCodeTwoAndStderrBlocked"];
    E -- NoMatch --> G["ExitCodeZeroAllowExecution"];
```
Sources: [skills/misc/git-guardrails-claude-code/SKILL.md:3-95](), [skills/misc/git-guardrails-claude-code/scripts/block-dangerous-git.sh:1-25]()

### `setup-pre-commit`

This skill automates the setup of pre-commit hooks using Husky, `lint-staged`, and Prettier, along with type checking and tests [skills/misc/setup-pre-commit/SKILL.md:3-4]().

#### Setup Process

The `setup-pre-commit` skill performs the following actions:
1.  **Package Manager Detection**: Identifies the package manager (`npm`, `pnpm`, `yarn`, `bun`) by checking lock files [skills/misc/setup-pre-commit/SKILL.md:18-20]().
2.  **Dependency Installation**: Installs `husky`, `lint-staged`, and `prettier` as `devDependencies` [skills/misc/setup-pre-commit/SKILL.md:25-27]().
3.  **Husky Initialization**: Runs `npx husky init` to create the `.husky/` directory and add the `prepare` script to `package.json` [skills/misc/setup-pre-commit/SKILL.md:30-35]().
4.  **Pre-commit Hook Creation**: Creates the `.husky/pre-commit` file with commands to run `lint-staged`, `typecheck`, and `test` scripts. It adapts to the detected package manager and omits `typecheck`/`test` if not found in `package.json` [skills/misc/setup-pre-commit/SKILL.md:38-47]().
5.  **`lint-staged` Configuration**: Creates a `.lintstagedrc` file to run `prettier --ignore-unknown --write` on all staged files [skills/misc/setup-pre-commit/SKILL.md:50-54]().
6.  **Prettier Configuration**: If no Prettier configuration exists, it creates a `.prettierrc` file with default settings [skills/misc/setup-pre-commit/SKILL.md:57-70]().
7.  **Verification**: Provides a checklist for verifying the setup and suggests running `npx lint-staged` as a test [skills/misc/setup-pre-commit/SKILL.md:73-79]().
8.  **Commit**: Stages all changes and commits them, which serves as a smoke test for the new hooks [skills/misc/setup-pre-commit/SKILL.md:82-85]().

Sources: [skills/misc/setup-pre-commit/SKILL.md:1-91]()

### `migrate-to-shoehorn`

This skill assists in migrating test files from `as` type assertions to `@total-typescript/shoehorn` [skills/misc/README.md:6-6](). It replaces unsafe or verbose type assertions with `fromPartial()` for partial data or `fromAny()` for intentionally incorrect test payloads [skills/misc/migrate-to-shoehorn/SKILL.md:54-95](). **Test code only**: shoehorn utilities are strictly prohibited in production code [skills/misc/migrate-to-shoehorn/SKILL.md:12-12]().

Title: "Shoehorn Migration Mapping"
```mermaid
graph TD
    A["migrateToShoehornSkill"] --> B["TestFileGrepForAsType"];
    B --> C["fromPartialSubstitution"];
    B --> D["fromAnySubstitution"];
    C --> E["TotalTypeScriptShoehornPackage"];
    D --> E;
```
Sources: [skills/misc/README.md:6-6](), [skills/misc/migrate-to-shoehorn/SKILL.md:1-118]()

### `scaffold-exercises`

This skill is used to create directory structures for course exercises, including sections, problems, solutions, and explainers [skills/misc/README.md:7-7]().

Sources: [skills/misc/README.md:7-7]()

## Deprecated Bucket

The `deprecated/` bucket is intended for skills that are no longer in use [skills/deprecated/README.md:1-3]().

### Retirement Policy

Unlike other buckets, the `deprecated/` bucket is currently empty [skills/deprecated/README.md:3-3](). The policy for retiring skills is to **delete them rather than archive them** [skills/deprecated/README.md:3-3](). When a skill is retired, it is removed from the codebase, and the `changeset` that records its removal explicitly names any replacement skill or workflow [skills/deprecated/README.md:3-3](). This ensures that the repository remains lean and only contains actively maintained skills.

Title: "Skill Lifecycle and Retirement Policy"
```mermaid
graph TD
    A["SkillCreated"] --> B{"IsStableAndPromoted"};
    B -- Yes --> C["MoveToEngineeringOrProductivity"];
    B -- No --> D["RemainInInProgress"];
    C --> E{"IsSkillStillRelevant"};
    D --> E;
    E -- Yes --> C;
    E -- No --> F["RetireSkill"];
    F --> G["DeleteSkillFromCodebase"];
    G --> H["CreateChangesetDocumentingDeletionAndReplacement"];
    H --> I["UpdateChangelogMd"];
```
Sources: [skills/deprecated/README.md:1-3]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GLOSSARY.md](GLOSSARY.md)
- [docs/productivity/grilling.md](docs/productivity/grilling.md)
- [skills/engineering/ask-matt/SKILL.md](skills/engineering/ask-matt/SKILL.md)
- [skills/productivity/README.md](skills/productivity/README.md)
- [skills/productivity/grilling/SKILL.md](skills/productivity/grilling/SKILL.md)

</details>



## Purpose and scope

This page defines terms used by the skills repository and its workflows. It focuses on vocabulary established by the supplied repository glossary and skill descriptions; a citation points to the file and lines that support each definition. Where a term is named but its detailed definition is not present in those sources, that limitation is stated rather than inferred. [GLOSSARY.md:1-30](), [skills/engineering/ask-matt/SKILL.md:13-64](), [skills/productivity/grilling/SKILL.md:6-30]()

Sources: [GLOSSARY.md:1-30](), [skills/engineering/ask-matt/SKILL.md:13-64](), [skills/productivity/grilling/SKILL.md:6-30]()

---

## Core Architectural Concepts

These terms are part of the repository’s design and codebase-health vocabulary. The supplied sources identify `codebase-design` as the place to design a chosen deepening opportunity, but do not include its glossary or implementation details. The definitions below therefore distinguish what the available sources establish from details that require consulting that skill. [skills/engineering/ask-matt/SKILL.md:60-65]()

| Term | Definition | Code pointer |
|---|---|---|
| **Deep module** | A design term associated with the `codebase-design` vocabulary layer. The supplied sources do not define its module shape or provide a code example. | [skills/engineering/ask-matt/SKILL.md:62-65]() |
| **Seam** | A term used when describing a missing architectural boundary that makes a bug hard to lock down. The supplied sources do not specify a general seam definition. | [skills/engineering/ask-matt/SKILL.md:50-50]() |
| **Deepening opportunity** | A candidate for improving codebase architecture, surfaced by `/improve-codebase-architecture`. Choosing one generates an idea that can enter the main flow through `/grill-with-docs`; `/codebase-design` is identified as the place to design it. | [skills/engineering/ask-matt/SKILL.md:60-60]() |
| **Deletion test** | The supplied sources do not define this term. | — |

### Code Entity Space: Architectural Relationships

The diagram maps the architectural vocabulary actually connected by the available router description. It does not infer an implementation relationship between a deep module and a seam. [skills/engineering/ask-matt/SKILL.md:50-50](), [skills/engineering/ask-matt/SKILL.md:60-65]()

**Diagram: Architecture vocabulary and named skills**

```mermaid
graph TD
    Improve["/improve-codebase-architecture"] -- "Surfaces" --> Opportunity["Deepening opportunity"]
    Opportunity -- "Generates an idea for" --> Grill["/grill-with-docs"]
    Opportunity -- "Designed with" --> Design["/codebase-design"]
    Bug["Hard-to-lock-down bug"] -- "May indicate missing" --> Seam["Seam"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:50-50](), [skills/engineering/ask-matt/SKILL.md:60-65]()

---

## Skills Framework & Execution

A **skill** is a named capability in the repository. The supplied sources show skills as Markdown files with frontmatter and identify `ask-matt` as a router over skills and flows. A **flow** is a path through skills; the router describes a main idea-to-ship flow, on-ramps that join it, and standalone or vocabulary-layer skills. [skills/engineering/ask-matt/SKILL.md:1-13]()

| Term | Definition | Code pointer |
|---|---|---|
| **Skill** | A named capability represented here by a `SKILL.md` file; for example, the `ask-matt` file has `name` and `description` frontmatter fields. | [skills/engineering/ask-matt/SKILL.md:1-7]() |
| **Flow** | A path through skills. The router distinguishes the main flow, on-ramps, standalone skills, and vocabulary layers. | [skills/engineering/ask-matt/SKILL.md:13-13]() |
| **Bucket** | A repository grouping used to organize skills. The supplied repository glossary describes skills as organized into buckets, but the provided excerpt does not enumerate the bucket names. | [GLOSSARY.md:1-3]() |
| **Promoted / non-promoted** | These labels are requested repository vocabulary, but their distribution rules are not defined in the supplied files. | — |
| **User-invoked vs model-invoked** | The productivity README distinguishes user-invoked skills, reachable when typed, from model-invoked skills, reachable by the model or user. It gives `disable-model-invocation: true` and Codex’s `policy.allow_implicit_invocation: false` as user-invocation controls. | [skills/productivity/README.md:5-19]() |
| **Smart zone** | The approximate context-window region—about 150k tokens on state-of-the-art models—in which the router says the model still reasons sharply. | [skills/engineering/ask-matt/SKILL.md:36-40]() |
| **Phase boundary** | A point at which a workflow can be compacted and continued. The router says to use the nearest phase boundary if a session approaches the smart-zone limit before `/to-tickets`; it does not define a complete list of boundaries in the supplied excerpt. | [skills/engineering/ask-matt/SKILL.md:38-40]() |
| **Handoff** | A workflow step used to carry learning between an original idea thread and a prototype in its own directory. The supplied source does not specify the handoff document format. | [skills/engineering/ask-matt/SKILL.md:20-23]() |

### Code Entity Space: Router and Invocation

The diagram connects repository terms to the skill files and named workflow steps that appear in the supplied sources. [skills/engineering/ask-matt/SKILL.md:1-4](), [skills/engineering/ask-matt/SKILL.md:13-40](), [skills/productivity/README.md:5-19]()

**Diagram: Skill invocation and flow routing**

```mermaid
graph TD
    AskMatt["skills/engineering/ask-matt/SKILL.md"] -- "Routes through" --> Flow["Flow"]
    Flow -- "Includes" --> GrillWithDocs["/grill-with-docs"]
    Flow -- "May branch to" --> Prototype["/prototype"]
    Flow -- "May continue to" --> ToSpec["/to-spec"]
    ToSpec -- "Continues to" --> ToTickets["/to-tickets"]
    ToTickets -- "Leads to" --> Implement["/implement"]
    UserInvoked["User-invoked skill"] -- "Requires explicit user reachability" --> DisableFlag["disable-model-invocation: true"]
    UserInvoked -- "Codex policy example" --> OpenAIYaml["policy.allow_implicit_invocation: false"]
    ModelInvoked["Model-invoked skill"] -- "Example" --> Grilling["skills/productivity/grilling/SKILL.md"]
```

Sources: [skills/engineering/ask-matt/SKILL.md:1-4](), [skills/engineering/ask-matt/SKILL.md:13-40](), [skills/productivity/README.md:5-19]()

---

## Grilling & Planning Primitives

`grilling` is an interview loop for reaching shared understanding before acting. It models a subject as a design tree, asks questions from the current frontier in rounds, and separates fact-finding from decisions for the user. The session is not complete merely because the frontier is empty: the user must confirm shared understanding before the agent acts. [skills/productivity/grilling/SKILL.md:6-30](), [docs/productivity/grilling.md:3-5](), [docs/productivity/grilling.md:21-31]()

| Term | Definition | Code pointer |
|---|---|---|
| **Grilling** | An interview that stress-tests a plan, decision, or idea before action. The model-invoked `grilling` skill is commonly run by wrapper skills. | [docs/productivity/grilling.md:3-19]() |
| **Design tree** | A model of the subject in which each decision can have dependent decisions branching from it. | [skills/productivity/grilling/SKILL.md:6-6]() |
| **Frontier** | The decisions whose prerequisites are settled and can therefore be asked without guessing at unresolved answers. | [skills/productivity/grilling/SKILL.md:8-8]() |
| **Round** | One pass that asks the whole frontier. Questions that depend on one another belong in different rounds. | [skills/productivity/grilling/SKILL.md:8-8](), [skills/productivity/grilling/SKILL.md:24-26]() |
| **Confirmation gate** | The requirement to wait for the user to confirm shared understanding after the frontier is empty, before acting on the result. | [skills/productivity/grilling/SKILL.md:30-30]() |
| **Decision ticket** | A `wayfinder` unit: a child issue of a `wayfinder:map` containing a question whose resolution is a decision, not an implementation slice. | [GLOSSARY.md:15-16]() |
| **Tracer-bullet ticket** | The router says `/to-tickets` splits a spec into tracer-bullet tickets, each declaring blocking edges. The supplied sources do not define the ticket’s implementation shape. | [skills/engineering/ask-matt/SKILL.md:24-30]() |
| **Task graph** | The representation `/implement-spec` uses for tickets and their dependencies. Implementer subagents work across the ready frontier. | [skills/engineering/ask-matt/SKILL.md:24-30]() |
| **Integration branch** | The branch on which `/implement-spec` lands work from its parallel implementer subagents. | [skills/engineering/ask-matt/SKILL.md:27-30]() |
| **Spec** | A plan produced by `/to-spec` from a settled thread for a multi-session build, before `/to-tickets` splits it into tickets. | [skills/engineering/ask-matt/SKILL.md:24-27]() |

Facts needed to answer a grilling question are the agent’s responsibility: the skill directs it to dispatch a sub-agent for environmental fact-finding rather than asking the user. Decisions remain with the user. The skill’s documented question format numbers each question and presents a recommendation; the user answers before the next round. [skills/productivity/grilling/SKILL.md:10-28](), [docs/productivity/grilling.md:21-31]()

Sources: [skills/productivity/grilling/SKILL.md:6-30](), [docs/productivity/grilling.md:3-31](), [skills/engineering/ask-matt/SKILL.md:24-30](), [GLOSSARY.md:15-16]()

---

## Documentation & Repository Lifecycle

The repository’s `GLOSSARY.md` establishes terms for its own domain vocabulary. The supplied glossary excerpt defines issue-tracking language and explicitly distinguishes a decision ticket from an implementation unit. Other requested documentation and release terms are not defined in the supplied excerpts. [GLOSSARY.md:1-30]()

| Term | Definition | Code pointer |
|---|---|---|
| **GLOSSARY.md** | The repository-level glossary file. Its supplied contents define terms such as `Issue tracker`, `Issue`, `Decision ticket`, and `Triage role`. | [GLOSSARY.md:1-20]() |
| **GLOSSARY-MAP.md** | The supplied sources do not define this file or its role. | — |
| **ADR (Architectural Decision Record)** | The router says `/grill-with-docs` retains what it learns in ADRs, but the supplied files do not define the ADR format or creation rules. | [skills/engineering/ask-matt/SKILL.md:19-19]() |
| **Primary vs secondary source** | The supplied sources do not define this distinction. | — |
| **Out-of-scope record** | The supplied sources distinguish triage as handling issues not created by the workflow, but do not describe an out-of-scope record format or storage location. | [skills/engineering/ask-matt/SKILL.md:46-48]() |
| **Changeset** | The supplied sources do not define changesets or the release process. | — |
| **Graduation** | The router describes `/implement-spec` as having moved from an in-progress context only indirectly? No graduation lifecycle is defined in the supplied sources. | — |

The repository glossary also defines the terms below. These are domain terms, not substitutes for the related artifacts: an issue tracker hosts issues, and a decision ticket is a specific kind of issue associated with a `wayfinder:map`. [GLOSSARY.md:7-25]()

| Term | Definition | Code pointer |
|---|---|---|
| **Issue tracker** | The tool that hosts a repository’s issues; the glossary gives GitHub Issues, Linear, and local `.scratch/` Markdown as examples. Skills such as `to-tickets`, `to-spec`, and `triage` read from and write to it. | [GLOSSARY.md:7-9]() |
| **Issue** | A single tracked unit of work in an issue tracker, such as a bug, task, spec, or slice produced by `to-tickets`. | [GLOSSARY.md:11-13]() |
| **Triage role** | A canonical state-machine label applied to an issue during triage; the glossary says each role maps to a real tracker label through `docs/agents/triage-labels.md`. | [GLOSSARY.md:18-19]() |

**Diagram: Issue vocabulary and workflow artifacts**

```mermaid
graph TD
    IssueTracker["Issue tracker"] -- "Holds" --> Issue["Issue"]
    Issue -- "Can be a child of wayfinder:map" --> DecisionTicket["Decision ticket"]
    ToTickets["/to-tickets"] -- "Produces slices described as" --> TracerTicket["Tracer-bullet ticket"]
    Issue -- "Carries one at a time" --> TriageRole["Triage role"]
    ToSpec["/to-spec"] -- "Turns settled thread into" --> Spec["Spec"]
    Spec -- "Is split by /to-tickets into" --> TracerTicket
    ToTickets -- "Declares dependencies between tickets as" --> BlockingEdges["Blocking edges"]
    ImplementSpec["/implement-spec"] -- "Executes tickets as a" --> TaskGraph["Task graph"]
    TaskGraph -- "Lands work on" --> IntegrationBranch["Integration branch"]
```

Sources: [GLOSSARY.md:7-25](), [skills/engineering/ask-matt/SKILL.md:24-30]()

---

## Execution, Operational Jargon & Software Factory

The router gives operational meanings for prototypes, context limits, issue workflows, and implementation orchestration. The supplied sources do not include the detailed `wizard` or software-factory skill definitions, so terms specific to those skills are identified without inferred mechanics. [skills/engineering/ask-matt/SKILL.md:20-40](), [skills/engineering/ask-matt/SKILL.md:46-54]()

| Term | Definition | Code pointer |
|---|---|---|
| **Prototype variant** | The supplied router describes a prototype detour for questions that need a runnable answer, but does not define UI variants or a `PrototypeSwitcher`. | [skills/engineering/ask-matt/SKILL.md:20-23]() |
| **Wizard stage** | The supplied sources do not define wizard stages. | — |
| **Merge danger / one-way door / blast radius** | The router says `/pr` includes a one-way or two-way door call. Definitions of merge danger and blast radius are not present in the supplied sources. | [skills/engineering/ask-matt/SKILL.md:32-32]() |
| **Primary vs secondary source** | No definition appears in the supplied sources. | — |
| **Software factory** | The supplied sources do not include the software-factory skill or define its vocabulary. | — |
| **Task / run / runner / orchestrator** | These requested software-factory terms are not defined in the supplied sources. | — |

The `ask-matt` router describes the main path from idea to shipped work: grill an idea, optionally detour through a prototype, create a spec and tickets for multi-session work, implement, test, review, prepare a PR, and run a retrospective. Separate on-ramps cover incoming issues, difficult bugs, and large foggy efforts. [skills/engineering/ask-matt/SKILL.md:15-34](), [skills/engineering/ask-matt/SKILL.md:42-54]()

**Diagram: Natural-language workflow terms mapped to named skills**

```mermaid
graph TD
    Idea["Idea"] --> GrillWithDocs["/grill-with-docs"]
    GrillWithDocs --> PrototypeQuestion{"Runnable answer needed?"}
    PrototypeQuestion -->|"Yes"| HandoffOut["/handoff"]
    HandoffOut --> Prototype["/prototype"]
    Prototype --> HandoffBack["/handoff"]
    PrototypeQuestion -->|"No or resolved"| MultiSession{"Multi-session build?"}
    MultiSession -->|"Yes"| ToSpec["/to-spec"]
    ToSpec --> ToTickets["/to-tickets"]
    ToTickets --> ImplementSpec["/implement-spec"]
    ToTickets --> Implement["/implement"]
    MultiSession -->|"No"| Implement
    Implement --> TDD["/tdd"]
    ImplementSpec --> TDD
    TDD --> CodeReview["/code-review"]
    CodeReview --> PR["/pr"]
    PR --> Retro["/retro"]
    Bugs["Incoming issues"] --> Triage["/triage"]
    Broken["Difficult bug"] --> DiagnosingBugs["/diagnosing-bugs"]
    FoggyEffort["Large foggy effort"] --> Wayfinder["/wayfinder"]
    Wayfinder --> ToSpec
```

Sources: [skills/engineering/ask-matt/SKILL.md:15-34](), [skills/engineering/ask-matt/SKILL.md:42-54]()