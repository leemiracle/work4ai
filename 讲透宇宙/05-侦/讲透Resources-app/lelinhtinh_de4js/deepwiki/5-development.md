<!-- source: DeepWiki mcp.deepwiki.com · repo lelinhtinh/de4js · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/settings.json](.vscode/settings.json)
- [Gemfile](Gemfile)
- [Gemfile.lock](Gemfile.lock)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides guidance for developers who want to contribute to or modify the de4js JavaScript deobfuscator project. It covers development environment setup, build system architecture, development workflows, and code quality standards.

For information about the overall system architecture, see [Architecture](#4). For details about the build system implementation, see [Build System](#5.1). For development environment configuration, see [Development Environment](#5.2). For code quality tools and standards, see [Code Quality and Standards](#5.3).

## Development Environment Overview

The de4js project uses a hybrid development stack combining Node.js tools with Jekyll static site generation. The development environment supports both local development and containerized development workflows.

### Development Stack Architecture

```mermaid
graph TB
    subgraph "Development Tools"
        VSCode["VS Code IDE<br/>with extensions"]
        Docker["Docker<br/>docker-compose.yml"]
        Git["Git<br/>.gitignore"]
    end
    
    subgraph "Build Tools"
        NPM["npm<br/>package.json"]
        Jekyll["Jekyll<br/>Gemfile"]
        Workbox["Workbox CLI<br/>workbox-config.js"]
    end
    
    subgraph "Code Quality"
        ESLint["ESLint<br/>.eslintrc"]
        Prettier["Prettier<br/>.prettierrc"]
        EditorConfig["EditorConfig<br/>.editorconfig"]
    end
    
    subgraph "Development Scripts"
        BuildScript["npm run build"]
        StartScript["npm run start"]
        WatchScript["npm run watch"]
        DockerBuild["npm run d-build"]
    end
    
    VSCode --> ESLint
    VSCode --> Prettier
    VSCode --> EditorConfig
    
    NPM --> BuildScript
    NPM --> StartScript
    NPM --> WatchScript
    NPM --> DockerBuild
    
    BuildScript --> Jekyll
    BuildScript --> Workbox
    StartScript --> Jekyll
    WatchScript --> Jekyll
    DockerBuild --> Docker
    
    Docker --> Jekyll
```

**Development Environment Components**

| Component | File | Purpose |
|-----------|------|---------|
| VS Code Configuration | `.vscode/settings.json` | IDE settings and exclusions |
| VS Code Extensions | `.vscode/extensions.json` | Recommended development extensions |
| NPM Scripts | `package.json:6-11` | Build and development commands |
| Ruby Dependencies | `Gemfile`, `Gemfile.lock` | Jekyll and GitHub Pages gems |
| Node Dependencies | `package.json:37-40`, `package-lock.json` | Development tools and Workbox |
| Git Configuration | `.gitignore` | Version control exclusions |

Sources: [package.json:1-42](), [.vscode/settings.json:1-16](), [.vscode/extensions.json:1-8](), [Gemfile:1-8](), [.gitignore:1-217]()

## Development Workflow

The development workflow uses npm scripts as the primary interface for common development tasks, with Jekyll handling static site generation and live reloading.

### Development Commands Flow

```mermaid
graph LR
    subgraph "Local Development"
        DevStart["npm run start<br/>bundle exec jekyll serve --watch"]
        DevWatch["npm run watch<br/>+ livereload + dev config"]
    end
    
    subgraph "Docker Development"
        DockerBuild["npm run d-build<br/>docker exec jekyll build"]
        DockerCompose["docker-compose up<br/>containerized environment"]
    end
    
    subgraph "Production Build"
        Build["npm run build<br/>jekyll build + workbox generateSW"]
        WorkboxSW["workbox generateSW<br/>workbox-config.js"]
    end
    
    subgraph "Jekyll Processing"
        JekyllServe["bundle exec jekyll serve<br/>--config _config.yml"]
        JekyllBuild["bundle exec jekyll build<br/>static site generation"]
        LiveReload["--livereload<br/>auto-refresh browser"]
    end
    
    DevStart --> JekyllServe
    DevWatch --> JekyllServe
    DevWatch --> LiveReload
    
    DockerBuild --> JekyllBuild
    DockerCompose --> DockerBuild
    
    Build --> JekyllBuild
    Build --> WorkboxSW
```

**Core Development Scripts**

The development workflow centers around four main npm scripts defined in `package.json`:

- **`npm run start`** [package.json:9]() - Starts Jekyll development server with file watching
- **`npm run watch`** [package.json:10]() - Development server with live reload and development configuration
- **`npm run build`** [package.json:7]() - Production build with Jekyll and Workbox service worker generation
- **`npm run d-build`** [package.json:8]() - Docker-based build for containerized development

Sources: [package.json:6-11]()

### VS Code Development Configuration

The project includes VS Code configuration optimized for JavaScript development with Jekyll:

**Settings Configuration** [.vscode/settings.json:1-16]()
- JavaScript validation disabled (delegated to ESLint)
- File watchers exclude build outputs (`_site`, `third_partye`)
- Search exclusions for minified files and source maps
- Docker command shortcuts for compose operations

**Recommended Extensions** [.vscode/extensions.json:1-8]()
- `hookyqr.beautify` - Code formatting
- `editorconfig.editorconfig` - Consistent code style
- `dbaeumer.vscode-eslint` - JavaScript linting
- `ms-azuretools.vscode-docker` - Docker integration

Sources: [.vscode/settings.json:1-16](), [.vscode/extensions.json:1-8]()

## Dependency Management

The project uses a dual dependency management system with both Node.js and Ruby dependencies to support the Jekyll-based build system.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Node.js Dependencies"
        PackageJSON["package.json<br/>devDependencies"]
        PackageLock["package-lock.json<br/>dependency tree lock"]
        ESLintPlugin["eslint-plugin-frontmatter<br/>Jekyll frontmatter linting"]
        WorkboxCLI["workbox-cli<br/>service worker generation"]
    end
    
    subgraph "Ruby Dependencies"
        Gemfile["Gemfile<br/>Jekyll dependencies"]
        GemfileLock["Gemfile.lock<br/>gem version lock"]
        GitHubPages["github-pages gem<br/>GitHub Pages compatibility"]
        JekyllGems["Jekyll plugins<br/>themes and functionality"]
    end
    
    subgraph "Development Tools"
        NPMInstall["npm install<br/>installs Node dependencies"]
        BundleInstall["bundle install<br/>installs Ruby gems"]
    end
    
    PackageJSON --> PackageLock
    PackageJSON --> ESLintPlugin
    PackageJSON --> WorkboxCLI
    
    Gemfile --> GemfileLock
    Gemfile --> GitHubPages
    GitHubPages --> JekyllGems
    
    NPMInstall --> PackageJSON
    BundleInstall --> Gemfile
```

**Node.js Dependencies** [package.json:37-40]()
- `eslint-plugin-frontmatter@0.0.8` - ESLint support for Jekyll frontmatter
- `workbox-cli@^6.0.2` - Service worker generation for PWA functionality

**Ruby Dependencies** [Gemfile:1-8]()
- `github-pages` - GitHub Pages compatible Jekyll environment
- `nokogiri >= 1.8.5` - XML/HTML parsing for Jekyll
- `ffi >= 1.9.24` - Foreign function interface for native extensions
- `jekyll >= 3.6.3` - Static site generator
- `kramdown >= 2.3.0` - Markdown processor

Sources: [package.json:37-40](), [Gemfile:1-8](), [Gemfile.lock:1-274]()

## Build System Integration

The build system integrates Jekyll static site generation with Workbox service worker generation for PWA functionality. The build process is orchestrated through npm scripts that coordinate both Node.js and Ruby toolchains.

**Production Build Pipeline** [package.json:7]()
```
npm run build → bundle exec jekyll build → workbox generateSW workbox-config.js
```

**Development Server** [package.json:9-10]()
```
npm run start → bundle exec jekyll serve --watch --config _config.yml
npm run watch → bundle exec jekyll serve --watch --config _config.yml,_config_development.yml --livereload
```

The watch command uses multiple Jekyll configuration files to enable development-specific settings and live reloading for efficient development iteration.

Sources: [package.json:7-11]()

---

