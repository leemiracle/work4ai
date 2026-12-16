<!-- source: DeepWiki mcp.deepwiki.com · repo hack-different/apple-knowledge · page 5 Development and CI/CD · fetched 2026-11-16 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-jekyll.yml](.github/workflows/build-jekyll.yml)
- [.github/workflows/build-python.yml](.github/workflows/build-python.yml)
- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/publish-gem.yml](.github/workflows/publish-gem.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-site.yml](.github/workflows/publish-site.yml)
- [.github/workflows/update.yml](.github/workflows/update.yml)
- [.idea/codestream.xml](.idea/codestream.xml)

</details>



This document provides a comprehensive overview of the development workflow and continuous integration/continuous deployment (CI/CD) processes used in the Apple Knowledge repository. It covers how code changes are processed, tested, built, and deployed through automated pipelines.

For specific details about the package formats and their usage, see [Packaging and Distribution](#4), and for information about data collection processes, refer to [Data Processing Systems](#3).

## CI/CD Architecture Overview

The Apple Knowledge repository utilizes GitHub Actions for all CI/CD processes. The system follows a modular approach where specialized workflows handle different aspects of the build and deployment pipeline.

```mermaid
flowchart TD
    subgraph "Data Sources"
        PRs["Pull Requests"]
        Scheduled["Scheduled Updates"]
    end

    subgraph "Testing"
        QualityChecks["Quality Checks<br>build-test.yml"]
    end

    subgraph "Build Pipelines"
        PythonBuild["Python Build<br>build-python.yml"]
        RubyBuild["Ruby Build<br>build-ruby.yml"]
        NodeBuild["Node.js Build<br>build-node.yml"]
        JekyllBuild["Jekyll Build<br>build-jekyll.yml"]
    end

    subgraph "Publication Pipelines"
        PublishPyPI["PyPI Publication<br>publish-pypi.yml"]
        PublishGem["RubyGems Publication<br>publish-gem.yml"]
        PublishNPM["NPM Publication<br>publish-npm.yml"]
        PublishSite["GitHub Pages<br>publish-site.yml"]
    end

    PRs --> QualityChecks
    Scheduled --> QualityChecks

    QualityChecks --> PythonBuild & RubyBuild & NodeBuild & JekyllBuild

    PythonBuild --> PublishPyPI
    RubyBuild --> PublishGem
    NodeBuild --> PublishNPM
    JekyllBuild --> PublishSite
```

Sources: [.github/workflows/update.yml:89-107](), [.github/workflows/publish-pypi.yml:16-17](), [.github/workflows/publish-gem.yml:8-9](), [.github/workflows/publish-npm.yml:11-12](), [.github/workflows/publish-site.yml:9-13]()

## Automated Data Updates

The repository features an automated data update system that periodically retrieves the latest information from external sources and creates pull requests with updated data.

```mermaid
flowchart TD
    Schedule["Schedule Trigger<br>(Daily at 8:00 UTC)"] --> Update
    ManualTrigger["Manual Workflow Dispatch"] --> Update

    subgraph "update.yml Workflow"
        Update["Periodic Update Job"]
        Cache["Cache Ruby Gems<br>and Temporary Data"]
        RakeUpdate["Run bundle exec rake update"]
        CommitChanges["Commit Changes to Branch"]
        CreatePR["Create Pull Request to main"]
    end

    subgraph "CI Testing"
        TestBuild["Run CI Tests"]
        BuildJekyll["Build Jekyll Site"]
        BuildPython["Build Python Package"]
        BuildRuby["Build Ruby Package"] 
        BuildNode["Build Node.js Package"]
    end

    Update --> Cache
    Cache --> RakeUpdate
    RakeUpdate --> CommitChanges
    CommitChanges --> CreatePR
    CreatePR --> TestBuild
    TestBuild --> BuildJekyll & BuildPython & BuildRuby & BuildNode
```

Sources: [.github/workflows/update.yml:1-107]()

The automated update process runs daily at 8:00 UTC and can also be triggered manually. It performs the following steps:

1. Checks out the repository (using an auto-update branch if it exists)
2. Sets up Ruby and caches dependencies
3. Runs the update Rake task that retrieves fresh data
4. Commits changes to a branch and creates a pull request
5. Triggers CI tests and builds to ensure the updates are valid

This automation ensures the data in the repository stays current with minimal manual intervention.

## Build Processes

The repository uses specialized build workflows for each package type. These workflows are defined as reusable GitHub Actions that can be called from other workflows.

### Python Package Build

The Python package build process uses Poetry for dependency management and package building.

```mermaid
flowchart TD
    Trigger["Workflow Call Trigger"] --> Checkout["Checkout Repository"]
    Checkout --> SetupPython["Set Up Python with Poetry"]
    SetupPython --> CacheVenv["Cache Virtual Environment"]
    CacheVenv --> InstallDeps["Install Dependencies"]
    InstallDeps --> UpdateVersion["Update Version String"]
    UpdateVersion --> ConvertData["Convert Data Files"]
    ConvertData --> RunTests["Run pytest"]
    RunTests --> BuildPackage["Build Package with Poetry"]
```

Sources: [.github/workflows/build-python.yml:1-65]()

The Python build process:
- Runs on multiple Python versions (3.10, 3.11, 3.12)
- Caches dependencies to speed up subsequent builds
- Updates the version string based on Git history
- Converts data files from YAML to JSON format
- Runs tests to ensure package functionality
- Builds the package with Poetry

### Ruby Package Build

Similar to the Python workflow, the Ruby package build uses Bundler for dependency management.

### Node.js Package Build

The Node.js build process uses Yarn for dependency management.

### Jekyll Site Build

The Jekyll site build process compiles the static documentation site.

```mermaid
flowchart TD
    Trigger["Workflow Call Trigger"] --> Checkout["Checkout Repository"]
    Checkout --> CacheGems["Cache Ruby Gems"]
    CacheGems --> SetupRuby["Setup Ruby 3.2"]
    SetupRuby --> BuildSite["Build Jekyll Site<br>bundle exec jekyll build"]
    BuildSite --> ArchiveArtifacts["Archive Site Artifacts"]
```

Sources: [.github/workflows/build-jekyll.yml:1-45]()

## Publication Pipelines

When changes are merged to the main branch, publication workflows automatically deploy packages to their respective package registries.

### PyPI Publication

The Python package publication workflow deploys to PyPI using the PyPI GitHub Action.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> BuildPython["Run Python Build<br>ci-build-python"]
    BuildPython --> PublishJob["pypi-push Environment"]
    PublishJob --> SetupPython["Setup Python 3.12"]
    SetupPython --> InstallPoetry["Install Poetry"]
    InstallPoetry --> CacheVenv["Cache Virtual Environment"]
    CacheVenv --> DownloadArtifacts["Download Package Artifacts"]
    DownloadArtifacts --> PublishToPyPI["Publish to PyPI<br>pypa/gh-action-pypi-publish"]
```

Sources: [.github/workflows/publish-pypi.yml:1-65]()

The PyPI publication workflow:
1. Triggers on push to the main branch
2. Calls the Python build workflow to ensure the package is built correctly
3. Sets up Python and Poetry
4. Downloads the Python package artifacts generated by the build workflow
5. Publishes the package to PyPI using the GitHub token stored in secrets

### RubyGems Publication

The Ruby package publication workflow deploys to RubyGems.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> BuildRuby["Run Ruby Build<br>ci-build-ruby"]
    BuildRuby --> PublishJob["gem-push Environment"]
    PublishJob --> SetupRuby["Setup Ruby 3.2"]
    SetupRuby --> DownloadArtifacts["Download Package Artifacts"]
    DownloadArtifacts --> ConfigureCredentials["Configure RubyGems Credentials"]
    ConfigureCredentials --> PublishToRubyGems["Publish to RubyGems<br>gem push"]
```

Sources: [.github/workflows/publish-gem.yml:1-40]()

### NPM Publication

The Node.js package publication workflow deploys to the NPM registry.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> BuildNode["Run Node Build<br>ci-build-node"]
    BuildNode --> PublishJob["node-push Environment"]
    PublishJob --> Checkout["Checkout Repository"]
    Checkout --> CacheNode["Cache Node Packages"]
    CacheNode --> SetupNode["Setup Node 20"]
    SetupNode --> DownloadArtifacts["Download Package Artifacts"]
    DownloadArtifacts --> PublishToNPM["Publish to NPM Registry<br>yarn publish"]
```

Sources: [.github/workflows/publish-npm.yml:1-49]()

### GitHub Pages Publication

The documentation site publication workflow deploys to GitHub Pages.

```mermaid
flowchart TD
    PushToMain["Push to main branch"] --> PublishJob["gh-pages Environment"]
    PublishJob --> Checkout["Checkout Repository"]
    Checkout --> CacheGems["Cache Ruby Gems"]
    CacheGems --> BuildAndDeploy["Build and Deploy with Jekyll Action"]
    BuildAndDeploy --> ArchiveArtifacts["Archive Site Artifacts"]
```

Sources: [.github/workflows/publish-site.yml:1-36]()

## Quality Checks

Before any build or publication process, the repository runs quality checks to ensure data integrity.

```mermaid
flowchart TD
    Trigger["Workflow Call Trigger"] --> InstallPackages["Install OS Packages"]
    InstallPackages --> Checkout["Checkout Repository"]
    Checkout --> CacheGems["Cache Ruby Gems"]
    CacheGems --> SetupRuby["Setup Ruby 3.2.2"]
    SetupRuby --> RunRake["Run Default Rake Task<br>bundle exec rake"]
    RunRake --> ArchiveArtifacts["Archive Data Artifacts"]
```

Sources: [.github/workflows/build-test.yml:1-47]()

The quality checks:
- Install required OS packages
- Set up Ruby environment
- Run the default Rake task, which performs various validation checks
- Archive the data artifacts for use in subsequent workflows

## Development Workflow

The typical development workflow in the Apple Knowledge repository follows these steps:

1. **Code Changes**:
   - Contributors create pull requests with code or data changes
   
2. **Automated Testing**:
   - GitHub Actions automatically run quality checks on pull requests
   - Build workflows ensure all packages can be built correctly
   
3. **Review Process**:
   - Maintainers review changes and provide feedback
   - Automated data updates create pull requests that follow the same review process
   
4. **Merge and Publication**:
   - Approved changes are merged to the main branch
   - Merges to main trigger publication workflows
   - Packages are automatically published to their respective registries
   
5. **Documentation Updates**:
   - The Jekyll site is automatically rebuilt and deployed to GitHub Pages

This workflow ensures that all changes are properly tested before being merged and automatically published when ready.

---

