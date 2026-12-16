<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Release Process · fetched 2026-11-16 -->

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_pr.yml](.github/workflows/build_pr.yml)
- [.github/workflows/comment_pr.yml](.github/workflows/comment_pr.yml)
- [Directory.Build.props](Directory.Build.props)
- [build/Program.cs](build/Program.cs)

</details>



This document describes the release process for BepInEx, including build types, version numbering, distribution channels, and the automated workflows that publish builds to various platforms. This covers the final stages of the CI/CD pipeline where compiled distributions are packaged and deployed.

For information about the build system architecture and compilation process, see [Build System Architecture](#6.1.1). For details on CI/CD workflows and build automation, see [Build Workflows](#6.2.1).

## Build Types

BepInEx supports three distinct build types that determine versioning, distribution channels, and automation behavior:

Title: Build Type Classification and Distribution Mapping
```mermaid
graph LR
    subgraph "Build Type Classification"
        Trigger["Git Event"]
        
        IsMaster{"Branch == master<br/>Owner == BepInEx?"}
        IsTagged{"Is Tagged<br/>Commit?"}
        
        Release["Release Build<br/>Version: X.Y.Z"]
        BleedingEdge["BleedingEdge Build<br/>Version: X.Y.Z-be.N+hash"]
        Development["Development Build<br/>Version: X.Y.Z-dev+hash"]
    end
    
    subgraph "Distribution Targets"
        GHRelease["GitHub Releases<br/>Stable Versions"]
        BepisBuilds["builds.bepinex.dev<br/>BleedingEdge Builds"]
        GHActions["GitHub Actions<br/>Artifacts"]
    end
    
    Trigger --> IsMaster
    IsMaster -->|Yes| BleedingEdge
    IsMaster -->|No| Development
    
    IsTagged -->|Yes| Release
    
    Release --> GHRelease
    BleedingEdge --> BepisBuilds
    BleedingEdge --> GHActions
    Development --> GHActions
```
Sources: [build/Program.cs:27-34](), [build/Program.cs:94-100](), [.github/workflows/build.yml:17-21]()

### Release Builds

Release builds are created from tagged commits and represent stable, production-ready versions. These builds:

- Have no version suffix (e.g., `6.0.0`)
- Are manually triggered by creating a Git tag
- Are published to GitHub Releases
- Optionally published to NuGet if configured

The `ProjectBuildType.Release` enum value is set when the build system detects a tagged commit.

Sources: [build/Program.cs:27-34](), [build/Program.cs:96](), [build/Program.cs:105]()

### BleedingEdge Builds

BleedingEdge builds are automatically created from every push to the `master` branch in the official BepInEx repository. These builds:

- Include version suffix with build number: `6.0.0-be.601+a1b2c3d`
- Are automatically uploaded to `builds.bepinex.dev`
- Generate changelogs since the last successful build
- Trigger Discord notifications
- Are published to NuGet if API key is configured

The build ID starts at 600 (offset from GitHub Actions run numbers) and increments with each build.

Sources: [build/Program.cs:98](), [.github/workflows/build.yml:17-21](), [.github/workflows/build.yml:29]()

### Development Builds

Development builds are created from pushes to non-master branches and pull requests. These builds:

- Include version suffix: `6.0.0-dev+a1b2c3d`
- Are uploaded as GitHub Actions artifacts
- Do not trigger automatic deployment
- Are useful for testing feature branches

Sources: [build/Program.cs:97](), [build/Program.cs:102-107]()

## Version Numbering System

BepInEx uses semantic versioning with build metadata to uniquely identify each build:

| Build Type | Version Format | Example |
|------------|----------------|---------|
| Release | `{VersionPrefix}` | `6.0.0` |
| BleedingEdge | `{VersionPrefix}-be.{BuildId}+{ShortHash}` | `6.0.0-be.601+a1b2c3d` |
| Development | `{VersionPrefix}-dev+{ShortHash}` | `6.0.0-dev+a1b2c3d` |

The `VersionPrefix` is defined in [Directory.Build.props:3]() and represents the base semantic version (major.minor.patch). The build system constructs the full version in the `BuildPackageVersion` property:

Sources: [build/Program.cs:91](), [build/Program.cs:94-107](), [Directory.Build.props:3]()

## Distribution Channels

Title: Distribution Channels and Artifact Routing
```mermaid
graph TB
    subgraph "Build System Output"
        MakeDist["MakeDistTask<br/>Creates Distributions"]
        Publish["PublishTask<br/>Zips + Metadata"]
        PushNuGet["PushNuGetTask<br/>NuGet Publishing"]
    end
    
    subgraph "Artifact Structure"
        DistDir["bin/dist/<br/>Zip Files"]
        InfoJSON["info.json<br/>Metadata File"]
        NuGetPkgs["bin/NuGet/<br/>*.nupkg Files"]
    end
    
    subgraph "Distribution Channels"
        BepisBuildsServer["builds.bepinex.dev<br/>FTP Upload<br/>BleedingEdge Only"]
        GitHubReleases["GitHub Releases<br/>Tagged Releases"]
        NuGetOrg["nuget.bepinex.dev<br/>or NuGet.org"]
        GHArtifacts["GitHub Actions<br/>Artifacts API"]
        PRComments["nightly.link<br/>PR Download Links"]
    end
    
    MakeDist --> DistDir
    Publish --> InfoJSON
    PushNuGet --> NuGetPkgs
    
    DistDir -->|BleedingEdge| BepisBuildsServer
    DistDir -->|Release| GitHubReleases
    DistDir --> GHArtifacts
    InfoJSON --> BepisBuildsServer
    NuGetPkgs -->|Non-Dev| NuGetOrg
    
    GHArtifacts -->|PR Builds| PRComments
```
Sources: [.github/workflows/build.yml:43-49]()

### GitHub Releases

Stable releases (created from Git tags) are manually uploaded to GitHub Releases. The release includes:

- All platform-specific distribution zip files
- Release notes and changelog
- Tag-based version number

This channel is used for official, production-ready releases that users install manually.

Sources: [.github/workflows/build.yml:43-49]()

### BepisBuilds (builds.bepinex.dev)

BleedingEdge builds are automatically uploaded to `builds.bepinex.dev` via FTP. The upload includes:

- All distribution zip files
- `info.json` metadata file with build information
- Organized by build ID in directory structure: `/bepinex_be/artifacts/{BuildId}/`

The upload is performed using curl with FTP in the GitHub Actions workflow:

Sources: [.github/workflows/build.yml:43-49]()

### NuGet Feed

NuGet packages are conditionally published to a NuGet feed (default: `https://nuget.bepinex.dev/v3/index.json`) when:

1. The build type is not `Development`
2. The `nuget-api-key` argument is provided

The `PushNuGetTask` publishes all `*.nupkg` files from the `bin/NuGet/` directory using `dotnet nuget push`.

Sources: [build/Program.cs:76](), [build/Program.cs:83]()

### GitHub Actions Artifacts

All builds (Release, BleedingEdge, and Development) upload zip files as GitHub Actions artifacts:

- Artifact name format: `BepInEx_CI_{BuildType}_{ShortHash}_{BuildId}`
- Contains all distribution zip files
- Available for 90 days by default
- Accessible via GitHub Actions UI

Sources: [.github/workflows/build.yml:74-78](), [.github/workflows/build_pr.yml:20-24]()

### PR Comment Links

Pull request builds automatically generate download links via the `comment_pr.yml` workflow. This workflow:

1. Triggers after successful PR build completion
2. Uses `nightly.link` to create temporary download URLs
3. Posts or updates a comment on the PR with artifact links
4. Uses a marker comment (`<!-- bot: nightly-link -->`) to update existing comments

Sources: [.github/workflows/comment_pr.yml:1-64]()

## BleedingEdge Build Workflow

BleedingEdge builds represent the automated, continuous delivery pipeline for the master branch:

Title: BleedingEdge Pipeline Sequence
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub
    participant Actions as GitHub Actions
    participant Build as Build Script
    participant FTP as BepisBuilds FTP
    participant Discord as Discord Webhook
    
    Dev->>GH: Push to master
    GH->>Actions: Trigger build.yml
    
    Actions->>Actions: Detect branch == master
    Actions->>Actions: Set BuildType = BleedingEdge
    Actions->>Actions: Get last successful commit
    
    Actions->>Build: ./build.sh --target Publish --build-type BleedingEdge --build-id {runNumber} --last-build-commit {hash}
    
    Build->>Build: Compile all projects
    Build->>Build: Create distributions
    Build->>Build: Generate changelog (last commit..HEAD)
    Build->>Build: Create info.json
    Build->>Build: Zip all distributions
    
    Build-->>Actions: Artifacts ready
    
    Actions->>Actions: Find all zip files in bin/dist
    
    Actions->>FTP: Upload via curl FTP to /bepinex_be/artifacts/{BuildId}/
    
    Actions->>Actions: Generate changelog HTML
    
    Actions->>Discord: POST webhook Build notification with changelog
    
    Actions->>Actions: Upload artifacts to GitHub Actions
```
Sources: [.github/workflows/build.yml:1-79]()

### Changelog Generation

BleedingEdge builds generate two types of changelogs:

1. **Build Script Changelog** - Text format for inclusion in distribution:
    * Generated during `MakeDistTask`
    * Shows commit count since last tag
    * Formatted as: `* (hash) [author] message`
    * Written to `changelog.txt` in each distribution

2. **GitHub Actions Changelog** - HTML format for Discord notification:
    * Generated by workflow using git log
    * Compares last successful build commit to current HEAD
    * Formatted as: `- (\`hash\`) [author] message`
    * Embedded in Discord webhook payload

Sources: [.github/workflows/build.yml:50-55]()

### Discord Notification

BleedingEdge builds trigger Discord notifications via webhook:

Title: Discord Notification Flow
```mermaid
graph LR
    subgraph "Notification Trigger"
        BuildSuccess["BleedingEdge Build<br/>Completes Successfully"]
        WebhookCheck{"BEPINEX_DISCORD_WEBHOOK<br/>Secret Exists?"}
    end
    
    subgraph "Notification Content"
        Embed["Discord Embed<br/>Title: Build #N<br/>URL: GitHub Actions Run<br/>Color: #17C64A<br/>Description: Changelog"]
        Link["Link to BepisBuilds:<br/>builds.bepinex.dev/projects/bepinex_be"]
    end
    
    BuildSuccess --> WebhookCheck
    WebhookCheck -->|Yes| Embed
    Embed --> Link
```
Sources: [.github/workflows/build.yml:56-73]()

The notification includes:
- Build number (e.g., "BepInEx Bleeding Edge build #601")
- Link to the GitHub Actions run
- Full changelog since last successful build
- Link to BepisBuilds artifacts page

Sources: [.github/workflows/build.yml:56-73]()

## Stable Release Process

Stable releases follow a manual process rather than automated deployment:

### Steps for Creating a Stable Release

1. **Update Version Number**
    * Edit [Directory.Build.props:3]() to set `VersionPrefix`
    * Commit the version change

2. **Create Git Tag**
    * Tag the commit with the version number (e.g., `v6.0.0`)
    * Push the tag to GitHub

3. **Build Locally or via CI**
    * The build system detects the tag and sets `BuildType = Release`
    * Version suffix is empty, resulting in clean version number

4. **Manual Upload to GitHub Releases**
    * Create a new release on GitHub
    * Upload all distribution zip files
    * Write release notes
    * Publish the release

Sources: [build/Program.cs:94-100](), [Directory.Build.props:3]()

### Release Build Characteristics

Release builds differ from BleedingEdge builds:

| Characteristic | Release | BleedingEdge |
|----------------|---------|--------------|
| Trigger | Manual tag | Auto (master push) |
| Version Suffix | None | `-be.{BuildId}+{hash}` |
| Distribution | GitHub Releases | BepisBuilds FTP |
| Changelog | Manual | Auto-generated |
| Discord Notification | No | Yes |

Sources: [build/Program.cs:94-107]()

## Build Metadata and Artifacts

The publishing tasks create an `info.json` metadata file that describes each build:

```json
{
  "id": "601",
  "date": "2024-01-15T10:30:00.0000000Z",
  "changelog": "<ul><li>(<code>a1b2c3d</code>) [Author] Commit message</li></ul>",
  "hash": "a1b2c3d4e5f6...",
  "short_hash": "a1b2c3d",
  "artifacts": [
    {
      "file": "BepInEx-Unity.Mono-win-x86-6.0.0-be.601+a1b2c3d.zip",
      "description": "BepInEx Unity (Mono) for Windows (x86) games"
    }
  ]
}
```

This file:
- Is uploaded alongside zip files to BepisBuilds
- Contains build identification and changelog
- Lists all distribution artifacts with descriptions
- Uses ISO 8601 date format

Sources: [.github/workflows/build.yml:43-49]()

## Pull Request Build Process

Pull request builds provide temporary artifacts for testing feature branches:

Title: Pull Request CI Sequence
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Repository
    participant BuildPR as build_pr.yml
    participant CommentPR as comment_pr.yml
    participant Nightly as nightly.link
    
    Dev->>GH: Create/Update PR
    GH->>BuildPR: Trigger PR build
    
    BuildPR->>BuildPR: ./build.sh --target Publish
    BuildPR->>BuildPR: Upload artifacts
    
    BuildPR-->>CommentPR: Build completed
    
    CommentPR->>GH: Query artifacts API
    GH-->>CommentPR: Artifact IDs
    
    CommentPR->>CommentPR: Generate nightly.link URLs
    
    CommentPR->>GH: Create/Update PR comment with download links
    
    Dev->>Nightly: Click download link
    Nightly->>GH: Proxy artifact download
    GH-->>Dev: Artifact zip file
```
Sources: [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-64]()

### PR Build Workflow

The `build_pr.yml` workflow:

1. Triggers on pull requests targeting the `master` branch
2. Checks out the PR branch with full history
3. Runs `./build.sh --target Publish` (no special arguments)
4. Defaults to `Development` build type
5. Uploads all zip files with artifact name `BepInEx_CI`

Sources: [.github/workflows/build_pr.yml:1-24]()

### PR Comment Automation

The `comment_pr.yml` workflow:

1. Triggers when `build_pr.yml` completes successfully
2. Uses GitHub Actions API to retrieve artifact IDs
3. Generates download URLs via `nightly.link` service
4. Searches for existing comment with marker `<!-- bot: nightly-link -->`
5. Updates existing comment or creates new one
6. Provides direct download links without requiring GitHub login

The `upsertComment` function ensures only one comment per PR is maintained, updating it on subsequent builds.

Sources: [.github/workflows/comment_pr.yml:18-38]()

## Distribution Package Structure

Each distribution is packaged with platform-specific files and configuration. The distribution process creates the following layout:

```
BepInEx-{Target}-{Version}.zip
├── BepInEx/
│   ├── core/
│   │   ├── BepInEx.*.dll (framework assemblies)
│   │   ├── 0Harmony.dll
│   │   ├── Mono.Cecil.dll
│   │   └── (IL2CPP only) libdobby.so/dll/dylib
│   ├── plugins/ (empty directory)
│   └── patchers/ (empty directory)
├── doorstop_config.ini (Windows, Unity only)
├── run_bepinex.sh (Linux/macOS, Unity only)
├── libdoorstop.so/dll/dylib (Unity only)
├── .doorstop_version (Unity only)
├── dotnet/ (IL2CPP only)
│   └── (CoreCLR runtime files)
├── BepInEx.NET.Framework.Launcher.exe (NET.Framework only)
├── BepInEx.NET.CoreCLR.* (NET.CoreCLR only)
└── changelog.txt
```

Sources: [build/Program.cs:43-58]()

### Platform-Specific Files

Different runtime targets include different bootstrap mechanisms:

| Target | Entry Point | Configuration |
|--------|-------------|---------------|
| Unity.Mono | UnityDoorstop | doorstop_config_mono.ini / run_bepinex_mono.sh |
| Unity.IL2CPP | UnityDoorstop + CoreCLR | doorstop_config_il2cpp.ini / run_bepinex_il2cpp.sh + dotnet/ |
| NET.Framework | Launcher executable | BepInEx.NET.Framework.Launcher.exe |
| NET.CoreCLR | CoreCLR loader | BepInEx.NET.CoreCLR.* assemblies |

Sources: [build/Program.cs:43-58]()

### Doorstop Configuration Files

Unity distributions include platform-specific Doorstop configuration:

**Windows:** `doorstop_config.ini` with INI-style configuration
- Sets `target_assembly` to appropriate preloader DLL
- Configures `dll_search_path_override` for Mono
- Specifies `coreclr_path` and `corlib_dir` for IL2CPP

**Linux/macOS:** `run_bepinex.sh` shell script with embedded configuration
- Detects executable architecture (x86/x64)
- Sets environment variables (`DOORSTOP_*`, `LD_PRELOAD`)
- Handles Steam launch integration
- Resolves symlinks to find actual executable

Sources: [build/Program.cs:43-58]()

## NuGet Package Publishing

NuGet packages are built automatically during compilation and optionally published during the release process:

Title: NuGet Publishing Pipeline
```mermaid
graph TB
    subgraph "NuGet Package Generation"
        Compile["Compile Task<br/>DotNetBuild"]
        DirBuildProps["Directory.Build.props<br/>GeneratePackageOnBuild=true"]
        Projects["BepInEx.*.csproj<br/>Projects"]
    end
    
    subgraph "NuGet Output"
        NuGetDir["bin/NuGet/<br/>*.nupkg Files"]
        PackageTypes["BepInEx.Core.nupkg<br/>BepInEx.Unity.Mono.nupkg<br/>BepInEx.Unity.IL2CPP.nupkg<br/>etc."]
    end
    
    subgraph "Publishing Decision"
        ShouldRun{"Non-Development<br/>AND<br/>NuGet API Key<br/>Provided?"}
        Push["DotNetNuGetPush"]
        Skip["Skip Publishing"]
    end
    
    subgraph "Target Feed"
        Feed["NuGet Feed<br/>Default: nuget.bepinex.dev"]
    end
    
    DirBuildProps --> Compile
    Projects --> Compile
    Compile --> NuGetDir
    NuGetDir --> PackageTypes
    
    PackageTypes --> ShouldRun
    ShouldRun -->|Yes| Push
    ShouldRun -->|No| Skip
    Push --> Feed
```
Sources: [build/Program.cs:76](), [Directory.Build.props:20-22]()

### NuGet Publishing Conditions

NuGet packages are published when:
1. The `--nuget-api-key` argument is provided (not empty)
2. The build type is either `Release` or `BleedingEdge`

Development builds skip NuGet publishing to avoid polluting the feed with test builds.

Sources: [build/Program.cs:76]()

### Package Configuration

NuGet package metadata is defined in [Directory.Build.props:1-26]():

| Property | Value |
|----------|-------|
| PackageLicenseExpression | LGPL-2.1-only |
| PackageProjectUrl | https://github.com/BepInEx/BepInEx |
| PackageIcon | logo.png |
| Authors | BepInEx |
| Copyright | Copyright © 2022 BepInEx Team |

All projects inherit these properties, ensuring consistent package metadata across the framework.

Sources: [Directory.Build.props:1-26]()

---

