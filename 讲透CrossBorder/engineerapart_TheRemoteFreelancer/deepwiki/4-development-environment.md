<!-- source: DeepWiki mcp.deepwiki.com · repo engineerapart/TheRemoteFreelancer · page 4 Development Environment · fetched 2026-11-17 -->

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/yarn.lock](docs/yarn.lock)

</details>



This document describes the technical setup required to develop and contribute to TheRemoteFreelancer project. It covers the tools, dependencies, and configuration needed to work with both the content and the Jekyll-based documentation website. For information on how to add new resources or make content contributions, see [Contributing Guide](#4.1).

## Overview of Development Stack

TheRemoteFreelancer uses a modern web development stack for its documentation site, with Jekyll as the static site generator and various Node.js-based tools for CSS processing and optimization.

### Development Stack Architecture

```mermaid
graph TD
    subgraph "Core Technologies"
        Jekyll["Jekyll (Static Site Generator)"]
        Node["Node.js (Development Environment)"]
        TailwindCSS["Tailwind CSS (Utility Framework)"]
        PostCSS["PostCSS (CSS Processing)"]
    end
    
    subgraph "Build Pipeline"
        SourceFiles["Source Files (MD, HTML, CSS)"]
        Jekyll --> StaticHTML["Static HTML (_site/)"]
        TailwindCSS --> ProcessedCSS["Processed CSS"]
        PostCSS --> OptimizedCSS["Optimized CSS"]
        
        SourceFiles --> Jekyll
        SourceFiles --> TailwindCSS
        ProcessedCSS --> PostCSS
        OptimizedCSS --> StaticHTML
    end
    
    Node --> TailwindCSS
    Node --> PostCSS
```

Sources: 
- docs/package.json
- docs/package-lock.json
- .gitignore

## Prerequisites

To work on TheRemoteFreelancer, you need the following installed on your system:

- Git (for version control)
- Ruby and Bundler (for Jekyll)
- Node.js (for CSS processing tools)
- Yarn or npm (package managers)

## Setup Process

### Installation Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/engineerapart/TheRemoteFreelancer.git
   cd TheRemoteFreelancer
   ```

2. Install Node.js dependencies:
   ```bash
   cd docs
   yarn install
   # or: npm install
   ```

3. Install Jekyll and Ruby dependencies (if not already set up)
4. Start the development server:
   ```bash
   bundle exec jekyll serve
   ```

5. Access the site at `http://localhost:4000`

### Development Workflow

```mermaid
flowchart LR
    EditContent["Edit Content"] --> JekyllServe["Jekyll Server"]
    JekyllServe --> Preview["Preview (localhost:4000)"]
    Preview --> MakeChanges["Make Changes"]
    MakeChanges --> JekyllServe
    Preview --> Commit["Git Commit"]
    Commit --> Push["Git Push"]
    Push --> GHPages["GitHub Pages Deployment"]
    
    subgraph "Content Sources"
        README["README.md"] --> EditContent
        CSV["sites.csv"] --> EditContent
        Templates["_layouts/*.html"] --> EditContent
        CSS["CSS files"] --> EditContent
    end
```

Sources:
- .gitignore
- System Architecture Overview diagram

## Node.js Dependencies

TheRemoteFreelancer uses several Node.js packages for CSS processing and site optimization:

| Dependency | Version | Purpose |
|------------|---------|---------|
| tailwindcss | ^2.0.3 | Utility-first CSS framework |
| postcss | ^8.2.10 | CSS transformation tool |
| autoprefixer | ^10.2.5 | Add vendor prefixes to CSS |
| cssnano | ^4.1.10 | CSS minification |
| postcss-cli | ^8.3.1 | Command-line interface for PostCSS |
| postcss-import | ^14.0.0 | Handle CSS imports |
| @tailwindcss/typography | ^0.4.0 | Typography plugin for Tailwind |
| @tailwindcss/line-clamp | ^0.2.0 | Text truncation utilities |
| @fullhuman/postcss-purgecss | ^4.0.2 | Remove unused CSS |

Sources:
- [docs/package.json:4-14]()

## CSS Processing Pipeline

The project employs a sophisticated CSS processing pipeline to optimize the styling of the documentation website:

```mermaid
flowchart TD
    SourceCSS["Source CSS Files"] --> Import["postcss-import"]
    Import --> Tailwind["Tailwind CSS Processing"]
    Tailwind --> Autoprefixer["Autoprefixer"]
    Autoprefixer --> PurgeCSS["PurgeCSS (Production)"]
    PurgeCSS --> Minify["cssnano (Minification)"]
    Minify --> Final["Final CSS Output"]
```

Sources:
- [docs/package.json:4-14]()
- [docs/package-lock.json:10-23]()

## Project Structure

The key directories and files for development are:

```
TheRemoteFreelancer/
├── README.md              # Main content source
├── sites.csv              # Structured data for resources
├── docs/                  # Jekyll website
│   ├── _config.yml        # Jekyll configuration
│   ├── _layouts/          # Layout templates
│   ├── _includes/         # Reusable components
│   ├── assets/            # Static assets
│   ├── package.json       # Node.js dependencies
│   └── node_modules/      # Installed dependencies (gitignored)
└── .gitignore             # Git ignore rules
```

Sources:
- .gitignore
- System Architecture Overview

## Building for Production

To create a production build of the site:

```bash
cd docs
JEKYLL_ENV=production bundle exec jekyll build
```

The production build process includes:
1. Jekyll site generation
2. CSS optimization with PostCSS
3. Unused CSS removal with PurgeCSS
4. CSS minification with cssnano
5. Vendor prefix addition with Autoprefixer

The output will be in the `_site` directory, which contains the complete static site ready for deployment.

## Troubleshooting Common Issues

### Jekyll Cache Issues

If you encounter problems with stale content:

```bash
bundle exec jekyll clean
bundle exec jekyll serve
```

### Node.js Dependency Issues

If you have issues with Node.js dependencies:

```bash
# Update dependencies
yarn upgrade
# or
npm update

# Reinstall dependencies
rm -rf node_modules
yarn install
# or
npm ci
```

### Git Ignored Files

These files and directories are ignored by Git and won't be tracked:

- `_site/` (Jekyll output)
- `.sass-cache/`
- `.jekyll-metadata`
- `.jekyll-cache/`
- `node_modules/`
- `.DS_Store`

Sources:
- [.gitignore:1-12]()

---

