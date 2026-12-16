# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/intro.svg](images/intro.svg)
- [images/intro.xml](images/intro.xml)
- [readme.md](readme.md)

</details>



The AI Expert Roadmap is a comprehensive guide designed to help individuals navigate the path to becoming an artificial intelligence expert. This document provides a technical overview of the project structure, components, and how they interact to create a visual learning roadmap for various AI career paths.

## Purpose and Scope

The AI Expert Roadmap serves as an educational resource that maps out the knowledge domains, skills, and technologies required for different AI specializations. This wiki provides technical documentation for the project's architecture and implementation. For specific details about the individual career paths and their content, see [AI Career Roadmaps](#3).

## Repository Structure

The codebase is organized into a straightforward structure where the primary content is delivered through SVG roadmaps that are generated from source files and embedded in documentation.

```mermaid
graph TD
    subgraph "Repository_Structure"
        readme["README.md - Main Entry Point"]
        images["images/ - SVG Roadmaps"]
        contributing["contributing.md - Contribution Guide"]
    end
    
    subgraph "Roadmap_Files"
        intro["intro.svg/xml - Career Overview"]
        fundamentals["fundamentals.svg/xml - Core Concepts"]
        datascience["datascience.svg/xml - Data Science Path"]
        ml["machine_learning.svg/xml - ML Path"]
        dl["deep_learning.svg/xml - DL Path"]
        dataeng["data_engineer.svg/xml - Data Engineering"]
        bigdata["big_data_engineer.svg/xml - Big Data"]
    end
    
    readme --> images
    images --> intro
    images --> fundamentals
    images --> datascience
    images --> ml
    images --> dl
    images --> dataeng
    images --> bigdata
```

Sources: [readme.md](), [images/intro.svg](), [images/intro.xml]()

The primary files include:
- `readme.md`: The main documentation file that embeds all roadmaps and provides an introduction
- `images/`: Directory containing SVG roadmaps and their XML source files
- `contributing.md`: Documentation for contributors

## Content Architecture

The AI Expert Roadmap organizes content in a hierarchical structure, with each roadmap building upon foundational concepts and leading to specialized domains.

```mermaid
graph TD
    subgraph "Roadmap_Structure"
        intro["intro.svg - Career Entry Points"]
        fundamentals["fundamentals.svg - Required Knowledge"]
        career_paths["Specialized Career Paths"]
    end
    
    subgraph "Data_Science_Branch"
        datascience["datascience.svg - Data Scientist Path"]
        ml["machine_learning.svg - ML Specialization"]
        dl["deep_learning.svg - DL Specialization"]
    end
    
    subgraph "Engineering_Branch"
        dataeng["data_engineer.svg - Data Engineering Path"]
        bigdata["big_data_engineer.svg - Big Data Specialization"]
    end
    
    intro --> fundamentals
    fundamentals --> career_paths
    career_paths --> datascience
    career_paths --> dataeng
    datascience --> ml
    ml --> dl
    dataeng --> bigdata
```

Sources: [readme.md:16-28](), [images/intro.svg]()

The content structure follows a logical progression:
1. Introduction to AI career paths (`intro.svg`)
2. Fundamental concepts required for any path (`fundamentals.svg`)
3. Specialized paths that branch into:
   - Data Science (`datascience.svg`) → Machine Learning (`machine_learning.svg`) → Deep Learning (`deep_learning.svg`)
   - Data Engineering (`data_engineer.svg`) → Big Data Engineering (`big_data_engineer.svg`)

## Career Path Relationships

The relationships between different AI career paths are explicitly defined in the `intro.svg` file, which serves as an entry point to the roadmap.

```mermaid
graph TD
    fundamentals["Fundamentals Node"]
    ds["Data Scientist Node"]
    ml["Machine Learning Node"]
    dl["Deep Learning Node"]
    de["Data Engineer Node"]
    bde["Big Data Engineer Node"]
    
    fundamentals --> ds
    fundamentals --> de
    ds --> ml
    ml --> dl
    de --> bde
```

Sources: [images/intro.svg:33-71]()

This diagram illustrates how the career paths connect:
- The `Fundamentals` node is a prerequisite for all specializations
- From fundamentals, users can choose between `Data Scientist` or `Data Engineer` paths
- The `Data Scientist` path leads to `Machine Learning`, which can further lead to `Deep Learning`
- The `Data Engineer` path leads to `Big Data Engineer`

## SVG Generation Process

The roadmaps are maintained as XML files and converted to SVG format for visual presentation.

```mermaid
sequenceDiagram
    participant XML as "XML Source Files"
    participant Generator as "SVG Generator"
    participant SVG as "SVG Roadmaps"
    participant README as "README.md"
    participant Website as "i.am.ai Website"
    
    XML->>Generator: Define roadmap structure
    Generator->>SVG: Generate visual representation
    SVG->>README: Embed in documentation
    README->>Website: Publish interactive version
```

Sources: [images/intro.xml](), [images/intro.svg](), [readme.md:35-38]()

The process involves:
1. Creating and maintaining XML source files (e.g., `intro.xml`)
2. Converting these files to SVG format (e.g., `intro.svg`)
3. Embedding the SVGs in the `README.md` file
4. Publishing the content to the interactive website at i.am.ai/roadmap

## Interactive Features

The project provides an interactive version of the roadmaps on the i.am.ai website, which enhances the static SVGs with additional functionality.

| Feature | Description | Implementation |
|---------|-------------|----------------|
| Clickable Nodes | Each node in the roadmap is clickable | SVG hyperlinks |
| Additional Resources | Links to learning materials | External URLs |
| Path Navigation | Easy movement between roadmaps | Cross-roadmap references |
| PDF Export | Downloadable versions of roadmaps | Server-side generation |

Sources: [readme.md:21-23]()

As noted in the readme:
> 👉 An **interactive version with links to follow** about each bullet of the list can be found at [i.am.ai/roadmap](https://i.am.ai/roadmap)

## Repository Maintenance

The project is actively maintained and welcomes community contributions.

```mermaid
graph TD
    subgraph "Contribution_Process"
        issues["GitHub Issues"]
        pr["Pull Requests"]
        review["Code Review"]
        merge["Merge to Main"]
    end
    
    subgraph "Contribution_Types"
        roadmap_updates["Roadmap Content Updates"]
        corrections["Error Corrections"]
        resources["New Learning Resources"]
        features["Feature Enhancements"]
    end
    
    roadmap_updates --> pr
    corrections --> pr
    resources --> pr
    features --> issues
    
    issues --> pr
    pr --> review
    review --> merge
```

Sources: [readme.md:89-100](), [contributing.md]()

Contributors can:
- Open pull requests with improvements to roadmaps
- Discuss ideas in GitHub issues
- Provide feedback on existing content
- Suggest new resources or technologies to include

## Wiki Navigation

This wiki provides comprehensive documentation for the AI Expert Roadmap project:

| Section | Purpose | ID |
|---------|---------|------|
| Overview | High-level introduction (current page) | 1 |
| Repository Architecture | Detailed codebase structure | 2 |
| VuePress Configuration | Website generation details | 2.1 |
| Build and Deployment Pipeline | CI/CD process explanation | 2.2 |
| AI Career Roadmaps | Career path content details | 3 |
| Development Guide | Local setup instructions | 4 |

Each section provides detailed information about specific aspects of the project, helping users understand the system and contributors navigate the codebase effectively.

## Project Goals and Philosophy

The AI Expert Roadmap aims to guide learners through the complex landscape of artificial intelligence, with an emphasis on practical skills and knowledge. As stated in the repository:

> The purpose of these roadmaps is to give you an idea about the landscape and to guide you if you are confused about what to learn next and not to encourage you to pick what is hip and trendy. You should grow some understanding of why one tool would be better suited for some cases than the other and remember hip and trendy never means best suited for the job.

Sources: [readme.md:29-31]()

This philosophy emphasizes understanding the "why" behind technology choices rather than simply following trends, providing a solid foundation for AI practitioners at all levels.

---

# Page: Repository Architecture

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

# Page: VuePress Configuration

# VuePress Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/components/Example.vue](.vuepress/components/Example.vue)
- [.vuepress/components/Youtube.vue](.vuepress/components/Youtube.vue)
- [.vuepress/config.js](.vuepress/config.js)
- [package.json](package.json)

</details>



## Purpose and Scope

This document details how VuePress is configured within the AI Expert Roadmap project to generate the interactive website and PDF documentation. It covers the configuration files, custom components, plugins, and markdown extensions that power the site generation. For information about the build and deployment process after VuePress generates the site, see [Build and Deployment Pipeline](#2.2).

## Configuration Overview

The AI Expert Roadmap project uses VuePress as its documentation engine to convert markdown content and SVG roadmaps into an interactive website. VuePress configuration controls everything from basic site metadata to custom rendering behavior for roadmap visualizations.

```mermaid
flowchart TB
    subgraph "VuePress Configuration"
        config["config.js"] --> basic["Basic Site Settings"]
        config --> theme["Theme Configuration"]
        config --> plugins["Plugins"]
        config --> head["HTML Head Elements"]
        config --> markdown["Markdown Extensions"]
    end
    
    subgraph "Custom Components"
        vueComponents["Vue Components"] --> example["Example.vue"]
        vueComponents --> youtube["Youtube.vue"]
    end
    
    subgraph "Build Process"
        packageJson["package.json"] --> scripts["npm scripts"]
        scripts --> buildCmd["build command"]
        scripts --> exportCmd["export command"]
    end
    
    config --> vueComponents
    scripts --> config
```

Sources: [.vuepress/config.js:1-165](), [package.json:1-21]()

## Core Configuration File

The primary VuePress configuration resides in `.vuepress/config.js`. This file exports a configuration object that defines all aspects of the VuePress site.

### Basic Site Settings

```mermaid
classDiagram
    class "BasicConfiguration" {
        title: "AI Expert Roadmap"
        description: "The i.am.ai Experts Roadmap"
        dest: "public/roadmap"
        base: "/roadmap/"
    }
```

Sources: [.vuepress/config.js:3-7]()

The basic configuration establishes:
- **Site title**: "AI Expert Roadmap"
- **Description**: "The i.am.ai Experts Roadmap"
- **Output destination**: Files are built to the `public/roadmap` directory
- **Base path**: The site is served under the `/roadmap/` URL path

### Theme Configuration

The theme configuration controls navigation, sidebar, repository links, and other UI elements.

```mermaid
flowchart TD
    themeConfig["themeConfig"] --> repo["Repository Link"]
    themeConfig --> edit["Edit Links"]
    themeConfig --> sidebar["Sidebar Items"]
    themeConfig --> nav["Navigation Items"]
    
    sidebar --> roadmap["Roadmap Link"]
    sidebar --> contrib["Contribution Link"]
    
    nav --> useCases["AI Use Cases"]
    nav --> aiRoadmap["AI Roadmap"]
    nav --> newsletter["AI Newsletter"]
    nav --> hire["Hire AI Experts"]
```

Sources: [.vuepress/config.js:8-27]()

Key theme configuration elements include:
- **Repository settings**: Points to the GitHub repository
- **Documentation directories**: Configured for editing links
- **Sidebar depth**: Set to 1 level deep
- **Search functionality**: Disabled (`search: false`)
- **Sidebar items**: Main roadmap and contribution guide
- **Navigation items**: Links to use cases, roadmap, newsletter, and hiring experts

### Plugins

The project uses plugins to extend VuePress functionality, particularly for PDF export.

```mermaid
flowchart LR
    plugins["Plugins"] --> pdfExport["PDF Export Plugin"]
    pdfExport --> puppeteer["Puppeteer Options"]
    plugins -.-> disabled["Disabled Plugins"]
    disabled -.-> ga["Google Analytics Plugin"]
    disabled -.-> pwa["PWA Plugin"]
```

Sources: [.vuepress/config.js:28-49]()

The active plugin is:
- **PDF export plugin**: `@snowdog/vuepress-plugin-pdf-export` with custom Puppeteer options for sandbox security

There are also commented-out plugins:
- Google Analytics plugin (disabled to allow for Metomic's autoblock)
- Progressive Web App (PWA) plugin (currently disabled)

### HTML Head Configuration

The head configuration adds metadata, scripts, and links to the HTML document's `<head>` section.

```mermaid
flowchart TB
    head["Head Configuration"] --> analytics["Analytics Script"]
    head --> favicon["Favicon/Icons"]
    head --> manifest["Web Manifest"]
    head --> meta["Meta Tags"]
    meta --> mobile["Mobile Compatibility"]
    meta --> seo["SEO & Social Sharing"]
    meta --> description["Site Description"]
```

Sources: [.vuepress/config.js:51-125]()

Key elements in the head configuration:
- **Analytics**: Plausible analytics script (conditionally included based on PDF export mode)
- **Favicon and icons**: Various sizes for different platforms
- **Web app manifest**: For Progressive Web App functionality
- **Theme color**: `#1f6286`
- **Mobile compatibility tags**: For Apple and Microsoft platforms
- **OpenGraph meta tags**: For social media sharing (title, image, description, etc.)

### Markdown Extensions

VuePress's markdown capabilities are extended through the `extendMarkdown` method.

```mermaid
flowchart TB
    extendMarkdown["extendMarkdown"] --> containers["Custom Containers"]
    extendMarkdown --> customRender["Custom Render Logic"]
    
    containers --> example["Example Container"]
    containers --> youtube["YouTube Container"]
    
    customRender --> linkReplace["Replace Internal Links"]
    customRender --> svgEmbed["SVG Embedding"]
```

Sources: [.vuepress/config.js:126-164]()

The markdown extensions include:
- **Custom containers**:
  - `example`: For displaying example content with special styling
  - `youtube`: For embedding YouTube videos responsively
- **Custom rendering logic**:
  - Replace internal GitHub links to avoid circular references
  - Embed SVG roadmaps directly in the page, making them clickable and interactive

## Custom Components

The project includes custom Vue components to enhance the functionality and appearance of the documentation.

### Example Component

The `Example.vue` component creates a styled container for examples with a distinct border and label.

```mermaid
classDiagram
    class "Example.vue" {
        +render(h, context)
        -styling: Border with label
        -responsive image handling
    }
```

Sources: [.vuepress/components/Example.vue:1-50]()

This component:
- Renders content in a bordered container
- Adds an "Example" label at the top-left corner
- Ensures proper styling of contained images

### YouTube Component

The `Youtube.vue` component provides responsive embedding of YouTube videos.

```mermaid
classDiagram
    class "Youtube.vue" {
        +render(h, context)
        -responsive container
        -16:9 aspect ratio
    }
```

Sources: [.vuepress/components/Youtube.vue:1-31]()

This component:
- Creates a responsive wrapper for embedded videos
- Maintains a 16:9 aspect ratio regardless of screen size
- Properly positions the iframe to fill the container

## Build and Export Configuration

The VuePress build process is configured in `package.json` through npm scripts.

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `vuepress dev . --no-cache` | Runs the development server with cache disabled |
| `build` | `vuepress build . --no-cache` | Builds the production site with cache disabled |
| `export` | `EXPORT_PDF=True && vuepress export && mv site.pdf ./public/roadmap/AI_Expert_Roadmap_2021.pdf` | Creates a PDF version of the site |

Sources: [package.json:5-9]()

The export script:
1. Sets the `EXPORT_PDF` environment variable to `True` (which affects the file patterns in config.js)
2. Runs the VuePress export command
3. Moves the generated PDF to the public directory with a specific name and year

## VuePress Integration with Roadmap Content

The VuePress configuration plays a crucial role in rendering the AI Expert Roadmaps as interactive visualizations.

```mermaid
flowchart LR
    markdown["Markdown Files"] --> vuepress["VuePress Engine"]
    svg["SVG Roadmaps"] --> vuepress
    config["config.js"] --> vuepress
    components["Custom Components"] --> vuepress
    
    vuepress --> html["HTML Site"]
    vuepress --> pdf["PDF Export"]
    
    subgraph "SVG Processing"
        svgProcess["SVG Embedding"] --> clickable["Clickable Elements"]
        svgProcess --> styling["Consistent Styling"]
        svgProcess --> newTab["External Links in New Tab"]
    end
```

Sources: [.vuepress/config.js:150-160]()

The configuration includes special handling for SVG roadmaps:
- SVG files (except logos) are directly embedded in the HTML
- XML declarations and DOCTYPE headers are removed
- Links within SVGs are modified to open in new tabs
- This approach enables interactive roadmaps while maintaining a consistent experience

## Environment-Aware Configuration

The configuration adapts based on build environment variables, particularly for PDF export.

```mermaid
flowchart TD
    env["Environment Variables"] --> exportPdf["EXPORT_PDF=True?"]
    
    exportPdf -->|Yes| pdfPatterns["Restricted File Patterns"]
    exportPdf -->|No| normalPatterns["Normal File Patterns"]
    
    exportPdf -->|Yes| noAnalytics["Skip Analytics"]
    exportPdf -->|No| analytics["Include Analytics"]
    
    pdfPatterns --> vuepress["VuePress Engine"]
    normalPatterns --> vuepress
    noAnalytics --> vuepress
    analytics --> vuepress
```

Sources: [.vuepress/config.js:28](), [.vuepress/config.js:51-57]()

Key environment-aware features:
- When `EXPORT_PDF=True`:
  - Only process `readme.md` (not all markdown files)
  - Skip analytics scripts
- In normal mode:
  - Process all markdown and Vue files
  - Include analytics for visitor tracking

## Conclusion

The VuePress configuration in the AI Expert Roadmap project creates a custom documentation site that's optimized for displaying interactive career roadmaps. The configuration handles everything from basic site metadata to complex SVG embedding and PDF export capabilities. Custom components and markdown extensions provide enhanced functionality for rich content presentation.

---

# Page: Build and Deployment Pipeline

# Build and Deployment Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [package.json](package.json)

</details>



## Purpose and Scope

This document describes the continuous integration and delivery (CI/CD) pipeline used to build and deploy the AI Expert Roadmap project. It covers the automatic process that transforms code changes into the deployed website and PDF exports, including the GitHub Actions workflow, VuePress build process, and Azure deployment.

For information about VuePress configuration that powers the site generation, see [VuePress Configuration](#2.1).

## Pipeline Overview

The AI Expert Roadmap uses GitHub Actions to automate building and deploying the website whenever changes are pushed to the main branch. The pipeline performs several key functions:

1. Building the VuePress site from markdown content
2. Exporting the roadmap as a PDF document
3. Deploying the built files to Azure Blob Storage
4. Purging the Azure CDN cache to ensure visitors see the latest content

### Pipeline Architecture Diagram

```mermaid
flowchart TD
    commit["Git Commit to main branch"] --> trigger["GitHub Actions Workflow Trigger"]
    trigger --> setup["Setup Node.js Environment"]
    setup --> install["npm install"]
    install --> build["npm run build (VuePress Build)"]
    build --> export["npm run export (PDF Generation)"]
    export --> azLogin["Azure Login"]
    azLogin --> upload["Upload to Azure Blob Storage"]
    upload --> purgeCDN["Purge Azure CDN Cache"]
    purgeCDN --> azLogout["Azure Logout"]
    azLogout --> liveWebsite["Live Website Updated"]
```

Sources: [.github/workflows/main.yml:7-52](), [package.json:5-9]()

## GitHub Actions Workflow

The CI/CD pipeline is implemented as a GitHub Actions workflow defined in the repository. The workflow is triggered automatically on pushes to the main branch.

### Workflow Configuration

```mermaid
flowchart LR
    subgraph "GitHub Actions Workflow"
        trigger["Trigger: push to main"] --> job["Job: build"]
        job --> steps["Steps Sequence"]
    end
    
    subgraph "Key Steps"
        checkout["Checkout Repository"] --> setupNode["Setup Node.js 12.x"]
        setupNode --> npmInstall["npm install"]
        npmInstall --> npmBuild["npm run build"]
        npmBuild --> npmExport["npm run export"]
        npmExport --> azureLogin["Azure Login"]
        azureLogin --> azureUpload["Upload to Azure"]
        azureUpload --> azurePurge["Purge Azure CDN"]
        azurePurge --> azureLogout["Azure Logout"]
    end
    
    steps --- checkout
```

Sources: [.github/workflows/main.yml:7-52]()

### Build Process

The build process consists of several steps that transform the source content into the deployed website:

1. **Environment Setup**: The workflow runs on Ubuntu and sets up Node.js 12.x.
   ```
   runs-on: ubuntu-latest
   ```

2. **Repository Checkout**: The workflow checks out the latest code from the repository.
   ```
   uses: actions/checkout@v2
   ```

3. **Dependency Installation**: Install all required npm packages.
   ```
   run: npm install
   ```

4. **VuePress Build**: Build the static site with VuePress.
   ```
   run: npm run build --if-present
   ```

5. **PDF Export**: Generate a PDF version of the roadmap.
   ```
   run: npm run export
   ```

Sources: [.github/workflows/main.yml:12-27](), [package.json:5-9]()

## Azure Deployment Process

After building the site and generating the PDF, the workflow deploys these artifacts to Azure infrastructure.

### Azure Authentication and Deployment Flow

```mermaid
flowchart TD
    auth["Azure Login using Secrets"] --> upload["Upload Files to Blob Storage"]
    upload --> cdn["Purge CDN Cache"]
    cdn --> logout["Azure Logout"]
    
    subgraph "Azure Resources"
        blob["Azure Blob Storage: iamai"]
        cdn_profile["Azure CDN Profile: i-am-ai"]
        cdn_endpoint["CDN Endpoint: i-am-ai"]
    end
    
    upload --> blob
    cdn --> cdn_profile
    cdn --> cdn_endpoint
```

Sources: [.github/workflows/main.yml:28-52]()

### Azure Authentication

The workflow authenticates with Azure using stored GitHub secrets:

```
uses: azure/login@v1
with:
  creds: ${{ secrets.AZURE_CREDENTIALS }}
```

Sources: [.github/workflows/main.yml:28-31]()

### Uploading to Azure Blob Storage

The built files are uploaded to Azure Blob Storage with cache control settings:

```
az storage blob upload-batch -s public/roadmap -d \$web/roadmap --account-name iamai --content-cache-control 'public,max-age=3600'
```

This uploads the entire `public/roadmap` directory to the `$web/roadmap` container in the `iamai` storage account, setting a cache expiration of 1 hour.

Sources: [.github/workflows/main.yml:32-37]()

### CDN Cache Purging

To ensure users see the latest content immediately, the Azure CDN cache is purged:

```
az cdn endpoint purge --content-paths "/*" --profile-name "i-am-ai" --name "i-am-ai" --resource-group "Productive"
```

This purges all content (`/*`) from the CDN endpoint named `i-am-ai` within the CDN profile `i-am-ai` in the `Productive` resource group.

Sources: [.github/workflows/main.yml:38-43]()

### Azure Logout

Finally, the workflow safely logs out of Azure:

```
az logout
az cache purge
az account clear
```

Sources: [.github/workflows/main.yml:45-52]()

## Build Scripts

The pipeline relies on npm scripts defined in the `package.json` file:

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `vuepress dev . --no-cache` | Local development server |
| `build` | `vuepress build . --no-cache` | Build static site |
| `export` | `EXPORT_PDF=True && vuepress export && mv site.pdf ./public/roadmap/AI_Expert_Roadmap_2021.pdf` | Generate PDF |

The `export` script creates a PDF version of the roadmap and places it in the `/public/roadmap/` directory with a standardized filename.

Sources: [package.json:5-9]()

## Local vs CI Environment

### Local Development

For local development, the following commands can be used:

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start development server:
   ```bash
   npm start
   ```

3. Build locally:
   ```bash
   npm run build
   ```

4. Export PDF (requires build step first):
   ```bash
   npm run export
   ```

Local builds generate output in the `public/roadmap` directory, which matches the structure expected by the deployment pipeline.

### CI Environment

In the CI environment, the workflow sets specific environment variables:

- For the build process:
  ```
  CI: true
  ```

- For the export process:
  ```
  EXPORT_PDF: True
  CI: true
  ```

This ensures consistent behavior between local and CI environments while enabling CI-specific optimizations.

Sources: [.github/workflows/main.yml:20-27](), [package.json:5-9]()

## Security Considerations

The deployment pipeline uses GitHub Secrets to store sensitive Azure credentials, ensuring they aren't exposed in the repository. The workflow also properly logs out of Azure and clears credentials after deployment is complete.

Sources: [.github/workflows/main.yml:28-31](), [.github/workflows/main.yml:45-52]()

---

# Page: AI Career Roadmaps

# AI Career Roadmaps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/intro.svg](images/intro.svg)
- [images/intro.xml](images/intro.xml)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides an overview of the various artificial intelligence career paths represented in the AI Expert Roadmap project. It outlines the relationships between different AI specializations, recommended learning progressions, and how these roadmaps are structured to guide professionals at different stages of their AI career journey.

For information on the repository architecture and technical implementation, see [Repository Architecture](#2).

## Career Paths Overview

The AI Expert Roadmap project defines several interconnected career paths in the field of artificial intelligence, each with its own specialized knowledge domains and skill requirements.

```mermaid
graph TD
    intro["Introduction to AI Careers"]
    fundamentals["Fundamentals"]
    ds["Data Scientist"]
    ml["Machine Learning"]
    dl["Deep Learning"]
    de["Data Engineer"]
    bde["Big Data Engineer"]
    
    intro --> fundamentals
    fundamentals --> ds
    fundamentals --> de
    ds --> ml
    ml --> dl
    de --> bde
```

Sources: [readme.md:17-18](), [images/intro.svg:1-87]()

## Universal Requirements

Before specializing in any AI career path, the roadmap identifies several foundational skills and practices that are essential regardless of specialization:

| Requirement | Purpose |
|-------------|---------|
| Papers With Code | Staying current with AI research and implementations |
| Git Version Control | Managing code and collaborating with others |
| Semantic Versioning | Maintaining consistent version numbering |
| Keep a Changelog | Documenting changes in software development |

These universal requirements represent fundamental tools and practices that form the basis of professional work in any AI specialization.

Sources: [images/intro.svg:8-16](), [images/intro.svg:106-115]()

## Career Path Relationships

The roadmap defines a clear progression between different AI specializations, with each path building upon more fundamental knowledge domains.

```mermaid
flowchart TD
    subgraph "Foundation"
        fund["Fundamentals"]
    end
    
    subgraph "Data Science Track"
        ds["Data Scientist"]
        ml["Machine Learning"]
        dl["Deep Learning"]
    end
    
    subgraph "Data Engineering Track"
        de["Data Engineer"]
        bde["Big Data Engineer"]
    end
    
    fund --> ds
    fund --> de
    ds --> ml
    ml --> dl
    de --> bde
```

The career paths are organized into two main tracks:

1. **Data Science Track**: Progressing from Data Scientist to Machine Learning specialist to Deep Learning expert
2. **Data Engineering Track**: Advancing from Data Engineer to Big Data Engineer

Both tracks share the common foundation of fundamental AI knowledge.

Sources: [images/intro.xml:28-53](), [images/intro.svg:28-53]()

## Roadmap Structure and Implementation

Each career path is represented by a dedicated SVG roadmap file in the project repository:

| Career Path | Implementation File |
|-------------|---------------------|
| Introduction | images/intro.svg |
| Fundamentals | images/fundamentals.svg |
| Data Science | images/datascience.svg |
| Machine Learning | images/machine_learning.svg |
| Deep Learning | images/deep_learning.svg |
| Data Engineer | images/data_engineer.svg |
| Big Data Engineer | images/big_data_engineer.svg |

These SVG files are embedded in the project's README.md and also available as standalone resources. They serve as visual guides outlining the key concepts, tools, and skills required for each specialization.

```mermaid
graph TD
    readme["README.md"]
    img["images/ directory"]
    
    intro["intro.svg"]
    fund["fundamentals.svg"]
    ds["datascience.svg"]
    ml["machine_learning.svg"]
    dl["deep_learning.svg"]
    de["data_engineer.svg"]
    bde["big_data_engineer.svg"]
    
    readme --- img
    img --- intro
    img --- fund
    img --- ds
    img --- ml
    img --- dl
    img --- de
    img --- bde
```

Sources: [readme.md:33-87]()

## Individual Career Path Content

Each career path roadmap contains detailed information about:

1. **Core Knowledge Domains**: Fundamental concepts that form the theoretical basis
2. **Technical Skills**: Specific tools, languages, and frameworks
3. **Specialized Techniques**: Methods and approaches specific to each field
4. **Recommended Resources**: Learning materials and references

The roadmaps use a consistent visual language to differentiate between:
- Personal recommendations (highlighted elements)
- Available options (standard elements)

This distinction helps users prioritize their learning journey while still being aware of alternative approaches.

Sources: [images/intro.svg:18-27](), [readme.md:31-87]()

## Interactive Access

While the repository contains static SVG versions of the roadmaps, an interactive version with clickable links is available on the project website. This interactive version provides additional context and resources for each roadmap element.

Sources: [readme.md:21-23]()

## Usage Guidelines

The roadmaps are designed as navigational tools rather than prescriptive paths. As noted in the project disclaimer, users should focus on understanding why specific tools or techniques are suited for particular problems rather than simply following trends.

The roadmaps help to:
1. Identify knowledge gaps
2. Plan learning progression
3. Understand relationships between different AI domains
4. Discover key technologies and concepts in each specialization

Sources: [readme.md:29-31]()

## Progression Recommendations

Based on the roadmap structure, the recommended progression for newcomers to AI is:

1. Master the universal requirements (Git, Papers With Code, etc.)
2. Build a strong foundation with the Fundamentals roadmap
3. Choose between the Data Science or Data Engineering track based on interests and goals
4. Progress systematically through more specialized domains (Machine Learning, Deep Learning, or Big Data Engineering)

This staged approach ensures a solid understanding of core concepts before tackling more advanced specializations.

Sources: [images/intro.svg:121-146](), [images/intro.xml:121-146]()

---

# Page: Fundamentals

# Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/fundamentals.svg](images/fundamentals.svg)
- [images/fundamentals.xml](images/fundamentals.xml)

</details>



This document provides a comprehensive overview of the foundational skills and knowledge required for anyone pursuing a career in artificial intelligence, regardless of specialization. These fundamentals serve as the essential building blocks upon which more advanced AI concepts and techniques are built.

The fundamentals roadmap covers core concepts across mathematics, database knowledge, programming skills, and data manipulation techniques that form the base of the AI skills pyramid. Mastering these concepts is crucial before proceeding to specialized paths like [Data Science](#3.2) or [Machine Learning](#3.3).

## Overview of Fundamental Areas

The AI fundamentals can be organized into four core categories, each building upon the previous to create a solid foundation for AI expertise:

```mermaid
flowchart TD
    subgraph "AI Fundamentals Knowledge Map"
        A["Mathematical Foundations"] --> B["Data Management"]
        B --> C["Python Programming"]
        C --> D["Data Preparation"]
        B -.-> E["Data Sources"]
        D -.-> E
    end
    
    A --> |"Supports"| ML["Machine Learning"]
    D --> |"Enables"| ML
    ML --> |"Leads to"| DS["Data Science"]
    ML --> |"Leads to"| DL["Deep Learning"]
    B --> |"Supports"| DE["Data Engineering"]
    E --> |"Feeds"| DE
    DE --> |"Supports"| BD["Big Data"]
```

Sources: [images/fundamentals.svg:1-369]()

## Mathematical Foundations

At the base of all AI and machine learning disciplines lies a solid understanding of mathematical concepts, particularly linear algebra.

### Linear Algebra Fundamentals

Linear algebra provides the mathematical framework for working with vectors and matrices - the core data structures used in machine learning algorithms.

Key concepts include:

| Concept | Description | Importance in AI |
|---------|-------------|------------------|
| Vectors | Ordered arrays of numbers | Represent features or data points |
| Matrices | Rectangular arrays of numbers | Store datasets, represent linear transformations |
| Matrix Operations | Addition, multiplication, transposition | Core operations in neural networks |
| Eigenvalues & Eigenvectors | Special vectors that maintain direction under transformation | Used in PCA, dimensionality reduction |
| Vector Spaces | Sets with vector addition and scalar multiplication | Foundation for function approximation |

Mastering these concepts is essential as they appear throughout machine learning algorithms, from simple linear regression to complex neural networks.

Sources: [images/fundamentals.svg:29-32]()

## Data Management

Understanding how to store, retrieve, and manipulate data efficiently is a critical skill for AI practitioners.

### Database Fundamentals

```mermaid
flowchart TD
    subgraph "Database Knowledge"
        DB["Database Systems"] --> RDBMS["Relational Databases"]
        DB --> NoSQL["Non-Relational Databases"]
        
        RDBMS --> SQL["SQL Language"]
        SQL --> Joins["Join Operations"]
        
        NoSQL --> DocDB["Document DBs"]
        NoSQL --> GraphDB["Graph DBs"]
        NoSQL --> KeyVal["Key-Value Stores"]
        NoSQL --> ColDB["Column-Oriented DBs"]
    end
    
    DB --> TD["Tabular Data"]
    TD --> DF["Data Frames & Series"]
    DF --> ETL["Extract, Transform, Load"]
```

The AI expert should understand:

- **Relational vs. Non-relational databases**: How data is structured, stored, and queried differently in SQL vs. NoSQL systems.
- **SQL fundamentals**: Basic query syntax, aggregations, and various types of joins (Inner, Outer, Cross, Theta Join).
- **Tabular data structures**: How data is organized in tables with rows and columns.
- **Data frames & series**: The primary data structures for data manipulation in analytics.

Sources: [images/fundamentals.svg:37-60]()

### Data Formats

Working with AI requires familiarity with common data interchange formats:

- **JSON (JavaScript Object Notation)**: Lightweight data-interchange format that's easy for humans to read and write, and easy for machines to parse and generate.
- **XML (Extensible Markup Language)**: Markup language that defines rules for encoding documents in a format that is both human-readable and machine-readable.
- **CSV (Comma-Separated Values)**: Simple format for storing tabular data where each record is a line and fields are separated by commas.

Understanding these formats is crucial as most datasets and APIs you'll work with use these standard formats.

Sources: [images/fundamentals.svg:75-93](), [images/fundamentals.svg:306-316]()

### ETL Processes

Extract, Transform, Load (ETL) is a fundamental process in data management:

1. **Extract**: Obtaining data from various sources
2. **Transform**: Cleaning, enriching, and converting data into a suitable format 
3. **Load**: Storing processed data in a target system for analysis

Understanding ETL concepts enables AI practitioners to prepare data efficiently for modeling and analysis.

Sources: [images/fundamentals.svg:67-70]()

## Python Programming

Python has become the de facto language for AI and machine learning due to its simplicity, readability, and rich ecosystem of data science libraries.

### Python Fundamentals

```mermaid
flowchart TD
    subgraph "Python Core Concepts"
        PY["Python Basics"] --- EXP["Expressions"]
        PY --- VAR["Variables"]
        PY --- DS["Data Structures"]
        PY --- FUNC["Functions"]
        
        DS --- LIST["Lists"]
        DS --- DICT["Dictionaries"]
        DS --- SET["Sets"]
        DS --- TUPLE["Tuples"]
        
        FUNC --- LAMBDA["Lambda Functions"]
        FUNC --- COMP["Comprehensions"]
    end
    
    subgraph "Python Development"
        ENV["Virtual Environments"] --- PKG["Package Management"]
        ENV --- JUP["Jupyter Notebooks"]
        PKG --- PIP["pip"]
        PKG --- CONDA["conda"]
        STYLE["Code Style"] --- PEP8["PEP8 Standard"]
    end
```

Key Python concepts include:

- **Basic syntax**: Variables, expressions, data structures, and functions
- **Package management**: Installing and managing dependencies using pip or conda
- **Virtual environments**: Isolating projects to avoid dependency conflicts
- **Code style**: Following PEP8 standards for readable and maintainable code

Sources: [images/fundamentals.svg:112-206]()

### Essential Libraries for AI

The Python ecosystem provides powerful libraries for data manipulation and analysis:

| Library | Primary Use | Key Features |
|---------|-------------|--------------|
| NumPy | Numerical computing | N-dimensional arrays, mathematical functions, random number generation |
| Pandas | Data manipulation | DataFrames, Series, data cleaning, transformation, and analysis |
| Matplotlib | Data visualization | Creating static, animated, and interactive visualizations |
| Scikit-learn | Machine learning | Algorithms for classification, regression, clustering, and dimensionality reduction |

These libraries form the backbone of the Python data science stack and are essential tools for any AI practitioner.

Sources: [images/fundamentals.svg:200-224]()

### Development Environment

Jupyter Notebooks/Lab has become the standard interactive development environment for AI experimentation and exploration. It allows:

- Combining code execution with markdown documentation
- Interactive data visualization
- Sharing reproducible research
- Step-by-step algorithm exploration

Mastering Jupyter is crucial for effective AI development and collaboration.

Sources: [images/fundamentals.svg:326-329]()

## Data Sources

Acquiring quality data is a foundational step in any AI project.

### Public Datasets

Several resources provide access to high-quality public datasets:

- **Awesome Public Datasets**: A curated list of topic-centric public data sources
- **Kaggle**: Platform hosting datasets and data science competitions

These platforms offer diverse datasets across domains like healthcare, finance, transportation, and more.

Sources: [images/fundamentals.svg:317-325]()

### Data Acquisition Techniques

Beyond using existing datasets, AI practitioners should understand techniques for collecting data:

- **Web Scraping**: Extracting data from websites programmatically
- **Data Mining**: Discovering patterns in large data sets

These techniques allow AI practitioners to gather custom datasets when pre-existing ones don't meet specific requirements.

Sources: [images/fundamentals.svg:355-363]()

## Data Preparation

Preparing data for analysis is often the most time-consuming step in the AI workflow.

```mermaid
flowchart TD
    subgraph "Data Preparation Process"
        RAW["Raw Data"] --> CLEAN["Data Cleaning"]
        CLEAN --> TRANSFORM["Data Transformation"]
        TRANSFORM --> REDUCE["Dimensionality Reduction"]
        REDUCE --> FEAT["Feature Engineering"]
        FEAT --> MODEL["Machine Learning Models"]
    end
    
    CLEAN --> MISSING["Handle Missing Values"]
    CLEAN --> OUTLIERS["Remove Outliers"]
    CLEAN --> NOISE["Reduce Noise"]
    
    TRANSFORM --> NORM["Normalization"]
    TRANSFORM --> STAND["Standardization"]
    TRANSFORM --> ENCODE["Encoding Categorical Data"]
    
    REDUCE --> PCA["Principal Component Analysis"]
    REDUCE --> TSNE["t-SNE"]
    
    FEAT --> SELECT["Feature Selection"]
    FEAT --> CREATE["Feature Creation"]
    FEAT --> EXTRACT["Feature Extraction"]
```

### Exploratory Data Analysis

Exploratory Data Analysis (EDA) involves:

- Visualizing data distributions
- Identifying patterns, correlations, and outliers
- Summarizing data characteristics
- Forming hypotheses about relationships in the data

EDA is a critical first step to understand the data and guide subsequent processing and modeling decisions.

Sources: [images/fundamentals.svg:232-234]()

### Data Cleaning and Transformation

Key techniques include:

- **Handling missing values**: Imputation, deletion, or interpolation
- **Denoising**: Removing noise from data to improve signal
- **Normalization**: Scaling features to a common range
- **Outlier detection and treatment**: Identifying and handling unusual observations

Clean data is essential for creating accurate and reliable AI models.

Sources: [images/fundamentals.svg:251-264](), [images/fundamentals.svg:271-274]()

### Dimensionality Reduction

When dealing with high-dimensional data, techniques to reduce dimensionality become important:

- **Principal Component Analysis (PCA)**: Linear technique that finds directions of maximum variance
- **Feature selection**: Choosing the most relevant variables
- **Feature extraction**: Creating new features from existing ones

These techniques help combat the "curse of dimensionality" and make models more efficient and effective.

Sources: [images/fundamentals.svg:241-246](), [images/fundamentals.svg:267-269]()

### Sampling

Proper sampling techniques ensure that:

- Training data is representative of the population
- Test results are reliable
- Computational efficiency is maintained when working with large datasets

Understanding concepts like random sampling, stratified sampling, and cross-validation is essential for robust AI model development.

Sources: [images/fundamentals.svg:276-279]()

## Career Progression

```mermaid
flowchart TD
    subgraph "AI Career Paths"
        FUND["Fundamentals"] --> DS["Data Scientist"]
        FUND --> DE["Data Engineer"]
        
        DS --> ML["Machine Learning Engineer"]
        ML --> DL["Deep Learning Specialist"]
        
        DE --> BD["Big Data Engineer"]
    end
    
    subgraph "Required Skills Depth"
        direction LR
        MATH["Mathematics"] --> PROG["Programming"]
        PROG --> STAT["Statistics"]
        STAT --> DOM["Domain Knowledge"]
    end
    
    MATH -.- DS
    PROG -.- DE
    STAT -.- ML
    DOM -.- DL
```

Mastering these fundamentals prepares you for more specialized paths in AI:

- **Data Science**: Applying statistical and computational methods to extract insights from data
- **Data Engineering**: Building and maintaining data infrastructure and pipelines
- **Machine Learning Engineering**: Developing and deploying machine learning models
- **Deep Learning Specialization**: Working with advanced neural network architectures

Each path builds upon these fundamentals but emphasizes different aspects depending on the specific role.

Sources: [images/fundamentals.svg:286-304](), [images/fundamentals.svg:349-353]()

## Summary

The fundamentals covered in this document provide the essential foundation for all AI career paths. Mastering these concepts will enable you to:

1. Understand the mathematical principles behind AI algorithms
2. Work effectively with various data sources and formats
3. Develop proficiency in Python programming for data analysis
4. Prepare and transform data for modeling
5. Choose appropriate techniques for your specific AI challenges

These skills are transferable across AI domains and will serve as the building blocks for more advanced learning in specialized areas such as [Data Science](#3.2), [Machine Learning](#3.3), [Deep Learning](#3.4), or [Big Data Engineering](#3.5).

---

# Page: Data Science

# Data Science

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/datascience.svg](images/datascience.svg)
- [images/datascience.xml](images/datascience.xml)

</details>



This page documents the Data Science pathway within the AI Expert Roadmap, focusing on the fundamental knowledge and tools required to become a data scientist. The roadmap covers three essential areas: probability theory, statistics, and data visualization, forming the foundation for more advanced topics in [Machine Learning](#3.3) and [Deep Learning](#3.4).

## Overview of Data Science

Data Science combines statistical knowledge, programming skills, and domain expertise to extract meaningful insights from data. This roadmap provides a structured learning path covering both theoretical foundations and practical tools.

```mermaid
graph TD
    DS["Data Scientist"] --> PT["Probability Theory"]
    DS --> ST["Statistics"]
    DS --> DV["Data Visualization"]
    PT --> DIST["Probability Distributions"]
    PT --> RAND["Random Variables & Processes"]
    ST --> SUMM["Summary Statistics"] 
    ST --> LAWS["Important Laws"]
    ST --> EST["Estimation"]
    ST --> HYP["Hypothesis Testing"]
    ST --> CONF["Confidence Intervals"]
    ST --> MC["Monte Carlo Methods"]
    DV --> CHARTS["Chart Suggestions"]
    DV --> PYTHON["Python Visualization"]
    DV --> WEB["Web Visualization"]
    DV --> DASH["Dashboards"]
    DV --> BI["Business Intelligence"]
```

Sources: [images/datascience.svg:1-588](images/datascience.svg:1-588)

## Probability Theory

Probability theory forms the mathematical foundation for data science, providing the framework for quantifying uncertainty and making predictions.

### Core Probability Concepts

```mermaid
graph LR
    PT["Probability Theory"] --> RV["Randomness & Random Variables"]
    PT --> PD["Probability Distributions"]
    PT --> CP["Conditional Probability"]
    PT --> IND["Statistical Independence"]
    PT --> IID["Independent & Identically Distributed (IID)"]
    PT --> FUNC["Distribution Functions"]
    
    FUNC --> CDF["Cumulative Distribution Function (CDF)"]
    FUNC --> PDF["Probability Density Function (PDF)"]
    FUNC --> PMF["Probability Mass Function (PMF)"]
```

The fundamental concepts in probability include:

- **Randomness & Random Variables**: Mathematical abstractions for unpredictable phenomena
- **Probability Distributions**: Functions describing the likelihood of different outcomes
- **Conditional Probability & Bayes' Theorem**: Methods for updating probabilities with new evidence
- **Statistical Independence**: When occurrence of one event doesn't affect probability of another
- **IID Random Variables**: Variables that are both independent and follow the same distribution
- **Distribution Functions**: Different ways to express probability distributions (CDF, PDF, PMF)

Sources: [images/datascience.svg:25-130](images/datascience.svg:25-130)

### Distributions

Probability distributions are categorized into continuous and discrete types:

#### Continuous Distributions

```mermaid
graph TB
    CD["Continuous Distributions"] --> ND["Normal/Gaussian"]
    CD --> UD["Uniform"]
    CD --> BD["Beta"]
    CD --> DIRI["Dirichlet"]
    CD --> EXP["Exponential"]
    CD --> CHI["Chi-squared"]
```

#### Discrete Distributions

```mermaid
graph TB
    DD["Discrete Distributions"] --> UDD["Uniform Discrete"]
    DD --> BIN["Binomial"]
    DD --> MULTI["Multinomial"]
    DD --> HYPER["Hypergeometric"]
    DD --> POIS["Poisson"]
    DD --> GEO["Geometric"]
```

Sources: [images/datascience.svg:130-235](images/datascience.svg:130-235)

## Statistics

Statistics provides the methods to analyze data, test hypotheses, and draw conclusions from observations.

### Summary Statistics

Summary statistics condense data into descriptive measures:

```mermaid
graph TB
    SS["Summary Statistics"] --> CENT["Central Tendency"]
    SS --> DISP["Dispersion"]
    SS --> REL["Relationships"]
    
    CENT --> MEAN["Mean/Expectation"]
    CENT --> MEDIAN["Median"]
    CENT --> MODE["Mode"]
    
    DISP --> VAR["Variance"]
    DISP --> SD["Standard Deviation"]
    DISP --> IQR["Interquartile Range"]
    DISP --> PERC["Percentiles/Quantiles"]
    
    REL --> COV["Covariance"]
    REL --> CORR["Correlation"]
```

Sources: [images/datascience.svg:235-348](images/datascience.svg:235-348)

### Important Statistical Laws

Two foundational laws in statistics:

- **Law of Large Numbers (LLN)**: As sample size increases, the sample mean converges to the population mean
- **Central Limit Theorem (CLT)**: The distribution of sample means approaches a normal distribution as sample size increases, regardless of the original population distribution

Sources: [images/datascience.svg:348-363](images/datascience.svg:348-363)

### Estimation

Estimation involves determining approximate values of parameters from observed data:

| Estimation Method | Description |
|-------------------|-------------|
| Maximum Likelihood Estimation (MLE) | Finds parameter values that maximize the likelihood of the observed data |
| Kernel Density Estimation (KDE) | Non-parametric technique for estimating probability density functions |

Sources: [images/datascience.svg:363-373](images/datascience.svg:363-373)

### Hypothesis Testing

Hypothesis testing provides a framework for making decisions based on data:

```mermaid
graph TB
    HT["Hypothesis Testing"] --> PV["p-Value"]
    HT --> CHI["Chi-squared Test"]
    HT --> FT["F-Test"]
    HT --> TT["t-Test"]
```

Sources: [images/datascience.svg:373-403](images/datascience.svg:373-403)

### Confidence Intervals

Confidence intervals provide a range of plausible values for parameters, indicating the reliability of estimates.

Sources: [images/datascience.svg:283-286](images/datascience.svg:283-286)

### Monte Carlo Methods

Monte Carlo methods use repeated random sampling to obtain numerical results, useful for simulation, optimization, and integration problems.

Sources: [images/datascience.svg:288-291](images/datascience.svg:288-291)

## Data Visualization

Data visualization translates complex data into graphical formats, making patterns, trends, and outliers more apparent.

### Chart Suggestions

The roadmap recommends understanding when to use different chart types based on the data and the insights you want to communicate.

Sources: [images/datascience.svg:407-411](images/datascience.svg:407-411)

### Python Visualization Tools

```mermaid
graph TB
    PY["Python Visualization"] --> MPL["Matplotlib"]
    PY --> PLT9["Plotnine (ggplot-like)"]
    PY --> SNB["Seaborn"]
    PY --> IPYV["ipyvolume (3D data)"]
    PY --> BKH["Bokeh"]
```

Python offers a rich ecosystem of visualization libraries:

- **Matplotlib**: Foundation for most Python visualization, providing comprehensive control over plots
- **Seaborn**: Statistical visualization library built on Matplotlib with enhanced aesthetics
- **Plotnine**: Implementation of the Grammar of Graphics (similar to R's ggplot2)
- **Bokeh**: Interactive visualizations for modern web browsers
- **ipyvolume**: 3D plotting in Jupyter notebooks

Sources: [images/datascience.svg:425-438](images/datascience.svg:425-438), [images/datascience.svg:510-531](images/datascience.svg:510-531), [images/datascience.svg:569-583](images/datascience.svg:569-583)

### Web Visualization

```mermaid
graph TB
    WEB["Web Visualization"] --> VL["Vega-Lite"]
    WEB --> D3["D3.js"]
    WEB --> STL["Streamlit"]
```

For interactive visualizations on the web:

- **Vega-Lite**: Declarative JSON-based visualization grammar
- **D3.js**: JavaScript library for creating dynamic, interactive data visualizations
- **Streamlit**: Rapid application development framework for data apps

Sources: [images/datascience.svg:440-456](images/datascience.svg:440-456), [images/datascience.svg:540-558](images/datascience.svg:540-558)

### Dashboards

Tools for creating interactive dashboards:

- **Dash**: Python framework for building analytical web applications

Sources: [images/datascience.svg:457-465](images/datascience.svg:457-465)

### Business Intelligence (BI)

Industry-standard BI platforms:

- **Tableau**: Commercial visualization platform with extensive capabilities
- **PowerBI**: Microsoft's business analytics service

Sources: [images/datascience.svg:456-503](images/datascience.svg:456-503)

## Data Science Workflow

```mermaid
flowchart LR
    DC["Data Collection"] --> DP["Data Preprocessing"]
    DP --> EDA["Exploratory Data Analysis"]
    EDA --> FE["Feature Engineering"]
    FE --> MODEL["Model Development"]
    MODEL --> EVAL["Model Evaluation"]
    EVAL --> VIZ["Visualization & Reporting"]
```

The data science process typically involves:

1. **Data Collection**: Gathering relevant data from various sources
2. **Data Preprocessing**: Cleaning, transforming, and preparing data for analysis
3. **Exploratory Data Analysis**: Understanding data characteristics and patterns
4. **Feature Engineering**: Creating and selecting relevant features for modeling
5. **Model Development**: Building statistical or machine learning models
6. **Model Evaluation**: Assessing model performance and validating results
7. **Visualization & Reporting**: Communicating insights through effective visualizations

## Python Data Science Ecosystem

```mermaid
graph TD
    DS["Data Science Ecosystem"] --> DA["Data Analysis Libraries"]
    DS --> VZ["Visualization Tools"]
    DS --> ML["Machine Learning Libraries"]
    
    DA --> PD["pandas"]
    DA --> NP["NumPy"]
    DA --> SP["SciPy"]
    
    VZ --> MPL["Matplotlib"]
    VZ --> SNB["Seaborn"]
    VZ --> BKH["Bokeh"]
    
    ML --> SKL["scikit-learn"]
    ML --> STATS["statsmodels"]
```

The Python ecosystem provides a comprehensive set of tools for data science workflows:

- **Data Analysis**: pandas, NumPy, and SciPy form the foundation for data manipulation and analysis
- **Visualization**: Matplotlib, Seaborn, and Bokeh enable effective data visualization
- **Machine Learning**: scikit-learn and statsmodels provide statistical modeling and machine learning capabilities

## Next Steps

After mastering data science fundamentals, you can proceed to more advanced topics in [Machine Learning](#3.3), as shown in the roadmap.

Sources: [images/datascience.svg:472-482](images/datascience.svg:472-482)

---

# Page: Machine Learning

# Machine Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/machine_learning.svg](images/machine_learning.svg)
- [images/machine_learning.xml](images/machine_learning.xml)

</details>



This document provides an overview of Machine Learning components, techniques, and resources as part of the AI Expert Roadmap. It covers fundamental concepts, learning methods, algorithms, use cases, and tools. For more advanced neural network approaches, see [Deep Learning](#3.4).

## Introduction to Machine Learning

Machine Learning (ML) is a subset of artificial intelligence that focuses on the development of algorithms and statistical models that enable computers to perform specific tasks without explicit instructions, relying instead on patterns and inference from data. ML forms a bridge between traditional programming and deep learning approaches, providing a rich set of techniques for prediction, classification, clustering, and more.

```mermaid
flowchart TD
    subgraph "AI Specializations"
        DS["Data Science"] --> ML["Machine Learning"]
        ML --> DL["Deep Learning"]
        DE["Data Engineering"] --> BD["Big Data"]
    end
    
    subgraph "Machine Learning Components"
        ML --- Concepts["Concepts & Foundations"] 
        ML --- Methods["Learning Methods"]
        ML --- UseCases["Use Cases"]
        ML --- Tools["Tools & Libraries"]
    end
```

Sources: [images/machine_learning.xml:8-21]()

## General Concepts and Fundamentals

### Data and Variables

Machine learning begins with data, which comes in various forms depending on the problem domain. Understanding the types of variables is crucial for proper data preprocessing and algorithm selection.

```mermaid
flowchart TD
    Data["Data Input"] --> Variables["Variable Types"]
    Variables --> Cat["Categorical Variables"]
    Variables --> Ord["Ordinal Variables"]
    Variables --> Num["Numerical Variables"]
    
    Cat --> Preprocessing["Data Preprocessing"]
    Ord --> Preprocessing
    Num --> Preprocessing
    
    Preprocessing --> Algorithms["ML Algorithms"]
```

Machine learning data typically consists of these variable types:

| Variable Type | Description | Examples | Handling Techniques |
|---------------|-------------|----------|---------------------|
| Categorical | Discrete, non-ordered values | Colors, gender, product categories | One-hot encoding, label encoding |
| Ordinal | Discrete, ordered values | Education levels, satisfaction ratings | Integer encoding with ordering |
| Numerical | Continuous values | Age, price, temperature | Normalization, standardization |

Sources: [images/machine_learning.xml:30-65]()

### Learning Principles

Machine learning depends on several core principles that govern how models learn from data and evaluate performance.

#### Cost Functions and Gradient Descent

Cost functions (or loss functions) measure how well a model performs by calculating the difference between predicted values and actual values. Gradient descent is an optimization algorithm used to minimize this cost by iteratively adjusting model parameters.

#### Overfitting and Underfitting

Overfitting occurs when a model learns the training data too well, including its noise and outliers, leading to poor generalization. Underfitting happens when a model is too simple to capture underlying patterns in the data.

```mermaid
flowchart LR
    subgraph "Model Complexity Trade-off"
        Underfitting["Underfitting\nHigh Bias\nLow Variance"] --> Optimal["Optimal Model\nBalance"] --> Overfitting["Overfitting\nLow Bias\nHigh Variance"]
    end
    
    subgraph "Performance"
        TrainErr["Training Error"] --- TestErr["Test Error"]
    end
    
    Underfitting --> HighTrainErr["High Training Error"]
    Optimal --> BalancedErr["Balanced Error"]
    Overfitting --> LowTrainHighTest["Low Training Error\nHigh Test Error"]
```

#### Training, Validation, and Test Sets

Data is typically split into:
- Training set: Used to train the model (70-80% of data)
- Validation set: Used to tune hyperparameters and evaluate during training (10-15%)
- Test set: Used only for final evaluation (10-15%)

#### Evaluation Metrics

Common metrics for evaluating machine learning models:

| Metric | Use Case | Formula |
|--------|----------|---------|
| Precision | Classification (minimize false positives) | TP/(TP+FP) |
| Recall | Classification (minimize false negatives) | TP/(TP+FN) |
| F1 Score | Classification (balanced precision/recall) | 2*(Precision*Recall)/(Precision+Recall) |
| Accuracy | Classification (balanced classes) | (TP+TN)/(TP+TN+FP+FN) |
| RMSE | Regression | √(Σ(actual-predicted)²/n) |
| MAE | Regression | Σ\|actual-predicted\|/n |
| R² | Regression | 1 - (unexplained variance/total variance) |
| Lift | Marketing/Recommendation | Response rate with model/response rate without model |

#### Bias and Variance

- Bias: Error from oversimplified assumptions in the learning algorithm
- Variance: Error from sensitivity to small fluctuations in the training set

Sources: [images/machine_learning.xml:66-96]()

## Machine Learning Methods

Machine learning methods are typically categorized based on how the algorithm learns from data:

```mermaid
flowchart TD
    ML["Machine Learning Methods"] --> SL["Supervised Learning"]
    ML --> UL["Unsupervised Learning"]
    ML --> EL["Ensemble Learning"]
    ML --> RL["Reinforcement Learning"]
    
    SL --> Regression["Regression"]
    SL --> Classification["Classification"]
    
    UL --> Clustering["Clustering"]
    UL --> ARL["Association Rule Learning"]
    UL --> DR["Dimensionality Reduction"]
    
    EL --> Boosting["Boosting"]
    EL --> Bagging["Bagging"]
    EL --> Stacking["Stacking"]
```

Sources: [images/machine_learning.xml:97-123]()

### Supervised Learning

Supervised learning algorithms learn from labeled training data, making predictions or decisions based on that learning. The algorithm receives a set of inputs along with the corresponding correct outputs and learns by comparing its actual output with correct outputs to find errors.

#### Regression

Regression predicts continuous values, such as price, age, or temperature.

| Algorithm | Strengths | Limitations | Use Cases |
|-----------|-----------|-------------|-----------|
| Linear Regression | Simple, interpretable | Assumes linearity | Price prediction, trend analysis |
| Poisson Regression | Good for count data | Assumes equal mean and variance | Event frequency prediction |

Sources: [images/machine_learning.xml:127-177]()

#### Classification

Classification predicts discrete class labels or categories.

| Algorithm | Strengths | Limitations | Use Cases |
|-----------|-----------|-------------|-----------|
| Decision Trees | Interpretable, handles mixed data types | Can overfit, unstable | Customer segmentation, diagnosis |
| Naïve Bayes | Fast, works well with high dimensions | Assumes feature independence | Spam detection, sentiment analysis |
| K-Nearest Neighbor | Simple, no training phase | Computationally expensive for large datasets | Recommendation systems, pattern recognition |
| Logistic Regression | Probabilistic, interpretable | Limited to linear boundaries | Credit scoring, medical diagnosis |
| Support Vector Machines | Effective in high dimensions | Sensitive to parameter tuning | Image classification, text categorization |
| Gaussian Mixture Models | Flexible, probabilistic | Sensitive to initialization | Anomaly detection, clustering |

Sources: [images/machine_learning.xml:129-522]()

### Unsupervised Learning

Unsupervised learning algorithms learn from unlabeled data, finding hidden patterns or intrinsic structures.

#### Clustering

Clustering groups similar data points together based on their features.

| Algorithm | Approach | Strengths | Limitations |
|-----------|----------|-----------|-------------|
| K-Means | Centroid-based | Fast, simple | Requires number of clusters in advance, sensitive to outliers |
| Hierarchical Clustering | Connectivity-based | No need to specify clusters in advance | Computationally intensive |
| DBSCAN | Density-based | Finds arbitrary shaped clusters, robust to outliers | Struggles with varying densities |
| Fuzzy C-Means | Soft clustering | Allows partial membership | Sensitive to initialization |
| Mean Shift | Mode-seeking | Automatically finds clusters | Computationally expensive |
| HDBSCAN | Enhanced density-based | Automatically determines clusters | Complex parameter tuning |
| OPTICS | Ordering points | Handles variable density | Computationally intensive |

Sources: [images/machine_learning.xml:213-511]()

#### Association Rule Learning

Association rule learning discovers interesting relations between variables in large databases.

| Algorithm | Approach | Use Cases |
|-----------|----------|-----------|
| Apriori | Frequent itemset mining | Market basket analysis, recommendation systems |
| ECLAT | Equivalence class transformation | Transaction database analysis |
| FP-Growth | Frequent pattern tree | Web usage mining, trend analysis |

Sources: [images/machine_learning.xml:226-433]()

#### Dimensionality Reduction

Dimensionality reduction techniques reduce the number of input variables in a dataset.

| Algorithm | Approach | Use Cases |
|-----------|----------|-----------|
| Principal Component Analysis (PCA) | Linear transformation | Feature extraction, data visualization |
| Random Projection | Random matrix multiplication | Text classification, image processing |
| Non-negative Matrix Factorization (NMF) | Matrix decomposition | Text mining, image analysis |
| t-SNE | Probability-based embedding | Data visualization, high-dimensional data exploration |
| UMAP | Manifold learning | Dimensionality reduction for visualization |

Sources: [images/machine_learning.xml:245-473]()

### Ensemble Learning

Ensemble methods combine multiple learning algorithms to obtain better predictive performance.

```mermaid
flowchart LR
    subgraph "Ensemble Methods"
        direction TB
        Boosting["Boosting\n(Sequential Models)"] 
        Bagging["Bagging\n(Parallel Models)"]
        Stacking["Stacking\n(Meta-learner)"]
    end
    
    Boosting --> Models1["Multiple Weak\nLearners"]
    Bagging --> Models2["Bootstrap\nSampling"]
    Stacking --> Models3["Different Base\nLearners"]
    
    Models1 --> WeightedVote["Weighted\nVoting"]
    Models2 --> MajorityVote["Majority\nVoting"]
    Models3 --> MetaModel["Meta-model\nPrediction"]
```

| Method | Description | Examples |
|--------|-------------|----------|
| Boosting | Sequentially builds models, each correcting errors of previous ones | AdaBoost, Gradient Boosting, XGBoost |
| Bagging | Builds multiple models in parallel on different subsets | Random Forest, Extra Trees |
| Stacking | Uses outputs from multiple models as inputs to a meta-learner | Various combinations |

Sources: [images/machine_learning.xml:300-320]()

### Reinforcement Learning

Reinforcement learning involves an agent learning to make decisions by taking actions in an environment to maximize cumulative reward.

Key reinforcement learning approaches:
- Q-Learning: Table-based approach for learning optimal action-selection policy
- Deep Q Networks: Combines deep learning with Q-learning
- Policy Gradient Methods: Directly optimize the policy function
- Actor-Critic Methods: Combine value function approximation with policy optimization

Sources: [images/machine_learning.xml:322-333]()

## Common Use Cases

Machine learning applies to numerous domains and problem types:

```mermaid
flowchart TD
    ML["Machine Learning"] --> SA["Sentiment Analysis"]
    ML --> CF["Collaborative Filtering"]
    ML --> Tag["Tagging"]
    ML --> Pred["Prediction"]
    
    SA --> Applications1["Social Media Monitoring\nCustomer Feedback Analysis\nBrand Reputation Management"]
    CF --> Applications2["Recommendation Systems\nPersonalized Content\nProduct Suggestions"]
    Tag --> Applications3["Document Classification\nImage Annotation\nContent Organization"]
    Pred --> Applications4["Sales Forecasting\nRisk Assessment\nTrend Analysis"]
```

### Sentiment Analysis
Determines the emotional tone behind a text, particularly useful for understanding customer feedback, social media monitoring, and brand reputation management.

### Collaborative Filtering
Builds recommendation systems based on user preference patterns, widely used by streaming platforms, e-commerce sites, and content providers.

### Tagging
Automatically assigns relevant tags or categories to content like images, documents, or products, enabling better organization and searchability.

### Prediction
Forecasts future outcomes based on historical data, such as sales forecasting, risk assessment, or trend analysis.

Sources: [images/machine_learning.xml:334-351]()

## Tools and Libraries

Machine learning implementation typically relies on established libraries and frameworks:

### Core Machine Learning Libraries

| Library | Primary Use | Key Features |
|---------|-------------|-------------|
| scikit-learn | General ML algorithms | Comprehensive algorithms, consistent API, evaluation tools |
| spaCy | Natural Language Processing | Efficient text processing, pre-trained models, linguistic features |
| XGBoost | Gradient boosting | High performance, parallelized tree boosting |
| LightGBM | Gradient boosting | Fast training, handles large datasets, memory efficient |
| TensorFlow | Deep learning with ML support | End-to-end ML platform, production deployment tools |
| PyTorch | Deep learning with ML support | Dynamic computational graphs, intuitive debugging |

### Important Python Packages for Machine Learning

Beyond core ML libraries, a comprehensive ML workflow typically involves:
- NumPy: Numerical computing and array operations
- pandas: Data manipulation and analysis
- Matplotlib/Seaborn: Data visualization
- SciPy: Scientific computing algorithms
- Jupyter: Interactive development environment

Sources: [images/machine_learning.xml:361-377]()

## Relationship to Deep Learning

Machine learning provides the foundation for deep learning, which extends ML with neural networks containing multiple hidden layers for complex pattern recognition tasks.

```mermaid
flowchart TD
    ML["Machine Learning"] --> DL["Deep Learning"]
    
    ML --- MLAlgorithms["Traditional ML Algorithms\n- Decision Trees\n- SVMs\n- Random Forests\n- Gradient Boosting"]
    
    DL --- NNArchitectures["Neural Network Architectures\n- CNNs\n- RNNs\n- Transformers\n- GANs"]
    
    subgraph "Key Differences"
        FE["Feature Engineering\n(Manual in ML, Automatic in DL)"]
        Data["Data Requirements\n(Less in ML, More in DL)"]
        Interp["Interpretability\n(Higher in ML, Lower in DL)"]
        Compute["Computational Resources\n(Lower in ML, Higher in DL)"]
    end
```

For comprehensive coverage of deep learning concepts and techniques, see the [Deep Learning](#3.4) section of the roadmap.

Sources: [images/machine_learning.xml:367-376]()

---

# Page: Deep Learning

# Deep Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/deep_learning.svg](images/deep_learning.svg)
- [images/deep_learning.xml](images/deep_learning.xml)

</details>



This document provides a technical overview of the Deep Learning roadmap within the AI-Expert-Roadmap project. It details the structured learning path for specialists focusing on Deep Learning, covering foundational concepts, architectures, training methodologies, and tools. For general Machine Learning concepts, see the [Machine Learning](#3.3) roadmap.

## Purpose and Scope

The Deep Learning roadmap serves as a comprehensive navigation guide for technical practitioners seeking to develop expertise in neural network-based approaches to machine learning. It maps out a progression from fundamental concepts to advanced methodologies, highlighting key papers, architectures, techniques, and tools essential for professional development in this field.

Sources: [images/deep_learning.xml:11-13](), [images/deep_learning.svg:1-13]()

## Roadmap Structure

The Deep Learning roadmap is organized into six main sections that build upon each other in a logical progression:

```mermaid
graph TB
    DL["Deep Learning"]
    DL --> Papers["Research Papers"]
    DL --> NNFund["Neural Network Fundamentals"]
    DL --> Arch["Neural Network Architectures"]
    DL --> Train["Training Techniques"]
    DL --> Tools["Tools and Libraries"]
    DL --> AdvOpt["Advanced Optimization"]
```

Each section contains multiple topics that are interconnected, providing a comprehensive learning path from theoretical foundations to practical implementation and optimization.

Sources: [images/deep_learning.xml:8-23](), [images/deep_learning.svg:1-23]()

## Research Papers and Resources

The roadmap begins with essential research resources that provide theoretical foundations and state-of-the-art approaches.

```mermaid
graph TD
    Papers["Research Papers"]
    Papers --> DLPR["Deep Learning Papers Reading Roadmap"]
    Papers --> PWC["Papers with Code"]
    Papers --> SOTA["Papers with Code - State of the Art"]
    
    class DLPR,PWC,SOTA emphasize;
```

These resources are highlighted as critical starting points in the Deep Learning journey:

| Resource | Purpose |
|----------|---------|
| Deep Learning Papers Reading Roadmap | Structured guide to foundational research papers |
| Papers with Code | Repository of papers with implementation code |
| Papers with Code - State of the Art | Current best-performing methods across tasks |

Sources: [images/deep_learning.xml:24-35](), [images/deep_learning.svg:24-35]()

## Neural Network Fundamentals

Before diving into specific architectures, the roadmap emphasizes understanding core neural network concepts:

```mermaid
graph TD
    NNFund["Neural Network Fundamentals"]
    NNFund --> UNN["Understanding Neural Networks"]
    NNFund --> LF["Loss Functions"]
    NNFund --> AF["Activation Functions"]
    NNFund --> WI["Weight Initialization"]
    NNFund --> VGP["Vanishing/Exploding Gradient Problem"]
```

These fundamentals form the theoretical basis necessary to understand more complex deep learning concepts and troubleshoot common issues during model development.

Sources: [images/deep_learning.xml:45-165](), [images/deep_learning.svg:45-165]()

## Neural Network Architectures

The roadmap catalogs essential neural network architectures, from basic feedforward networks to advanced transformer models:

```mermaid
graph TD
    Arch["Neural Network Architectures"]
    Arch --> FNN["Feedforward Neural Network"]
    Arch --> AE["Autoencoder"]
    Arch --> CNN["Convolutional Neural Network (CNN)"]
    CNN --> Pooling["Pooling Operations"]
    Arch --> RNN["Recurrent Neural Network (RNN)"]
    RNN --> LSTM["Long Short-Term Memory"]
    RNN --> GRU["Gated Recurrent Unit"]
    Arch --> Trans["Transformer"]
    Trans --> Encoder["Encoder"]
    Trans --> Decoder["Decoder"]
    Trans --> Attn["Attention Mechanism"]
    Arch --> Siamese["Siamese Network"]
    Arch --> GAN["Generative Adversarial Network"]
    Arch --> ResConn["Residual Connections"]
    Arch --> NEAT["Evolving Architectures/NEAT"]
```

This comprehensive architecture section presents a progression from simpler to more complex models, with specialized variants for different data types and tasks.

Sources: [images/deep_learning.xml:58-219](), [images/deep_learning.svg:66-218]()

## Training Techniques

Effective training is crucial for deep learning success. The roadmap covers:

```mermaid
graph TD
    Train["Training Techniques"]
    Train --> Opt["Optimizers"]
    Opt --> SGD["Stochastic Gradient Descent"]
    Opt --> Mom["Momentum"]
    Opt --> Adam["Adam"]
    Opt --> AdaG["AdaGrad"]
    Opt --> AdaD["AdaDelta"]
    Opt --> Nadam["Nadam"]
    Opt --> RMS["RMSProp"]
    
    Train --> LRS["Learning Rate Schedule"]
    Train --> BN["Batch Normalization"]
    Train --> BSE["Batch Size Effects"]
    
    Train --> Reg["Regularization"]
    Reg --> ES["Early Stopping"]
    Reg --> DO["Dropout"]
    Reg --> PP["Parameter Penalties"]
    Reg --> DA["Data Augmentation"]
    Reg --> AT["Adversarial Training"]
    
    Train --> MTL["Multitask Learning"]
    Train --> TL["Transfer Learning"]
    Train --> CL["Curriculum Learning"]
```

This section provides a comprehensive overview of techniques to improve model convergence, generalization, and performance.

Sources: [images/deep_learning.xml:225-399](), [images/deep_learning.svg:225-399]()

## Tools and Libraries

The roadmap identifies essential tools and frameworks for implementing deep learning systems:

```mermaid
graph TD
    Tools["Tools and Libraries"]
    Tools --> TF["TensorFlow"]
    Tools --> PT["PyTorch"]
    Tools --> TB["TensorBoard"]
    Tools --> MLF["MLFlow"]
    Tools --> ADL["Awesome Deep Learning"]
    Tools --> HFT["Huggingface Transformers"]
```

These tools represent the current industry standards for deep learning research and production implementations.

Sources: [images/deep_learning.xml:80-166](), [images/deep_learning.svg:80-166]()

## Advanced Model Optimization

The final section covers advanced techniques for optimizing models for production:

| Technique | Purpose |
|-----------|---------|
| Distillation | Transferring knowledge from large to smaller models |
| Quantization | Reducing model precision to improve inference speed |
| Neural Architecture Search | Automated discovery of optimal architectures |

These techniques are crucial for deploying efficient deep learning models in resource-constrained environments.

Sources: [images/deep_learning.xml:416-433](), [images/deep_learning.svg:416-433]()

## Learning Progression

The recommended learning progression through the Deep Learning roadmap is:

```mermaid
flowchart TD
    A["1. Research Papers & Resources"] --> B["2. Neural Network Fundamentals"]
    B --> C["3. Basic Architectures\n(Feedforward, CNN, RNN)"]
    C --> D["4. Training Techniques\n(Optimizers, Regularization)"]
    D --> E["5. Advanced Architectures\n(Transformers, GANs)"]
    E --> F["6. Tools Implementation\n(TensorFlow, PyTorch)"]
    F --> G["7. Advanced Optimization\n(Distillation, Quantization, NAS)"]
```

Practitioners are encouraged to build a strong theoretical foundation before exploring advanced architectures and optimization techniques. The roadmap emphasizes learning by implementing concepts using standard libraries and frameworks.

Sources: [images/deep_learning.xml:2-466](), [images/deep_learning.svg:2-467]()

## Integration with Other Roadmaps

The Deep Learning roadmap builds upon concepts from the Machine Learning roadmap and serves as a specialization path:

```mermaid
graph TD
    Fund["Fundamentals"] --> DS["Data Science"]
    DS --> ML["Machine Learning"]
    ML --> DL["Deep Learning"]
    
    Fund --> DE["Data Engineering"]
    DE --> BDE["Big Data Engineering"]
```

Understanding the foundational concepts from the Machine Learning roadmap is a prerequisite for effectively navigating the Deep Learning specialization path.

Sources: [images/deep_learning.xml:11-23](), [images/deep_learning.svg:11-23]()

## Technical Implementation

The Deep Learning roadmap is implemented as an SVG visualization generated from an XML definition file. The XML file contains node definitions for each topic, with attributes for position, style, and hyperlinks to external resources. The SVG rendering is integrated into the VuePress-based website for the AI Expert Roadmap.

Sources: [images/deep_learning.xml:1-471](), [images/deep_learning.svg:1-467]()

---

# Page: Big Data Engineering

# Big Data Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/big_data_engineer.svg](images/big_data_engineer.svg)
- [images/big_data_engineer.xml](images/big_data_engineer.xml)

</details>



## Purpose and Scope

This document provides a technical overview of Big Data Engineering concepts, architectures, and tools. It covers the fundamental principles that underpin big data systems, the ecosystem of frameworks and tools used to build them, and best practices for implementation. This guide is intended for engineers and architects who need to design, build, and maintain systems that process and analyze large volumes of data.

For information about general data engineering concepts, see [Data Engineering](#3.4).

Sources: [images/big_data_engineer.svg:1-585]()

## Introduction to Big Data Engineering

Big Data Engineering focuses on building and maintaining systems that can handle the processing, storage, and analysis of data sets that are too large or complex for traditional data processing applications. A Big Data Engineer designs and constructs data pipelines that transform raw data into formats suitable for analysis, ensuring that the data is accessible, reliable, and can be processed efficiently at scale.

The field combines expertise across several domains:
- Distributed systems architecture
- Storage technologies
- Data processing frameworks
- Stream processing
- Database technologies
- Cloud infrastructure

Big Data Engineering solutions typically address challenges described by the "5 Vs":

| Dimension | Description |
|-----------|-------------|
| Volume | Handling extremely large amounts of data |
| Velocity | Processing data at high speeds, often in real-time |
| Variety | Managing different formats and types of data |
| Veracity | Ensuring data quality and accuracy |
| Value | Extracting meaningful insights from the data |

Sources: [images/big_data_engineer.svg:2-16]()

## Architectural Patterns and Best Practices

Big Data architectures typically follow several common patterns designed to handle large-scale data processing efficiently.

### Lambda Architecture

A popular architectural pattern that combines batch and stream processing methods.

```mermaid
flowchart TD
    subgraph "Lambda Architecture"
        D["Data Source"] --> B["Batch Layer"]
        D --> S["Speed Layer"]
        B --> BV["Batch Views"]
        S --> RV["Realtime Views"]
        BV --> SL["Serving Layer"]
        RV --> SL
        SL --> Q["Query Interface"]
    end
```

### Kappa Architecture

An alternative to Lambda that simplifies the architecture by treating all data as streams.

```mermaid
flowchart TD
    subgraph "Kappa Architecture"
        D["Data Source"] --> SP["Stream Processing"]
        SP --> RT["Real-time Storage"]
        RT --> SL["Serving Layer"]
        SL --> Q["Query Interface"]
    end
```

### Microservices for Big Data

Modular approach to big data system design, breaking functionality into specialized services.

```mermaid
flowchart TD
    subgraph "Microservices Architecture"
        I["Ingestion Services"] --> P["Processing Services"]
        P --> S["Storage Services"]
        P --> A["Analytics Services"]
        S --> A
        A --> V["Visualization Services"]
    end
```

Sources: [images/big_data_engineer.svg:29-32]()

## Key Principles

### Horizontal vs. Vertical Scaling

```mermaid
flowchart LR
    subgraph "Horizontal Scaling"
        N1["Node 1"] --- N2["Node 2"] --- N3["Node 3"] --- N4["Node n"]
    end
    
    subgraph "Vertical Scaling"
        S["Single Node"]
        CPU["CPU ++"]
        RAM["RAM ++"]
        Storage["Storage ++"]
        S --- CPU
        S --- RAM
        S --- Storage
    end
```

Horizontal scaling (scale-out) adds more machines to a distributed system, while vertical scaling (scale-up) adds more power (CPU, RAM) to existing machines. Big data systems typically rely on horizontal scaling to handle massive datasets across clusters of commodity hardware.

| Scaling Type | Advantages | Disadvantages |
|--------------|------------|---------------|
| Horizontal | - Nearly unlimited scalability<br>- Cost-effective with commodity hardware<br>- Better fault tolerance | - More complex networking<br>- Data consistency challenges<br>- Software must support distribution |
| Vertical | - Simpler implementation<br>- Better for smaller workloads<br>- Less network complexity | - Physical hardware limits<br>- Higher costs for high-end hardware<br>- Single point of failure risk |

Sources: [images/big_data_engineer.svg:39-42]()

### MapReduce

MapReduce is a programming model designed for processing and generating large datasets with a parallel, distributed algorithm on a cluster.

```mermaid
flowchart TD
    I["Input Data"] --> S["Split"]
    S --> M1["Map 1"]
    S --> M2["Map 2"]
    S --> M3["Map 3"]
    M1 --> SH["Shuffle & Sort"]
    M2 --> SH
    M3 --> SH
    SH --> R1["Reduce 1"]
    SH --> R2["Reduce 2"]
    R1 --> O["Output Data"]
    R2 --> O
```

The process consists of two main phases:
1. **Map**: Each worker node applies the map function to local data and writes the output to temporary storage
2. **Reduce**: Worker nodes retrieve the relevant partition of output from the map phase, process it, and produce the final output

MapReduce enables processing of vast amounts of data in parallel across many machines, handling machine failures automatically.

Sources: [images/big_data_engineer.svg:44-47]()

### Data Replication

Data replication creates and maintains multiple copies of the same data across different locations to improve reliability, fault-tolerance, and accessibility.

```mermaid
flowchart TD
    subgraph "Data Replication"
        O["Original Data"] --> R1["Replica 1"]
        O --> R2["Replica 2"]
        O --> R3["Replica 3"]
        
        subgraph "Benefits"
            F["Fault Tolerance"]
            A["Availability"]
            P["Performance"]
        end
    end
```

In Hadoop's HDFS, data blocks are typically replicated three times by default across different nodes and racks to ensure data is not lost due to hardware failures.

Sources: [images/big_data_engineer.svg:49-52]()

### HDFS Architecture: Name & Data Nodes

Hadoop Distributed File System (HDFS) consists of two types of nodes operating in a master-worker pattern:

```mermaid
flowchart TD
    C["Client"] --> NN["NameNode (Master)"]
    NN --> DN1["DataNode 1"]
    NN --> DN2["DataNode 2"]
    NN --> DN3["DataNode 3"]
    DN1 <--> DN2
    DN2 <--> DN3
    DN3 <--> DN1
    C -.-> DN1
    C -.-> DN2
    C -.-> DN3
    
    subgraph "NameNode Responsibilities"
        M["Metadata Management"]
        N["Namespace Operations"]
        R["Replication Management"]
    end
    
    subgraph "DataNode Responsibilities"
        S["Storage of Data Blocks"]
        H["Heartbeat & Block Report"]
        D["Data Transfer to Clients"]
    end
```

- **NameNode**: The master server that manages the file system namespace and regulates access to files
- **DataNodes**: Slave nodes that store the actual data blocks and handle read/write operations from clients

The NameNode maintains critical metadata including which files are in the cluster, where blocks are stored, and replication factors. If the NameNode fails, the entire file system becomes inaccessible, making it a potential single point of failure.

Sources: [images/big_data_engineer.svg:59-62]()

### Job & Task Tracker

In Hadoop's MapReduce implementation, the Job Tracker and Task Tracker components handle job scheduling and execution:

```mermaid
flowchart TD
    C["Client"] --> JT["JobTracker (Master)"]
    JT --> TT1["TaskTracker 1"]
    JT --> TT2["TaskTracker 2"]
    JT --> TT3["TaskTracker 3"]
    
    TT1 --> M1["Map Task"]
    TT1 --> R1["Reduce Task"]
    TT2 --> M2["Map Task"]
    TT2 --> R2["Reduce Task"]
    TT3 --> M3["Map Task"]
    TT3 --> R3["Reduce Task"]
    
    subgraph "JobTracker Functions"
        JS["Job Scheduling"]
        RM["Resource Management"]
        MT["Monitoring Tasks"]
    end
    
    subgraph "TaskTracker Functions"
        TE["Task Execution"]
        SR["Status Reporting"]
        RF["Resource Monitoring"]
    end
```

- **JobTracker**: Central controller that manages all MapReduce jobs, assigns tasks to TaskTrackers, and monitors job progress
- **TaskTracker**: Runs on each worker node and is responsible for executing the tasks assigned by the JobTracker

This architecture has been replaced in newer Hadoop versions by YARN (Yet Another Resource Negotiator), which provides more flexible resource management and job scheduling.

Sources: [images/big_data_engineer.svg:54-57]()

## Big Data Tools Ecosystem

The big data landscape comprises a wide variety of tools and frameworks, each specialized for different aspects of the data pipeline.

```mermaid
flowchart TD
    subgraph "Big Data Ecosystem"
        direction TB
        
        subgraph "Data Processing"
            Hadoop["Hadoop"]
            Spark["Spark"]
            RAPIDS["RAPIDS"]
            Flink["Flink"]
            Dask["Dask"]
            Numba["Numba"]
        end
        
        subgraph "Data Ingestion"
            Flume["Flume"]
            Scribe["Scribe"]
            Sqoop["Sqoop"]
            Pig["Pig"]
        end
        
        subgraph "Storage & Databases"
            HDFS["HDFS"]
            Cassandra["Cassandra"]
            MongoDB["MongoDB"]
            Neo4j["Neo4j"]
            Hive["Hive"]
        end
        
        subgraph "Streaming & Messaging"
            Kafka["Kafka"]
            KSQL["KSQL"]
            Storm["Storm"]
        end
        
        subgraph "Visualization & ML"
            ELK["Elastic Stack"]
            MLFlow["MLFlow"]
            ONNX["ONNX"]
            OpenVINO["OpenVINO"]
        end
        
        subgraph "Orchestration"
            ZooKeeper["ZooKeeper"]
            Kubernetes["Kubernetes"]
        end
    end
```

Sources: [images/big_data_engineer.svg:70-157]()

### Data Processing Frameworks

#### Hadoop

Hadoop is a framework for distributed storage and processing of large data sets across clusters of computers using simple programming models.

```mermaid
flowchart TD
    subgraph "Hadoop Core Components"
        HDFS["HDFS: Storage Layer"]
        MR["MapReduce: Processing"]
        YARN["YARN: Resource Management"]
    end
    
    subgraph "Hadoop Ecosystem"
        HDFS --> Hive["Hive: SQL Interface"]
        HDFS --> HBase["HBase: NoSQL Database"]
        MR --> Pig["Pig: Data Flow Scripting"]
        YARN --> Spark["Spark Integration"]
        YARN --> Tez["Tez: DAG Processing"]
    end
```

Key features:
- Distributed file system (HDFS) for reliable storage
- MapReduce programming model for parallel processing
- Handles machine failures at the application layer
- Scales horizontally by adding more commodity servers

Sources: [images/big_data_engineer.svg:74-77], [images/big_data_engineer.svg:87-90]()

#### Spark

Apache Spark is an in-memory data processing framework that provides speed, ease of use, and sophisticated analytics.

```mermaid
flowchart TD
    subgraph "Spark Core Architecture"
        Driver["Driver Program"] --> Executor1["Executor 1"]
        Driver --> Executor2["Executor 2"]
        Driver --> Executor3["Executor 3"]
        
        Executor1 --> Task1["Tasks"]
        Executor2 --> Task2["Tasks"]
        Executor3 --> Task3["Tasks"]
    end
    
    subgraph "Spark Ecosystem"
        Core["Spark Core"]
        SQL["Spark SQL"]
        Streaming["Spark Streaming"]
        MLlib["MLlib (Machine Learning)"]
        GraphX["GraphX (Graph Processing)"]
        
        Core --> SQL
        Core --> Streaming
        Core --> MLlib
        Core --> GraphX
    end
```

Key features:
- In-memory computation for faster processing
- Lazy evaluation and optimized execution plans
- Support for various data sources and formats
- Unified framework for batch, streaming, and interactive analytics
- Rich APIs in Java, Scala, Python, and R

Sources: [images/big_data_engineer.svg:79-82]()

#### RAPIDS

RAPIDS is a suite of software libraries for executing end-to-end data science and analytics pipelines entirely on GPUs.

```mermaid
flowchart LR
    subgraph "RAPIDS Architecture"
        Data["Data Source"] --> cuDF["cuDF: GPU DataFrame"]
        cuDF --> cuML["cuML: Machine Learning"]
        cuDF --> cuGraph["cuGraph: Graph Analytics"]
        cuDF --> cuXFilter["cuXFilter: SQL"]
    end
    
    subgraph "Integration Points"
        cuDF <--> Spark["Spark"]
        cuDF <--> Dask["Dask"]
        cuDF <--> Arrow["Apache Arrow"]
    end
```

Key features:
- GPU-accelerated computing for data processing and ML
- Built on CUDA for Nvidia GPUs
- API similar to pandas for easy adoption
- Integration with existing data science workflows

Sources: [images/big_data_engineer.svg:116-118]()

#### Other Processing Tools

- **Flink**: Open-source stream processing framework with precise control over state and time
- **Dask**: Flexible library for parallel computing in Python that integrates with existing Python packages
- **Numba**: JIT compiler that translates Python and NumPy code into optimized machine code

Sources: [images/big_data_engineer.svg:140-144], [images/big_data_engineer.svg:298-305]()

### Data Ingestion Tools

```mermaid
flowchart LR
    subgraph "Data Ingestion Flow"
        Sources["Data Sources"] --> Ingestion["Ingestion Tools"]
        Ingestion --> Storage["Storage Systems"]
    end
    
    subgraph "Ingestion Tools"
        Sqoop["Sqoop: RDBMS Import"]
        Flume["Flume: Log Collection"]
        Pig["Pig: ETL Scripts"]
        Scribe["Scribe: Log Aggregation"]
    end
```

- **Flume**: Distributed system for collecting, aggregating, and moving large amounts of log data
- **Sqoop**: Tool designed for efficiently transferring bulk data between structured datastores and Hadoop
- **Pig**: Platform for analyzing large data sets using a high-level language (Pig Latin) for expressing data analysis programs

Sources: [images/big_data_engineer.svg:99-103], [images/big_data_engineer.svg:120-123]()

### Storage Solutions

#### HDFS (Hadoop Distributed File System)

```mermaid
flowchart TD
    subgraph "HDFS Architecture"
        Client["Client"] --> NameNode["NameNode"]
        NameNode --> DataNode1["DataNode 1"]
        NameNode --> DataNode2["DataNode 2"]
        NameNode --> DataNode3["DataNode 3"]
        Client -.-> DataNode1
        Client -.-> DataNode2
        Client -.-> DataNode3
    end
    
    subgraph "HDFS Features"
        FR["Fault Tolerance"]
        HS["Horizontal Scaling"]
        LD["Large Data Files"]
        SS["Sequential Access"]
    end
```

Key characteristics:
- Designed for storing very large files with streaming data access patterns
- Write-once, read-many semantics
- Block-based storage (typical block size: 128MB)
- Built-in replication for reliability

Sources: [images/big_data_engineer.svg:87-90]()

#### Hive

Apache Hive provides a SQL-like interface for querying data stored in Hadoop, effectively turning HDFS into a data warehouse.

```mermaid
flowchart TD
    subgraph "Hive Architecture"
        UI["User Interface"] --> Driver["Driver"]
        Driver --> Compiler["Compiler"]
        Compiler --> Optimizer["Optimizer"]
        Optimizer --> Executor["Executor"]
        Executor --> MR["MapReduce/Tez/Spark"]
        MR --> Storage["HDFS/HBase/etc."]
    end
    
    subgraph "Hive Components"
        MD["Metastore"]
        QL["HiveQL"]
        SR["SerDe (Serialization/Deserialization)"]
    end
```

Key features:
- HiveQL query language (SQL-like)
- Schema on read capability
- Support for various file formats
- Partition and bucketing for query optimization
- UDFs (User Defined Functions) for extensibility

Sources: [images/big_data_engineer.svg:125-128]()

### Streaming and Real-time Processing

#### Kafka & KSQL

```mermaid
flowchart TD
    subgraph "Kafka Architecture"
        Producers["Producers"] --> Brokers["Kafka Brokers"]
        Brokers --> Consumers["Consumers"]
        ZK["ZooKeeper"] --- Brokers
    end
    
    subgraph "KSQL"
        KS["KSQL Server"] --> KE["KSQL Engine"]
        KE --> KT["Kafka Topics"]
        KE --> KQ["Continuous Queries"]
    end
```

- **Kafka**: Distributed streaming platform for building real-time data pipelines and streaming applications
- **KSQL**: Streaming SQL engine for Apache Kafka, enabling real-time data processing with SQL-like syntax

Sources: [images/big_data_engineer.svg:150-153]()

#### Storm

Apache Storm is a free and open source distributed real-time computation system, making it easy to process unbounded streams of data.

```mermaid
flowchart TD
    subgraph "Storm Architecture"
        Spouts["Spouts (Data Sources)"] --> Bolts1["Bolts (Processing)"]
        Bolts1 --> Bolts2["Bolts (Processing)"]
        Bolts2 --> Sink["Sink (Output)"]
    end
    
    subgraph "Storm Cluster"
        Nimbus["Nimbus (Master)"]
        Supervisor1["Supervisor 1"]
        Supervisor2["Supervisor 2"]
        ZK["ZooKeeper"]
        
        Nimbus <--> ZK
        ZK <--> Supervisor1
        ZK <--> Supervisor2
    end
```

Key features:
- Processing millions of tuples per second per node
- Guaranteed message processing
- Easy to operate and deploy
- Works with any programming language

Sources: [images/big_data_engineer.svg:160-164]()

### Analytics and Visualization

#### Elastic (ELK) Stack

The Elastic Stack (formerly ELK) is a set of open source tools for searching, analyzing, and visualizing data in real time.

```mermaid
flowchart LR
    subgraph "Elastic Stack"
        L["Logstash: Data Collection"] --> E["Elasticsearch: Search & Analytics"]
        E --> K["Kibana: Visualization"]
        B["Beats: Lightweight Data Shippers"] --> L
    end
```

Used for log collection, search, analysis, and visualization in real-time, the ELK stack components work together to ingest data from multiple sources, search and analyze that data, and visualize it in dashboards.

Sources: [images/big_data_engineer.svg:130-133], [images/big_data_engineer.svg:171-176]()

#### MLFlow

MLflow is an open source platform for managing the end-to-end machine learning lifecycle.

```mermaid
flowchart TD
    subgraph "MLflow Components"
        T["MLflow Tracking"] 
        P["MLflow Projects"]
        M["MLflow Models"]
        R["MLflow Registry"]
    end
    
    subgraph "ML Lifecycle"
        E["Experimentation"] --> D["Deployment"]
        D --> M["Monitoring"]
        M --> E
    end
```

Key components:
- Tracking: Record and query experiments (parameters, code versions, metrics, artifacts)
- Projects: Package code in a reusable and reproducible form
- Models: Deploy models in diverse serving environments
- Registry: Store, annotate, and manage models in a central repository

Sources: [images/big_data_engineer.svg:145-148]()

## Database Technologies for Big Data

Big data systems often require specialized database technologies beyond traditional relational databases.

```mermaid
flowchart TD
    subgraph "NoSQL Database Types"
        KV["Key-Value Stores"]
        Doc["Document Stores"]
        Col["Column-Family Stores"]
        Graph["Graph Databases"]
    end
    
    subgraph "Key Technologies"
        Cassandra["Cassandra: Column Store"]
        MongoDB["MongoDB: Document Store"]
        Neo4j["Neo4j: Graph Database"]
        Redis["Redis: Key-Value Store"]
        HBase["HBase: Column Store"]
    end
    
    KV --- Redis
    Doc --- MongoDB
    Col --- Cassandra
    Col --- HBase
    Graph --- Neo4j
```

### Cassandra

Apache Cassandra is a distributed NoSQL database designed for high scalability and high availability without compromising performance.

Key features:
- Masterless ring architecture
- Linear scalability
- Tunable consistency
- Multi-datacenter replication
- CQL (Cassandra Query Language)

### MongoDB

MongoDB is a document-oriented database that stores data in flexible, JSON-like documents.

Key features:
- Document data model for flexible schema
- Distributed architecture for horizontal scaling
- ACID transactions
- Comprehensive query capability
- Built-in aggregation framework

### Neo4j

Neo4j is a graph database management system designed for storing and querying highly connected data.

Key features:
- Native graph storage and processing
- Cypher query language
- ACID transactions
- High availability cluster architecture
- Causal clustering for scale and reliability

Sources: [images/big_data_engineer.svg:155-158], [images/big_data_engineer.svg:177-186]()

## Scalability in Big Data Systems

Scalability is a critical aspect of big data engineering, as systems must be able to handle increasing data volumes, user loads, and processing requirements.

```mermaid
flowchart TD
    subgraph "Scalability Dimensions"
        VS["Vertical Scaling (Scale Up)"]
        HS["Horizontal Scaling (Scale Out)"]
    end
    
    subgraph "Enabling Technologies"
        Sharding["Data Sharding"]
        Partitioning["Partitioning"]
        Replication["Replication"]
        Load["Load Balancing"]
        Containerization["Containerization"]
        Orchestration["Orchestration"]
    end
    
    Sharding --> HS
    Partitioning --> HS
    Replication --> HS
    Load --> HS
    Containerization --> Orchestration
```

### Key Scalability Components

#### ZooKeeper

Apache ZooKeeper is a centralized service for maintaining configuration information, naming, providing distributed synchronization, and providing group services.

```mermaid
flowchart TD
    subgraph "ZooKeeper Ensemble"
        L["Leader"]
        F1["Follower 1"]
        F2["Follower 2"]
        F3["Follower 3"]
        F4["Follower 4"]
        
        L <--> F1
        L <--> F2
        L <--> F3
        L <--> F4
    end
    
    subgraph "Distributed Applications"
        A1["Application 1"] --> L
        A1 --> F1
        A2["Application 2"] --> F2
        A3["Application 3"] --> F3
    end
```

ZooKeeper provides coordination services for distributed applications, including configuration management, distributed synchronization, and naming registry.

#### Kubernetes

Kubernetes is an open-source platform for automating the deployment, scaling, and management of containerized applications.

```mermaid
flowchart TD
    subgraph "Kubernetes Architecture"
        API["API Server"] <--> ETCD["etcd (Key-Value Store)"]
        API <--> SCH["Scheduler"]
        API <--> CM["Controller Manager"]
        
        API --> N1["Node 1"]
        API --> N2["Node 2"]
        API --> N3["Node 3"]
        
        subgraph "Node Components"
            Kubelet["Kubelet"]
            KProxy["Kube-Proxy"]
            CRT["Container Runtime"]
            Pod1["Pod 1"]
            Pod2["Pod 2"]
        end
    end
```

Kubernetes helps with:
- Container orchestration
- Auto-scaling of applications
- Load balancing
- Service discovery
- Self-healing systems
- Automated rollouts and rollbacks

Sources: [images/big_data_engineer.svg:207-211], [images/big_data_engineer.svg:212-221]()

## Cloud Services for Big Data

Major cloud providers offer comprehensive services for big data processing, storage, and analysis.

```mermaid
flowchart LR
    subgraph "Cloud Big Data Services"
        subgraph "AWS"
            EMR["EMR: Hadoop/Spark"]
            Redshift["Redshift: Data Warehouse"]
            Kinesis["Kinesis: Streaming"]
            Glue["Glue: ETL"]
            SageMaker["SageMaker: ML"]
        end
        
        subgraph "Google Cloud"
            Dataproc["Dataproc: Hadoop/Spark"]
            BigQuery["BigQuery: Data Warehouse"]
            Dataflow["Dataflow: Stream/Batch"]
            DataLab["DataLab: Analysis"]
            MLGCP["ML Engine"]
        end
        
        subgraph "Azure"
            HDI["HDInsight: Hadoop"]
            Synapse["Synapse Analytics"]
            EventHubs["Event Hubs: Streaming"]
            DataFactory["Data Factory: ETL"]
            MLStudio["ML Studio"]
        end
    end
```

### AWS SageMaker

Amazon SageMaker is a fully managed service that provides developers and data scientists with the ability to build, train, and deploy machine learning models quickly.

Key features:
- Integrated Jupyter notebooks
- Built-in algorithms and frameworks
- One-click training and deployment
- Automatic model tuning
- Managed spot training for cost optimization

### Google ML Engine

Google Cloud ML Engine is a managed service that enables developers and data scientists to build and run superior machine learning models in production.

Key features:
- Training and prediction at scale
- Hyperparameter tuning
- Integration with TensorFlow and other frameworks
- Distributed training
- Managed notebooks (AI Platform Notebooks)

### Microsoft Azure Machine Learning Studio

Azure Machine Learning Studio is a GUI-based integrated development environment for constructing and operationalizing machine learning workflow.

Key features:
- Drag-and-drop interface for model creation
- Built-in modules for data preparation and model training
- Model deployment as web services
- Experiment tracking and management
- Integration with other Azure services

Sources: [images/big_data_engineer.svg:234-237], [images/big_data_engineer.svg:239-253]()

## Best Practices and Resources

For engineers and architects working with big data systems, following best practices can help ensure successful implementation and operation.

### Design Considerations

- **Start with clear requirements**: Understand data volumes, velocity, and processing needs
- **Choose appropriate technologies**: Select the right tools for specific use cases
- **Plan for scalability from the start**: Design systems to grow with data and user needs
- **Implement data governance**: Establish policies for data quality, security, and lifecycle
- **Build for fault tolerance**: Assume failures will occur and design accordingly

### Useful Resources

- [Awesome Big Data List](https://github.com/onurakpolat/awesome-bigdata): Curated list of big data frameworks, resources, and tools
- [Awesome Production Machine Learning](https://github.com/EthicalML/awesome-production-machine-learning): List of tools for deploying ML in production

Sources: [images/big_data_engineer.svg:69-73], [images/big_data_engineer.svg:292-295]()

## Conclusion

Big Data Engineering is a continuously evolving field that combines distributed systems knowledge with specialized tools and frameworks to build scalable data processing systems. The key to success in this domain is understanding the fundamental principles of distributed computing while staying current with the rapidly developing ecosystem of tools and technologies.

Engineers should focus on gaining expertise in core technologies like Hadoop, Spark, and Kafka while also developing a solid understanding of cloud-based big data services that increasingly power enterprise data platforms.

Sources: [images/big_data_engineer.svg:284-291]()

---

# Page: Development Guide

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

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vuepress/config.js](.vuepress/config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides instructions for setting up and running the AI Expert Roadmap project in a local development environment. For contribution guidelines, please refer to [Contributing Guidelines](#4.2).

## Overview

The AI Expert Roadmap is built with VuePress, a Vue-powered static site generator. The local development workflow involves cloning the repository, installing dependencies, and using npm scripts to run, build, and export the project.

```mermaid
flowchart LR
    clone["Git Clone"] --> install["npm install"]
    install --> start["npm start"]
    start --> browser["Browser Preview"]
    browser --> edit["Edit Content"]
    edit --> browser
    browser -.-> build["npm run build"]
    build -.-> export["npm run export"]
```

Sources: [package.json:5-9](), [.vuepress/config.js:3-7]()

## Prerequisites

To develop locally, you'll need:

- Node.js (v12 or higher)
- npm or yarn
- Git

## Installation

1. Clone the repository
```bash
git clone https://github.com/AMAI-GmbH/AI-Expert-Roadmap.git
cd AI-Expert-Roadmap
```

2. Install dependencies
```bash
npm install
# or
yarn install
```

Sources: [package.json:1-21]()

## Development Commands

The project defines the following npm scripts in `package.json`:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `npm start` | Run development server | `vuepress dev . --no-cache` |
| `npm run build` | Build static site | `vuepress build . --no-cache` |
| `npm run export` | Generate PDF export | `EXPORT_PDF=True && vuepress export && mv site.pdf ./public/roadmap/AI_Expert_Roadmap_2021.pdf` |

Sources: [package.json:5-9]()

### Local Development Server

Run the development server with:

```bash
npm start
```

This starts a VuePress development server with hot-reloading. The site will be available at http://localhost:8080/roadmap/ (the base URL is configured in [.vuepress/config.js:7]()).

Sources: [package.json:6](), [.vuepress/config.js:7]()

### Building the Static Site

Generate the static site with:

```bash
npm run build
```

This builds the static site into the `public/roadmap` directory as configured in [.vuepress/config.js:6]().

Sources: [package.json:7](), [.vuepress/config.js:6]()

### PDF Export

Generate a PDF version of the roadmap with:

```bash
npm run export
```

This command:
1. Sets the `EXPORT_PDF=True` environment variable
2. Runs the VuePress export command 
3. Moves the generated PDF to `./public/roadmap/AI_Expert_Roadmap_2021.pdf`

Sources: [package.json:8](), [.vuepress/config.js:28]()

## Project Structure and Development Environment

The following diagram illustrates the project components and their relationships in the development environment:

```mermaid
graph TD
    subgraph "Repository Structure"
        root["Repository Root"] --> package["package.json"]
        root --> vuepress[".vuepress/"]
        root --> content["Content Files (.md & .svg)"]
        
        vuepress --> config["config.js"]
        vuepress --> components["Vue Components"]
    end
    
    subgraph "Development Flow"
        npmScripts["npm Scripts"] --> vuepress_engine["VuePress Engine"]
        config --> vuepress_engine
        content --> vuepress_engine
        components --> vuepress_engine
        
        vuepress_engine --> devServer["Development Server"]
        vuepress_engine --> staticBuild["Static Build"]
        vuepress_engine --> pdfExport["PDF Export"]
    end
```

Sources: [package.json:1-21](), [.vuepress/config.js:1-165]()

### Key Configuration Files

#### VuePress Configuration (.vuepress/config.js)

The `.vuepress/config.js` file contains the following essential configurations:

- Site title and description [.vuepress/config.js:4-5]()
- Output directory (`public/roadmap`) [.vuepress/config.js:6]()
- Base URL (`/roadmap/`) [.vuepress/config.js:7]()
- GitHub repository configuration [.vuepress/config.js:9-13]()
- Navigation and sidebar setup [.vuepress/config.js:17-26]()
- PDF export configuration [.vuepress/config.js:28-33]()
- Custom markdown extensions for embedding SVGs [.vuepress/config.js:126-164]()

Sources: [.vuepress/config.js:1-165]()

## Build Process Workflow

The following diagram illustrates how content flows through the development, build, and export processes:

```mermaid
flowchart TD
    subgraph "Input"
        md["Markdown Files"] 
        svg["SVG Roadmaps"]
        config["VuePress Config"]
    end
    
    subgraph "Processing"
        devCommand["npm start"]
        buildCommand["npm run build"] 
        exportCommand["npm run export"]
        
        vuepressEngine["VuePress Engine"]
    end
    
    subgraph "Output"
        devServer["Development Server (localhost:8080/roadmap/)"]
        staticFiles["Static Files (public/roadmap/)"]
        pdfFile["AI_Expert_Roadmap_2021.pdf"]
    end
    
    md --> vuepressEngine
    svg --> vuepressEngine
    config --> vuepressEngine
    
    devCommand --> vuepressEngine
    buildCommand --> vuepressEngine
    exportCommand --> vuepressEngine
    
    vuepressEngine --> devServer
    vuepressEngine --> staticFiles
    vuepressEngine --> pdfFile
```

Sources: [package.json:5-9](), [.vuepress/config.js:6-7](), [.vuepress/config.js:28]()

### Development Mode

When running `npm start`:
1. VuePress loads configuration from `.vuepress/config.js`
2. Development server starts with hot-reloading enabled
3. Content changes are immediately visible in the browser

### Build Mode

When running `npm run build`:
1. VuePress processes all markdown and Vue components
2. Static HTML, CSS, and JavaScript files are generated
3. Output is written to the `public/roadmap/` directory

### Export Mode

When running `npm run export`:
1. The `EXPORT_PDF` environment variable is set to `True`
2. VuePress only processes `readme.md` as configured in [.vuepress/config.js:28]()
3. The Puppeteer browser automation tool generates a PDF
4. The PDF is saved as `AI_Expert_Roadmap_2021.pdf` in the `public/roadmap/` directory

Sources: [package.json:8](), [.vuepress/config.js:28-33]()

## Troubleshooting Common Issues

### PDF Export Issues

If you encounter problems with PDF export:

- Ensure you have the necessary dependencies for Puppeteer (the headless Chrome browser)
- The configuration uses special arguments to avoid sandbox issues: [.vuepress/config.js:30-32]()
```javascript
puppeteerLaunchOptions: {
  args: ['--no-sandbox', '--disable-setuid-sandbox']
}
```

### Development Server Issues

If the development server doesn't start correctly:

- Verify Node.js version (v12+ recommended)
- Check that all dependencies are installed correctly
- Look for port conflicts (default port is 8080)
- Try clearing the VuePress cache by removing `.vuepress/.temp` and `.vuepress/.cache` directories

Sources: [.vuepress/config.js:30-32](), [package.json:6]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [LICENSE](LICENSE)
- [readme.md](readme.md)

</details>



This document outlines the process and best practices for contributing to the AI Expert Roadmap project. It is intended for developers and content creators who wish to add to or improve the roadmap content, website functionality, or documentation. For information about setting up your local development environment, see [Local Development Setup](#4.1).

## Purpose and Scope

The AI Expert Roadmap is an open-source project that provides visual guides for AI career paths. Contributions from the community help keep content updated, improve usability, and expand coverage of AI topics. This document covers:

- The contribution workflow
- Types of contributions welcomed
- How to submit changes effectively
- Pull request guidelines
- Documentation standards

Sources: [readme.md:93-100]()

## Contribution Process Overview

The diagram below illustrates the general process for contributing to the AI Expert Roadmap project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Review Process"]
    I --> J["Merge to Main"]
    J --> K["CI/CD Deployment"]
    
    style A stroke-width:2px
    style K stroke-width:2px
```

Sources: [readme.md:93-100](), [.github/workflows/main.yml:7-10]()

## Types of Contributions

### Roadmap Content Updates

The core of the project consists of SVG roadmaps visualizing different AI career paths. Contributors can help by:

- Adding new technologies or resources
- Updating outdated information
- Improving roadmap organization and clarity
- Adding new career paths or specializations

```mermaid
graph TD
    subgraph "Roadmap Files"
        intro["Introduction SVG"]
        fundamentals["Fundamentals SVG"]
        ds["Data Science SVG"]
        ml["Machine Learning SVG"]
        dl["Deep Learning SVG"]
        de["Data Engineer SVG"]
        bde["Big Data Engineer SVG"]
    end
    
    subgraph "Contributing Actions"
        update["Update Existing Content"]
        add["Add New Technologies"]
        fix["Fix Errors/Outdated Info"]
        improve["Improve Organization"]
        new["Create New Roadmaps"]
    end
    
    update --> intro
    update --> fundamentals
    update --> ds
    update --> ml
    update --> dl
    update --> de
    update --> bde
    
    add --> intro
    add --> fundamentals
    add --> ds
    add --> ml
    add --> dl
    add --> de
    add --> bde
    
    fix --> intro
    fix --> fundamentals
    fix --> ds
    fix --> ml
    fix --> dl
    fix --> de
    fix --> bde
    
    improve --> intro
    improve --> fundamentals
    improve --> ds
    improve --> ml
    improve --> dl
    improve --> de
    improve --> bde
    
    new --- roadmaps["New SVG Roadmap"]
```

Sources: [readme.md:17-88]()

### Website Functionality

Contributors can help improve the VuePress-based website that presents the roadmaps:

- Adding new components or features
- Improving interactive elements
- Enhancing accessibility
- Optimizing performance

### Documentation

Contributions to documentation help newcomers understand the project better:

- Improving README
- Adding examples
- Creating tutorials
- Translating content

## How to Contribute

### 1. Fork and Clone the Repository

Start by forking the repository to your GitHub account, then clone it locally:

```bash
git clone https://github.com/YOUR-USERNAME/AI-Expert-Roadmap.git
cd AI-Expert-Roadmap
```

### 2. Create a Branch

Create a new branch for your contribution:

```bash
git checkout -b your-feature-branch
```

Use descriptive branch names that reflect the purpose of your changes (e.g., `update-ml-roadmap`, `fix-typos`, `add-nlp-resources`).

### 3. Make Your Changes

Update or add files according to your contribution goals. The project structure is organized as follows:

```mermaid
graph TD
    subgraph "Project Structure"
        readme["README.md"]
        images["images/ Directory"]
        github[".github/ Directory"]
        vuepress[".vuepress/ Directory"]
        package["package.json"]
    end
    
    images --> svg["SVG Roadmaps"]
    github --> workflows["GitHub Actions Workflows"]
    vuepress --> config["VuePress Configuration"]
    vuepress --> components["Vue Components"]
    
    subgraph "Contribution Targets"
        roadmaps["Roadmap Content"]
        code["Website Code"]
        docs["Documentation"]
        build["Build Process"]
    end
    
    svg --- roadmaps
    readme --- docs
    components --- code
    config --- code
    workflows --- build
    package --- build
```

Sources: [readme.md:4-88](), [.github/workflows/main.yml:1-52]()

### 4. Test Your Changes

Before submitting your contribution, ensure that your changes work as expected. Test the website locally by running:

```bash
npm install
npm run build
```

### 5. Submit a Pull Request

Push your changes to your fork and create a pull request to the main repository:

```bash
git push origin your-feature-branch
```

Then go to the original repository and create a pull request from your fork.

## Pull Request Guidelines

When submitting a pull request, please:

1. **Provide a clear description** of the changes and their purpose
2. **Reference any related issues** using the GitHub issue number (#123)
3. **Keep changes focused** - submit separate PRs for unrelated changes
4. **Update documentation** if your changes modify behavior
5. **Ensure CI passes** - the automated workflow should complete successfully

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Open: Ready for review
    Open --> Review: Reviewer assigned
    Review --> Changes: Requested changes
    Changes --> Review: Updated PR
    Review --> Approved: All reviewers approve
    Approved --> Merged: Maintainer merges
    Merged --> [*]
```

Sources: [readme.md:93-100](), [.github/workflows/main.yml:11-52]()

## Content Contribution Standards

When updating or adding roadmap content, please follow these guidelines:

1. **Accuracy**: Ensure information is technically accurate and up-to-date
2. **Clarity**: Use clear, concise language and logical organization
3. **Neutrality**: Present technologies objectively without bias
4. **Sourcing**: Include credible sources for specific claims when possible
5. **Consistency**: Follow the style and format of existing roadmaps

## Code Contribution Standards

For code contributions to the website or build process:

1. **Compatibility**: Ensure changes work across major browsers
2. **Performance**: Avoid unnecessary complexity or resource usage
3. **Maintainability**: Follow good coding practices and add comments where needed
4. **Accessibility**: Maintain or improve accessibility features

## Roadmap Content Format

The roadmaps are stored as SVG files in the `images/` directory. When updating them:

1. Maintain the same visual style as existing roadmaps
2. Keep the file size reasonable
3. Ensure text is readable at different zoom levels
4. Follow the node and connection patterns established in other roadmaps

## License and Attribution

By contributing to the AI Expert Roadmap project, you agree that your contributions will be licensed under the project's MIT license. All contributors will be acknowledged in the project documentation.

Sources: [LICENSE:1-22]()

## Getting Help

If you need assistance with your contribution:

1. Check existing issues to see if your question has been addressed
2. Open a new issue for specific questions
3. Reach out via email at hi@am.ai for more complex inquiries

## Deployment Process

After your contribution is merged, the CI/CD pipeline will automatically:

1. Build the VuePress site
2. Export PDF versions
3. Upload to Azure Blob Storage
4. Purge the CDN cache
5. Make your changes live on the website

```mermaid
flowchart LR
    merge["Merge to Main Branch"] --> actions["GitHub Actions"]
    actions --> build["Build VuePress Site"]
    build --> export["Export PDFs"]
    build --> upload["Upload to Azure Storage"]
    export --> upload
    upload --> purge["Purge CDN Cache"]
    purge --> live["Live on i.am.ai/roadmap"]
```

Sources: [.github/workflows/main.yml:10-52]()

## Conclusion

Contributions are essential to keeping the AI Expert Roadmap valuable and up-to-date. Whether you're fixing a typo, updating a technology description, or adding a new career path, your efforts help the community navigate the complex AI landscape. Thank you for considering contributing to this project!