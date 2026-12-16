<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spacy-course · page 7 Deployment and Infrastructure · fetched 2026-11-19 -->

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