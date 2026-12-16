<!-- source: DeepWiki mcp.deepwiki.com · repo goretk/redress · page 4 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/gore.yml](.github/workflows/gore.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [Makefile](Makefile)

</details>



This page orients contributors to the developer-facing infrastructure of `redress`: how to build the project, how CI/CD pipelines operate, and how to set up a local development environment. Detailed coverage of each topic is split into sub-pages:

- **Build system** (targets, cross-compilation, version injection): see [Build System](#4.1)
- **CI/CD pipelines** (GitHub Actions workflows): see [CI/CD Pipelines](#4.2)
- **Dev container configuration**: see [Development Environment](#4.3)

For background on what `redress` does and how it is structured, see [Overview](#1) and [Architecture](#1.1).

---

## Repository Layout for Contributors

The files most relevant to contributors beyond the application source are:

| File / Directory | Purpose |
|---|---|
| `Makefile` | All build targets: per-platform binaries, release archives, clean |
| `.github/workflows/build.yml` | CI triggered on push to `master`/`develop` and on tags |
| `.github/workflows/gore.yml` | Daily automated `gore` dependency update with auto-release |
| `.github/workflows/release.yml` | Manual draft release creation |
| `.devcontainer/` | VS Code Dev Container / GitHub Codespaces configuration |
| `go.mod` / `go.sum` | Module dependencies managed by Go modules |
| `LICENSE` | GNU Affero General Public License v3 |

Sources: [Makefile:1-116](), [.github/workflows/build.yml:1-34](), [.github/workflows/gore.yml:1-46]()

---

## Developer Workflow Overview

The diagram below maps the main developer activities to the concrete files and `make` targets that implement them.

**Diagram: Developer workflow mapped to infrastructure files**

```mermaid
flowchart TD
    Dev["Developer"]

    subgraph local["Local Machine"]
        DevContainer[".devcontainer/\n(Go 1.23 Debian Bullseye)"]
        MakefileNode["Makefile"]
        MakeTargets["make linux\nmake windows\nmake macos\nmake build\nmake release\nmake clean"]
    end

    subgraph ci["GitHub Actions"]
        BuildWF[".github/workflows/build.yml\n(CI on push/tag)"]
        GoreWF[".github/workflows/gore.yml\n(daily gore update)"]
        ReleaseWF[".github/workflows/release.yml\n(manual draft release)"]
    end

    subgraph artifacts["Artifacts"]
        DistDir["dist/\n(release archives)"]
        GHRelease["GitHub Release\n(uploaded on tag push)"]
    end

    Dev -->|"opens in container"| DevContainer
    Dev -->|"runs"| MakefileNode
    MakefileNode --> MakeTargets
    MakeTargets -->|"make release"| DistDir

    BuildWF -->|"runs make release"| DistDir
    BuildWF -->|"on tag: gh release create"| GHRelease
    GoreWF -->|"go get gore@latest\nmake release\ngh release create"| GHRelease
    ReleaseWF -->|"creates draft release"| GHRelease

    Dev -->|"pushes to master/develop/tag"| BuildWF
    Dev -->|"triggers manually"| ReleaseWF
```

Sources: [Makefile:1-116](), [.github/workflows/build.yml:1-34](), [.github/workflows/gore.yml:1-46]()

---

## Version String Injection

At compile time, three variables in `main` are populated via linker `-X` flags. These are computed by the `Makefile` and passed through `BUILD_OPTS`.

**Diagram: Version variable injection at build time**

```mermaid
flowchart LR
    GitDescribe["git describe --tags\n(or git rev-list -1 HEAD)"]
    GoMod["go.mod\n(goretk/gore version line)"]
    GoVersion["go version\n(runtime version string)"]

    subgraph Makefile["Makefile (LDEXTRA)"]
        LDX1["-X main.redressVersion"]
        LDX2["-X main.goreVersion"]
        LDX3["-X main.compilerVersion"]
    end

    subgraph Binary["compiled redress binary"]
        V1["main.redressVersion"]
        V2["main.goreVersion"]
        V3["main.compilerVersion"]
    end

    GitDescribe --> LDX1
    GoMod --> LDX2
    GoVersion --> LDX3

    LDX1 --> V1
    LDX2 --> V2
    LDX3 --> V3
```

The relevant `Makefile` lines are [Makefile:11-14]().

The `-s -w` strip flags and `-trimpath` are applied alongside these via `BUILD_OPTS` at [Makefile:27]().

---

## Automated `gore` Dependency Updates

The `gore.yml` workflow runs daily and automatically bumps the patch version of `redress` when a new `gore` release is detected. The logic is:

1. Run `go get -u github.com/goretk/gore@latest && go mod tidy`.
2. Check `git status --porcelain` — if `go.mod` or `go.sum` changed, a new release is warranted.
3. Commit the updated module files, increment the patch segment of the latest tag, push the new tag, and run `make release`.
4. Call `gh release create` with the new tag and all archives from `dist/`.

If no update is detected, the workflow prints a notice and exits cleanly. See [.github/workflows/gore.yml:32-46]() for the shell logic.

---

## Sub-pages

| Section | Title | What it covers |
|---|---|---|
| [4.1](#4.1) | Build System | `Makefile` targets, cross-compilation, staging layout under `build/`, final archives under `dist/` |
| [4.2](#4.2) | CI/CD Pipelines | All three GitHub Actions workflows in detail |
| [4.3](#4.3) | Development Environment | Dev container base image, VS Code / Codespaces setup, available tooling |

---

