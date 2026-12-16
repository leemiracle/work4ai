<!-- source: DeepWiki mcp.deepwiki.com · repo bradautomates/claude-video · page 5 Build, Packaging, Release & Development · fetched 2026-11-19 -->

# Build, Packaging, Release & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [dev-sync.sh](dev-sync.sh)
- [skills/watch/scripts/build-skill.sh](skills/watch/scripts/build-skill.sh)

</details>



The `claude-video` repository is designed to be distributed as a single, portable `.skill` file for use on **claude.ai**, while simultaneously supporting direct installation for **Claude Code** and **Codex**. This multi-surface distribution is achieved through a specialized build script, automated GitHub Actions, and developer tooling for local synchronization.

## Packaging Strategy

The primary distributable is `dist/watch.skill`, which is a ZIP archive containing the runtime environment required for Claude to execute the `/watch` command. Because the **claude.ai** platform enforces a strict **200-file limit** for skill uploads, the build process must prune development assets while preserving the `SKILL.md` manifest and the `scripts/` directory.

### Natural Language to Code Entity Map: Packaging

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Skill Manifest** | `SKILL.md` | The runtime contract loaded by claude.ai. |
| **Packaging Logic** | `skills/watch/scripts/build-skill.sh` | Orchestrates the archival and validation of the bundle. |
| **Build Artifact** | `dist/watch.skill` | The final ZIP file uploaded to the Claude Skill UI. |
| **Local Sync** | `dev-sync.sh` | Mirrors the working tree to the local Claude Code plugin cache. |

```mermaid
graph TD
    subgraph "Source Space"
        A["Git Repository"] --> B["skills/watch/scripts/"]
        A --> C["SKILL.md"]
        A --> D["tests/"]
        A --> E[".claude-plugin/"]
    end

    subgraph "Build Process (build-skill.sh)"
        F["git archive --prefix=watch/ HEAD:skills/watch"]
        H["Validation (200-file cap & SKILL.md check)"]
    end

    A -- "Clean Tree Check" --> F
    F --> H
    H --> I["dist/watch.skill"]

    Sources: [skills/watch/scripts/build-skill.sh:5-8](), [skills/watch/scripts/build-skill.sh:14-17](), [skills/watch/scripts/build-skill.sh:21-21]()
```

Sources: [skills/watch/scripts/build-skill.sh:5-8](), [skills/watch/scripts/build-skill.sh:21-21](), [skills/watch/scripts/build-skill.sh:38-39]()

## Automation & Release

Releases are triggered by pushing a version tag (e.g., `v1.0.0`) to the repository. This triggers a CI workflow that builds the `.skill` artifact and attaches it to a GitHub Release.

### Natural Language to Code Entity Map: Release Pipeline

| System Name | Code Entity | Description |
| :--- | :--- | :--- |
| **Release Workflow** | `.github/workflows/release.yml` | GitHub Action that automates the build and upload. |
| **Tag Trigger** | `on: push: tags: - "v*"` | Filter that initiates the release process. |
| **Artifact Builder** | `bash skills/watch/scripts/build-skill.sh` | The step within CI that generates the distributable. |
| **Uploader** | `softprops/action-gh-release@v2` | The action used to create the release and attach the asset. |

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions (release.yml)
    participant Build as build-skill.sh
    participant Rel as GitHub Release

    Dev->>GH: git push origin v1.2.3
    Note over GH: Triggered by tags "v*"
    GH->>GH: actions/checkout@v4
    GH->>Build: Execute build-skill.sh
    Build-->>GH: dist/watch.skill
    GH->>Rel: Create Release & Upload dist/watch.skill
    Note over Rel: softprops/action-gh-release
```

Sources: [.github/workflows/release.yml:3-6](), [.github/workflows/release.yml:20-23](), [.github/workflows/release.yml:25-28]()

---

## Child Pages

### [Skill Build Script: build-skill.sh](#5.1)
Detailed breakdown of the packaging logic in `skills/watch/scripts/build-skill.sh`. This script ensures a clean working tree, uses `git archive` with a `watch/` prefix to scope the bundle, and enforces the 200-file limit and `SKILL.md` presence required by the claude.ai platform.
- For details, see **[Skill Build Script: build-skill.sh](#5.1)**.

### [CI/CD: GitHub Actions Release Workflow](#5.2)
Walkthrough of the `.github/workflows/release.yml` file. Covers the permissions required for writing release content, the environment setup on `ubuntu-latest`, and the automated attachment of `dist/watch.skill` to GitHub releases.
- For details, see **[CI/CD: GitHub Actions Release Workflow](#5.2)**.

### [Testing Suite](#5.3)
Overview of the `pytest` suite in `tests/`. Covers the use of `ffmpeg`-synthesized video fixtures in `conftest.py` and the "no-network" design principle for reliable local and CI testing.
- For details, see **[Testing Suite](#5.3)**.

### [Developer Tooling: dev-sync.sh](#5.4)
Explains how `dev-sync.sh` allows developers to mirror their local changes directly into the Claude Code plugin cache (resolved from `~/.claude/plugins/installed_plugins.json`). This enables rapid iteration without needing to publish formal releases.
- For details, see **[Developer Tooling: dev-sync.sh](#5.4)**.

Sources: [skills/watch/scripts/build-skill.sh:14-17](), [skills/watch/scripts/build-skill.sh:26-30](), [.github/workflows/release.yml:8-13](), [dev-sync.sh:3-8](), [dev-sync.sh:19-19](), [dev-sync.sh:70-85]()

---

