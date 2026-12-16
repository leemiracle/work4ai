<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-en · page 6 Documentation and Development · fetched 2026-11-18 -->

# Documentation and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_deploy.yaml](.github/workflows/build_deploy.yaml)
- [config.ini](config.ini)
- [static/update_site.py](static/update_site.py)

</details>



This page covers the MLC project's documentation system and development workflow, including the d2lbook documentation framework, configuration management, build processes, and automated deployment pipeline. This system transforms tutorial content into a comprehensive educational website.

For information about the technical content and structure of the educational materials themselves, see the individual chapter pages ([2](#2), [3](#3), [4](#4), [5](#5)). For the overall project architecture, see [Architecture Overview](#1.2).

## Documentation Framework Overview

The MLC project uses the d2lbook system as its documentation engine, which converts markdown files with embedded code into interactive educational content. The system generates both HTML websites and supports integration with platforms like Colab and SageMaker.

```mermaid
graph TB
    subgraph "Source Content"
        MarkdownFiles["*.md Files<br/>Chapter Content"]
        ConfigIni["config.ini<br/>Project Configuration"]
        StaticAssets["static/<br/>Images & Assets"]
    end
    
    subgraph "d2lbook System"
        D2LCore["d2lbook build<br/>Core Engine"]
        NotebookEval["Notebook Evaluation<br/>Code Execution"]
        SphinxBuild["Sphinx Generator<br/>HTML Output"]
    end
    
    subgraph "Build Output"
        BuildHTML["_build/html/<br/>Static Site"]
        BuildEval["_build/eval/<br/>Executed Notebooks"]
    end
    
    MarkdownFiles --> D2LCore
    ConfigIni --> D2LCore
    StaticAssets --> D2LCore
    
    D2LCore --> NotebookEval
    NotebookEval --> SphinxBuild
    SphinxBuild --> BuildHTML
    NotebookEval --> BuildEval
```

**d2lbook Documentation System Architecture**

Sources: [config.ini:1-230](), [.github/workflows/build_deploy.yaml:35-38]()

## Configuration Management

The project configuration is centralized in `config.ini`, which defines project metadata, build settings, HTML appearance, and deployment options across multiple sections.

### Project Configuration

| Configuration Section | Purpose | Key Settings |
|---|---|---|
| `[project]` | Basic project metadata | `name`, `title`, `author`, `release` |
| `[build]` | Build behavior and file processing | `notebooks`, `exclusions`, `resources` |
| `[html]` | Website appearance and navigation | `header_links`, `favicon`, `html_logo` |
| `[deploy]` | Deployment settings | `github_repo`, `s3_bucket` |

The project is configured with:
- **Name**: `mlc` ([config.ini:7]())
- **Title**: "Machine Learning Compiler" ([config.ini:11]())  
- **Notebook Processing**: All `*.md` files are evaluated as Jupyter notebooks ([config.ini:42]())
- **Resource Inclusion**: `img/` directory and `setup.py` are copied to build ([config.ini:60]())

```mermaid
graph LR
    subgraph "config.ini Sections"
        ProjectSection["[project]<br/>name=mlc<br/>title=Machine Learning Compiler<br/>author=Tianqi Chen, et al"]
        BuildSection["[build]<br/>notebooks=**/*.md<br/>eval_notebook=True<br/>resources=img/ setup.py"]
        HTMLSection["[html]<br/>header_links=Course,GitHub,中文版<br/>favicon=static/mlc-favicon.ico<br/>html_logo=static/mlc-logo-with-text-landscape.svg"]
    end
    
    subgraph "Build System"
        D2LBuild["d2lbook build html<br/>Process Configuration"]
    end
    
    ProjectSection --> D2LBuild
    BuildSection --> D2LBuild  
    HTMLSection --> D2LBuild
```

**Configuration Processing Flow**

Sources: [config.ini:7-11](), [config.ini:42-60](), [config.ini:93-101]()

## Build and Deployment Pipeline

The project uses GitHub Actions for automated building and deployment, orchestrated through a workflow that installs dependencies, builds content, and deploys to GitHub Pages.

### GitHub Actions Workflow

The build process is defined in `.github/workflows/build_deploy.yaml` and executes these stages:

1. **Environment Setup**: Creates conda environment from `static/build.yml`
2. **Dependency Installation**: Installs d2lbook and pandoc
3. **Build Execution**: Runs `d2lbook build html` to generate static site
4. **Site Deployment**: Uses `static/update_site.py` to deploy to `mlc-ai.github.io`

```mermaid
flowchart TD
    subgraph "GitHub Actions Workflow"
        Trigger["Push to main<br/>Pull Request<br/>workflow_dispatch"]
        Setup["Setup Environment<br/>conda env from static/build.yml"]
        InstallDeps["Install Dependencies<br/>conda install pandoc<br/>pip install d2l-book"]
        BuildStep["Build Site<br/>d2lbook build html"]
        CheckoutSite["Checkout Target Site<br/>git clone mlc-ai.github.io"]
        DeployStep["Deploy Site<br/>python static/update_site.py"]
    end
    
    subgraph "Site Repository"
        TargetRepo["mlc-ai.github.io<br/>GitHub Pages Site"]
    end
    
    Trigger --> Setup
    Setup --> InstallDeps
    InstallDeps --> BuildStep
    BuildStep --> CheckoutSite
    CheckoutSite --> DeployStep
    DeployStep --> TargetRepo
```

**CI/CD Pipeline Flow**

Sources: [.github/workflows/build_deploy.yaml:20-54]()

### Site Update Mechanism

The `static/update_site.py` script handles the deployment process by synchronizing the built HTML content with the GitHub Pages repository.

**Key Functions**:
- **File Cleanup**: Removes existing files except those in `skip_list` ([static/update_site.py:15-23]())
- **Content Sync**: Copies `_build/html/*` to `mlc-ai.github.io` ([static/update_site.py:59]())
- **Git Operations**: Commits and pushes changes with timestamp ([static/update_site.py:60-68]())

The script preserves essential GitHub Pages files:
- `.nojekyll` - Disables Jekyll processing
- `CNAME` - Custom domain configuration
- `.gitignore` - Git ignore rules

```mermaid
graph TD
    subgraph "update_site.py Process"
        InitGit["git fetch<br/>git checkout -B main origin/main"]
        ListFiles["git ls-files<br/>Get current files"]
        RemoveFiles["Remove files<br/>(except skip_list)"]
        CopyContent["cp -rf _build/html/* mlc-ai.github.io"]
        CommitPush["git add --all<br/>git commit<br/>git push origin main"]
    end
    
    subgraph "Skip List Protection"
        SkipList["skip_list = {<br/>'models.html',<br/>'wheels.html',<br/>'.gitignore',<br/>'.nojekyll',<br/>'CNAME'<br/>}"]
    end
    
    SkipList --> RemoveFiles
    InitGit --> ListFiles
    ListFiles --> RemoveFiles
    RemoveFiles --> CopyContent
    CopyContent --> CommitPush
```

**Site Update Process**

Sources: [static/update_site.py:15-23](), [static/update_site.py:46-68]()

## Content Processing Pipeline

The d2lbook system processes markdown files through multiple stages, evaluating code blocks and generating both educational and executable formats.

### File Processing Rules

- **Included Files**: All `*.md` files are processed as notebooks ([config.ini:42]())
- **Excluded Files**: `README.md` is excluded from processing ([config.ini:53]())
- **Resource Files**: `img/` directory and `setup.py` are copied to build output ([config.ini:60]())
- **Evaluation**: Notebook evaluation is enabled by default ([config.ini:63]())

### Build Outputs

The build process generates multiple output formats:

| Output Directory | Content | Purpose |
|---|---|---|
| `_build/html/` | Static HTML website | GitHub Pages deployment |
| `_build/eval/` | Executed notebooks | Intermediate processing |
| `_build/rst/` | reStructuredText files | Sphinx processing |

```mermaid
flowchart LR
    subgraph "Source Files"
        ChapterMD["Chapter *.md Files<br/>Markdown with Code"]
        ImgAssets["img/ Directory<br/>Static Images"]
        SetupPy["setup.py<br/>Package Configuration"]
    end
    
    subgraph "d2lbook Processing"
        MarkdownParse["Markdown Parser<br/>Extract Code Blocks"]
        NotebookExec["Notebook Executor<br/>eval_notebook=True"]
        SphinxGen["Sphinx Generator<br/>HTML Output"]
    end
    
    subgraph "Build Outputs"
        HTMLOut["_build/html/<br/>Static Website"]
        EvalOut["_build/eval/<br/>Executed Notebooks"] 
        RSTOut["_build/rst/<br/>reStructuredText"]
    end
    
    ChapterMD --> MarkdownParse
    ImgAssets --> SphinxGen
    SetupPy --> SphinxGen
    
    MarkdownParse --> NotebookExec
    NotebookExec --> SphinxGen
    NotebookExec --> EvalOut
    SphinxGen --> HTMLOut
    SphinxGen --> RSTOut
```

**Content Processing Pipeline**

Sources: [config.ini:42-63](), [config.ini:67-70]()

## Development Workflow

The development workflow integrates content creation, automated testing, and deployment through a streamlined process that maintains both code quality and educational effectiveness.

### Contributor Workflow

1. **Content Development**: Authors write chapters as markdown files with embedded Python code
2. **Local Testing**: Use `d2lbook build html` to test content locally
3. **Pull Request**: Submit changes through GitHub pull requests
4. **Automated Testing**: GitHub Actions validates builds on all PRs
5. **Deployment**: Merges to main branch trigger automatic deployment to `mlc-ai.github.io`

### Authentication and Permissions

The deployment process uses:
- **GitHub Token**: `secrets.MLC_GITHUB_TOKEN` for repository access ([.github/workflows/build_deploy.yaml:42]())
- **Bot Account**: `mlc-bot` user for automated commits ([.github/workflows/build_deploy.yaml:46-47]())
- **Repository Access**: Write permissions to `mlc-ai/mlc-ai.github.io`

This system ensures that the MLC documentation remains current with the codebase while providing a robust educational resource for understanding machine learning compilation concepts.

Sources: [.github/workflows/build_deploy.yaml:40-54](), [static/update_site.py:26-72]()

---

