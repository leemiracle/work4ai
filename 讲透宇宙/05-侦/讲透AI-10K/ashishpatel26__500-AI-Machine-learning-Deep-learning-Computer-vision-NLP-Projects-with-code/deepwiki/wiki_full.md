# Page: Overview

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

# Page: Project Index

# Project Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The **Project Index** is the primary content of this repository. It is implemented as a single, flat Markdown table in [README.md]() and serves as a human-navigable catalog of 500+ external AI/ML/DL/CV/NLP project resources. This page describes the structure of that table, how entries are categorized, and how to interpret the index.

For information on how `README.md` is published as a static website, see [Site Deployment and Infrastructure](#3). For information on the CI/CD pipeline specifically, see [Jekyll Build and GitHub Pages Workflow](#3.1).

---

## The Index as a Markdown Table

The entire project catalog is encoded as a single GFM (GitHub-Flavored Markdown) table beginning at [README.md:11-12]() with the header row:

```
| Sr No | Name | Link |
| ----- | ---- | ---- |
```

Each subsequent row is one entry. All 103 currently-listed entries occupy [README.md:13-115](). The table has exactly three columns:

| Column | Content |
|--------|---------|
| `Sr No` | Sequential integer identifier (1–103+) |
| `Name` | Human-readable title of the resource |
| `Link` | Markdown hyperlink using a 👆 emoji as the anchor text |

**Entry format example** ([README.md:13]()):
```
| 1 | 365 Days Computer Vision Learning | [👆](https://github.com/ashishpatel26/...) |
```

The list is intentionally flat — there are no subsections, headings, or grouping rows within the table itself. All categorization is implicit in the entry names.

Sources: [README.md:1-12]()

---

## Entry Count and Scope

The repository title advertises "500+" projects, but the current index contains 103 numbered entries. Each entry typically links to a *collection* (e.g., "20 Deep Learning Projects", "1000+ Computer Vision Codes") rather than a single project, so the aggregate count of individual projects reachable through the index is substantially higher. The footer at [README.md:116]() confirms the list is actively growing: `***More Projects list is coming...!!!***`

Sources: [README.md:13-116]()

---

## Implicit Category Structure

Although the table has no section dividers, entries cluster into recognizable thematic groups. The following diagram maps entry serial numbers to their dominant subject area.

**Diagram: Entry Number to Subject Area Mapping**

```mermaid
graph TD
    T["README.md Table\n(Sr No 1-103)"]

    T --> CV["Computer Vision\nSr: 1, 20, 29, 36, 56, 62, 64-70, 92, 94, 96"]
    T --> NLP["Natural Language Processing\nSr: 2, 11, 16, 23, 39, 43, 51, 58-60, 83-87, 95, 102"]
    T --> ML["Machine Learning\n(General)\nSr: 4, 6, 10, 13-15, 24-27, 34, 35, 44-47, 49, 53, 61, 63, 72"]
    T --> DL["Deep Learning\nSr: 5, 18, 21, 28, 33, 57, 71, 78, 80, 97-100, 103"]
    T --> GAN["GANs / Generative\nSr: 91, 99"]
    T --> NLP_TRANS["Transformers / LLMs\nSr: 2, 43, 50, 85"]
    T --> META["Meta / Resources\nSr: 3, 7-9, 12, 30-32, 37-38, 45, 54, 88-90"]
    T --> KAGGLE["Kaggle / Competition\nSr: 74, 76, 79, 82"]
    T --> HEALTH["Healthcare / COVID-19\nSr: 19, 22"]
```

Sources: [README.md:13-115]()

---

## Link Destination Distribution

The index links outward to multiple external platforms. The following table summarizes the primary destination categories and representative entries.

| Destination Platform | Approx. Entry Count | Representative Entries (Sr No) |
|---|---|---|
| GitHub repositories (third-party) | ~55 | 33, 34, 36, 39, 40–57, 62, 68–100 |
| Medium (amankharwal, coders-camp, etc.) | ~20 | 4, 6, 7, 10–19, 81, 101, 102 |
| data-flair.training | 9 | 24–32 |
| GitHub repositories (ashishpatel26) | 4 | 1, 2, 3, 37 |
| Other (kdnuggets, thecleverprogrammer, becominghuman.ai, etc.) | ~8 | 5, 8, 20, 35, 63, 66, 67, 103 |

Sources: [README.md:13-115]()

---

## File Structure and Rendering

The diagram below bridges the repository's file structure to the rendered output users interact with.

**Diagram: README.md Content Model**

```mermaid
flowchart TD
    subgraph README_file ["README.md (file)"]
        H["Header: title text\n[README.md:1-3]"]
        IMG["Image: Colorful Futuristic Poster GIF\n[README.md:5]"]
        BADGE["LinkedIn badge\n[README.md:7]"]
        NOTE["Contribution note\n[README.md:9]"]
        TABLE_HEAD["Table header row\n| Sr No | Name | Link |\n[README.md:11-12]"]
        ROWS["Table rows (entries 1-103)\n[README.md:13-115]"]
        FOOTER["Footer: more coming\n[README.md:116]"]
    end

    TABLE_HEAD --> ROWS
    ROWS --> ENTRY1["Sr 1: 365 Days Computer Vision Learning\n→ github.com/ashishpatel26/365-Days..."]
    ROWS --> ENTRY2["Sr 2: Treasure of Transformers\n→ github.com/ashishpatel26/Treasure-of-Transformers"]
    ROWS --> ENTRY3["Sr 3: Andrew NG Notes\n→ github.com/ashishpatel26/Andrew-NG-Notes"]
    ROWS --> ENTRY_N["... Sr 4-103 ..."]
```

Sources: [README.md:1-119]()

---

## Reading an Entry

Each row in the table is self-contained. The `Link` column always uses the literal 👆 emoji as anchor text — the destination URL is embedded in the Markdown hyperlink syntax and only visible in the raw file or on hover. There is no descriptive text beyond the `Name` column.

To find entries by topic, scan the `Name` column. Common patterns in names that identify the entry type:

| Name Pattern | Implies |
|---|---|
| `N+ <Topic> Projects with code` | Collection of code repos or articles on a theme |
| `Awesome <Topic>` | A curated "awesome list" GitHub repository |
| `<Topic> Paper with Code` | Research papers paired with implementations |
| `SOTA / State of the Art` | Benchmark-tracking repositories |
| `<N> Days <Topic> Learning` | Structured daily-learning challenge repos |
| `Pretrained Model / Hub` | Model weight repositories |

Sources: [README.md:13-115]()

---

## Subsections

The following child pages provide deeper detail on each thematic cluster in the index:

- [Machine Learning and Deep Learning Projects](#2.1) — Regression, classification, unsupervised learning, time series, GANs, production DL, AutoML
- [Computer Vision Projects](#2.2) — OpenCV projects, 3D CV, object detection, geospatial applications
- [Natural Language Processing Projects](#2.3) — Sentiment analysis, chatbots, Transformers, sentence embeddings, NLP datasets
- [Resource Collections](#2.4) — Awesome Lists, Papers with Code, pretrained model hubs, tutorials, Kaggle collections
- [Contributing to the Index](#2.5) — Pull request process and guidelines for adding new entries

---

# Page: Machine Learning and Deep Learning Projects

# Machine Learning and Deep Learning Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Machine Learning (ML) and Deep Learning (DL) entries in the project index found in [README.md:1-116](). These entries cover regression, classification, unsupervised learning, time series forecasting, neural networks, GANs, production DL, and AutoML projects. Each entry is a numbered row in the index table, pointing to an external resource.

For Computer Vision entries, see [2.2](#2.2). For NLP entries, see [2.3](#2.3). For broad resource collections and Awesome Lists, see [2.4](#2.4). For the structure of the index table itself, see [2](#2).

---

## How Entries Are Structured

Every ML/DL entry in the README follows the same row format in the Markdown table defined at [README.md:11-12]():

```
| Sr No | Name | Link |
```

- **Sr No**: Sequential integer identifier (1–103+)
- **Name**: Short plain-text description of the project or collection
- **Link**: Emoji hyperlink (`👆`) pointing to an external URL

There is no internal code, notebook, or dataset in this repository. All ML/DL content is accessed by following the external links.

---

## Machine Learning Projects

The ML entries in the index span a wide range of problem types. The table below lists each relevant entry with its row number in [README.md](), its description, and the type of external resource it links to.

### Regression and Classification

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 14 | 10 Machine learning Projects for Regression Analysis | Medium article (amankharwal.medium.com) |
| 15 | 10 Machine learning Project for Classification with Python | Medium article (medium.datadriveninvestor.com) |
| 6 | 20 Machine learning Project | Medium article (amankharwal.medium.com) |
| 10 | 20 Machine Learning Projects on Future Prediction with Python | Medium article (amankharwal.medium.com) |

Sources: [README.md:22-28]()

### Time Series Forecasting

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 4 | 10 Machine Learning Projects on Time Series Forecasting | Medium article (coders-camp) |
| 100 | Time Series Projects Code | GitHub repository (LSTM and GAN-based stock price forecasting) |

Sources: [README.md:16-17](), [README.md:112]()

### Unsupervised Learning

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 13 | All Unsupervised learning Projects | Medium article (amankharwal.medium.com) |
| 17 | 4 Recommendations Projects with Python | Medium article (coders-camp) |

Sources: [README.md:25](), [README.md:29]()

### Healthcare and COVID-19 Applications

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 19 | 5 COVID19 Projects with Python | Medium article (amankharwal.medium.com) |
| 22 | 5 Machine learning Project for healthcare | Medium article (medium.datadriveninvestor.com) |

Sources: [README.md:31](), [README.md:34]()

### Object Detection

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 101 | 12 Machine learning Object Detection | Medium article (amankharwal.medium.com) |

Sources: [README.md:113]()

### Large ML Collections

| Row | Entry Name | Count Claim | External Resource Type |
|-----|-----------|-------------|----------------------|
| 24/26 | Machine Learning Projects for 2021 | 47 / 28 | data-flair.training blog |
| 34 | Machine learning Codes | 500+ | GitHub (josephmisiti/awesome-machine-learning) |
| 44 | Production Machine learning Projects | 100+ | GitHub (EthicalML/awesome-production-machine-learning) |
| 45 | Machine Learning Resources Collection | 300+ | GitHub (ujjwalkarn/Machine-Learning-Tutorials) |
| 47 | Machine learning Project Ideas with code | 150+ | GitHub (src-d/awesome-machine-learning-on-source-code) |
| 48 | AutoML Projects with code | 100+ | GitHub (hibayesian/awesome-automl-papers) |
| 49 | Machine Learning Model Interpretability Code Frameworks | 100+ | GitHub (jphall663/awesome-machine-learning-interpretability) |
| 50 | Multi Model Machine learning Code Projects | 120+ | GitHub (pliang279/awesome-multimodal-ml) |
| 61 | Machine Learning Projects definition | 364+ | projectworlds.in |
| 63 | Machine learning Projects Information | 1000+ | 1000projects.org |
| 72 | Data Analysis and Machine learning Projects | — | GitHub (rhiever/Data-Analysis-and-Machine-Learning-Projects) |
| 81 | 180 Machine learning Project | 180 | Medium article (coders-camp) |

Sources: [README.md:37-38](), [README.md:46](), [README.md:57-62](), [README.md:73](), [README.md:75](), [README.md:84](), [README.md:93]()

---

## Deep Learning Projects

### Neural Network Projects

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 5 | 20 Deep Learning Projects Solved and Explained with Python | thecleverprogrammer.com |
| 18 | 20 Deep learning Project with python | Medium article (coders-camp) |
| 21 | 8 Neural Network Project with python | Medium article (medium.datadriveninvestor.com) |
| 28 | 23 Deep learning Projects with Source Code for 2021 | data-flair.training blog |

Sources: [README.md:17](), [README.md:30](), [README.md:33](), [README.md:40]()

### Generative Adversarial Networks (GANs)

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 91 | Generative Adversarial nets | GitHub (zhangqianhui/AdversarialNetsPapers) |
| 99 | GANs Collection | GitHub (The-AI-Summer/GANs-in-Computer-Vision) |

Sources: [README.md:103](), [README.md:111]()

### Production Deep Learning

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 98 | Deep learning in Production | GitHub (The-AI-Summer/Deep-Learning-In-Production) |
| 97 | Zero to Hero Tensorflow Tutorial | GitHub (mrdbourke/tensorflow-deep-learning) |

Sources: [README.md:109-110]()

### AutoML / AutoDL

| Row | Entry Name | External Resource Type |
|-----|-----------|----------------------|
| 80 | Auto Deep learning Project | GitHub (D-X-Y/AutoDL-Projects) |
| 48 | 100 + AutoML Projects with code | GitHub (hibayesian/awesome-automl-papers) |

Sources: [README.md:92](), [README.md:60]()

### Large DL Collections

| Row | Entry Name | Count Claim | External Resource Type |
|-----|-----------|-------------|----------------------|
| 33 | Top Deep learning Codes | 500+ | GitHub (aymericdamien/TopDeepLearning) |
| 57 | Awesome Deep learning Collection | 1000+ | GitHub (ChristosChristofidis/awesome-deep-learning) |
| 71 | Deep learning Treasure | — | GitHub (kmario23/deep-learning-drizzle) |
| 78 | Deep and Machine learning Projects | — | GitHub (nitinkaushik01/Deep_and_Machine_Learning_Projects) |
| 54 | Reproducible Research Projects of ML and DL | 100+ | GitHub (leipzig/awesome-reproducible-research) |

Sources: [README.md:45](), [README.md:69](), [README.md:83](), [README.md:90](), [README.md:66]()

---

## Taxonomy Diagram

The following diagram maps the ML/DL subcategory taxonomy to specific row numbers in [README.md]().

**ML/DL Index Entry Taxonomy**

```mermaid
graph TD
    MLSECTION["README.md\nML and DL Entries"]

    MLSECTION --> REGRESSION["Regression and Classification\n(rows 6, 10, 14, 15)"]
    MLSECTION --> TIMESERIES["Time Series Forecasting\n(rows 4, 100)"]
    MLSECTION --> UNSUPERVISED["Unsupervised and Recommendation\n(rows 13, 17)"]
    MLSECTION --> HEALTHCARE["Healthcare and COVID-19\n(rows 19, 22)"]
    MLSECTION --> OBJDET["Object Detection\n(row 101)"]
    MLSECTION --> MLCOLLECT["Large ML Collections\n(rows 24, 26, 34, 44, 45, 47, 48, 49, 50, 61, 63, 72, 81)"]

    MLSECTION --> NEURAL["Neural Network Projects\n(rows 5, 18, 21, 28)"]
    MLSECTION --> GANS["GANs and Generative Models\n(rows 91, 99)"]
    MLSECTION --> PRODUCTION["Production DL\n(rows 97, 98)"]
    MLSECTION --> AUTODL["AutoML and AutoDL\n(rows 48, 80)"]
    MLSECTION --> DLCOLLECT["Large DL Collections\n(rows 33, 54, 57, 71, 78)"]
```

Sources: [README.md:11-116]()

---

## External Resource Type Breakdown

ML/DL entries link to three primary external platform types. The diagram below maps each category to the platforms that host its entries.

**ML/DL Entry Source Platforms by Category**

```mermaid
graph LR
    REGRESSION["Regression and Classification"] --> MEDIUM["Medium\n(amankharwal, datadriveninvestor)"]
    TIMESERIES["Time Series Forecasting"] --> MEDIUM
    TIMESERIES --> GITHUB["GitHub Repositories"]
    UNSUPERVISED["Unsupervised Learning"] --> MEDIUM
    HEALTHCARE["Healthcare and COVID-19"] --> MEDIUM
    OBJDET["Object Detection"] --> MEDIUM

    NEURAL["Neural Networks"] --> MEDIUM
    NEURAL --> DATAFLAIR["data-flair.training"]
    NEURAL --> CLEVERPROG["thecleverprogrammer.com"]
    GANS["GANs"] --> GITHUB
    PRODUCTION["Production DL"] --> GITHUB
    AUTODL["AutoML and AutoDL"] --> GITHUB

    MLCOLLECT["Large ML Collections"] --> GITHUB
    MLCOLLECT --> DATAFLAIR
    DLCOLLECT["Large DL Collections"] --> GITHUB
```

Sources: [README.md:16-17](), [README.md:22-34](), [README.md:37-62](), [README.md:83-92](), [README.md:103-115]()

---

## README Row Index: ML and DL Entries at a Glance

The complete set of ML/DL rows, their line numbers in [README.md](), and their short names are listed below for quick lookup.

| Row | README Line | Short Name |
|-----|------------|------------|
| 4 | [README.md:16]() | 10 ML Projects on Time Series Forecasting |
| 5 | [README.md:17]() | 20 Deep Learning Projects Solved and Explained |
| 6 | [README.md:18]() | 20 Machine learning Projects |
| 10 | [README.md:22]() | 20 ML Projects on Future Prediction |
| 13 | [README.md:25]() | All Unsupervised learning Projects |
| 14 | [README.md:26]() | 10 ML Projects for Regression Analysis |
| 15 | [README.md:27]() | 10 ML Projects for Classification |
| 17 | [README.md:29]() | 4 Recommendations Projects |
| 18 | [README.md:30]() | 20 Deep learning Projects |
| 19 | [README.md:31]() | 5 COVID19 Projects |
| 21 | [README.md:33]() | 8 Neural Network Projects |
| 22 | [README.md:34]() | 5 ML Projects for Healthcare |
| 24 | [README.md:36]() | 47 ML Projects for 2021 |
| 26 | [README.md:38]() | 28 ML Projects for 2021 |
| 28 | [README.md:40]() | 23 Deep learning Projects for 2021 |
| 33 | [README.md:45]() | 500 + Top Deep learning Codes |
| 34 | [README.md:46]() | 500 + Machine learning Codes |
| 37 | [README.md:49]() | 300 + Industry wise Real world projects |
| 44 | [README.md:56]() | 100 + Production Machine learning Projects |
| 45 | [README.md:57]() | 300 + Machine Learning Resources Collection |
| 47 | [README.md:59]() | 150 + ML Project Ideas with code |
| 48 | [README.md:60]() | 100 + AutoML Projects with code |
| 49 | [README.md:61]() | 100 + ML Model Interpretability Frameworks |
| 50 | [README.md:62]() | 120 + Multi-Modal ML Projects |
| 54 | [README.md:66]() | 100 + Reproducible Research Projects of ML and DL |
| 57 | [README.md:69]() | 1000 + Awesome Deep learning Collection |
| 61 | [README.md:73]() | 364 + ML Projects definition |
| 63 | [README.md:75]() | 1000 + ML Projects Information |
| 71 | [README.md:83]() | Deep learning Treasure |
| 72 | [README.md:84]() | Data Analysis and ML Projects |
| 78 | [README.md:90]() | Deep and ML Projects |
| 80 | [README.md:92]() | Auto Deep learning Project |
| 81 | [README.md:93]() | 180 ML Projects |
| 91 | [README.md:103]() | Generative Adversarial nets |
| 97 | [README.md:109]() | Zero to Hero Tensorflow Tutorial |
| 98 | [README.md:110]() | Deep learning in Production |
| 99 | [README.md:111]() | GANs Collection |
| 100 | [README.md:112]() | Time Series Projects Code |
| 101 | [README.md:113]() | 12 ML Object Detection |

Sources: [README.md:11-115]()

---

## Notes on Entry Overlap

Several entries span both ML and DL categories or are general enough to overlap with other sections of the index:

- Row 37 (`300 + Industry wise Real world projects`) links to `ashishpatel26/Real-time-ML-Project`, a GitHub repository owned by the same author — see [README.md:49]().
- Row 78 (`Deep and Machine learning Projects`) covers both ML and DL simultaneously — see [README.md:90]().
- Row 103 (`Learning Material for Deep Learning, ML, Computer Vision and NLP`) is cross-domain — see [README.md:115]().
- Rows 24 and 26 both link to the same `data-flair.training/blogs/machine-learning-project-ideas/` URL — see [README.md:36-38]().
- Rows 74 and 79 also duplicate the same external URL (`alexattia/Data-Science-Projects`) — see [README.md:86-91]().

For NLP entries that appear in combined-domain collections, see [2.3](#2.3). For Computer Vision entries, see [2.2](#2.2).

---

# Page: Computer Vision Projects

# Computer Vision Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers the Computer Vision (CV) entries within the project index ([`README.md`](README.md)). It describes what types of CV resources are listed, how they are categorized, and what distinguishes each sub-group. For general information about how the index is structured and how to read entry tables, see the [Project Index](#2) page. For ML/DL-focused entries, see [Machine Learning and Deep Learning Projects](#2.1). For resource meta-collections such as awesome lists and SOTA trackers, see [Resource Collections](#2.4).

---

## Scope

The CV section spans entries numbered 1, 20, 29, 36, 56, 62, 64–70, 92, 94, 95, 96, 99, 101, and 103 in [`README.md`](README.md). These entries link to structured project collections, OpenCV code repositories, 3D vision research, geospatial notebooks, object detection guides, and conference paper-with-code archives.

---

## Entry Table

The following table reproduces all CV-relevant entries from [`README.md:11-116`]() with their index numbers, titles, and link targets. Entries are drawn from the original index without renumbering.

| Index # | Title | Link Target |
|---------|-------|-------------|
| 1 | 365 Days Computer Vision Learning | `github.com/ashishpatel26/365-Days-Computer-Vision-Learning-Linkedin-Post` |
| 20 | 9 Computer Vision Project with Python | `becominghuman.ai` |
| 29 | 25 Computer Vision Projects with Source Code for 2021 | `data-flair.training` |
| 36 | 1000+ Computer Vision Codes | `github.com/jbhuang0604/awesome-computer-vision` |
| 56 | 8+ OpenCV Projects | `github.com/moadmmh/Awesome-OpenCV` |
| 62 | 300+ Google Earth Engine Jupyter Notebooks | `github.com/giswqs/earthengine-py-notebooks` |
| 64 | 11 Computer Vision Projects with Code | `github.com/akshaybhatia10/ComputerVision-Projects` |
| 65 | 13 Computer Vision Projects with Code | `github.com/anuragreddygv323/computer-vision-projects` |
| 66 | 13 Cool Computer Vision GitHub Projects To Inspire You | `machinelearningknowledge.ai` |
| 67 | Open-Source Computer Vision Projects (With Tutorials) | `theclickreader.com` |
| 68 | OpenCV Computer Vision Projects with Python | `github.com/PacktPublishing/OpenCV-Computer-Vision-Projects-with-Python` |
| 69 | 100+ Computer Vision Algorithm Implementation | `github.com/gmalivenko/awesome-computer-vision-models` |
| 70 | 80+ Computer Vision Learning Code | `github.com/spmallick/learnopencv` |
| 92 | Computer Vision Paper with Code | `github.com/DWCTOD/CVPR2022-Papers-with-Code-Demo` |
| 94 | 3D Computer Vision Research Projects | `github.com/Tom-Hardy-3D-Vision-Workshop/awesome-3D-vision` |
| 95 | NLP and Computer Vision Project Collection | `github.com/NELSONZHAO/zhihu` |
| 96 | Udacity Collection of Computer Vision Projects | `github.com/Bjarten/computer-vision-ND` |
| 99 | GANs Collection (CV-focused) | `github.com/The-AI-Summer/GANs-in-Computer-Vision` |
| 101 | 12 Machine Learning Object Detection Projects | `amankharwal.medium.com` |
| 103 | Learning Material for DL, ML, CV and NLP | `github.com/kmario23/deep-learning-drizzle` |

Sources: [`README.md:11-116`]()

---

## Category Breakdown

CV entries in the index fall into five distinct categories. The following diagram maps each index entry to its category.

**Diagram: CV Index Entry Taxonomy**

```mermaid
graph TD
    CV["Computer Vision Entries\nin README.md"]

    CV --> STRUCTURED["Structured Learning\nCollections"]
    CV --> OPENCV["OpenCV Projects"]
    CV --> THREED["3D Computer Vision"]
    CV --> GEO["Geospatial / Earth Engine"]
    CV --> ALGO["Algorithm Implementations\n& Code Collections"]
    CV --> PAPER["Conference Papers\nwith Code"]
    CV --> OBJ["Object Detection"]

    STRUCTURED --> E1["Entry 1: 365-Days-Computer-Vision-Learning-Linkedin-Post"]
    STRUCTURED --> E96["Entry 96: computer-vision-ND (Udacity)"]
    STRUCTURED --> E70["Entry 70: learnopencv (spmallick)"]
    STRUCTURED --> E20["Entry 20: 9 CV Projects (becominghuman.ai)"]
    STRUCTURED --> E29["Entry 29: 25 CV Projects (data-flair.training)"]

    OPENCV --> E56["Entry 56: Awesome-OpenCV (moadmmh)"]
    OPENCV --> E68["Entry 68: OpenCV-Computer-Vision-Projects-with-Python (PacktPublishing)"]

    THREED --> E94["Entry 94: awesome-3D-vision (Tom-Hardy-3D-Vision-Workshop)"]

    GEO --> E62["Entry 62: earthengine-py-notebooks (giswqs)"]

    ALGO --> E36["Entry 36: awesome-computer-vision (jbhuang0604)"]
    ALGO --> E64["Entry 64: ComputerVision-Projects (akshaybhatia10)"]
    ALGO --> E65["Entry 65: computer-vision-projects (anuragreddygv323)"]
    ALGO --> E69["Entry 69: awesome-computer-vision-models (gmalivenko)"]

    PAPER --> E92["Entry 92: CVPR2022-Papers-with-Code-Demo (DWCTOD)"]
    PAPER --> E99["Entry 99: GANs-in-Computer-Vision (The-AI-Summer)"]
    PAPER --> E95["Entry 95: zhihu NLP+CV collection (NELSONZHAO)"]

    OBJ --> E101["Entry 101: 12 Object Detection Projects (amankharwal.medium.com)"]
    OBJ --> E103["Entry 103: deep-learning-drizzle (kmario23)"]
```

Sources: [`README.md:13`](), [`README.md:32`](), [`README.md:41`](), [`README.md:48`](), [`README.md:68`](), [`README.md:74-82`](), [`README.md:104`](), [`README.md:106-116`]()

---

## Category Details

### Structured Learning Collections

These entries are designed for progressive skill-building rather than single project showcases.

| Entry # | Resource | Format |
|---------|----------|--------|
| 1 | `365-Days-Computer-Vision-Learning-Linkedin-Post` | Day-by-day GitHub repo |
| 96 | `computer-vision-ND` (Bjarten) | Udacity Nanodegree notebooks |
| 70 | `learnopencv` (spmallick) | 80+ topic-specific code notebooks |
| 20 | 9 CV Projects (becominghuman.ai) | Article with embedded code |
| 29 | 25 CV Projects (data-flair.training) | Tutorial article series |

Entry 1 (`365-Days-Computer-Vision-Learning-Linkedin-Post`) is authored by the same individual who maintains this repository (`ashishpatel26`), making it the only first-party CV resource in the index. See [`README.md:13`]().

Sources: [`README.md:13`](), [`README.md:32`](), [`README.md:41`](), [`README.md:82`](), [`README.md:108`]()

---

### OpenCV Projects

Two entries specifically target the OpenCV library:

- **Entry 56** — `Awesome-OpenCV` by `moadmmh`: A curated list of 8+ standalone OpenCV project implementations. See [`README.md:68`]().
- **Entry 68** — `OpenCV-Computer-Vision-Projects-with-Python` by `PacktPublishing`: Companion code for a Packt book, containing structured chapter-by-chapter projects. See [`README.md:80`]().

Entry 70 (`learnopencv` by `spmallick`) also uses OpenCV extensively and can be considered supplementary to this group, though it skews toward algorithm learning rather than project packaging.

Sources: [`README.md:68`](), [`README.md:80`](), [`README.md:82`]()

---

### 3D Computer Vision

| Entry # | Resource | GitHub Path |
|---------|----------|-------------|
| 94 | 3D Computer Vision Research Projects | `Tom-Hardy-3D-Vision-Workshop/awesome-3D-vision` |

This is an "awesome list" style collection focusing on 3D vision research: depth estimation, point cloud processing, and related domains. See [`README.md:106`]().

Sources: [`README.md:106`]()

---

### Geospatial / Earth Engine

| Entry # | Resource | GitHub Path |
|---------|----------|-------------|
| 62 | 300+ Google Earth Engine Jupyter Notebooks | `giswqs/earthengine-py-notebooks` |

This entry covers applied remote sensing and satellite image analysis using Google Earth Engine via Python. It is the only geospatial CV entry in the index. See [`README.md:74`]().

Sources: [`README.md:74`]()

---

### Algorithm Implementations and Code Collections

Larger-scale repositories aggregating CV algorithms or project implementations.

| Entry # | Resource | Scale |
|---------|----------|-------|
| 36 | `jbhuang0604/awesome-computer-vision` | 1000+ codes |
| 64 | `akshaybhatia10/ComputerVision-Projects` | 11 projects |
| 65 | `anuragreddygv323/computer-vision-projects` | 13 projects |
| 69 | `gmalivenko/awesome-computer-vision-models` | 100+ algorithm implementations |

Sources: [`README.md:48`](), [`README.md:76`](), [`README.md:77`](), [`README.md:81`]()

---

### Conference Papers with Code

| Entry # | Resource | Scope |
|---------|----------|-------|
| 92 | `DWCTOD/CVPR2022-Papers-with-Code-Demo` | CVPR 2022 papers |
| 99 | `The-AI-Summer/GANs-in-Computer-Vision` | GAN models in CV context |
| 95 | `NELSONZHAO/zhihu` | Mixed NLP + CV collection |

Entry 92 is the only conference-proceedings-specific entry in the CV section. It mirrors the structure of the Papers with Code meta-collection listed under [Resource Collections](#2.4). See [`README.md:104`]().

The GANs entry (99) also appears in the DL section context; for full GAN-related coverage see [Machine Learning and Deep Learning Projects](#2.1).

Sources: [`README.md:104`](), [`README.md:111`](), [`README.md:107`]()

---

### Object Detection

| Entry # | Resource | Link |
|---------|----------|------|
| 101 | 12 Machine Learning Object Detection Projects | `amankharwal.medium.com` |
| 103 | Learning Material for DL, ML, CV and NLP (`deep-learning-drizzle`) | `kmario23/deep-learning-drizzle` |

Entry 101 is a Medium article listing 12 object detection projects with Python. Entry 103 (`deep-learning-drizzle`) spans multiple domains (DL, CV, NLP) and is cross-referenced in the DL section as entry 71. See [`README.md:113`]() and [`README.md:83`]().

Sources: [`README.md:113`](), [`README.md:83`](), [`README.md:115`]()

---

## Link Target Distribution for CV Entries

The CV entries point to a narrower set of link targets compared to the overall index. GitHub repositories dominate, with a smaller share going to article platforms.

**Diagram: CV Entry Link Target Types (mapped to README.md index numbers)**

```mermaid
graph LR
    subgraph "GitHub Repositories"
        G1["ashishpatel26/365-Days-Computer-Vision-Learning-Linkedin-Post\n(Entry 1)"]
        G2["jbhuang0604/awesome-computer-vision\n(Entry 36)"]
        G3["moadmmh/Awesome-OpenCV\n(Entry 56)"]
        G4["giswqs/earthengine-py-notebooks\n(Entry 62)"]
        G5["akshaybhatia10/ComputerVision-Projects\n(Entry 64)"]
        G6["anuragreddygv323/computer-vision-projects\n(Entry 65)"]
        G7["PacktPublishing/OpenCV-Computer-Vision-Projects-with-Python\n(Entry 68)"]
        G8["gmalivenko/awesome-computer-vision-models\n(Entry 69)"]
        G9["spmallick/learnopencv\n(Entry 70)"]
        G10["DWCTOD/CVPR2022-Papers-with-Code-Demo\n(Entry 92)"]
        G11["Tom-Hardy-3D-Vision-Workshop/awesome-3D-vision\n(Entry 94)"]
        G12["NELSONZHAO/zhihu\n(Entry 95)"]
        G13["Bjarten/computer-vision-ND\n(Entry 96)"]
        G14["The-AI-Summer/GANs-in-Computer-Vision\n(Entry 99)"]
        G15["kmario23/deep-learning-drizzle\n(Entry 103)"]
    end

    subgraph "Article Platforms"
        A1["becominghuman.ai\n(Entry 20)"]
        A2["data-flair.training\n(Entry 29)"]
        A3["machinelearningknowledge.ai\n(Entry 66)"]
        A4["theclickreader.com\n(Entry 67)"]
        A5["amankharwal.medium.com\n(Entry 101)"]
    end
```

Sources: [`README.md:13`](), [`README.md:32`](), [`README.md:41`](), [`README.md:48`](), [`README.md:68`](), [`README.md:74-82`](), [`README.md:104-116`]()

---

## Relationship Between CV Entries and README.md Structure

The following diagram maps how CV entries relate to their position within `README.md` and what data fields each row exposes. All entries follow the three-column table format defined at [`README.md:11-12`]().

**Diagram: README.md Table Structure Applied to CV Entries**

```mermaid
erDiagram
    README_TABLE {
        int SrNo
        string Name
        string Link
    }
    CV_ENTRY {
        int SrNo
        string Title
        string ExternalURL
        string Category
    }
    LINK_TARGET {
        string Domain
        string RepoPath
        string ResourceType
    }

    README_TABLE ||--o{ CV_ENTRY : "contains"
    CV_ENTRY }o--|| LINK_TARGET : "points to"
```

Sources: [`README.md:11-12`](), [`README.md:13`](), [`README.md:32`]()

---

## Notes on Coverage

- **No self-contained code** exists for CV within this repository. All CV material is accessed via external hyperlinks from `README.md`.
- Entry 1 (`365-Days-Computer-Vision-Learning-Linkedin-Post`) is the only CV entry where the linked repository is authored by `ashishpatel26`, the repository owner.
- Several entries (95, 99, 103) are cross-domain and also appear in DL or NLP contexts. Cross-referencing these with [Machine Learning and Deep Learning Projects](#2.1) and [Natural Language Processing Projects](#2.3) is recommended.
- The `learnopencv` repo (entry 70) by `spmallick` is broadly regarded as a comprehensive OpenCV learning source; it appears here under structured learning but also covers algorithm implementation territory.

Sources: [`README.md:9`](), [`README.md:13`](), [`README.md:82`](), [`README.md:107`](), [`README.md:111`](), [`README.md:115`]()

---

# Page: Natural Language Processing Projects

# Natural Language Processing Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the Natural Language Processing (NLP) entries in the project index contained in [README.md:1-116](). These entries link to external resources — GitHub repositories, Medium articles, and hosted notebooks — covering sentiment analysis, chatbots, transformer and language model collections, sentence embeddings, and NLP datasets.

This page covers only the NLP-focused subset of the index. For machine learning and deep learning entries, see [2.1](#2.1). For computer vision entries, see [2.2](#2.2). For resource meta-collections (awesome lists, Papers with Code, etc.), see [2.4](#2.4).

---

## NLP Entry Overview

The table below lists all NLP-oriented entries in `README.md`, with their index number, title, linked destination type, and the broad category each falls into. Where an entry spans multiple domains (e.g., NLP + CV), it is included here if NLP is a primary focus.

| Index # | README Line | Title | Destination Type | Category |
|---------|-------------|-------|-----------------|----------|
| 2 | [README.md:14]() | 125+ NLP Language Models Treasure of Transformers | GitHub repo | Transformers / Language Models |
| 11 | [README.md:23]() | 4 Chatbot Project With Python | Medium article | Chatbots |
| 16 | [README.md:28]() | 6 Sentimental Analysis Projects with Python | Medium article | Sentiment Analysis |
| 23 | [README.md:35]() | 5 NLP Project with Python | Medium article | General NLP |
| 39 | [README.md:51]() | 363+ NLP Project with Code | GitHub repo | NLP Collection |
| 43 | [README.md:55]() | 100+ Sentence Embedding (NLP Resources) | GitHub repo | Sentence Embeddings |
| 51 | [README.md:63]() | Awesome Chatbot Projects | GitHub repo | Chatbots |
| 58 | [README.md:70]() | 200+ Awesome NLP Learning Collection | GitHub repo | NLP Collection |
| 59 | [README.md:71]() | 200+ The Super Duper NLP Repo | External site | NLP Collection |
| 60 | [README.md:72]() | 100+ NLP Dataset for your Projects | External site | NLP Datasets |
| 83 | [README.md:95]() | Awesome NLP Project Ideas | External site | NLP Collection |
| 84 | [README.md:96]() | 12 NLP Projects | GitHub repo | NLP Collection |
| 85 | [README.md:97]() | Advance NLP Projects | GitHub repo | Advanced NLP |
| 86 | [README.md:98]() | 6 Amazing NLP Projects | GitHub repo | General NLP |
| 87 | [README.md:99]() | NLP Beginner Projects | GitHub repo | General NLP |
| 95 | [README.md:107]() | NLP and Computer Vision Project Collection | GitHub repo | NLP + CV |
| 102 | [README.md:114]() | 20 NLP Project with Python | Medium article | General NLP |
| 103 | [README.md:115]() | Learning Material for DL, ML, CV and NLP | GitHub repo | Multi-domain |

Sources: [README.md:14](), [README.md:23](), [README.md:28](), [README.md:35](), [README.md:51](), [README.md:55](), [README.md:63](), [README.md:70](), [README.md:71](), [README.md:72](), [README.md:95](), [README.md:96](), [README.md:97](), [README.md:98](), [README.md:99](), [README.md:107](), [README.md:114](), [README.md:115]()

---

## NLP Entry Taxonomy

The following diagram maps each README.md index entry (by number) to its NLP sub-category, as well as the destination repository or site identifier where applicable.

**Diagram: NLP Index Entries by Category**

```mermaid
graph TD
    NLP["README.md NLP Entries"]

    NLP --> SA["Sentiment Analysis"]
    NLP --> CB["Chatbots"]
    NLP --> TF["Transformers & Language Models"]
    NLP --> GEN["General NLP Projects"]
    NLP --> COL["NLP Collections"]
    NLP --> SE["Sentence Embeddings"]
    NLP --> DS["NLP Datasets"]

    SA --> E16["Entry 16\namankharwal.medium.com\n6 Sentiment Analysis Projects"]

    CB --> E11["Entry 11\namankharwal.medium.com\n4 Chatbot Projects"]
    CB --> E51["Entry 51\nfendouai/Awesome-Chatbot"]

    TF --> E2["Entry 2\nashishpatel26/Treasure-of-Transformers"]

    GEN --> E23["Entry 23\ndatadriveninvestor.com\n5 NLP Projects"]
    GEN --> E86["Entry 86\nanujvyas/Natural-Language-Processing-Projects"]
    GEN --> E87["Entry 87\npositivepeng/nlp-beginner-projects"]
    GEN --> E102["Entry 102\ncoders-camp/20 NLP Projects"]

    COL --> E39["Entry 39\nfighting41love/funNLP"]
    COL --> E58["Entry 58\nkeon/awesome-nlp"]
    COL --> E59["Entry 59\nnotebooks.quantumstat.com"]
    COL --> E83["Entry 83\nnirantk.com/awesome-project-ideas"]
    COL --> E84["Entry 84\ngaoisbest/NLP-Projects"]
    COL --> E85["Entry 85\nPacktPublishing/Advanced-NLP-Projects-with-TensorFlow-2.0"]
    COL --> E95["Entry 95\nNELSONZHAO/zhihu"]
    COL --> E103["Entry 103\nkmario23/deep-learning-drizzle"]

    SE --> E43["Entry 43\nSeparius/awesome-sentence-embedding"]

    DS --> E60["Entry 60\nindex.quantumstat.com"]
```

Sources: [README.md:14](), [README.md:23](), [README.md:28](), [README.md:35](), [README.md:51](), [README.md:55](), [README.md:63](), [README.md:70](), [README.md:71](), [README.md:72](), [README.md:95](), [README.md:96](), [README.md:97](), [README.md:98](), [README.md:99](), [README.md:107](), [README.md:114](), [README.md:115]()

---

## Sentiment Analysis

One entry is explicitly dedicated to sentiment analysis:

| Index # | Title | Source |
|---------|-------|--------|
| 16 | 6 Sentimental Analysis Projects with Python | `amankharwal.medium.com` |

[README.md:28]() — This Medium article covers six Python-based sentiment analysis projects. The source platform (`amankharwal.medium.com`) is among the most frequently cited domains in the overall index.

---

## Chatbots

Two entries cover chatbot development:

| Index # | Title | External Identifier | Type |
|---------|-------|---------------------|------|
| 11 | 4 Chatbot Project With Python | `amankharwal.medium.com` | Medium article |
| 51 | Awesome Chatbot Projects | `fendouai/Awesome-Chatbot` | GitHub repo |

- [README.md:23]() — Entry 11 links to a Medium article listing four Python chatbot implementations.
- [README.md:63]() — Entry 51 links to `fendouai/Awesome-Chatbot`, a curated GitHub collection of chatbot frameworks and projects.

---

## Transformers and Language Models

| Index # | Title | External Identifier | Scale |
|---------|-------|---------------------|-------|
| 2 | 125+ NLP Language Models Treasure of Transformers | `ashishpatel26/Treasure-of-Transformers` | 125+ models |

[README.md:14]() — This is the highest-profile NLP entry in the index and is maintained by the same author as this repository (`ashishpatel26`). The linked repo (`ashishpatel26/Treasure-of-Transformers`) catalogs transformer-based language models across NLP tasks.

---

## General NLP Projects

These entries link to project bundles without a single dominant NLP theme:

| Index # | Title | Source | Count |
|---------|-------|--------|-------|
| 23 | 5 NLP Project with Python | `medium.datadriveninvestor.com` | 5 |
| 86 | 6 Amazing NLP Projects | `anujvyas/Natural-Language-Processing-Projects` | 6 |
| 87 | NLP Beginner Projects | `positivepeng/nlp-beginner-projects` | varies |
| 102 | 20 NLP Project with Python | `medium.com/coders-camp` | 20 |

- [README.md:35]() — Entry 23 targets introductory NLP use cases.
- [README.md:98]() — Entry 86 (`anujvyas/Natural-Language-Processing-Projects`) provides a small self-contained GitHub project set.
- [README.md:99]() — Entry 87 (`positivepeng/nlp-beginner-projects`) is aimed at beginners.
- [README.md:114]() — Entry 102 (`coders-camp`) covers 20 NLP tasks.

---

## NLP Project Collections

These are larger meta-collections covering broad NLP territory:

| Index # | Title | External Identifier | Scale |
|---------|-------|---------------------|-------|
| 39 | 363+ NLP Project with Code | `fighting41love/funNLP` | 363+ |
| 58 | 200+ Awesome NLP Learning Collection | `keon/awesome-nlp` | 200+ |
| 59 | The Super Duper NLP Repo | `notebooks.quantumstat.com` | 200+ |
| 83 | Awesome NLP Project Ideas | `nirantk.com/awesome-project-ideas` | curated |
| 84 | 12 NLP Projects | `gaoisbest/NLP-Projects` | 12 |
| 85 | Advance NLP Projects | `PacktPublishing/Advanced-NLP-Projects-with-TensorFlow-2.0` | book-based |
| 95 | NLP and Computer Vision Project Collection | `NELSONZHAO/zhihu` | mixed |
| 103 | Learning Material for DL, ML, CV and NLP | `kmario23/deep-learning-drizzle` | multi-domain |

- [README.md:51]() — `fighting41love/funNLP` is the largest single NLP-focused collection linked, with 363+ projects.
- [README.md:70]() — `keon/awesome-nlp` is a well-known community list covering NLP libraries, courses, and papers.
- [README.md:71]() — `notebooks.quantumstat.com` (Super Duper NLP Repo) is a hosted notebook index, not a GitHub repository.
- [README.md:95]() — Entry 83 (`nirantk.com/awesome-project-ideas`) is also the author of the `NirantK/awesome-project-ideas` GitHub repo linked in Entry 46 (see [2.4](#2.4)).
- [README.md:97]() — Entry 85 (`PacktPublishing/Advanced-NLP-Projects-with-TensorFlow-2.0`) is a publisher-hosted GitHub repo tied to a Packt book, using TensorFlow 2.0.
- [README.md:107]() — Entry 95 (`NELSONZHAO/zhihu`) spans both NLP and CV.
- [README.md:115]() — Entry 103 (`kmario23/deep-learning-drizzle`) is also referenced under the Deep Learning section; it covers multiple domains.

---

## Sentence Embeddings

| Index # | Title | External Identifier | Scale |
|---------|-------|---------------------|-------|
| 43 | 100+ Sentence Embedding (NLP Resources) | `Separius/awesome-sentence-embedding` | 100+ |

[README.md:55]() — `Separius/awesome-sentence-embedding` catalogs sentence and word embedding methods, papers, and implementations. This is a specialized resource within NLP focused on representation learning rather than end-to-end projects.

---

## NLP Datasets

| Index # | Title | External Identifier | Scale |
|---------|-------|---------------------|-------|
| 60 | 100+ NLP Dataset for your Projects | `index.quantumstat.com` | 100+ |

[README.md:72]() — This entry links to a hosted dataset index at `index.quantumstat.com`, the same platform behind the Super Duper NLP Repo (Entry 59). It is the only dataset-specific entry in the NLP section.

---

## Entry-to-Repository Mapping

The diagram below maps README.md entry identifiers directly to the external repository slugs or domains they resolve to, organized by destination type. This allows cross-referencing between the index position and the linked resource.

**Diagram: README.md NLP Entries to External Repository Identifiers**

```mermaid
flowchart LR
    subgraph readme ["README.md NLP Index Entries"]
        E2["Entry 2\n[README.md:14]"]
        E11["Entry 11\n[README.md:23]"]
        E16["Entry 16\n[README.md:28]"]
        E23["Entry 23\n[README.md:35]"]
        E39["Entry 39\n[README.md:51]"]
        E43["Entry 43\n[README.md:55]"]
        E51["Entry 51\n[README.md:63]"]
        E58["Entry 58\n[README.md:70]"]
        E59["Entry 59\n[README.md:71]"]
        E60["Entry 60\n[README.md:72]"]
        E83["Entry 83\n[README.md:95]"]
        E84["Entry 84\n[README.md:96]"]
        E85["Entry 85\n[README.md:97]"]
        E86["Entry 86\n[README.md:98]"]
        E87["Entry 87\n[README.md:99]"]
        E95["Entry 95\n[README.md:107]"]
        E102["Entry 102\n[README.md:114]"]
        E103["Entry 103\n[README.md:115]"]
    end

    subgraph github ["GitHub Repositories"]
        R1["ashishpatel26/Treasure-of-Transformers"]
        R2["fendouai/Awesome-Chatbot"]
        R3["fighting41love/funNLP"]
        R4["Separius/awesome-sentence-embedding"]
        R5["keon/awesome-nlp"]
        R6["gaoisbest/NLP-Projects"]
        R7["PacktPublishing/Advanced-NLP-Projects-with-TensorFlow-2.0"]
        R8["anujvyas/Natural-Language-Processing-Projects"]
        R9["positivepeng/nlp-beginner-projects"]
        R10["NELSONZHAO/zhihu"]
        R11["kmario23/deep-learning-drizzle"]
    end

    subgraph external ["External Sites / Medium"]
        M1["amankharwal.medium.com"]
        M2["medium.datadriveninvestor.com"]
        M3["medium.com/coders-camp"]
        M4["notebooks.quantumstat.com"]
        M5["index.quantumstat.com"]
        M6["nirantk.com/awesome-project-ideas"]
    end

    E2 --> R1
    E11 --> M1
    E16 --> M1
    E23 --> M2
    E39 --> R3
    E43 --> R4
    E51 --> R2
    E58 --> R5
    E59 --> M4
    E60 --> M5
    E83 --> M6
    E84 --> R6
    E85 --> R7
    E86 --> R8
    E87 --> R9
    E95 --> R10
    E102 --> M3
    E103 --> R11
```

Sources: [README.md:14](), [README.md:23](), [README.md:28](), [README.md:35](), [README.md:51](), [README.md:55](), [README.md:63](), [README.md:70](), [README.md:71](), [README.md:72](), [README.md:95](), [README.md:96](), [README.md:97](), [README.md:98](), [README.md:99](), [README.md:107](), [README.md:114](), [README.md:115]()

---

## Link Destination Distribution (NLP Subset)

Of the 18 NLP-focused entries, links resolve to the following destination types:

| Destination Type | Count | Examples |
|-----------------|-------|---------|
| GitHub repositories | 11 | `ashishpatel26/Treasure-of-Transformers`, `fighting41love/funNLP`, `keon/awesome-nlp` |
| Medium articles | 4 | `amankharwal.medium.com`, `coders-camp` |
| Hosted external sites | 3 | `notebooks.quantumstat.com`, `index.quantumstat.com`, `nirantk.com` |

This distribution mirrors the overall repository pattern described in the Overview (see [1](#1)) where GitHub repositories account for the majority of links.

Sources: [README.md:14](), [README.md:23](), [README.md:28](), [README.md:35](), [README.md:51](), [README.md:55](), [README.md:63](), [README.md:70](), [README.md:71](), [README.md:72](), [README.md:95](), [README.md:96](), [README.md:97](), [README.md:98](), [README.md:99](), [README.md:107](), [README.md:114](), [README.md:115]()

---

# Page: Resource Collections

# Resource Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the meta-resource entries in the project index — entries that are themselves curated collections, toolkits, tutorials, or academic paper trackers, rather than standalone project implementations. These entries occupy a distinct role in the index: they serve as aggregators that each point to dozens or hundreds of further resources.

For documentation of the project-level entries in the index (concrete ML, CV, and NLP implementations), see the sibling pages: Machine Learning and Deep Learning Projects ([2.1](#2.1)), Computer Vision Projects ([2.2](#2.2)), and Natural Language Processing Projects ([2.3](#2.3)). For an overview of the index structure itself, see the Project Index page ([2](#2)).

---

## Overview

Resource collection entries in `README.md` fall into five broad categories:

| Category | Typical Scale | Primary Format |
|---|---|---|
| Awesome Lists | 50 – 1000+ items | Curated GitHub repo lists |
| Papers with Code / SOTA Trackers | 50 – 500+ papers | GitHub repos with paper+code links |
| Pretrained Model Hubs | 360+ models | Library / registry |
| Tutorials and Courses | Varies | GitHub repos, notebooks |
| Kaggle / Competition Collections | Varies | GitHub repos |

These entries span index rows 3, 8, 33–60, 71, 82, 88–94, 97, and 103 in [README.md:11-116]().

---

## Taxonomy Diagram

**Diagram: Resource Collection Categories Mapped to README.md Entry Numbers**

```mermaid
graph TD
    RC["Resource Collections\n(README.md entries)"]

    RC --> AL["Awesome Lists"]
    RC --> PWC["Papers with Code\n/ SOTA Trackers"]
    RC --> PT["Pretrained Model Hubs"]
    RC --> TC["Tutorials and Courses"]
    RC --> KC["Kaggle / Competition\nCollections"]

    AL --> AL1["Entry 34: josephmisiti/awesome-machine-learning"]
    AL --> AL2["Entry 36: jbhuang0604/awesome-computer-vision"]
    AL --> AL3["Entry 38: vinta/awesome-python"]
    AL --> AL4["Entry 44: EthicalML/awesome-production-machine-learning"]
    AL --> AL5["Entry 57: ChristosChristofidis/awesome-deep-learning"]
    AL --> AL6["Entry 58: keon/awesome-nlp"]
    AL --> ALN["... and 14 more awesome-* repos"]

    PWC --> PWC1["Entry 88: zziz/pwc"]
    PWC --> PWC2["Entry 89: RedditSota/state-of-the-art-result-for-machine-learning-problems"]
    PWC --> PWC3["Entry 90: louisfb01/Best_AI_paper_2020"]
    PWC --> PWC4["Entry 91: zhangqianhui/AdversarialNetsPapers"]
    PWC --> PWC5["Entry 92: DWCTOD/CVPR2022-Papers-with-Code-Demo"]
    PWC --> PWC6["Entry 93: klemenjak/nilm-papers-with-code"]

    PT --> PT1["Entry 41: PaddlePaddle/PaddleHub"]

    TC --> TC1["Entry 3: ashishpatel26/Andrew-NG-Notes"]
    TC --> TC2["Entry 33: aymericdamien/TopDeepLearning"]
    TC --> TC3["Entry 45: ujjwalkarn/Machine-Learning-Tutorials"]
    TC --> TC4["Entry 71/103: kmario23/deep-learning-drizzle"]
    TC --> TC5["Entry 97: mrdbourke/tensorflow-deep-learning"]

    KC --> KC1["Entry 74/79: alexattia/Data-Science-Projects"]
    KC --> KC2["Entry 82: analyticsindiamagazine/MachineHack"]
```

Sources: [README.md:11-116]()

---

## Awesome Lists

Awesome Lists are community-maintained GitHub repositories that curate links under a specific topic. The index includes 20 such entries. They are characterized by the `awesome-` prefix in the repository name and typically contain hundreds of categorized links.

**Diagram: Awesome List Entries in README.md by Domain**

```mermaid
graph LR
    subgraph "Machine Learning"
        ML1["Entry 34\njosephmisiti/awesome-machine-learning\n500+ ML Codes"]
        ML2["Entry 44\nEthicalML/awesome-production-machine-learning\n100+ Production ML"]
        ML3["Entry 47\nsrc-d/awesome-machine-learning-on-source-code\n150+ Ideas"]
        ML4["Entry 48\nhibayesian/awesome-automl-papers\n100+ AutoML"]
        ML5["Entry 49\njphall663/awesome-machine-learning-interpretability\n100+ Interpretability"]
        ML6["Entry 50\npliang279/awesome-multimodal-ml\n120+ Multimodal"]
    end

    subgraph "Deep Learning"
        DL1["Entry 57\nChristosChristofidis/awesome-deep-learning\n1000+ DL Collection"]
    end

    subgraph "Computer Vision"
        CV1["Entry 36\njbhuang0604/awesome-computer-vision\n1000+ CV Codes"]
        CV2["Entry 40\nlikedan/Awesome-CoreML-Models\n50+ CoreML (iOS 11)"]
        CV3["Entry 56\nmoadmmh/Awesome-OpenCV\n8+ OpenCV Projects"]
        CV4["Entry 94\nTom-Hardy-3D-Vision-Workshop/awesome-3D-vision\n3D CV Research"]
    end

    subgraph "NLP"
        NLP1["Entry 58\nkeon/awesome-nlp\n200+ NLP"]
        NLP2["Entry 43\nSeparius/awesome-sentence-embedding\n100+ Sentence Embeddings"]
        NLP3["Entry 51\nfendouai/Awesome-Chatbot\nChatbot Projects"]
    end

    subgraph "General Python / AI"
        G1["Entry 38\nvinta/awesome-python\n1000+ Python Projects"]
        G2["Entry 46\nNirantK/awesome-project-ideas\n70+ AI Ideas"]
        G3["Entry 52\ntucan9389/awesome-ml-demos-with-ios\nML Demos iOS"]
        G4["Entry 54\nleipzig/awesome-reproducible-research\n100+ Reproducible Research"]
        G5["Entry 55\nsaadhaxxan/Awesome-Python-Projects\n25+ Python Projects"]
        G6["Entry 42\nbenedekorozemberczki/awesome-graph-classification\n50+ Graph Classification"]
    end
```

Sources: [README.md:46-70](), [README.md:106]()

### Complete Awesome List Reference Table

| Entry # | Repository | Description | README.md Line |
|---|---|---|---|
| 34 | `josephmisiti/awesome-machine-learning` | 500+ ML codes | [README.md:46]() |
| 36 | `jbhuang0604/awesome-computer-vision` | 1000+ CV codes | [README.md:48]() |
| 38 | `vinta/awesome-python` | 1000+ Python project codes | [README.md:50]() |
| 40 | `likedan/Awesome-CoreML-Models` | 50+ CoreML model projects | [README.md:52]() |
| 42 | `benedekrozemberczki/awesome-graph-classification` | 50+ graph classification | [README.md:54]() |
| 43 | `Separius/awesome-sentence-embedding` | 100+ sentence embedding resources | [README.md:55]() |
| 44 | `EthicalML/awesome-production-machine-learning` | 100+ production ML projects | [README.md:56]() |
| 46 | `NirantK/awesome-project-ideas` | 70+ AI project ideas | [README.md:58]() |
| 47 | `src-d/awesome-machine-learning-on-source-code` | 150+ ML-on-source-code ideas | [README.md:59]() |
| 48 | `hibayesian/awesome-automl-papers` | 100+ AutoML papers with code | [README.md:60]() |
| 49 | `jphall663/awesome-machine-learning-interpretability` | 100+ interpretability frameworks | [README.md:61]() |
| 50 | `pliang279/awesome-multimodal-ml` | 120+ multimodal ML projects | [README.md:62]() |
| 51 | `fendouai/Awesome-Chatbot` | Chatbot project collection | [README.md:63]() |
| 52 | `tucan9389/awesome-ml-demos-with-ios` | ML demo projects for iOS | [README.md:64]() |
| 54 | `leipzig/awesome-reproducible-research` | 100+ reproducible research projects | [README.md:66]() |
| 55 | `saadhaxxan/Awesome-Python-Projects` | 25+ Python projects | [README.md:67]() |
| 56 | `moadmmh/Awesome-OpenCV` | 8+ OpenCV projects | [README.md:68]() |
| 57 | `ChristosChristofidis/awesome-deep-learning` | 1000+ deep learning collection | [README.md:69]() |
| 58 | `keon/awesome-nlp` | 200+ NLP learning collection | [README.md:70]() |
| 94 | `Tom-Hardy-3D-Vision-Workshop/awesome-3D-vision` | 3D computer vision research | [README.md:106]() |

Sources: [README.md:46-70](), [README.md:106]()

---

## Papers with Code and SOTA Trackers

These entries link to repositories that map academic papers to their associated code implementations, or that track state-of-the-art benchmark results.

| Entry # | Repository | Scope | README.md Line |
|---|---|---|---|
| 88 | `zziz/pwc` | Papers with Code general collection | [README.md:100]() |
| 89 | `RedditSota/state-of-the-art-result-for-machine-learning-problems` | SOTA results across ML problems | [README.md:101]() |
| 90 | `louisfb01/Best_AI_paper_2020` | Top AI papers of 2020 | [README.md:102]() |
| 91 | `zhangqianhui/AdversarialNetsPapers` | GAN / adversarial net papers | [README.md:103]() |
| 92 | `DWCTOD/CVPR2022-Papers-with-Code-Demo` | CVPR 2022 papers with code | [README.md:104]() |
| 93 | `klemenjak/nilm-papers-with-code` | NILM domain papers with code | [README.md:105]() |

Sources: [README.md:100-105]()

---

## Pretrained Model Hubs

Only one dedicated pretrained model hub appears in the index:

- **Entry 41** — `PaddlePaddle/PaddleHub`: 360+ pretrained model projects covering image, text, audio, and video modalities. [README.md:53]()

`PaddleHub` is the only registry-style entry in the index; all other entries either link to project implementations or curated lists.

Sources: [README.md:53]()

---

## Tutorials and Courses

These entries point to structured learning resources rather than standalone project implementations.

| Entry # | Repository / URL | Description | README.md Line |
|---|---|---|---|
| 3 | `ashishpatel26/Andrew-NG-Notes` | Andrew Ng ML course notes | [README.md:15]() |
| 8 | `thecleverprogrammer.com` | Machine learning course (free) | [README.md:20]() |
| 33 | `aymericdamien/TopDeepLearning` | 500+ top deep learning codes | [README.md:45]() |
| 45 | `ujjwalkarn/Machine-Learning-Tutorials` | 300+ ML resources collection | [README.md:57]() |
| 71 | `kmario23/deep-learning-drizzle` | Deep learning treasure / learning material | [README.md:83]() |
| 97 | `mrdbourke/tensorflow-deep-learning` | Zero to Hero TensorFlow tutorial | [README.md:109]() |
| 103 | `kmario23/deep-learning-drizzle` | Learning material for DL, ML, CV, NLP | [README.md:115]() |

> **Note:** Entries 71 and 103 both link to `kmario23/deep-learning-drizzle` — this is a duplicate reference within the index. See [README.md:83]() and [README.md:115]().

Sources: [README.md:15](), [README.md:20](), [README.md:45](), [README.md:57](), [README.md:83](), [README.md:109](), [README.md:115]()

---

## Kaggle and Competition Project Collections

These entries aggregate data science competition solutions and hackathon submissions.

| Entry # | Repository | Description | README.md Line |
|---|---|---|---|
| 74 | `alexattia/Data-Science-Projects` | Kaggle projects collection | [README.md:86]() |
| 79 | `alexattia/Data-Science-Projects` | Data science projects (Kaggle) | [README.md:91]() |
| 82 | `analyticsindiamagazine/MachineHack/tree/master/Hackathon_Solutions` | Amazing hackathon project collection | [README.md:94]() |

> **Note:** Entries 74 and 79 both link to `alexattia/Data-Science-Projects` — another duplicate reference in the index.

Sources: [README.md:86](), [README.md:91](), [README.md:94]()

---

## Entry-to-Repository Mapping Diagram

The following diagram maps index entry numbers directly to the underlying repository identifiers, providing a quick cross-reference between the `README.md` table's `Sr No` values and the external resources.

**Diagram: README.md Entry Numbers → External Repository Identifiers**

```mermaid
flowchart LR
    subgraph "README.md Table Rows"
        E3["Entry 3"]
        E33["Entry 33"]
        E34["Entry 34"]
        E36["Entry 36"]
        E37["Entry 37"]
        E38["Entry 38"]
        E41["Entry 41"]
        E43["Entry 43"]
        E44["Entry 44"]
        E45["Entry 45"]
        E48["Entry 48"]
        E57["Entry 57"]
        E58["Entry 58"]
        E71["Entry 71/103"]
        E88["Entry 88"]
        E89["Entry 89"]
        E97["Entry 97"]
        E82["Entry 82"]
    end

    subgraph "GitHub Repository Identifiers"
        R1["ashishpatel26/Andrew-NG-Notes"]
        R2["aymericdamien/TopDeepLearning"]
        R3["josephmisiti/awesome-machine-learning"]
        R4["jbhuang0604/awesome-computer-vision"]
        R5["ashishpatel26/Real-time-ML-Project"]
        R6["vinta/awesome-python"]
        R7["PaddlePaddle/PaddleHub"]
        R8["Separius/awesome-sentence-embedding"]
        R9["EthicalML/awesome-production-machine-learning"]
        R10["ujjwalkarn/Machine-Learning-Tutorials"]
        R11["hibayesian/awesome-automl-papers"]
        R12["ChristosChristofidis/awesome-deep-learning"]
        R13["keon/awesome-nlp"]
        R14["kmario23/deep-learning-drizzle"]
        R15["zziz/pwc"]
        R16["RedditSota/state-of-the-art-result-for-machine-learning-problems"]
        R17["mrdbourke/tensorflow-deep-learning"]
        R18["analyticsindiamagazine/MachineHack"]
    end

    E3 --> R1
    E33 --> R2
    E34 --> R3
    E36 --> R4
    E37 --> R5
    E38 --> R6
    E41 --> R7
    E43 --> R8
    E44 --> R9
    E45 --> R10
    E48 --> R11
    E57 --> R12
    E58 --> R13
    E71 --> R14
    E88 --> R15
    E89 --> R16
    E97 --> R17
    E82 --> R18
```

Sources: [README.md:11-116]()

---

## Scale Summary

| Category | Entry Count | Approx. Combined Resources Linked |
|---|---|---|
| Awesome Lists | 20 | ~6,000+ items |
| Papers with Code / SOTA | 6 | ~500+ papers |
| Pretrained Model Hubs | 1 | 360+ models |
| Tutorials and Courses | 7 | Varies |
| Kaggle / Competition Collections | 3 | Varies |

Sources: [README.md:11-116]()

---

# Page: Contributing to the Index

# Contributing to the Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page covers how the `README.md` project index is maintained and how to contribute new entries or report broken links via pull requests. For background on how entries in the index are organized by topic, see the Project Index overview at [2](#2). For information on how merged changes are automatically published to the live site, see [3](#3).

---

## Overview

The `README.md` file is the sole editable artifact that constitutes the project index. It is explicitly described as continuously updated and open for community contributions:

> "This list is continuously updated. — You can take pull requests and contribute. All Links are tested and working fine. Please ping if any link doesn't work"

[README.md:9]()

Contributing means editing `README.md` directly — specifically the markdown table that runs from the header row through the final data row — and submitting that change as a GitHub pull request.

---

## Table Structure

The index is a single flat Markdown table. Every row represents one project entry. The table begins at [README.md:11-12]() with the header and separator, and data rows follow sequentially through [README.md:13-115]().

**Table anatomy:**

| Column | Purpose |
|--------|---------|
| `Sr No` | Sequential integer identifier for the row |
| `Name` | Human-readable title of the project or collection |
| `Link` | A Markdown hyperlink using the 👆 emoji as link text, pointing to an external URL |

**Example row format:**

```
| 1     | 365 Days Computer Vision Learning | [👆](https://github.com/...) |
```

The emoji `👆` is used consistently as the display text for all links throughout the table.

---

## Entry Format Reference

**Diagram: README.md Table Entry Anatomy**

```mermaid
graph TD
    ROW["Table Row in README.md"]
    ROW --> SRNO["Sr No\n(integer, sequential)"]
    ROW --> NAME["Name\n(plain text description)"]
    ROW --> LINK["Link\n(Markdown hyperlink)"]
    LINK --> EMOJI["Display text: emoji 👆"]
    LINK --> URL["href: external URL"]
    URL --> GH["GitHub repository\n(~60% of entries)"]
    URL --> MED["Medium article\n(~22% of entries)"]
    URL --> OTHER["Other site\n(~18% of entries)"]
```

Sources: [README.md:11-115]()

---

The table's last numbered data row at time of writing is entry 103 at [README.md:115](). The footer line `***More Projects list is coming...!!!***` at [README.md:116]() signals that the table is expected to grow.

---

## How to Add a New Entry

The process requires only a text edit to `README.md` and a pull request. No code changes, no build configuration changes, and no changes to workflow files are needed.

**Step-by-step:**

1. **Fork** the repository on GitHub.
2. **Edit** `README.md` in your fork. Locate the last row of the table (currently ending around [README.md:115]()).
3. **Append** a new row following the format below. Increment `Sr No` by 1 from the current last entry.

   ```
   | <Sr No> | <Project Name> | [👆](<URL>) |
   ```

4. **Verify** the link is live and accessible before submitting.
5. **Open a pull request** against the `main` branch of the upstream repository.

> **Important:** The README explicitly states "All Links are tested and working fine." Contributors should verify that any submitted URL resolves correctly before opening a PR.

---

## Link Maintenance

Beyond adding new entries, contributors can help by reporting or fixing broken links. The README requests:

> "Please ping if any link doesn't work"

[README.md:9]()

A broken link fix is a one-line change: locate the row with the dead URL in the `Link` column of the markdown table and replace the `href` value with a working one (or remove the row if the resource is no longer available).

---

## Contribution Workflow

**Diagram: Pull Request Lifecycle from Edit to Live Site**

```mermaid
flowchart TD
    FORK["Fork repository"]
    EDIT["Edit README.md\n(append row to markdown table\nlines 13-115)"]
    PR["Open Pull Request\nagainst main branch"]
    REVIEW["Maintainer reviews\n(link validity, format consistency)"]
    MERGE["Merge to main branch"]
    TRIGGER["Push event triggers\n.github/workflows/jekyll-gh-pages.yml"]
    BUILD["jekyll-build-pages action\ncompiles README.md → _site"]
    DEPLOY["deploy-pages action\npublishes to GitHub Pages"]
    LIVE["Live site reflects\nnew index entry"]

    FORK --> EDIT --> PR --> REVIEW --> MERGE
    MERGE --> TRIGGER --> BUILD --> DEPLOY --> LIVE
```

Sources: [README.md:9](), [.github/workflows/jekyll-gh-pages.yml]()

For the full CI/CD pipeline details, see [3.1](#3.1).

---

## Entry Quality Guidelines

These guidelines are inferred from the existing entry set and the README's stated standards:

| Guideline | Details |
|-----------|---------|
| **Link must be live** | Verify the URL before submitting; the README guarantees all links work |
| **Name should be descriptive** | Match the style of existing entries (e.g., "20 Deep Learning Projects Solved and Explained with Python") |
| **Use the 👆 emoji as link text** | Every existing entry uses this convention; do not deviate |
| **Sr No must be unique and sequential** | Increment from the last existing row number |
| **One URL per row** | Each row links to exactly one external resource |
| **No inline code or special formatting in Name column** | All existing names are plain text |

---

## Relationship Between README.md and the Rendered Site

**Diagram: README.md as the Single Source of Truth**

```mermaid
graph LR
    EDITOR["Contributor\nedits README.md"]
    README["README.md\n(markdown table, lines 11-115)"]
    JEKYLL["jekyll-build-pages\n(_site/ output)"]
    PAGES["GitHub Pages\n(rendered HTML)"]

    EDITOR -->|"pull request → merge"| README
    README -->|"Jekyll build step"| JEKYLL
    JEKYLL -->|"deploy-pages step"| PAGES
```

Sources: [README.md:1-116](), [.github/workflows/jekyll-gh-pages.yml]()

The `README.md` file is not a configuration file or a script — it is the product itself. The Jekyll build step converts its Markdown into HTML; no templating, no front matter, and no separate data files are involved. All contribution effort is therefore concentrated in the single markdown table within `README.md`.

---

# Page: Site Deployment and Infrastructure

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

# Page: Jekyll Build and GitHub Pages Workflow

# Jekyll Build and GitHub Pages Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/jekyll-gh-pages.yml](.github/workflows/jekyll-gh-pages.yml)

</details>



This page is a reference for the GitHub Actions workflow that compiles and publishes this repository as a static website. It covers trigger conditions, job structure, step-by-step execution, artifact handling, permission requirements, and concurrency controls defined in [`.github/workflows/jekyll-gh-pages.yml`](.github/workflows/jekyll-gh-pages.yml:1-52)().

For context on what the published site contains and how `README.md` becomes its primary content, see the Project Index section ([2](#2)). For an overview of the full deployment infrastructure, see Site Deployment and Infrastructure ([3](#3)).

---

## Workflow Overview

The workflow is named `Deploy Jekyll with GitHub Pages dependencies preinstalled` [`.github/workflows/jekyll-gh-pages.yml:2`](.github/workflows/jekyll-gh-pages.yml:2)(). It consists of two sequential jobs:

| Job | Runner | Purpose |
|-----|--------|---------|
| `build` | `ubuntu-latest` | Checks out the repo, configures Pages, compiles Jekyll, uploads artifact |
| `deploy` | `ubuntu-latest` | Pulls the artifact from `build` and publishes it to GitHub Pages |

The `deploy` job declares `needs: build` [`.github/workflows/jekyll-gh-pages.yml:47`](.github/workflows/jekyll-gh-pages.yml:47)(), meaning it only runs after `build` completes successfully.

---

## Triggers

**Workflow file:** [`.github/workflows/jekyll-gh-pages.yml:4-10`](.github/workflows/jekyll-gh-pages.yml:4-10)()

The workflow fires on two events:

| Trigger | Condition | Use case |
|---------|-----------|----------|
| `push` | Targeting the `main` branch | Automatic deployment on merge/commit |
| `workflow_dispatch` | Manual invocation via the Actions UI | On-demand republish without a code change |

This means every merged pull request to `main` (for example, a contributor adding a new project entry to `README.md`) automatically triggers a full rebuild and redeployment of the site.

---

## Permissions

**Workflow file:** [`.github/workflows/jekyll-gh-pages.yml:12-16`](.github/workflows/jekyll-gh-pages.yml:12-16)()

The workflow sets explicit `GITHUB_TOKEN` permissions at the workflow level:

| Permission | Value | Reason |
|------------|-------|--------|
| `contents` | `read` | Allows `actions/checkout` to fetch repository content |
| `pages` | `write` | Allows `actions/deploy-pages` to publish to GitHub Pages |
| `id-token` | `write` | Required for OIDC-based authentication used by the Pages deployment action |

These permissions follow the principle of least privilege: the workflow can read the repository and write only to Pages, nothing else.

---

## Concurrency Control

**Workflow file:** [`.github/workflows/jekyll-gh-pages.yml:18-22`](.github/workflows/jekyll-gh-pages.yml:18-22)()

```
concurrency:
  group: "pages"
  cancel-in-progress: false
```

All runs of this workflow share the concurrency group `"pages"`. With `cancel-in-progress: false`, any run that is already in progress will be allowed to finish. Newly queued runs that accumulate while a run is active will be collapsed — only the most recently queued run proceeds once the in-progress run finishes.

This prevents partial or conflicting deployments while still ensuring the latest committed state eventually reaches the live site.

---

## The `build` Job

**Workflow file:** [`.github/workflows/jekyll-gh-pages.yml:26-39`](.github/workflows/jekyll-gh-pages.yml:26-39)()

**Job: `build` — step sequence**

```mermaid
flowchart TD
    S1["actions/checkout@v4\n(Checkout)"]
    S2["actions/configure-pages@v5\n(Setup Pages)"]
    S3["actions/jekyll-build-pages@v1\n(Build with Jekyll)\nsource: ./\ndestination: ./_site"]
    S4["actions/upload-pages-artifact@v3\n(Upload artifact)"]

    S1 --> S2 --> S3 --> S4
```

Sources: [`.github/workflows/jekyll-gh-pages.yml:28-39`](.github/workflows/jekyll-gh-pages.yml:28-39)()

### Step Details

| Step name | Action | Key parameters | Effect |
|-----------|--------|----------------|--------|
| `Checkout` | `actions/checkout@v4` | — | Fetches the full repository contents into the runner workspace |
| `Setup Pages` | `actions/configure-pages@v5` | — | Configures the GitHub Pages environment variables and base URL settings |
| `Build with Jekyll` | `actions/jekyll-build-pages@v1` | `source: ./`, `destination: ./_site` | Runs Jekyll against the repo root; compiled output is written to `./_site` |
| `Upload artifact` | `actions/upload-pages-artifact@v3` | — | Packages `./_site` as a Pages artifact for handoff to the `deploy` job |

The `source: ./` parameter [`.github/workflows/jekyll-gh-pages.yml:36`](.github/workflows/jekyll-gh-pages.yml:36)() means Jekyll treats the repository root as the site source. `README.md` at the root is picked up by Jekyll and rendered as the site's main page.

---

## The `deploy` Job

**Workflow file:** [`.github/workflows/jekyll-gh-pages.yml:41-51`](.github/workflows/jekyll-gh-pages.yml:41-51)()

The `deploy` job runs after `build` and consists of a single step:

| Step name | Action | Step ID | Output |
|-----------|--------|---------|--------|
| `Deploy to GitHub Pages` | `actions/deploy-pages@v4` | `deployment` | `steps.deployment.outputs.page_url` |

The `environment` block [`.github/workflows/jekyll-gh-pages.yml:43-45`](.github/workflows/jekyll-gh-pages.yml:43-45)() declares the deployment target as `github-pages` and sets the environment URL to `${{ steps.deployment.outputs.page_url }}`, which GitHub uses to display the live site URL in the Actions run summary.

---

## End-to-End Flow Diagram

This diagram maps the workflow's code entities to the full deployment pipeline.

**Diagram: `jekyll-gh-pages.yml` end-to-end execution**

```mermaid
flowchart LR
    subgraph triggers ["on:"]
        T1["push\nbranches: main"]
        T2["workflow_dispatch"]
    end

    subgraph build_job ["jobs.build\nruns-on: ubuntu-latest"]
        B1["actions/checkout@v4"]
        B2["actions/configure-pages@v5"]
        B3["actions/jekyll-build-pages@v1\nsource: ./\ndestination: ./_site"]
        B4["actions/upload-pages-artifact@v3"]
        B1 --> B2 --> B3 --> B4
    end

    subgraph deploy_job ["jobs.deploy\nneeds: build\nenvironment: github-pages"]
        D1["actions/deploy-pages@v4\nid: deployment"]
        D2["outputs.page_url"]
        D1 --> D2
    end

    T1 --> build_job
    T2 --> build_job
    B4 -->|"artifact handoff"| D1
    D2 -->|"live URL"| SITE["GitHub Pages Site"]
```

Sources: [`.github/workflows/jekyll-gh-pages.yml:1-52`](.github/workflows/jekyll-gh-pages.yml:1-52)()

---

## Permission and Job Dependency Model

**Diagram: GITHUB_TOKEN scopes and job dependencies**

```mermaid
flowchart TD
    subgraph permissions ["workflow-level permissions"]
        P1["contents: read"]
        P2["pages: write"]
        P3["id-token: write"]
    end

    subgraph build_job ["jobs.build"]
        B1["actions/checkout@v4"]
        B4["actions/upload-pages-artifact@v3"]
    end

    subgraph deploy_job ["jobs.deploy\nneeds: build"]
        D1["actions/deploy-pages@v4"]
    end

    P1 -->|"used by"| B1
    P2 -->|"used by"| D1
    P3 -->|"OIDC auth for"| D1
    B4 -->|"artifact"| D1
```

Sources: [`.github/workflows/jekyll-gh-pages.yml:12-16`](.github/workflows/jekyll-gh-pages.yml:12-16)(), [`.github/workflows/jekyll-gh-pages.yml:41-51`](.github/workflows/jekyll-gh-pages.yml:41-51)()

---

## Summary Reference

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/jekyll-gh-pages.yml` |
| Workflow name | `Deploy Jekyll with GitHub Pages dependencies preinstalled` |
| Trigger branches | `main` |
| Manual trigger | `workflow_dispatch` |
| Concurrency group | `pages` |
| Cancel in-progress | `false` |
| Jekyll source | `./` (repository root) |
| Jekyll destination | `./_site` |
| Deployment environment | `github-pages` |
| Required token permissions | `contents: read`, `pages: write`, `id-token: write` |

Sources: [`.github/workflows/jekyll-gh-pages.yml:1-52`](.github/workflows/jekyll-gh-pages.yml:1-52)()

---

# Page: Repository Assets

# Repository Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/Colorful Futuristic Technology Poster.gif](images/Colorful Futuristic Technology Poster.gif)
- [images/github.png](images/github.png)

</details>



This page documents the static files stored in the `images/` directory of the repository: what each file is, how it is referenced, and its technical characteristics. This page covers only the binary and media assets. For documentation on how the site is built and deployed, see the [Site Deployment and Infrastructure](#3) page. For the content of the README.md that references these assets, see the [Project Index](#2) page.

---

## Purpose and Scope

The `images/` directory contains the visual assets that support the repository's presentation layer. These files are referenced by `README.md` (and by extension the GitHub Pages site rendered from it) to provide branding and decorative context. The repository contains no application code, so the `images/` directory is the only non-Markdown, non-YAML artifact in the codebase.

---

## Asset Inventory

| Filename | Format | Dimensions | Color Mode | Tool Origin | Referenced In |
|---|---|---|---|---|---|
| `Colorful Futuristic Technology Poster.gif` | GIF (animated) | Unknown | — | — | `README.md` line 5 |
| `github.png` | PNG (indexed) | 32 × 32 px | Indexed + transparency | Inkscape | Not directly in `README.md` |

Sources: [README.md:5](), [images/github.png:1-5]()

---

## Asset Details

### `Colorful Futuristic Technology Poster.gif`

This is the hero banner displayed at the top of the README and the rendered GitHub Pages site. It is embedded in `README.md` using a raw GitHub URL:

```
![](https://raw.githubusercontent.com/ashishpatel26/500-AI-Machine-learning-Deep-learning-Computer-vision-NLP-Projects-with-code/main/images/Colorful%20Futuristic%20Technology%20Poster.gif)
```

[README.md:5]()

The image tag has no alt text. The URL uses `%20` percent-encoding for the spaces in the filename, which is standard for raw GitHub content URLs. Because the reference is an absolute URL rather than a relative path, the image resolves correctly both on github.com and on the GitHub Pages site.

**Role:** Decorative header. Provides immediate visual identity to the page before the project index table begins.

---

### `github.png`

This is a 32 × 32 pixel indexed-color PNG with a transparency channel (`tRNS` chunk present). The `tEXt` software metadata chunk identifies the creation tool as `www.inkscape.org`, indicating it was produced with [Inkscape](https://inkscape.org), a vector graphics editor.

[images/github.png:3-5]()

The file depicts the GitHub logo mark (the Octocat silhouette is typical for such assets, though the binary cannot be rendered here). It is **not directly referenced** by a Markdown image tag in `README.md`. Possible uses include:

- A Jekyll theme asset, consumed during the `jekyll-build-pages` step described in the [Jekyll Build and GitHub Pages Workflow](#3.1) page.
- A favicon or site icon candidate for the GitHub Pages site.
- A legacy or preparatory asset not yet wired into the README or theme configuration.

---

## Reference Architecture

The diagram below maps each file in `images/` to its reference point in the codebase and the resulting rendered output.

**Diagram: Asset reference chain from `images/` to rendered output**

```mermaid
flowchart TD
    subgraph "images/ directory"
        GIF["images/Colorful Futuristic Technology Poster.gif"]
        PNG["images/github.png"]
    end

    subgraph "README.md"
        IMGLINE["Line 5: raw GitHub URL img tag"]
    end

    subgraph "Jekyll build"
        JEKYLL["jekyll-build-pages@v1\ncompiles ./ to ./_site"]
    end

    subgraph "Rendered output"
        GHPAGES["GitHub Pages Site"]
        GHREADME["github.com README view"]
    end

    GIF -->|"absolute raw URL"| IMGLINE
    IMGLINE -->|"copied as-is into HTML"| GHREADME
    IMGLINE -->|"included in compiled _site"| JEKYLL
    JEKYLL --> GHPAGES
    PNG -->|"copied into _site by Jekyll"| JEKYLL
```

Sources: [README.md:5](), [images/github.png:1-5]()

---

## Technical Characteristics of `github.png`

The PNG binary header reveals the following metadata, readable from the raw file chunks:

| PNG Chunk | Value |
|---|---|
| `IHDR` width | `0x00000020` → **32 px** |
| `IHDR` height | `0x00000020` → **32 px** |
| `sBIT` | Present (significant bits metadata) |
| `pHYs` | Present (physical pixel size metadata) |
| `tEXt Software` | `www.inkscape.org` |
| `PLTE` | Present (indexed color palette) |
| `tRNS` | Present (transparency) |
| `IDAT` | Compressed pixel data |

[images/github.png:3-5]()

The presence of `PLTE` confirms indexed color mode (PNG color type 3), consistent with a simple, flat logo icon. The `tRNS` chunk provides alpha transparency without a full alpha channel, keeping file size small.

---

## Relationship to README.md Rendering

The diagram below shows exactly which lines of `README.md` interact with which files in `images/`, and what is produced.

**Diagram: README.md lines to asset file mapping**

```mermaid
flowchart LR
    subgraph "README.md content"
        L5["README.md:5\n![](raw.../.gif)"]
        L7["README.md:7\nLinkedIn badge\n(external shields.io URL)"]
    end

    subgraph "images/"
        GIF["images/\nColorful Futuristic Technology Poster.gif"]
        PNG["images/github.png"]
    end

    subgraph "External CDNs"
        SHIELDS["img.shields.io\n(LinkedIn badge)"]
        RAW["raw.githubusercontent.com\n(GIF delivery)"]
    end

    L5 -->|"fetches via absolute URL"| RAW
    RAW -->|"serves"| GIF
    L7 -->|"fetches badge from"| SHIELDS
    PNG -.->|"no direct README reference\n(Jekyll or unused)"| PNG
```

Sources: [README.md:5-7](), [images/github.png:1-5]()

---

## Notes on Filename Encoding

The GIF filename contains spaces: `Colorful Futuristic Technology Poster.gif`. The README encodes this as `Colorful%20Futuristic%20Technology%20Poster.gif` in the raw URL [README.md:5](). When Jekyll copies the `images/` directory into `_site` during the build, filenames with spaces are preserved as-is on the filesystem. Consumers of the generated site must percent-encode the spaces in any URL that references this file, as the README already does.