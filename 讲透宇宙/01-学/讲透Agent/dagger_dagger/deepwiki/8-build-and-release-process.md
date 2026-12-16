<!-- source: DeepWiki mcp.deepwiki.com · repo dagger/dagger · page 8 Build and Release Process · fetched 2026-11-13 -->

# Build and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/call/action.yml](.github/actions/call/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/graphql-inspector.yml](.github/graphql-inspector.yml)
- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [RELEASING.md](RELEASING.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [sdk/go/go.mod](sdk/go/go.mod)
- [sdk/go/go.sum](sdk/go/go.sum)

</details>



This page provides a high-level overview of Dagger's development workflow, CI/CD pipelines, and multi-artifact release process. Dagger uses its own engine and module system to build, test, and release itself, demonstrating dogfooding across all components.

For details, see [Dependency Management](#8.1), [Release Workflow](#8.2), [CI/CD Pipeline](#8.3), [Multi-Platform Publishing](#8.4), [Development Workflow](#8.5), and [Reusable Dagger Modules](#8.6).

Sources: [RELEASING.md:1-5](), [.github/actions/call/action.yml:1-46]()

## Overview of Release Architecture

The release process relies on a combination of GitHub Actions workflows, Dagger module calls, and external registries. The entry point for publishing is `.github/workflows/publish.yml`, which invokes the Dagger `release publish` function via the `.github/actions/call` composite action.

```mermaid
flowchart TD
    A["git tag vX.Y.Z"] --> B["publish.yml [.github/workflows/publish.yml:3-5]"]
    B --> C["actions/call [.github/actions/call/action.yml:45-101]"]
    C --> D["dagger call release publish [.github/workflows/publish.yml:46-73]"]
    D --> E["GHCR / Registries [.github/workflows/publish.yml:55-88]"]
    
    subgraph CodeEntitySpace ["Code Entity Space"]
        B
        C
        D
        E
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A
    end

    classDef default stroke:#000,fill:#fff;
```
Sources: [.github/workflows/publish.yml:1-77](), [.github/actions/call/action.yml:1-104]()

---

## 8.1 Dependency Management

Dagger manages project dependencies using standard Go module files (`go.mod` and `go.sum`) at the repository root and within SDK directories like `sdk/go/go.mod`. 
- **Workspace Replacement**: The root `go.mod` utilizes `replace` directives to map local SDK packages and engine sub-packages (e.g., `dagger.io/dagger => ./sdk/go` and `github.com/dagger/dagger/engine/distconsts => ./engine/distconsts`) [go.mod:10-13]().
- **Dependabot Automation**: Dependabot configurations in [.github/dependabot.yml:1-33]() group updates across Go, npm, pip, maven, and Docker ecosystems while excluding sensitive core packages.

For details, see [Dependency Management](#8.1).

Sources: [go.mod:1-13](), [sdk/go/go.mod:1-11](), [.github/dependabot.yml:1-33]()

---

## 8.2 Release Workflow

Releasing Dagger follows a disciplined sequence documented in `RELEASING.md`. 
- **Version Determination**: Release versions are pinned and tracked in `internal/version/VERSION` [RELEASING.md:150-153]().
- **Changelog Generation**: Maintainers utilize `changie` to aggregate changelogs and prepare release notes.
- **Tagging & PRs**: Once version bumps are merged into the release branch, a git tag (`vX.Y.Z`) matching `internal/version/VERSION` is pushed to trigger publishing [.github/workflows/publish.yml:36-45]().

For details, see [Release Workflow](#8.2).

Sources: [RELEASING.md:1-20](), [RELEASING.md:150-153](), [.github/workflows/publish.yml:36-45]()

---

## 8.3 CI/CD Pipeline

Continuous integration and publishing orchestration are defined via GitHub Actions workflows.
- **Publish Orchestration**: The primary publication pipeline is hosted in [.github/workflows/publish.yml:1-77]() and ensures artifact consistency by guarding against version mismatches [.github/workflows/publish.yml:36-45]().
- **Reusable Action Wrapper**: Workflows invoke Dagger commands using the composite action defined in [.github/actions/call/action.yml:1-104](), ensuring consistent CLI installation and environment injection.

```mermaid
flowchart TD
    A["push.workflow [.github/workflows/publish.yml:3-5]"] --> B["version.guard [.github/workflows/publish.yml:36-45]"]
    B --> C["action.call [.github/actions/call/action.yml:93-101]"]
    C --> D["dagger.cli.run"]

    subgraph CodeEntitySpace ["Code Entity Space"]
        A
        B
        C
        D
    end

    classDef default stroke:#000,fill:#fff;
```
For details, see [CI/CD Pipeline](#8.3).

Sources: [.github/workflows/publish.yml:1-77](), [.github/actions/call/action.yml:93-104]()

---

## 8.4 Multi-Platform Publishing

Dagger publishes multiple artifacts simultaneously during a release:
- **Container Registry**: Engine images are published to GitHub Container Registry (`ghcr.io/dagger/engine`) and mirrored to `registry.dagger.io/engine` [.github/workflows/publish.yml:55-57]().
- **Package Registries**: SDK packages are shipped to PyPI, npm, crates.io, Packagist, Hex, and Maven Central [.github/workflows/publish.yml:61-64]().
- **Binaries & Assets**: CLI binaries are built for multiple platforms and pushed to S3/CloudFront storage [.github/workflows/publish.yml:65-71]().

For details, see [Multi-Platform Publishing](#8.4).

Sources: [.github/workflows/publish.yml:55-71]()

---

## 8.5 Development Workflow

Contributing to Dagger involves local toolchains, developer scripts, and workflow verification:
- **Local Engine Execution**: Contributors run development engines and use scripts under `hack/` to validate changes.
- **CI Action Testing**: Local pipeline steps can be executed via `.github/actions/call` to replicate CI behavior locally [.github/actions/call/action.yml:1-104]().

For details, see [Development Workflow](#8.5).

Sources: [.github/actions/call/action.yml:1-104]()

---

## 8.6 Reusable Dagger Modules

Dagger encapsulates release and CI logic into public reusable modules (such as `git-releaser`, `gha`, and `daggerverse`) located in the root `modules/` directory. These modules expose typed Dagger functions that handle code generation, workflow template rendering, and metric collection.

For details, see [Reusable Dagger Modules](#8.6).

Sources: [RELEASING.md:1-5]()

---

