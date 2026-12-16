<!-- source: DeepWiki mcp.deepwiki.com · repo ifrost/afterwriting-labs · page 5 Development · fetched 2026-11-12 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .travis.yml
- Gruntfile.js
- dev.html
- docs/adr/003-release-process.md
- docs/process.md
- js/main.js
- tools/changelog.js
- tools/release.sh
- tools/version.sh

</details>



This page provides a comprehensive guide for developers who want to contribute to or modify the afterwriting-labs project. It covers the development environment setup, build system, testing framework, continuous integration, and the release process. For information about the core architecture of the application, see [Core Architecture](#2).

## Development Environment Setup

To set up the development environment for afterwriting-labs:

1. Clone the repository: `git clone https://github.com/ifrost/afterwriting-labs.git`
2. Install dependencies: `npm install`
3. Start the development server: `npm start`

The development environment uses RequireJS for module loading. The main configuration is in [js/main.js](), which defines paths to libraries and other resources.

The development version of the application can be accessed through `dev.html`, which loads the application in development mode with non-minified files:

```mermaid
graph TD
    subgraph "Development Entry Point"
        DEV["dev.html"]
    end
    
    subgraph "Configuration"
        MAIN["main.js"]
        BOOTSTRAP["bootstrap/dev.js"]
    end
    
    subgraph "Resources"
        CSS["CSS Files"]
        LIBS["Libraries"]
    end
    
    DEV --> MAIN
    DEV --> BOOTSTRAP
    DEV --> CSS
    DEV --> LIBS
    MAIN --> LIBS
```

Sources: [dev.html](), [js/main.js]()

## Build System

The build system for afterwriting-labs is built on Grunt, a JavaScript task runner. It automates common tasks like minification, compilation, unit testing, and linting.

### Grunt Tasks

The main Grunt tasks defined in Gruntfile.js include:

| Task | Description |
|------|-------------|
| `build` | Builds the production version of the application |
| `utest` | Runs unit tests |
| `itest` | Runs integration tests |
| `atest` | Runs acceptance tests |
| `test` | Runs all tests (unit, integration, acceptance) |
| `coverage` | Generates code coverage reports |
| `doc` | Generates JSDoc documentation |

### Build Process

The build process for the application follows these steps:

```mermaid
graph TD
    subgraph "Preparation"
        CLEAN["clean:prebuild"]
    end
    
    subgraph "Compilation"
        HANDLEBARS["handlebars:compile"]
        REPLACE["replace"]
        BOOTSTRAP["concat:bootstrap"]
        REQUIREJS["requirejs"]
    end
    
    subgraph "Optimization"
        UGLIFY["shell:uglify"]
        CODEMIRROR["concat:codemirror"]
        CSSMIN["cssmin"]
    end
    
    subgraph "Packaging"
        COPY["copy"]
        COMPRESS["compress"]
        DOC["doc"]
    end
    
    CLEAN --> HANDLEBARS
    HANDLEBARS --> REPLACE
    REPLACE --> BOOTSTRAP
    BOOTSTRAP --> REQUIREJS
    REQUIREJS --> UGLIFY
    UGLIFY --> CODEMIRROR
    CODEMIRROR --> CSSMIN
    CSSMIN --> COPY
    COPY --> COMPRESS
    COMPRESS --> DOC
    DOC --> CLEANUP["clean:bootstrap"]
```

Sources: [Gruntfile.js:347-350]()

## Testing Framework

The project has a comprehensive testing framework that includes unit, integration, and acceptance tests. Tests are run using Mocha and are configured in Gruntfile.js.

### Test Types

```mermaid
graph TD
    subgraph "Test Hierarchy"
        TEST["test"]
        UNIT["utest - Unit Tests"]
        INTEGRATION["itest - Integration Tests"]
        ACCEPTANCE["atest - Acceptance Tests"]
        COVERAGE["coverage - Coverage Analysis"]
    end
    
    subgraph "Test Configuration"
        TEMPLATE_TEST["template:test"]
        TEMPLATE_INTEGRATION["template:integration"]
        TEMPLATE_ACCEPTANCE["template:acceptance"]
        TEMPLATE_COVERAGE["template:coverage"]
        HANDLEBARS["handlebars:test"]
    end
    
    subgraph "Test Execution"
        SHELL_UNIT["shell:unit"]
        SHELL_INTEGRATION["shell:integration"]
        SHELL_ACCEPTANCE["shell:acceptance"]
        SHELL_COVERAGE["shell:coverage"]
    end
    
    TEST --> UNIT
    TEST --> INTEGRATION
    TEST --> ACCEPTANCE
    
    UNIT --> TEMPLATE_TEST
    UNIT --> HANDLEBARS
    UNIT --> SHELL_UNIT
    
    INTEGRATION --> TEMPLATE_INTEGRATION
    INTEGRATION --> HANDLEBARS
    INTEGRATION --> SHELL_INTEGRATION
    
    ACCEPTANCE --> TEMPLATE_ACCEPTANCE
    ACCEPTANCE --> HANDLEBARS
    ACCEPTANCE --> SHELL_ACCEPTANCE
    
    COVERAGE --> TEMPLATE_COVERAGE
    COVERAGE --> SHELL_COVERAGE
```

Sources: [Gruntfile.js:336-346]()

### Running Tests

- **Unit Tests**: `grunt utest` or `grunt utest:debug` for debugging
- **Integration Tests**: `grunt itest` or `grunt itest:debug` for debugging
- **Acceptance Tests**: `grunt atest` or `grunt atest:debug` for debugging
- **All Tests**: `grunt test`
- **Code Coverage**: `grunt coverage`

The tests are executed using a Node.js test runner that loads the test specifications in a browser environment.

Sources: [Gruntfile.js:275-308]()

## CI/CD Pipeline

The project uses Travis CI for continuous integration and deployment. The configuration is defined in [.travis.yml]().

### CI/CD Workflow

```mermaid
graph TD
    subgraph "Trigger"
        PUSH["Git Push"]
        PR["Pull Request"]
    end
    
    subgraph "CI Process"
        CHECKOUT["Git Checkout"]
        TEST["Run Tests"]
        DEPLOY_CHECK["Check Deployment Flags"]
    end
    
    subgraph "Deployment Targets"
        NPM["NPM Package"]
        PAGES["GitHub Pages"]
    end
    
    PUSH --> CHECKOUT
    PR --> CHECKOUT
    CHECKOUT --> TEST
    TEST --> DEPLOY_CHECK
    
    DEPLOY_CHECK -- "[patch]/[minor]/[major] flag" --> NPM
    DEPLOY_CHECK -- "[gh-pages] flag" --> PAGES
```

Sources: [.travis.yml](), [tools/release.sh]()

### Deployment Configuration

Travis CI is configured to deploy the application to:

1. **NPM**: When merging to the master branch with a version flag in the commit message
2. **GitHub Pages**: When merging to the master branch with a `[gh-pages]` flag in the commit message

The deployment process is managed by the [tools/release.sh]() script, which checks the commit message for specific flags and performs the corresponding release actions.

Sources: [.travis.yml:9-30]()

## Release Process

The project follows semantic versioning for releases and has a structured process for managing versions and publishing.

### Versioning

Releases are triggered by adding specific flags to commit messages when merging pull requests:

- `[patch]`: Increment patch version (e.g., 1.1.1 → 1.1.2)
- `[minor]`: Increment minor version (e.g., 1.1.1 → 1.2.0)
- `[major]`: Increment major version (e.g., 1.1.1 → 2.0.0)
- `[gh-pages]`: Deploy to GitHub Pages

Version updates are handled by npm's versioning system, with the version number stored in `package.json`.

```mermaid
graph TD
    subgraph "Versioning Process"
        COMMIT["Commit with Version Flag"]
        CHECK["Check Version Flag"]
        VERSION["Update Version (npm version)"]
        TAG["Create Git Tag"]
        PUSH["Push to GitHub"]
    end
    
    subgraph "Deployment"
        NPM["Publish to NPM"]
        PAGES["Deploy to GitHub Pages"]
    end
    
    COMMIT --> CHECK
    CHECK -- "[patch]/[minor]/[major]" --> VERSION
    VERSION --> TAG
    TAG --> PUSH
    PUSH --> NPM
    
    CHECK -- "[gh-pages]" --> PAGES
```

Sources: [docs/process.md](), [tools/release.sh]()

### Changelog Generation

The project includes a script for generating changelogs, which extracts commit messages between releases:

```bash
node tools/changelog.js <repository-url>
```

This creates a `changelog.txt` file with a list of all commits since the last tag, which can be used to update the release page on GitHub.

Sources: [tools/changelog.js]()

### Hotfix Process

For applying hotfixes to older versions:

1. Create a `hotfix/X.Y` branch (where X.Y is the major.minor version)
2. Apply the fix either directly or through a feature branch and pull request
3. Add the `[patch]` flag to the commit message when merging to the hotfix branch

This allows releasing bugfixes for older versions without affecting the current development version.

Sources: [docs/process.md:29-38]()

## Documentation

The project uses JSDoc for code documentation. Generate the documentation with:

```bash
grunt doc
```

This will create documentation based on the JSDoc comments in the code using the docdash template.

Sources: [Gruntfile.js:303-305](), [Gruntfile.js:347]()

---

