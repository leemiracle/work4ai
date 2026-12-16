<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 2 Building and CI/CD · fetched 2026-11-16 -->

# Building and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitignore](.gitignore)
- [Diz.App.Winforms/build/TidyPublishDir.targets](Diz.App.Winforms/build/TidyPublishDir.targets)
- [Diz.App.Winforms/dist/docs/HELP.md](Diz.App.Winforms/dist/docs/HELP.md)
- [Diz.App.Winforms/dist/docs/hardware_registers.csv](Diz.App.Winforms/dist/docs/hardware_registers.csv)
- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)
- [README.md](README.md)

</details>



This page covers how to build DiztinGUIsh from source, run its test suite, and how the GitHub Actions pipeline automates building, versioning, testing, publishing, and releasing. It also documents the `TidyPublishDir` MSBuild target that cleans up the publish output directory.

For an overview of how the solution projects relate to each other, see [Solution Structure](#1.1). For details on the test suite itself, see [Testing](#11).

---

## Prerequisites

| Requirement | Value |
|---|---|
| .NET SDK | 9.0.x |
| Target platform (publish) | `win-x64` |
| NuGet restore mode | `--locked-mode` (requires `packages.lock.json`) |
| Build configuration | `Release` |

All `.csproj` files set `RestorePackagesWithLockFile=true`, which means the lock file is authoritative during restore. This is enforced in CI via `dotnet restore --locked-mode`.

Sources: [Diz.Core/Diz.Core.csproj:1-46](), [Diz.Test/Diz.Test.csproj:1-94]()

---

## Local Build Steps

The following commands replicate what CI does, in order:

```
dotnet restore --locked-mode
dotnet build --no-restore --configuration Release
dotnet test --no-build --configuration Release
dotnet publish -c Release -r win-x64 --self-contained true \
  /p:PublishProfile=FolderProfile \
  /p:PublishSingleFile=true \
  /p:IncludeNativeLibrariesForSelfExtract=true \
  .\Diz.App.Winforms
```

The publish command targets only `Diz.App.Winforms` and produces a **self-contained**, **single-file** executable for `win-x64`. Native libraries are bundled inline (`IncludeNativeLibrariesForSelfExtract=true`), so no separate runtime installation is required on the target machine.

The publish output lands at:

```
Diz.App.Winforms\bin\Release\net9.0-windows\publish\
```

Sources: [.github/workflows/dotnet.yml:89-100]()

---

## GitHub Actions Workflow

The workflow file is [.github/workflows/dotnet.yml:1-119](). It runs on every `push` and `pull_request` event, on a `windows-latest` runner.

### Workflow Step Diagram

**GitHub Actions Workflow: `Build App`**

```mermaid
flowchart TD
  A["Inject slug/short variables\n(github-slug-action@v3.x)"] --> B["Get current date\n(id: date)"]
  B --> C["Set version string\n(id: ver)"]
  C --> D["Print version"]
  D --> E["Checkout\n(submodules: recursive, fetch-depth: 0)"]
  E --> F{"github.ref == refs/heads/release\nAND event == push?"}
  F -- "yes" --> G["Auto-bump patch version\nand push new git tag"]
  F -- "no" --> H["Setup dotnet 9.0.x"]
  G --> H
  H --> I["dotnet restore --locked-mode"]
  I --> J["dotnet build --no-restore --configuration Release"]
  J --> K["dotnet test --no-build --configuration Release"]
  K --> L["dotnet publish -c Release -r win-x64\n--self-contained true /p:PublishSingleFile=true"]
  L --> M["vimtor/action-zip@v1.2\nZip publish output"]
  M --> N["actions/upload-artifact@v4\nUpload zip as artifact"]
  N --> O{"startsWith(github.ref,\n'refs/tags/')"}
  O -- "yes" --> P["softprops/action-gh-release@v1\nCreate GitHub Release"]
  O -- "no" --> Q["Done"]
  P --> Q
```

Sources: [.github/workflows/dotnet.yml:1-119]()

---

### Version String Generation

The version string is composed in two steps and used as the artifact and release file name.

**Step 1 — date** (`id: date`):

```
$(date +'%Y-%m-%d')
```

**Step 2 — ver** (`id: ver`):

```
DiztinGUIsh-{date}--{GITHUB_REF_SLUG}-{GITHUB_SHA_SHORT}-{owner}
```

The `{owner}` segment is `official` when the repository owner is `isofrieze`; otherwise it is the actual `GITHUB_REPOSITORY_OWNER_PART_SLUG`. This distinguishes official releases from forks.

Example output: `DiztinGUIsh-2024-11-01--release-a1b2c3d-official`

Sources: [.github/workflows/dotnet.yml:12-24]()

---

### Automatic Version Tagging on `release` Branch

When a push is made to the `release` branch (not on PRs), the workflow runs a PowerShell script that:

1. Reads the most recent git tag via `git describe --tags --abbrev=0`. Defaults to `v0.0.0.0` if no tag exists.
2. Parses the tag into four components: `major.minor.patch.build`.
3. Increments **patch** by 1 and resets **build** to 0.
4. Creates and pushes the new tag (e.g. `v0.0.3.0` → `v0.0.4.0`).

The tag push then triggers the release step later in the same run (since `github.ref` will now match `refs/tags/...` for that tag-triggered run).

```mermaid
sequenceDiagram
  participant "dev" as "Developer"
  participant "GH" as "GitHub Actions"
  participant "repo" as "Git Repository"

  "dev"->>"repo": push to release branch
  "repo"->>"GH": trigger workflow (push event)
  "GH"->>"repo": git describe --tags --abbrev=0
  "repo"-->>"GH": v0.0.3.0
  "GH"->>"GH": increment patch -> v0.0.4.0
  "GH"->>"repo": git tag v0.0.4.0 && git push origin v0.0.4.0
  "repo"->>"GH": trigger workflow (tag push, refs/tags/v0.0.4.0)
  "GH"->>"GH": build, test, publish
  "GH"->>"GH": softprops/action-gh-release creates GitHub Release
```

Sources: [.github/workflows/dotnet.yml:32-70]()

---

### GitHub Release Creation

A GitHub Release is created **only** when `github.ref` starts with `refs/tags/`. This is satisfied when the auto-bump step above pushes a new tag, which re-triggers the workflow with a tag ref.

The release attaches `${{ steps.ver.outputs.ver }}.zip` — the zipped publish output — as a release asset.

| Condition | Action |
|---|---|
| Push to any branch (non-release) | Build, test, upload artifact only |
| Push to `release` branch | Also auto-bump tag; re-trigger creates release |
| Push of any tag | Build, test, publish, create GitHub Release |

Sources: [.github/workflows/dotnet.yml:113-119]()

---

### NuGet Restore

NuGet caching is **disabled** (commented out in the workflow). Every run restores from scratch using `dotnet restore --locked-mode`. The lock files (`packages.lock.json`) committed alongside each `.csproj` guarantee reproducible restores.

Sources: [.github/workflows/dotnet.yml:77-90]()

---

## TidyPublishDir MSBuild Target

After `dotnet publish` completes, an MSBuild target defined in [Diz.App.Winforms/build/TidyPublishDir.targets:1-79]() reorganizes the publish output directory to produce a cleaner distribution layout.

### Target Declaration

```xml
<Target Name="TidyPublishDir" AfterTargets="Publish">
```

It runs automatically after every `Publish` invocation. It errors immediately if `$(PublishDir)` is unset.

### Operations

**Directory variables defined:**

| Variable | Path |
|---|---|
| `$(LibOutDir)` | `$(PublishDir)lib\` |
| `$(DocsOutDir)` | `$(PublishDir)docs\` |
| `$(NewExeName)` | `DIZ.exe` |

**Active operations, in order:**

| Operation | Source | Destination |
|---|---|---|
| Copy static dist files | `dist\**\*.*` | `$(PublishDir){recursive dir}` |
| Create `docs\` directory | — | `$(DocsOutDir)` |
| Copy markdown files | `..\README.md`, `..\LICENSE.md` | `$(DocsOutDir)` |
| Rename executable | `$(PublishDir)$(ProjectName).exe` | `$(PublishDir)DIZ.exe` |
| Delete `.pdb` files | `$(PublishDir)**\*.pdb` | — |
| Delete `.config` files | `$(PublishDir)**\*.config` | — |
| Remove empty directories | Any empty directory under `$(PublishDir)` | — |

> **Note:** A `<Move>` step that would relocate `.dll` and `.xml` files into `lib\` is present in the file but commented out. It is noted as not yet working for .NET 5+ due to manifest resolution requirements. The `lib\` directory is defined but not actively populated in the current implementation.

Sources: [Diz.App.Winforms/build/TidyPublishDir.targets:1-79]()

### Publish Output Layout (after TidyPublishDir)

**Post-publish directory structure**

```mermaid
graph TD
  root["publish/"] --> exe["DIZ.exe\n(self-contained, single-file)"]
  root --> docs["docs/"]
  root --> dist["(static dist files from dist/**)"]
  docs --> readme["README.md"]
  docs --> license["LICENSE.md"]
```

Sources: [Diz.App.Winforms/build/TidyPublishDir.targets:15-77]()

---

## Test Execution

Tests run with:

```
dotnet test --no-build --configuration Release
```

The test project is `Diz.Test` (target framework `net9.0`), using **xunit** as the test runner. It references `Diz.Controllers`, `Diz.Core`, `Diz.LogWriter`, and `Diz.Cpu.65816`.

Key test dependencies declared in `Diz.Test.csproj`:

| Package | Role |
|---|---|
| `xunit` | Test framework |
| `xunit.runner.visualstudio` | IDE runner integration |
| `FluentAssertions` | Assertion library |
| `Moq` | Mocking framework |
| `LightInject` | IoC container (for integration tests) |
| `BenchmarkDotNet` | Performance benchmarks |

For details on what the tests cover, see [Testing](#11).

Sources: [Diz.Test/Diz.Test.csproj:1-94]()

---

## Workflow-to-Code Entity Map

**CI pipeline steps mapped to solution artifacts**

```mermaid
flowchart LR
  subgraph "CI Steps (.github/workflows/dotnet.yml)"
    restore["dotnet restore --locked-mode"]
    build["dotnet build --configuration Release"]
    test["dotnet test --configuration Release"]
    publish["dotnet publish\nDiz.App.Winforms"]
    zip["action-zip\nDiz.App.Winforms/bin/Release/net9.0-windows/publish/"]
    release["action-gh-release"]
  end

  subgraph "Solution Projects"
    winforms["Diz.App.Winforms\n(entry point)"]
    diztest["Diz.Test\n(xunit suite)"]
    lockfiles["packages.lock.json\n(per project)"]
  end

  subgraph "MSBuild Targets"
    tidy["TidyPublishDir.targets\n(AfterTargets=Publish)"]
  end

  restore --> lockfiles
  build --> winforms
  test --> diztest
  publish --> winforms
  publish --> tidy
  tidy --> zip
  zip --> release
```

Sources: [.github/workflows/dotnet.yml:1-119](), [Diz.App.Winforms/build/TidyPublishDir.targets:1-79](), [Diz.Test/Diz.Test.csproj:1-94]()

---

