<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/web-stable-diffusion · page 4 Deployment · fetched 2026-11-18 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/build_site.sh](scripts/build_site.sh)
- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [scripts/local_deploy_site.sh](scripts/local_deploy_site.sh)

</details>



This document provides a comprehensive overview of the deployment options and processes for the Web Stable Diffusion project. It covers both local deployment (for development and testing) and GitHub Pages deployment (for public access). For information about the build pipeline that creates the deployable artifacts, see [Build Pipeline](#2).

## Deployment Overview

Web Stable Diffusion offers two main deployment methods, both using a common build process but with different final destinations. The deployment process takes the compiled WebAssembly modules, JavaScript files, and other assets produced by the build pipeline and prepares them for serving through a web server.

```mermaid
flowchart TD
    subgraph "Build Process"
        A["build_site.sh"] -->|"Copy assets"| B["Site Directory"]
        B -->|"Jekyll build"| C["Static Site Files"]
    end
    
    subgraph "Deployment Options"
        C --> D["Local Deployment"]
        C --> E["GitHub Pages Deployment"]
        
        D -->|"local_deploy_site.sh"| F["Jekyll Server\n(localhost:8889)"]
        E -->|"gh_deploy_site.sh"| G["GitHub Pages\n(websd.mlc.ai)"]
    end
    
    H["Model Parameters"] -->|"Symlink"| F
    H -->|"Copy"| G
```

Sources: [scripts/build_site.sh](), [scripts/local_deploy_site.sh](), [scripts/gh_deploy_site.sh]()

## Build Site Process

The site building process is the common foundation for both deployment methods, handled by the `build_site.sh` script. This script performs the following operations:

1. Takes a configuration file path as input (different for local vs. GitHub Pages)
2. Clears existing site distribution files
3. Creates necessary directories
4. Copies configuration, web assets, model files, and runtime dependencies
5. Builds the site using Jekyll

```mermaid
flowchart TD
    subgraph "Source Files"
        A["Configuration\n(local or gh-page config)"] 
        B["Web Files\n(HTML, JS)"]
        C["Model Files\n(WASM, scheduler constants)"]
        D["Runtime Files\n(TVM JS, tokenizers)"]
    end
    
    subgraph "build_site.sh"
        E["Copy Files"]
    end
    
    subgraph "Site Structure"
        F["_includes/\n(HTML templates)"]
        G["dist/\n(JS, WASM, assets)"]
        H["Configuration JSON"]
    end
    
    A --> E
    B --> E
    C --> E
    D --> E
    
    E --> F
    E --> G
    E --> H
    
    I["Jekyll Build"] --> J["_site/\n(Final Static Site)"]
    
    F --> I
    G --> I
    H --> I
```

Sources: [scripts/build_site.sh:1-28]()

### Key Files for Deployment

The following files are essential components deployed by the build process:

| File | Description | Destination |
|------|-------------|------------|
| stable_diffusion.html | Main HTML template | site/_includes |
| stable_diffusion.js | Core JavaScript implementation | site/dist |
| scheduler_*.json | Scheduler constants | site/dist |
| stable_diffusion_webgpu.wasm | WebGPU WebAssembly module | site/dist |
| stable_diffusion_xl.wasm | SDXL WebAssembly module | site/dist |
| tvmjs_*.js | TVM JavaScript runtime | site/dist |
| tokenizers-wasm | WebAssembly tokenizer | site/dist |
| configuration JSON | Site-specific config | site/ |

Sources: [scripts/build_site.sh:11-26]()

## Local Deployment

Local deployment is primarily used during development and testing. It builds the site with local-specific configurations and serves it using Jekyll's built-in web server.

### Local Deployment Process

```mermaid
flowchart TD
    A["local_deploy_site.sh"] -->|"Invoke"| B["build_site.sh with\nlocal-config.json"]
    B --> C["Build Site Files"]
    A -->|"Create Symlinks"| D["Link Parameters\n(to web-sd-shards-v1-5)"]
    A -->|"Create Symlinks"| E["Link Parameters\n(to web-sd-shards-xl)"]
    A -->|"Start Server"| F["Jekyll Server\n(localhost:8889)"]
    
    C --> F
    D --> F
    E --> F
```

Sources: [scripts/local_deploy_site.sh:1-11]()

The `local_deploy_site.sh` script performs these key steps:

1. Calls `build_site.sh` with the local configuration file (`web/local-config.json`)
2. Creates symbolic links from the parameter directories to the site directory:
   - `dist/params` → `site/_site/web-sd-shards-v1-5`
   - `dist/params_xl` → `site/_site/web-sd-shards-xl`
3. Starts a Jekyll server on localhost port 8889

To deploy locally, run:

```bash
./scripts/local_deploy_site.sh
```

The local deployment uses symbolic links to the parameter files instead of copying them, which saves disk space and build time during development.

Sources: [scripts/local_deploy_site.sh:1-11]()

## GitHub Pages Deployment

GitHub Pages deployment publishes the application to the public web. It builds the site with GitHub Pages-specific configurations and pushes the built files to the `gh-pages` branch.

### GitHub Pages Deployment Process

```mermaid
flowchart TD
    A["gh_deploy_site.sh"] -->|"Invoke"| B["build_site.sh with\ngh-page-config.json"]
    B --> C["Build Site Files"]
    
    A -->|"Git Operations"| D["Checkout gh-pages Branch"]
    A -->|"Copy Files"| E["Copy site/_site/* to docs/"]
    A -->|"Create Files"| F["Create .nojekyll and CNAME"]
    A -->|"Git Operations"| G["Commit and Push"]
    A -->|"Git Operations"| H["Return to main Branch"]
    
    C --> E
    D --> E
    E --> F
    F --> G
```

Sources: [scripts/gh_deploy_site.sh:1-19]()

The `gh_deploy_site.sh` script performs these key steps:

1. Calls `build_site.sh` with the GitHub Pages configuration file (`web/gh-page-config.json`)
2. Checks out the `gh-pages` branch
3. Cleans the `docs` directory
4. Copies the built site to the `docs` directory
5. Creates necessary GitHub Pages files:
   - `.nojekyll` to disable GitHub's Jekyll processing
   - `CNAME` with the domain name `websd.mlc.ai`
6. Commits and pushes the changes to GitHub
7. Returns to the main branch

To deploy to GitHub Pages, run:

```bash
./scripts/gh_deploy_site.sh
```

This will build and publish the site to the URL specified in the CNAME file (websd.mlc.ai).

Sources: [scripts/gh_deploy_site.sh:1-19]()

## Deployment Configuration Comparison

The following table highlights key differences between the two deployment options:

| Feature | Local Deployment | GitHub Pages Deployment |
|---------|------------------|------------------------|
| Configuration file | web/local-config.json | web/gh-page-config.json |
| Parameter handling | Symbolic links | Copied to docs directory |
| Access URL | http://localhost:8889 | https://websd.mlc.ai |
| Execution | Jekyll server (dynamic) | Static GitHub Pages hosting |
| Primary purpose | Development and testing | Public access |
| Script | local_deploy_site.sh | gh_deploy_site.sh |

Sources: [scripts/local_deploy_site.sh:1-11](), [scripts/gh_deploy_site.sh:1-19](), [scripts/build_site.sh:1-28]()

## Deployment Summary

The deployment system in Web Stable Diffusion is designed to be flexible, supporting both local development and public web hosting through GitHub Pages. Both deployment methods share a common build process, with specific optimizations for each target environment. The local deployment optimizes for development efficiency with symbolic links, while the GitHub Pages deployment ensures proper static site hosting for public access.

---

