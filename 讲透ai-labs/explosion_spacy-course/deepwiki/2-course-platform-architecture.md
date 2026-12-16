<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-course · page 2 Course Platform Architecture · fetched 2026-11-19 -->

# Course Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [gatsby-config.js](gatsby-config.js)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/components/exercise.js](src/components/exercise.js)
- [src/components/slides.js](src/components/slides.js)
- [src/pages/index.js](src/pages/index.js)
- [src/styles/exercise.module.sass](src/styles/exercise.module.sass)
- [src/styles/plyr.css](src/styles/plyr.css)
- [src/styles/slides.module.sass](src/styles/slides.module.sass)
- [src/templates/chapter.js](src/templates/chapter.js)
- [static/icon_slides.svg](static/icon_slides.svg)
- [static/icon_video.svg](static/icon_video.svg)
- [static/social.jpg](static/social.jpg)
- [theme.sass](theme.sass)

</details>



This document describes the technical architecture of the spaCy course platform, detailing how the frontend, backend, and content management systems work together to deliver an interactive learning experience. For information on the multilingual content organization, see [Multilingual Content System](#3), and for exercise validation details, see [Exercise System](#5).

## Overview

The spaCy course platform is a modern, interactive educational system designed to teach Natural Language Processing across multiple languages. The platform combines a static website built with Gatsby with an interactive code execution environment powered by Binder and Jupyter.

```mermaid
flowchart TD
    User["Student User (Browser)"] --> Frontend["Frontend (Gatsby)"]
    
    subgraph "Static Content Generation"
        Frontend --> ContentFiles["Markdown Content"]
        Frontend --> Slides["Interactive Slides"]
        Frontend --> Exercises["Exercise Components"]
    end
    
    subgraph "Interactive Execution"
        Exercises --> Juniper["Juniper Component"]
        Juniper --> Binder["Binder Service"]
        Binder --> Jupyter["Jupyter Kernel"]
        Jupyter --> Validation["Exercise Validation"]
    end
    
    ContentFiles --> MarkdownRender["Static HTML"]
    Slides --> RevealJS["Reveal.js Slides"]
    
    MarkdownRender --> WebDisplay["Web Display"]
    RevealJS --> WebDisplay
    Validation --> WebDisplay
```

Sources: [README.md:3-9](), [meta.json:8-13](), [package.json:6-42]()

## Core Architecture Components

The platform consists of three main technical components working together:

1. **Frontend**: A Gatsby-based static site that renders course content
2. **Code Execution**: Binder and Jupyter integration for running Python code
3. **Content Management**: Organized file structure for multilingual course materials

### Frontend Architecture

The frontend is built with Gatsby, a React-based static site generator. It converts Markdown content into interactive HTML pages and provides UI components for exercises and slides.

```mermaid
flowchart TD
    subgraph "Gatsby Frontend"
        GatsbyBuild["Gatsby Build Process"] --> StaticFiles["Static HTML/CSS/JS"]
        
        subgraph "React Components"
            CodeBlock["CodeBlock Component"] 
            Slides["Slides Component"]
            Exercise["Exercise Component"]
            Button["Button Component"]
        end
        
        subgraph "Content Processing"
            MarkdownTransform["Markdown Transformer"]
            RevealProcessor["Reveal.js Integration"]
            ContentContext["Content Context"]
        end
    end
    
    Markdown["Markdown Files"] --> MarkdownTransform
    SlidesMarkdown["Slides Markdown"] --> RevealProcessor
    
    MarkdownTransform --> Exercise
    RevealProcessor --> Slides
    CodeBlock --> Juniper["Juniper Integration"]
```

Sources: [gatsby-config.js:1-98](), [src/components/slides.js:1-233](), [src/components/exercise.js:1-80]()

The frontend uses React components to handle different types of content:

- **Exercise Component**: Wraps exercises with navigation and completion functionality
- **CodeBlock Component**: Provides interactive code editing and execution
- **Slides Component**: Renders Markdown-based slides with Reveal.js

### Code Execution System

The platform executes Python code through a connection to Binder, which provides temporary Jupyter kernels for each user session.

```mermaid
flowchart LR
    subgraph "Browser"
        CodeEditor["Code Editor (CodeMirror)"]
        JuniperClient["Juniper Client"]
        Results["Execution Results"]
    end
    
    subgraph "Binder Service"
        BinderInstance["Binder Container"]
        JupyterKernel["Jupyter Kernel"]
        PythonEnvironment["Python Environment"]
        spaCyLibrary["spaCy Libraries"]
    end
    
    CodeEditor --> |"User Code"| JuniperClient
    JuniperClient --> |"Execute Request"| BinderInstance
    BinderInstance --> JupyterKernel
    JupyterKernel --> PythonEnvironment
    PythonEnvironment --> spaCyLibrary
    JupyterKernel --> |"Execution Results"| Results
    
    TestTemplate["Test Template"] --> |"Validation Logic"| JupyterKernel
    UserSolution["User Solution"] --> |"Code to Test"| JupyterKernel
    TestCode["Test Cases"] --> |"Validation Rules"| JupyterKernel
```

Sources: [README.md:127-156](), [meta.json:6-14]()

The code execution system works as follows:

1. User enters Python code in the CodeMirror editor
2. The Juniper client sends the code to a Binder instance
3. Binder executes the code in a Jupyter kernel with access to spaCy
4. Results are returned to the browser and displayed
5. For exercises, the code is validated against test cases

The validation uses a template defined in `meta.json` that combines user code with test cases:

```
__solution__ = """${solution}"""
${solution}

${test}
try:
    test()
except AssertionError as e:
    __msg__.fail(e)
```

Each exercise corresponds to a `.py` file containing user code, a solution file, and a test file.

### Content Structure

The course content is organized in a hierarchical structure that supports multiple languages.

```mermaid
flowchart TD
    Root["Repository Root"] --> Chapters["chapters/"]
    Root --> Exercises["exercises/"]
    Root --> Locale["locale.json"]
    
    Chapters --> Languages1["en/, es/, de/, fr/, ja/, zh/, pt/"]
    Exercises --> Languages2["en/, es/, de/, fr/, ja/, zh/, pt/"]
    
    Languages1 --> ChapterFiles["Chapter Markdown Files"]
    Languages1 --> SlideFiles["Slide Markdown Files"]
    
    Languages2 --> ExerciseFiles["Exercise Python Files (.py)"]
    Languages2 --> SolutionFiles["Solution Files (solution_*.py)"]
    Languages2 --> TestFiles["Test Files (test_*.py)"]
    
    Locale --> UITranslations["UI Text Translations"]
```

Sources: [README.md:20-30](), [README.md:205-223]()

## Integration Flow

The following diagram illustrates how the components work together during a user session:

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Gatsby Frontend
    participant Juniper
    participant Binder
    participant Jupyter as Jupyter Kernel

    User->>Frontend: Visit course site
    Frontend->>User: Load static content
    User->>Frontend: Open exercise
    Frontend->>User: Display exercise & code editor
    
    User->>Frontend: Edit code
    User->>Frontend: Click "Run"
    Frontend->>Juniper: Send code execution request
    Juniper->>Binder: Forward code to Binder
    Binder->>Jupyter: Execute in Jupyter kernel
    
    alt Exercise with validation
        Jupyter->>Jupyter: Run user code + test
        Jupyter->>Binder: Return validation results
    else Simple code execution
        Jupyter->>Binder: Return execution output
    end
    
    Binder->>Juniper: Return results
    Juniper->>Frontend: Display results
    Frontend->>User: Show output/feedback
```

Sources: [README.md:127-187](), [src/components/slides.js:40-76]()

## Technology Stack

The course platform is built using the following technologies:

| Component | Technology | Description |
|-----------|------------|-------------|
| Frontend | Gatsby/React | Static site generation and UI components |
| Slide Rendering | Reveal.js | Interactive slide presentations |
| Code Editing | CodeMirror | In-browser code editor |
| Code Execution | Juniper.js | Interface to Jupyter kernels |
| Backend Execution | Binder | Containerized Python environment |
| Python Runtime | Jupyter | Interactive Python code execution |
| Styling | Sass | CSS preprocessing for theming |
| Video Integration | Plyr | Embedded video player |

Sources: [package.json:6-42](), [meta.json:1-15]()

## Frontend Component Architecture

The frontend uses React components to create the interactive elements of the course.

```mermaid
classDiagram
    class Layout {
        +Renders page structure
    }
    
    class ChapterTemplate {
        +Renders markdown content
        +Manages exercise state
    }
    
    class Exercise {
        +id: number
        +title: string
        +type: string
        +completed: boolean
        +setCompleted()
    }
    
    class CodeBlock {
        +id: string
        +source: string
        +solution: string
        +test: string
        +runCode()
        +showSolution()
    }
    
    class Slides {
        +source: string
        +start: string
        +end: string
        +renderSlides()
    }
    
    class Video {
        +id: string
        +start: number
        +end: number
        +playVideo()
    }
    
    ChapterTemplate --> Exercise: contains
    Exercise --> CodeBlock: contains
    Exercise --> Slides: contains
    Slides --> Video: contains
```

Sources: [src/templates/chapter.js:1-94](), [src/components/exercise.js:1-80](), [src/components/slides.js:1-233]()

## Configuration System

The platform uses configuration files to control its behavior:

1. **meta.json**: Core configuration for the course platform
2. **locale.json**: Translations for UI elements
3. **theme.sass**: Visual styling variables

The `meta.json` file defines important settings:

```json
{
    "siteUrl": "https://course.spacy.io",
    "juniper": {
        "repo": "explosion/spacy-course",
        "branch": "binder",
        "kernelType": "python3"
    },
    "testTemplate": "...",
    "theme": "#09a3d5"
}
```

The Juniper configuration points to the GitHub repository used for Binder, specifying which branch to use and the kernel type.

Sources: [meta.json:1-15](), [theme.sass:1-64]()

## Deployment Architecture

The site is deployed as a static site with dynamic code execution:

```mermaid
flowchart TD
    subgraph "Development"
        GatsbyDev["Gatsby Development"]
        ContentAuthoring["Content Authoring"]
        TestingFramework["Exercise Testing"]
    end
    
    subgraph "Build & Deploy"
        StaticBuild["Static Site Build"]
        NetlifyDeploy["Netlify Deployment"]
    end
    
    subgraph "Runtime Environment"
        StaticSite["Static Website"]
        BinderService["Binder Service"]
        GithubRepo["GitHub Repository"]
    end
    
    GatsbyDev --> StaticBuild
    ContentAuthoring --> StaticBuild
    TestingFramework --> GithubRepo
    
    StaticBuild --> NetlifyDeploy
    NetlifyDeploy --> StaticSite
    
    User["User/Student"] --> StaticSite
    StaticSite --> BinderService
    BinderService --> GithubRepo
```

Sources: [README.md:114-126](), [netlify.toml:1-9]()

The static content is hosted on Netlify, while the interactive code execution happens on Binder, which builds Docker containers from the GitHub repository.

## Summary

The spaCy course platform architecture combines a static Gatsby frontend with dynamic code execution through Binder and Jupyter. This approach provides:

1. Fast content delivery through pre-built static pages
2. Interactive learning through live code execution
3. Support for multiple languages through a structured content organization
4. Consistent validation of exercises through automated testing

The platform exemplifies a modern approach to educational content delivery, leveraging the benefits of static site generation while providing dynamic code execution capabilities.

Sources: [README.md:3-14](), [README.md:127-187]()

---

