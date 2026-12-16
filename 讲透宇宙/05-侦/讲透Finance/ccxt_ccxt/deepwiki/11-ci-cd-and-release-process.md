<!-- source: DeepWiki mcp.deepwiki.com · repo ccxt/ccxt · page 11 CI/CD and Release Process · fetched 2026-11-12 -->

# CI/CD and Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cs.yml](.github/workflows/cs.yml)
- [.github/workflows/docs-fumadocs.yml](.github/workflows/docs-fumadocs.yml)
- [.github/workflows/go-app.yml](.github/workflows/go-app.yml)
- [.github/workflows/java.yml](.github/workflows/java.yml)
- [.github/workflows/js.yml](.github/workflows/js.yml)
- [.github/workflows/php.yml](.github/workflows/php.yml)
- [.github/workflows/post-release.yml](.github/workflows/post-release.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-js-only.yml](.github/workflows/release-js-only.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [build/utils/check_entry_point_imports.sh](build/utils/check_entry_point_imports.sh)
- [docs/website/README.md](docs/website/README.md)
- [docs/website/next.config.mjs](docs/website/next.config.mjs)

</details>



## Purpose and Scope

This document describes the continuous integration, continuous deployment (CI/CD), and release workflow for CCXT. It covers the automated build pipeline, testing execution, deployment logic, and multi-language package publication via GitHub Actions. For details about the testing framework itself, see [Testing Framework](#10). For information about the build system and transpilation, see [Build System](#9).

---

## CI/CD Architecture Overview

CCXT uses GitHub Actions for continuous integration and deployment. The system consists of parallel language-specific workflows for continuous testing, plus manual release workflows for publishing packages to multiple registries.

### GitHub Actions Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMaster["Push to master"]
        PullRequest["Pull Request"]
        ManualDispatch["workflow_dispatch"]
    end
    
    subgraph "Parallel Language Workflows"
        JSWorkflow["js.yml<br/>JavaScript/TypeScript"]
        PythonWorkflow["python.yml<br/>Python"]
        PHPWorkflow["php.yml<br/>PHP"]
        CSWorkflow["cs.yml<br/>C#"]
        GOWorkflow["go-app.yml<br/>Go"]
        JavaWorkflow["java.yml<br/>Java"]
    end
    
    subgraph "Workflow Stages (per language)"
        FileDetection["init_actions.sh<br/>Detect changed files"]
        TranspileBuild["Transpile & Build<br/>Language-specific"]
        StaticTests["Static Tests<br/>Lint, syntax, unit"]
        ArtifactUpload["Upload Artifacts<br/>shared_env + files"]
        LiveTests["Live Tests Job<br/>REST + WebSocket"]
    end
    
    subgraph "Master Branch Only"
        AutoCommit["Auto-commit generated<br/>code back to master"]
        WikiUpdate["Push to ccxt.wiki<br/>repository"]
    end
    
    subgraph "Release Workflows"
        ReleaseManual["release.yml<br/>Full Release"]
        ReleaseJS["release-js-only.yml<br/>JS Patch"]
        VersionBump["smart-bump.sh<br/>Determine version"]
        MultiPublish["Publish: npm, PyPI,<br/>NuGet, Go, Java"]
    end
    
    PushMaster --> JSWorkflow
    PushMaster --> PythonWorkflow
    PushMaster --> PHPWorkflow
    PushMaster --> CSWorkflow
    PushMaster --> GOWorkflow
    PushMaster --> JavaWorkflow
    
    PullRequest --> JSWorkflow
    PullRequest --> PythonWorkflow
    PullRequest --> PHPWorkflow
    PullRequest --> CSWorkflow
    PullRequest --> GOWorkflow
    PullRequest --> JavaWorkflow
    
    JSWorkflow --> FileDetection
    PythonWorkflow --> FileDetection
    PHPWorkflow --> FileDetection
    CSWorkflow --> FileDetection
    GOWorkflow --> FileDetection
    JavaWorkflow --> FileDetection
    
    FileDetection --> TranspileBuild
    TranspileBuild --> StaticTests
    StaticTests --> ArtifactUpload
    ArtifactUpload --> LiveTests
    
    LiveTests --> |master only| AutoCommit
    AutoCommit --> |js.yml only| WikiUpdate
    
    ManualDispatch --> ReleaseManual
    ManualDispatch --> ReleaseJS
    ReleaseManual --> VersionBump
    VersionBump --> MultiPublish
```

**Key Design Principles:**
- **Parallel Execution**: Workflows run simultaneously for each push/PR to provide rapid feedback across all supported runtimes.
- **Intelligent Test Scoping**: Uses `init_actions.sh` to detect modified files. Changes to core files trigger full tests; changes to individual exchanges test only those exchanges.
- **Automated Commits**: On the `master` branch, workflows auto-commit transpiled code (e.g., `js/`, `python/`, `php/`, `cs/`, `go/`, `java/`) back to the repository.
- **Manual Release**: Package publication is gated behind `workflow_dispatch` and restricted to specific maintainers `["kroitor", "frosty00", "carlosmiei"]` [ .github/workflows/release.yml:20 ]().

**Sources:** [.github/workflows/js.yml:7-12](), [.github/workflows/python.yml:7-12](), [.github/workflows/release.yml:4-20](), [.github/workflows/go-app.yml:3-8](), [.github/workflows/java.yml:7-12]()

---

## Workflow Execution Flow

### Workflow Trigger and Commit Filtering

Each language workflow filters commits to prevent infinite loops (where an automated commit triggers another build) and to skip builds for documentation-only changes.

**Commit Filter Implementation:**
Each workflow includes a conditional check in the job definition:
[ .github/workflows/js.yml:24 ]()
```yaml
if: ${{ !startsWith(github.event.head_commit.message, 'Update changelog for') && 
        !startsWith(github.event.head_commit.message, '[Automated changes]') && 
        !contains(github.event.head_commit.message, 'Merge branch ''master'' of https://github.com/ccxt/ccxt') }}
```

**Sources:** [.github/workflows/js.yml:24](), [.github/workflows/python.yml:24](), [.github/workflows/php.yml:24](), [.github/workflows/cs.yml:24](), [.github/workflows/go-app.yml:20](), [.github/workflows/java.yml:24]()

### File Change Detection and Scoping

The `init_actions.sh` script analyzes git diffs to determine the scope of the build.

```mermaid
graph TB
    InitScript["build/utils/init_actions.sh"]
    
    GitDiff["git diff --name-only<br/>HEAD^1 HEAD"]
    
    ImportantCheck{"Core files changed?<br/>(ts/, build/, etc)"}
    
    FullTest["env.important_modified = true"]
    TargetedTest["env.important_modified = false"]
    
    SetExchanges["Set env.rest_files<br/>Set env.ws_files"]
    
    InitScript --> GitDiff
    GitDiff --> ImportantCheck
    ImportantCheck --> |Yes| FullTest
    ImportantCheck --> |No| TargetedTest
    TargetedTest --> SetExchanges
```

**Sources:** [.github/workflows/js.yml:70](), [.github/workflows/python.yml:61](), [.github/workflows/php.yml:69](), [.github/workflows/cs.yml:56](), [.github/workflows/go-app.yml:44](), [.github/workflows/java.yml:58]()

---

## Language-Specific CI Workflows

Each language has a dedicated workflow that follows a standard pattern: Setup -> Transpile -> Static Tests -> Upload Artifacts -> Live Tests.

### Parallel CI Details

| Workflow | Primary Runtime | Transpilation Command | Artifacts |
|----------|-----------------|-----------------------|-----------|
| `js.yml` | Node.js 22 | `npm run pre-transpile-js` | `js-files` |
| `python.yml` | Python 3.12 | `npm run force-transpile-fast-py` | `python-files` |
| `php.yml` | PHP 8.5 | `npm run force-transpile-fast-php` | `php-files` |
| `cs.yml` | .NET 10.0 | `npm run force-transpileCS` | `cs-files` |
| `go-app.yml`| Go (latest) | `tsx build/goTranspiler.ts` | `go-files` |
| `java.yml` | JDK 21 | `npm run force-transpileJava` | `java-files` |

For detailed documentation of each language's specific CI steps, see [Language-Specific CI Workflows](#11.2).

**Sources:** [.github/workflows/js.yml:62-89](), [.github/workflows/python.yml:49-66](), [.github/workflows/php.yml:57-74](), [.github/workflows/cs.yml:49-61](), [.github/workflows/go-app.yml:39-53](), [.github/workflows/java.yml:50-63]()

---

## Automated Code Commits

On the `master` branch, CI workflows are responsible for keeping the transpiled code in sync with the TypeScript source. If a push to `master` contains TypeScript changes, the JS, Python, PHP, C#, Go, and Java workflows will:
1. Transpile the code to their respective target language.
2. Commit the changes with the prefix `[Automated changes]`.
3. Push back to `master`.

For details on this process, see [Automated Code Commits](#11.3).

**Sources:** [.github/workflows/js.yml:184-210](), [.github/workflows/python.yml:154-187](), [.github/workflows/php.yml:163-196](), [.github/workflows/cs.yml:156-189](), [.github/workflows/go-app.yml:199-232](), [.github/workflows/java.yml:148-181]()

---

## Release Workflow

The release process is manual and manages versioning and publication across all supported registries simultaneously.

### Release Workflow Stages

```mermaid
graph TD
    Trigger["Manual Trigger<br/>(release.yml)"]
    Setup["Setup all runtimes<br/>(Node, Py, PHP, .NET, Java)"]
    Tests["Run comprehensive tests<br/>(Base, Request, Response, Freshness)"]
    Bump["smart-bump.sh<br/>Determine new version"]
    Tag["Git Tag & Release<br/>(go/v4/version and version)"]
    Deploy["Simultaneous Deploy"]
    
    Deploy --> NPM["npm publish"]
    Deploy --> PyPI["PyPI (twine)"]
    Deploy --> NuGet["NuGet (.NET push)"]
    Deploy --> Java["Maven Central / Sonatype"]
    Deploy --> Go["Go Proxy update (via tag)"]
    
    Trigger --> Setup --> Tests --> Bump --> Tag --> Deploy
```

**Key Release Actions:**
- **Version Bumping**: Uses `build/smart-bump.sh` to determine the next version based on commit history [ .github/workflows/release.yml:99 ]().
- **Tagging**: Creates both a standard version tag and a Go-specific tag (e.g., `go/${VERSION}`) [ .github/workflows/release.yml:177-181 ]().
- **Deployment**: Publishes to npm, PyPI [ .github/workflows/release.yml:187 ](), NuGet, and updates the Go proxy.
- **Release Notes**: Automatically generated via `gh release create` [ .github/workflows/release.yml:184 ]().

For details on the manual steps and criteria, see [Release Workflow](#11.4). For information on specific deployment targets, see [Package Deployment Targets](#11.5).

**Sources:** [.github/workflows/release.yml:1-200](), [.github/workflows/release-js-only.yml:1-53]()

---

## Documentation Deployment

The documentation site (docs.ccxt.com) is built using Fumadocs and deployed as a Docker container.

**Deployment Trigger:**
- On published releases [ .github/workflows/docs-fumadocs.yml:15 ]().
- On manual dispatch [ .github/workflows/docs-fumadocs.yml:32 ]().
- On master pushes affecting `docs/website/**` or build scripts [ .github/workflows/docs-fumadocs.yml:29-31 ]().

**Wiki Mirroring:**
The workflow mirrors `wiki/*.md` to the `ccxt/ccxt.wiki` repository to ensure the GitHub Wiki and the docs site stay in sync [ .github/workflows/docs-fumadocs.yml:47-83 ]().

**Sources:** [.github/workflows/docs-fumadocs.yml:1-150]()

---

## Legacy CI Systems

CCXT previously used Travis CI for its build pipeline. While the project has migrated to GitHub Actions, the legacy configurations are maintained for historical reference.

For details, see [Legacy CI Systems](#11.6).

**Sources:** [.github/workflows/release.yml:112-113]() (Cleanup tasks).

---

