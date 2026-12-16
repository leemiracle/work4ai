<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 8 CI/CD Pipeline · fetched 2026-11-17 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document describes VidBee's continuous integration and deployment automation infrastructure. The CI/CD system orchestrates parallel builds for multiple platforms (Windows, macOS, Linux), handles browser extension publishing, and manages releases through GitHub Actions workflows.

For information about the actual build processes and tools, see [Build System](#6). For Docker deployment configuration, see [Docker Deployment](#7.3). For version management and changelog generation, see [Version Management](#7.4).

## Overview

VidBee implements a multi-workflow CI/CD system that automates validation, building, and deployment for three distinct targets:

| Target | Trigger | Workflow | Output |
|--------|---------|----------|--------|
| Desktop Application | Pull requests to `main` | `ci.yml` → `build.yml` | Validation artifacts |
| Desktop Application | Version tags (`v*.*.*`) | `release.yml` → `build.yml` | GitHub Release with platform installers |
| Browser Extension | Changes to `apps/extension/package.json` | `extension-publish.yml` | Chrome Web Store submission |
| Extension Build | Workflow call | `extension-build.yml` | Extension ZIP artifacts |

All workflows use GitHub Actions as the execution platform and leverage reusable workflow patterns to avoid duplication.

## Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request<br/>to main"]
        TAG["Git Tag Push<br/>v*.*.*"]
        MANUAL["workflow_dispatch<br/>Manual Trigger"]
        EXT_PUSH["Push to main<br/>apps/extension/package.json"]
    end
    
    subgraph "Primary Workflows"
        CI["ci.yml<br/>Pull Request CI"]
        RELEASE["release.yml<br/>Build and Release"]
        EXT_PUBLISH["extension-publish.yml<br/>Extension Publish"]
    end
    
    subgraph "Reusable Workflows"
        BUILD["build.yml<br/>Desktop Build<br/>(referenced, not shown)"]
        EXT_BUILD["extension-build.yml<br/>Extension Build"]
    end
    
    subgraph "Jobs and Steps"
        BUILD_JOB["build job<br/>Matrix: win, mac, linux"]
        RELEASE_JOB["release job<br/>Download artifacts<br/>Create GitHub Release"]
        DETECT_JOB["detect-version job<br/>Version comparison"]
        SUBMIT_JOB["submit job<br/>wxt submit"]
    end
    
    subgraph "Outputs"
        ARTIFACTS["Build Artifacts<br/>dist-windows, dist-macos, dist-linux"]
        GH_RELEASE["GitHub Release<br/>With all platform installers"]
        CHROME_STORE["Chrome Web Store<br/>Extension submission"]
        CF_NOTIFY["Cloudflare Pages<br/>Webhook notification"]
    end
    
    PR -->|triggers| CI
    TAG -->|triggers| RELEASE
    MANUAL -->|triggers| RELEASE
    EXT_PUSH -->|triggers| EXT_PUBLISH
    
    CI -->|uses with<br/>upload_artifacts: true| BUILD
    RELEASE -->|uses with<br/>upload_artifacts: true| BUILD
    RELEASE -->|needs: build| RELEASE_JOB
    
    BUILD -->|executes| BUILD_JOB
    BUILD_JOB -->|uploads| ARTIFACTS
    
    RELEASE_JOB -->|downloads| ARTIFACTS
    RELEASE_JOB -->|creates| GH_RELEASE
    RELEASE_JOB -->|notifies| CF_NOTIFY
    
    EXT_PUBLISH -->|executes| DETECT_JOB
    DETECT_JOB -->|if version changed| SUBMIT_JOB
    SUBMIT_JOB -->|submits to| CHROME_STORE
```

**Sources:** [.github/workflows/ci.yml:1-12](), [.github/workflows/release.yml:1-53](), [.github/workflows/extension-publish.yml:1-85]()

## Pull Request CI Workflow

The `ci.yml` workflow validates all pull requests targeting the `main` branch by delegating to the reusable `build.yml` workflow.

### Workflow Configuration

```mermaid
graph LR
    TRIGGER["Pull Request Event<br/>branches: [main]"]
    BUILD_CALL["uses: ./.github/workflows/build.yml<br/>with:<br/>  upload_artifacts: true"]
    VALIDATION["Build Validation<br/>All platforms pass"]
    
    TRIGGER --> BUILD_CALL
    BUILD_CALL --> VALIDATION
```

The workflow executes a single job that references the reusable build workflow:

- **Trigger:** Pull request events targeting `main` ([.github/workflows/ci.yml:4-5]())
- **Job:** `build` job that uses `./.github/workflows/build.yml` ([.github/workflows/ci.yml:8-9]())
- **Parameters:** Sets `upload_artifacts: true` to enable artifact storage ([.github/workflows/ci.yml:11]())
- **Secrets:** Inherits all repository secrets implicitly for code signing and notarization

This approach ensures that pull request builds are identical to release builds, catching platform-specific issues before merge.

**Sources:** [.github/workflows/ci.yml:1-12]()

## Desktop Release Workflow

The `release.yml` workflow orchestrates the complete release process for the desktop application, from building platform-specific installers to publishing GitHub Releases.

### Trigger Conditions

The workflow activates on two event types:

1. **Tag Push:** Any tag matching the pattern `v*.*.*` (e.g., `v1.2.3`) ([.github/workflows/release.yml:5-6]())
2. **Manual Dispatch:** Via GitHub UI or API using `workflow_dispatch` ([.github/workflows/release.yml:7]())

### Job Structure

```mermaid
graph TB
    subgraph "build Job"
        BUILD_USES["uses: ./.github/workflows/build.yml<br/>with:<br/>  upload_artifacts: true<br/>secrets: inherit"]
        BUILD_MATRIX["Matrix Strategy<br/>windows-latest<br/>macos-latest<br/>ubuntu-latest"]
        BUILD_OUTPUT["Artifacts:<br/>dist-windows<br/>dist-macos<br/>dist-linux"]
    end
    
    subgraph "release Job"
        CHECKOUT["actions/checkout@v4"]
        DOWNLOAD["actions/download-artifact@v4<br/>pattern: dist-*<br/>merge-multiple: true<br/>path: dist/"]
        GH_RELEASE["softprops/action-gh-release@v1<br/>generate_release_notes: true"]
        CF_WEBHOOK["curl -X POST<br/>CLOUDFLARE_WEBHOOK_URL"]
    end
    
    BUILD_USES --> BUILD_MATRIX
    BUILD_MATRIX --> BUILD_OUTPUT
    BUILD_OUTPUT -->|needs: build| CHECKOUT
    CHECKOUT --> DOWNLOAD
    DOWNLOAD --> GH_RELEASE
    GH_RELEASE --> CF_WEBHOOK
```

**Build Job** ([.github/workflows/release.yml:10-14]()):
- Delegates to `./.github/workflows/build.yml` reusable workflow
- Enables artifact upload with `upload_artifacts: true` parameter
- Inherits all repository secrets for code signing (macOS certificates, etc.)
- Produces platform-specific distributables in separate artifact uploads

**Release Job** ([.github/workflows/release.yml:16-52]()):
- **Depends on:** Successful completion of `build` job ([.github/workflows/release.yml:17]())
- **Runner:** Ubuntu latest ([.github/workflows/release.yml:18]())
- **Steps:**
  1. Repository checkout ([.github/workflows/release.yml:20-21]())
  2. Download all build artifacts matching `dist-*` pattern ([.github/workflows/release.yml:23-28]())
  3. Create GitHub Release with auto-generated release notes ([.github/workflows/release.yml:30-46]())
  4. Notify Cloudflare Pages webhook for documentation updates ([.github/workflows/release.yml:48-52]())

### Release Assets

The GitHub Release includes all platform installers and metadata files ([.github/workflows/release.yml:34-44]()):

| File Pattern | Description |
|--------------|-------------|
| `*.exe` | Windows installer (NSIS) |
| `*.zip` | Windows portable archive |
| `*.dmg` | macOS disk image (notarized) |
| `*.AppImage` | Linux universal binary |
| `*.snap` | Ubuntu Snap package |
| `*.deb` | Debian package |
| `*.rpm` | Red Hat package |
| `*.tar.gz` | Generic Linux archive |
| `*.yml` | Update manifests for auto-updater |
| `*.blockmap` | Differential update files |

### Cloudflare Pages Notification

After creating the release, the workflow triggers a Cloudflare Pages rebuild via webhook ([.github/workflows/release.yml:48-52]()):

```bash
curl -X POST "$CLOUDFLARE_WEBHOOK_URL"
```

This ensures the documentation site reflects the latest release immediately.

**Sources:** [.github/workflows/release.yml:1-53]()

## Browser Extension Publishing

The `extension-publish.yml` workflow automates Chrome Web Store submissions when the extension version changes.

### Version Detection System

```mermaid
graph TB
    subgraph "Trigger Conditions"
        PUSH["Push to main<br/>paths: apps/extension/package.json"]
        ENABLE_CHECK["vars.ENABLE_EXTENSION_CI == 'true'"]
    end
    
    subgraph "detect-version Job"
        CHECKOUT1["actions/checkout@v4<br/>fetch-depth: 0"]
        GET_CURRENT["current_version =<br/>JSON.parse(package.json).version"]
        GET_PREVIOUS["previous_version =<br/>git show before_sha:package.json"]
        COMPARE["Compare Versions<br/>if current == previous:<br/>  changed=false<br/>else:<br/>  changed=true"]
        OUTPUTS["Job Outputs:<br/>changed<br/>current_version<br/>previous_version"]
    end
    
    subgraph "submit Job"
        CONDITION["if: changed == 'true'"]
        INSTALL["pnpm install<br/>--filter ./apps/extension..."]
        BUILD["pnpm build"]
        ZIP["pnpm zip"]
        SUBMIT["wxt submit<br/>--chrome-zip .output/*-chrome.zip"]
    end
    
    PUSH --> ENABLE_CHECK
    ENABLE_CHECK -->|enabled| CHECKOUT1
    CHECKOUT1 --> GET_CURRENT
    CHECKOUT1 --> GET_PREVIOUS
    GET_CURRENT --> COMPARE
    GET_PREVIOUS --> COMPARE
    COMPARE --> OUTPUTS
    OUTPUTS --> CONDITION
    CONDITION -->|true| INSTALL
    INSTALL --> BUILD
    BUILD --> ZIP
    ZIP --> SUBMIT
```

### Smart Version Detection

The workflow implements intelligent version detection to avoid unnecessary submissions ([.github/workflows/extension-publish.yml:10-44]()):

1. **Fetch Repository History:** Uses `fetch-depth: 0` to access previous commits ([.github/workflows/extension-publish.yml:20-21]())
2. **Extract Current Version:** Parses `apps/extension/package.json` using Node.js ([.github/workflows/extension-publish.yml:29]())
3. **Extract Previous Version:** Uses `git show` to read package.json from the commit before the push ([.github/workflows/extension-publish.yml:31-33]())
4. **Compare Versions:** Sets `changed=false` if versions match, preventing redundant builds ([.github/workflows/extension-publish.yml:38-40]())

This optimization is critical because the workflow triggers on **every** push to `apps/extension/package.json`, but should only submit when the version number actually changes.

### Build and Submission Process

The `submit` job executes only when version changes are detected ([.github/workflows/extension-publish.yml:45-85]()):

**Environment Setup:**
- Uses pnpm 8 and Node.js 22 ([.github/workflows/extension-publish.yml:53-62]())
- Installs dependencies with workspace filter: `--filter ./apps/extension...` ([.github/workflows/extension-publish.yml:66]())

**Build Steps:**
1. **Build:** `pnpm --filter ./apps/extension build` compiles the extension using `wxt` ([.github/workflows/extension-publish.yml:69]())
2. **Package:** `pnpm --filter ./apps/extension zip` creates ZIP archives ([.github/workflows/extension-publish.yml:72]())
3. **Submit:** `wxt submit --chrome-zip .output/*-chrome.zip` uploads to Chrome Web Store ([.github/workflows/extension-publish.yml:76-77]())

**Chrome Web Store Configuration:**
The submission uses OAuth 2.0 credentials stored as repository secrets ([.github/workflows/extension-publish.yml:78-84]()):
- `CHROME_EXTENSION_ID`: Extension identifier
- `CHROME_CLIENT_ID`: OAuth client ID
- `CHROME_CLIENT_SECRET`: OAuth client secret
- `CHROME_REFRESH_TOKEN`: Long-lived refresh token
- `CHROME_PUBLISH_TARGET: "default"`: Target trusted testers or production
- `CHROME_SKIP_SUBMIT_REVIEW: false`: Automatically submit for review

**Sources:** [.github/workflows/extension-publish.yml:1-85]()

## Extension Build Workflow

The `extension-build.yml` is a reusable workflow that can be called by other workflows to build extension artifacts without submitting them.

### Workflow Interface

```mermaid
graph TB
    CALLER["Calling Workflow"]
    WORKFLOW["extension-build.yml<br/>workflow_call"]
    INPUT["Input:<br/>upload_artifacts: boolean<br/>default: false"]
    
    subgraph "Build Steps"
        SETUP["Setup:<br/>pnpm 8 + Node.js 22"]
        INSTALL["pnpm install<br/>--filter ./apps/extension..."]
        BUILD["pnpm build"]
        ZIP["pnpm zip"]
        UPLOAD["actions/upload-artifact@v4<br/>if upload_artifacts == true"]
    end
    
    OUTPUT["Artifact:<br/>dist-extension<br/>apps/extension/.output/*.zip<br/>retention-days: 1"]
    
    CALLER -->|uses| WORKFLOW
    WORKFLOW --> INPUT
    INPUT --> SETUP
    SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> ZIP
    ZIP --> UPLOAD
    UPLOAD --> OUTPUT
```

**Input Parameter** ([.github/workflows/extension-build.yml:5-10]()):
- `upload_artifacts`: Boolean flag controlling artifact upload (default: `false`)
- Allows callers to build extension without artifact overhead for validation

**Artifact Configuration** ([.github/workflows/extension-build.yml:40-47]()):
- **Name:** `dist-extension` (follows `dist-*` naming convention)
- **Path:** `apps/extension/.output/*.zip` (all generated ZIP files)
- **Retention:** 1 day (minimal storage cost for CI artifacts)
- **Validation:** `if-no-files-found: error` ensures build produced output

This reusable workflow enables extension builds to be integrated into the main build matrix or executed independently.

**Sources:** [.github/workflows/extension-build.yml:1-48]()

## Build Artifacts and Retention

### Artifact Naming Convention

All workflows follow a consistent naming pattern for uploaded artifacts:

| Artifact Name | Contents | Workflow |
|---------------|----------|----------|
| `dist-windows` | Windows `.exe`, `.zip`, `.yml`, `.blockmap` | `build.yml` (matrix: windows-latest) |
| `dist-macos` | macOS `.dmg` (notarized), `.zip`, `.yml`, `.blockmap` | `build.yml` (matrix: macos-latest) |
| `dist-linux` | Linux `.AppImage`, `.snap`, `.deb`, `.rpm`, `.tar.gz` | `build.yml` (matrix: ubuntu-latest) |
| `dist-extension` | Extension `.zip` files | `extension-build.yml` |

The `dist-*` prefix enables the `release` job to download all build artifacts with a single pattern match ([.github/workflows/release.yml:26]()):

```yaml
pattern: dist-*
merge-multiple: true
path: dist/
```

### Retention Policies

| Context | Retention Period | Rationale |
|---------|-----------------|-----------|
| Pull Request CI | 1 day | Validation only; no long-term storage needed |
| Extension Build | 1 day | Intermediate artifacts for submission |
| Release Artifacts | Permanent | Published to GitHub Releases, not workflow artifacts |

GitHub Actions artifacts are automatically deleted after their retention period. Release assets uploaded to GitHub Releases have no expiration.

**Sources:** [.github/workflows/release.yml:23-28](), [.github/workflows/extension-build.yml:46]()

## Secrets and Environment Variables

### Required Secrets

The CI/CD pipeline requires several repository secrets for authentication and signing:

#### Desktop Application Secrets

| Secret Name | Purpose | Used In |
|-------------|---------|---------|
| `ACCESS_TOKEN` | GitHub Personal Access Token for creating releases | `release.yml` |
| `CLOUDFLARE_WEBHOOK_URL` | Webhook URL for triggering Cloudflare Pages rebuilds | `release.yml` |

#### macOS Code Signing Secrets

Referenced by `build.yml` workflow (not shown in provided files, but standard in Electron builds):

| Secret Name | Purpose |
|-------------|---------|
| `CSC_LINK` | Base64-encoded P12 certificate file |
| `CSC_KEY_PASSWORD` | Password for P12 certificate |
| `APPLE_ID` | Apple ID email for notarization |
| `APPLE_APP_SPECIFIC_PASSWORD` | App-specific password for notarization |
| `APPLE_TEAM_ID` | Apple Developer Team ID |

#### Chrome Web Store Secrets

| Secret Name | Purpose | Used In |
|-------------|---------|---------|
| `CHROME_EXTENSION_ID` | Chrome Web Store extension ID | `extension-publish.yml` |
| `CHROME_CLIENT_ID` | OAuth 2.0 client ID | `extension-publish.yml` |
| `CHROME_CLIENT_SECRET` | OAuth 2.0 client secret | `extension-publish.yml` |
| `CHROME_REFRESH_TOKEN` | OAuth 2.0 refresh token for automated submissions | `extension-publish.yml` |

### Repository Variables

| Variable Name | Purpose | Used In |
|---------------|---------|---------|
| `ENABLE_EXTENSION_CI` | Feature flag to enable/disable extension publishing | `extension-publish.yml` |

Setting `ENABLE_EXTENSION_CI` to `'true'` activates the extension pipeline. This allows repositories to fork VidBee without automatic Chrome Web Store submissions.

**Sources:** [.github/workflows/release.yml:46,50](), [.github/workflows/extension-publish.yml:11,46,79-84]()

## Workflow Dependencies and Execution Flow

### Desktop Release Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant CI as "ci.yml / release.yml"
    participant Build as "build.yml"
    participant GH as "GitHub Releases"
    participant CF as "Cloudflare Pages"
    
    Dev->>Git: "Push tag v1.2.3"
    Git->>CI: "Trigger release.yml"
    CI->>Build: "Call build.yml<br/>(matrix: win, mac, linux)"
    Build->>Build: "Platform builds in parallel"
    Build->>CI: "Upload dist-windows, dist-macos, dist-linux"
    CI->>CI: "Download all dist-* artifacts"
    CI->>GH: "Create release with artifacts"
    CI->>CF: "POST webhook notification"
    CF->>CF: "Rebuild documentation site"
```

**Execution Order:**
1. Developer pushes version tag or triggers manual workflow
2. `release.yml` calls `build.yml` with `upload_artifacts: true`
3. `build.yml` executes matrix strategy (3 parallel jobs)
4. Each platform job uploads its artifacts with `dist-{platform}` naming
5. `release` job waits for all builds (`needs: [build]`)
6. Downloads all artifacts matching `dist-*` pattern into `dist/` directory
7. Creates GitHub Release using `softprops/action-gh-release@v1`
8. Notifies Cloudflare Pages webhook to trigger documentation rebuild

**Sources:** [.github/workflows/release.yml:10-52]()

### Extension Publishing Pipeline

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant Detect as "detect-version job"
    participant Submit as "submit job"
    participant CWS as "Chrome Web Store"
    
    Dev->>Git: "Push package.json with version bump"
    Git->>Detect: "Trigger extension-publish.yml"
    Detect->>Detect: "git show before_sha:package.json"
    Detect->>Detect: "Compare versions"
    alt "Version changed"
        Detect->>Submit: "Set changed=true"
        Submit->>Submit: "pnpm install + build + zip"
        Submit->>CWS: "wxt submit with OAuth credentials"
        CWS->>CWS: "Queue for review"
    else "Version unchanged"
        Detect->>Git: "Skip submission"
    end
```

**Execution Order:**
1. Developer commits changes to `apps/extension/package.json` on `main` branch
2. `detect-version` job executes unconditionally (if `ENABLE_EXTENSION_CI` is enabled)
3. Compares current version with previous commit's version
4. Sets `changed` output to `true` or `false`
5. `submit` job runs conditionally: `if: changed == 'true'`
6. Builds extension and submits to Chrome Web Store using `wxt submit`

**Sources:** [.github/workflows/extension-publish.yml:1-85]()

## Integration with Build System

The CI/CD workflows integrate with the build system documented in [Build System](#6):

- **Desktop Builds:** Delegate to `build.yml` which invokes `electron-builder` for platform-specific packaging (see [Desktop Application Builds](#6.2))
- **Binary Bundling:** Download and include `yt-dlp` and `ffmpeg` binaries during build (see [External Binary Management](#6.3))
- **Code Signing:** Execute macOS notarization with `xcrun notarytool` (see [macOS Code Signing and Notarization](#6.4))
- **Extension Builds:** Use `wxt` tooling for browser extension compilation (see [Extension Build Process](#6.6))

The separation of concerns allows the CI workflows to focus on orchestration while build scripts handle platform-specific compilation details.

**Sources:** [CONTRIBUTING.md:57-61](), [.github/workflows/release.yml:10-14]()

---

