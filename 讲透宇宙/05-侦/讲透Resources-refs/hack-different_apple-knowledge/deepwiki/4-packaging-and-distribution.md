<!-- source: DeepWiki mcp.deepwiki.com · repo hack-different/apple-knowledge · page 4 Packaging and Distribution · fetched 2026-11-16 -->

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-jekyll.yml](.github/workflows/build-jekyll.yml)
- [.github/workflows/publish-gem.yml](.github/workflows/publish-gem.yml)
- [.github/workflows/publish-npm.yml](.github/workflows/publish-npm.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/publish-site.yml](.github/workflows/publish-site.yml)
- [_packages/ruby/Gemfile](_packages/ruby/Gemfile)
- [_packages/ruby/Gemfile.lock](_packages/ruby/Gemfile.lock)

</details>



This document describes the packaging and distribution system used by the Apple Knowledge repository. It covers how the knowledge base data is transformed into consumable packages for different programming languages and platforms, as well as the automation processes that build and publish these packages.

For information about the data processing systems that generate and update the source data, see [Data Processing Systems](#3). For details on the CI/CD infrastructure supporting the distribution process, see [Development and CI/CD](#5).

## Distribution Architecture

The Apple Knowledge repository employs a multi-platform distribution strategy to make its data accessible to developers working with different programming languages and toolchains. The repository transforms YAML-based source data into platform-specific packages for Python, Ruby, and Node.js, as well as a static documentation site.

```mermaid
graph TD
    subgraph "Source Data" 
        YAML[("YAML Files in _data/")]
    end
    
    subgraph "Build Processes"
        BuildPy["Python Build"]
        BuildRuby["Ruby Build"] 
        BuildNode["Node.js Build"]
        BuildJekyll["Jekyll Build"]
    end
    
    subgraph "Package Registries"
        PyPI[("PyPI Registry")]
        RubyGems[("RubyGems Registry")]
        NPM[("NPM Registry")]
        GHPages[("GitHub Pages")]
    end
    
    subgraph "Consumer Applications"
        PyConsumer["Python Applications"]
        RubyConsumer["Ruby Applications"]
        NodeConsumer["Node.js Applications"]
        WebConsumer["Web/HTTP Clients"]
    end
    
    YAML --> BuildPy & BuildRuby & BuildNode & BuildJekyll
    
    BuildPy --> PyPI
    BuildRuby --> RubyGems
    BuildNode --> NPM
    BuildJekyll --> GHPages
    
    PyPI --> PyConsumer
    RubyGems --> RubyConsumer
    NPM --> NodeConsumer
    GHPages --> WebConsumer
```

Sources: [.github/workflows/publish-pypi.yml](), [.github/workflows/publish-gem.yml](), [.github/workflows/publish-npm.yml](), [.github/workflows/publish-site.yml]()

## Package Types

The repository distributes its data through four primary channels, each targeting a different platform or use case:

| Package Type | Target Registry | Primary Audience | File Format |
|--------------|----------------|------------------|-------------|
| Python Package | PyPI | Python developers | Python module with JSON data |
| Ruby Gem | RubyGems | Ruby developers | Ruby gem with JSON data |
| Node.js Package | NPM | JavaScript developers | NPM package with JSON data |
| Documentation Site | GitHub Pages | Web users | Static HTML/CSS/JS |

### Python Package

The Python package provides programmatic access to Apple Knowledge data for Python applications. It includes a simple API for accessing the structured data.

### Ruby Gem

The Ruby gem offers similar functionality to the Python package but tailored for Ruby applications. It's published to RubyGems and can be installed with `gem install`.

Sources: [_packages/ruby/Gemfile](), [_packages/ruby/Gemfile.lock]()

### Node.js Package 

The Node.js package delivers Apple Knowledge data to JavaScript applications, both in Node.js and browser environments.

### Documentation Site

The documentation site provides a human-readable interface to the Apple Knowledge data, built using Jekyll and hosted on GitHub Pages.

Sources: [.github/workflows/build-jekyll.yml]()

## Continuous Integration/Deployment Pipeline

The repository uses GitHub Actions to automate the building and publishing of packages. Each platform has dedicated workflows for building and publishing packages.

```mermaid
flowchart TD
    subgraph "Source Control"
        GitRepo["GitHub Repository"]
        PushMain["Push to main branch"]
    end
    
    subgraph "CI/CD Workflows"
        BuildPython["build-python.yml"]
        BuildRuby["build-ruby.yml"]
        BuildNode["build-node.yml"]
        BuildJekyll["build-jekyll.yml"]
        
        PublishPyPI["publish-pypi.yml"]
        PublishGem["publish-gem.yml"]
        PublishNPM["publish-npm.yml"]
        PublishSite["publish-site.yml"]
    end
    
    subgraph "Package Artifacts"
        PythonArtifact["Python Package artifacts"]
        RubyArtifact["Ruby Gem artifacts"]
        NodeArtifact["Node.js Package artifacts"]
        SiteArtifact["Jekyll Site artifacts"]
    end
    
    subgraph "Distribution Targets"
        PyPI["PyPI Registry"]
        RubyGems["RubyGems Registry"]
        NPM["NPM Registry"]
        GitHubPages["GitHub Pages"]
    end
    
    GitRepo --> PushMain
    PushMain --> BuildPython & BuildRuby & BuildNode & BuildJekyll
    
    BuildPython --> PythonArtifact
    BuildRuby --> RubyArtifact
    BuildNode --> NodeArtifact
    BuildJekyll --> SiteArtifact
    
    PythonArtifact --> PublishPyPI
    RubyArtifact --> PublishGem
    NodeArtifact --> PublishNPM
    SiteArtifact --> PublishSite
    
    PublishPyPI --> PyPI
    PublishGem --> RubyGems
    PublishNPM --> NPM
    PublishSite --> GitHubPages
```

Sources: [.github/workflows/publish-pypi.yml](), [.github/workflows/publish-gem.yml](), [.github/workflows/publish-npm.yml](), [.github/workflows/publish-site.yml]()

### Build Workflows

Each platform has a dedicated build workflow that generates package artifacts:

1. **Python Build**: Compiles the Python package using Poetry for dependency management
2. **Ruby Build**: Creates a Ruby gem with the bundled data
3. **Node.js Build**: Builds the Node.js package using Yarn
4. **Jekyll Build**: Generates the static documentation site

These workflows run independently but share the same source data.

### Publish Workflows

After successful builds, publish workflows handle the distribution to package registries:

1. **PyPI Publishing**: Uses the PyPA GitHub Action to publish to PyPI
   - Requires PyPI API token stored in GitHub Secrets
   - Uses Poetry for package management
   
   Sources: [.github/workflows/publish-pypi.yml:20-64]()

2. **RubyGems Publishing**: Publishes the gem to RubyGems
   - Requires RubyGems API key in GitHub Secrets
   - Configures credentials in the Ruby environment
   
   Sources: [.github/workflows/publish-gem.yml:11-39]()

3. **NPM Publishing**: Publishes the package to the NPM registry
   - Uses Node.js 20 runtime
   - Requires NPM authentication token in GitHub Secrets
   
   Sources: [.github/workflows/publish-npm.yml:14-48]()

4. **GitHub Pages Publishing**: Deploys the static site to GitHub Pages
   - Uses a custom Jekyll action
   - Publishes to the gh-pages branch
   
   Sources: [.github/workflows/publish-site.yml:9-35]()

## Common Package Structure Pattern

Despite targeting different platforms, the packages follow a common architectural pattern:

```mermaid
graph TD
    subgraph "Package Components"
        MetaFiles["Package Metadata Files"]
        DataFiles["Bundled Data Files"]
        API["Platform-specific API"]
        Tests["Test Suite"]
    end
    
    subgraph "Implementation Details"
        MetaFiles --> |"includes"| PkgConfig["Package Configuration\n(package.json, pyproject.toml, gemspec)"]
        
        DataFiles --> |"contains"| JSONData["JSON data files"]
        
        API --> |"provides"| GetDataFunc["getData()/get_data() function"]
        API --> |"provides"| TypeDefs["Type Definitions/Classes"]
        
        Tests --> |"verifies"| APIFunc["API functionality"]
        Tests --> |"verifies"| DataIntegrity["Data integrity"]
    end
    
    PkgConfig --> |"specifies"| Deps["Dependencies"]
    PkgConfig --> |"defines"| Version["Version"]
    
    JSONData --> |"accessed by"| GetDataFunc
    TypeDefs --> |"structures"| GetDataFunc
```

Sources: [_packages/ruby/Gemfile:1-11]()

## Package Usage Pattern

All packages expose a similar API pattern across platforms:

1. **Installation**: Via platform-specific package manager (pip, gem, npm)
2. **Import/Require**: Standard module import mechanism for the platform
3. **Data Access**: Through a standardized `get_data()` method (or equivalent)
4. **Data Structure**: Consistent JSON-like structure across platforms

This standardization allows developers to easily switch between platforms while maintaining a consistent mental model of the Apple Knowledge data.

## Publication Schedule

Packages are automatically published when changes are pushed to the main branch. The CI/CD system handles versioning based on Git commit history, ensuring that package versions remain synchronized across platforms.

Sources: [.github/workflows/publish-pypi.yml:11-14](), [.github/workflows/publish-gem.yml:3-6](), [.github/workflows/publish-npm.yml:6-9](), [.github/workflows/publish-site.yml:3-7]()

---

