<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 8 Automated Version Management and Release System · fetched 2026-11-19 -->

# Automated Version Management and Release System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [cmd/fabric/version.go](cmd/fabric/version.go)
- [cmd/generate_changelog/changelog.db](cmd/generate_changelog/changelog.db)
- [cmd/generate_changelog/internal/config/config.go](cmd/generate_changelog/internal/config/config.go)
- [cmd/generate_changelog/main.go](cmd/generate_changelog/main.go)
- [cmd/generate_changelog/util/token.go](cmd/generate_changelog/util/token.go)
- [docs/Automated-ChangeLog.md](docs/Automated-ChangeLog.md)
- [docs/Automated-Changelog-Usage.md](docs/Automated-Changelog-Usage.md)
- [nix/pkgs/fabric/gomod2nix.toml](nix/pkgs/fabric/gomod2nix.toml)
- [nix/pkgs/fabric/version.nix](nix/pkgs/fabric/version.nix)

</details>



This page documents Fabric's automated versioning, changelog generation, and release publication pipeline [cmd/generate_changelog/changelog.db:4-43](), [.github/workflows/update-version-and-create-tag.yml:1-135](). This system coordinates multiple complex components—Git history walking (`git.Walker`), GitHub API integration (`github.Client`), SQLite-based cache management (`cache.Cache`), AI-powered summarization (`SummarizeVersionContent`), and multi-phase CI/CD workflows—to transform every merge into `main` into a versioned, documented, and published release without manual intervention [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]().

The system's complexity stems from:
- **Stateful cache synchronization** — A SQLite database (`changelog.db`) maintains version history, PR metadata, and commit mappings [cmd/generate_changelog/changelog.db:1-43]().
- **Two-phase PR workflow** — PRs are pre-processed via `--incoming-pr` into an `incoming/` directory, then aggregated during release via `--process-prs`, coordinating file system state with git operations [.github/workflows/update-version-and-create-tag.yml:92-97]().
- **Dual version source** — Version strings propagate from computed git tags through `cmd/fabric/version.go` (Go source) and `nix/pkgs/fabric/version.nix` (Nix package) [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]().
- **CI/CD Event Chaining** — A `repository_dispatch` pattern connects the version-bumping workflow to the binary release workflow [.github/workflows/release.yml:4-5]().

For detailed treatment of individual subsystems, see the child pages:
- [Version System Overview](#8.1) — Explain the multi-ecosystem version management (Go, Nix) and automatic patch increment workflow. Current version is `v1.4.567` [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]().
- [Changelog Generation Architecture](#8.2) — Document the `generate_changelog` tool architecture, CLI entrypoint and config, data collection strategies, and the dual-phase workflow (incoming vs. release).
- [Git History Processing](#8.3) — Explain the `git.Walker` component, commit parsing, version detection, and merge commit handling.
- [GitHub API Integration](#8.4) — Document GitHub API usage for PR data fetching (REST and GraphQL), token handling, rate limiting, and fork handling.
- [Changelog Caching System](#8.5) — Document the SQLite-based cache (`changelog.db`), its schema, and the incremental update strategy [cmd/generate_changelog/changelog.db:4-43]().
- [Incoming PR Workflow](#8.6) — Explain the pre-processing workflow for individual PRs (`--incoming-pr`), the `incoming/*.txt` file system, `commitAndPushIncoming`, and the `--closed-ok` flag.
- [Release Aggregation and AI Summarization](#8.7) — Document the `--process-prs` workflow, AI-powered summarization via `SummarizeVersionContent`, `unreleased_content_hash` deduplication, and release description updates.
- [CI/CD Workflows](#8.8) — Document the GitHub Actions workflows for version updates, tag creation, automated releases, and pattern artifact packaging [.github/workflows/update-version-and-create-tag.yml:1-135](), [.github/workflows/release.yml:1-57]().

Sources: [cmd/fabric/version.go:1-3](), [nix/pkgs/fabric/version.nix:1-1](), [cmd/generate_changelog/changelog.db:4-43](), [.github/workflows/update-version-and-create-tag.yml:1-135]()

---

## End-to-End Release Pipeline

Every non-trivial push to `main` triggers a fully automated chain from version bump through binary publication. The `update-version-and-create-tag.yml` workflow handles versioning and changelog aggregation, dispatches an event that triggers `release.yml`, which runs GoReleaser and then updates the GitHub Release body via `ReleaseManager` [.github/workflows/update-version-and-create-tag.yml:127-135](), [.github/workflows/release.yml:1-57]().

Title: "Complete release pipeline: trigger path from PR merge through binary publication"
```mermaid
flowchart TD
    PRMERGE["PR_merged_to_main"]
    VERSIONWF["update-version-and-create-tag.yml"]
    CHECKOUT["actions/checkout@v6"]
    GITCONFIG["git_config_user.name/email"]
    GETTAG["git_tag_sort"]
    INCRPATCH["Increment_patch_version"]
    WRITEVGO["Update_cmd/fabric/version.go"]
    WRITEVNIX["Update_nix/pkgs/fabric/version.nix"]
    CHANGELOGCMD["go_run_generate_changelog"]
    GITCOMMIT["git_commit_chore"]
    GITTAG["git_tag_vX.Y.Z"]
    DISPATCH["curl_repository_dispatch"]
    RELEASEWF["release.yml"]
    GORELEASER["goreleaser_release"]
    LDFLAGS["ldflags_embed"]
    GHRELEASE["GitHub_Release_created"]
    UPDATEDESC["update_release_description"]
    GHRELEASEBODY["GitHub_Release_body_updated"]

    PRMERGE --> VERSIONWF
    VERSIONWF --> CHECKOUT
    CHECKOUT --> GITCONFIG
    GITCONFIG --> GETTAG
    GETTAG --> INCRPATCH
    INCRPATCH --> WRITEVGO
    INCRPATCH --> WRITEVNIX
    WRITEVGO --> CHANGELOGCMD
    WRITEVNIX --> CHANGELOGCMD
    CHANGELOGCMD --> GITCOMMIT
    GITCOMMIT --> GITTAG
    GITTAG --> DISPATCH
    DISPATCH --> RELEASEWF
    RELEASEWF --> GORELEASER
    GORELEASER --> LDFLAGS
    LDFLAGS --> GHRELEASE
    GHRELEASE --> UPDATEDESC
    UPDATEDESC --> GHRELEASEBODY
```

Sources: [.github/workflows/update-version-and-create-tag.yml:31-135](), [.github/workflows/release.yml:30-57](), [cmd/fabric/version.go:3-3](), [nix/pkgs/fabric/version.nix:1-1]()

---

## Version String Propagation

The canonical version string is computed from the latest git tag by incrementing its patch component [.github/workflows/update-version-and-create-tag.yml:57-73](). It is then written to two files by the version bump workflow and embedded in the compiled binary by GoReleaser at link time [.goreleaser.yaml:20-26](). The current project version is defined in `cmd/fabric/version.go` as `v1.4.567` [cmd/fabric/version.go:3-3]() and in `nix/pkgs/fabric/version.nix` [nix/pkgs/fabric/version.nix:1-1](). For details, see [Version System Overview](#8.1).

Title: "Version string flow from git tag to binary and Nix package"
```mermaid
flowchart LR
    CALCTAG["Computed_new_tag_vX.Y.Z"]
    VERSIONGO["cmd/fabric/version.go"]
    VERSIONNIX["nix/pkgs/fabric/version.nix"]
    LDFLAGS[".goreleaser.yaml_ldflags"]
    BINARY["fabric_binary"]
    NIXPKG["Nix_package_flake.nix"]

    CALCTAG --> VERSIONGO
    CALCTAG --> VERSIONNIX
    VERSIONGO --> LDFLAGS
    LDFLAGS --> BINARY
    VERSIONNIX --> NIXPKG
```

The GoReleaser `ldflags` embed version metadata into the binary:

| ldflag variable | GoReleaser template value [.goreleaser.yaml:20-26]() |
|---|---|
| `main.version` | `{{.Version}}` |
| `main.commit` | `{{.ShortCommit}}` |
| `main.date` | `{{.Date}}` |
| `main.tag` | `{{.Tag}}` |

Sources: [cmd/fabric/version.go:1-3](), [nix/pkgs/fabric/version.nix:1-1](), [.goreleaser.yaml:20-26]()

---

## The `generate_changelog` Tool

`cmd/generate_changelog` is a standalone CLI utility defined in `cmd/generate_changelog` that runs in multiple modes during release operations [.github/workflows/update-version-and-create-tag.yml:96](). It manages the local `CHANGELOG.md` file by prepending new version blocks and managing the SQLite cache (`changelog.db`) [cmd/generate_changelog/changelog.db:4-43](). For details on its architecture and operating modes, see [Changelog Generation Architecture](#8.2), [Incoming PR Workflow](#8.6), and [Release Aggregation and AI Summarization](#8.7).

Sources: [cmd/generate_changelog/changelog.db:4-43](), [.github/workflows/update-version-and-create-tag.yml:96]()

---

## Code Entity Space to System Architecture

This diagram maps specific code components to their roles within the automated release architecture, bridging natural language spaces to code entities.

Title: "Code Entity Space to System Architecture"
```mermaid
flowchart TD
    subgraph GitGitHubInteraction["Git and GitHub Interaction"]
        GitWalker["git.Walker"]
        GitHubClient["github.Client"]
    end

    subgraph ChangelogGenerationCore["Changelog Generation Core"]
        Generator["changelog.Generator"]
        Cache["cache.Cache"]
        Config["config.Config"]
    end

    subgraph AIReleaseManagement["AI and Release Management"]
        SummarizeVersionContent["changelog.SummarizeVersionContent"]
        ReleaseManager["changelog.ReleaseManager"]
    end

    Config --> Generator
    GitWalker --> Generator
    GitHubClient --> Generator
    Cache --> Generator
    SummarizeVersionContent --> Generator
    Generator --> ReleaseManager
```

Sources: [cmd/generate_changelog/changelog.db:4-43]()

---

## GitHub Actions Workflows Orchestration

Three primary GitHub Actions workflows coordinate to implement the automated release pipeline. For comprehensive configuration details, see [CI/CD Workflows](#8.8).

| Workflow | File | Trigger condition | Concurrency |
|---|---|---|---|
| Version Bump & Tag | `.github/workflows/update-version-and-create-tag.yml` | `push` to `main` (path-filtered) [.github/workflows/update-version-and-create-tag.yml:4-15]() | `group: version-update` [.github/workflows/update-version-and-create-tag.yml:20-22]() |
| Go Release | `.github/workflows/release.yml` | `repository_dispatch` or `v*` tag push [.github/workflows/release.yml:3-8]() | Default |
| Go Build (CI) | `.github/workflows/ci.yml` | `push` or `pull_request` to `main` [.github/workflows/ci.yml:3-10]() | Default |
| Patterns Artifact | `.github/workflows/patterns.yaml` | `push` to `data/patterns/**` [.github/workflows/patterns.yaml:3-6]() | Default |

Sources: [.github/workflows/update-version-and-create-tag.yml:1-23](), [.github/workflows/release.yml:1-10](), [.github/workflows/ci.yml:1-15](), [.github/workflows/patterns.yaml:1-8]()

---

