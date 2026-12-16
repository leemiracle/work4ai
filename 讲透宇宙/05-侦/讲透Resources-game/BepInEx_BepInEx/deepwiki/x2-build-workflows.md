<!-- source: DeepWiki mcp.deepwiki.com · repo BepInEx/BepInEx · extra page Build Workflows · fetched 2026-11-16 -->

# Build Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/build_pr.yml](.github/workflows/build_pr.yml)
- [.github/workflows/comment_pr.yml](.github/workflows/comment_pr.yml)
- [Directory.Build.props](Directory.Build.props)

</details>



This document details the GitHub Actions workflows that automate building, testing, and distributing BepInEx. These workflows orchestrate the compilation process, manage build artifacts, and handle deployment to various distribution channels.

For information about the underlying Cake Frosting build system that these workflows invoke, see [Build System Architecture](#6.1.1). For details on the release process and distribution channels, see [Release Process](#6.2.2).

## Overview

BepInEx uses three GitHub Actions workflows to handle different build scenarios:

```mermaid
graph TB
    subgraph "Trigger_Events"
        PushMaster["git push to master"]
        PushOther["git push to other branches"]
        PullRequest["Pull Request to master/v5-lts"]
        PRComplete["PR Workflow Completion"]
    end
    
    subgraph "GitHub_Actions_Workflows"
        BuildYML["build.yml Main Build Workflow"]
        BuildPRYML["build_pr.yml PR Build Workflow"]
        CommentPRYML["comment_pr.yml PR Comment Workflow"]
    end
    
    subgraph "Build_Types"
        BleedingEdge["BleedingEdge Build build-id: run_number + 600"]
        Development["Development Build suffix: dev"]
        PRBuild["PR Build Development type No version suffix"]
    end
    
    subgraph "Outputs"
        GitHubArtifacts["GitHub Actions Artifacts"]
        BepisBuilds["BepisBuilds FTP BleedingEdge only"]
        Discord["Discord Webhook Notification"]
        NuGet["NuGet Package Push"]
        PRComment["PR Comment with artifact links"]
    end
    
    PushMaster --> BuildYML
    PushOther --> BuildYML
    PullRequest --> BuildPRYML
    
    BuildYML -->|master branch| BleedingEdge
    BuildYML -->|other branches| Development
    BuildPRYML --> PRBuild
    
    BleedingEdge --> GitHubArtifacts
    BleedingEdge --> BepisBuilds
    BleedingEdge --> Discord
    BleedingEdge --> NuGet
    Development --> GitHubArtifacts
    PRBuild --> GitHubArtifacts
    
    BuildPRYML --> PRComplete
    PRComplete --> CommentPRYML
    CommentPRYML --> PRComment
```

Sources: [.github/workflows/build.yml:1-79](), [.github/workflows/build_pr.yml:1-24](), [.github/workflows/comment_pr.yml:1-64]()

## Main Build Workflow

The primary build workflow defined in `build.yml` executes on every push to any branch. It determines the appropriate build type and manages artifact distribution.

### Trigger and Build Type Determination

The workflow determines the build type using a GitHub Actions script:

```mermaid
flowchart TD
    Start["Workflow Triggered on push"] --> CheckOwner{"Owner is BepInEx AND Branch is master?"}
    
    CheckOwner -->|Yes| SetBleeding["buildType = BleedingEdge, buildId = runNumber + 600"]
    CheckOwner -->|No| SetDev["buildType = Development, buildId = -1"]
    
    SetBleeding --> GetLastCommit["Get last successful master commit nrwl/last-successful-commit-action"]
    SetDev --> Build["Execute build.sh"]
    
    GetLastCommit --> Build
    
    Build --> CallCake["./build.sh --target Publish --build-type $buildType --build-id $buildId"]
```

The build type determination logic is implemented in [.github/workflows/build.yml:16-29]():

- **BleedingEdge**: Triggered when pushing to `master` branch in the official `BepInEx/BepInEx` repository
- **Development**: All other push events (other branches, forks)
- **Build ID**: For BleedingEdge builds, uses `runNumber + 600` to maintain continuity with legacy build numbering

Sources: [.github/workflows/build.yml:12-29]()

### Build Execution

The workflow sets up the build environment and invokes the Cake Frosting build system:

| Step | Action | Purpose |
|------|--------|---------|
| Checkout | `actions/checkout@v3` with `fetch-depth: 0` | Full Git history required for changelog generation |
| Setup .NET | `actions/setup-dotnet@v4` with .NET 8.0 | Build system requires .NET 8.0 SDK |
| Build | `./build.sh --target Publish` | Invokes Cake Frosting tasks with build parameters |

The build command passes several arguments to the build system:

- `--build-type`: Controls version suffix and build behavior
- `--build-id`: Numeric identifier for BleedingEdge builds
- `--last-build-commit`: Previous successful commit SHA for changelog generation
- `--nuget-api-key`: API key for pushing NuGet packages

Sources: [.github/workflows/build.yml:37-42]()

### Artifact Distribution

The workflow distributes build artifacts through multiple channels based on build type:

```mermaid
graph TB
    subgraph "Artifact_Generation"
        BuildComplete["Build Complete bin/dist/*.zip"]
    end
    
    subgraph "Distribution_Channels"
        GitHubUpload["GitHub Actions Upload Artifact actions/upload-artifact@v4"]
        BepisFTP["BepisBuilds FTP Upload curl --upload-file"]
        DiscordWebhook["Discord Notification joelwmale/webhook-action"]
        NuGetPush["NuGet Package Push DotNetNuGetPush task"]
    end
    
    subgraph "Conditional_Logic"
        IsBleeding{"Build Type == BleedingEdge?"}
        HasFTPCreds{"BEPISBUILDS_HOST secret exists?"}
        HasDiscordCreds{"BEPINEX_DISCORD_WEBHOOK secret exists?"}
        HasNuGetKey{"BEPIN_DEV_NUGET_KEY secret exists?"}
    end
    
    BuildComplete --> GitHubUpload
    BuildComplete --> IsBleeding
    
    IsBleeding -->|Yes| HasFTPCreds
    IsBleeding -->|Yes| HasDiscordCreds
    IsBleeding -->|Yes| HasNuGetKey
    
    HasFTPCreds -->|Yes| BepisFTP
    HasDiscordCreds -->|Yes| DiscordWebhook
    HasNuGetKey -->|Yes| NuGetPush
```

#### GitHub Actions Artifacts

All builds upload artifacts to GitHub Actions regardless of build type [.github/workflows/build.yml:74-78]():

- **Artifact Name**: `BepInEx_CI_{buildType}_{shortSHA}_{buildId}`
- **Contents**: All `.zip` files from `bin/dist/`
- **Retention**: According to repository settings (typically 90 days)

#### BepisBuilds FTP Upload

BleedingEdge builds upload to the BepisBuilds server [.github/workflows/build.yml:43-49]():

```bash
artifacts_list=$(find ./bin/dist -maxdepth 1 -type f | tr '\n' ',')
artifacts_list=${artifacts_list::-1}
curl --upload-file "{${artifacts_list}}" \
     --ftp-pasv --ftp-skip-pasv-ip \
     --ftp-create-dirs --ftp-method singlecwd \
     --disable-epsv \
     "ftp://$BEPISBUILDS_AUTH@$BEPISBUILDS_HOST:$BEPISBUILDS_PORT/bepinex_be/artifacts/$BUILD_ID/"
```

The upload only occurs if the `BEPISBUILDS_HOST` secret is configured.

#### Discord Notification

BleedingEdge builds trigger Discord notifications with changelog information [.github/workflows/build.yml:56-73]():

- **Changelog Generation**: Git log between last successful commit and current HEAD [.github/workflows/build.yml:50-55]()
- **Notification Format**: Discord embed with title, URL, changelog, and BepisBuilds link
- **Conditional**: Only sent if `BEPINEX_DISCORD_WEBHOOK` secret is configured

#### NuGet Package Distribution

The workflow automatically pushes NuGet packages for non-Development builds if the API key is provided. The actual push logic is implemented in the `PushNuGetTask` in the build system.

Sources: [.github/workflows/build.yml:43-78]()

## PR Build Workflow

The `build_pr.yml` workflow executes for pull requests targeting the `master` or `v5-lts` branches. It produces Development-type builds without version suffixes for testing purposes.

```mermaid
flowchart LR
    PROpened["Pull Request to master/v5-lts"] --> BuildPR["build_pr.yml Workflow"]
    
    BuildPR --> Checkout["Checkout PR Branch"]
    Checkout --> SetupDotnet["Setup .NET 8.0"]
    SetupDotnet --> RunBuild["./build.sh --target Publish"]
    RunBuild --> UploadArtifact["Upload Artifacts name: BepInEx_CI"]
    
    UploadArtifact --> TriggerComment["Trigger comment_pr.yml"]
```

Key differences from the main build workflow:

- **Target Branches**: Triggers on pull requests to `master` or `v5-lts` [.github/workflows/build_pr.yml:5-7]()
- **No Build Type Argument**: Defaults to `Development` [.github/workflows/build_pr.yml:16-18]()
- **No Build ID**: Omits build numbering
- **Simplified Artifact Name**: Uses generic `BepInEx_CI` name
- **No Distribution**: Does not upload to BepisBuilds or push NuGet packages

Sources: [.github/workflows/build_pr.yml:1-24]()

## PR Comment Workflow

The `comment_pr.yml` workflow executes after PR builds complete successfully, automatically posting artifact download links to the pull request.

### Workflow Trigger

```mermaid
flowchart TD
    BuildPRComplete["build_pr.yml Completes"] --> TriggerCommentWF["workflow_run event workflows: Build PR, types: completed"]
    
    TriggerCommentWF --> CheckSuccess{"Event type == pull_request AND conclusion == success?"}
    
    CheckSuccess -->|Yes| RunScript["Execute GitHub Script Action"]
    CheckSuccess -->|No| Skip["Skip Workflow"]
    
    RunScript --> GetArtifacts["Fetch Workflow Artifacts via API"]
    GetArtifacts --> BuildMessage["Build Comment Body with nightly.link URLs"]
    BuildMessage --> UpsertComment["Create or Update PR Comment"]
```

The workflow uses the `workflow_run` trigger to execute after `build_pr.yml` completes [.github/workflows/comment_pr.yml:3-10]().

### Comment Generation

The workflow implements an `upsertComment` function to create or update comments [.github/workflows/comment_pr.yml:18-38]():

1. **Marker Injection**: Adds `<!-- bot: nightly-link -->` marker to identify bot-generated comments
2. **Existing Comment Detection**: Searches for existing comments with the marker
3. **Update or Create**: Updates existing comment if found, otherwise creates new comment

The comment body includes download links using the [nightly.link](https://nightly.link) service.

Sources: [.github/workflows/comment_pr.yml:1-64]()

## Build Type Comparison

| Aspect | BleedingEdge | Development | PR Build |
|--------|-------------|-------------|----------|
| **Trigger** | Push to `master` in official repo | Push to any other branch | Pull request to `master` or `v5-lts` |
| **Version Suffix** | `be.{buildId}+{shortSHA}` | `dev+{shortSHA}` | `dev` |
| **Build ID** | `runNumber + 600` | `-1` (unused) | N/A |
| **Changelog** | Generated from last successful commit | Not generated | Not generated |
| **GitHub Artifacts** | ✓ | ✓ | ✓ |
| **BepisBuilds Upload** | ✓ (if configured) | ✗ | ✗ |
| **Discord Notification** | ✓ (if configured) | ✗ | ✗ |
| **NuGet Push** | ✓ (if configured) | ✗ | ✗ |
| **PR Comment** | ✗ | ✗ | ✓ |

Sources: [.github/workflows/build.yml:16-21](), [.github/workflows/build_pr.yml:5-7]()

## Integration with Build System

The workflows invoke the Cake Frosting build system through the `build.sh` bootstrap script. The relationship between workflow parameters and build system arguments:

```mermaid
flowchart LR
    subgraph "GitHub_Actions"
        WFParams["Workflow Parameters build-type, build-id, last-build-commit, nuget-api-key"]
    end
    
    subgraph "Shell_Script"
        BuildSh["build.sh"]
    end
    
    subgraph "Cake_Frosting"
        BuildContext["BuildContext Constructor Arguments"]
        Properties["Properties BuildType, BuildId, LastBuildCommit, NugetApiKey"]
        VersionLogic["Version Suffix Logic VersionSuffix property"]
    end
    
    subgraph "Build_Tasks"
        CompileTask["CompileTask MSBuild properties"]
        MakeDistTask["MakeDistTask Changelog generation"]
        PushNuGetTask["PushNuGetTask Conditional execution"]
    end
    
    WFParams --> BuildSh
    BuildSh --> BuildContext
    BuildContext --> Properties
    Properties --> VersionLogic
    
    VersionLogic --> CompileTask
    Properties --> MakeDistTask
    Properties --> PushNuGetTask
```

### Argument Mapping

The workflow passes arguments via command-line flags that the Cake build system consumes [.github/workflows/build.yml:42]():

- `--build-type {value}`: Maps to `BuildContext.BuildType` enum
- `--build-id {value}`: Maps to `BuildContext.BuildId` integer
- `--last-build-commit {value}`: Maps to `BuildContext.LastBuildCommit` string
- `--nuget-api-key {value}`: Maps to `BuildContext.NugetApiKey` string

### Build Type Effects

The `BuildType` parameter affects multiple aspects of the build, including the `VersionSuffix` and `BuildPackageVersion` properties defined in the build script. The `VersionPrefix` is defined in `Directory.Build.props` as `6.0.0` [Directory.Build.props:3]().

Sources: [.github/workflows/build.yml:40-42](), [Directory.Build.props:3]()

## Workflow File Locations

| Workflow | File Path | Purpose |
|----------|-----------|---------|
| Main Build | [.github/workflows/build.yml]() | Primary build workflow for all pushes |
| PR Build | [.github/workflows/build_pr.yml]() | Build workflow for pull requests |
| PR Comment | [.github/workflows/comment_pr.yml]() | Automated PR artifact link posting |

Sources: [.github/workflows/build.yml:1](), [.github/workflows/build_pr.yml:1](), [.github/workflows/comment_pr.yml:1]()

---

