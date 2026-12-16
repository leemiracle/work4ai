<!-- source: DeepWiki mcp.deepwiki.com · repo AMAI-GmbH/AI-Expert-Roadmap · page 2 Repository Architecture · fetched 2026-11-19 -->

# Repository Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/config.js](.vuepress/config.js)
- [package.json](package.json)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the AI Expert Roadmap repository architecture, explaining its structure, key components, and how they interact to generate the interactive roadmap website. It covers the high-level organization of files, the VuePress configuration that powers the site, and the build and deployment pipeline.

For detailed information about the VuePress configuration, see [VuePress Configuration](#2.1). For information about the build and deployment process, see [Build and Deployment Pipeline](#2.2).

## Repository Overview

The AI Expert Roadmap is a document-as-code project that combines visual SVG roadmaps with supporting content to create an educational resource for AI professionals. The repository follows a modern web development approach using VuePress as the static site generator.

```mermaid
graph TD
    subgraph "Repository Structure"
        rootDir["Root Directory"] --> readme["readme.md"]
        rootDir --> images["images/"]
        rootDir --> vuepress[".vuepress/"]
        rootDir --> packageJson["package.json"]
        rootDir --> githubDir[".github/"]
        
        images --> roadmapSVGs["SVG Roadmaps\n(intro.svg, fundamentals.svg, etc.)"]
        images --> logoSVGs["Logo SVGs"]
        
        vuepress --> configJs["config.js"]
        vuepress --> components["Vue Components"]
        
        githubDir --> workflows["CI/CD Workflows"]
    end
```

Sources: [readme.md:1-106](), [.vuepress/config.js:1-165](), [package.json:1-22]()

## Core Components

The repository consists of several key components that work together to create the AI Expert Roadmap:

### 1. Main README

The `readme.md` file serves as the main entry point for the repository. It introduces the project, explains its purpose, and contains the SVG roadmaps for different AI career paths. The README provides both a static view of the roadmaps and links to the interactive version.

### 2. Roadmap Content

The repository includes SVG roadmaps for different AI specializations:
- Introduction to AI careers
- Fundamentals
- Data Science
- Machine Learning
- Deep Learning
- Data Engineer
- Big Data Engineer

These SVGs are stored in the `images` directory and are embedded directly into the website during the build process.

```mermaid
graph TD
    subgraph "AI Knowledge Domains"
        intro["Introduction"] --> fundamentals["Fundamentals"]
        
        fundamentals --> dataSci["Data Science"]
        fundamentals --> dataEng["Data Engineer"]
        
        dataSci --> ml["Machine Learning"]
        ml --> dl["Deep Learning"]
        
        dataEng --> bigData["Big Data Engineer"]
    end
```

Sources: [readme.md:33-87]()

### 3. VuePress Configuration

The project uses VuePress to transform the markdown content and SVG roadmaps into an interactive website. The VuePress configuration is defined in `.vuepress/config.js` and includes:

- Site metadata (title, description)
- Theme configuration
- Plugins (PDF export)
- Navigation and sidebar setup
- Custom markdown extensions for embedding SVGs and handling components

One of the key features is the SVG embedding functionality that makes the roadmap images clickable in the interactive version.

Sources: [.vuepress/config.js:1-165]()

## Build and Deployment System

The repository includes scripts for local development, building, and exporting PDF versions of the roadmap:

```mermaid
flowchart TD
    subgraph "Build and Deployment"
        start["Development"] --> npmStart["npm start\n(Local Development)"]
        start --> npmBuild["npm build\n(Build Website)"]
        start --> npmExport["npm export\n(Export PDF)"]
        
        npmBuild --> siteFiles["Static Site Files"]
        npmExport --> pdfFile["AI_Expert_Roadmap_2021.pdf"]
        
        siteFiles --> deploy["Deployment to Azure"]
        pdfFile --> deploy
        
        deploy --> cdnCache["CDN Cache"]
        cdnCache --> liveWebsite["Live Website\n(i.am.ai/roadmap)"]
    end
```

Sources: [package.json:4-9](), [.vuepress/config.js:6-7]()

The project includes three main scripts:
- `npm start`: Starts a local development server
- `npm build`: Builds the static website
- `npm export`: Exports the roadmap as a PDF file

The build output is configured to be placed in the `public/roadmap` directory, and the base URL is set to `/roadmap/`.

## System Integration

The following diagram illustrates how the different components of the repository work together to generate the final website:

```mermaid
flowchart LR
    subgraph "Content Sources"
        readme["readme.md"] --> mdContent["Markdown Content"]
        images["images/*.svg"] --> svgRoadmaps["SVG Roadmaps"]
    end
    
    subgraph "VuePress Pipeline"
        mdContent --> vuepressEngine["VuePress Engine"]
        svgRoadmaps --> vuepressEngine
        
        configJs["config.js"] --> vuepressEngine
        components["Vue Components"] --> vuepressEngine
        
        vuepressEngine --> html["HTML/CSS/JS"]
        vuepressEngine --> pdfOutput["PDF Output"]
    end
    
    subgraph "Deployment"
        html --> azureBlob["Azure Blob Storage"]
        pdfOutput --> azureBlob
        
        azureBlob --> cdn["Azure CDN"]
        cdn --> userBrowser["User's Browser"]
    end
```

Sources: [.vuepress/config.js:1-165](), [package.json:4-9]()

## File Structure

The repository follows a straightforward structure:

| Directory/File | Purpose |
|----------------|---------|
| `readme.md` | Main entry point and content |
| `images/` | Contains SVG roadmaps and logos |
| `.vuepress/` | VuePress configuration and components |
| `.vuepress/config.js` | Main configuration file for VuePress |
| `package.json` | Project metadata and scripts |
| `.github/` | GitHub Actions workflows for CI/CD |

Sources: [readme.md:1-106](), [.vuepress/config.js:1-165](), [package.json:1-22]()

## VuePress Configuration Details

The VuePress configuration in `.vuepress/config.js` is central to the project's functionality:

```mermaid
graph TD
    subgraph "VuePress Config Components"
        configJs["config.js"] --> siteConfig["Site Configuration\n(title, description, base path)"]
        configJs --> themeConfig["Theme Configuration\n(repo, sidebar, nav)"]
        configJs --> plugins["Plugins\n(PDF export)"]
        configJs --> markdownExt["Markdown Extensions\n(containers, SVG embedding)"]
        configJs --> head["HTML Head\n(meta tags, analytics)"]
    end
```

Sources: [.vuepress/config.js:3-164]()

Key aspects of the VuePress configuration:

1. **Site Metadata**: Sets title, description, and output paths.
2. **Theme Configuration**: Configures the repository link, sidebar, and navigation.
3. **Custom Components**: Adds support for custom containers like `example` and `youtube`.
4. **SVG Embedding**: Custom logic to embed SVG roadmaps directly into the page and make them interactive.
5. **Analytics**: Configuration for site analytics tracking.
6. **PDF Export**: Plugin configuration for exporting the roadmap as a PDF.

The configuration also includes conditional processing based on whether the build is for normal website generation or PDF export.

## Conclusion

The AI Expert Roadmap repository uses a streamlined architecture centered around VuePress to transform markdown content and SVG roadmaps into an interactive educational website. The architecture follows modern web development practices with clear separation of content, configuration, and build processes, allowing for easy maintenance and extension of the roadmaps.

---

