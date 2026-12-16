<!-- source: DeepWiki mcp.deepwiki.com · repo RunaCapital/awesome-oss-alternatives · page 5 Website & Deployment · fetched 2026-11-17 -->

# Website & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [website/docusaurus.config.js](website/docusaurus.config.js)

</details>



## Purpose and Scope

This document describes the website generation and deployment system for the Awesome OSS Alternatives repository. It covers how the Docusaurus static site is built from the repository content and automatically deployed to GitHub Pages when changes are pushed to the main branch.

For detailed information about the Docusaurus configuration settings, see [Docusaurus Configuration](#5.1). For the deployment workflow implementation, see [Deployment Workflow](#5.2).

The automation workflows that update the README.md content consumed by the website are documented in [Automation & Synchronization System](#3).

## Architecture Overview

The website deployment system consists of two primary components:

1. **Docusaurus Static Site Generator** - Configured in `website/docusaurus.config.js`, this generates a static HTML/CSS/JavaScript site from markdown content
2. **GitHub Actions Deployment Pipeline** - Defined in `.github/workflows/deploy.yml`, this automatically builds and publishes the site to GitHub Pages on every push to main

The website serves as a public-facing interface to the repository's curated list, providing enhanced navigation, search functionality, and a more polished user experience compared to the raw README.md file.

**Sources:** [.github/workflows/deploy.yml:1-45](), [website/docusaurus.config.js:1-137]()

## Deployment Architecture

The following diagram illustrates the deployment architecture and how components interact:

```mermaid
graph TD
    subgraph "Git Repository"
        Main["main branch"]
        README["README.md<br/>(Data Source)"]
        WebsiteDir["website/ directory"]
        DeployWorkflow[".github/workflows/<br/>deploy.yml"]
        DocConfig["website/<br/>docusaurus.config.js"]
    end
    
    subgraph "GitHub Actions Runner"
        Trigger["Push Event Trigger"]
        Checkout["actions/checkout@v2"]
        NodeSetup["actions/setup-node@v3<br/>Node.js 18"]
        NpmInstall["npm install"]
        NpmBuild["npm run build"]
        BuildOutput["website/build/<br/>(Static Files)"]
    end
    
    subgraph "Deployment Action"
        GHPages["peaceiris/actions-gh-pages@v3"]
        GHPBranch["gh-pages branch"]
    end
    
    subgraph "GitHub Pages Service"
        LiveSite["https://runacapital.github.io/<br/>awesome-oss-alternatives/"]
    end
    
    Main -->|"push event"| Trigger
    Trigger -->|"executes"| DeployWorkflow
    DeployWorkflow -->|"step 1"| Checkout
    Checkout -->|"clones"| WebsiteDir
    Checkout -->|"clones"| DocConfig
    Checkout -->|"clones"| README
    
    Checkout -->|"step 2"| NodeSetup
    NodeSetup -->|"step 3"| NpmInstall
    NpmInstall -->|"installs from<br/>package-lock.json"| WebsiteDir
    
    NpmInstall -->|"step 4"| NpmBuild
    DocConfig -->|"configuration"| NpmBuild
    README -->|"content source"| NpmBuild
    NpmBuild -->|"generates"| BuildOutput
    
    BuildOutput -->|"step 5"| GHPages
    GHPages -->|"publishes to"| GHPBranch
    GHPBranch -->|"served by"| LiveSite
```

**Sources:** [.github/workflows/deploy.yml:1-45](), [website/docusaurus.config.js:8-21]()

## Deployment Workflow Components

The deployment process is defined in the `deploy` job within `.github/workflows/deploy.yml`. The workflow consists of five sequential steps:

| Step | Action/Command | Purpose | Key Configuration |
|------|---------------|---------|-------------------|
| 1 | `actions/checkout@v2` | Clone repository content | Default settings |
| 2 | `actions/setup-node@v3` | Install Node.js runtime | `node-version: 18`<br/>`cache: npm` |
| 3 | `npm install` | Install dependencies | Working directory: `website/` |
| 4 | `npm run build` | Generate static site | Executes Docusaurus build |
| 5 | `peaceiris/actions-gh-pages@v3` | Publish to GitHub Pages | `publish_dir: ./website/build` |

All steps execute with `working-directory: website` except the final deployment step, which requires the repository root context.

**Sources:** [.github/workflows/deploy.yml:10-44]()

## Docusaurus Site Configuration

The `docusaurus.config.js` file defines the static site configuration. Key settings include:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `title` | "Awesome OSS Alternatives" | Site title and browser tab text |
| `tagline` | "Open-source alternatives to well-known SaaS products" | Homepage subtitle |
| `url` | "https://runacapital.github.io" | Production domain |
| `baseUrl` | "/awesome-oss-alternatives/" | URL path prefix |
| `organizationName` | "RunaCapital" | GitHub organization |
| `projectName` | "awesome-oss-atlernatives" | GitHub repository name |
| `onBrokenLinks` | "throw" | Build fails on broken links |

The configuration uses the Docusaurus "classic" preset which enables docs, blog, and theme functionality.

**Sources:** [website/docusaurus.config.js:8-22](), [website/docusaurus.config.js:31-55]()

## Deployment Trigger and Conditions

The deployment workflow executes automatically on specific Git events:

```mermaid
stateDiagram-v2
    [*] --> PushDetected: "git push to main branch"
    PushDetected --> WorkflowTriggered: "deploy.yml activated"
    WorkflowTriggered --> RunnerStarted: "ubuntu-latest runner allocated"
    RunnerStarted --> CheckoutCode: "actions/checkout@v2"
    CheckoutCode --> SetupNode: "actions/setup-node@v3"
    SetupNode --> InstallDeps: "npm install (website/)"
    InstallDeps --> BuildSite: "npm run build (website/)"
    BuildSite --> DeployCheck: "Build successful?"
    DeployCheck --> PublishPages: "Yes - peaceiris/actions-gh-pages@v3"
    DeployCheck --> FailedBuild: "No - workflow fails"
    PublishPages --> UpdateGHPages: "Push to gh-pages branch"
    UpdateGHPages --> LiveUpdate: "GitHub Pages rebuilds site"
    LiveUpdate --> [*]: "Site live at baseUrl"
    FailedBuild --> [*]: "Deployment blocked"
```

The workflow is configured with `on.push.branches: [main]`, meaning it only executes when commits are pushed directly to the main branch or when pull requests are merged into main. Pushes to other branches do not trigger deployment.

**Sources:** [.github/workflows/deploy.yml:3-8]()

## Build Artifact Flow

The following diagram traces how the website build artifact is generated and published:

```mermaid
graph LR
    subgraph "Source Content"
        MD["README.md"]
        Docs["website/docs/"]
        Blog["website/blog/"]
        Static["website/static/"]
        Config["docusaurus.config.js"]
        Package["package.json<br/>package-lock.json"]
    end
    
    subgraph "Build Process"
        NodeModules["node_modules/<br/>(npm install)"]
        Docusaurus["Docusaurus Builder<br/>(npm run build)"]
        BuildDir["website/build/"]
    end
    
    subgraph "Deployment"
        GHPagesAction["peaceiris/actions-gh-pages@v3"]
        GHPagesBranch["gh-pages branch<br/>(orphan branch)"]
    end
    
    subgraph "Hosting"
        GitHubPages["GitHub Pages Service"]
        LiveURL["https://runacapital.github.io/<br/>awesome-oss-alternatives/"]
    end
    
    Package -->|"dependencies"| NodeModules
    NodeModules -->|"provides tools"| Docusaurus
    
    Config -->|"site settings"| Docusaurus
    MD -->|"content"| Docusaurus
    Docs -->|"content"| Docusaurus
    Blog -->|"content"| Docusaurus
    Static -->|"assets"| Docusaurus
    
    Docusaurus -->|"generates"| BuildDir
    
    BuildDir -->|"publish_dir parameter"| GHPagesAction
    GHPagesAction -->|"force pushes"| GHPagesBranch
    
    GHPagesBranch -->|"auto-detected"| GitHubPages
    GitHubPages -->|"serves at"| LiveURL
```

The `website/build/` directory contains the complete static site output but is not committed to the repository (it's gitignored). The `peaceiris/actions-gh-pages@v3` action publishes this directory to the `gh-pages` branch, which GitHub Pages automatically detects and serves.

**Sources:** [.github/workflows/deploy.yml:28-44](), [website/docusaurus.config.js:11-12]()

## GitHub Pages Publishing Configuration

The deployment uses the `peaceiris/actions-gh-pages@v3` GitHub Action with the following parameters:

```yaml
github_token: ${{ secrets.GITHUB_TOKEN }}
publish_dir: ./website/build
user_name: github-actions[bot]
user_email: 41898282+github-actions[bot]@users.noreply.github.com
```

The `publish_dir` parameter specifies the relative path from the repository root (not the working directory). The workflow uses the GitHub Actions bot account for commit authorship, which appears in the `gh-pages` branch commit history.

The `GITHUB_TOKEN` is automatically provided by GitHub Actions and requires no manual configuration. It has the necessary permissions to push to the `gh-pages` branch.

**Sources:** [.github/workflows/deploy.yml:32-44]()

## Node.js and Dependency Management

The workflow uses Node.js 18 with npm caching enabled to optimize build times:

```yaml
- uses: actions/setup-node@v3
  with:
    node-version: 18
    cache: npm
    cache-dependency-path: ./website/package-lock.json
```

The `cache: npm` setting instructs the action to cache the `node_modules/` directory based on the hash of `website/package-lock.json`. Subsequent workflow runs reuse the cached dependencies if the lockfile hasn't changed, significantly reducing the `npm install` step duration.

**Sources:** [.github/workflows/deploy.yml:19-23]()

## Relationship to Content Synchronization

The deployment workflow operates independently of the data synchronization workflows described in [Automation & Synchronization System](#3). The deployment workflow:

- Does **not** modify `README.md` or YAML files
- Does **not** trigger on YAML or README changes specifically
- Triggers on **any** push to main, including commits from synchronization workflows

This creates a deployment chain:

```mermaid
sequenceDiagram
    participant User
    participant YAML as "submissions/*.yaml"
    participant SyncWorkflow as "YAML→README Workflow"
    participant README as "README.md"
    participant DeployWorkflow as "deploy.yml"
    participant Site as "GitHub Pages"
    
    User->>YAML: "Merge PR with new YAML"
    YAML->>SyncWorkflow: "Triggers (push_to_yaml.yaml)"
    SyncWorkflow->>README: "Regenerates via build_readme.py"
    README->>DeployWorkflow: "Triggers (push to main)"
    DeployWorkflow->>Site: "Rebuilds and deploys"
    Site-->>User: "Updated list visible"
```

When a contributor's YAML submission is merged, the `push_to_yaml.yaml` workflow regenerates `README.md`, which then triggers the deployment workflow as a secondary effect.

**Sources:** [.github/workflows/deploy.yml:3-8]()

## Navigation and Theme Configuration

The Docusaurus theme configuration defines the navbar and footer structure:

**Navbar Items:**
- "List" - Links to `/docs/intro` (the main documentation)
- "About" - Links to `/about` page
- "Blog" - Links to `/blog` section
- "GitHub" - External link to repository

**Footer Sections:**
- "Docs" - Tutorial links
- "Community" - Stack Overflow, Discord, Twitter (placeholder links)
- "More" - Blog and GitHub links

The footer includes a copyright notice: `Copyright © ${new Date().getFullYear()} Igor Kotua`

**Sources:** [website/docusaurus.config.js:57-131]()

## Search Integration

The website includes local search functionality via the `@cmfcmf/docusaurus-search-local` plugin:

```javascript
plugins: [require.resolve("@cmfcmf/docusaurus-search-local")],
```

This plugin generates a client-side search index during the build process, enabling users to search the documentation without requiring an external search service. The search index is built from all markdown content in the docs and blog directories.

**Sources:** [website/docusaurus.config.js:133]()

## Working Directory Configuration

The deployment workflow sets a default working directory for all steps:

```yaml
defaults:
  run:
    working-directory: website
```

This means all `run` commands execute in the `website/` subdirectory unless explicitly overridden. However, GitHub Actions like `actions/checkout@v2` and `peaceiris/actions-gh-pages@v3` always execute in the repository root regardless of this setting.

The `peaceiris/actions-gh-pages@v3` action requires paths relative to the repository root, which is why `publish_dir` is specified as `./website/build` rather than just `./build`.

**Sources:** [.github/workflows/deploy.yml:14-16](), [.github/workflows/deploy.yml:37]()

## Deployment Authentication

The workflow uses the automatically-provided `GITHUB_TOKEN` secret for authentication:

```yaml
github_token: ${{ secrets.GITHUB_TOKEN }}
```

This token is automatically generated by GitHub Actions for each workflow run and has repository-scoped permissions. No manual secret configuration is required. The token permits:

- Reading repository content
- Writing to the `gh-pages` branch
- Triggering GitHub Pages rebuilds

The token expires after the workflow completes and cannot be used outside the workflow context.

**Sources:** [.github/workflows/deploy.yml:35]()

---

