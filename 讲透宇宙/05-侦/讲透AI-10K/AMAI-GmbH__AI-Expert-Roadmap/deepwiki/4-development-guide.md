<!-- source: DeepWiki mcp.deepwiki.com · repo AMAI-GmbH/AI-Expert-Roadmap · page 4 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This guide is designed for developers who want to understand, run, or contribute to the AI Expert Roadmap project. It provides an overview of the project architecture, explains the development environment setup, and outlines the workflow for making changes to the repository.

For detailed instructions on setting up your local development environment, see [Local Development Setup](#4.1). For specific guidelines on how to contribute to the project, refer to [Contributing Guidelines](#4.2).

## Project Overview

The AI Expert Roadmap is a VuePress-powered website that provides interactive roadmaps for different AI career paths. The project consists of SVG roadmaps, supporting markdown content, and a VuePress configuration that generates an interactive website.

```mermaid
graph TD
    subgraph "Development Components"
        markdown["Markdown Files"] --> vuepress["VuePress Engine"]
        svg["SVG Roadmaps"] --> vuepress
        config["VuePress Config"] --> vuepress
        
        vuepress --> website["Interactive Website"]
        vuepress --> pdf["PDF Export"]
    end
    
    subgraph "Developer Workflow"
        local["Local Development"] --> build["Build"]
        build --> test["Test"]
        test --> pr["Pull Request"]
    end
    
    website --> test
```

The project uses VuePress to transform markdown content and SVG roadmaps into an interactive website with detailed information about AI career paths.

Sources: [readme.md:17-25](), [package.json:5-9]()

## Development Environment Requirements

Before setting up the project, ensure you have the following prerequisites installed:

| Requirement | Purpose |
|-------------|---------|
| Node.js     | Required for npm and running VuePress |
| Git         | Version control and contribution workflow |
| Text Editor | For editing markdown and configuration files |

## Project Structure

The repository is organized as follows:

```mermaid
graph TD
    root["Repository Root"] --> readme["readme.md: Project Overview"]
    root --> images["images/: SVG Roadmaps"]
    root --> vuepress[".vuepress/: VuePress Configuration"]
    root --> contributing["contributing.md: Contribution Guidelines"]
    root --> package["package.json: Build Scripts"]
    root --> github[".github/: CI/CD Workflows"]
    
    images --> intro["intro.svg"]
    images --> fundamentals["fundamentals.svg"]
    images --> datascience["datascience.svg"]
    images --> ml["machine_learning.svg"]
    images --> dl["deep_learning.svg"]
    images --> dataeng["data_engineer.svg"]
    images --> bigdata["big_data_engineer.svg"]
    
    vuepress --> config["config.js"]
    vuepress --> components["components/"]
    vuepress --> public["public/"]
```

The root of the repository contains the main README file along with the roadmap SVG files in the images directory. The VuePress configuration is in the `.vuepress` directory, and build scripts are defined in `package.json`.

Sources: [readme.md:31-87](), [package.json:1-21]()

## Setting Up the Development Environment

To set up the project for local development:

1. Clone the repository:
   ```bash
   git clone https://github.com/AMAI-GmbH/AI-Expert-Roadmap.git
   cd AI-Expert-Roadmap
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

This will start a local development server, typically at http://localhost:8080, where you can preview your changes in real-time.

Sources: [package.json:5-9]()

## Development Workflow

The typical development workflow consists of the following steps:

```mermaid
flowchart LR
    clone["Clone Repository"] --> install["Install Dependencies"]
    install --> develop["Make Changes"]
    develop --> start["Run Local Server"]
    start --> test["Test Changes"]
    test --> build["Build Project"]
    build --> pr["Create Pull Request"]
```

### Key Development Commands

The project provides several npm scripts to facilitate development:

| Command | Purpose | Script |
|---------|---------|--------|
| `npm start` | Start the development server | `vuepress dev . --no-cache` |
| `npm run build` | Build the website for production | `vuepress build . --no-cache` |
| `npm run export` | Generate PDF version of the roadmap | `EXPORT_PDF=True && vuepress export && mv site.pdf ./public/roadmap/AI_Expert_Roadmap_2021.pdf` |

Sources: [package.json:5-9]()

## Content Structure and Editing

The AI Expert Roadmap consists of multiple interconnected roadmaps, each represented by an SVG file. These roadmaps are embedded in the website and enhanced with interactive features through VuePress.

```mermaid
graph TD
    subgraph "Content Organization"
        intro["Introduction"]
        fundamentals["Fundamentals"]
        dataSci["Data Science"]
        ml["Machine Learning"]
        dl["Deep Learning"]
        dataEng["Data Engineer"]
        bigData["Big Data Engineer"]
        
        intro --> fundamentals
        fundamentals --> dataSci
        fundamentals --> dataEng
        dataSci --> ml
        ml --> dl
        dataEng --> bigData
    end
    
    subgraph "File Representation"
        introSvg["intro.svg"]
        fundSvg["fundamentals.svg"]
        dsSvg["datascience.svg"]
        mlSvg["machine_learning.svg"]
        dlSvg["deep_learning.svg"]
        deSvg["data_engineer.svg"]
        bdSvg["big_data_engineer.svg"]
    end
    
    intro -.-> introSvg
    fundamentals -.-> fundSvg
    dataSci -.-> dsSvg
    ml -.-> mlSvg
    dl -.-> dlSvg
    dataEng -.-> deSvg
    bigData -.-> bdSvg
```

To edit roadmap content:

1. Modify the SVG files in the `images/` directory
2. Update any related markdown content
3. Run the development server to preview changes
4. Build the project to ensure everything compiles correctly

Sources: [readme.md:31-87]()

## Build and Deployment

The project uses GitHub Actions for CI/CD. When changes are pushed to the main branch, the following process is triggered:

```mermaid
flowchart TD
    commit["Git Commit"] --> actions["GitHub Actions"]
    actions --> build["Build VuePress Site"]
    build --> export["Export PDF"]
    build --> upload["Upload to Azure Blob Storage"]
    export --> upload
    upload --> purge["Purge Azure CDN Cache"]
    purge --> live["Live Website"]
```

Local builds can be performed using the `npm run build` command, which generates the static website in the `.vuepress/dist` directory.

Sources: [package.json:5-9]()

## VuePress Configuration and Customization

The project uses VuePress to convert markdown files and SVG roadmaps into an interactive website. VuePress configuration is stored in the `.vuepress/config.js` file.

```mermaid
graph TD
    subgraph "VuePress System"
        config["config.js: Site Configuration"]
        components["Vue Components"]
        plugins["Plugins"]
        theme["Theme Configuration"]
        
        config --> vuepress["VuePress Engine"]
        components --> vuepress
        plugins --> vuepress
        theme --> vuepress
        
        vuepress --> site["Generated Site"]
    end
    
    subgraph "Key Plugins"
        pdf["PDF Export Plugin"]
    end
    
    pdf --> plugins
```

The project uses the `@snowdog/vuepress-plugin-pdf-export` plugin to generate PDF versions of the roadmaps.

Sources: [package.json:11-14]()

## Next Steps

Now that you understand the basic structure and development workflow of the AI Expert Roadmap project, you can:

1. Set up your local development environment by following the [Local Development Setup](#4.1) guide
2. Learn how to contribute by reading the [Contributing Guidelines](#4.2)
3. Explore the repository to understand the specific components you're interested in

We welcome contributions from the community to improve the roadmaps and make them more valuable to AI practitioners.

---

