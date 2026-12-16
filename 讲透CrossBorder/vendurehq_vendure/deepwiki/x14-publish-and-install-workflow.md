<!-- source: DeepWiki mcp.deepwiki.com · repo vendurehq/vendure · extra page Publish and Install Workflow · fetched 2026-11-17 -->

# Publish and Install Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/skills/radix-to-base-ui-migration/01-asChild-to-render.md](.claude/skills/radix-to-base-ui-migration/01-asChild-to-render.md)
- [.claude/skills/radix-to-base-ui-migration/02-form-components.md](.claude/skills/radix-to-base-ui-migration/02-form-components.md)
- [.claude/skills/radix-to-base-ui-migration/03-import-consolidation.md](.claude/skills/radix-to-base-ui-migration/03-import-consolidation.md)
- [.claude/skills/radix-to-base-ui-migration/04-component-api-changes.md](.claude/skills/radix-to-base-ui-migration/04-component-api-changes.md)
- [.claude/skills/radix-to-base-ui-migration/SKILL.md](.claude/skills/radix-to-base-ui-migration/SKILL.md)
- [.github/actions/deploy-vercel/action.yml](.github/actions/deploy-vercel/action.yml)
- [.github/workflows/build_and_test.yml](.github/workflows/build_and_test.yml)
- [.github/workflows/deploy_dashboard.yml](.github/workflows/deploy_dashboard.yml)
- [.github/workflows/publish_and_install.yml](.github/workflows/publish_and_install.yml)
- [.github/workflows/scripts/dashboard-tests.js](.github/workflows/scripts/dashboard-tests.js)
- [.github/workflows/scripts/setup-test-plugin.js](.github/workflows/scripts/setup-test-plugin.js)
- [.github/workflows/scripts/smoke-tests.js](.github/workflows/scripts/smoke-tests.js)
- [.github/workflows/scripts/test-plugin/dashboard/index.tsx](.github/workflows/scripts/test-plugin/dashboard/index.tsx)
- [.github/workflows/scripts/test-plugin/test.plugin.ts](.github/workflows/scripts/test-plugin/test.plugin.ts)
- [.github/workflows/verdaccio/config.yaml](.github/workflows/verdaccio/config.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [e2e-common/test-config.ts](e2e-common/test-config.ts)
- [packages/admin-ui/README.md](packages/admin-ui/README.md)
- [packages/admin-ui/scripts/extract-translations.js](packages/admin-ui/scripts/extract-translations.js)
- [packages/cli/src/commands/codemod/codemod.ts](packages/cli/src/commands/codemod/codemod.ts)
- [packages/create/templates/vite.config.hbs](packages/create/templates/vite.config.hbs)
- [packages/dashboard/scripts/check-i18n-sync.sh](packages/dashboard/scripts/check-i18n-sync.sh)
- [scripts/publish-to-verdaccio.sh](scripts/publish-to-verdaccio.sh)

</details>



## Purpose and Scope

This document describes the `publish_and_install.yml` GitHub Actions workflow which validates that Vendure packages can be successfully published, installed, and used across different operating systems and Node.js versions. This workflow simulates the end-user installation experience by publishing packages to a local npm registry (Verdaccio) and creating a test project using `@vendure/create`.

The workflow ensures that the monorepo structure, managed via Lerna, remains compatible with standard installation tools and that the generated application can successfully bootstrap its core services and admin interfaces.

## Workflow Overview

The `publish_and_install.yml` workflow runs on pushes and pull requests to the `master`, `minor`, and `major` branches [.github/workflows/publish_and_install.yml:1-21](). It is divided into two primary jobs: `build_and_publish` and `test` [.github/workflows/publish_and_install.yml:33-79]().

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>(push/PR to master/minor/major)"]
    
    subgraph Job1 ["Job 1: build_and_publish (ubuntu-latest)"]
        VerdaccioStart["Install & Start Verdaccio<br/>http://localhost:4873"]
        LernaPub["lerna publish prepatch<br/>--dist-tag ci"]
        Artifact["Upload Verdaccio Storage<br/>(verdaccio-storage.tar.gz)"]
    end
    
    subgraph Job2 ["Job 2: test (Matrix Strategy)"]
        Matrix["OS: ubuntu/windows/macos<br/>Node: 20.x, 22.x, 24.x"]
        DownloadArtifact["Download & Extract Storage"]
        InstallVendure["npx @vendure/create@ci test-app"]
        Smoke["Server Smoke Tests<br/>smoke-tests.js"]
        Dashboard["Dashboard Tests<br/>dashboard-tests.js"]
    end
    
    Trigger --> Job1
    Job1 --> Job2
    VerdaccioStart --> LernaPub
    LernaPub --> Artifact
    Matrix --> DownloadArtifact
    DownloadArtifact --> InstallVendure
    InstallVendure --> Smoke
    Smoke --> Dashboard
```

**Workflow Execution Flow**

Sources: [.github/workflows/publish_and_install.yml:1-148]()

## Verdaccio Local Registry

Verdaccio is a lightweight private npm proxy registry used to test package publication and installation without publishing to the real npm registry.

### Configuration and Persistence

The workflow uses a custom configuration file [.github/workflows/verdaccio/config.yaml]() to define how the local registry behaves. In the first job, packages are published to this registry, and the resulting `storage` directory is archived and uploaded as a GitHub artifact [.github/workflows/publish_and_install.yml:67-75](). The second job downloads this artifact to ensure all matrix nodes test against the exact same set of pre-built packages [.github/workflows/publish_and_install.yml:96-109]().

```mermaid
graph LR
    subgraph "Verdaccio Config Entity"
        ConfigFile[".github/workflows/verdaccio/config.yaml"]
        StorageDir["storage/ (Package Tarballs)"]
        HtPasswd["htpasswd (Auth)"]
    end
    
    subgraph "Registry Connectivity"
        VerdaccioServer["localhost:4873"]
        UplinkNPM["npmjs (registry.npmjs.org)"]
    end
    
    ConfigFile --> VerdaccioServer
    VerdaccioServer --> StorageDir
    VerdaccioServer --> HtPasswd
    VerdaccioServer -- "Proxy missing" --> UplinkNPM
```

**Verdaccio Configuration Architecture**

Sources: [.github/workflows/publish_and_install.yml:44-75](), [.github/workflows/verdaccio/config.yaml:7-60]()

### CI Reliability Settings

The configuration includes specific settings to handle the high-concurrency nature of CI:
- **max_body_size**: Set to `1000mb` to accommodate the large `admin-ui` and `core` packages [.github/workflows/verdaccio/config.yaml:10]().
- **uplinks**: Configured with `keepAlive: true` and `maxSockets: 40` to prevent connection exhaustion when proxying to the public npm registry [.github/workflows/verdaccio/config.yaml:24-37]().
- **server**: `keepAliveTimeout` is set to `0` as a workaround for specific Node.js networking issues in CI environments [.github/workflows/verdaccio/config.yaml:65-66]().

## Package Publishing Process

The workflow publishes all packages using Lerna. This process validates the dependency graph and ensures that every package in the monorepo can be packaged into a valid `.tgz` archive.

### Lerna Publish Command

The command used for publishing is:
`npx lerna publish prepatch --preid ci --no-push --no-git-tag-version --no-commit-hooks --force-publish "*" --yes --dist-tag ci --registry http://localhost:4873` [.github/workflows/publish_and_install.yml:66]().

| Argument | Purpose |
|----------|---------|
| `prepatch` | Bumps the version to the next patch (e.g., 3.0.1 -> 3.0.2-ci.0) |
| `--preid ci` | Sets the prerelease identifier to "ci" |
| `--dist-tag ci` | Tags the release as `ci` so it doesn't conflict with `latest` |
| `--force-publish "*"` | Ensures all packages are published even if no changes were detected |

### Manual Publishing Script

For local reproduction, the `scripts/publish-to-verdaccio.sh` script provides a sequence for publishing packages manually in an order that respects internal dependencies [.scripts/publish-to-verdaccio.sh:17-32]().

Sources: [.github/workflows/publish_and_install.yml:66](), [scripts/publish-to-verdaccio.sh:1-32]()

## Installation Testing

The `test` job validates the installation of the `@vendure/create` package. It uses a matrix strategy covering Ubuntu, Windows, and macOS, along with Node versions 20.x, 22.x, and 24.x [.github/workflows/publish_and_install.yml:84-88]().

### Project Scaffolding

The project is created using:
`npx @vendure/create@ci test-app --ci --use-npm --log-level info` [.github/workflows/publish_and_install.yml:131]().

This command:
1. Downloads the `@ci` version of the CLI from the local Verdaccio registry [.github/workflows/publish_and_install.yml:129]().
2. Scaffolds a new Vendure application using the `test-app` name.
3. Installs dependencies using the local registry, ensuring that all `@vendure/*` packages are pulled from Verdaccio rather than the public npm registry.

Sources: [.github/workflows/publish_and_install.yml:80-131]()

## Smoke Tests

Once the application is installed, two types of smoke tests are performed to verify system integrity.

### Server Smoke Tests

The `smoke-tests.js` script validates that the backend can bootstrap and serve requests. It performs the following checks:
1. **Health Check**: Polls `http://localhost:3000/health` until the server returns a successful status [.github/workflows/scripts/smoke-tests.js:19-44]().
2. **Shop API**: Executes a GraphQL query to fetch products and verifies the count [.github/workflows/scripts/smoke-tests.js:46-58]().
3. **Admin API**: Executes a `login` mutation to verify authentication logic and database connectivity [.github/workflows/scripts/smoke-tests.js:60-66]().

### Dashboard Smoke Tests

The `dashboard-tests.js` script uses Playwright to perform browser-based testing of the modern React dashboard [.github/workflows/scripts/dashboard-tests.js:7-13]().

```mermaid
graph TD
    subgraph "Playwright Test Script"
        BrowserInit["chromium.launch()"]
        Navigate["page.goto('http://localhost:5173/dashboard')"]
        LoginForm["Check for login form"]
        AuthAction["Fill superadmin/superadmin & Click Login"]
        VerifyDash["waitForSelector('h1:has-text(Insights)')"]
        VerifyCatalog["Expand Catalog -> Click Products"]
        VerifyPlugin["Check for 'test-component' (Plugin Extension)"]
    end

    subgraph "Vendure System"
        DevServer["npm run dev (Port 3000)"]
        ViteServer["vite dev server (Port 5173)"]
    end

    Navigate --> ViteServer
    AuthAction --> DevServer
    VerifyPlugin -- "Validates" --> DashboardPlugin["vendureDashboardPlugin"]
```

**Dashboard Test Logic**

Key validation points in dashboard tests:
- **Login Success**: Verifies the authentication flow and navigation to the "Insights" page [.github/workflows/scripts/dashboard-tests.js:70-113]().
- **Catalog Navigation**: Verifies that the sidebar navigation works and the product list can be populated from the API [.github/workflows/scripts/dashboard-tests.js:121-160]().
- **Plugin Extensions**: Checks for the presence of a custom UI component (`data-testid="test-component"`) to ensure the dashboard extension API is functional [.github/workflows/scripts/dashboard-tests.js:162-171]().

Sources: [.github/workflows/scripts/smoke-tests.js:1-70](), [.github/workflows/scripts/dashboard-tests.js:1-180]()

## Matrix and Concurrency

To optimize CI usage, the workflow implements specific strategies:
- **Matrix Reduction**: For Pull Requests, the matrix is reduced to a single job (`ubuntu-latest` / `Node 22.x`). For pushes to core branches, the full 9-job matrix is executed [.github/workflows/publish_and_install.yml:87-88]().
- **Concurrency**: The workflow uses a concurrency group based on the PR number or branch reference, with `cancel-in-progress: true` to terminate outdated runs [.github/workflows/publish_and_install.yml:27-29]().

Sources: [.github/workflows/publish_and_install.yml:27-88]()

---

