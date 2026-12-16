<!-- source: DeepWiki mcp.deepwiki.com · repo compiler-explorer/compiler-explorer · page 6 Build and Deployment · fetched 2026-11-16 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/browserslist.yml](.github/workflows/browserslist.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/deploy-win.yml](.github/workflows/deploy-win.yml)
- [.github/workflows/label.yml](.github/workflows/label.yml)
- [.github/workflows/test-and-deploy.yml](.github/workflows/test-and-deploy.yml)
- [.github/workflows/test-frontend.yml](.github/workflows/test-frontend.yml)
- [.github/workflows/test-win.yml](.github/workflows/test-win.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/EWARM.md](docs/EWARM.md)
- [docs/README.md](docs/README.md)
- [docs/Roadmap.md](docs/Roadmap.md)
- [docs/internal/Preupdate-Checklist.md](docs/internal/Preupdate-Checklist.md)
- [etc/scripts/find-node](etc/scripts/find-node)
- [lib/compilers/v.ts](lib/compilers/v.ts)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [static/quick-fixes-handler.ts](static/quick-fixes-handler.ts)
- [webpack.config.esm.ts](webpack.config.esm.ts)

</details>



This document describes the build system, dependencies, and deployment processes used by Compiler Explorer. It covers how the codebase is compiled from source, tested, and deployed to production environments. For information about the configuration system that controls the application's runtime behavior, see [Configuration System](#2).

## Development Environment and Dependencies

Compiler Explorer is a Node.js application written primarily in TypeScript. The repository targets Node.js version 20 or higher, with version 22 being the recommended version as specified in the project's configuration files.

```mermaid
flowchart LR
    subgraph "Development Dependencies"
        TypeScript["TypeScript Compiler"]
        Webpack["Webpack + Plugins"]
        TestTools["Testing Tools\n(Vitest, Cypress)"]
        Linters["Linters\n(Biome)"]
    end
    
    subgraph "Runtime Dependencies"
        Express["Express.js Server"]
        MonacoEditor["Monaco Editor"]
        GoldenLayout["Golden Layout"]
        AWS["AWS SDK Modules"]
        Sentry["Sentry Error Tracking"]
    end
    
    Developer --> DevEnv["Development Environment"]
    DevEnv --> |"uses"| Node["Node.js v22+"]
    Node --> |"runs"| Scripts["npm/make scripts"]
    Scripts --> |"utilize"| Development Dependencies
    Development Dependencies --> |"build"| Application["Compiler Explorer App"]
    Application --> |"uses"| Runtime Dependencies
```

### Key Dependencies

The project relies on numerous dependencies for both development and runtime:

| Type | Key Dependencies |
| ---- | ---------------- |
| Server-side | Express, Winston, AWS SDK |
| Client-side | Monaco Editor, GoldenLayout, Bootstrap |
| Build tools | TypeScript, Webpack, Sass |
| Testing | Vitest, Cypress |
| Linting | Biome |

Sources: [package.json:20-85](), [package.json:87-135]()

## Local Development Workflow

The recommended development workflow uses `make dev` or `npm run dev`, which starts a development server with automatic reloading.

```mermaid
flowchart TD
    Developer["Developer"] --> |"make dev"| DevServer["Development Server"]
    DevServer --> |"auto-reload server"| ServerCodeChange["Server Code Change"]
    DevServer --> |"refresh required"| ClientCodeChange["Client Code Change"]
    DevServer --> |"http://localhost:10240"| Browser["Browser"]
```

### Key Development Commands

| Command | Description |
| ------- | ----------- |
| `make dev` | Runs the development server with hot reloading |
| `make run` | Builds and runs the application locally |
| `make debug` | Runs with debugging enabled |
| `make check` | Runs linting and tests |
| `make clean` | Removes build artifacts and cached data |

Sources: [Makefile:94-104](), [package.json:143-162]()

## Build Process

The build process consists of multiple steps orchestrated through npm scripts and Makefile targets.

```mermaid
flowchart TD
    Start["Start Build"] --> TSCompile["TypeScript Compilation\n(tsc)"]
    TSCompile --> WebpackBundle["Webpack Bundling"]
    WebpackBundle --> CopyAssets["Copy Static Assets"]
    CopyAssets --> Complete["Build Complete"]
    
    subgraph "Webpack Process"
        EntryPoints["Entry Points\n(main.ts, noscript.ts)"] --> Loaders["Process with Loaders\n(TS, CSS, SCSS, etc.)"]
        Loaders --> Plugins["Apply Plugins\n(Monaco, CSS Extraction, etc.)"]
        Plugins --> Optimizations["Optimizations\n(For Production)"]
        Optimizations --> OutputFiles["Generate Output Files"]
    end
```

### TypeScript Compilation

TypeScript files are compiled to JavaScript using `tsc`. The compilation is configured with several different tsconfig files for different parts of the codebase:

- `tsconfig.json` - Base configuration
- `tsconfig.backend.json` - Server-side code
- `tsconfig.frontend.json` - Client-side code
- `tsconfig.tests.json` - Test code

Sources: [package.json:159-161](), [Makefile:83]()

### Webpack Configuration

Frontend assets are bundled using Webpack as configured in `webpack.config.esm.ts`. Key aspects include:

- Entry points: `main.ts` and `noscript.ts`
- Output paths configured differently for development vs. production
- Loader configuration for different file types (TypeScript, CSS, SCSS, etc.)
- Plugins like MonacoEditorWebpackPlugin for editor support
- Optimization settings for production builds

Sources: [webpack.config.esm.ts:101-201]()

## Continuous Integration and Testing

Compiler Explorer uses GitHub Actions for continuous integration, with workflows defined in `.github/workflows/`.

```mermaid
flowchart TD
    PR["Pull Request/Push"] --> ConcurrentChecks

    subgraph "ConcurrentChecks"
        direction LR
        LinuxTests["Linux Tests"]
        WindowsTests["Windows Tests"]
        FrontendTests["Frontend Tests\n(Cypress)"]
        CodeQL["CodeQL Analysis"]
    end
    
    Push["Push to main branch"] --> BuildCheck["Build checks pass?"]
    BuildCheck -->|"Yes"| BuildDist["Build Distribution"]
    BuildDist --> Deploy["Deploy to S3/CloudFront"]
    Deploy --> SentryRelease["Create Sentry Release"]
    Deploy --> GitTag["Create Git Tag"]
```

### Key CI Workflows

| Workflow | Purpose |
| -------- | ------- |
| `test-and-deploy.yml` | Runs tests and deploys on main branch pushes |
| `test-win.yml` | Tests on Windows environments |
| `test-frontend.yml` | Runs Cypress frontend tests |
| `codeql-analysis.yml` | Performs security analysis |

Sources: [.github/workflows/test-and-deploy.yml:1-144](), [.github/workflows/test-win.yml:1-35](), [.github/workflows/test-frontend.yml:1-42](), [.github/workflows/codeql-analysis.yml:1-69]()

## Deployment Process

The deployment process is automated through GitHub Actions and involves building the application, deploying it to AWS S3, and configuring error tracking.

```mermaid
flowchart TD
    BuildDist["Build Distribution\n(build-dist.sh)"] --> ArchiveCreation["Create Distribution Archives"]
    ArchiveCreation --> StaticExtraction["Extract Static Files for Sentry"]
    StaticExtraction --> SentryConfig["Configure Sentry Release"]
    SentryConfig --> S3Upload["Upload to S3 Bucket"]
    S3Upload --> CloudFrontCDN["CloudFront CDN Distribution"]
    S3Upload --> GitTagging["Tag Git Commit"]
    S3Upload --> HashCheck["Post-deployment Hash Check"]
```

### Build and Distribution

The distribution package is built using the `etc/scripts/build-dist.sh` script, which:

1. Compiles the TypeScript code
2. Bundles frontend assets with Webpack
3. Creates archives of the built application
4. Provides release identification information for deployment

Sources: [.github/workflows/test-and-deploy.yml:57-81]()

### AWS Deployment

Built distributions are deployed to AWS S3 using the GitHub Actions S3 sync action. From there, content is distributed through CloudFront CDN. The process:

1. Uploads distribution files to S3 with public read permissions
2. Organizes files by branch/version in S3
3. Makes content available through the CloudFront CDN

Sources: [.github/workflows/test-and-deploy.yml:117-126]()

### Error Tracking with Sentry

After deployment, a Sentry release is created for error tracking:

1. The release is created with a unique identifier
2. Source maps are uploaded for accurate error reporting
3. The release is linked to the specific Git commit

Sources: [.github/workflows/test-and-deploy.yml:108-116]()

## Cross-Platform Support

Compiler Explorer supports both Linux and Windows environments, with special considerations for Windows deployments.

```mermaid
flowchart LR
    subgraph "Linux Deployment"
        LinuxBuild["Linux Build Process"] --> LinuxDeploy["Deploy to S3"]
        LinuxDeploy --> LinuxHashCheck["Hash Verification"]
    end
    
    subgraph "Windows Deployment"
        ManualTrigger["Manual Workflow Trigger"] --> WindowsBuild["Windows Build Process\n(PowerShell Script)"]
        WindowsBuild --> WindowsDeploy["Deploy to S3"]
    end
    
    Both["Both Platforms"] --> S3["AWS S3 Storage"]
    S3 --> CDN["CloudFront CDN"]
    CDN --> Users["End Users"]
```

### Windows-Specific Process

Windows deployments use a separate workflow (`deploy-win.yml`) that:

1. Is triggered manually with a specific build number
2. Uses PowerShell scripts for the build process
3. Deploys to AWS S3 similarly to the Linux deployment

Sources: [.github/workflows/deploy-win.yml:1-68]()

## Node.js Version Management

The build system includes safeguards to ensure the correct Node.js version is used:

1. The `etc/scripts/find-node` script locates and validates the Node.js executable
2. Version checks ensure compatibility (minimum v20, recommended v22)
3. Warnings are provided if non-recommended versions are used

Sources: [etc/scripts/find-node:1-47](), [package.json:16-18]()

## Conclusion

The build and deployment system for Compiler Explorer provides a robust framework for developing, testing, and deploying the application. By understanding these processes, contributors can more effectively participate in the project's development and ensure that their changes are properly built and deployed.

Sources: [package.json](), [Makefile](), [.github/workflows/test-and-deploy.yml](), [webpack.config.esm.ts]()

---

