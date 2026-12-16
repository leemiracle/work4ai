# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [locale.json](locale.json)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [src/components/home.js](src/components/home.js)
- [src/components/layout.js](src/components/layout.js)
- [src/components/seo.js](src/components/seo.js)
- [src/markdown.js](src/markdown.js)
- [src/styles/choice.module.sass](src/styles/choice.module.sass)
- [src/styles/index.sass](src/styles/index.sass)
- [src/styles/layout.module.sass](src/styles/layout.module.sass)
- [src/styles/typography.module.sass](src/styles/typography.module.sass)
- [static/logos.svg](static/logos.svg)
- [static/social.jpg](static/social.jpg)
- [static/social_es.jpg](static/social_es.jpg)
- [static/social_fr.jpg](static/social_fr.jpg)
- [static/social_ja.jpg](static/social_ja.jpg)
- [static/social_pt.jpg](static/social_pt.jpg)

</details>



The spaCy course repository (`spacy-course`) is an open-source educational platform that provides an interactive online course for learning the spaCy Natural Language Processing (NLP) library. It contains both the course content and the web framework that powers it. The course teaches users how to build advanced natural language understanding systems using both rule-based and machine learning approaches in spaCy, available in seven languages.

This overview provides a high-level understanding of the repository's purpose, architecture, components, and organization. For more detailed information about specific aspects, see the related wiki pages:

- For detailed course platform architecture, see [Course Platform Architecture](#2)
- For multilingual content system details, see [Multilingual Content System](#3)
- For information about the exercise system, see [Exercise System](#5)

Sources: [README.md:1-18]()

## High-Level Architecture

The spaCy course consists of four main interrelated systems: 

1. A content delivery system (Gatsby)
2. An exercise execution system (Juniper/Binder)
3. A multilingual content organization system
4. Integration with spaCy models and dependencies

### Platform Architecture Diagram

```mermaid
flowchart TD
    User["Student/User"] --> WebUI["Course Website"]
    
    subgraph "Content Delivery System"
        WebUI --> Gatsby["Gatsby Static Site"]
        Gatsby --> Slides["Slides/Presentations"]
        Gatsby --> Chapters["Markdown Chapters"]
        Gatsby --> Exercises["Interactive Exercises"]
    end
    
    subgraph "Exercise Execution System"
        Exercises --> CodeBlock["CodeBlock Component"]
        CodeBlock --> Juniper["Juniper Component"]
        Juniper --> Binder["Binder Service"]
        Binder --> JupyterKernel["Jupyter Kernel"]
    end
    
    subgraph "Content Organization"
        i18n["Internationalization"] --> Locale["locale.json"]
        Locale --> en["English Content"]
        Locale --> es["Spanish Content"]
        Locale --> de["German Content"]
        Locale --> fr["French Content"]
        Locale --> ja["Japanese Content"]
        Locale --> zh["Chinese Content"]
        Locale --> pt["Portuguese Content"]
    end
    
    subgraph "spaCy Models & Dependencies"
        JupyterKernel --> Requirements["requirements.txt"]
        Requirements --> spaCyCore["spaCy Core"]
        Requirements --> LanguageModels["Pre-trained Models"]
        LanguageModels --> en_models["en_core_web_sm/md"]
        LanguageModels --> es_models["es_core_news_sm/md"]
        LanguageModels --> de_models["de_core_news_sm"]
        LanguageModels --> fr_models["fr_core_news_sm/md"]
        LanguageModels --> ja_models["ja_core_news_sm/md"]
        LanguageModels --> zh_models["zh_core_web_sm/md"]
        LanguageModels --> pt_models["pt_core_news_sm/md"]
    end
```

Sources: 
- [README.md:1-18]()
- [meta.json:1-15]()
- [README.md:111-126]()

## Technical Implementation

The repository implements the course platform through a set of React components and a well-structured content organization system.

### Code Components and Content Organization

```mermaid
flowchart TD
    subgraph "Components Code"
        ReactComponents["React Components"] --> Layout["src/components/layout.js"]
        ReactComponents --> SEO["src/components/seo.js"]
        ReactComponents --> Exercise["Exercise Component"]
        ReactComponents --> CodeBlock["CodeBlock Component"]
        ReactComponents --> Slides["Slides Component"]
    end
    
    subgraph "File Organization"
        Root["Repository Root"] --> Chapters["/chapters/"]
        Root --> Exercises["/exercises/"]
        
        Chapters --> C_EN["/en/"]
        Chapters --> C_ES["/es/"]
        Chapters --> C_DE["/de/"]
        Chapters --> C_FR["/fr/"]
        Chapters --> C_JA["/ja/"]
        Chapters --> C_ZH["/zh/"]
        Chapters --> C_PT["/pt/"]
        
        Exercises --> E_EN["/en/"]
        Exercises --> E_ES["/es/"]
        Exercises --> E_DE["/de/"]
        Exercises --> E_FR["/fr/"]
        Exercises --> E_JA["/ja/"]
        Exercises --> E_ZH["/zh/"]
        Exercises --> E_PT["/pt/"]
        
        C_EN --> Chapter_md["Chapter Markdown Files"]
        C_EN --> Slides_md["Slide Markdown Files"]
        
        E_EN --> Ex_py["Exercise Python Files (exc_*)"]
        E_EN --> Sol_py["Solution Python Files (solution_*)"]
        E_EN --> Test_py["Test Python Files (test_*)"]
        
        Root --> Locale["locale.json"]
        Locale --> UIText["UI Text Translations"]
        Locale --> SiteMetadata["Site Metadata"]
    end
    
    Exercise -- "renders" --> Chapter_md
    CodeBlock -- "loads" --> Ex_py
    CodeBlock -- "validates with" --> Test_py
    CodeBlock -- "compares to" --> Sol_py
    Slides -- "renders" --> Slides_md
```

Sources:
- [README.md:206-223]()
- [src/components/layout.js:1-104]()
- [src/components/seo.js:1-94]()
- [src/components/home.js:1-66]()

## Multilingual Support

The course is available in seven languages, with translations of both the course content and the user interface. The UI text translations and site metadata are stored in `locale.json`.

| Language | Code | Text Examples | Examples Directory | Chapters Directory |
|----------|------|---------------|-------------------|-------------------|
| English | en | English | /exercises/en/ | /chapters/en/ |
| German | de | German | /exercises/de/ | /chapters/de/ |
| Spanish | es | Spanish | /exercises/es/ | /chapters/es/ |
| French | fr | French | /exercises/fr/ | /chapters/fr/ |
| Japanese | ja | Japanese | /exercises/ja/ | /chapters/ja/ |
| Chinese | zh | Chinese | /exercises/zh/ | /chapters/zh/ |
| Portuguese | pt | English | /exercises/pt/ | /chapters/pt/ |

Sources:
- [README.md:20-38]()
- [locale.json:1-319]()
- [src/components/layout.js:14-26]()
- [netlify.toml:1-9]()

## Exercise Execution System

The core feature of the platform is its ability to run spaCy code directly in the browser using Binder and Jupyter.

### Exercise Code Execution Flow

```mermaid
flowchart LR
    subgraph "Exercise Framework"
        UserCode["User writes code"] --> CodeBlockComponent["CodeBlock Component"]
        CodeBlockComponent --> JuniperComp["Juniper Component"]
        JuniperComp --> BinderSrv["Binder Service"]
        
        MetaJson["meta.json testTemplate"] --> CodeTemplate["Code Template System"]
        
        subgraph "Code Execution"
            BinderSrv --> JupyterKernel["Jupyter Kernel"]
            JupyterKernel --> CombinedCode["Combined Code"]
            CombinedCode --> ExecResult["Execution Result"]
            ExecResult --> UserFeedback["User Feedback"]
        end
    end
    
    subgraph "File System Integration"
        ExcFile["exercises/en/exc_01_02_01.py"] -- "provides initial code" --> UserCode
        SolutionFile["exercises/en/solution_01_02_01.py"] -- "reference solution" --> CodeTemplate
        TestFile["exercises/en/test_01_02_01.py"] -- "validation logic" --> CodeTemplate
        CodeTemplate -- "combines" --> CombinedCode
    end
```

When users write and submit code, the system:

1. Takes the user's code from the CodeBlock component
2. Combines it with test code using the template from `meta.json`
3. Sends it to a Jupyter kernel running on Binder
4. Executes the code and returns feedback to the user

The test template in `meta.json` follows this structure:
```python
from wasabi import msg
__msg__ = msg
__solution__ = """${solution}"""
${solution}

${test}
try:
    test()
except AssertionError as e:
    __msg__.fail(e)
```

Sources:
- [README.md:127-183]()
- [meta.json:6-7]()

## spaCy NLP Framework Teaching

The course teaches the spaCy NLP library's architecture and usage, covering core concepts like the processing pipeline, data structures, and both rule-based and machine learning approaches.

### spaCy Architecture Diagram

```mermaid
flowchart TD
    Text["Text Input"] --> NLP["nlp object"]
    NLP --> Doc["Doc Object"]
    
    subgraph "Pipeline Components"
        direction LR
        Doc --> Tokenizer["Tokenizer"]
        Tokenizer --> Tagger["Tagger"]
        Tagger --> Parser["Dependency Parser"]
        Parser --> NER["Named Entity Recognizer"]
        NER --> Custom["Custom Components"]
    end
    
    Doc --> Tokens["Tokens"]
    Doc --> Spans["Spans"]
    Doc --> Ents["Named Entities"]
    
    subgraph "Data Structures"
        Vocab["Vocabulary"] --- StringStore["String Store"]
        Tokens --> Vocab
        Spans --> Tokens
        Ents --> Spans
    end
    
    subgraph "Rule-Based Matching"
        Matcher["Matcher"] --> Doc
        PhraseMatcher["Phrase Matcher"] --> Doc
        Patterns["Token Patterns"] --> Matcher
        Phrases["Doc Patterns"] --> PhraseMatcher
    end
    
    subgraph "Training System"
        TrainingData["Training Data"] --> Config["config.cfg"]
        Config --> TrainCommand["spacy train"]
        TrainCommand --> TrainedModel["Trained Model"]
        TrainedModel --> NLP
    end
```

Sources:
- [README.md:3-10]()

## Development and Deployment

The repository includes tools for local development and testing:

- **Local Development**: Using Gatsby for frontend development
- **Docker Development**: Docker configuration for a consistent development environment
- **Automated Testing**: pytest-based testing to ensure exercise solutions work with validation tests
- **Deployment**: Netlify for hosting the static site

```mermaid
flowchart TD
    Developer["Developer"] -- "npm run dev" --> GatsbyDev["Gatsby Development Server"]
    Developer -- "make pytest" --> TestRunner["Automated Test Runner"]
    
    subgraph "Development Environment"
        GatsbyDev --> ReactComponents["React Components"]
        GatsbyDev --> MarkdownContent["Markdown Content"]
        DockerContainer["Docker Container"] -- "provides" --> ConsistentEnv["Consistent Environment"]
    end
    
    subgraph "Testing System"
        TestRunner --> TestGenerator["__tests__ Generator"]
        TestGenerator --> PyTest["pytest Framework"]
        PyTest --> TestResults["Test Results"]
    end
    
    subgraph "Deployment"
        GitRepo["GitHub Repository"] --> NetlifyBuild["Netlify Build"]
        NetlifyBuild --> StaticSite["Static Site"]
        StaticSite --> BinderService["Binder Service"]
        BinderService --> InteractiveExercises["Interactive Exercises"]
    end
```

Sources:
- [README.md:188-202]()
- [Makefile:15-45]()
- [docker/Dockerfile:1-34]()
- [netlify.toml:1-9]()

## Technology Stack

The spaCy course platform is built with the following technologies:

- **Frontend**: Gatsby, React
- **Code Execution**: Binder, Jupyter, Juniper
- **Content**: Markdown, Python
- **NLP**: spaCy and pre-trained language models
- **Styling**: Sass
- **Build Tools**: npm, Makefile, Docker

Sources:
- [README.md:6-10]()
- [package.json]()
- [src/styles/index.sass:1-231]()
- [src/styles/layout.module.sass:1-114]()
- [src/styles/typography.module.sass:1-64]()

The platform exemplifies a modern educational web application that combines static content with interactive code execution, providing a complete learning experience for understanding and applying the spaCy NLP library.

---

# Page: Course Platform Architecture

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

# Page: Interactive Code Execution

# Interactive Code Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [binder/requirements.txt](binder/requirements.txt)
- [docker/Dockerfile](docker/Dockerfile)
- [exercises/de/exc_01_09.py](exercises/de/exc_01_09.py)
- [exercises/de/solution_01_09.py](exercises/de/solution_01_09.py)
- [exercises/de/test_01_09.py](exercises/de/test_01_09.py)
- [exercises/de/test_03_06.py](exercises/de/test_03_06.py)
- [exercises/de/test_03_11.py](exercises/de/test_03_11.py)
- [exercises/de/test_general.py](exercises/de/test_general.py)
- [exercises/ja/test_03_11.py](exercises/ja/test_03_11.py)
- [gatsby-node.js](gatsby-node.js)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [src/components/code.js](src/components/code.js)
- [src/components/juniper.js](src/components/juniper.js)
- [src/styles/code.module.sass](src/styles/code.module.sass)
- [static/social.jpg](static/social.jpg)

</details>



This page details how the spaCy course platform executes user code through the integration of Juniper and Binder. The system enables students to write, run, and test Python code directly in the browser, providing an interactive learning experience without requiring local installation of spaCy or its dependencies.

## System Overview

The interactive code execution system uses a client-server architecture with the following key components:

```mermaid
flowchart TD
    User["User/Student"] --> CodeBlock["CodeBlock Component"]
    CodeBlock --> CodeEditor["Code Editor (CodeMirror)"]
    CodeBlock --> RunButton["Run Button"]
    CodeBlock --> SubmitButton["Submit Button"]
    
    CodeBlock --> Juniper["Juniper Component"]
    Juniper --> BinderService["Binder Service"]
    BinderService --> DockerContainer["Docker Container"]
    DockerContainer --> KernelExecution["Jupyter Kernel"]
    
    RunButton --> ExecuteCode["Execute Raw Code"]
    SubmitButton --> ExecuteWithTest["Execute Code + Tests"]
    
    ExecuteWithTest --> TestTemplating["Test Template Processing"]
    TestTemplating --> ValidationResults["Validation Results"]
    ValidationResults --> Feedback["User Feedback"]
    
    KernelExecution --> Dependencies["spaCy & Dependencies"]
    Dependencies --> LanguageModels["Pre-trained Models"]
```

Sources: [src/components/code.js:32-194](), [README.md:128-137](), [meta.json:8-14]()

## Client-Side Components

### CodeBlock Component

The `CodeBlock` React component serves as the main user interface for code execution. It:

1. Renders the code editor (using CodeMirror) with exercise code
2. Provides action buttons ("Run", "Submit", "Show Solution", "Reset")
3. Links user interactions to the Juniper component
4. Manages the solution and test files for validation

The component handles two primary actions:
- **Run**: Executes the code as-is to display results
- **Submit**: Combines the user's code with test files to validate the solution

```mermaid
classDiagram
    class CodeBlock {
        -state: {Juniper, showSolution, key}
        +handleShowSolution()
        +handleReset()
        +updateJuniper()
        +render()
    }
    
    class Juniper {
        -state: {content, kernel, renderers}
        +requestBinder(repo, branch, url)
        +requestKernel(settings)
        +execute(outputArea, code)
        +render()
    }
    
    CodeBlock --> Juniper: uses
    
    class CodeExecution {
        +runCode()
        +makeTest(template, testFile, solution, isCommand)
    }
    
    CodeBlock --> CodeExecution: implements
```

Sources: [src/components/code.js:32-67](), [src/components/code.js:139-162]()

### Code Editor Styling

The code editor is styled to clearly indicate input and output areas:

| Section | Description |
|---------|-------------|
| Input area | Shows the code editor with user-editable code |
| Output area | Displays execution results or test feedback |
| Command area | Special styling for shell commands (prefixed with `!`) |

Additional UI components include:
- "Show hints" button to provide assistance
- "Show solution" button to reveal the correct code
- "Reset" button to return to the original exercise state

Sources: [src/styles/code.module.sass:1-56]()

## Server-Side Execution

### Juniper Component

Juniper serves as the bridge between the browser and the Python execution environment. This component:

1. Connects to Binder to launch a Python environment
2. Manages the JupyterLab kernel for code execution
3. Formats and displays execution results in the output area

```javascript
// Key Juniper methods
requestBinder(repo, branch, url) // Connect to Binder
requestKernel(settings) // Start Python kernel
execute(outputArea, code) // Run code and show results
```

Sources: [src/components/juniper.js:118-149](), [src/components/juniper.js:217-273]()

### Binder Integration

The system uses [mybinder.org](https://mybinder.org) to provide Python environments with all required dependencies. When a user accesses the course:

1. A Docker container is launched with the dependencies specified in `binder/requirements.txt`
2. The container includes spaCy and pre-trained models for multiple languages
3. A JupyterLab kernel is started within the container
4. The Juniper component connects to this kernel for code execution

Configuration in `meta.json`:
```json
"juniper": {
    "repo": "explosion/spacy-course",
    "branch": "binder",
    "kernelType": "python3",
    "debug": false
}
```

Sources: [meta.json:8-14](), [binder/requirements.txt:1-21]()

## Testing and Validation System

When a user submits their solution, the system validates it using test files specific to each exercise.

### Test Template

The system combines user code with test code using a template defined in `meta.json`:

```python
from wasabi import msg
import warnings
from black import format_str, FileMode

warnings.filterwarnings('ignore', message=r'\[W033\]', category=UserWarning)
file_mode = FileMode()

def blacken(code):
    try:
        return format_str(code, mode=file_mode)
    except:
        return code

__msg__ = msg
__solution__ = blacken("""${solution}""")

${solution}

${test}

try:
    test()
except AssertionError as e:
    __msg__.fail(e)
```

This template:
1. Formats the user's code with Black
2. Stores it in the `__solution__` variable
3. Executes the user code
4. Runs the test function
5. Catches any assertion errors and displays them as feedback

Sources: [meta.json:6-7](), [README.md:137-167]()

### Test Files

Each exercise has a corresponding test file that validates the user's solution. For example:

```python
def test():
    assert "in doc.ents" in __solution__, "Iterierst du über die Entitäten?"
    assert (
        x_pro.text == "x pro"
    ), "Bist du dir sicher, dass x_pro die richtigen Tokens erfasst?"

    __msg__.good(
        "Super! Natürlich musst du das hier nicht immer von Hand machen. In der "
        "nächsten Lektion lernst du spaCys regelbasierten Matcher kennen, der "
        "dir dabei helfen kann, bestimmte Wörter und Ausdrücke im Text zu finden."
    )
```

Tests typically check for:
- Presence of specific code patterns using string matching
- Correctness of created objects and their attributes
- Adherence to exercise requirements

Sources: [exercises/de/test_01_09.py:1-12](), [exercises/de/test_03_06.py:1-26]()

## Code Execution Flow

The complete flow of code execution in the system:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CodeBlock as "CodeBlock Component"
    participant Juniper as "Juniper Component"
    participant Binder as "Binder Service"
    participant Kernel as "Jupyter Kernel"
    
    User->>CodeBlock: Write code in editor
    
    alt Run Code
        User->>CodeBlock: Click "Run"
        CodeBlock->>Juniper: runCode(userCode)
        
        alt First Execution
            Juniper->>Binder: requestBinder()
            Binder->>Juniper: Return connection settings
            Juniper->>Kernel: Connect to kernel
        end
        
        Juniper->>Kernel: Execute code
        Kernel->>Juniper: Return execution results
        Juniper->>CodeBlock: Display results in output area
    else Submit Solution
        User->>CodeBlock: Click "Submit"
        CodeBlock->>CodeBlock: makeTest(template, testFile, userCode)
        Note over CodeBlock: Combine user code with test code
        CodeBlock->>Juniper: runCode(combinedCode)
        Juniper->>Kernel: Execute combined code
        Kernel->>Juniper: Return test results
        Juniper->>CodeBlock: Display success/failure message
    end
```

Sources: [src/components/code.js:139-167](), [README.md:128-143]()

## File Structure and Organization

The code execution system spans multiple files and directories:

| Path | Purpose |
|------|---------|
| `src/components/code.js` | Main CodeBlock component implementation |
| `src/components/juniper.js` | Wrapper around JupyterLab services |
| `src/styles/code.module.sass` | Styling for code editor and output |
| `meta.json` | Configuration for Binder and test templates |
| `binder/requirements.txt` | Python dependencies for execution environment |
| `exercises/[lang]/exc_*.py` | Exercise files with placeholders |
| `exercises/[lang]/test_*.py` | Test files to validate solutions |
| `exercises/[lang]/solution_*.py` | Reference solution files |

Sources: [README.md:214-223](), [gatsby-node.js:21-43]()

## Example Workflow

Here's a complete example showing how code execution works with a German exercise:

1. **Exercise file** (`exercises/de/exc_01_09.py`):
```python
import spacy

nlp = spacy.load("de_core_news_sm")

text = "Apple bringt neues Modell x pro im Sommer"

# Verarbeite den Text
doc = ____

# Iteriere über die Entitäten
for ____ in ____.____:
    # Drucke Text und Label der Entität
    print(____.____, ____.____)

# Erstelle eine Span für "x pro"
x_pro = ____

# Drucke den Text der Span
print("Fehlende Entität:", x_pro.text)
```

2. **Solution file** (`exercises/de/solution_01_09.py`):
```python
import spacy

nlp = spacy.load("de_core_news_sm")

text = "Apple bringt neues Modell x pro im Sommer"

# Verarbeite den Text
doc = nlp(text)

# Iteriere über die Entitäten
for ent in doc.ents:
    # Drucke Text und Label der Entität
    print(ent.text, ent.label_)

# Erstelle eine Span für "x pro"
x_pro = doc[4:6]

# Drucke den Text der Span
print("Fehlende Entität:", x_pro.text)
```

3. **Test file** (`exercises/de/test_01_09.py`):
```python
def test():
    assert "in doc.ents" in __solution__, "Iterierst du über die Entitäten?"
    assert (
        x_pro.text == "x pro"
    ), "Bist du dir sicher, dass x_pro die richtigen Tokens erfasst?"

    __msg__.good(
        "Super! Natürlich musst du das hier nicht immer von Hand machen. In der "
        "nächsten Lektion lernst du spaCys regelbasierten Matcher kennen, der "
        "dir dabei helfen kann, bestimmte Wörter und Ausdrücke im Text zu finden."
    )
```

When the user clicks "Submit", their code is combined with the test code using the template, executed in the kernel, and they receive feedback based on the test results.

Sources: [exercises/de/exc_01_09.py:1-20](), [exercises/de/solution_01_09.py:1-20](), [exercises/de/test_01_09.py:1-12]()

---

# Page: Content Presentation

# Content Presentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gatsby-config.js](gatsby-config.js)
- [locale.json](locale.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [src/components/exercise.js](src/components/exercise.js)
- [src/components/home.js](src/components/home.js)
- [src/components/layout.js](src/components/layout.js)
- [src/components/seo.js](src/components/seo.js)
- [src/components/slides.js](src/components/slides.js)
- [src/markdown.js](src/markdown.js)
- [src/pages/index.js](src/pages/index.js)
- [src/styles/choice.module.sass](src/styles/choice.module.sass)
- [src/styles/exercise.module.sass](src/styles/exercise.module.sass)
- [src/styles/index.sass](src/styles/index.sass)
- [src/styles/layout.module.sass](src/styles/layout.module.sass)
- [src/styles/plyr.css](src/styles/plyr.css)
- [src/styles/slides.module.sass](src/styles/slides.module.sass)
- [src/styles/typography.module.sass](src/styles/typography.module.sass)
- [src/templates/chapter.js](src/templates/chapter.js)
- [static/icon_slides.svg](static/icon_slides.svg)
- [static/icon_video.svg](static/icon_video.svg)
- [static/logos.svg](static/logos.svg)
- [static/social_es.jpg](static/social_es.jpg)
- [static/social_fr.jpg](static/social_fr.jpg)
- [static/social_ja.jpg](static/social_ja.jpg)
- [static/social_pt.jpg](static/social_pt.jpg)
- [theme.sass](theme.sass)

</details>



This document explains how educational content is presented to users in the spaCy course platform. It covers the technical implementation of rendering slides, videos, chapters, and interactive exercises. For information about the interactive code execution system used within exercises, see [Interactive Code Execution](#2.1).

## Overview

The spaCy course platform presents content in two primary formats:

1. **Chapters** - Text-based content with explanations, code examples, and interactive exercises
2. **Slides** - Visual presentations that can be displayed either as slide decks or embedded videos

Content is authored in Markdown and transformed into interactive HTML by Gatsby during site generation. The platform supports multiple languages, with content stored in language-specific directories.

### Content Presentation Flow

```mermaid
flowchart TD
    MDFiles["Markdown Files\n(/chapters/*)"]
    MDAST["Markdown AST"]
    HTMLAST["HTML AST"]
    RenderedComp["React Components"]
    SlidesComp["Slides Component"]
    VideoComp["Video Component"]
    SlideDeckComp["SlideDeck Component"]
    User["User Browser"]

    MDFiles -->|"gatsby-transformer-remark"| MDAST
    MDAST -->|"GraphQL Query\n(pageQuery)"| HTMLAST
    HTMLAST -->|"renderAst(htmlAst)"| RenderedComp
    RenderedComp -->|"slideType context"| SlidesComp
    SlidesComp -->|"slideType === 'video'"| VideoComp
    SlidesComp -->|"slideType === 'slides'"| SlideDeckComp
    VideoComp -->|"plyr.js"| User
    SlideDeckComp -->|"reveal.js"| User
```

Sources: [src/components/slides.js](), [src/templates/chapter.js](), [src/markdown.js](), [gatsby-config.js]()

## Slide Presentation System

The `Slides` component is responsible for rendering either a video or a slide deck based on user preference. This preference is stored in local storage and managed through the ChapterContext.

### Slide Component Architecture

```mermaid
classDiagram
    class Slides {
        "source: string"
        "start: string|null"
        "end: string|null"
        "slideType: Context"
        "render()"
    }

    class Video {
        "id: string"
        "start: number"
        "end: number"
        "ref: useRef()"
        "render()"
    }

    class SlideDeck {
        "source: string"
        "componentDidMount()"
        "componentWillUnmount()"
        "render()"
    }

    class LocaleContext {
        "uiText: Object"
        "video: string"
    }

    class ChapterContext {
        "slideType: string"
        "setSlideType: Function"
    }

    Slides --> Video : "renders if slideType='video'"
    Slides --> SlideDeck : "renders if slideType='slides'"
    Slides --> LocaleContext : "consumes"
    Slides --> ChapterContext : "consumes"
```

Sources: [src/components/slides.js:40-76]()

The `Slides` component determines whether to show a video or slide deck using the `slideType` value from the ChapterContext. If a video is available (the `video` prop and `start`/`end` times are provided), it renders a tabbed interface allowing users to switch between video and slides modes.

### Video Component

The `Video` component uses the plyr.js library to embed YouTube videos with enhanced controls. It handles:

- Loading videos with specific start and end times
- Creating a marker at the start position for easy navigation
- Preventing playback beyond the specified end time
- Automatic seeking back to start when reaching the end

```javascript
// Video component configuration
const options = {
    duration: end,
    tooltips: { seek: false },
    disableContextMenu: false,
};
```

The component implementation includes React hooks for state management and lifecycle events:

```javascript
const ref = useRef(null)
const { lang } = useContext(ChapterContext)
const { uiText } = useContext(LocaleContext)
const [duration, setDuration] = useState(0)
```

Sources: [src/components/slides.js:78-140]()

### SlideDeck Component

The `SlideDeck` component uses reveal.js to display slides. The process includes:

1. Loading reveal.js and its markdown plugin
2. Initializing reveal.js with appropriate settings
3. Loading slide content from markdown files
4. Splitting content into individual slides
5. Rendering slides with syntax highlighting using Prism.js

```javascript
// reveal.js initialization
Reveal.initialize({
    center: false,
    progress: false,
    showNotes: true,
    controls: true,
    width: '100%',
    height: 600,
    minScale: 0.75,
    maxScale: 1,
});
```

The `SlideDeck` component handles cleanup in its `componentWillUnmount` method to prevent conflicts when navigating between pages:

```javascript
componentWillUnmount() {
    // Work around default reveal.js behaviour that doesn't allow
    // re-initialization and clashes with React
    delete window.Reveal
    delete window.marked
    delete require.cache[require.resolve('reveal.js')]
    delete require.cache[require.resolve('reveal.js/plugin/markdown/markdown.js')]
}
```

Sources: [src/components/slides.js:142-231]()

### Slide Content Loading

Slides content is loaded from markdown files in language-specific directories. The content is retrieved through a GraphQL query and processed by the `getSlideContent` function:

```javascript
function getSlideContent(data, source, lang) {
    const files = getFiles(data, lang)
    const key = `${lang}/slides/${source}`
    const file = files[key] || ''
    return file.split('\n---\n').map(f => f.trim())
}
```

Each slide is separated by `---` in the markdown file. The content is then rendered as HTML using reveal.js's markdown plugin.

Sources: [src/components/slides.js:25-30]()

## Chapter Presentation

Chapters are the main content units of the course. They are rendered using a template that processes markdown content into interactive HTML with exercises, code blocks, and slides.

### Chapter Structure and Rendering

```mermaid
flowchart TD
    MDFile["Markdown Files\n(/chapters/{lang}/*.md)"]
    GraphQL["GraphQL Query"]
    ChapterTemplate["Chapter Template\n(template/chapter.js)"]
    HTMLAST["HTML AST"]
    RenderAST["renderAst(htmlAst)"]
    Components["React Components"]
    Exercise["Exercise Component"]
    CodeBlock["CodeBlock Component"]
    SlidesComp["Slides Component"]
    ChapterContext["ChapterContext Provider"]

    MDFile -->|"gatsby-transformer-remark"| GraphQL
    GraphQL -->|"pageQuery"| ChapterTemplate
    ChapterTemplate -->|"markdownRemark.htmlAst"| HTMLAST
    HTMLAST -->|"rehypeReact"| RenderAST
    RenderAST --> Components
    Components -->|"renders"| Exercise
    Components -->|"renders"| CodeBlock
    Components -->|"renders"| SlidesComp
    ChapterTemplate -->|"provides context"| ChapterContext
    ChapterContext -->|"consumed by"| Components
```

Sources: [src/templates/chapter.js](), [src/markdown.js]()

The Chapter template:
1. Queries for markdown content using GraphQL
2. Extracts frontmatter metadata (title, description, etc.)
3. Sets up the ChapterContext with state for exercises and slides
4. Renders the content using rehypeReact to convert the HTML AST to React components
5. Adds pagination links for navigation between chapters

### Exercise Integration

Exercises are a key part of the content presentation. The `Exercise` component renders:
- A collapsible section with a title and identifier
- Exercise content including text, code blocks, and hints
- Completion tracking with local storage
- Navigation to the next exercise

Each exercise can include the `slides` or `video` type, which indicates that it contains the respective component:

```javascript
const types = type ? type.split(',').map(t => t.trim()) : []
// Later in the JSX:
{types.includes('slides') && (
    <IconSlides className={classes.icon} width={26} height={26} />
)}
{types.includes('video') && (
    <IconVideo className={classes.icon} width={26} height={26} />
)}
```

Sources: [src/components/exercise.js]()

## Layout and Styling

The layout system provides a consistent structure across all pages, with language selection, headers, content areas, and footers.

### Layout Structure

```mermaid
flowchart TD
    Layout["Layout Component\n(layout.js)"]
    SEO["SEO Component"]
    LocaleContext["LocaleContext.Provider"]
    LangSelect["Language Selector"]
    Logo["Logo Component"]
    Header["Header Section"]
    Content["Content Area"]
    Footer["Footer Section"]
    FooterLinks["Footer Links"]

    Layout -->|"renders"| SEO
    Layout -->|"provides"| LocaleContext
    Layout -->|"renders"| LangSelect
    Layout -->|"renders if !isHome"| Logo
    Layout -->|"renders if title/description"| Header
    Layout -->|"renders"| Content
    Content -->|"renders"| Children["props.children"]
    Layout -->|"renders"| Footer
    Footer -->|"renders"| FooterLinks
```

Sources: [src/components/layout.js](), [src/styles/layout.module.sass]()

### Styling System

The styling system uses:
- Sass modules for component-specific styles
- Global theme variables defined in theme.sass
- Responsive designs for different screen sizes
- Custom styles for code highlighting, slides, and exercises

For slides, special styling is applied to:
- Headers and text content
- Code blocks with syntax highlighting
- Speaker notes
- Navigation controls
- Responsive layouts for different screen sizes

The slide-specific styles include features for both the video player and the slide deck:

| Feature | Styling | Purpose |
|---------|---------|---------|
| Video Player | Custom plyr theme | YouTube video player styling |
| Video Progress | Custom marker | Marks the starting point of the relevant section |
| Slide Headers | Border styling | Visual separation of slide sections |
| Code Blocks | Syntax highlighting | Code readability |
| Speaker Notes | Side panel display | Additional context for slides |
| Responsive Rules | Media queries | Adaptation for different screen sizes |

Sources: [src/styles/slides.module.sass](), [src/styles/index.sass](), [theme.sass]()

## Internationalization

Content presentation supports multiple languages through:

1. Language-specific content files in directories like `/chapters/en/`, `/chapters/es/`, etc.
2. Translated UI strings in locale.json
3. Language selector in the layout component

The current language is passed through the component tree via React context, allowing all components to render content in the appropriate language.

```javascript
// Language selection in layout.js
<select
    className={classes.langSelect}
    defaultValue={lang}
    onChange={handleChangeLang}
>
    {langs.map(({ langCode, langName }) => (
        <option key={langCode} value={langCode}>
            {langName}
        </option>
    ))}
</select>
```

The locale.json file contains all UI text in supported languages:

```json
{
    "en": {
        "uiText": {
            "video": "Video",
            "slides": "Slides",
            "nextChapter": "Next Chapter",
            "prevChapter": "Previous Chapter"
            // ... more UI text entries
        }
    },
    // ... entries for other languages
}
```

Sources: [locale.json](), [src/components/layout.js:32-44]()

## Navigation and User Interaction

### Chapter Navigation

Users navigate between chapters using:
- The home page chapter list
- Next/Previous chapter links at the bottom of each chapter
- Direct URL navigation

```javascript
// Pagination component from chapter.js
const Pagination = ({ prev, next, lang }) => {
    const { uiText } = useContext(LocaleContext)
    const buttons = [
        { slug: prev, text: `« ${uiText.prevChapter}` },
        { slug: next, text: `${uiText.nextChapter} »` },
    ]
    // ...
}
```

### Exercise Navigation

Within chapters, users navigate between exercises by:
- Clicking on exercise titles to expand them
- Using the "Next" button to proceed to the next exercise
- Marking exercises as complete to track progress

The exercise state (active exercise and completion status) is managed through the ChapterContext and persisted in local storage:

```javascript
const [activeExc, setActiveExc] = useState(null)
const [completed, setCompleted] = useLocalStorage(`spacy-course-completed-${id}`, [])
const [slideType, setSlideType] = useLocalStorage(`spacy-course-slide-type`, 'video')
```

Sources: [src/templates/chapter.js:12-36](), [src/components/exercise.js]()

## Technical Implementation Notes

### Performance Considerations

- Reveal.js and syntax highlighting are loaded dynamically
- Video content is loaded only when the user selects video mode
- Gatsby's static site generation provides fast initial page loads
- Local storage is used to persist user preferences and progress

### Browser Compatibility

The platform is designed to work in modern browsers, with special consideration for:
- CSS features with appropriate prefixing via autoprefixer
- JavaScript features supported by Gatsby's babel configuration
- Responsive design for different screen sizes and devices

Sources: [package.json:7-54](), [gatsby-config.js:8-12]()

---

# Page: Multilingual Content System

# Multilingual Content System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [locale.json](locale.json)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [src/components/home.js](src/components/home.js)
- [src/components/layout.js](src/components/layout.js)
- [src/components/seo.js](src/components/seo.js)
- [src/markdown.js](src/markdown.js)
- [src/styles/choice.module.sass](src/styles/choice.module.sass)
- [src/styles/index.sass](src/styles/index.sass)
- [src/styles/layout.module.sass](src/styles/layout.module.sass)
- [src/styles/typography.module.sass](src/styles/typography.module.sass)
- [static/logos.svg](static/logos.svg)
- [static/social.jpg](static/social.jpg)
- [static/social_es.jpg](static/social_es.jpg)
- [static/social_fr.jpg](static/social_fr.jpg)
- [static/social_ja.jpg](static/social_ja.jpg)
- [static/social_pt.jpg](static/social_pt.jpg)

</details>



This document describes the multilingual content system used in the spaCy course repository. This system enables the course to be presented in multiple languages with consistent organization and navigation while maintaining language-specific content.

## Overview

The spaCy course is available in seven languages, each with translated course content, user interface elements, and where possible, language-specific code examples. The multilingual system ensures an integrated experience where users can easily switch between languages while maintaining their place in the course content.

For information about how exercises work within each language, see [Exercise System](#5).

### Supported Languages

| Language Code | Language Name | Content Source | Text Examples Language |
|---------------|---------------|----------------|------------------------|
| en | English | chapters/en, exercises/en | English |
| de | German | chapters/de, exercises/de | German |
| es | Spanish | chapters/es, exercises/es | Spanish |
| fr | French | chapters/fr, exercises/fr | French |
| ja | Japanese | chapters/ja, exercises/ja | Japanese |
| zh | Chinese | chapters/zh, exercises/zh | Chinese |
| pt | Portuguese | chapters/pt, exercises/pt | English |

Sources: [README.md:20-30]()

## Content Organization

The multilingual content is organized in a consistent directory structure that mirrors each supported language.

### Directory Structure for Multilingual Content

```mermaid
flowchart TD
    Root["Repository Root"]
    Chapters["chapters/"]
    Exercises["exercises/"]
    Locale["locale.json"]
    
    Root --> Chapters
    Root --> Exercises
    Root --> Locale
    
    Chapters --> En_ch["en/"]
    Chapters --> De_ch["de/"]
    Chapters --> Es_ch["es/"]
    Chapters --> Fr_ch["fr/"]
    Chapters --> Ja_ch["ja/"]
    Chapters --> Zh_ch["zh/"]
    Chapters --> Pt_ch["pt/"]
    
    Exercises --> En_ex["en/"]
    Exercises --> De_ex["de/"]
    Exercises --> Es_ex["es/"]
    Exercises --> Fr_ex["fr/"]
    Exercises --> Ja_ex["ja/"]
    Exercises --> Zh_ex["zh/"]
    Exercises --> Pt_ex["pt/"]
    
    En_ch --> Chapter_md["Chapter Markdown Files"]
    En_ch --> Slides_md["Slide Markdown Files"]
    
    En_ex --> Ex_py["Exercise Python Files"]
    En_ex --> Sol_py["Solution Python Files"]
    En_ex --> Test_py["Test Python Files"]
    
    Locale --> UI_Text["UI Text Translations"]
    Locale --> SiteMetadata["Site Metadata"]
```

Sources: [README.md:34-38](), [README.md:206-223]()

### Content Types by Language

Each language directory contains the following types of content:

1. **Chapter Content** (`/chapters/{lang}/`):
   - Markdown files for chapter content
   - Markdown files for slide presentations

2. **Exercise Content** (`/exercises/{lang}/`):
   - Python exercise files (e.g., `exc_01_02_01.py`)
   - Solution files (e.g., `solution_01_02_01.py`)
   - Test files (e.g., `test_01_02_01.py`)

The organization allows for consistent navigation paths across all languages while maintaining language-specific content.

Sources: [README.md:223-238]()

## Translation System

The spaCy course uses a centralized translation file (`locale.json`) for UI elements and site metadata, combined with translated Markdown and code files for course content.

### UI Translation and Metadata

The `locale.json` file contains translations for UI elements and site metadata for each supported language:

```mermaid
flowchart LR
    LocaleJSON["locale.json"]

    subgraph "English (en)"
        EN_langName["langName: 'English'"]
        EN_title["title: 'Advanced NLP with spaCy'"]
        EN_slogan["slogan: 'A free online course'"]
        EN_UIText["uiText: {...}"]
    end

    subgraph "German (de)"
        DE_langName["langName: 'Deutsch'"]
        DE_title["title: 'Modernes NLP mit spaCy'"]
        DE_slogan["slogan: 'Ein Gratis-Onlinekurs'"]
        DE_UIText["uiText: {...}"]
    end

    subgraph "Japanese (ja)"
        JA_langName["langName: '日本語'"]
        JA_title["title: 'spaCyを使った先進的な自然言語処理'"]
        JA_slogan["slogan: '無料のオンラインコース'"]
        JA_UIText["uiText: {...}"]
    end

    LocaleJSON --> EN_langName
    LocaleJSON --> DE_langName
    LocaleJSON --> JA_langName
```

Each language section in `locale.json` includes:

- `langName`: The name of the language in its native form
- `title`: Translated course title
- `slogan`: Translated slogan
- `description`: Translated course description
- `bio`: Translated author bio
- `footerLinks`: Translated footer links
- `socialImage`: Language-specific social image
- `uiText`: Translations for various UI elements (buttons, labels, messages)

Sources: [locale.json:1-319]()

### UI Element Translation Example

The following table shows an example of how UI elements are translated across languages:

| Element | English (en) | German (de) | Spanish (es) | Japanese (ja) |
|---------|--------------|-------------|--------------|---------------|
| aboutMe | "About me" | "Über mich" | "Sobre mi" | "私について" |
| markAsCompleted | "Mark as completed" | "Als gelöst markieren" | "Marcar como completado" | "完了とする" |
| submit | "Submit" | "Antworten" | "Enviar" | "提出" |
| showSolution | "Show solution" | "Lösung zeigen" | "Mostrar solución" | "解答を見る" |

Sources: [locale.json:23-48](), [locale.json:72-95](), [locale.json:110-133](), [locale.json:252-273]()

## Language Switching System

The course includes a language selector component that allows users to switch between available languages while maintaining their location in the course structure.

### Language Selection Flow

```mermaid
sequenceDiagram
    participant User
    participant LangSelect as "Language Selector"
    participant Router as "Gatsby Router"
    participant ContentLoader as "Content Loader"
    participant LocaleProvider as "Locale Context Provider"
    
    User->>LangSelect: Selects new language
    LangSelect->>Router: Navigate to new path (/{newLang}/{pageName})
    Router->>ContentLoader: Request content for new language
    ContentLoader->>ContentLoader: Filter content by selected language
    ContentLoader->>LocaleProvider: Update UI text for language
    LocaleProvider->>User: Display page in new language
```

Sources: [src/components/layout.js:14-27](), [src/components/home.js:15-18]()

### Implementation Details

The language switching functionality is implemented in the `layout.js` component:

```javascript
const langs = Object.keys(locale).map(c => ({ langCode: c, langName: locale[c].langName }))
const handleChangeLang = useCallback(
    ({ target }) => {
        const newLang = target.value
        if (newLang !== lang) {
            navigate(pageName ? `/${newLang}/${pageName}` : `/${newLang}`)
        }
    },
    [lang, pageName]
)
```

When a user selects a language, the site navigates to the corresponding path (e.g., `/es/chapter1` for Spanish), loading content from the appropriate language directories while preserving the current chapter or page.

Sources: [src/components/layout.js:14-27](), [src/components/layout.js:32-44]()

## URL Structure and Redirects

The multilingual system uses a URL structure that includes the language code as the first path segment.

### URL Pattern

```
https://course.spacy.io/{language_code}/{page_name}
```

For example:
- English Chapter 1: `/en/chapter1`
- German Chapter 2: `/de/chapter2`
- Spanish Home: `/es`

### Default Language Redirects

The site defaults to English when no language is specified. This is configured in `netlify.toml`:

```
{from = "/", to="/en", force = true }
{from = "/chapter1", to="/en/chapter1", force = true }
{from = "/chapter2", to="/en/chapter2", force = true }
{from = "/chapter3", to="/en/chapter3", force = true }
{from = "/chapter4", to="/en/chapter4", force = true }
```

Sources: [netlify.toml:3-9]()

## Content Translation and Language-Specific Examples

The course not only translates UI elements and instructions but also, where possible, provides language-specific code examples and uses language-appropriate models.

### Language-Specific spaCy Models

```mermaid
flowchart LR
    subgraph "Language Content Integration"
        Content["Course Content"]
        Models["spaCy Models"]
        Examples["Text Examples"]
    end
    
    subgraph "English Version"
        EN_Content["English Content"]
        EN_Models["en_core_web_sm/md"]
        EN_Examples["English Examples"]
    end
    
    subgraph "German Version"
        DE_Content["German Content"]
        DE_Models["de_core_news_sm"]
        DE_Examples["German Examples"]
    end
    
    subgraph "Spanish Version"
        ES_Content["Spanish Content"]
        ES_Models["es_core_news_sm/md"]
        ES_Examples["Spanish Examples"]
    end
    
    Content --> EN_Content
    Content --> DE_Content
    Content --> ES_Content
    
    Models --> EN_Models
    Models --> DE_Models
    Models --> ES_Models
    
    Examples --> EN_Examples
    Examples --> DE_Examples
    Examples --> ES_Examples
```

Each language version of the course tries to use appropriate language models and example texts when possible. However, as noted in the README:

> It's not always possible to translate all code examples, so some translations may still use and analyze English text as part of the course.

Sources: [README.md:34-38]()

## Translation Contribution Process

The project supports two methods for contributing translations:

1. **Community translation project**:
   - Fork the repository
   - Copy-paste the English version
   - Change the language code
   - Translate content
   - Invite others to contribute (optional)
   
2. **Commissioned translations**:
   - Contact Explosion AI
   - Include offer, estimated timeline, and background information

Sources: [README.md:72-97]()

## End-to-End Content Flow

This diagram illustrates how content flows through the multilingual system from repository organization to user presentation:

```mermaid
flowchart TD
    User["User"]
    URL["URL with Language Code"]
    Router["Gatsby Router"]
    LocaleProvider["Locale Context Provider"]
    ContentFilter["Content Filter by Language"]
    ChaptersDir["chapters/{lang}/"]
    ExercisesDir["exercises/{lang}/"]
    LocaleFile["locale.json"]
    
    User -->|"Visits /fr/chapter2"| URL
    URL --> Router
    Router --> LocaleProvider
    LocaleProvider -->|"Set locale to fr"| ContentFilter
    ContentFilter -->|"Load French content"| ChaptersDir
    ContentFilter -->|"Load French exercises"| ExercisesDir
    LocaleProvider -->|"Load French UI text"| LocaleFile
    ChaptersDir --> User
    ExercisesDir --> User
    LocaleFile --> User
```

Sources: [src/components/layout.js:14-98](), [src/components/seo.js:1-93](), [src/components/home.js:10-42]()

## Multi-language SEO Support

The system also provides proper SEO for each language version through the `SEO` component, which handles language-specific metadata:

```javascript
const pageTitle = title
    ? `${title} · ${localeData.title}`
    : `${localeData.title} · ${localeData.slogan}`
const pageDesc = description || localeData.description
const image = `${siteUrl}/${socialImage}`
```

This ensures that each language version has appropriate meta tags for title, description, and social sharing images.

Sources: [src/components/seo.js:10-15]()

## Conclusion

The multilingual content system in the spaCy course repository enables a seamless experience for users across seven languages. By combining a structured directory organization with a centralized translation file, the system maintains consistency while allowing for language-specific content. The architecture supports easy navigation between languages and provides a framework for expanding to additional languages in the future.

---

# Page: Content Structure and Organization

# Content Structure and Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [chapters/es/chapter4.md](chapters/es/chapter4.md)
- [chapters/es/slides/chapter4_01_training-updating-models.md](chapters/es/slides/chapter4_01_training-updating-models.md)
- [chapters/es/slides/chapter4_02_running-training.md](chapters/es/slides/chapter4_02_running-training.md)
- [chapters/es/slides/chapter4_03_training-best-practices.md](chapters/es/slides/chapter4_03_training-best-practices.md)
- [chapters/es/slides/chapter4_04_wrapping-up.md](chapters/es/slides/chapter4_04_wrapping-up.md)
- [chapters/ja/chapter1.md](chapters/ja/chapter1.md)
- [chapters/ja/chapter2.md](chapters/ja/chapter2.md)
- [chapters/ja/chapter3.md](chapters/ja/chapter3.md)
- [chapters/ja/chapter4.md](chapters/ja/chapter4.md)
- [chapters/ja/slides/chapter1_01_introduction-to-spacy.md](chapters/ja/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/ja/slides/chapter3_01_processing-pipelines.md](chapters/ja/slides/chapter3_01_processing-pipelines.md)
- [chapters/ja/slides/chapter3_02_custom-pipeline-components.md](chapters/ja/slides/chapter3_02_custom-pipeline-components.md)
- [chapters/ja/slides/chapter3_03_extension-attributes.md](chapters/ja/slides/chapter3_03_extension-attributes.md)
- [chapters/ja/slides/chapter3_04_scaling-performance.md](chapters/ja/slides/chapter3_04_scaling-performance.md)
- [chapters/ja/slides/chapter4_01_training-updating-models.md](chapters/ja/slides/chapter4_01_training-updating-models.md)
- [chapters/ja/slides/chapter4_03_training-best-practices.md](chapters/ja/slides/chapter4_03_training-best-practices.md)
- [chapters/ja/slides/chapter4_04_wrapping-up.md](chapters/ja/slides/chapter4_04_wrapping-up.md)
- [docker/Dockerfile](docker/Dockerfile)
- [exercises/es/exc_04_07_01.sh](exercises/es/exc_04_07_01.sh)
- [exercises/es/exc_04_07_02.sh](exercises/es/exc_04_07_02.sh)
- [exercises/es/exc_04_08.sh](exercises/es/exc_04_08.sh)
- [exercises/es/exc_04_11.py](exercises/es/exc_04_11.py)
- [exercises/es/solution_04_07_01.sh](exercises/es/solution_04_07_01.sh)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [static/social.jpg](static/social.jpg)
- [static/training_es.png](static/training_es.png)

</details>



This document describes how course content is organized across the spaCy course repository. It explains the directory structure, file naming conventions, content relationships, and multilingual support mechanisms. For information about the technical platform architecture, see [Course Platform Architecture](#2).

## Directory Structure Overview

The spaCy course repository follows a clear organizational structure that separates content by type and language. This structure enables parallel content across multiple supported languages.

```mermaid
flowchart TD
    Root["Repository Root"]
    Chapters["chapters/"]
    Exercises["exercises/"]
    Static["static/"]
    Public["public/"]
    Src["src/"]
    Locale["locale.json"]
    Meta["meta.json"]
    
    Root --> Chapters
    Root --> Exercises
    Root --> Static
    Root --> Public
    Root --> Src
    Root --> Locale
    Root --> Meta
    
    Chapters --> ChapterFiles["Chapter .md files"]
    Chapters --> SlidesDirs["slides/ directories"]
    SlidesDirs --> SlideFiles["Slide .md files"]
    
    Exercises --> PythonFiles[".py Exercise Files"]
    Exercises --> SolutionFiles["solution_*.py Files"]
    Exercises --> TestFiles["test_*.py Files"]
    
    Static --> Images["Images used in content"]
    
    Locale --> Translations["UI Text Translations"]
    Meta --> Settings["Course settings & configurations"]
```

Sources: [README.md:205-223]()

## Multilingual Content Organization

A key feature of the course is its support for multiple languages. Both chapters and exercises are organized in parallel language-specific directories following a consistent pattern.

```mermaid
flowchart TD
    Root["Repository Root"]
    
    Chapters["chapters/"]
    Exercises["exercises/"]
    
    Chapters --> EN["en/ (English)"]
    Chapters --> ES["es/ (Spanish)"]
    Chapters --> DE["de/ (German)"]
    Chapters --> FR["fr/ (French)"]
    Chapters --> JA["ja/ (Japanese)"]
    Chapters --> ZH["zh/ (Chinese)"]
    Chapters --> PT["pt/ (Portuguese)"]
    
    Exercises --> EN_E["en/ (English)"]
    Exercises --> ES_E["es/ (Spanish)"]
    Exercises --> DE_E["de/ (German)"]
    Exercises --> FR_E["fr/ (French)"]
    Exercises --> JA_E["ja/ (Japanese)"]
    Exercises --> ZH_E["zh/ (Chinese)"]
    Exercises --> PT_E["pt/ (Portuguese)"]
    
    EN --> ChapterMD["chapter1.md, chapter2.md, etc."]
    EN --> SlidesDir["slides/"]
    SlidesDir --> SlideMD["chapter1_01_*.md, etc."]
    
    EN_E --> ExercisePY["exc_01_02_01.py, etc."]
    EN_E --> SolutionPY["solution_01_02_01.py, etc."]
    EN_E --> TestPY["test_01_02_01.py, etc."]
```

Sources: [README.md:20-40](), [README.md:205-223]()

Each language subdirectory follows the same structure, allowing translators to work on a consistent file organization across languages.

## Chapter Content Structure

Chapter files are Markdown files with YAML frontmatter and special custom elements. Each chapter typically contains multiple exercises organized sequentially.

```mermaid
flowchart TD
    ChapterFile["Chapter .md File"]
    Frontmatter["YAML Frontmatter"]
    Content["Chapter Content"]
    
    ChapterFile --> Frontmatter
    ChapterFile --> Content
    
    Frontmatter --> Title["title: 'Chapter title'"]
    Frontmatter --> Description["description: 'Chapter description'"]
    Frontmatter --> Prev["prev: '/chapter1' or null"]
    Frontmatter --> Next["next: '/chapter3' or null"]
    Frontmatter --> ID["id: Chapter number"]
    Frontmatter --> Type["type: 'chapter'"]
    
    Content --> Ex1["<exercise id='1' ...>"]
    Content --> Ex2["<exercise id='2' ...>"]
    Content --> ExN["<exercise id='N' ...>"]
    
    Ex1 --> ExType["type: 'slides'"]
    Ex1 --> SlideComponent["<slides source='...'></slides>"]
    
    Ex2 --> CodeBlockComponent["<codeblock id='...'></codeblock>"]
    Ex2 --> ChoiceComponent["<choice>...</choice>"]
```

Sources: [README.md:247-267](), [chapters/es/chapter4.md:1-43](), [chapters/ja/chapter1.md:1-32]()

### Example Chapter Frontmatter

```
---
title: 'Chapter 1: Finding words, phrases, names and concepts'
description: "This chapter will introduce you to the basics of text processing with spaCy..."
prev: null
next: /chapter2
type: chapter
id: 1
---
```

Sources: [chapters/ja/chapter1.md:1-10]()

## Exercise Types and Components

Chapters contain different types of exercises, each using different custom components:

| Exercise Type | Components Used | Purpose |
|---------------|-----------------|---------|
| Slides | `<slides source="...">` | Presentation of concepts |
| Code Exercise | `<codeblock id="...">` | Interactive coding practice |
| Multiple Choice | `<choice>` with `<opt>` options | Knowledge testing |

Sources: [README.md:308-320](), [README.md:328-336](), [README.md:359-366]()

## Slide Content Structure

Slide files are Markdown files located in the `slides/` subdirectory of each language's chapter directory. They follow a specific format with slides separated by `---`.

```mermaid
flowchart TD
    SlideFile["Slide File\n(e.g., chapter1_01_introduction-to-spacy.md)"]
    Frontmatter["YAML Frontmatter\ntype: slides"]
    TitleSlide["# Title Slide\nNotes: Speaker notes"]
    Separator1["---"]
    ContentSlide["## Content Slide\n- Bullet points\n- Content\nNotes: More notes"]
    Separator2["---"]
    FinalSlide["# Thank you!\nNotes: Closing notes"]
    
    SlideFile --> Frontmatter
    Frontmatter --> TitleSlide
    TitleSlide --> Separator1
    Separator1 --> ContentSlide
    ContentSlide --> Separator2
    Separator2 --> FinalSlide
```

Sources: [README.md:268-300](), [chapters/es/slides/chapter4_01_training-updating-models.md:1-24](), [chapters/ja/slides/chapter3_04_scaling-performance.md:1-25]()

### Example Slide Format

```
---
type: slides
---

# Introduction to spaCy

Notes: Welcome to the course! This first chapter will introduce you...

---

# nlp object

```python
# Import spaCy
import spacy

# Create an nlp object
nlp = spacy.blank("en")
```

Notes: At the core of spaCy is the nlp object. You typically...
```

Sources: [chapters/ja/slides/chapter1_01_introduction-to-spacy.md:1-26]()

## Exercise File Organization

The actual code for exercises is stored in the `exercises/` directory, organized by language. Each exercise has three associated files:

```mermaid
flowchart LR
    Exercise["Exercise Set\n01_02_01"]
    ExcFile["exc_01_02_01.py\n(Exercise Template)"]
    SolutionFile["solution_01_02_01.py\n(Correct Solution)"]
    TestFile["test_01_02_01.py\n(Validation Tests)"]
    
    Exercise --> ExcFile
    Exercise --> SolutionFile
    Exercise --> TestFile
    
    ExcFile --> CodeBlock["<codeblock id='01_02_01'>"]
    SolutionFile -.-> CodeBlock
    TestFile -.-> CodeBlock
```

The naming convention follows a pattern:
- `exc_XX_YY_ZZ.py`: Exercise template where students write code
- `solution_XX_YY_ZZ.py`: Solution code for reference
- `test_XX_YY_ZZ.py`: Tests that validate the student's solution

Where:
- `XX`: Chapter number
- `YY`: Exercise number within chapter
- `ZZ`: Sub-exercise number (if applicable)

Sources: [README.md:135-167](), [README.md:328-343]()

## Content Integration Mechanism

When a student interacts with a `<codeblock>` component, the course platform combines their code with tests using a template defined in `meta.json`.

```mermaid
flowchart TD
    UserCode["User's code in browser editor"]
    ExcFile["exc_XX_YY_ZZ.py template"]
    SolutionFile["solution_XX_YY_ZZ.py"]
    TestFile["test_XX_YY_ZZ.py"]
    Template["testTemplate from meta.json"]
    
    UserCode --> Combine["Code Combination Process"]
    TestFile --> Combine
    Template --> Combine
    
    Combine --> ExecutableCode["Code sent to Jupyter kernel"]
    ExecutableCode --> Results["Execution Results/Feedback"]
    
    SolutionFile -.-> "Reference Solution"
```

The `testTemplate` defined in `meta.json` specifies how to combine user code with test code:

```
__solution__ = """${solution}"""
${solution}

${test}
try:
    test()
except AssertionError as e:
    __msg__.fail(e)
```

Sources: [README.md:138-166](), [meta.json:6-7]()

## Internationalization System

Translations are managed through two mechanisms:

1. Content translations are stored in parallel directory structures under each language code
2. UI elements and metadata are translated via the `locale.json` file

```mermaid
flowchart TD
    Translations["Translation System"]
    ContentTranslations["Content Translations\n(Parallel Directory Structure)"]
    UITranslations["UI Translations\n(locale.json)"]
    
    Translations --> ContentTranslations
    Translations --> UITranslations
    
    ContentTranslations --> ChaptersMD["chapters/[lang]/*.md"]
    ContentTranslations --> SlidesMD["chapters/[lang]/slides/*.md"]
    ContentTranslations --> ExercisesPY["exercises/[lang]/*.py"]
    
    UITranslations --> Buttons["Button Labels"]
    UITranslations --> Navigation["Navigation Elements"]
    UITranslations --> SiteMetadata["Site Metadata"]
```

Sources: [README.md:20-40](), [README.md:73-97]()

## Content Relationship Flow

The following diagram shows how different content elements relate to each other:

```mermaid
flowchart TD
    LocaleJSON["locale.json\n(UI Translations)"]
    MetaJSON["meta.json\n(Course Configuration)"]
    
    ChapterMD["chapters/[lang]/chapterX.md"]
    SlideMD["chapters/[lang]/slides/chapterX_YY_*.md"]
    
    ExercisePY["exercises/[lang]/exc_XX_YY_ZZ.py"]
    SolutionPY["exercises/[lang]/solution_XX_YY_ZZ.py"]
    TestPY["exercises/[lang]/test_XX_YY_ZZ.py"]
    
    ChapterMD --> ExerciseComponent["<exercise id='N'>"]
    ExerciseComponent --> SlideComponent["<slides source='...'>"]
    ExerciseComponent --> CodeblockComponent["<codeblock id='XX_YY_ZZ'>"]
    ExerciseComponent --> ChoiceComponent["<choice>"]
    
    SlideComponent --> SlideMD
    CodeblockComponent --> ExercisePY
    CodeblockComponent -.-> SolutionPY
    CodeblockComponent -.-> TestPY
    
    MetaJSON --> TestTemplate["Test Template Used\nto Validate Solutions"]
    
    LocaleJSON --> UIElements["UI Elements\nSite Navigation\nButton Labels"]
```

Sources: [README.md:205-223](), [README.md:308-386]()

## Content Development Process

When adding new content or translations, the typical workflow is:

1. Create chapter Markdown files in the appropriate language directory
2. Create slide Markdown files for presentation components
3. Create exercise, solution, and test Python files for code exercises
4. Ensure all components reference each other correctly

All content should follow the established naming conventions and hierarchical structure to ensure proper integration with the course platform.

Sources: [README.md:73-97](), [README.md:205-223]()

---

# Page: spaCy NLP Framework

# spaCy NLP Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapters/es/chapter1.md](chapters/es/chapter1.md)
- [chapters/es/slides/chapter1_01_introduction-to-spacy.md](chapters/es/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/es/slides/chapter1_02_statistical-models.md](chapters/es/slides/chapter1_02_statistical-models.md)
- [chapters/es/slides/chapter1_03_rule-based-matching.md](chapters/es/slides/chapter1_03_rule-based-matching.md)
- [chapters/ja/chapter1.md](chapters/ja/chapter1.md)
- [chapters/ja/chapter2.md](chapters/ja/chapter2.md)
- [chapters/ja/chapter3.md](chapters/ja/chapter3.md)
- [chapters/ja/chapter4.md](chapters/ja/chapter4.md)
- [chapters/ja/slides/chapter1_01_introduction-to-spacy.md](chapters/ja/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/ja/slides/chapter3_01_processing-pipelines.md](chapters/ja/slides/chapter3_01_processing-pipelines.md)
- [chapters/ja/slides/chapter3_02_custom-pipeline-components.md](chapters/ja/slides/chapter3_02_custom-pipeline-components.md)
- [chapters/ja/slides/chapter3_03_extension-attributes.md](chapters/ja/slides/chapter3_03_extension-attributes.md)
- [chapters/ja/slides/chapter3_04_scaling-performance.md](chapters/ja/slides/chapter3_04_scaling-performance.md)
- [chapters/ja/slides/chapter4_01_training-updating-models.md](chapters/ja/slides/chapter4_01_training-updating-models.md)
- [chapters/ja/slides/chapter4_03_training-best-practices.md](chapters/ja/slides/chapter4_03_training-best-practices.md)
- [chapters/ja/slides/chapter4_04_wrapping-up.md](chapters/ja/slides/chapter4_04_wrapping-up.md)

</details>



This document provides an overview of the spaCy Natural Language Processing (NLP) framework, its core components, and architecture as used throughout this course. For detailed information about how the course platform implements spaCy, see [Course Platform Architecture](#2).

## Introduction

spaCy is a production-ready library for advanced Natural Language Processing in Python. It provides a comprehensive suite of tools for extracting information from text, including tokenization, part-of-speech tagging, dependency parsing, named entity recognition, and rule-based matching.

The framework is designed to be efficient, accurate, and easy to use, with a focus on real-world applications rather than research experimentation.

## Core Architecture

### Processing Pipeline

spaCy's processing is built around a pipeline architecture that transforms raw text into structured linguistic data.

```mermaid
flowchart LR
    Text["Text Input"] --> nlp["nlp object"]
    nlp --> Doc["Doc Object"]
    
    subgraph "Pipeline Components"
        direction LR
        Doc --> Tokenizer["Tokenizer"]
        Tokenizer --> Tagger["Tagger"]
        Tagger --> Parser["Parser"]
        Parser --> NER["Named Entity Recognizer"]
        NER --> Custom["Custom Components"]
    end
    
    Doc --> Tokens["Tokens"]
    Doc --> Spans["Spans"]
    Doc --> Ents["Named Entities"]
```

When you call the `nlp` object on a string of text:
1. The tokenizer converts the string into a `Doc` object
2. Each pipeline component processes the `Doc` in sequence
3. Components add linguistic annotations to the `Doc` and its tokens
4. The fully processed `Doc` is returned

Sources: [chapters/ja/slides/chapter3_01_processing-pipelines.md:1-109](). [chapters/es/slides/chapter1_01_introduction-to-spacy.md:1-177]()

### Built-in Pipeline Components

spaCy includes several built-in pipeline components that perform specific NLP tasks:

| Component | Description | Attributes Set |
|-----------|-------------|----------------|
| **tagger** | Part-of-speech tagging | `Token.tag_`, `Token.pos_` |
| **parser** | Dependency parsing | `Token.dep_`, `Token.head`, `Doc.sents`, `Doc.noun_chunks` |
| **ner** | Named entity recognition | `Doc.ents`, `Token.ent_iob_`, `Token.ent_type_` |
| **textcat** | Text classification | `Doc.cats` |

Components can be enabled or disabled as needed, and custom components can be added to the pipeline.

Sources: [chapters/ja/slides/chapter3_01_processing-pipelines.md:31-103]()

### Core Data Structures

```mermaid
flowchart TD
    subgraph "Data Structures"
        direction TB
        Doc["Doc\n(Document)"] --- Vocab["Vocab\n(Shared vocabulary)"]
        Token["Token\n(Word/punctuation)"] --- Vocab
        Span["Span\n(Slice of Doc)"] --- Doc
        
        Doc --- Sentence["Sentence\n(Span with sent_)"]
        Doc --- Entity["Named Entity\n(Span with label_)"]
    end
```

spaCy's core data structures are:

- **Doc**: Container for accessing linguistic annotations
- **Token**: Individual token (word, punctuation) with linguistic features
- **Span**: Slice of a document consisting of one or more tokens
- **Vocab**: Shared vocabulary object that stores common string data
- **Lexeme**: Entry in the vocabulary, storing context-independent data about a word

Sources: [chapters/ja/chapter1.md:37-86](). [chapters/es/slides/chapter1_01_introduction-to-spacy.md:46-131]()

## Statistical Models

spaCy's capabilities are powered by statistical models that make predictions based on context.

### Model Packages

```mermaid
flowchart LR
    spacy.load["spacy.load()"] --> Model["Language Model"]
    Model --> Pipeline["Processing Pipeline"]
    Pipeline --> Predictions["Linguistic Predictions"]
    
    subgraph "Model Package Contents"
        direction TB
        Weights["Binary weights"]
        Vocab["Vocabulary"]
        Meta["Metadata"]
        Config["config.cfg"]
    end
```

spaCy's models are distributed as packages that can be installed with `pip` and loaded with `spacy.load()`.

Model packages include:
- Binary weights for making predictions
- Vocabulary data and string-to-hash mappings
- Language-specific metadata
- Configuration file defining the pipeline components

Sources: [chapters/es/slides/chapter1_02_statistical-models.md:36-70]()

### Linguistic Predictions

Statistical models allow spaCy to predict various linguistic features:

1. **Part-of-speech tags**: What type of word is this? (noun, verb, adjective, etc.)
   ```python
   doc = nlp("Ella comió pizza")
   for token in doc:
       print(token.text, token.pos_)
   # Ella PRON
   # comió VERB
   # pizza NOUN
   ```

2. **Syntactic dependencies**: What is the grammatical relationship between words?
   ```python
   for token in doc:
       print(token.text, token.dep_, token.head.text)
   # Ella nsubj comió
   # comió ROOT comió
   # pizza obj comió
   ```

3. **Named entities**: What real-world objects are mentioned? (people, organizations, locations)
   ```python
   doc = nlp("Apple es la marca que más satisfacción genera en EE.UU.")
   for ent in doc.ents:
       print(ent.text, ent.label_)
   # Apple ORG
   # EE.UU LOC
   ```

Sources: [chapters/es/slides/chapter1_02_statistical-models.md:71-196]()

## Rule-Based Matching

In addition to statistical models, spaCy provides tools for rule-based pattern matching.

```mermaid
flowchart LR
    subgraph "Matcher System"
        direction LR
        Pattern["Token Patterns"] --> Matcher["Matcher"]
        Doc["Doc Object"] --> Matcher
        Matcher --> Matches["[(match_id, start, end)]"]
        
        Phrases["Phrase Patterns"] --> PhraseMatcher["PhraseMatcher"]
        Doc --> PhraseMatcher
        PhraseMatcher --> Matches
    end
    
    Matches --> ResultSpans["Matched Spans"]
```

### Token Matcher

The `Matcher` allows you to find sequences of tokens based on pattern dictionaries:

```python
from spacy.matcher import Matcher
matcher = Matcher(nlp.vocab)

# Add pattern for two tokens: "iPhone" followed by "X"
pattern = [{"TEXT": "iPhone"}, {"TEXT": "X"}]
matcher.add("IPHONE_PATTERN", [pattern])

# Find matches in text
matches = matcher(doc)
for match_id, start, end in matches:
    matched_span = doc[start:end]
    print(matched_span.text)  # "iPhone X"
```

Patterns can match on lexical attributes, POS tags, and other token features:

```python
# Match a token with lemma "comprar" followed by a noun
pattern = [{"LEMMA": "comprar"}, {"POS": "NOUN"}]
```

Operators can be used to match tokens with varying frequencies:

| Operator | Description |
|----------|-------------|
| `!` | Negation: match 0 times |
| `?` | Optional: match 0 or 1 times |
| `+` | Match 1 or more times |
| `*` | Match 0 or more times |

Sources: [chapters/es/slides/chapter1_03_rule-based-matching.md:1-266]()

### Phrase Matcher

The `PhraseMatcher` is more efficient for matching large numbers of phrases:

```python
from spacy.matcher import PhraseMatcher
matcher = PhraseMatcher(nlp.vocab)

# Add patterns for country names
patterns = [nlp(country) for country in COUNTRIES]
matcher.add("COUNTRIES", patterns)

# Find matches in text
matches = matcher(doc)
```

Sources: [chapters/ja/chapter2.md:353-368]()

## Custom Components and Extensions

spaCy allows for extensive customization through pipeline components and extensions.

### Custom Pipeline Components

Custom components can be added to the pipeline to perform additional processing on `Doc` objects:

```python
@Language.component("custom_component")
def custom_component_function(doc):
    # Process the doc here
    # ...
    return doc

nlp.add_pipe("custom_component", before="ner")
```

Components can be added at different positions in the pipeline using `first=True`, `last=True`, `before`, or `after` parameters.

Sources: [chapters/ja/slides/chapter3_02_custom-pipeline-components.md:1-167]()

### Extension Attributes

spaCy allows adding custom attributes to `Doc`, `Token`, and `Span` objects:

```python
# Import extension classes
from spacy.tokens import Doc, Token, Span

# Set extensions
Token.set_extension("is_country", default=False)
Doc.set_extension("has_country", getter=get_has_country)
Span.set_extension("to_html", method=to_html)

# Access extensions
token._.is_country = True
has_country = doc._.has_country
html = span._.to_html("strong")
```

Three types of extensions are available:
1. **Attribute extensions**: Simple attributes with default values
2. **Property extensions**: Dynamic values computed by getter functions
3. **Method extensions**: Functions that can take arguments

Sources: [chapters/ja/slides/chapter3_03_extension-attributes.md:1-194]()

## Training and Updating Models

spaCy supports training and updating models with custom data.

```mermaid
flowchart TD
    Training["Training Data\n(.spacy format)"] --> Config["config.cfg"]
    Config --> CLI["spacy train"]
    CLI --> Model["Trained Model"]
    
    subgraph "Training Process"
        direction LR
        Initialize["Initialize weights"]
        Predict["Make predictions"]
        Compare["Compare to gold data"]
        Update["Update weights"]
        
        Initialize --> Predict
        Predict --> Compare
        Compare --> Update
        Update --> Predict
    end
```

The training process involves:
1. Collecting labeled examples
2. Converting them to spaCy's format
3. Creating a configuration file
4. Running the training process
5. Evaluating the model's performance

Sources: [chapters/ja/slides/chapter4_01_training-updating-models.md:1-268]()

### Training Data Format

Training data includes examples of what you want the model to predict:

```python
# Example for named entity recognition
doc = nlp("iPhone Xが発売される")
doc.ents = [Span(doc, 0, 2, label="GADGET")]
```

Data is split into training and evaluation sets, and converted to binary format using `DocBin`:

```python
train_docbin = DocBin(docs=train_docs)
train_docbin.to_disk("./train.spacy")
```

Sources: [chapters/ja/slides/chapter4_01_training-updating-models.md:87-246]()

## Performance and Scaling

spaCy includes features for efficiently processing large volumes of text:

```python
# Process multiple texts efficiently
docs = list(nlp.pipe(LOTS_OF_TEXTS))

# Process texts with context
for doc, context in nlp.pipe(data, as_tuples=True):
    doc._.metadata = context

# Use only the tokenizer
doc = nlp.make_doc("Hello world")

# Disable specific components
with nlp.select_pipes(disable=["parser"]):
    docs = list(nlp.pipe(texts))
```

Sources: [chapters/ja/slides/chapter3_04_scaling-performance.md:1-159]()

## Best Practices

When working with spaCy, consider these best practices:

1. **Data Structure Handling**: Work with native Token attributes instead of extracting strings prematurely
2. **Pipeline Management**: Disable components you don't need for better performance
3. **Training Models**:
   - Include examples of all relevant categories to prevent "catastrophic forgetting"
   - Design consistent and contextually distinguishable label schemes
   - Focus on training entity types that reflect local context
4. **Rule-Based Matching**: Use PhraseMatcher for large sets of exact phrases

Sources: [chapters/ja/slides/chapter4_03_training-best-practices.md:1-103]()

## Conclusion

spaCy provides a comprehensive framework for natural language processing, with a powerful combination of statistical models and rule-based approaches. Its well-designed data structures, customizable pipeline, and efficient processing capabilities make it suitable for a wide range of NLP tasks in production environments.

Sources: [chapters/ja/slides/chapter4_04_wrapping-up.md:1-95]()

---

# Page: Core Data Structures

# Core Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapters/es/chapter2.md](chapters/es/chapter2.md)
- [chapters/es/slides/chapter2_01_data-structures-1.md](chapters/es/slides/chapter2_01_data-structures-1.md)
- [chapters/es/slides/chapter2_02_data-structures-2.md](chapters/es/slides/chapter2_02_data-structures-2.md)
- [chapters/es/slides/chapter2_03_word-vectors-similarity.md](chapters/es/slides/chapter2_03_word-vectors-similarity.md)
- [chapters/es/slides/chapter2_04_models-rules.md](chapters/es/slides/chapter2_04_models-rules.md)
- [chapters/fr/chapter2.md](chapters/fr/chapter2.md)
- [chapters/fr/slides/chapter2_01_data-structures-1.md](chapters/fr/slides/chapter2_01_data-structures-1.md)
- [chapters/fr/slides/chapter2_02_data-structures-2.md](chapters/fr/slides/chapter2_02_data-structures-2.md)
- [chapters/fr/slides/chapter2_03_word-vectors-similarity.md](chapters/fr/slides/chapter2_03_word-vectors-similarity.md)
- [chapters/fr/slides/chapter2_04_models-rules.md](chapters/fr/slides/chapter2_04_models-rules.md)
- [exercises/fr/exc_02_13.py](exercises/fr/exc_02_13.py)
- [exercises/fr/solution_02_13.py](exercises/fr/solution_02_13.py)
- [exercises/fr/test_02_13.py](exercises/fr/test_02_13.py)
- [static/vocab_stringstore_es.png](static/vocab_stringstore_es.png)
- [static/vocab_stringstore_fr.png](static/vocab_stringstore_fr.png)

</details>



This document describes the fundamental data structures in spaCy: `Vocab`, `StringStore`, `Lexeme`, `Doc`, `Token`, and `Span`. These components form the foundation of all text processing in spaCy. Understanding these structures is essential for effective use of the library and for writing efficient spaCy code.

For information about processing pipelines that operate on these data structures, see [Processing Pipelines](#4.2).

## Vocabulary and String Store

The `Vocab` object is a shared container for data that can be reused across multiple documents. It's primarily accessed via `nlp.vocab`.

### Vocabulary Organization

```mermaid
flowchart TD
    nlp["nlp object"] --> Vocab["Vocab (nlp.vocab)"]
    Vocab --> StringStore["StringStore (nlp.vocab.strings)"]
    Vocab --> Lexemes["Lexemes (word entries)"]
    StringStore --> StringHash["String → Hash mapping"]
    StringStore --> HashString["Hash → String mapping"]
    Doc --> Vocab
    Token --> Lexemes
```

Sources:
- chapters/es/slides/chapter2_01_data-structures-1.md
- chapters/fr/slides/chapter2_01_data-structures-1.md

The `StringStore` is a bidirectional mapping between strings and their hash values. It allows spaCy to store each unique string only once, which dramatically reduces memory usage when processing large volumes of text.

```python
# Adding a string to the StringStore
nlp.vocab.strings.add("coffee")

# Getting the hash for a string
coffee_hash = nlp.vocab.strings["coffee"]

# Getting the string for a hash
coffee_string = nlp.vocab.strings[coffee_hash]
```

Hash values cannot be reversed if the string hasn't been seen before, which is why it's important to maintain a reference to the shared vocabulary:

```python
# This would raise an error if the string hasn't been seen
string = nlp.vocab.strings[hash_value]  # Error if hash not in vocab!
```

Sources:
- chapters/es/slides/chapter2_01_data-structures-1.md:30-36
- chapters/fr/slides/chapter2_01_data-structures-1.md:35-37

## Lexemes

Lexemes are vocabulary entries that contain context-independent information about a word.

```mermaid
flowchart LR
    Vocab["Vocab"] --> Lexeme["Lexeme (nlp.vocab['word'])"]
    Lexeme --> Text["lexeme.text (string form)"]
    Lexeme --> Orth["lexeme.orth (hash value)"]
    Lexeme --> Attributes["Lexical attributes (is_alpha, is_digit, etc.)"]
```

Sources:
- chapters/es/slides/chapter2_01_data-structures-1.md:97-117
- chapters/fr/slides/chapter2_01_data-structures-1.md:99-132

A lexeme can be accessed by looking up a word in the vocabulary:

```python
doc = nlp("I love coffee")
lexeme = nlp.vocab["coffee"]

# Lexeme attributes
print(lexeme.text)      # "coffee"
print(lexeme.orth)      # Hash value (integer)
print(lexeme.is_alpha)  # True
```

Lexemes do not have context-dependent attributes like part-of-speech tags, dependency labels, or entity types, as these depend on the word's usage in a specific sentence.

## Doc Object

The `Doc` object is the central data structure in spaCy. It's created when you process a text with the `nlp` object and owns the tokens that make up the processed text.

```mermaid
flowchart TD
    Text["Natural Language Text"] --> NLP["nlp() Pipeline"]
    NLP --> Doc["Doc Object"]
    Doc --> Tokens["Token Objects"]
    Doc --> Vocab["Shared Vocabulary (nlp.vocab)"]
    Doc --> |"doc[i:j]"| Spans["Span Objects"]
    Spans --> Tokens
```

Sources:
- chapters/es/slides/chapter2_02_data-structures-2.md
- chapters/fr/slides/chapter2_02_data-structures-2.md

### Creating a Doc

A `Doc` can be created automatically by processing text:

```python
doc = nlp("I love coffee")
```

Or manually by specifying the vocabulary, words, and spaces:

```python
from spacy.tokens import Doc
words = ["I", "love", "coffee"]
spaces = [True, True, False]
doc = Doc(nlp.vocab, words=words, spaces=spaces)
```

The spaces list indicates whether each token is followed by a space (True) or not (False).

Sources:
- chapters/es/slides/chapter2_02_data-structures-2.md:13-29
- chapters/es/chapter2.md:106-152
- chapters/fr/slides/chapter2_02_data-structures-2.md:13-44
- chapters/fr/chapter2.md:108-154

## Token Objects

Tokens represent individual words, punctuation, or whitespace in a `Doc`. They provide access to various attributes and methods for linguistic analysis.

```mermaid
flowchart LR
    Doc["Doc"] --> |"doc[i]"| Token["Token"]
    Token --> Text["token.text"]
    Token --> Pos["token.pos_ (part of speech)"]
    Token --> Dep["token.dep_ (dependency label)"]
    Token --> Head["token.head (syntactic head)"]
    Token --> I["token.i (token index)"]
    Token --> Lex["token.lex (lexeme)"]
```

Sources:
- chapters/es/chapter2.md:180-254
- chapters/fr/chapter2.md:183-257

Tokens are accessed by indexing into a Doc:

```python
doc = nlp("I love coffee")
token = doc[2]  # "coffee"

# Token attributes
print(token.text)      # "coffee"
print(token.pos_)      # Part of speech (e.g., "NOUN")
print(token.dep_)      # Dependency label (e.g., "dobj")
print(token.head.text) # "love"
```

## Span Objects

A `Span` is a slice of a `Doc` consisting of one or more tokens. It provides a convenient way to work with specific parts of a document.

```mermaid
flowchart TD
    Doc["Doc"] --> |"doc[start:end]"| Span["Span"]
    Span --> Tokens["Token Objects"]
    Span --> Start["span.start (start index)"]
    Span --> End["span.end (end index)"]
    Span --> Text["span.text"]
    Span --> Label["span.label_ (semantic category)"]
    Span --> Root["span.root (syntactic root token)"]
```

Sources:
- chapters/es/slides/chapter2_02_data-structures-2.md:47-87
- chapters/fr/slides/chapter2_02_data-structures-2.md:47-86

### Creating a Span

A Span can be created by slicing a Doc:

```python
doc = nlp("I love drinking hot coffee")
span = doc[2:5]  # "drinking hot coffee"
```

Or manually using the Span class:

```python
from spacy.tokens import Span
span = Span(doc, 2, 5, label="DRINK")
```

Spans are particularly useful for working with named entities:

```python
doc.ents = [Span(doc, 2, 5, label="DRINK")]
```

Sources:
- chapters/es/chapter2.md:153-178
- chapters/fr/chapter2.md:156-181

## Relationships Between Data Structures

The following diagram illustrates how the core data structures in spaCy are connected:

```mermaid
flowchart TD
    Text["Natural Language Text"] --> NLP["nlp() Pipeline"]
    NLP --> Doc["Doc Object"]
    Doc --> Tokens["Token Objects"]
    Doc --> |"doc[i:j]"| Spans["Span Objects"]
    Doc --> Vocab["Vocab Object (nlp.vocab)"]
    Vocab --> StringStore["StringStore (nlp.vocab.strings)"]
    Vocab --> Lexemes["Lexemes"]
    Tokens --> |"reference"| Lexemes
    Spans --> |"contain"| Tokens
```

Sources:
- chapters/es/slides/chapter2_01_data-structures-1.md:132-142
- chapters/fr/slides/chapter2_01_data-structures-1.md:138-148

### Example Data Flow

This diagram shows how text is processed through the data structures:

```mermaid
flowchart LR
    Text["\"Ines drinks coffee\""] --> NLP["nlp()"]
    NLP --> Doc["Doc"]
    
    subgraph VocabContainer["Vocab (shared)"]
        StringStore["StringStore"]
        Lexemes["Lexemes"]
    end
    
    Doc --> Token1["doc[0]: Token \"Ines\""]
    Doc --> Token2["doc[1]: Token \"drinks\""]
    Doc --> Token3["doc[2]: Token \"coffee\""]
    
    Token1 --> Lex1["Lexeme: \"Ines\""]
    Token2 --> Lex2["Lexeme: \"drinks\""]
    Token3 --> Lex3["Lexeme: \"coffee\""]
    
    Doc --> |"doc[0:2]"| Span1["Span: \"Ines drinks\""]
    
    Lexemes --- Lex1
    Lexemes --- Lex2
    Lexemes --- Lex3
    
    StringStore --- |"hash ↔ string"| Lexemes
```

Sources:
- chapters/es/slides/chapter2_01_data-structures-1.md:132-142
- chapters/fr/slides/chapter2_01_data-structures-1.md:138-148

### Memory Efficiency

- The vocabulary is shared across all `Doc` objects
- Strings are stored once in the `StringStore` and referenced by hash values
- Tokens reference lexemes for context-independent information

### Best Practices

| Practice | Description | Rationale |
|----------|-------------|-----------|
| Convert to strings late | Work with Doc, Span and Token objects as long as possible | Maintain access to linguistic annotations |
| Use token attributes | Access `token.i`, `token.pos_`, etc. directly | More efficient than creating separate lists |
| Share the vocabulary | Always pass `nlp.vocab` when creating Docs manually | Ensures consistent hashing and memory efficiency |

Sources:
- chapters/es/slides/chapter2_02_data-structures-2.md:90-113
- chapters/fr/slides/chapter2_02_data-structures-2.md:90-113

## Summary

Understanding spaCy's core data structures is essential for efficient text processing:

| Structure | Description | Key Attributes |
|-----------|-------------|----------------|
| **Vocab** | Shared container for strings and lexical data | `nlp.vocab`, `nlp.vocab.strings` |
| **StringStore** | Bidirectional string ↔ hash mapping | `nlp.vocab.strings["word"]`, `nlp.vocab.strings[hash]` |
| **Lexeme** | Context-independent word properties | `nlp.vocab["word"]`, `lexeme.text`, `lexeme.is_alpha` |
| **Doc** | Container for processed text | `doc[i]`, `doc[i:j]`, `doc.ents` |
| **Token** | Individual word with linguistic annotations | `token.text`, `token.pos_`, `token.dep_` |
| **Span** | Slice of a Doc with start and end indices | `span.text`, `span.root`, `span.label_` |

These structures work together to provide a memory-efficient and feature-rich foundation for natural language processing tasks.

---

# Page: Processing Pipelines

# Processing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapters/es/chapter3.md](chapters/es/chapter3.md)
- [chapters/es/slides/chapter3_01_processing-pipelines.md](chapters/es/slides/chapter3_01_processing-pipelines.md)
- [chapters/es/slides/chapter3_02_custom-pipeline-components.md](chapters/es/slides/chapter3_02_custom-pipeline-components.md)
- [chapters/es/slides/chapter3_03_extension-attributes.md](chapters/es/slides/chapter3_03_extension-attributes.md)
- [chapters/es/slides/chapter3_04_scaling-performance.md](chapters/es/slides/chapter3_04_scaling-performance.md)
- [chapters/pt/chapter2.md](chapters/pt/chapter2.md)
- [chapters/pt/chapter3.md](chapters/pt/chapter3.md)
- [chapters/pt/chapter4.md](chapters/pt/chapter4.md)
- [chapters/pt/slides/chapter1_01_introduction-to-spacy.md](chapters/pt/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/pt/slides/chapter1_03_rule-based-matching.md](chapters/pt/slides/chapter1_03_rule-based-matching.md)
- [chapters/pt/slides/chapter2_01_data-structures-1.md](chapters/pt/slides/chapter2_01_data-structures-1.md)
- [chapters/pt/slides/chapter2_03_word-vectors-similarity.md](chapters/pt/slides/chapter2_03_word-vectors-similarity.md)
- [chapters/pt/slides/chapter3_01_processing-pipelines.md](chapters/pt/slides/chapter3_01_processing-pipelines.md)
- [chapters/pt/slides/chapter3_02_custom-pipeline-components.md](chapters/pt/slides/chapter3_02_custom-pipeline-components.md)
- [chapters/pt/slides/chapter3_03_extension-attributes.md](chapters/pt/slides/chapter3_03_extension-attributes.md)
- [chapters/pt/slides/chapter3_04_scaling-performance.md](chapters/pt/slides/chapter3_04_scaling-performance.md)
- [chapters/pt/slides/chapter4_01_training-updating-models.md](chapters/pt/slides/chapter4_01_training-updating-models.md)
- [chapters/pt/slides/chapter4_02_training-loop.md](chapters/pt/slides/chapter4_02_training-loop.md)
- [exercises/es/test_03_10_01.py](exercises/es/test_03_10_01.py)
- [exercises/es/test_03_11.py](exercises/es/test_03_11.py)
- [exercises/es/test_03_12.py](exercises/es/test_03_12.py)
- [exercises/es/test_03_14_02.py](exercises/es/test_03_14_02.py)
- [exercises/es/test_03_15.py](exercises/es/test_03_15.py)

</details>



This document covers the processing pipeline architecture in spaCy, explaining how text is processed through a sequence of components to create annotated document objects. Processing pipelines are a core concept in spaCy, allowing for modular text processing where each component adds specific linguistic annotations to the document.

## Pipeline Architecture

When you call the `nlp` object on a text, spaCy performs a series of operations organized in a pipeline.

```mermaid
flowchart LR
    Text["Text Input"] --> Tokenizer["Tokenizer"]
    Tokenizer --> Doc["Doc Object"]
    subgraph "Pipeline Components"
        direction LR
        Doc --> Comp1["Component 1"] 
        Comp1 --> Comp2["Component 2"]
        Comp2 --> CompN["Component N"]
    end
    CompN --> ProcessedDoc["Processed Doc"]
```

Sources: [chapters/es/slides/chapter3_01_processing-pipelines.md:15-36]

1. **Tokenization**: The input text is first processed by the tokenizer, which splits it into individual tokens and creates a `Doc` object.
2. **Component Application**: The `Doc` object is then passed through a series of pipeline components sequentially. Each component performs specific linguistic analysis.
3. **Result**: Finally, the fully processed `Doc` object is returned, containing all annotations added by the pipeline components.

## Built-in Pipeline Components

spaCy provides several built-in pipeline components that add different types of linguistic annotations.

```mermaid
flowchart TD
    Doc["Doc Object"] --> Pipeline["Pipeline Components"]
    
    subgraph "Built-in Components"
        direction TB
        Pipeline --> Tagger["tagger"]
        Pipeline --> Parser["parser"]
        Pipeline --> NER["ner"]
        Pipeline --> TextCat["textcat"]
    end
    
    subgraph "Added Attributes"
        direction TB
        Tagger --> TaggerAttr["Token.tag, Token.pos"]
        Parser --> ParserAttr["Token.dep, Token.head\nDoc.sents, Doc.noun_chunks"]
        NER --> NERAttr["Doc.ents\nToken.ent_iob, Token.ent_type"]
        TextCat --> TextCatAttr["Doc.cats"]
    end
```

Sources: [chapters/es/slides/chapter3_01_processing-pipelines.md:38-71]

| Component | Description | Created Attributes |
|-----------|-------------|-------------------|
| **tagger** | Part-of-speech tagger | `Token.tag`, `Token.pos` |
| **parser** | Dependency parser | `Token.dep`, `Token.head`, `Doc.sents`, `Doc.noun_chunks` |
| **ner** | Named entity recognizer | `Doc.ents`, `Token.ent_iob`, `Token.ent_type` |
| **textcat** | Text classifier | `Doc.cats` |

The exact components in your pipeline depend on the model you've loaded. Not all models include all components; for example, the text classifier is not included in the default pre-trained models.

## Pipeline Configuration

Pipeline components are defined in the model's configuration file (`config.cfg`) and loaded when you create an `nlp` object.

```mermaid
flowchart TD
    Config["config.cfg"] --> NLP["nlp object"]
    NLP --> Vocab["Shared Vocabulary"]
    NLP --> Components["Pipeline Components"]
    Components --> BinaryData["Binary Model Data"]
```

Sources: [chapters/es/slides/chapter3_01_processing-pipelines.md:73-91]

The configuration file specifies:
- The language
- The pipeline components and their order
- Component-specific settings

When a model is loaded, the components are instantiated according to this configuration, and the binary model data is loaded into each component.

## Pipeline Inspection

spaCy provides attributes to inspect the pipeline components:

```python
# Get names of components in the pipeline
print(nlp.pipe_names)
# Example output: ['tagger', 'parser', 'ner']

# Get tuples of (name, component)
print(nlp.pipeline)
# Example output: [('tagger', <spacy.pipeline.Tagger>), 
#                 ('parser', <spacy.pipeline.DependencyParser>),
#                 ('ner', <spacy.pipeline.EntityRecognizer>)]
```

Sources: [chapters/es/slides/chapter3_01_processing-pipelines.md:93-125]

## Custom Pipeline Components

You can extend spaCy's functionality by creating custom pipeline components. A custom component is a function that:
1. Takes a `Doc` object as input
2. Performs some processing on the document
3. Returns the modified `Doc` object

### Component Definition

```python
from spacy.language import Language

@Language.component("custom_component")
def custom_component(doc):
    # Process the doc here
    return doc
```

### Adding Components to the Pipeline

```python
# Add to the end of the pipeline (default)
nlp.add_pipe("custom_component")

# Add to the beginning of the pipeline
nlp.add_pipe("custom_component", first=True)

# Add before a specific component
nlp.add_pipe("custom_component", before="ner")

# Add after a specific component
nlp.add_pipe("custom_component", after="tagger")
```

```mermaid
flowchart LR
    Text["Input Text"] --> Tokenizer["Tokenizer"]
    Tokenizer --> First["first=True"]
    First --> Comp1["Component 1"]
    Comp1 --> Before["before='ner'"]
    Before --> NER["NER"]
    NER --> After["after='tagger'"]
    After --> Last["last=True (default)"]
```

Sources: [chapters/es/slides/chapter3_02_custom-pipeline-components.md:40-106]

### Example Custom Component

```python
@Language.component("custom_component")
def custom_component(doc):
    # Print the document length
    print("Doc length:", len(doc))
    # Return the doc
    return doc

nlp.add_pipe("custom_component", first=True)
doc = nlp("Hello world!")
# Output: Doc length: 3
```

Sources: [chapters/es/slides/chapter3_02_custom-pipeline-components.md:107-192]

## Scaling and Performance Optimization

When processing large volumes of text, you can optimize performance in several ways:

### Using nlp.pipe for Batch Processing

```python
# Less efficient
docs = [nlp(text) for text in LOTS_OF_TEXTS]

# More efficient
docs = list(nlp.pipe(LOTS_OF_TEXTS))
```

The `nlp.pipe` method processes texts as a stream and is much more efficient for processing multiple texts.

Sources: [chapters/es/slides/chapter3_04_scaling-performance.md:12-42]

### Passing Context with Documents

You can pass additional metadata with texts by using tuples:

```python
data = [
    ("This is a text", {"id": 1, "page_number": 15}),
    ("And another text", {"id": 2, "page_number": 16}),
]

for doc, context in nlp.pipe(data, as_tuples=True):
    print(doc.text, context["page_number"])
```

Sources: [chapters/es/slides/chapter3_04_scaling-performance.md:45-101]

### Using Only the Tokenizer

If you only need to tokenize text without running the full pipeline:

```python
# Less efficient (runs full pipeline)
doc = nlp("Hello world!")

# More efficient (only tokenizes)
doc = nlp.make_doc("Hello world!")
```

Sources: [chapters/es/slides/chapter3_04_scaling-performance.md:103-143]

### Disabling Pipeline Components

Temporarily disable specific components when they're not needed:

```python
# Disable tagger and parser, only run NER
with nlp.select_pipes(disable=["tagger", "parser"]):
    doc = nlp(text)
    print(doc.ents)
```

Sources: [chapters/es/slides/chapter3_04_scaling-performance.md:143-173]

## Integration with Other Systems

Processing pipelines can be combined with other spaCy features like extension attributes and matchers to create powerful NLP systems. Pipeline components can:

- Add custom metadata to documents through extension attributes
- Use matchers to find specific patterns in text
- Transform document annotations for downstream processing

This modular approach allows for flexible and extensible natural language processing systems.

---

# Page: Rule-Based Matching

# Rule-Based Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/es/exc_01_09.py](exercises/es/exc_01_09.py)
- [exercises/es/exc_01_11.py](exercises/es/exc_01_11.py)
- [exercises/es/exc_01_12_01.py](exercises/es/exc_01_12_01.py)
- [exercises/es/exc_01_12_02.py](exercises/es/exc_01_12_02.py)
- [exercises/es/exc_01_12_03.py](exercises/es/exc_01_12_03.py)
- [exercises/es/solution_01_09.py](exercises/es/solution_01_09.py)
- [exercises/es/solution_01_11.py](exercises/es/solution_01_11.py)
- [exercises/es/solution_01_12_01.py](exercises/es/solution_01_12_01.py)
- [exercises/es/solution_01_12_02.py](exercises/es/solution_01_12_02.py)
- [exercises/es/solution_01_12_03.py](exercises/es/solution_01_12_03.py)
- [exercises/es/test_01_09.py](exercises/es/test_01_09.py)
- [exercises/es/test_01_11.py](exercises/es/test_01_11.py)
- [exercises/es/test_general.py](exercises/es/test_general.py)
- [exercises/fr/exc_01_09.py](exercises/fr/exc_01_09.py)
- [exercises/fr/exc_01_11.py](exercises/fr/exc_01_11.py)
- [exercises/fr/solution_01_09.py](exercises/fr/solution_01_09.py)
- [exercises/fr/solution_01_11.py](exercises/fr/solution_01_11.py)
- [exercises/fr/test_01_09.py](exercises/fr/test_01_09.py)
- [exercises/fr/test_01_11.py](exercises/fr/test_01_11.py)
- [exercises/fr/test_general.py](exercises/fr/test_general.py)

</details>



## Purpose and Scope

This document describes spaCy's rule-based matching system, which provides capabilities for finding words and phrases in text based on flexible patterns. Rule-based matching serves as a powerful tool for information extraction that complements statistical models. While named entity recognition (covered in [Core Data Structures](#4.1)) identifies entities based on statistical patterns learned during training, rule-based matching allows developers to explicitly define patterns to find specific textual content.

## Overview of Rule-Based Matching in spaCy

Rule-based matching in spaCy centers around the `Matcher` class, which allows you to define patterns to match sequences of tokens in processed text. This provides a more flexible alternative to regular expressions, as it can match on linguistic annotations like part-of-speech tags, dependencies, and token attributes beyond just the text.

```mermaid
flowchart LR
    subgraph "Rule-Based Matching Flow"
        Text["Text Input"] --> NLP["nlp object"]
        NLP --> Doc["Doc object"]
        
        subgraph "Pattern Definition"
            PatternRules["Token Patterns"] --> Matcher["spacy.matcher.Matcher"]
        end
        
        Doc --> Matcher
        Matcher --> Matches["Matches\n(match_id, start, end)"]
        Matches --> Spans["Doc Spans"]
    end
```

Sources: [exercises/es/solution_01_11.py:1-23](), [exercises/fr/solution_01_11.py:1-20]()

## The Matcher API

The `Matcher` is initialized with a shared vocabulary and patterns are added to it. When applied to a document, it returns a list of matches that can be used to extract spans from the document.

```mermaid
classDiagram
    class Matcher {
        +vocab: Vocab
        +__init__(vocab)
        +add(match_id, patterns)
        +__call__(doc) list
        +remove(match_id)
    }
    
    class Pattern {
        +List~Dict~
    }
    
    class Match {
        +match_id: int
        +start: int
        +end: int
    }
    
    Matcher o-- Pattern : contains
    Matcher --> Match : returns
```

Sources: [exercises/es/solution_01_11.py:3-22](), [exercises/fr/solution_01_11.py:3-19]()

### Initialization and Basic Usage

To use the Matcher:

1. Import the Matcher class from spacy.matcher
2. Initialize it with a shared vocabulary (usually from your nlp pipeline)
3. Define patterns
4. Add patterns to the matcher
5. Call the matcher on a Doc object

```
from spacy.matcher import Matcher

matcher = Matcher(nlp.vocab)
pattern = [{"TEXT": "adidas"}, {"TEXT": "pro"}]
matcher.add("ADIDAS_PRO_PATTERN", [pattern])
matches = matcher(doc)
```

Sources: [exercises/es/solution_01_11.py:3-22]()

## Pattern Definition Syntax

Patterns are defined as lists of dictionaries, where each dictionary represents a token to match. The dictionary keys are token attributes (like TEXT, LEMMA, POS) and the values are the expected values for those attributes.

### Basic Pattern Structure

```
pattern = [
    {"ATTRIBUTE1": "value1"},  # First token to match
    {"ATTRIBUTE2": "value2"}   # Second token to match
]
```

### Common Token Attributes

| Attribute    | Description                               | Example                       |
|--------------|-------------------------------------------|-------------------------------|
| TEXT         | Exact text of token                       | `{"TEXT": "iOS"}`             |
| LOWER        | Lowercase text of token                   | `{"LOWER": "apple"}`          |
| LEMMA        | Base form of the word                     | `{"LEMMA": "descargar"}`      |
| POS          | Part-of-speech tag                        | `{"POS": "NOUN"}`             |
| TAG          | Fine-grained part-of-speech tag           | `{"TAG": "NNS"}`              |
| DEP          | Syntactic dependency relation             | `{"DEP": "nsubj"}`            |
| IS_DIGIT     | Token is a digit                          | `{"IS_DIGIT": True}`          |
| IS_PUNCT     | Token is punctuation                      | `{"IS_PUNCT": True}`          |

Sources: [exercises/es/solution_01_12_01.py:15-17](), [exercises/es/solution_01_12_02.py:14-15]()

### Quantifiers

Patterns can include quantifiers to specify optional or repeated tokens:

| Operator | Description                  | Example                                    |
|----------|------------------------------|-------------------------------------------|
| ?        | Optional (0 or 1)            | `{"POS": "ADJ", "OP": "?"}`               |
| +        | 1 or more                    | `{"POS": "NOUN", "OP": "+"}`              |
| *        | 0 or more                    | `{"LOWER": "very", "OP": "*"}`            |
| !        | Negation (not)               | `{"LEMMA": "be", "OP": "!"}`              |

Sources: [exercises/es/solution_01_12_03.py:12-13]()

## Pattern Examples

### Text-Based Matching

This pattern matches "iOS" followed by a digit:

```
pattern = [{"TEXT": "iOS"}, {"IS_DIGIT": True}]
```

This would match phrases like "iOS 7", "iOS 11", etc.

Sources: [exercises/es/solution_01_12_01.py:15-17]()

### Lemma-Based Matching

This pattern matches any form of the verb "descargar" followed by a proper noun:

```
pattern = [{"LEMMA": "descargar"}, {"POS": "PROPN"}]
```

This would match phrases like "descargué Fortnite", "descargando Minecraft", etc.

Sources: [exercises/es/solution_01_12_02.py:14-15]()

### POS-Based Matching with Quantifiers

This pattern matches a noun followed by one or two adjectives:

```
pattern = [{"POS": "NOUN"}, {"POS": "ADJ"}, {"POS": "ADJ", "OP": "?"}]
```

This would match phrases like "lecciones virtuales" or "tecnologías avanzadas gratuitas".

Sources: [exercises/es/solution_01_12_03.py:12-13]()

## Working with Match Results

When you call the matcher on a document, it returns a list of tuples in the format `(match_id, start, end)`:

- `match_id`: The ID of the pattern that matched (as passed to `matcher.add()`)
- `start`: The start index of the matched span
- `end`: The end index of the matched span (exclusive)

You can use these indices to extract the matched span from the document:

```
for match_id, start, end in matches:
    matched_span = doc[start:end]
    print(matched_span.text)
```

Sources: [exercises/es/solution_01_11.py:21-23](), [exercises/es/solution_01_12_01.py:24-26]()

## Integration with spaCy Pipeline

Rule-based matching integrates with the spaCy pipeline, allowing you to match patterns on documents that have been processed with spaCy's linguistic annotations.

```mermaid
flowchart TD
    Text["Text Input"] --> NLP["nlp(text)"]
    NLP --> Doc["Doc Object"]
    
    Doc --> Tokenization["Tokenization"]
    Tokenization --> POS["Part-of-Speech Tagging"]
    POS --> Dependency["Dependency Parsing"]
    Dependency --> NER["Named Entity Recognition"]
    
    subgraph "Rule-Based Matching"
        PatternDef["Pattern Definition"] --> Matcher["spacy.matcher.Matcher"]
        Doc --> Matcher
        Matcher --> MatchResults["Match Results"]
    end
    
    MatchResults --> EntityExtraction["Entity Extraction"]
    MatchResults --> RelationExtraction["Relation Extraction"]
    MatchResults --> CustomProcessing["Custom Processing"]
```

Sources: [exercises/es/test_01_11.py:1-36](), [exercises/fr/test_01_11.py:1-36]()

## Use Cases for Rule-Based Matching

Rule-based matching is particularly useful for:

1. **Finding entities that statistical models miss**: As seen in the examples where "adidas pro" or "x pro" aren't recognized by the named entity recognizer but can be found with patterns.

2. **Domain-specific terminology**: When you need to extract specific terms or phrases that are important in your domain.

3. **Complex linguistic patterns**: When you need to match based on a combination of text, part of speech, and other linguistic features.

4. **Data preprocessing**: To clean or transform text before further processing.

5. **Rule-based information extraction**: For extracting structured information following known patterns.

Sources: [exercises/es/test_01_09.py:1-10](), [exercises/fr/test_01_09.py:1-10]()

## Limitations

While rule-based matching is powerful, it has limitations:

1. Requires manual pattern definition
2. May not scale well for very large or diverse pattern sets
3. Lacks the flexibility of statistical models for handling variations
4. Maintenance can become complex as patterns grow

For more complex information extraction tasks, rule-based matching is often combined with statistical models or used as part of a larger pipeline.

For more information about using these capabilities with specific NLP tasks, see [Processing Pipelines](#4.2) and [Training and Updating Models](#4.4).

---

# Page: Training and Updating Models

# Training and Updating Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapters/de/chapter4.md](chapters/de/chapter4.md)
- [chapters/de/slides/chapter4_01_training-updating-models.md](chapters/de/slides/chapter4_01_training-updating-models.md)
- [chapters/de/slides/chapter4_02_running-training.md](chapters/de/slides/chapter4_02_running-training.md)
- [chapters/de/slides/chapter4_03_training-best-practices.md](chapters/de/slides/chapter4_03_training-best-practices.md)
- [chapters/de/slides/chapter4_04_wrapping-up.md](chapters/de/slides/chapter4_04_wrapping-up.md)
- [chapters/en/chapter4.md](chapters/en/chapter4.md)
- [chapters/en/slides/chapter4_01_training-updating-models.md](chapters/en/slides/chapter4_01_training-updating-models.md)
- [chapters/en/slides/chapter4_02_running-training.md](chapters/en/slides/chapter4_02_running-training.md)
- [chapters/en/slides/chapter4_03_training-best-practices.md](chapters/en/slides/chapter4_03_training-best-practices.md)
- [chapters/en/slides/chapter4_04_wrapping-up.md](chapters/en/slides/chapter4_04_wrapping-up.md)
- [chapters/es/chapter4.md](chapters/es/chapter4.md)
- [chapters/es/slides/chapter4_01_training-updating-models.md](chapters/es/slides/chapter4_01_training-updating-models.md)
- [chapters/es/slides/chapter4_02_running-training.md](chapters/es/slides/chapter4_02_running-training.md)
- [chapters/es/slides/chapter4_03_training-best-practices.md](chapters/es/slides/chapter4_03_training-best-practices.md)
- [chapters/es/slides/chapter4_04_wrapping-up.md](chapters/es/slides/chapter4_04_wrapping-up.md)
- [exercises/de/config_gadget.cfg](exercises/de/config_gadget.cfg)
- [exercises/de/dev_gadget.spacy](exercises/de/dev_gadget.spacy)
- [exercises/de/exc_04_07_01.sh](exercises/de/exc_04_07_01.sh)
- [exercises/de/exc_04_07_02.sh](exercises/de/exc_04_07_02.sh)
- [exercises/de/exc_04_08.sh](exercises/de/exc_04_08.sh)
- [exercises/de/exc_04_11.py](exercises/de/exc_04_11.py)
- [exercises/de/solution_04_07_01.sh](exercises/de/solution_04_07_01.sh)
- [exercises/en/exc_04_07_01.sh](exercises/en/exc_04_07_01.sh)
- [exercises/en/exc_04_07_02.sh](exercises/en/exc_04_07_02.sh)
- [exercises/en/exc_04_08.sh](exercises/en/exc_04_08.sh)
- [exercises/en/solution_04_07_01.sh](exercises/en/solution_04_07_01.sh)
- [exercises/en/solution_04_08.sh](exercises/en/solution_04_08.sh)
- [exercises/en/solution_04_11.py](exercises/en/solution_04_11.py)
- [exercises/es/exc_04_07_01.sh](exercises/es/exc_04_07_01.sh)
- [exercises/es/exc_04_07_02.sh](exercises/es/exc_04_07_02.sh)
- [exercises/es/exc_04_08.sh](exercises/es/exc_04_08.sh)
- [exercises/es/exc_04_11.py](exercises/es/exc_04_11.py)
- [exercises/es/solution_04_07_01.sh](exercises/es/solution_04_07_01.sh)
- [static/training_es.png](static/training_es.png)

</details>



This page documents the process of training and updating statistical models in spaCy, particularly for named entity recognition. It covers how to create training data, configure the training process, run the training, and implement best practices for model development. For information about using pre-trained models, see [Processing Pipelines](#4.2).

## How Training Works

The training process in spaCy involves updating model weights through gradient-based learning on annotated examples.

```mermaid
flowchart LR
    subgraph "Training Process"
        direction LR
        A["Initialize model weights"] --> B["Predict using current weights"]
        B --> C["Compare predictions to true labels"]
        C --> D["Calculate gradient (error)"]
        D --> E["Update weights slightly"]
        E --> B
    end
    
    Training["Training Data"] --> B
    C --> F["Continue until model stops improving"]
    F --> G["Trained Model"]
```

The training process consists of several key steps:
1. **Initialization**: Random initialization of model weights
2. **Prediction**: Model predicts labels for examples with current weights
3. **Comparison**: Predictions are compared with the correct annotations
4. **Gradient calculation**: Calculate how weights should change to reduce error
5. **Update**: Make small adjustments to the weights
6. **Repeat**: Continue this process in batches across the entire dataset

Each full pass through the training data is called an "epoch". Multiple epochs are typically needed to achieve optimal performance.

Sources: [chapters/en/slides/chapter4_01_training-updating-models.md:41-66](). [chapters/es/slides/chapter4_01_training-updating-models.md:44-68]()

## Training Data Requirements

Training and evaluating a model requires two types of data:
- **Training data**: Used to update model weights
- **Evaluation data** (also called development data): Used to assess model performance on unseen examples

```mermaid
flowchart TD
    subgraph "Training Data Pipeline"
        direction LR
        A["Annotated Documents"] --> B["Split Data"]
        B --> C1["Training Set"]
        B --> C2["Evaluation Set"]
        C1 --> D1["DocBin (train.spacy)"]
        C2 --> D2["DocBin (dev.spacy)"]
    end
    
    subgraph "Training Format"
        E["Doc with Annotations"] --> F["doc.ents = [Span(doc, start, end, label)]"]
    end
```

For named entity recognition, the training data must include:
- Text examples with proper context
- Entity spans with their label types 
- Examples of text without entities (negative examples)

Each training example is provided as a `Doc` object with entity spans annotated in the `doc.ents` attribute. Entity spans are created using the `Span` class, specifying the start and end token indices and the entity label.

Sources: [chapters/en/slides/chapter4_01_training-updating-models.md:96-115](). [chapters/en/slides/chapter4_01_training-updating-models.md:190-265]()

### Creating Training Data

Training data is typically stored in the binary `.spacy` format using the `DocBin` container:

```python
# Create a Doc with entity spans
doc = nlp("iPhone X is coming")
doc.ents = [Span(doc, 0, 2, label="GADGET")]

# Create DocBin and save to disk
train_docbin = DocBin(docs=[doc])
train_docbin.to_disk("./train.spacy")
```

The `DocBin` efficiently serializes multiple `Doc` objects for training. Existing data in other formats (CoNLL, IOB, etc.) can be converted using spaCy's `convert` command.

Sources: [chapters/en/slides/chapter4_01_training-updating-models.md:190-276](). [chapters/en/chapter4.md:59-98]()

## Training Configuration

spaCy uses a configuration file (typically named `config.cfg`) as the "single source of truth" for all training settings.

```mermaid
flowchart TD
    subgraph "Training Configuration Structure"
        direction TB
        A["config.cfg"] --> B1["nlp settings"]
        A --> B2["components settings"]
        A --> B3["training settings"]
        A --> B4["paths settings"]
        
        B1 --> C1["language, pipeline, batch_size"]
        B2 --> C2["component configuration (e.g., ner)"]
        B3 --> C3["optimizer, batcher, dropout"]
        B4 --> C4["training/evaluation data paths"]
    end
```

The configuration file defines:
- How to initialize the `nlp` object
- Which pipeline components to include and their settings
- Training hyperparameters and optimization settings
- Paths to training and evaluation data

You can generate a default configuration using the `init config` command:

```bash
python -m spacy init config ./config.cfg --lang en --pipeline ner
```

Sources: [chapters/en/slides/chapter4_02_running-training.md:15-75](). [chapters/en/chapter4.md:109-147]()

## Running the Training

spaCy provides a command-line interface (CLI) for running the training process:

```mermaid
flowchart LR
    subgraph "Training Workflow"
        direction TB
        A["init config"] --> B["config.cfg"]
        B --> C["train command"]
        D1["train.spacy"] --> C
        D2["dev.spacy"] --> C
        C --> E["model-best & model-last"]
    end
```

The basic training command:

```bash
python -m spacy train ./config.cfg --output ./output \
    --paths.train train.spacy --paths.dev dev.spacy
```

Parameters:
- `train`: The command to run
- `config.cfg`: Path to configuration file
- `--output`: Directory for saving trained pipeline
- `--paths.train`: Path to training data
- `--paths.dev`: Path to evaluation data

During training, spaCy displays progress including:
- Current epoch number
- Loss values
- Precision, recall, and F-score for entities
- Combined score for overall performance

Training continues until the model stops improving or reaches the maximum iterations.

Sources: [chapters/en/slides/chapter4_02_running-training.md:112-170](). [chapters/en/chapter4.md:180-211]()

## Using the Trained Model

After training, spaCy saves two versions of the model:
- `model-last`: The most recently trained pipeline
- `model-best`: The pipeline with the best evaluation score

You can load and use the trained model just like any pre-trained spaCy pipeline:

```python
import spacy

nlp = spacy.load("./output/model-best")
doc = nlp("iPhone 11 vs iPhone 8: What's the difference?")
print(doc.ents)
```

For distribution, you can package your model as an installable Python package:

```bash
python -m spacy package ./output/model-best ./packages \
    --name my_model --version 1.0.0
```

Sources: [chapters/en/slides/chapter4_02_running-training.md:196-244](). [chapters/en/chapter4.md:211-229]()

## Training Best Practices

### Common Challenges and Solutions

#### 1. Catastrophic Forgetting

**Problem**: When updating an existing model with new data, especially new labels, the model may "forget" previously learned categories.

**Solution**: Mix in examples of previously correctly predicted categories when training on new categories. For example, when training a new entity type like "WEBSITE", include examples of existing entity types like "PERSON".

```mermaid
flowchart LR
    subgraph "Preventing Catastrophic Forgetting"
        direction TB
        A["Original Model"] --> B["Extract correctly predicted entities"]
        C["New training examples"] --> D["Combined training data"]
        B --> D
        D --> E["Update model"]
    end
```

Sources: [chapters/en/slides/chapter4_03_training-best-practices.md:20-58](). [chapters/es/slides/chapter4_03_training-best-practices.md:20-61]()

#### 2. Label Scheme Design

**Problem**: Models struggle when the label scheme is too specific or inconsistent, as they predict based on local context.

**Solution**: Design label schemes carefully:
- Choose categories reflected in local context
- Use more generic categories rather than overly specific ones
- Apply rule-based systems after entity recognition to further refine generic categories

**Example**:

Bad label scheme:
```python
LABELS = ["ADULT_SHOES", "CHILDRENS_SHOES", "BANDS_I_LIKE"]
```

Better label scheme:
```python
LABELS = ["CLOTHING", "BAND"]
```

Sources: [chapters/en/slides/chapter4_03_training-best-practices.md:62-113](). [chapters/es/slides/chapter4_03_training-best-practices.md:65-122]()

## Evaluation and Iteration

Model performance is measured by comparing predictions on the evaluation data to the correct annotations. Metrics include:
- **Precision**: Percentage of predicted entities that are correct
- **Recall**: Percentage of actual entities that were predicted
- **F-score**: Harmonic mean of precision and recall

Training is an iterative process - if results aren't satisfactory, you might need to:
1. Adjust the label scheme
2. Add more training examples
3. Modify training hyperparameters
4. Include better examples of problematic cases

Sources: [chapters/en/chapter4.md:223-256](). [chapters/es/chapter4.md:229-266]()

## Additional Training Capabilities

In addition to named entity recognition, spaCy supports training other pipeline components:
- Part-of-speech tagger
- Dependency parser
- Text classifier

The training process follows the same general workflow, but with component-specific configurations and annotations.

Sources: [chapters/en/slides/chapter4_04_wrapping-up.md:54-71](). [chapters/es/slides/chapter4_04_wrapping-up.md:59-78]()

---

# Page: Exercise System

# Exercise System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [exercises/es/exc_01_09.py](exercises/es/exc_01_09.py)
- [exercises/es/exc_01_11.py](exercises/es/exc_01_11.py)
- [exercises/es/exc_01_12_01.py](exercises/es/exc_01_12_01.py)
- [exercises/es/exc_01_12_02.py](exercises/es/exc_01_12_02.py)
- [exercises/es/exc_01_12_03.py](exercises/es/exc_01_12_03.py)
- [exercises/es/solution_01_09.py](exercises/es/solution_01_09.py)
- [exercises/es/solution_01_11.py](exercises/es/solution_01_11.py)
- [exercises/es/solution_01_12_01.py](exercises/es/solution_01_12_01.py)
- [exercises/es/solution_01_12_02.py](exercises/es/solution_01_12_02.py)
- [exercises/es/solution_01_12_03.py](exercises/es/solution_01_12_03.py)
- [exercises/es/test_01_09.py](exercises/es/test_01_09.py)
- [exercises/es/test_01_11.py](exercises/es/test_01_11.py)
- [exercises/es/test_general.py](exercises/es/test_general.py)
- [exercises/fr/exc_01_09.py](exercises/fr/exc_01_09.py)
- [exercises/fr/exc_01_11.py](exercises/fr/exc_01_11.py)
- [exercises/fr/solution_01_09.py](exercises/fr/solution_01_09.py)
- [exercises/fr/solution_01_11.py](exercises/fr/solution_01_11.py)
- [exercises/fr/test_01_09.py](exercises/fr/test_01_09.py)
- [exercises/fr/test_01_11.py](exercises/fr/test_01_11.py)
- [exercises/fr/test_general.py](exercises/fr/test_general.py)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [static/social.jpg](static/social.jpg)

</details>



This document explains the Exercise System used by the spaCy course platform, which enables interactive code exercises where learners write, run, and validate Python code directly in the browser. The system consists of structured exercise, solution, and test files, processed through a templating mechanism and executed within a Jupyter environment.

## File Organization

Exercise files are organized by language in the `/exercises` directory:

```mermaid
flowchart TD
    Root["exercises/"] --> Languages["Language Directories"]
    Languages --> EN["en/"]
    Languages --> ES["es/"]
    Languages --> FR["fr/"]
    Languages --> Other["de/, ja/, zh/, pt/"]
    
    EN --> ExcFiles["exc_XX_YY_ZZ.py"]
    EN --> SolFiles["solution_XX_YY_ZZ.py"]
    EN --> TestFiles["test_XX_YY_ZZ.py"]
    
    TestFiles --> TestFunction["test() function"]
    TestFunction --> WasabiMsgs["__msg__ messages"]
```

Each exercise consists of three files with matching identifiers:

| File Type | Naming Pattern | Purpose |
|-----------|----------------|---------|
| Exercise | `exc_XX_YY_ZZ.py` | Contains code with `____` placeholders for users to complete |
| Solution | `solution_XX_YY_ZZ.py` | Contains the complete solution code |
| Test | `test_XX_YY_ZZ.py` | Contains a `test()` function with assertions to validate solutions |

Sources: [exercises/es/exc_01_09.py](), [exercises/es/solution_01_09.py](), [exercises/es/test_01_09.py]()

## Code Execution Flow

When a user submits their code solution, the system processes it as follows:

```mermaid
sequenceDiagram
    participant User
    participant CodeBlock as "CodeBlock Component"
    participant Template as "testTemplate (meta.json)"
    participant Juniper as "Juniper.js"
    participant Binder as "Binder Service"
    participant Jupyter as "Jupyter Kernel"
    
    User->>CodeBlock: Submits solution code
    CodeBlock->>Template: Passes user code
    Template->>Template: Combines user code with test
    Note over Template: Replaces ${solution} and ${test}
    Template->>Juniper: Sends combined code
    Juniper->>Binder: Sends to execution environment
    Binder->>Jupyter: Executes Python code
    
    Jupyter-->>Binder: Returns execution result
    Binder-->>Juniper: Returns result
    Juniper-->>CodeBlock: Returns success/error message
    CodeBlock-->>User: Displays feedback
```

The `testTemplate` in `meta.json` defines how user code is combined with test code:

```python
testTemplate = """
from wasabi import msg
import warnings
from black import format_str, FileMode

warnings.filterwarnings('ignore', message=r'\\[W033\\]', category=UserWarning)
file_mode = FileMode()

def blacken(code):
    try:
        return format_str(code, mode=file_mode)
    except:
        return code

__msg__ = msg
__solution__ = blacken(\"\"\"${solution}\"\"\")

${solution}

${test}

try:
    test()
except AssertionError as e:
    __msg__.fail(e)
"""
```

Sources: [meta.json:6-16]()

## Test Validation System

Tests use assertions to validate user solutions and provide feedback:

```mermaid
flowchart TD
    Test["test() function"] --> SolutionCheck["Check __solution__ string content"]
    Test --> ObjectCheck["Check objects created by code"]
    Test --> SuccessMsg["Show success message"]
    Test --> FailMsg["Show error message"]
    
    SolutionCheck --> Assertions["assert statements"]
    ObjectCheck --> Assertions
    
    Assertions --"Pass"--> SuccessMsg
    Assertions --"Fail"--> FailMsg
    
    SuccessMsg --> WasabiGood["__msg__.good(...)"]
    FailMsg --> WasabiFail["__msg__.fail(...)"]
```

Example test file content:

```python
def test():
    # Check if solution contains required code patterns
    assert "in doc.ents" in __solution__, "Are you iterating over the entities?"
    
    # Check object properties created by user code
    assert adidas_pro.text == "adidas pro", "Is adidas_pro covering the correct tokens?"
    
    # Success message
    __msg__.good("Perfect! In the next exercise, you'll learn about spaCy's rule-based matcher.")
```

Sources: [exercises/es/test_01_09.py:1-9](), [exercises/fr/test_01_09.py:1-9]()

## UI Components

The Exercise System uses custom React components to render exercises:

```mermaid
flowchart TD
    ChapterMD["Chapter Markdown File"] --> ExerciseComponent["<exercise> Component"]
    ExerciseComponent --> CodeBlockComponent["<codeblock> Component"]
    
    CodeBlockComponent --> JuniperEditor["Juniper Code Editor"]
    CodeBlockComponent --> HintButton["Show Hint Button"]
    CodeBlockComponent --> SolutionButton["Show Solution Button"]
    
    JuniperEditor --> BinderService["Binder Service"]
    BinderService --> JupyterKernel["Jupyter Kernel"]
    
    CodeBlockComponent --"id attribute"--> FileResolver["Resolves file paths:\nexc_${id}.py\nsolution_${id}.py\ntest_${id}.py"]
```

The `<codeblock>` component accepts these attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | string/number | Unique identifier of the code exercise (e.g., "01_09") |
| `source` | string | Optional name of the source file (defaults to `exc_${id}`) |
| `solution` | string | Optional name of the solution file (defaults to `solution_${id}`) |
| `test` | string | Optional name of the test file (defaults to `test_${id}`) |

Example usage in a chapter markdown file:

```html
<exercise id="9" title="Entity Recognition">
  <codeblock id="01_09">
    Hint: Use `doc.ents` to iterate over the entities.
  </codeblock>
</exercise>
```

Sources: [README.md:328-344]()

## Exercise Types

The course includes various types of exercises with increasing complexity:

### Basic Entity Recognition

These exercises focus on exploring document entities:

```python
# From exercises/es/exc_01_09.py
import spacy

nlp = spacy.load("es_core_news_sm")

text = (
    "Los Olímpicos de Tokio 2020 son la inspiración para la nueva "
    "colección de zapatillas adidas pro."
)

# Process the text
doc = ____

# Iterate over the entities
for ____ in ____.____:
    # Print the entity text and label
    print(____.____, ____.____)

# Get the span for "adidas pro"
adidas_pro = ____

# Print the span text
print("Entidad faltante:", adidas_pro.text)
```

Sources: [exercises/es/exc_01_09.py](), [exercises/fr/exc_01_09.py]()

### Pattern Matching

These exercises introduce spaCy's pattern matching capabilities:

```python
# From exercises/es/exc_01_11.py
import spacy

# Import the Matcher
from spacy.____ import ____

nlp = spacy.load("es_core_news_sm")
doc = nlp(
    "Los Olímpicos de Tokio 2020 son la inspiración para la nueva "
    "colección de zapatillas adidas pro."
)

# Initialize the matcher with the shared vocabulary
matcher = ____(____.____)

# Create a pattern that finds two tokens: "adidas" and "pro"
pattern = [____]

# Add the pattern to the matcher
____.____("ADIDAS_PRO_PATTERN", None, ____)

# Use the matcher on the doc
matches = ____
print("Resultados:", [doc[start:end].text for match_id, start, end in matches])
```

Sources: [exercises/es/exc_01_11.py](), [exercises/fr/exc_01_11.py]()

## Test Automation

The repository includes automated testing to ensure exercise solutions are compatible with their test files:

```bash
# Run tests with pytest
python -m pytest __tests__
```

This runs the test suite which:
1. Dynamically generates test files in the `__tests__` directory
2. Combines solution files with their corresponding test files
3. Verifies all solutions pass their respective tests

Sources: [README.md:189-201](), [Makefile:39-45]()

## Exercise Development

To create a new exercise:

1. Create the three required files:
   - Exercise file with placeholders (`____`)
   - Solution file with complete code
   - Test file with assertions

2. In the test file, create a `test()` function that:
   - Checks the solution content using `__solution__`
   - Verifies objects created by the code
   - Provides feedback via `__msg__`

3. Add the exercise to a chapter using the `<codeblock>` component:
   ```html
   <codeblock id="XX_YY_ZZ">
     Optional hint text
   </codeblock>
   ```

4. Test the exercise with the automated test system to ensure it works correctly

Sources: [README.md:157-183](), [conftest.py]()

---

# Page: Code Testing Framework

# Code Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exercises/es/exc_01_04.py](exercises/es/exc_01_04.py)
- [exercises/es/exc_01_07.py](exercises/es/exc_01_07.py)
- [exercises/es/exc_01_08_01.py](exercises/es/exc_01_08_01.py)
- [exercises/es/exc_01_08_02.py](exercises/es/exc_01_08_02.py)
- [exercises/es/exc_01_09.py](exercises/es/exc_01_09.py)
- [exercises/es/exc_01_11.py](exercises/es/exc_01_11.py)
- [exercises/es/exc_01_12_01.py](exercises/es/exc_01_12_01.py)
- [exercises/es/exc_01_12_02.py](exercises/es/exc_01_12_02.py)
- [exercises/es/exc_01_12_03.py](exercises/es/exc_01_12_03.py)
- [exercises/es/solution_01_04.py](exercises/es/solution_01_04.py)
- [exercises/es/solution_01_07.py](exercises/es/solution_01_07.py)
- [exercises/es/solution_01_08_01.py](exercises/es/solution_01_08_01.py)
- [exercises/es/solution_01_08_02.py](exercises/es/solution_01_08_02.py)
- [exercises/es/solution_01_09.py](exercises/es/solution_01_09.py)
- [exercises/es/solution_01_11.py](exercises/es/solution_01_11.py)
- [exercises/es/solution_01_12_01.py](exercises/es/solution_01_12_01.py)
- [exercises/es/solution_01_12_02.py](exercises/es/solution_01_12_02.py)
- [exercises/es/solution_01_12_03.py](exercises/es/solution_01_12_03.py)
- [exercises/es/test_01_03_01.py](exercises/es/test_01_03_01.py)
- [exercises/es/test_01_03_02.py](exercises/es/test_01_03_02.py)
- [exercises/es/test_01_07.py](exercises/es/test_01_07.py)
- [exercises/es/test_01_09.py](exercises/es/test_01_09.py)
- [exercises/es/test_01_11.py](exercises/es/test_01_11.py)
- [exercises/es/test_general.py](exercises/es/test_general.py)
- [gatsby-node.js](gatsby-node.js)
- [src/components/code.js](src/components/code.js)
- [src/components/juniper.js](src/components/juniper.js)
- [src/styles/code.module.sass](src/styles/code.module.sass)

</details>



The Code Testing Framework is the system that validates user solutions in the spaCy course's interactive exercises. It combines user-written code with predefined test cases, executes them, and provides immediate feedback on correctness.

For information about the overall Exercise System architecture, see [Exercise System](#5).

## Architecture Overview

The testing framework consists of several interconnected components that work together to provide a seamless testing experience.

```mermaid
flowchart TD
    UserCode["User Code Input"] --> CodeBlock["CodeBlock Component"]
    
    subgraph "Test Integration System"
        CodeBlock --> MakeTestFunc["makeTest() Function"]
        TestFiles["Test Files (test_*.py)"] --> MakeTestFunc
        TestTemplate["TestTemplate from site.siteMetadata"] --> MakeTestFunc
        MakeTestFunc --> CombinedCode["Combined Code for Execution"]
    end
    
    subgraph "Execution Environment"
        CombinedCode --> JuniperComp["Juniper Component"]
        JuniperComp --> BinderSvc["Binder Service"]
        BinderSvc --> JupyterKrnl["Jupyter Kernel"]
        JupyterKrnl --> TestExec["Test Execution"]
    end
    
    TestExec --> TestResults["Test Results"]
    TestResults --> UserFeedback["User Feedback"]
```

Sources: [src/components/code.js:1-196](), [exercises/es/test_general.py:1-50]()

## Code Integration Process

The core of the testing framework is the integration of user code with test files:

1. User writes code in the CodeBlock component's editor
2. When the user clicks "Submit", their code is combined with a test file
3. The combined code is executed in a Jupyter kernel
4. Test results are displayed to the user

```mermaid
sequenceDiagram
    participant User
    participant CodeBlock as "CodeBlock Component"
    participant MakeTest as "makeTest Function"
    participant Juniper
    participant Kernel as "Jupyter Kernel"
    
    User->>CodeBlock: Writes code and clicks Submit
    CodeBlock->>MakeTest: Passes user code, test file, template
    MakeTest->>MakeTest: Combines user code with test code
    MakeTest->>Juniper: Sends combined code
    Juniper->>Kernel: Executes code
    Kernel->>Juniper: Returns execution results
    Juniper->>CodeBlock: Displays results
    CodeBlock->>User: Shows feedback
```

Sources: [src/components/code.js:22-30](), [src/components/code.js:139-165]()

## The `makeTest` Function

The `makeTest` function is responsible for combining user code with test code:

```mermaid
flowchart LR
    UserCode["User Solution Code"] --> MakeTest["makeTest()"]
    TestFile["Test File Content"] --> MakeTest
    TestTemplate["Test Template with ${solution} and ${test} placeholders"] --> MakeTest
    IsCommand["isCommand flag"] --> MakeTest
    
    MakeTest --> CombinedCode["Combined Code for Execution"]
```

The function replaces placeholders in the template with user code and test code:

- `${solution}` is replaced with the user's solution
- `${test}` is replaced with the test file content

Python code and shell commands are handled differently:
- For Python code, both solution and test code are included
- For shell commands (with `isCommand=true`), only the solution is included

Sources: [src/components/code.js:22-30]()

## Test File Structure

Test files follow a consistent pattern with a `test()` function containing assertions that validate the user's solution:

```mermaid
flowchart TD
    TestFile["Test File (test_*.py)"] --> TestFunc["test() Function"]
    TestFunc --> Assertions["Assertions"]
    Assertions --> SolutionChecks["Solution Content Checks"]
    Assertions --> VariableChecks["Variable State Checks"]
    Assertions --> OutputChecks["Expected Output Checks"]
    TestFunc --> FeedbackMsg["Feedback Messages via __msg__"]
```

Sources: [exercises/es/test_01_09.py:1-9](), [exercises/es/test_01_11.py:1-35]()

### Assertion Patterns

Test files use several common assertion patterns:

| Assertion Type | Example | Purpose |
|----------------|---------|---------|
| Content check | `assert "in doc.ents" in __solution__` | Verifies solution contains specific code patterns |
| Variable state | `assert adidas_pro.text == "adidas pro"` | Validates variables have expected values |
| Object type | `assert isinstance(matcher, spacy.matcher.Matcher)` | Ensures objects are of the correct type |
| Function call | `assert "matcher(doc)" in __solution__` | Checks if specific functions are called |

Sources: [exercises/es/test_01_09.py:1-9](), [exercises/es/test_01_11.py:1-35]()

### Feedback Messages

Test files provide feedback through `__msg__`:

- Error messages are shown when assertions fail
- Success messages are displayed when all assertions pass

```python
__msg__.good(
    "¡Perfecto! Por supuesto que no siempre tienes que hacer esto manualmente. En "
    "el siguiente ejercicio aprenderás sobre el matcher basado en reglas de spaCy."
)
```

Sources: [exercises/es/test_01_09.py:6-9](), [exercises/es/test_01_11.py:32-35]()

## Exercise File Structure

### Exercise Files

Exercise files contain code templates with placeholders for users to fill in:

```python
# Procesa el texto
doc = ____

# Itera sobre las entidades
for ____ in ____.____:
    # Imprime en pantalla el texto de la entidad y su etiqueta
    print(____.____, ____.____)
```

Sources: [exercises/es/exc_01_09.py:10-16]()

### Solution Files

Solution files contain the complete, correct implementations:

```python
# Procesa el texto
doc = nlp(text)

# Itera sobre las entidades
for ent in doc.ents:
    # Imprime en pantalla el texto de la entidad y su etiqueta
    print(ent.text, ent.label_)
```

Sources: [exercises/es/solution_01_09.py:10-17]()

## CodeBlock Component

The `CodeBlock` React component manages the user interface for code exercises:

```mermaid
flowchart TD
    CodeBlock["CodeBlock Component"] --> StaticQuery["GraphQL Static Query"]
    StaticQuery --> FileData["Exercise, Solution, and Test Files"]
    StaticQuery --> TestTemplate["Test Template"]
    
    CodeBlock --> Juniper["Juniper Component"]
    Juniper --> CodeEditor["Code Editor"]
    Juniper --> RunButton["Run Button"]
    Juniper --> SubmitButton["Submit Button"]
    
    CodeBlock --> Hint["Hint Component"]
    Hint --> ShowSolution["Show Solution Button"]
    Hint --> Reset["Reset Button"]
    
    SubmitButton --> RunCode["runCode Function"]
    RunCode --> MakeTest["makeTest Function"]
    MakeTest --> JuniperExecution["Juniper Code Execution"]
```

The CodeBlock component:
1. Loads file data via GraphQL (exercise, solution, and test files)
2. Initializes the Juniper component for code execution
3. Provides buttons for running code, testing solutions, and showing hints
4. Handles toggling between exercise code and solution code

Sources: [src/components/code.js:32-194]()

## File Processing and Loading

Python files (exercises, solutions, and tests) are processed in `gatsby-node.js`:

```mermaid
flowchart TD
    GatsbyNode["gatsby-node.js"] --> OnCreateNode["onCreateNode Function"]
    OnCreateNode --> PyFiles["Python Files (*.py)"]
    
    PyFiles --> ReadFile["Read File Content"]
    ReadFile --> CreateNode["Create Code Node"]
    CreateNode --> GraphQL["GraphQL Data Layer"]
    
    CodeBlock["CodeBlock Component"] --> StaticQuery["GraphQL Static Query"]
    StaticQuery --> GraphQL
    GraphQL --> Files["File Content"]
    Files --> CodeBlock
```

Files are organized by language, with each language having the same set of exercises:

```
exercises/
├── en/  # English
│   ├── exc_01_09.py  # Exercise
│   ├── solution_01_09.py  # Solution
│   └── test_01_09.py  # Test
├── es/  # Spanish
│   ├── exc_01_09.py
│   ├── solution_01_09.py
│   └── test_01_09.py
└── ... other languages
```

Sources: [gatsby-node.js:21-43]()

## Integration with Juniper and Binder

The execution environment is managed by Juniper and Binder:

```mermaid
flowchart TD
    CodeBlock["CodeBlock Component"] --> Juniper["Juniper Component"]
    Juniper --> CodeMirror["CodeMirror Editor"]
    
    subgraph "Execution Flow"
        UserCode["User Code"] --> MakeTest["makeTest Function"]
        TestFile["Test File"] --> MakeTest
        MakeTest --> CombinedCode["Combined Code"]
        
        CombinedCode --> JuniperExec["Juniper.execute()"]
        JuniperExec --> BinderConn["Binder Connection"]
        BinderConn --> JupyterKrnl["Jupyter Kernel"]
        
        JupyterKrnl --> KernelExec["Kernel.execute()"]
        KernelExec --> TestFunc["test() Function"]
        TestFunc --> Assertions["Assertions"]
        
        Assertions --> TestResult["Test Result"]
    end
    
    TestResult --> OutputArea["Output Area"]
    OutputArea --> UserInterface["User Interface"]
```

Juniper:
- Connects to a Binder instance that hosts a Jupyter kernel
- Sends code for execution in the kernel
- Receives and displays execution results

Sources: [src/components/code.js:139-165](), [src/components/juniper.js:1-301]()

## Example Test Case

Here's a concrete example of how tests validate user code:

1. **Exercise** (exercises/es/exc_01_09.py):
   ```python
   # Get the span for "adidas pro"
   adidas_pro = ____
   ```

2. **Solution** (exercises/es/solution_01_09.py):
   ```python
   # Get the span for "adidas pro"
   adidas_pro = doc[14:16]
   ```

3. **Test** (exercises/es/test_01_09.py):
   ```python
   def test():
       assert "in doc.ents" in __solution__, "¿Estás iterando sobre las entidades?"
       assert adidas_pro.text == "adidas pro", "¿adidas_pro cubre los tokens correctos?"
   
       __msg__.good(
           "¡Perfecto! Por supuesto que no siempre tienes que hacer esto manualmente."
       )
   ```

4. **Execution Flow**:
   - User writes `adidas_pro = doc[14:16]`
   - User clicks "Submit"
   - `makeTest` combines user code with test code
   - Code executes in Jupyter kernel
   - Test verifies `adidas_pro.text == "adidas pro"`
   - Success message is displayed to user

Sources: [exercises/es/exc_01_09.py:19-22](), [exercises/es/solution_01_09.py:19-23](), [exercises/es/test_01_09.py:1-9]()

## Summary

The Code Testing Framework is a comprehensive system that:

1. Combines user code with test files using the `makeTest` function
2. Executes the combined code in a Jupyter kernel via Juniper and Binder
3. Validates solutions using assertions in test files
4. Provides immediate feedback to help users learn

This framework enables an interactive learning experience where users can write spaCy code and get instant validation, without needing to install any software locally.

---

# Page: Language-Specific Implementation

# Language-Specific Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [binder/requirements.txt](binder/requirements.txt)
- [chapters/es/chapter1.md](chapters/es/chapter1.md)
- [chapters/es/slides/chapter1_01_introduction-to-spacy.md](chapters/es/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/es/slides/chapter1_02_statistical-models.md](chapters/es/slides/chapter1_02_statistical-models.md)
- [chapters/es/slides/chapter1_03_rule-based-matching.md](chapters/es/slides/chapter1_03_rule-based-matching.md)
- [chapters/fr/chapter2.md](chapters/fr/chapter2.md)
- [chapters/fr/slides/chapter2_01_data-structures-1.md](chapters/fr/slides/chapter2_01_data-structures-1.md)
- [chapters/fr/slides/chapter2_02_data-structures-2.md](chapters/fr/slides/chapter2_02_data-structures-2.md)
- [chapters/fr/slides/chapter2_03_word-vectors-similarity.md](chapters/fr/slides/chapter2_03_word-vectors-similarity.md)
- [chapters/fr/slides/chapter2_04_models-rules.md](chapters/fr/slides/chapter2_04_models-rules.md)
- [chapters/ja/chapter1.md](chapters/ja/chapter1.md)
- [chapters/ja/chapter2.md](chapters/ja/chapter2.md)
- [chapters/ja/chapter3.md](chapters/ja/chapter3.md)
- [chapters/ja/chapter4.md](chapters/ja/chapter4.md)
- [chapters/ja/slides/chapter1_01_introduction-to-spacy.md](chapters/ja/slides/chapter1_01_introduction-to-spacy.md)
- [chapters/ja/slides/chapter3_01_processing-pipelines.md](chapters/ja/slides/chapter3_01_processing-pipelines.md)
- [chapters/ja/slides/chapter3_02_custom-pipeline-components.md](chapters/ja/slides/chapter3_02_custom-pipeline-components.md)
- [chapters/ja/slides/chapter3_03_extension-attributes.md](chapters/ja/slides/chapter3_03_extension-attributes.md)
- [chapters/ja/slides/chapter3_04_scaling-performance.md](chapters/ja/slides/chapter3_04_scaling-performance.md)
- [chapters/ja/slides/chapter4_01_training-updating-models.md](chapters/ja/slides/chapter4_01_training-updating-models.md)
- [chapters/ja/slides/chapter4_03_training-best-practices.md](chapters/ja/slides/chapter4_03_training-best-practices.md)
- [chapters/ja/slides/chapter4_04_wrapping-up.md](chapters/ja/slides/chapter4_04_wrapping-up.md)
- [exercises/de/exc_01_09.py](exercises/de/exc_01_09.py)
- [exercises/de/solution_01_09.py](exercises/de/solution_01_09.py)
- [exercises/de/test_01_09.py](exercises/de/test_01_09.py)
- [exercises/de/test_03_06.py](exercises/de/test_03_06.py)
- [exercises/de/test_03_11.py](exercises/de/test_03_11.py)
- [exercises/de/test_general.py](exercises/de/test_general.py)
- [exercises/fr/exc_02_13.py](exercises/fr/exc_02_13.py)
- [exercises/fr/solution_02_13.py](exercises/fr/solution_02_13.py)
- [exercises/fr/test_02_13.py](exercises/fr/test_02_13.py)
- [exercises/ja/test_03_11.py](exercises/ja/test_03_11.py)
- [static/vocab_stringstore_fr.png](static/vocab_stringstore_fr.png)

</details>



This page documents how the spaCy course handles multiple languages, detailing the language-specific models, content organization, and processing differences across supported languages. For information about the overall course architecture, see [Course Platform Architecture](#2).

## Supported Languages

The spaCy course supports seven languages with dedicated content and language-specific models:

| Language   | Language Code | Small Model       | Medium Model      |
|------------|--------------|-------------------|-------------------|
| English    | en           | en_core_web_sm    | en_core_web_md    |
| Spanish    | es           | es_core_news_sm   | es_core_news_md   |
| German     | de           | de_core_news_sm   | -                 |
| French     | fr           | fr_core_news_sm   | fr_core_news_md   |
| Japanese   | ja           | ja_core_news_sm   | ja_core_news_md   |
| Chinese    | zh           | zh_core_web_sm    | zh_core_web_md    |
| Portuguese | pt           | pt_core_news_sm   | pt_core_news_md   |

All language models are loaded from spaCy's model repository and installed as part of the course setup.

Sources: [binder/requirements.txt:8-20]()

## Language Model Architecture

```mermaid
flowchart TD
    subgraph "Language Models"
        LangModels["spaCy Language Models"]
        
        LangModels --> EnModels["English Models"]
        LangModels --> EsModels["Spanish Models"]
        LangModels --> DeModels["German Models"]
        LangModels --> FrModels["French Models"]
        LangModels --> JaModels["Japanese Models"]
        LangModels --> ZhModels["Chinese Models"]
        LangModels --> PtModels["Portuguese Models"]
        
        EnModels --> en_sm["en_core_web_sm"]
        EnModels --> en_md["en_core_web_md"]
        
        EsModels --> es_sm["es_core_news_sm"]
        EsModels --> es_md["es_core_news_md"]
        
        DeModels --> de_sm["de_core_news_sm"]
        
        FrModels --> fr_sm["fr_core_news_sm"]
        FrModels --> fr_md["fr_core_news_md"]
        
        JaModels --> ja_sm["ja_core_news_sm"]
        JaModels --> ja_md["ja_core_news_md"]
        
        ZhModels --> zh_sm["zh_core_web_sm"]
        ZhModels --> zh_md["zh_core_web_md"]
        
        PtModels --> pt_sm["pt_core_news_sm"]
        PtModels --> pt_md["pt_core_news_md"]
    end
    
    subgraph "Model Capabilities"
        ModelTypes["Model Types"]
        
        ModelTypes --> Tokenization["Tokenization"]
        ModelTypes --> Tagging["Part-of-Speech Tagging"]
        ModelTypes --> Dependency["Dependency Parsing"]
        ModelTypes --> NER["Named Entity Recognition"]
        
        Tokenization --> LatinRules["Latin Script Rules"]
        Tokenization --> NonLatinRules["Non-Latin Script Rules"]
        NonLatinRules --> JaTokenization["Japanese Character-based"]
        NonLatinRules --> ZhTokenization["Chinese Character-based"]
        
        NER --> ENT_TYPES["Entity Types"]
        ENT_TYPES --> PERSON["PERSON"]
        ENT_TYPES --> ORG["ORG"]
        ENT_TYPES --> GPE["GPE (Geopolitical)"]
        ENT_TYPES --> LANG_SPECIFIC["Language-Specific Types"]
    end
```

Sources: [binder/requirements.txt:8-20](), [chapters/ja/slides/chapter3_01_processing-pipelines.md:32-52]()

## Content Organization by Language

The course content is organized in parallel directories for each supported language:

```mermaid
flowchart TD
    Root["Repository Root"] --> Chapters["chapters/"]
    Root --> Exercises["exercises/"]
    
    Chapters --> C_EN["en/"]
    Chapters --> C_ES["es/"]
    Chapters --> C_DE["de/"]
    Chapters --> C_FR["fr/"]
    Chapters --> C_JA["ja/"]
    Chapters --> C_ZH["zh/"]
    Chapters --> C_PT["pt/"]
    
    Exercises --> E_EN["en/"]
    Exercises --> E_ES["es/"]
    Exercises --> E_DE["de/"]
    Exercises --> E_FR["fr/"]
    Exercises --> E_JA["ja/"]
    Exercises --> E_ZH["zh/"]
    Exercises --> E_PT["pt/"]
    
    C_EN --> Chapter_md["Chapter Content (*.md)"]
    C_EN --> Slides_md["Slides (*.md)"]
    
    E_EN --> Ex_py["Exercise Files (*.py)"]
    E_EN --> Solutions["Solution Files (solution_*.py)"]
    E_EN --> Tests["Test Files (test_*.py)"]
```

Each language folder contains translated versions of the same course content, but with language-specific examples and adaptations.

Sources: [chapters/es/chapter1.md:1-13](), [chapters/ja/chapter1.md:1-10](), [chapters/fr/chapter2.md:1-13]()

## Language Initialization

In spaCy, language-specific pipelines are initialized using the language code. The course teaches students to work with different languages by creating language objects:

```python
# Creating language-specific nlp objects
nlp_en = spacy.blank("en")  # English
nlp_es = spacy.blank("es")  # Spanish
nlp_de = spacy.blank("de")  # German
nlp_ja = spacy.blank("ja")  # Japanese
```

For more advanced functionality, pre-trained language models are loaded:

```python
# Loading language-specific trained pipelines
nlp_en = spacy.load("en_core_web_sm")
nlp_es = spacy.load("es_core_news_sm")
nlp_ja = spacy.load("ja_core_news_sm")
```

Sources: [chapters/ja/chapter1.md:25-49](), [chapters/es/chapter1.md:22-47]()

## Language-Specific Processing Differences

### Tokenization

Tokenization varies significantly between languages. While languages with Latin scripts primarily use whitespace and punctuation for tokenization, Japanese and Chinese require different approaches:

| Language Group | Tokenization Approach | Example |
|----------------|----------------------|---------|
| Latin scripts (en, es, de, fr, pt) | Whitespace + rules | "Hello world!" → ["Hello", "world", "!"] |
| Japanese | Character-based + dictionary | "おはようございます!" → ["おはよう", "ござい", "ます", "!"] |
| Chinese | Character-based + dictionary | "你好世界!" → ["你好", "世界", "!"] |

Sources: [chapters/ja/chapter1.md:50-86](), [chapters/ja/slides/chapter1_01_introduction-to-spacy.md:37-53]()

### Named Entity Recognition

Named Entity Recognition models are trained on language-specific data and recognize entities in context:

```python
# Spanish example
doc_es = nlp_es("Apple es la marca que más satisfacción genera en EE.UU.")
for ent in doc_es.ents:
    print(ent.text, ent.label_)
# Output: Apple ORG, EE.UU LOC

# Japanese example
doc_ja = nlp_ja("アップルは今日新しいiPhoneを発表しました。")
for ent in doc_ja.ents:
    print(ent.text, ent.label_)
# Output: アップル ORG
```

Entity labels are consistent across languages (PERSON, ORG, GPE, etc.), but recognition patterns depend on language-specific training data.

Sources: [chapters/es/slides/chapter1_02_statistical-models.md:159-182](), [chapters/ja/chapter1.md:187-218]()

## Language-Specific Examples

The course provides language-specific examples to demonstrate spaCy's functionality in each supported language:

### Spanish Rule-Based Matching Example

```python
# Spanish rule-based matching pattern
pattern = [
    {"LEMMA": "comprar"}, 
    {"POS": "DET", "OP": "?"}, 
    {"POS": "NOUN"}
]
# Matches "compré un smartphone" and "comprando aplicaciones"
```

Sources: [chapters/es/slides/chapter1_03_rule-based-matching.md:186-226]()

### Japanese Lexical Attributes Example

```python
doc = nlp_ja("果汁100%のジュース。")
print("is_alpha:", [token.is_alpha for token in doc])
print("is_punct:", [token.is_punct for token in doc])
print("like_num:", [token.like_num for token in doc])
# Output:
# is_alpha: [True, False, False, True, True, False]
# is_punct: [False, False, True, False, False, True]
# like_num: [False, True, False, False, False, False]
```

Sources: [chapters/ja/slides/chapter1_01_introduction-to-spacy.md:117-140]()

## Language-Specific Model Training

The course covers how to train models for specific languages, with guidance on preparing training data and handling language-specific considerations:

```mermaid
flowchart LR
    subgraph "Language-Specific Model Training"
        Data["Language Data"] --> Annotation["Annotation"]
        Annotation --> DocBin["DocBin Creation"]
        DocBin --> TrainingData["Training Data (.spacy)"]
        DocBin --> EvalData["Evaluation Data (.spacy)"]
        
        Config["config.cfg\n(Language-Specific)"] --> Training["spacy train"]
        TrainingData --> Training
        EvalData --> Training
        
        Training --> LanguageModel["Language-Specific Model"]
        LanguageModel --> Deploy["Deployment"]
    end
    
    subgraph "Language Config Parameters"
        LangConfig["Language Configuration"]
        LangConfig --> LangClass["Language Class (ja, en, es, etc.)"]
        LangConfig --> Tokenizer["Tokenizer Settings"]
        LangConfig --> Components["Component Settings"]
        Components --> NER["NER Settings"]
        Components --> Tagger["Tagger Settings"]
        Components --> Parser["Parser Settings"]
    end
```

When training models, language-specific configuration is essential to ensure optimal performance with each language's unique characteristics.

Sources: [chapters/ja/slides/chapter4_01_training-updating-models.md:131-154](), [chapters/ja/chapter4.md:131-169](), [chapters/ja/slides/chapter4_03_training-best-practices.md:1-102]()

## Best Practices for Language-Specific Implementation

When working with multiple languages in spaCy, the course recommends:

1. **Use language-specific models**: Always use models trained specifically for the target language
   ```python
   nlp = spacy.load("ja_core_news_sm")  # For Japanese
   nlp = spacy.load("es_core_news_sm")  # For Spanish
   ```

2. **Be aware of tokenization differences**: Understand how tokenization differs between languages
   ```python
   # Japanese tokenization creates different token boundaries than Latin languages
   tokens_ja = [token.text for token in nlp_ja("こんにちは世界")]
   tokens_en = [token.text for token in nlp_en("Hello world")]
   ```

3. **Handle vocabulary carefully**: Vocabularies are language-specific and not interchangeable
   ```python
   # This will cause an error if the word doesn't exist in the German vocabulary
   word_id = nlp_en.vocab.strings["apple"]
   word = nlp_de.vocab.strings[word_id]  # Error: hash not in StringStore
   ```

4. **Language-specific training data**: When training models, use high-quality data in the target language
   ```python
   # Creating Japanese training data
   doc_ja = nlp_ja("アップルはiPhone 13を発売した")
   doc_ja.ents = [Span(doc_ja, 0, 1, label="ORG"), Span(doc_ja, 2, 4, label="PRODUCT")]
   ```

Sources: [chapters/ja/chapter2.md:50-87](), [chapters/ja/chapter4.md:70-134]()

## Practical Implementation Examples

### Language Selection in Exercises

The exercises are designed to allow users to experiment with different languages:

```python
# Exercise from chapter1.md
# First working with Spanish
nlp = spacy.blank("es")
doc = nlp("¡Hola Mundo!")

# Then English
nlp = spacy.blank("en") 
doc = nlp("Hello World!")

# Then German
nlp = spacy.blank("de")
doc = nlp("Hallo Welt!")
```

Sources: [chapters/es/chapter1.md:22-47]()

### Language-Specific Pipeline Components

Each language may have slightly different pipeline components, reflecting language-specific processing needs:

```python
# Japanese pipeline components
nlp = spacy.load("ja_core_news_sm")
print(nlp.pipe_names)
# Output: ['tok2vec', 'morphologizer', 'parser', 'attribute_ruler', 'ner']

# Spanish pipeline components
nlp = spacy.load("es_core_news_sm")
print(nlp.pipe_names)
# Output: ['tok2vec', 'tagger', 'parser', 'ner']
```

Sources: [chapters/ja/slides/chapter3_01_processing-pipelines.md:72-94](), [exercises/de/test_03_06.py:12-21]()

## Language-Specific Challenges

Some challenges arise when implementing the course across multiple languages:

1. **Entity labels**: While core entity types are consistent, certain specialized categories may differ between languages
2. **Example adaptation**: Teaching examples must be adapted to be culturally relevant and natural in each language
3. **Linguistic features**: Some features like grammatical gender are relevant in languages like Spanish, German, and French but not in English or Japanese
4. **Word vectors**: Semantic similarity works differently across languages due to linguistic and cultural differences

The course handles these challenges by providing language-specific examples and explanations while maintaining consistent core concepts across all languages.

Sources: [chapters/ja/chapter4.md:217-293](), [chapters/es/slides/chapter1_02_statistical-models.md:138-182]()

---

# Page: Deployment and Infrastructure

# Deployment and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Makefile](Makefile)
- [README.md](README.md)
- [binder/requirements.txt](binder/requirements.txt)
- [docker/Dockerfile](docker/Dockerfile)
- [exercises/de/exc_01_09.py](exercises/de/exc_01_09.py)
- [exercises/de/solution_01_09.py](exercises/de/solution_01_09.py)
- [exercises/de/test_01_09.py](exercises/de/test_01_09.py)
- [exercises/de/test_03_06.py](exercises/de/test_03_06.py)
- [exercises/de/test_03_11.py](exercises/de/test_03_11.py)
- [exercises/de/test_general.py](exercises/de/test_general.py)
- [exercises/ja/test_03_11.py](exercises/ja/test_03_11.py)
- [meta.json](meta.json)
- [netlify.toml](netlify.toml)
- [static/social.jpg](static/social.jpg)

</details>



This page documents the infrastructure and deployment aspects of the spaCy course platform, explaining how the system is built, deployed, and served to users. For information about course content organization, see [Content Structure and Organization](#3.1).

## Overview

The spaCy course platform consists of a Gatsby-powered static website hosted on Netlify, with interactive code execution provided by Binder. This architecture enables a seamless learning experience with running spaCy code directly in the browser.

```mermaid
flowchart TD
    User["User Browser"] --> NetlifySite["Netlify Site (course.spacy.io)"]
    NetlifySite --> GatsbySite["Gatsby Static Site"]
    User --> BinderService["Binder Service (mybinder.org)"]
    
    subgraph "Static Content Delivery"
        GatsbySite --> Slides["Slides (chapters/*/slides/*.md)"]
        GatsbySite --> Chapters["Chapters (chapters/*/*.md)"]
        GatsbySite --> ExerciseUI["Exercise Setup (exercises/*)"]
    end
    
    subgraph "Interactive Code Execution"
        ExerciseUI --> CodeBlock["CodeBlock Component"]
        CodeBlock --> Juniper["Juniper Component"]
        Juniper --> BinderService
        BinderService --> JupyterKernel["Jupyter Kernel"]
        JupyterKernel --> spaCyModels["spaCy Models"]
    end
```

Sources: [README.md:1-18](), [meta.json:1-15](), [netlify.toml:1-10]()

## Production Infrastructure Components

### Netlify Hosting

The static site is hosted on Netlify at https://course.spacy.io, with automatic deployment from the GitHub repository. The `netlify.toml` file defines redirects to handle language-specific paths and the default language.

```toml
redirects = [
    {from = "https://spacy-course.netlify.com/*", to="https://course.spacy.io/:splat", force = true },
    # Default site
    {from = "/", to="/en", force = true },
    {from = "/chapter1", to="/en/chapter1", force = true },
    {from = "/chapter2", to="/en/chapter2", force = true },
    {from = "/chapter3", to="/en/chapter3", force = true },
    {from = "/chapter4", to="/en/chapter4", force = true }
]
```

### Binder Service

The interactive code execution is powered by Binder (mybinder.org), which provides on-demand Jupyter kernels with pre-installed spaCy and language models. The Binder configuration is specified in the `juniper` section of `meta.json`:

```json
"juniper": {
    "repo": "explosion/spacy-course",
    "branch": "binder",
    "kernelType": "python3",
    "debug": false
}
```

Sources: [README.md:223-242](), [meta.json:8-13](), [netlify.toml:1-10]()

## Interactive Code Execution Architecture

One of the key features of the course is its ability to run spaCy code directly in the browser. The following diagram illustrates the detailed flow from user input to code execution and validation:

```mermaid
sequenceDiagram
    participant User as User
    participant CodeComp as CodeBlock Component
    participant JuniperComp as Juniper Component
    participant BinderSrv as Binder Service
    participant JupyterKer as Jupyter Kernel
    participant TestTemp as Test Template
    
    User->>CodeComp: Write code in exercise
    User->>CodeComp: Click "Run Code"
    CodeComp->>JuniperComp: Send code
    JuniperComp->>BinderSrv: Execute code
    BinderSrv->>JupyterKer: Run in kernel
    JupyterKer->>BinderSrv: Return result
    BinderSrv->>JuniperComp: Return output
    JuniperComp->>CodeComp: Display result
    
    User->>CodeComp: Click "Submit"
    CodeComp->>TestTemp: Insert code into template
    TestTemp->>BinderSrv: Send for validation
    BinderSrv->>JupyterKer: Run test code
    JupyterKer->>BinderSrv: Return test result
    BinderSrv->>JuniperComp: Return feedback
    JuniperComp->>CodeComp: Display success/failure
    CodeComp->>User: Show feedback
```

When a user submits code, the system validates it using a test template defined in `meta.json`. This template combines the user's code with test code to verify if the solution is correct:

```
from wasabi import msg
import warnings
from black import format_str, FileMode

warnings.filterwarnings('ignore', message=r'\\[W033\\]', category=UserWarning)
file_mode = FileMode()

def blacken(code):
    try:
        return format_str(code, mode=file_mode)
    except:
        return code

__msg__ = msg
__solution__ = blacken("""${solution}""")

${solution}

${test}

try:
    test()
except AssertionError as e:
    __msg__.fail(e)
```

Sources: [README.md:111-187](), [meta.json:6-7]()

## Dependencies and Requirements

The Binder environment requires specific dependencies to run the interactive exercises. These are defined in `binder/requirements.txt`:

```mermaid
flowchart TD
    Requirements["binder/requirements.txt"] --> CoreDeps["Core Dependencies"]
    Requirements --> ModelDeps["Language Models"]
    
    subgraph "Core Dependencies"
        CoreDeps --> SpaCy["spaCy[lookups]==3.8.3"]
        CoreDeps --> NumPy["numpy==2.0.2"]
        CoreDeps --> Wasabi["wasabi>=0.10.0,<1.1.0"]
        CoreDeps --> Srsly["srsly>=2.5.1,<3.0.0"]
        CoreDeps --> Pytest["pytest>=4.4.2,<4.5.0"]
        CoreDeps --> Black["black==22.3.0"]
    end
    
    subgraph "Language Models"
        ModelDeps --> EnModels["English Models (en_core_web_sm/md)"]
        ModelDeps --> DeModels["German Models (de_core_news_sm)"]
        ModelDeps --> EsModels["Spanish Models (es_core_news_sm/md)"]
        ModelDeps --> FrModels["French Models (fr_core_news_sm/md)"]
        ModelDeps --> JaModels["Japanese Models (ja_core_news_sm/md)"]
        ModelDeps --> ZhModels["Chinese Models (zh_core_web_sm/md)"]
        ModelDeps --> PtModels["Portuguese Models (pt_core_news_sm/md)"]
    end
```

Sources: [binder/requirements.txt:1-21]()

## Local Development Environment

The platform can be run locally for development, either directly or using Docker.

### Direct Setup

To run the development server directly:

```bash
npm install -g gatsby-cli  # Install Gatsby globally
npm install                # Install dependencies
npm run dev                # Run the development server
```

### Docker Setup

The repository includes Docker configuration for containerized development:

```mermaid
flowchart TD
    DockerFile["docker/Dockerfile"] --> BuildImage["Docker Build"]
    BuildImage --> DockerImage["spacy_course Docker Image"]
    
    subgraph "Make Commands (Makefile)"
        DockerImage --> Build["make build"]
        DockerImage --> Run["make run"]
        DockerImage --> GatsbyDev["make gatsby-dev"]
        DockerImage --> Pytest["make pytest"]
    end
    
    GatsbyDev --> DevServer["Gatsby Development Server"]
    Pytest --> TestSuite["Python Tests"]
```

The `make gatsby-dev` command starts the Gatsby development server inside Docker, while `make pytest` runs the test suite to validate exercise solutions.

Sources: [README.md:112-127](), [Makefile:1-45](), [docker/Dockerfile:1-34]()

## Deployment Process

The deployment process involves continuous integration with Azure Pipelines and automatic deployment via Netlify:

```mermaid
flowchart TD
    GitRepo["GitHub Repository"] --> PushChanges["Push Changes"]
    PushChanges --> AzurePipelines["Azure Pipelines"]
    PushChanges --> NetlifyBuild["Netlify Build"]
    
    AzurePipelines --> RunTests["Run Tests"]
    RunTests --> TestResults["Test Results"]
    
    NetlifyBuild --> BuildSite["Build Gatsby Site"]
    BuildSite --> ProcessRedirects["Process Redirects (netlify.toml)"]
    ProcessRedirects --> DeploySite["Deploy to Netlify"]
    DeploySite --> LiveSite["Live Site (course.spacy.io)"]
```

The deployment process includes:

1. Azure Pipelines runs tests to ensure code quality
2. Netlify builds the Gatsby site and processes redirects
3. The site is deployed to course.spacy.io

Sources: [README.md:16-18](), [netlify.toml:1-10]()

## Binder Configuration and Management

Binder is configured to use a dedicated branch (`binder`) to avoid rebuilding the Docker image on every change to the main branch:

```mermaid
flowchart TD
    MetaJson["meta.json"] --> JuniperConfig["Juniper Configuration"]
    JuniperConfig --> BinderRepo["explosion/spacy-course"]
    BinderRepo --> BinderBranch["binder branch"]
    
    BinderBranch --> Requirements["binder/requirements.txt"]
    Requirements --> DockerBuild["Binder Docker Build"]
    DockerBuild --> JupyterImage["Jupyter Docker Image"]
    JupyterImage --> LiveServices["Binder Jupyter Services"]
    
    subgraph "First Build Process"
        InitialBuild["Initial Build (mybinder.org)"] --> BuildLog["Build Log"]
        BuildLog --> CacheBuild["Cached Build"]
    end
```

For the initial setup, it's recommended to run the first build through the mybinder.org interface to get detailed build logs and ensure everything works correctly.

Sources: [README.md:223-242](), [meta.json:8-13]()

## Directory Structure

The repository has the following directory structure relevant to deployment and infrastructure:

```
├── binder
│   └── requirements.txt  # Python dependency requirements for Binder
├── docker
│   ├── Dockerfile        # Docker configuration for development
│   └── config.env        # Environment configuration
├── netlify.toml          # Netlify configuration and redirects
├── meta.json             # Course metadata including Binder/Juniper config
├── package.json          # Node.js dependencies
└── Makefile              # Make commands for Docker operations
```

This structure separates deployment configuration from course content, making maintenance easier.

Sources: [README.md:205-223]()

## Continuous Integration

The repository uses Azure Pipelines for continuous integration, as indicated by the badge in the README. This ensures that tests are run automatically on code changes to verify that:

1. Exercise solutions are compatible with test files
2. Examples in the course produce the expected outputs
3. The overall platform functions correctly

The test suite is powered by pytest and can be run locally using `python -m pytest __tests__`.

Sources: [README.md:16-18](), [README.md:187-204]()

## Conclusion

The spaCy course platform leverages modern infrastructure components to deliver an interactive learning experience:

- Gatsby for static site generation
- Netlify for hosting and deployment
- Binder for interactive code execution
- Docker for development and testing
- Azure Pipelines for continuous integration

This architecture provides a scalable, maintainable platform for delivering multilingual spaCy tutorials with interactive code execution directly in the browser.

Sources: [README.md:1-18]()