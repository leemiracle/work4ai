<!-- source: DeepWiki mcp.deepwiki.com · repo nexmoe/VidBee · page 7 Release and Deployment · fetched 2026-11-17 -->

# Release and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/release-skills/SKILL.md](.agents/skills/release-skills/SKILL.md)
- [.github/workflows/extension-build.yml](.github/workflows/extension-build.yml)
- [.github/workflows/extension-publish.yml](.github/workflows/extension-publish.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This document describes the release and deployment processes for all VidBee applications. VidBee employs multiple release pipelines for different deployment targets: desktop applications (Windows, macOS, Linux), browser extensions (Chrome Web Store), and containerized web services (Docker). Each pipeline is automated through GitHub Actions workflows with specific triggers and artifact handling.

For build system details including platform-specific compilation and binary bundling, see [Build System](#6). For CI/CD validation workflows, see [CI/CD Pipeline](#8).

## Release Workflows Overview

VidBee uses three distinct release workflows, each triggered by different events and targeting specific deployment platforms:

```mermaid
graph TB
    subgraph "Release Triggers"
        TAG["Git Tag Push<br/>v*.*.*"]
        PKG_CHANGE["Extension package.json<br/>Version Change"]
        MANUAL["Manual Workflow<br/>Dispatch"]
    end
    
    subgraph "Release Workflows"
        DESKTOP_RELEASE["release.yml<br/>Desktop Release Workflow"]
        EXT_PUBLISH["extension-publish.yml<br/>Extension Publishing"]
        DOCKER_BUILD["build.yml<br/>Docker Image Build"]
    end
    
    subgraph "Build Process"
        REUSABLE_BUILD["build.yml<br/>Reusable Build Workflow"]
        EXT_BUILD["extension-build.yml<br/>Extension Build"]
        MATRIX["Matrix Strategy<br/>Windows, macOS, Linux"]
    end
    
    subgraph "Artifacts & Outputs"
        GH_RELEASE["GitHub Releases<br/>Desktop Installers"]
        CHROME_STORE["Chrome Web Store<br/>Extension Package"]
        GHCR["GitHub Container Registry<br/>ghcr.io/nexmoe/vidbee-*"]
    end
    
    subgraph "Deployment Targets"
        END_USERS["End Users<br/>Desktop Downloads"]
        BROWSER_USERS["Browser Users<br/>Extension Install"]
        DOCKER_DEPLOY["Docker Compose<br/>Self-Hosted Instances"]
    end
    
    TAG --> DESKTOP_RELEASE
    MANUAL --> DESKTOP_RELEASE
    DESKTOP_RELEASE --> REUSABLE_BUILD
    REUSABLE_BUILD --> MATRIX
    MATRIX --> GH_RELEASE
    
    PKG_CHANGE --> EXT_PUBLISH
    EXT_PUBLISH --> EXT_BUILD
    EXT_BUILD --> CHROME_STORE
    
    REUSABLE_BUILD --> DOCKER_BUILD
    DOCKER_BUILD --> GHCR
    
    GH_RELEASE --> END_USERS
    CHROME_STORE --> BROWSER_USERS
    GHCR --> DOCKER_DEPLOY
    
    DESKTOP_RELEASE -.->|"Triggers"| CF_NOTIFY["Cloudflare Pages<br/>Webhook Notification"]
```

**Sources:** [.github/workflows/release.yml:1-53](), [.github/workflows/extension-publish.yml:1-85](), [.github/workflows/extension-build.yml:1-48]()

## Desktop Application Releases

The desktop release process is triggered when a version tag matching the pattern `v*.*.*` is pushed to the repository, or via manual workflow dispatch. This workflow orchestrates building platform-specific installers and publishing them to GitHub Releases.

### Release Workflow Architecture

```mermaid
graph TB
    subgraph "Workflow Entry: release.yml"
        TRIGGER["Trigger Events<br/>tags: v*.*.*<br/>workflow_dispatch"]
        BUILD_JOB["Build Job<br/>Delegates to build.yml"]
        RELEASE_JOB["Release Job<br/>Creates GitHub Release"]
    end
    
    subgraph "Build Stage"
        BUILD_MATRIX["Matrix Builds<br/>windows-latest<br/>macos-latest<br/>ubuntu-latest"]
        ARTIFACTS["Artifact Upload<br/>dist-windows<br/>dist-macos<br/>dist-linux"]
    end
    
    subgraph "Release Stage"
        CHECKOUT["Checkout Repository"]
        DOWNLOAD["Download Artifacts<br/>Pattern: dist-*<br/>Merge to dist/"]
        CREATE_RELEASE["Create GitHub Release<br/>softprops/action-gh-release"]
        NOTIFY["Notify Cloudflare Pages<br/>Webhook POST"]
    end
    
    subgraph "Release Artifacts"
        WIN_FILES["Windows<br/>*.exe, *.zip"]
        MAC_FILES["macOS<br/>*.dmg"]
        LINUX_FILES["Linux<br/>*.AppImage, *.snap<br/>*.deb, *.rpm"]
        META_FILES["Metadata<br/>*.yml, *.blockmap"]
    end
    
    TRIGGER --> BUILD_JOB
    BUILD_JOB --> BUILD_MATRIX
    BUILD_MATRIX --> ARTIFACTS
    
    ARTIFACTS --> RELEASE_JOB
    RELEASE_JOB --> CHECKOUT
    CHECKOUT --> DOWNLOAD
    DOWNLOAD --> CREATE_RELEASE
    CREATE_RELEASE --> NOTIFY
    
    CREATE_RELEASE --> WIN_FILES
    CREATE_RELEASE --> MAC_FILES
    CREATE_RELEASE --> LINUX_FILES
    CREATE_RELEASE --> META_FILES
```

**Sources:** [.github/workflows/release.yml:1-53]()

### Workflow Steps

The release workflow consists of two primary jobs defined in [.github/workflows/release.yml:10-53]():

**1. Build Job** [.github/workflows/release.yml:10-14]()

Delegates to the reusable `build.yml` workflow with `upload_artifacts: true`, which triggers platform-specific builds via matrix strategy. Each platform produces its own artifact set:
- **Windows**: `.exe` installer, `.zip` portable package
- **macOS**: `.dmg` disk image (code-signed and notarized)
- **Linux**: `.AppImage`, `.snap`, `.deb`, `.rpm` packages

For detailed build process documentation, see [Desktop Application Builds](#6.2).

**2. Release Job** [.github/workflows/release.yml:16-52]()

Executes after successful builds and performs the following steps:

| Step | Action | Implementation |
|------|--------|----------------|
| Checkout | Clone repository | `actions/checkout@v4` |
| Download | Fetch all `dist-*` artifacts | `actions/download-artifact@v4` with pattern merge |
| Release | Create GitHub Release | `softprops/action-gh-release@v1` |
| Notify | Trigger Cloudflare rebuild | `curl -X POST` to webhook URL |

**Artifact Download Configuration** [.github/workflows/release.yml:23-28]()

```yaml
pattern: dist-*
merge-multiple: true
path: dist/
```

This configuration merges artifacts from all platform builds into a single `dist/` directory.

**GitHub Release Creation** [.github/workflows/release.yml:30-46]()

The release is created using `softprops/action-gh-release` with:
- **Automatic release notes** generated from commits between tags
- **All platform artifacts** uploaded as release assets
- **Custom GitHub token** (`ACCESS_TOKEN` secret) for extended permissions

The workflow uploads all files matching these patterns:
```
dist/*.exe
dist/*.zip
dist/*.dmg
dist/*.AppImage
dist/*.snap
dist/*.deb
dist/*.rpm
dist/*.tar.gz
dist/*.yml
dist/*.blockmap
```

**Cloudflare Pages Notification** [.github/workflows/release.yml:48-52]()

After release creation, a POST request is sent to Cloudflare Pages webhook to trigger documentation site rebuild, ensuring the docs site reflects the latest release.

**Sources:** [.github/workflows/release.yml:10-53]()

## Browser Extension Publishing

The browser extension release process is fully automated and triggered by version changes in `apps/extension/package.json`. The workflow implements intelligent version detection to avoid unnecessary submissions.

### Extension Publishing Architecture

```mermaid
graph TB
    subgraph "Trigger Detection"
        COMMIT["Push to main Branch"]
        PATH_FILTER["Path Filter<br/>apps/extension/package.json"]
        ENV_CHECK["Environment Variable<br/>ENABLE_EXTENSION_CI"]
    end
    
    subgraph "Version Detection Job"
        CHECKOUT1["Checkout with History<br/>fetch-depth: 0"]
        VERSION_CHECK["Version Check Script<br/>Compare Current vs Previous"]
        PARSE_CURRENT["Parse Current Version<br/>JSON.parse package.json"]
        PARSE_PREVIOUS["Parse Previous Version<br/>git show before_sha"]
        OUTPUT["Job Outputs<br/>changed, current_version, previous_version"]
    end
    
    subgraph "Submit Job"
        CHECKOUT2["Checkout Repository"]
        PNPM_SETUP["Install pnpm 8"]
        NODE_SETUP["Install Node.js 22"]
        INSTALL["Install Dependencies<br/>--filter ./apps/extension..."]
        BUILD["Build Extension<br/>wxt build"]
        ZIP["Create Zip Package<br/>wxt zip"]
        SUBMIT["Submit to Chrome Store<br/>wxt submit"]
    end
    
    subgraph "Chrome Web Store"
        OAUTH["OAuth 2.0 Authentication<br/>CLIENT_ID, CLIENT_SECRET<br/>REFRESH_TOKEN"]
        UPLOAD["Extension Upload<br/>EXTENSION_ID"]
        REVIEW["Auto-Submit for Review<br/>SKIP_SUBMIT_REVIEW: false"]
    end
    
    COMMIT --> PATH_FILTER
    PATH_FILTER --> ENV_CHECK
    ENV_CHECK --> CHECKOUT1
    CHECKOUT1 --> VERSION_CHECK
    VERSION_CHECK --> PARSE_CURRENT
    VERSION_CHECK --> PARSE_PREVIOUS
    PARSE_CURRENT --> OUTPUT
    PARSE_PREVIOUS --> OUTPUT
    
    OUTPUT -->|"changed=true"| CHECKOUT2
    CHECKOUT2 --> PNPM_SETUP
    PNPM_SETUP --> NODE_SETUP
    NODE_SETUP --> INSTALL
    INSTALL --> BUILD
    BUILD --> ZIP
    ZIP --> SUBMIT
    
    SUBMIT --> OAUTH
    OAUTH --> UPLOAD
    UPLOAD --> REVIEW
```

**Sources:** [.github/workflows/extension-publish.yml:1-85]()

### Version Detection Job

The first job implements smart version change detection [.github/workflows/extension-publish.yml:10-43]():

**Conditional Execution**

The workflow only runs if `ENABLE_EXTENSION_CI` variable is set to `'true'` [.github/workflows/extension-publish.yml:11]().

**Version Comparison Logic** [.github/workflows/extension-publish.yml:23-43]()

The version check script performs the following operations:

1. **Extract current version** from `apps/extension/package.json`:
   ```bash
   current_version=$(node -e "const fs = require('fs'); const v = JSON.parse(fs.readFileSync('apps/extension/package.json', 'utf8')).version; process.stdout.write(v);")
   ```

2. **Extract previous version** from the commit before push:
   ```bash
   before_sha="${{ github.event.before }}"
   previous_version=$(git show "${before_sha}:apps/extension/package.json" | node -e "...")
   ```

3. **Compare versions** and set output:
   ```bash
   if [[ -n "${previous_version}" && "${current_version}" == "${previous_version}" ]]; then
     echo "changed=false" >> "$GITHUB_OUTPUT"
   else
     echo "changed=true" >> "$GITHUB_OUTPUT"
   fi
   ```

This prevents unnecessary Chrome Web Store submissions when the extension code changes but the version remains the same.

**Sources:** [.github/workflows/extension-publish.yml:10-43]()

### Submit Job

The submission job executes only if the version has changed [.github/workflows/extension-publish.yml:45-85]():

| Step | Purpose | Command |
|------|---------|---------|
| Install dependencies | Filter to extension workspace | `pnpm install --filter ./apps/extension...` |
| Build extension | Compile for production | `pnpm --filter ./apps/extension build` |
| Create zip | Package for submission | `pnpm --filter ./apps/extension zip` |
| Submit to store | Upload and request review | `wxt submit --chrome-zip .output/*-chrome.zip` |

**Chrome Web Store Submission** [.github/workflows/extension-publish.yml:74-84]()

The `wxt submit` command requires four GitHub secrets for OAuth 2.0 authentication:

| Secret | Purpose |
|--------|---------|
| `CHROME_EXTENSION_ID` | Unique extension identifier |
| `CHROME_CLIENT_ID` | OAuth 2.0 client ID |
| `CHROME_CLIENT_SECRET` | OAuth 2.0 client secret |
| `CHROME_REFRESH_TOKEN` | Long-lived refresh token |

The submission is configured to:
- **Target**: `default` (production channel)
- **Auto-submit for review**: `true` (immediately request review after upload)

**Sources:** [.github/workflows/extension-publish.yml:45-85]()

## Docker Deployment

VidBee's web platform (API and web client) can be deployed using Docker containers. The build process creates multi-stage Docker images that are pushed to GitHub Container Registry (GHCR).

### Docker Image Architecture

```mermaid
graph TB
    subgraph "Docker Build Process"
        DOCKERFILE_API["apps/api/Dockerfile<br/>Multi-Stage Build"]
        DOCKERFILE_WEB["apps/web/Dockerfile<br/>Multi-Stage Build"]
        
        subgraph "API Image Stages"
            API_BASE["Base Stage<br/>Node.js + pnpm"]
            API_DEPS["Dependencies Stage<br/>Install packages"]
            API_BUILD["Build Stage<br/>Compile TypeScript"]
            API_PROD["Production Stage<br/>Runtime only"]
        end
        
        subgraph "Web Image Stages"
            WEB_BASE["Base Stage<br/>Node.js + pnpm"]
            WEB_DEPS["Dependencies Stage<br/>Install packages"]
            WEB_BUILD["Build Stage<br/>Vite build"]
            WEB_PROD["Production Stage<br/>Static files + runtime"]
        end
    end
    
    subgraph "Container Registry"
        GHCR_API["ghcr.io/nexmoe/vidbee-api"]
        GHCR_WEB["ghcr.io/nexmoe/vidbee-web"]
    end
    
    subgraph "Docker Compose Orchestration"
        COMPOSE["docker-compose.yml"]
        
        subgraph "Services"
            API_SERVICE["api Service<br/>Port 3100<br/>Mounts: downloads, db"]
            WEB_SERVICE["web Service<br/>Port 3000<br/>Environment: API_URL"]
        end
        
        subgraph "Volumes"
            DOWNLOADS_VOL["vidbee-downloads<br/>Persistent Storage"]
            DB_VOL["vidbee-db<br/>SQLite Database"]
        end
    end
    
    subgraph "Environment Configuration"
        ENV_VARS["Environment Variables<br/>VIDBEE_API_PORT<br/>VIDBEE_DOWNLOAD_DIR<br/>DOWNLOAD_DIR"]
    end
    
    DOCKERFILE_API --> API_BASE
    API_BASE --> API_DEPS
    API_DEPS --> API_BUILD
    API_BUILD --> API_PROD
    API_PROD --> GHCR_API
    
    DOCKERFILE_WEB --> WEB_BASE
    WEB_BASE --> WEB_DEPS
    WEB_DEPS --> WEB_BUILD
    WEB_BUILD --> WEB_PROD
    WEB_PROD --> GHCR_WEB
    
    GHCR_API --> COMPOSE
    GHCR_WEB --> COMPOSE
    COMPOSE --> API_SERVICE
    COMPOSE --> WEB_SERVICE
    
    API_SERVICE --> DOWNLOADS_VOL
    API_SERVICE --> DB_VOL
    ENV_VARS --> API_SERVICE
    ENV_VARS --> WEB_SERVICE
```

**Sources:** Based on monorepo structure from high-level diagrams and Docker deployment patterns

### Docker Compose Configuration

The `docker-compose.yml` orchestrates both API and web services with persistent storage:

**Service Configuration**

| Service | Image | Port | Volumes | Purpose |
|---------|-------|------|---------|---------|
| `api` | `ghcr.io/nexmoe/vidbee-api` | 3100 | `vidbee-downloads`, `vidbee-db` | Fastify API server with download management |
| `web` | `ghcr.io/nexmoe/vidbee-web` | 3000 | None | TanStack Start web client |

**Volume Management**

Two named volumes provide persistence:

- **`vidbee-downloads`**: Stores downloaded video/audio files
- **`vidbee-db`**: Stores SQLite database (`vidbee.db`) with history and settings

**Environment Variables**

| Variable | Service | Purpose | Default |
|----------|---------|---------|---------|
| `VIDBEE_API_PORT` | api | API server port | 3100 |
| `VIDBEE_DOWNLOAD_DIR` | api | Download destination | `/data/downloads` |
| `DOWNLOAD_DIR` | api | Alternate download path | `/data/downloads` |
| `API_URL` | web | API endpoint URL | `http://api:3100` |

For complete environment variable reference, see [Environment Variables Reference](#11.2).

**Sources:** Based on web platform architecture from Diagram 3 and Docker deployment patterns

## Version Management

VidBee uses semantic versioning with automated changelog generation through the `release-skills` workflow automation system.

### Versioning Strategy

```mermaid
graph TB
    subgraph "Version Detection"
        DETECT["Auto-Detect Version File"]
        PKG_JSON["package.json"]
        TOML["pyproject.toml / Cargo.toml"]
        MARKETPLACE["marketplace.json"]
        VERSION_FILE["VERSION / version.txt"]
        
        DETECT --> PKG_JSON
        DETECT --> TOML
        DETECT --> MARKETPLACE
        DETECT --> VERSION_FILE
    end
    
    subgraph "Change Analysis"
        GIT_LOG["git log LAST_TAG..HEAD"]
        CATEGORIZE["Categorize Commits<br/>feat, fix, docs, etc."]
        BREAKING["Detect Breaking Changes<br/>BREAKING CHANGE prefix"]
    end
    
    subgraph "Version Bump Logic"
        BREAKING_BUMP["Breaking Changes<br/>Major Bump<br/>1.x.x → 2.0.0"]
        FEAT_BUMP["New Features<br/>Minor Bump<br/>1.2.x → 1.3.0"]
        DEFAULT_BUMP["Bug Fixes<br/>Patch Bump<br/>1.2.3 → 1.2.4"]
    end
    
    subgraph "Changelog Generation"
        DETECT_LANGS["Detect Changelog Files<br/>CHANGELOG*.md"]
        LANG_MAP["Language Detection<br/>en, zh, ja, ko, etc."]
        GEN_ENTRY["Generate Entries<br/>Per Language"]
        INSERT["Insert at File Head<br/>Preserve Existing"]
    end
    
    subgraph "Release Commit"
        STAGE["git add version + changelogs"]
        COMMIT["git commit -m chore: release vX.Y.Z"]
        TAG["git tag vX.Y.Z"]
        PUSH["git push origin main + tag"]
    end
    
    GIT_LOG --> CATEGORIZE
    CATEGORIZE --> BREAKING
    
    BREAKING -->|"Yes"| BREAKING_BUMP
    CATEGORIZE -->|"Has feat"| FEAT_BUMP
    CATEGORIZE -->|"Otherwise"| DEFAULT_BUMP
    
    BREAKING_BUMP --> DETECT_LANGS
    FEAT_BUMP --> DETECT_LANGS
    DEFAULT_BUMP --> DETECT_LANGS
    
    DETECT_LANGS --> LANG_MAP
    LANG_MAP --> GEN_ENTRY
    GEN_ENTRY --> INSERT
    
    INSERT --> STAGE
    STAGE --> COMMIT
    COMMIT --> TAG
    TAG --> PUSH
```

**Sources:** [.agents/skills/release-skills/SKILL.md:1-472]()

### Semantic Versioning Rules

Version bumps follow conventional commit analysis [.agents/skills/release-skills/SKILL.md:103-109]():

| Condition | Bump Type | Example |
|-----------|-----------|---------|
| Commit contains `BREAKING CHANGE` | Major | `1.5.3 → 2.0.0` |
| Commit type is `feat:` | Minor | `1.5.3 → 1.6.0` |
| Commit type is `fix:` or other | Patch | `1.5.3 → 1.5.4` |

User can override with flags: `--major`, `--minor`, or `--patch`.

### Changelog Generation

The release automation generates multi-language changelogs [.agents/skills/release-skills/SKILL.md:112-188]():

**Language Detection** [.agents/skills/release-skills/SKILL.md:51-63]()

Changelog files are detected by filename patterns:

| Pattern | Language |
|---------|----------|
| `CHANGELOG.md` (no suffix) | English (default) |
| `CHANGELOG.zh.md`, `CHANGELOG_CN.md` | Chinese |
| `CHANGELOG.ja.md`, `CHANGELOG_JP.md` | Japanese |
| `CHANGELOG.ko.md`, `CHANGELOG_KR.md` | Korean |
| `CHANGELOG.{lang}.md` | Corresponding language |

**Section Title Translations** [.agents/skills/release-skills/SKILL.md:130-138]()

| Type | English | Chinese | Japanese | Korean |
|------|---------|---------|----------|--------|
| `feat` | Features | 新功能 | 新機能 | 새로운 기능 |
| `fix` | Fixes | 修复 | 修正 | 수정 |
| `docs` | Documentation | 文档 | ドキュメント | 문서 |
| `refactor` | Refactor | 重构 | リファクタリング | 리팩토링 |
| `perf` | Performance | 性能优化 | パフォーマンス | 성능 |
| `breaking` | Breaking Changes | 破坏性变更 | 破壊的変更 | 주요 변경사항 |

**Changelog Format** [.agents/skills/release-skills/SKILL.md:140-156]()

Each changelog entry follows this structure:

```markdown
## {VERSION} - {YYYY-MM-DD}

### Features
- Description of new feature
- Description of third-party contribution (by @username)

### Fixes
- Description of fix
```

Only sections with changes are included.

**Third-Party Contributor Attribution** [.agents/skills/release-skills/SKILL.md:117-127]()

The workflow detects external contributors by:
1. Identifying merged PRs: `git log ${LAST_TAG}..HEAD --merges`
2. Querying PR author: `gh pr view <number> --json author`
3. Comparing against repo owner: `gh repo view --json owner`
4. Appending `(by @username)` for external contributions

**Sources:** [.agents/skills/release-skills/SKILL.md:1-472]()

### Release Commit Structure

The release process creates organized commits [.agents/skills/release-skills/SKILL.md:202-256]():

**Step 1: Group Changes by Module** [.agents/skills/release-skills/SKILL.md:202-227]()

Changes are grouped by affected skill/module:
- Files under `skills/<skill-name>/*` → Group by skill
- Root files → Group as "project"
- Multiple skills in one commit → Split into separate groups

**Step 2: Create Module Commits** [.agents/skills/release-skills/SKILL.md:238-256]()

Each module/skill gets its own commit:

```bash
git add skills/<skill-name>/*
git add README.md  # If documentation updated
git commit -m "<type>(<skill-name>): <description>"
```

Commit message format follows conventional commits:
- `<type>`: `feat`, `fix`, `refactor`, `docs`, `perf`, etc.
- `<scope>`: skill name or "project"
- `<description>`: Clear, meaningful description

**Step 3: Create Release Commit** [.agents/skills/release-skills/SKILL.md:316-342]()

After all module commits, create the release commit:

```bash
git add <version-file>
git add CHANGELOG*.md
git commit -m "chore: release v{VERSION}"
git tag v{VERSION}
git push origin main
git push origin v{VERSION}
```

**Sources:** [.agents/skills/release-skills/SKILL.md:202-342]()

### Release Configuration

Optional `.releaserc.yml` file can override defaults [.agents/skills/release-skills/SKILL.md:358-404]():

```yaml
# Version file (auto-detected if not specified)
version:
  file: package.json
  path: $.version

# Changelog files (auto-detected if not specified)
changelog:
  files:
    - path: CHANGELOG.md
      lang: en
    - path: CHANGELOG.zh.md
      lang: zh

  # Section mapping (type → changelog section)
  sections:
    feat: Features
    fix: Fixes
    docs: Documentation
    refactor: Refactor
    perf: Performance
    test: Tests
    chore: null  # Skip in changelog

# Commit message format
commit:
  message: "chore: release v{version}"

# Tag format
tag:
  prefix: v  # Results in v1.0.0
  sign: false

# Additional files to include in release commit
include:
  - README.md
  - package.json
```

**Sources:** [.agents/skills/release-skills/SKILL.md:358-404]()

---

