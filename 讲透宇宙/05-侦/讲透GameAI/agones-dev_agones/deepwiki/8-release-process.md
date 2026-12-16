<!-- source: DeepWiki mcp.deepwiki.com · repo agones-dev/agones · page 8 Release Process · fetched 2026-11-12 -->

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- build/Makefile
- build/includes/release.mk
- build/includes/website.mk
- build/release/post_cloudbuild.yaml
- build/release/pre_cloudbuild.yaml
- build/scripts/previousversion/go.mod
- build/scripts/previousversion/go.sum
- build/scripts/previousversion/main.go
- build/scripts/previousversion/main_test.go
- build/scripts/sdk-update-version/main.go
- build/scripts/sdk-update-version/main_test.go
- build/scripts/site-config-update-version/main.go
- docs/governance/release_process.md
- docs/governance/templates/patch_release_issue.md
- docs/governance/templates/release.md
- docs/governance/templates/release_issue.md
- install/helm/agones/Chart.yaml
- install/helm/agones/values.yaml
- install/yaml/install.yaml
- sdks/csharp/sdk/AgonesSDK.nuspec
- sdks/csharp/sdk/csharp-sdk.csproj
- sdks/nodejs/package-lock.json
- sdks/nodejs/package.json
- sdks/rust/Cargo.toml
- sdks/unity/package.json
- site/content/en/blog/releases/1.10.0-rc.md
- site/content/en/blog/releases/1.10.0.md
- site/content/en/blog/releases/1.11.0-rc.md

</details>



This document describes the complete release workflow for Agones, including version management, artifact publishing, and the automation steps required to produce a versioned release. It covers both minor releases (e.g., 1.53.0 → 1.54.0) and patch releases (e.g., 1.53.0 → 1.53.1).

For information about feature gates and their promotion through Alpha/Beta/Stable stages, see [Feature Gates](#4.2). For details on SDK version synchronization, see [SDK Versioning and Synchronization](#7.1).

## Release Cadence and Types

Agones follows a regular release schedule with two types of releases:

| Release Type | Frequency | Version Format | Branch Strategy |
|--------------|-----------|----------------|-----------------|
| Minor Release | Every 6 weeks | `1.X.0` | Branch from `main` |
| Patch Release | As needed | `1.X.Y` (Y > 0) | Branch from previous release tag |
| Hotfix | As determined by maintainers | Either format | Follows patch process |

All releases occur on Tuesdays. The release calendar is available at [calendar.google.com](https://calendar.google.com/calendar/embed?src=google.com_828n8f18hfbtrs4vu4h1sks218%40group.calendar.google.com).

**Sources:** [docs/governance/release_process.md:3-35]()

## Version Management

### Base Version Configuration

The base version is defined in [build/Makefile:27]() as `base_version`. This value drives version numbering throughout the codebase:

```makefile
base_version = 1.57.0
VERSION ?= $(base_version)-dev-$(shell git rev-parse --short=7 HEAD)
```

During development, the version includes a `-dev` suffix. The release process removes this suffix before release and increments the version afterward.

### Version Update Locations

Version numbers must be synchronized across multiple SDK and deployment artifact files:

| File | Purpose | Update Mechanism |
|------|---------|------------------|
| `build/Makefile` | Base version definition | `sdk-update-version` script |
| `install/helm/agones/Chart.yaml` | Helm chart metadata | `sdk-update-version` script |
| `install/helm/agones/values.yaml` | Default image tags | `sdk-update-version` script |
| `install/yaml/install.yaml` | Generated manifest | Regenerated from Helm chart |
| `sdks/nodejs/package.json` | Node.js SDK version | `sdk-update-version` script |
| `sdks/csharp/sdk/csharp-sdk.csproj` | C# SDK version | `sdk-update-version` script |
| `sdks/rust/Cargo.toml` | Rust SDK version | `sdk-update-version` script |
| `sdks/unity/package.json` | Unity SDK version | `sdk-update-version` script |

**Sources:** [build/Makefile:26-35](), [build/scripts/sdk-update-version/main.go:48-60]()

## Release Workflow Overview

```mermaid
graph TB
    Start["Release Decision"]
    CreateIssue["Create Release Issue<br/>(from template)"]
    CreateBranch["Create Release Branch"]
    PreBuild["Pre-Build Release<br/>(pre_cloudbuild.yaml)"]
    UpdateVersions["Update SDK Versions<br/>(sdk-update-version)"]
    PublishSDKs["Publish SDK Packages<br/>(npm, NuGet, crates.io)"]
    PostBuild["Post-Build Release<br/>(post_cloudbuild.yaml)"]
    CreateRelease["Create GitHub Release"]
    TagDeprecated["Tag Previous Images<br/>as Deprecated"]
    UpdateMain["Update main Branch<br/>to Next Version"]
    Close["Close Release Issue"]
    
    Start -->|"Minor"| CreateIssue
    Start -->|"Patch"| CreateIssue
    CreateIssue --> CreateBranch
    CreateBranch --> PreBuild
    PreBuild --> UpdateVersions
    UpdateVersions --> PublishSDKs
    PublishSDKs --> PostBuild
    PostBuild --> CreateRelease
    CreateRelease --> TagDeprecated
    TagDeprecated --> UpdateMain
    UpdateMain --> Close
```

**Sources:** [docs/governance/templates/release_issue.md:22-87](), [docs/governance/templates/patch_release_issue.md:24-89]()

## Branch Creation

### Minor Release Branch Creation

Minor releases branch from `main` using the `create-minor-release-branch` target:

```mermaid
graph LR
    Main["upstream/main"]
    ReleaseBranch["release-X.Y.Z"]
    
    Main -->|"git checkout -b"| ReleaseBranch
    ReleaseBranch -->|"git push"| Remote["upstream remote"]
```

The process:
1. Fetch all tags and update remotes: `git remote update -p && git fetch --all --tags`
2. Create branch from main: `git checkout -b release-{version} upstream/main`
3. Push to upstream: `git push -u upstream release-{version}`

**Sources:** [build/includes/release.mk:56-68]()

### Patch Release Branch Creation

Patch releases branch from a specific previous version tag using the `create-patch-release-branch` target:

```mermaid
graph LR
    PrevTag["v1.52.0<br/>(previous version tag)"]
    PatchBranch["release-1.52.1"]
    
    PrevTag -->|"git checkout -b"| PatchBranch
    PatchBranch -->|"git push"| Remote["upstream remote"]
```

The process requires specifying both `PREVIOUS_VERSION` and `PATCH_VERSION`:
1. Fetch tags: `git remote update -p && git fetch upstream --tags`
2. Create branch from tag: `git checkout -b release-{patch_version} v{previous_version}`
3. Push to upstream: `git push -u upstream release-{patch_version}`

**Sources:** [build/includes/release.mk:70-87](), [docs/governance/templates/patch_release_issue.md:26-31]()

## Pre-Build Release Phase

The pre-build phase validates that all prerequisites are met before publishing artifacts. It is executed via `make pre-build-release VERSION={version}` which triggers [build/release/pre_cloudbuild.yaml]().

### Pre-Build Steps

```mermaid
graph TB
    Clone["Clone release-X.Y.Z<br/>Branch"]
    BuildImage["Build make-docker<br/>Image"]
    PullBuild["Pull Build Environment<br/>Image"]
    EnsureBuild["Ensure Build Image<br/>Exists"]
    TestExamples["Test Example Images<br/>on GAR"]
    DeploySite["Deploy Previous<br/>Version Site"]
    
    Clone --> BuildImage
    BuildImage --> PullBuild
    PullBuild --> EnsureBuild
    EnsureBuild --> TestExamples
    TestExamples --> DeploySite
```

**Sources:** [build/release/pre_cloudbuild.yaml:15-96]()

### Example Image Validation

The `test-examples-on-gar` step validates that all example images exist in the Google Artifact Registry at `us-docker.pkg.dev/agones-images/examples`. This prevents release issues where documentation references non-existent image tags.

Validated examples include:
- `allocation-endpoint`
- `autoscaler-webhook`
- `cpp-simple`
- `crd-client`
- `nodejs-simple`
- `rust-simple`
- `simple-game-server`
- `supertuxkart`
- `unity-simple`
- `xonotic`

**Sources:** [build/release/pre_cloudbuild.yaml:72-82](), [build/includes/release.mk:30-44]()

### Previous Version Site Deployment

The `release-deploy-site` target determines the previous version using [build/scripts/previousversion/main.go]() and deploys it to App Engine:

```mermaid
graph TB
    Input["Current Version<br/>(e.g., 1.53.0)"]
    Script["previousversion/main.go"]
    GsutilList["gsutil ls<br/>gs://agones-chart/agones-1.52.*.tgz"]
    ParseVersions["Parse Version<br/>Numbers"]
    FindLatest["Find Latest Patch<br/>(e.g., 1.52.2)"]
    Deploy["Deploy to App Engine<br/>SERVICE=1-52-2"]
    
    Input --> Script
    Script --> GsutilList
    GsutilList --> ParseVersions
    ParseVersions --> FindLatest
    FindLatest --> Deploy
```

The script handles two scenarios:
- **Minor release (X.Y.0)**: Lists all patches of previous minor (e.g., 1.52.*), returns highest patch
- **Patch release (X.Y.Z)**: Returns X.Y.(Z-1)

**Sources:** [build/includes/release.mk:48-54](), [build/scripts/previousversion/main.go:53-75,77-103]()

## SDK Version Updates

### Version Update Script

The `sdk-update-version` script ([build/scripts/sdk-update-version/main.go]()) updates version numbers across all SDK and deployment files. It operates in three modes controlled by the `release_stage` flag:

| Stage | Purpose | Version Transformation |
|-------|---------|----------------------|
| `before` | Remove `-dev` suffix before release | `1.53.0-dev` → `1.53.0` |
| `after` | Increment and add `-dev` after release | `1.53.0` → `1.54.0-dev` |
| `patch` | Increment patch number | `1.53.0` → `1.53.1` |

```mermaid
graph TB
    Input["Release Stage + Version"]
    Script["sdk-update-version/main.go"]
    
    Before["before: Remove -dev<br/>1.53.0-dev → 1.53.0"]
    After["after: Increment Minor + Add -dev<br/>1.53.0 → 1.54.0-dev"]
    Patch["patch: Increment Patch<br/>1.53.0 → 1.53.1"]
    
    UpdateMakefile["build/Makefile"]
    UpdateHelm["install/helm/agones/Chart.yaml<br/>install/helm/agones/values.yaml"]
    UpdateNodeJS["sdks/nodejs/package.json<br/>sdks/nodejs/package-lock.json"]
    UpdateCSharp["sdks/csharp/sdk/csharp-sdk.csproj<br/>sdks/csharp/sdk/AgonesSDK.nuspec"]
    UpdateRust["sdks/rust/Cargo.toml"]
    UpdateUnity["sdks/unity/package.json"]
    
    Input --> Script
    Script --> Before
    Script --> After
    Script --> Patch
    
    Before --> UpdateMakefile
    After --> UpdateMakefile
    Patch --> UpdateMakefile
    
    UpdateMakefile --> UpdateHelm
    UpdateHelm --> UpdateNodeJS
    UpdateNodeJS --> UpdateCSharp
    UpdateCSharp --> UpdateRust
    UpdateRust --> UpdateUnity
```

**Sources:** [build/scripts/sdk-update-version/main.go:38-155](), [build/includes/website.mk:122-125]()

### Version Increment Logic

The script uses regex-based replacement with different patterns for JSON vs. non-JSON files:

```go
// Before release: Remove -dev suffix
re := regexp.MustCompile(`(\d+\.\d+\.\d+)-dev`)
content = re.ReplaceAllString(content, "${1}")

// After release: Increment minor version
func incrementVersionAfterRelease(version string) string {
    segments := strings.Split(version, ".")
    lastButOneSegment, _ := strconv.Atoi(segments[len(segments)-2])
    segments[len(segments)-2] = strconv.Itoa(lastButOneSegment + 1)
    return strings.Join(segments, ".")
}
```

**Sources:** [build/scripts/sdk-update-version/main.go:84-126,128-154]()

## SDK Package Publishing

After version updates, SDK packages are manually published to language-specific registries. This step requires authentication credentials for each platform.

### Publishing Workflow

```mermaid
graph TB
    NodeSDK["Node.js SDK<br/>sdks/nodejs/"]
    CSharpSDK["C# SDK<br/>sdks/csharp/"]
    RustSDK["Rust SDK<br/>sdks/rust/"]
    
    NPM["npm Registry<br/>@google-cloud/agones-sdk"]
    NuGet["NuGet.org<br/>AgonesSDK"]
    CratesIO["crates.io<br/>agones"]
    
    NodeSDK -->|"make sdk-shell-node<br/>npm publish"| NPM
    CSharpSDK -->|"make sdk-publish-csharp"| NuGet
    RustSDK -->|"make sdk-publish-rust<br/>cargo publish"| CratesIO
```

### Node.js SDK Publishing

Published as `@google-cloud/agones-sdk` on npm. The package version is defined in [sdks/nodejs/package.json:29]():

```json
"version": "1.57.0-dev"
```

Publishing requires Google-internal process via `make sdk-shell-node`.

**Sources:** [sdks/nodejs/package.json:1-30](), [docs/governance/templates/release_issue.md:51-53]()

### C# SDK Publishing

Published as `AgonesSDK` on NuGet.org. Version is defined in two locations:
- [sdks/csharp/sdk/csharp-sdk.csproj:16]() (`<Version>1.57.0-dev</Version>`)
- [sdks/csharp/sdk/AgonesSDK.nuspec:5]() (`<version>1.57.0-dev</version>`)

Published via `make sdk-publish-csharp` which requires NuGet API key from the Agones account.

**Sources:** [sdks/csharp/sdk/csharp-sdk.csproj:1-37](), [sdks/csharp/sdk/AgonesSDK.nuspec:1-25]()

### Rust SDK Publishing

Published as `agones` on crates.io. Version is defined in [sdks/rust/Cargo.toml:17]():

```toml
version = "1.57.0-dev"
```

Published via `make sdk-publish-rust` which executes:
1. `cargo login` for authentication
2. `cargo publish --dry-run` for validation
3. `cargo publish` for actual publishing

Requires crate's API token from crates.io account.

**Sources:** [sdks/rust/Cargo.toml:15-46](), [docs/governance/templates/release_issue.md:56]()

### Unity SDK Publishing

Unity packages are distributed via GitHub releases as `.tgz` files. The version is defined in [sdks/unity/package.json:3]():

```json
"version": "1.57.0-dev"
```

**Sources:** [sdks/unity/package.json:1-12]()

## Post-Build Release Phase

The post-build phase builds and publishes all release artifacts. It is executed via `make post-build-release VERSION={version}` which triggers [build/release/post_cloudbuild.yaml]().

### Post-Build Pipeline

```mermaid
graph TB
    Clone["Clone release-X.Y.Z<br/>Branch"]
    BuildDocker["Build make-docker<br/>Image"]
    BuildImages["Build All Images<br/>FULL_BUILD=1"]
    PushImages["Push to<br/>us-docker.pkg.dev/agones-images/release"]
    CreateBucket["Create GCS Bucket<br/>gs://PROJECT_ID-agones-releases"]
    ZipSDK["Zip SDK Server<br/>Binaries"]
    ZipCPP["Zip C++ Archives"]
    ZipInstall["Zip install.yaml"]
    UploadGCS["Upload to GCS"]
    PushChart["Push Helm Chart<br/>to gs://agones-chart"]
    
    Clone --> BuildDocker
    BuildDocker --> BuildImages
    BuildImages --> PushImages
    BuildImages --> CreateBucket
    CreateBucket --> ZipSDK
    ZipSDK --> ZipCPP
    ZipCPP --> ZipInstall
    ZipInstall --> UploadGCS
    PushImages --> PushChart
    UploadGCS --> PushChart
```

**Sources:** [build/release/post_cloudbuild.yaml:15-121]()

### Image Build and Push

All images are built with `FULL_BUILD=1` which enables:
- Rebuild of all Go packages (`-a` flag)
- Maximum compression of zip files (`-9` flag)
- Clearing of build caches

Images pushed to `us-docker.pkg.dev/agones-images/release`:
- `agones-controller:{version}`
- `agones-extensions:{version}`
- `agones-sdk:{version}` (with Linux amd64/arm64 and Windows variants)
- `agones-allocator:{version}`
- `agones-ping:{version}`
- `agones-processor:{version}`

Multi-architecture manifests are created using `docker buildx imagetools create`.

**Sources:** [build/release/post_cloudbuild.yaml:49-72](), [build/Makefile:156-161,275-285]()

### Artifact Storage

Release artifacts are uploaded to `gs://{PROJECT_ID}-agones-releases`:

| Artifact | File Name | Source |
|----------|-----------|--------|
| SDK Server binaries | `agonessdk-server-{version}.zip` | `cmd/sdk-server/bin/` |
| C++ SDK archives | `*.tar.gz` | `sdks/cpp/.archives/` |
| Installation manifests | `agones-install-{version}.zip` | Root directory |

**Sources:** [build/release/post_cloudbuild.yaml:75-100]()

### Helm Chart Publishing

The `push-chart` target uploads the Helm chart to `gs://agones-chart`:

```mermaid
graph TB
    Package["helm package<br/>install/helm/agones/<br/>--version X.Y.Z"]
    DownloadIndex["gsutil copy<br/>gs://agones-chart/index.yaml"]
    MergeIndex["helm repo index<br/>--merge index.yaml"]
    UploadChart["gsutil copy *.tgz<br/>to gs://agones-chart/"]
    UploadIndex["gsutil copy index.yaml<br/>to gs://agones-chart/"]
    
    Package --> DownloadIndex
    DownloadIndex --> MergeIndex
    MergeIndex --> UploadChart
    UploadChart --> UploadIndex
```

The chart is accessible via:
```
helm repo add agones https://agones.dev/chart/stable
helm install agones agones/agones --version {version}
```

**Sources:** [build/includes/release.mk:91-102](), [build/release/post_cloudbuild.yaml:102-113]()

## GitHub Release Creation

After post-build completes, a GitHub release is created manually using the template from [docs/governance/templates/release.md]().

### Release Metadata Generation

The release includes auto-generated information:

```mermaid
graph TB
    Template["Release Template<br/>docs/governance/templates/release.md"]
    Changelog["Extract from<br/>CHANGELOG.md"]
    ExampleImages["make release-example-image-markdown"]
    Artifacts["GCS Artifacts<br/>gs://PROJECT_ID-agones-releases"]
    
    GenerateNotes["GitHub Generate<br/>Release Notes"]
    
    Template --> DraftRelease["Draft GitHub Release"]
    Changelog --> DraftRelease
    ExampleImages --> DraftRelease
    GenerateNotes --> DraftRelease
    Artifacts --> AttachAssets["Attach Assets"]
    DraftRelease --> AttachAssets
    AttachAssets --> PublishRelease["Publish Release"]
```

Example images markdown is generated by iterating through example directories and calling `make echo-image-tag`:

```makefile
example-image-markdown.%:
    @cd $(agones_path)/examples/$* && \
    tag=$$(make -silent echo-image-tag) && \
    echo "- [$$tag](https://$$tag)"
```

**Sources:** [build/includes/release.mk:29-44](), [docs/governance/templates/release_issue.md:31-34,65-67]()

## Deprecated Image Tagging

After a release, images from the previous version are tagged as deprecated using `make tag-deprecated-images VERSION={version}`:

```mermaid
graph TB
    CurrentVersion["Current Version<br/>(e.g., 1.53.0)"]
    PrevScript["previousversion/main.go"]
    PrevVersion["Previous Version<br/>(e.g., 1.52.2)"]
    
    Images["agones-controller<br/>agones-extensions<br/>agones-sdk<br/>agones-allocator<br/>agones-ping<br/>agones-processor"]
    
    TagCmd["gcloud artifacts docker tags add<br/>SOURCE_IMAGE<br/>deprecated-public-image-VERSION"]
    
    CurrentVersion --> PrevScript
    PrevScript --> PrevVersion
    PrevVersion --> Images
    Images --> TagCmd
```

This tags previous version images with `deprecated-public-image-{version}` to indicate they are no longer actively maintained.

**Sources:** [build/includes/release.mk:119-133](), [docs/governance/templates/release_issue.md:60-61]()

## Post-Release Version Updates

After publishing the release, the `main` branch is updated to the next development version:

### For Minor Releases

```mermaid
graph LR
    Released["1.53.0<br/>(just released)"]
    NextDev["1.54.0-dev<br/>(next development)"]
    
    Released -->|"sdk-update-version<br/>release_stage=after"| NextDev
```

This increments the minor version and adds the `-dev` suffix.

**Sources:** [docs/governance/templates/release_issue.md:72-75]()

### Additional Post-Release Updates

Several other version references must be updated:

| File | Update | Purpose |
|------|--------|---------|
| `test/sdk/go/Makefile` | Set `release_version` to `{version}` | SDK Go test versioning |
| `test/upgrade/Makefile` | Increment `base_version` to `{version}+1` | Upgrade test baseline |
| `cloudbuild.yaml` | Increment `_BASE_VERSION` to `{version}+1` | CI/CD version baseline |
| `test/upgrade/versionMap.yaml` | Update `ReleaseVersion` and version mappings | Kubernetes version support matrix |

**Sources:** [docs/governance/templates/release_issue.md:76-86]()

## Release Artifacts Distribution

Final artifact distribution occurs through multiple channels:

```mermaid
graph TB
    Release["GitHub Release<br/>v1.53.0"]
    
    DockerImages["Docker Images<br/>us-docker.pkg.dev/agones-images/release"]
    HelmChart["Helm Chart<br/>gs://agones-chart"]
    NPMPackage["npm Package<br/>@google-cloud/agones-sdk"]
    NuGetPackage["NuGet Package<br/>AgonesSDK"]
    CratesPackage["crates.io Package<br/>agones"]
    ZipArtifacts["Zip Archives<br/>gs://PROJECT_ID-agones-releases"]
    
    Release --> DockerImages
    Release --> HelmChart
    Release --> NPMPackage
    Release --> NuGetPackage
    Release --> CratesPackage
    Release --> ZipArtifacts
    
    Users["End Users"]
    
    DockerImages --> Users
    HelmChart --> Users
    NPMPackage --> Developers["SDK Developers"]
    NuGetPackage --> Developers
    CratesPackage --> Developers
    ZipArtifacts --> Users
```

All artifacts are publicly accessible and do not require authentication to download.

**Sources:** [docs/governance/templates/release.md:15-32]()

## Site Configuration Updates

Website configuration must be synchronized during releases using `make site-config-update-version release_stage={minor|patch}`:

```mermaid
graph TB
    ConfigFile["site/config.toml"]
    
    DevParams["[params] dev_*<br/>Current K8s versions"]
    ProdParams["[params] production<br/>Previous K8s versions"]
    
    Script["site-config-update-version/main.go"]
    
    CopyValues["Copy dev_* values<br/>to production params"]
    UpdateVersions["Update supported_k8s<br/>k8s_api_version<br/>cluster versions"]
    
    ConfigFile --> DevParams
    ConfigFile --> ProdParams
    
    DevParams --> Script
    ProdParams --> Script
    
    Script --> CopyValues
    CopyValues --> UpdateVersions
    UpdateVersions --> ConfigFile
```

For minor releases, this copies all `dev_*` parameters to their production counterparts, ensuring the documentation reflects the newly released version's Kubernetes support.

**Sources:** [build/scripts/site-config-update-version/main.go:51-162](), [build/includes/website.mk:135-137]()

---

