<!-- source: DeepWiki mcp.deepwiki.com · repo openbin-ai/binny · page 8 Build, Release & Project Assets · fetched 2026-11-16 -->

# Build, Release & Project Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [go.mod](go.mod)
- [main.go](main.go)
- [scripts/release-local.sh](scripts/release-local.sh)

</details>



This page provides a high-level overview of the build tooling, packaging scripts, release pipelines, and project dependencies that power BINNY. BINNY is written in Go and structured around a rich terminal user interface (TUI) backed by the Bubble Tea framework [go.mod:6-8](). 

As a PARENT page, this section introduces the core components of build and asset management. For deeper technical specifics, refer to the child pages:
- For release automation and cross-compilation details, see [Release Pipeline](#8.1).
- For module requirements, external SDKs, and static assets, see [Dependencies & Assets](#8.2).

---

## Build & Release Architecture

The build process for BINNY transforms source code into statically linked binaries across multiple operating systems and architectures. Version information is injected at compile time via Go linker flags (`-ldflags`), updating the `version` variable defined in `main.go` [main.go:27-28](). Local releases and continuous integration workflows automate this cross-compilation, testing, and packaging process.

```mermaid
graph TD
    sub5["User Input / CI Trigger"] -->|Executes| sub6["scripts/release-local.sh"]
    sub6 -->|Runs| sub7["go test ./..."]
    sub6 -->|Builds binary| sub8["main.go"]
    sub8 -->|Injects version via ldflags| sub9["version variable"]
    sub6 -->|Packages tar.gz / zip| sub10["dist / Releases"]

    style sub5 fill:none,stroke:#000,stroke-width:2px
    style sub6 fill:none,stroke:#000,stroke-width:2px
    style sub7 fill:none,stroke:#000,stroke-width:2px
    style sub8 fill:none,stroke:#000,stroke-width:2px
    style sub9 fill:none,stroke:#000,stroke-width:2px
    style sub10 fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Build execution path mapping release scripts and linker flags to the binary output.*

Sources: `main.go:27-28`, `scripts/release-local.sh:1-30`

---

## Dependency Management & External Libraries

BINNY relies on modern Go modules (`go.mod`) for dependency management [go.mod:1-3](). The application architecture is heavily centered around the Charmbracelet ecosystem for its terminal user interface, utilizing `bubbletea` for the event loop model, `bubbles` for interactive components, and `lipgloss` for styling [go.mod:6-8]().

```mermaid
graph TD
    sub1["go.mod"] -->|Requires| sub2["github.com/charmbracelet/bubbletea"]
    sub1 -->|Requires| sub3["github.com/charmbracelet/bubbles"]
    sub1 -->|Requires| sub4["github.com/charmbracelet/lipgloss"]
    sub2 -->|Powers| sub5["main.go"]
    sub3 -->|Powers| sub5
    sub4 -->|Powers| sub5

    style sub1 fill:none,stroke:#000,stroke-width:2px
    style sub2 fill:none,stroke:#000,stroke-width:2px
    style sub3 fill:none,stroke:#000,stroke-width:2px
    style sub4 fill:none,stroke:#000,stroke-width:2px
    style sub5 fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Core dependency mapping from module configuration to the main entry point.*

Sources: `go.mod:1-28`, `main.go:18-25`

---

## Child Pages

- **[Release Pipeline](#8.1)**: Covers GitHub Actions release automation, local release scripting via `scripts/release-local.sh`, and GitHub release creation [scripts/release-local.sh:1-30]().
- **[Dependencies & Assets](#8.2)**: Covers `go.mod` and `go.sum` third-party packages, sandbox image definitions, and supplementary visual project assets.

---

