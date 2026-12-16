<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-course · page 1 Overview · fetched 2026-11-19 -->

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

