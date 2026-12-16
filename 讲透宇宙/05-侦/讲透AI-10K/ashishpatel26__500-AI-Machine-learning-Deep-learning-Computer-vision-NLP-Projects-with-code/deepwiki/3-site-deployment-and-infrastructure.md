<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Machine-learning-Deep-learning-Computer-vision-NLP-Projects-with-code · page 3 Site Deployment and Infrastructure · fetched 2026-11-19 -->

# Site Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jekyll-gh-pages.yml](.github/workflows/jekyll-gh-pages.yml)

</details>



This page describes how the repository content is automatically compiled and published as a live static website via GitHub Pages. It covers the CI/CD pipeline defined in `.github/workflows/jekyll-gh-pages.yml`, including workflow triggers, job sequencing, artifact transfer, permission grants, and concurrency behavior.

For details about the content that gets published (the project index), see the [Project Index](#2) page. For details about the static image assets included in the build, see [Repository Assets](#4).

---

## Overview

The repository has no application server or database. Its entire infrastructure consists of a single GitHub Actions workflow that converts the repository's files — primarily `README.md` — into a static HTML site and publishes it to GitHub Pages.

The workflow file is located at [.github/workflows/jekyll-gh-pages.yml:1-52]().

**Deployment pipeline summary:**

| Stage | Mechanism | Runner |
|---|---|---|
| Source control | `push` to `main` or manual trigger | N/A |
| Build | `actions/jekyll-build-pages@v1` | `ubuntu-latest` |
| Artifact storage | `actions/upload-pages-artifact@v3` | `ubuntu-latest` |
| Publish | `actions/deploy-pages@v4` | `ubuntu-latest` |

---

## Workflow Triggers

[.github/workflows/jekyll-gh-pages.yml:4-10]()

The workflow named `Deploy Jekyll with GitHub Pages dependencies preinstalled` activates under two conditions:

- **Automatic:** Any `push` event targeting the `main` branch.
- **Manual:** A `workflow_dispatch` event, which can be triggered from the GitHub Actions tab in the repository UI without requiring a code push.

This means that merging a pull request into `main` (the standard contribution path) automatically kicks off a new deployment, and maintainers can also force a re-deploy at any time without making a code change.

---

## Permissions Model

[.github/workflows/jekyll-gh-pages.yml:12-16]()

The workflow explicitly grants the `GITHUB_TOKEN` three permissions at the workflow level:

| Permission | Value | Purpose |
|---|---|---|
| `contents` | `read` | Allows `actions/checkout@v4` to fetch repository files |
| `pages` | `write` | Allows `actions/deploy-pages@v4` to publish to GitHub Pages |
| `id-token` | `write` | Required for OIDC-based authentication during Pages deployment |

These are the minimum permissions needed for this pipeline. No other permissions are granted, keeping the token's blast radius small.

---

## Concurrency Control

[.github/workflows/jekyll-gh-pages.yml:18-22]()

The workflow uses a concurrency group named `"pages"`:

```
concurrency:
  group: "pages"
  cancel-in-progress: false
```

The key behavior here is `cancel-in-progress: false`. If a deployment is already running when a new push arrives, the incoming run is **queued** rather than canceling the in-progress one. This ensures that a production deployment is always allowed to finish cleanly before the next one begins.

---

## Job Structure

The workflow defines two jobs: `build` and `deploy`. They run sequentially on `ubuntu-latest` runners.

**Job dependency diagram:**

```mermaid
flowchart LR
    subgraph "Triggers"
        T1["push to main"]
        T2["workflow_dispatch"]
    end

    subgraph "Job: build"
        B1["actions/checkout@v4"]
        B2["actions/configure-pages@v5"]
        B3["actions/jekyll-build-pages@v1\nsource: ./\ndestination: ./_site"]
        B4["actions/upload-pages-artifact@v3"]
        B1 --> B2 --> B3 --> B4
    end

    subgraph "Job: deploy\nneeds: build"
        D1["actions/deploy-pages@v4\nid: deployment"]
    end

    T1 --> B1
    T2 --> B1
    B4 -->|"artifact handoff"| D1
    D1 -->|"page_url output"| LIVE["Live GitHub Pages Site"]
```

Sources: [.github/workflows/jekyll-gh-pages.yml:24-52]()

---

### Build Job

[.github/workflows/jekyll-gh-pages.yml:26-39]()

The `build` job runs four sequential steps:

| Step | Action | What it does |
|---|---|---|
| Checkout | `actions/checkout@v4` | Fetches the full repository content onto the runner |
| Setup Pages | `actions/configure-pages@v5` | Configures the GitHub Pages environment variables used by the Jekyll build |
| Build with Jekyll | `actions/jekyll-build-pages@v1` | Compiles the source at `./` into static HTML at `./_site` |
| Upload artifact | `actions/upload-pages-artifact@v3` | Stores the `./_site` directory as a workflow artifact for the deploy job |

The Jekyll build treats the repository root (`./`) as the source. Because the repository contains a `README.md` but no explicit Jekyll `_config.yml`, Jekyll applies its default configuration, rendering the Markdown into HTML.

---

### Deploy Job

[.github/workflows/jekyll-gh-pages.yml:41-52]()

The `deploy` job runs after `build` completes successfully (`needs: build`). It has one step:

- **`actions/deploy-pages@v4`** (id: `deployment`): Retrieves the artifact uploaded by the build job and publishes it to GitHub Pages. The step's `outputs.page_url` is exposed as the environment URL for the `github-pages` deployment environment.

The job is tied to the named environment `github-pages`, which is a GitHub-managed environment that controls where the Pages content is published and enables environment protection rules if configured.

---

## File-to-Deployment Mapping

This diagram shows how each file in the repository maps to its role in the deployment pipeline.

```mermaid
flowchart TD
    subgraph "Repository Files"
        WF[".github/workflows/jekyll-gh-pages.yml\nWorkflow definition"]
        RM["README.md\nPrimary source content"]
        IMG["images/\nStatic assets"]
    end

    subgraph "actions/jekyll-build-pages@v1\nBuild step"
        JEKYLL["Jekyll compiler\nsource: ./\ndestination: ./_site"]
    end

    subgraph "_site/ artifact"
        HTML["index.html\nRendered README"]
        IMGOUT["images/\nCopied assets"]
    end

    WF -->|"defines build steps"| JEKYLL
    RM -->|"compiled by"| JEKYLL
    IMG -->|"copied by"| JEKYLL
    JEKYLL --> HTML
    JEKYLL --> IMGOUT

    HTML -->|"actions/upload-pages-artifact@v3"| ART["Pages artifact"]
    IMGOUT -->|"actions/upload-pages-artifact@v3"| ART
    ART -->|"actions/deploy-pages@v4"| LIVE["GitHub Pages\nLive site"]
```

Sources: [.github/workflows/jekyll-gh-pages.yml:33-51]()

---

## End-to-End Sequence

```mermaid
sequenceDiagram
    participant Dev as "Contributor"
    participant GH as "GitHub (main branch)"
    participant Runner1 as "ubuntu-latest (build job)"
    participant Runner2 as "ubuntu-latest (deploy job)"
    participant Pages as "GitHub Pages"

    Dev->>GH: "push or merge PR to main"
    GH->>Runner1: "trigger jekyll-gh-pages.yml"
    Runner1->>Runner1: "actions/checkout@v4"
    Runner1->>Runner1: "actions/configure-pages@v5"
    Runner1->>Runner1: "actions/jekyll-build-pages@v1\n(./ -> ./_site)"
    Runner1->>GH: "actions/upload-pages-artifact@v3\n(store _site artifact)"
    Runner1-->>Runner2: "needs: build satisfied"
    Runner2->>GH: "actions/deploy-pages@v4\n(fetch artifact)"
    Runner2->>Pages: "publish _site to github-pages environment"
    Pages-->>Dev: "site live at page_url"
```

Sources: [.github/workflows/jekyll-gh-pages.yml:1-52]()

---

