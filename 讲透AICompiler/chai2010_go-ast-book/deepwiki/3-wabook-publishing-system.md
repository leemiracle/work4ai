<!-- source: DeepWiki mcp.deepwiki.com · repo chai2010/go-ast-book · page 3 waBook Publishing System · fetched 2026-11-17 -->

# waBook Publishing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [book.ini](book.ini)
- [weixin-guanggu-coder.jpeg](weixin-guanggu-coder.jpeg)

</details>



The waBook Publishing System is a Go-based tool used to transform Markdown content into a navigable electronic book. In the Go AST Book repository, waBook converts technical documentation about Go's abstract syntax tree into a structured HTML book deployed to GitHub Pages.

For specific configuration details, see [Book Configuration](#3.1). For styling information, see [Styling and Customization](#3.2). For build and deployment procedures, see [Building and Deployment](#3.3).

## System Architecture

The waBook system consists of three primary components that work together to generate and publish the electronic book:

```mermaid
flowchart TD
    subgraph "waBook_System"
        md["Markdown Files"] --> wabook["wabook Tool"]
        ini["book.ini"] -->|configures| wabook
        
        wabook -->|serve| server["Development Server (localhost)"]
        wabook -->|build| html["Static HTML Files (book/)"]
        
        html -->|git push| gh_pages["GitHub Pages Branch (gh-pages)"]
        
        makefile["Makefile"] -->|automates| wabook
        makefile -->|automates| deploy["Deployment Process"]
    end
```

Sources: [README.md:29-36](), [Makefile:10-33]()

### Core Components:

1. **wabook Tool**: A Go application that processes Markdown files and generates HTML output
2. **book.ini**: Configuration file defining book properties and build settings
3. **Makefile**: Automation script for common tasks like building and deployment

## Configuration System

The `book.ini` file is the central configuration mechanism for waBook. It contains several sections that control different aspects of the book:

| Section | Purpose | Key Properties |
|---------|---------|---------------|
| `[book]` | Core book metadata | `title`, `authors`, `description`, `language`, `multilingual`, `src` |
| `[build]` | Build configuration | `build-dir` |
| `[custom]` | Custom HTML content | `content_header`, `content_footer`, `page_footer` |
| `[giscus]` | GitHub discussion integration | `enabled`, `data_repo`, `data_repo_id`, `data_category`, `data_category_id` |
| `[output.html]` | HTML output settings | `git-repository-url`, `edit-url-template`, `git-repository-icon` |

Sources: [book.ini:3-29]()

Example configuration:

```ini
[book]
title = "Go语言定制指南"
authors = ["柴树杉", "史斌", "丁尔男"]
description = "从Go语法树开始定制自己的语言"
language = "zh"
multilingual = false
src = "."

[build]
build-dir = "book"
```

## Command Workflow

waBook provides two primary commands that form the core of its functionality:

```mermaid
flowchart LR
    subgraph "Input_Files"
        md["Markdown (*.md)"]
        ini["book.ini"]
    end
    
    subgraph "wabook_Commands"
        serve["wabook serve"]
        build["wabook build"]
    end
    
    subgraph "Output"
        server["Local Server (http://localhost:xxxx)"]
        html["HTML Files (book/)"]
    end
    
    md --> serve
    ini --> serve
    serve --> server
    
    md --> build
    ini --> build
    build --> html
```

Sources: [README.md:35-36](), [Makefile:10-17]()

1. **serve**: Starts a local development server for preview (`wabook serve`)
2. **build**: Generates static HTML files (`wabook build`)

The build process reads configuration from `book.ini`, processes Markdown files from the source directory, and outputs HTML files to the build directory (`book/` by default).

## Deployment Pipeline

The deployment process is automated through the Makefile and involves several steps to publish the book to GitHub Pages:

```mermaid
flowchart TD
    clean["make clean"] -->|remove| book["book/ directory"]
    build["wabook build"] -->|generate| html["HTML files"]
    html -->|cleanup| remove["Remove .gitignore, .git, examples"]
    remove -->|initialize| git["Git repository in book/"]
    git -->|create branch| branch["gh-pages branch"]
    branch -->|add remote| remote["Origin: github.com/chai2010/go-ast-book.git"]
    remote -->|force push| publish["GitHub Pages (gh-pages branch)"]
```

Sources: [Makefile:19-33]()

The deployment sequence executed by `make deploy`:
1. Clean previous builds
2. Generate HTML files with `wabook build`
3. Remove unnecessary files and directories
4. Initialize a new Git repository in the build directory
5. Create a gh-pages branch
6. Set the remote to the GitHub repository
7. Force push to the gh-pages branch

## Integration Features

### Giscus Comments System

waBook integrates with [Giscus](https://giscus.app), a comments system powered by GitHub Discussions, to enable reader interaction:

```ini
[giscus]
enaled = true
data_repo = "chai2010/go-ast-book"
data_repo_id = "MDEwOlJlcG9zaXRvcnkxNjAyNzI5NDg="
data_category = "General"
data_category_id = "DIC_kwDOCY2SNM4CQUHb"
```

Sources: [book.ini:19-24](), [README.md:31-32]()

### GitHub Repository Integration

waBook integrates with GitHub for version control and content editing:

```ini
[output.html]
git-repository-url = "https://github.com/chai2010/go-ast-book"
edit-url-template = "https://github.com/chai2010/go-ast-book/edit/master/{path}"
git-repository-icon = "fa-github"
```

This configuration enables:
1. Links to the GitHub repository
2. "Edit this page" links that point to the GitHub editor
3. GitHub icon display

Sources: [book.ini:26-29]()

## Role in Go AST Book Project

In the Go AST Book repository, waBook serves as the bridge between technical content and published documentation:

```mermaid
flowchart LR
    subgraph "Repository_Components"
        subgraph "Content"
            ast["Go AST Documentation (*.md)"]
            code["Code Examples"]
        end
        
        subgraph "waBook_System"
            wabook["wabook Tool"]
            ini["book.ini"]
            make["Makefile"]
        end
        
        subgraph "Output"
            html["HTML Book (book/)"]
            gh_pages["GitHub Pages (chai2010.cn/go-ast-book)"]
        end
    end
    
    ast --> wabook
    code --> wabook
    ini --> wabook
    wabook --> html
    make -->|deploy| gh_pages
    html --> gh_pages
```

Sources: [README.md:3-17]()

## Command Reference

| Command | Purpose | Description |
|---------|---------|-------------|
| `wabook serve` | Local development | Starts a development server for preview |
| `wabook build` | Build book | Generates static HTML files in `book/` directory |
| `make` | Default operation | Equivalent to `wabook serve` |
| `make build` | Build book | Cleans and builds the book |
| `make deploy` | Deploy book | Builds and deploys the book to GitHub Pages |
| `make clean` | Clean output | Removes the `book/` directory |

Sources: [Makefile:10-33](), [README.md:35-36]()

---

