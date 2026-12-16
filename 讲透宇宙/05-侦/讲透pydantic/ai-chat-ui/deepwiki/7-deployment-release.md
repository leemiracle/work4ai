<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/ai-chat-ui · page 7 Deployment & Release · fetched 2026-11-25 -->

# Deployment & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.releaserc.json](.releaserc.json)
- [vite.config.ts](vite.config.ts)

</details>



This section covers the build, deployment, and release processes for the Pydantic AI Chat UI package. The system uses an automated CI/CD pipeline to build the frontend assets, publish them to npm, and deploy them to the jsDelivr CDN.

**Scope**: This documentation focuses on the frontend package deployment. The backend (`chatbot.server`) is not deployed as part of this package and must be self-hosted by users. For backend setup details, see [Backend Architecture](#3.2).

The deployment process consists of three main components:
- Production build generation using Vite
- Automated CI/CD pipeline via GitHub Actions
- Release automation using semantic-release

---

## Build Process

The production build transforms the TypeScript/React source code into optimized static assets ready for CDN deployment.

### Vite Build Configuration

The build process is configured in [vite.config.ts:1-26]() and optimized for delivery via the jsDelivr CDN. The key configuration settings are:

| Setting | Value | Purpose |
|---------|-------|---------|
| `base` | `https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/` | CDN base path for asset loading in production |
| `assetsDir` | `assets` | Directory for compiled assets within the build output |
| Build command | `vite build` | Triggered via `pnpm run build` |

When running in build mode, the `base` path is set to the jsDelivr CDN URL [vite.config.ts:13](), ensuring all assets are loaded from the CDN in production. During development, the base path is empty, allowing local asset loading.

### Build Output Structure

The build process generates the following structure in the `dist/` directory:

```
dist/
├── index.html          # Entry HTML file
├── assets/             # Optimized JS, CSS, and other assets
│   ├── index-[hash].js
│   ├── index-[hash].css
│   └── ...
└── ...
```

### Asset Optimization

Vite applies the following optimizations during the build:

- **Code splitting**: Automatic chunking of vendor dependencies and application code
- **Minification**: JavaScript and CSS minification
- **Tree shaking**: Removal of unused code
- **Asset hashing**: Content-based hashing for cache busting
- **CSS extraction**: Separate CSS bundles for optimal loading

**Sources**: [vite.config.ts:1-26]()

---

## CI/CD Pipeline

The automated CI/CD pipeline is defined in GitHub Actions and runs on every push to the `main` branch.

### Release Workflow Overview

```mermaid
graph TB
    Trigger["Push to main branch"]
    Checkout["Checkout code<br/>actions/checkout@v6"]
    SetupPNPM["Setup pnpm<br/>pnpm/action-setup@v4"]
    SetupNode["Setup Node.js LTS<br/>actions/setup-node@v6"]
    Install["Install dependencies<br/>pnpm install --frozen-lockfile"]
    Build["Build production assets<br/>pnpm run build"]
    Verify["Verify npm signatures<br/>npm audit signatures"]
    Release["Run semantic-release<br/>npx semantic-release"]
    
    NPM["Publish to npm registry"]
    GitHub["Create GitHub release"]
    Changelog["Update CHANGELOG.md"]
    
    Trigger --> Checkout
    Checkout --> SetupPNPM
    SetupPNPM --> SetupNode
    SetupNode --> Install
    Install --> Build
    Build --> Verify
    Verify --> Release
    
    Release --> NPM
    Release --> GitHub
    Release --> Changelog
```

**Diagram**: GitHub Actions release workflow showing the sequential steps from code checkout to package publication

### Workflow Steps

The release workflow [.github/workflows/release.yml:1-46]() executes the following steps:

#### 1. Checkout Repository
- Uses `actions/checkout@v6` with full git history (`fetch-depth: 0`) [.github/workflows/release.yml:18-21]()
- Full history is required for semantic-release to analyze commits

#### 2. Setup Build Environment
- Installs pnpm package manager [.github/workflows/release.yml:23-24]()
- Configures Node.js LTS with pnpm cache [.github/workflows/release.yml:27-31]()
- Sets npm registry URL for publishing

#### 3. Install Dependencies
- Runs `pnpm install --frozen-lockfile` [.github/workflows/release.yml:33-34]()
- Ensures reproducible builds using exact versions from `pnpm-lock.yaml`

#### 4. Build Production Assets
- Executes `pnpm run build` [.github/workflows/release.yml:36-37]()
- Generates optimized production bundle in `dist/` directory

#### 5. Security Verification
- Runs `npm audit signatures` [.github/workflows/release.yml:39-40]()
- Verifies the cryptographic signatures of installed packages
- Ensures supply chain security before publishing

#### 6. Release
- Executes `npx semantic-release` [.github/workflows/release.yml:42-45]()
- Automated versioning, changelog generation, and publishing

### Required Permissions

The workflow requires the following GitHub token permissions [.github/workflows/release.yml:7-11]():

| Permission | Access | Purpose |
|------------|--------|---------|
| `contents` | write | Update repository files (CHANGELOG.md, package.json) |
| `issues` | write | Comment on issues referenced in commits |
| `pull-requests` | write | Comment on PRs referenced in commits |
| `id-token` | write | Generate OIDC tokens for authentication |

**Sources**: [.github/workflows/release.yml:1-46]()

---

## Release Automation

Release automation is handled by semantic-release, which analyzes commit messages to determine version bumps, generates changelogs, and publishes packages.

### Semantic Release Pipeline

```mermaid
graph LR
    Commits["Git commits<br/>on main branch"]
    Analyze["@semantic-release/commit-analyzer<br/>Parse commits"]
    Determine["Determine version bump<br/>major/minor/patch"]
    Notes["@semantic-release/release-notes-generator<br/>Generate notes"]
    Changelog["@semantic-release/changelog<br/>Update CHANGELOG.md"]
    Version["Update package.json<br/>version field"]
    NPMPublish["@semantic-release/npm<br/>Publish to npm"]
    GitHubRelease["@semantic-release/github<br/>Create GitHub release"]
    GitCommit["@semantic-release/git<br/>Commit CHANGELOG.md"]
    
    Commits --> Analyze
    Analyze --> Determine
    Determine --> Notes
    Notes --> Changelog
    Changelog --> Version
    Version --> NPMPublish
    NPMPublish --> GitHubRelease
    GitHubRelease --> GitCommit
```

**Diagram**: semantic-release plugin execution order and data flow

### Configuration

The semantic-release configuration is defined in [.releaserc.json:1-22]() and specifies the following plugins:

#### 1. Commit Analyzer
- Plugin: `@semantic-release/commit-analyzer` [.releaserc.json:4]()
- Analyzes commit messages following Conventional Commits specification
- Determines the version bump type:
  - `feat:` → minor version bump
  - `fix:` → patch version bump
  - `BREAKING CHANGE:` → major version bump

#### 2. Release Notes Generator
- Plugin: `@semantic-release/release-notes-generator` [.releaserc.json:5]()
- Generates release notes from analyzed commits
- Groups commits by type (Features, Bug Fixes, etc.)

#### 3. Changelog
- Plugin: `@semantic-release/changelog` [.releaserc.json:6-11]()
- Updates `CHANGELOG.md` with new release notes
- Configured to write to `CHANGELOG.md` file [.releaserc.json:9]()

#### 4. NPM Publisher
- Plugin: `@semantic-release/npm` [.releaserc.json:12]()
- Publishes package to npm registry
- Updates version in `package.json`
- Uses authentication token from npm registry configuration

#### 5. GitHub Release
- Plugin: `@semantic-release/github` [.releaserc.json:13]()
- Creates a GitHub release with generated notes
- Uploads build artifacts if configured
- Comments on issues/PRs referenced in the release

#### 6. Git Commit
- Plugin: `@semantic-release/git` [.releaserc.json:14-20]()
- Commits updated files back to the repository
- Assets committed: `CHANGELOG.md`, `package.json` [.releaserc.json:17]()
- Commit message format: `chore(release): ${nextRelease.version} [skip ci]` [.releaserc.json:18]()
- The `[skip ci]` tag prevents triggering another CI build

### Release Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant GHA as "GitHub Actions"
    participant SR as "semantic-release"
    participant NPM as "npm Registry"
    participant CDN as "jsDelivr CDN"
    participant GH as "GitHub Releases"
    
    Dev->>Git: "git push origin main<br/>(with conventional commits)"
    Git->>GHA: "Trigger release workflow"
    GHA->>GHA: "Checkout, setup, install, build"
    GHA->>SR: "npx semantic-release"
    
    SR->>SR: "Analyze commits"
    SR->>SR: "Determine version: X.Y.Z"
    SR->>SR: "Generate changelog"
    SR->>SR: "Update package.json & CHANGELOG.md"
    
    SR->>NPM: "npm publish @pydantic/ai-chat-ui@X.Y.Z"
    NPM-->>CDN: "Auto-sync to CDN"
    
    SR->>GH: "Create release X.Y.Z with notes"
    SR->>Git: "Commit updated files [skip ci]"
    
    Note over CDN: "Package available at<br/>cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui@X.Y.Z/"
```

**Diagram**: Complete release flow from developer commit to production deployment

### Version Management

Semantic-release automatically determines the next version based on commit messages:

| Commit Type | Example | Version Impact |
|-------------|---------|----------------|
| `fix:` | `fix: resolve sidebar rendering bug` | Patch (0.0.x) |
| `feat:` | `feat: add new tool visualization` | Minor (0.x.0) |
| `BREAKING CHANGE:` | `feat!: redesign API interface` | Major (x.0.0) |
| Other types | `docs:`, `chore:`, `style:` | No release |

The version is updated in `package.json` and a corresponding git tag is created.

### CDN Deployment

After publishing to npm, the package is automatically available on jsDelivr CDN:

- **Latest version**: `https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui/dist/`
- **Specific version**: `https://cdn.jsdelivr.net/npm/@pydantic/ai-chat-ui@1.2.3/dist/`

The CDN serves the optimized assets built by Vite, including all JavaScript, CSS, and other static files. Users can reference the latest version or pin to a specific version for stability.

**Sources**: [.releaserc.json:1-22](), [.github/workflows/release.yml:42-45]()

---

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development"
        DevCommit["Developer commits<br/>with conventional messages"]
    end
    
    subgraph "GitHub"
        MainBranch["main branch"]
        ReleaseWorkflow[".github/workflows/release.yml<br/>GitHub Actions runner"]
    end
    
    subgraph "Build Process"
        ViteBuild["vite build<br/>vite.config.ts"]
        DistFolder["dist/ directory<br/>Optimized assets"]
    end
    
    subgraph "Release Tools"
        SemanticRelease[".releaserc.json<br/>semantic-release"]
        VersionCalc["Commit analysis<br/>Version calculation"]
    end
    
    subgraph "Publication Targets"
        NPMRegistry["npm Registry<br/>@pydantic/ai-chat-ui"]
        GitHubReleases["GitHub Releases<br/>Tags & notes"]
        Changelog["CHANGELOG.md<br/>Version history"]
    end
    
    subgraph "Distribution"
        JsDelivrCDN["jsDelivr CDN<br/>cdn.jsdelivr.net"]
        EndUsers["End Users<br/>Load via CDN"]
    end
    
    DevCommit --> MainBranch
    MainBranch -->|"Triggers on push"| ReleaseWorkflow
    ReleaseWorkflow --> ViteBuild
    ViteBuild --> DistFolder
    ReleaseWorkflow --> SemanticRelease
    SemanticRelease --> VersionCalc
    
    DistFolder --> NPMRegistry
    VersionCalc --> NPMRegistry
    VersionCalc --> GitHubReleases
    VersionCalc --> Changelog
    
    NPMRegistry -->|"Auto-sync"| JsDelivrCDN
    JsDelivrCDN --> EndUsers
```

**Diagram**: Complete deployment architecture showing code flow from development to end-user delivery

### Key Files in Deployment Process

| File | Purpose | Stage |
|------|---------|-------|
| `vite.config.ts` | Build configuration and CDN path setup | Build |
| `.github/workflows/release.yml` | CI/CD pipeline definition | CI/CD |
| `.releaserc.json` | Release automation configuration | Release |
| `package.json` | Package metadata and version | All stages |
| `pnpm-lock.yaml` | Dependency lockfile for reproducible builds | Build |
| `CHANGELOG.md` | Auto-generated version history | Release |

**Sources**: [vite.config.ts:1-26](), [.github/workflows/release.yml:1-46](), [.releaserc.json:1-22]()

---

## Manual Release Process

While the automated pipeline handles most releases, manual intervention may be required in certain scenarios.

### Triggering a Manual Release

1. Ensure all changes are committed with conventional commit messages
2. Push to the `main` branch: `git push origin main`
3. The GitHub Actions workflow automatically triggers
4. Monitor the workflow at `https://github.com/pydantic/ai-chat-ui/actions`

### Troubleshooting Failed Releases

If the release workflow fails:

1. **Build failures**: Check the "Build" step logs for compilation errors
2. **Security audit failures**: Review `npm audit signatures` output for compromised packages
3. **semantic-release failures**: Verify commit message format follows Conventional Commits
4. **npm publishing failures**: Check npm authentication and package permissions

### Local Build Testing

Before pushing, test the production build locally:

```bash
# Build production assets
pnpm run build

# Verify build output
ls -la dist/

# Preview production build locally
pnpm preview
```

This allows verification of the build process without triggering a release.

**Sources**: [.github/workflows/release.yml:1-46]()

---

