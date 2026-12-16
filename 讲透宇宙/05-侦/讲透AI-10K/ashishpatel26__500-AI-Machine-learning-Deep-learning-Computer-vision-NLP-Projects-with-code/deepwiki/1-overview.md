<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Machine-learning-Deep-learning-Computer-vision-NLP-Projects-with-code · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jekyll-gh-pages.yml](.github/workflows/jekyll-gh-pages.yml)
- [README.md](README.md)

</details>



This page introduces the `ashishpatel26/500-AI-Machine-learning-Deep-learning-Computer-vision-NLP-Projects-with-code` repository at a high level: what it is, what files it contains, how those files are organized, and how the repository is served as a live website. For detailed descriptions of the project categories within the index, see the [Project Index](#2). For a deep dive into the CI/CD pipeline, see [Site Deployment and Infrastructure](#3).

---

## What This Repository Is

This repository is a **community-maintained, curated reference index** of 500+ externally hosted AI, Machine Learning, Deep Learning, Computer Vision, and NLP projects. It does not contain runnable source code of its own. Instead, its primary artifact is [README.md:1-120](), a single Markdown file that acts as a navigable table of hyperlinks pointing to tutorials, GitHub repositories, blog posts, and dataset collections across the internet.

The repository is also configured to publish this index as a static GitHub Pages website, automatically built on every push to the `main` branch.

Sources: [README.md:1-10](), [.github/workflows/jekyll-gh-pages.yml:1-10]()

---

## Repository File Map

| File / Path | Role |
|---|---|
| `README.md` | Primary content — the 500+ project link index |
| `.github/workflows/jekyll-gh-pages.yml` | CI/CD pipeline — builds and deploys the GitHub Pages site |
| `images/` | Static assets referenced inline by `README.md` |
| `images/Colorful Futuristic Technology Poster.gif` | Banner image shown at the top of the rendered README |

Sources: [README.md:5](), [.github/workflows/jekyll-gh-pages.yml:1-52]()

---

## Core Artifact: `README.md`

The entire content of the project index lives in [README.md:11-115](). It is structured as a single Markdown table with three columns:

| Column | Purpose |
|---|---|
| `Sr No` | Sequential entry number (1–103+) |
| `Name` | Human-readable project title |
| `Link` | Hyperlink emoji (`👆`) pointing to the external resource |

**Example rows** from [README.md:13-16]():

```
| 1  | 365 Days Computer Vision Learning          | [👆](...) |
| 2  | 125+ NLP Language Models / Transformers    | [👆](...) |
| 3  | Andrew NG ML notes                         | [👆](...) |
| 4  | 10 ML Projects on Time Series Forecasting  | [👆](...) |
```

The table currently contains over 103 numbered entries and closes with the notice `***More Projects list is coming...!!!***` at [README.md:116]().

The following diagram maps the `README.md` content structure to the actual external link destinations:

**Diagram: README.md Internal Structure and External Link Targets**

```mermaid
graph TD
    readme["README.md"]

    readme --> header["Header block\nlines 1-10\nTitle, banner GIF, LinkedIn badge,\ncontribution notice"]
    readme --> table["Project table\nlines 11-115\nSr No | Name | Link"]
    readme --> footer["Footer\nline 116\nMore coming notice"]

    table --> gh["GitHub Repositories\n~60% of links\ne.g. ashishpatel26/365-Days-CV-Learning\naymericdamien/TopDeepLearning\njosephmisiti/awesome-machine-learning"]
    table --> medium["Medium Articles\n~22% of links\namankharwal.medium.com\nmedium.com/coders-camp\nthecleverprogrammer.com"]
    table --> dataflair["data-flair.training\n~9% of links\nML, DL, CV, Python project idea posts"]
    table --> other["Other sites\n~9% of links\nkdnuggets.com\nbecominghuman.ai\nnotebooks.quantumstat.com"]
```

Sources: [README.md:1-120]()

---

## Project Categories

The entries in [README.md:11-115]() are not formally sectioned with Markdown headings, but by content they fall into five thematic groups:

| Category | Representative Entries (Sr No) | Detail Page |
|---|---|---|
| Machine Learning | 4, 6, 10, 13–15, 22, 24–27, 34, 45, 47, 61, 72 | [ML and DL Projects](#2.1) |
| Deep Learning | 5, 18, 21, 28, 33, 57, 71, 78, 80, 97–99 | [ML and DL Projects](#2.1) |
| Computer Vision | 1, 20, 29, 36, 56, 62–70, 94–96 | [Computer Vision Projects](#2.2) |
| NLP | 2, 11, 16, 23, 39, 43, 51, 58–60, 83–87, 102 | [NLP Projects](#2.3) |
| Meta / Resource Collections | 3, 31–32, 35, 38, 40–42, 44, 46, 48–50, 88–92 | [Resource Collections](#2.4) |

Sources: [README.md:11-115]()

---

## Deployment Pipeline

The repository uses a two-job GitHub Actions workflow defined in [.github/workflows/jekyll-gh-pages.yml:1-52]() to build and publish the `README.md` as a GitHub Pages site.

**Diagram: jekyll-gh-pages.yml Workflow Execution Flow**

```mermaid
flowchart LR
    subgraph triggers ["on:"]
        T1["push\nbranches: main"]
        T2["workflow_dispatch"]
    end

    subgraph buildjob ["jobs.build\nruns-on: ubuntu-latest"]
        B1["actions/checkout@v4"]
        B2["actions/configure-pages@v5"]
        B3["actions/jekyll-build-pages@v1\nsource: ./\ndestination: ./_site"]
        B4["actions/upload-pages-artifact@v3"]
        B1 --> B2 --> B3 --> B4
    end

    subgraph deployjob ["jobs.deploy\nneeds: build\nenvironment: github-pages"]
        D1["actions/deploy-pages@v4\nid: deployment"]
    end

    T1 --> buildjob
    T2 --> buildjob
    buildjob -->|"artifact"| deployjob
    deployjob -->|"steps.deployment.outputs.page_url"| LIVE["Live GitHub Pages Site"]
```

Key configuration details from [.github/workflows/jekyll-gh-pages.yml:13-22]():

| Setting | Value | Purpose |
|---|---|---|
| `permissions.contents` | `read` | Allows checkout of repo content |
| `permissions.pages` | `write` | Allows publishing to GitHub Pages |
| `permissions.id-token` | `write` | Required for OIDC-based deploy auth |
| `concurrency.group` | `"pages"` | Serializes deployments |
| `concurrency.cancel-in-progress` | `false` | Does not cancel running deploys |

Sources: [.github/workflows/jekyll-gh-pages.yml:1-52]()

---

## How the Parts Relate

**Diagram: Repository Components and Data Flow**

```mermaid
graph TD
    readme["README.md\nProject link index table"]
    workflow[".github/workflows/jekyll-gh-pages.yml\nCI/CD pipeline"]
    images["images/\nColorful Futuristic Technology Poster.gif\ngithub.png"]
    site["_site/\nJekyll build output\n(not committed, artifact only)"]
    pages["GitHub Pages\nLive static site"]

    readme -->|"referenced by"| images
    readme -->|"Jekyll compiles"| site
    workflow -->|"actions/jekyll-build-pages@v1\nsource: ./"| site
    site -->|"actions/upload-pages-artifact@v3\nthen actions/deploy-pages@v4"| pages

    contributor["Contributor\nPull Request to README.md"]
    contributor -->|"merged → push to main"| readme
    readme -->|"triggers on.push.branches: main"| workflow
```

Sources: [README.md:5](), [.github/workflows/jekyll-gh-pages.yml:26-51]()

---

## Intended Audience

The repository serves two types of users:

| User Type | How They Interact |
|---|---|
| **Learner / Practitioner** | Visits the GitHub Pages site or the GitHub repo page; browses the `README.md` table; follows links to external resources |
| **Contributor** | Forks the repo, adds entries to the `README.md` table, and opens a pull request; a merge to `main` triggers the workflow and republishes the site |

Contribution guidance is described in [README.md:9]():

> *This list is continuously updated. — You can take pull requests and contribute. All Links are tested and working fine. Please ping if any link doesn't work.*

For details on how to contribute entries, see [Contributing to the Index](#2.5).

Sources: [README.md:9]()

---

