<!-- source: DeepWiki mcp.deepwiki.com · repo kaitai-io/kaitai_struct · page 3 Deployment and Distribution · fetched 2026-11-16 -->

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)

</details>



This page documents how the Kaitai Struct compiler (`ksc`) and related tools are packaged and distributed to end users. It covers the various package formats, distribution channels, and the automated processes that deliver new versions of Kaitai Struct to users and dependent systems.

For details on the specific publishing mechanics, see [Package Publishing](#3.1). For details on containerized distribution, see [Docker Image Building](#3.2).

## Package Formats and Distribution Channels

Kaitai Struct compiler is distributed in several formats to accommodate different platforms and use cases. The primary build tool used is `sbt`, which handles the cross-compilation for JVM and JS targets.

### JavaScript (npm) Package

The JavaScript version of the compiler is generated using Scala.js. It is packaged to allow web applications (like the Web IDE) and Node.js tools to integrate the compiler directly.

```mermaid
flowchart TD
    subgraph "sbt_tasks [sbt]"
        A["fastOptJS"]
        B["buildNpmJsFile"]
        C["buildNpmPackage"]
    end
    
    A --> C
    B --> C
    C --> D["compiler/js/npm"]
    D --> E["npm Registry"]
```

Sources: [.github/workflows/main.yml:40-42]()

### Debian Package

A Debian package (`.deb`) is built for Linux users. The CI pipeline uses a specialized action to sign and upload this package to a custom APT repository.

```mermaid
flowchart TD
    subgraph "sbt_debian [sbt]"
        A["compilerJVM/debian:packageBin"]
    end
    
    A --> B["kaitai-struct-compiler_*_all.deb"]
    B --> C["kaitai-io/repo-apt-handle"]
    C --> D["Azure Storage (packageskaitai)"]
```

Sources: [.github/workflows/main.yml:43](), [.github/workflows/main.yml:61-68]()

### Universal Package

A platform-independent ZIP archive is created for users on platforms without native package managers or for those who prefer manual installation.

```mermaid
flowchart TD
    subgraph "sbt_universal [sbt]"
        A["compilerJVM/universal:packageBin"]
    end
    
    A --> B["kaitai-struct-compiler-*.zip"]
    B --> C["GitHub Actions Artifacts"]
```

Sources: [.github/workflows/main.yml:44](), [.github/workflows/main.yml:56]()

## Artifact Summary

When the CI/CD pipeline runs on the `master` branch, it creates and distributes the following artifacts:

| Artifact | Build Command | Distribution Channel | CI Path |
|----------|---------------|----------------------|------|
| **JS Compiler** | `fastOptJS` | GitHub Artifacts | `compiler/js/target/scala-*/kaitai-struct-compiler-fastopt.js` |
| **npm Package** | `buildNpmPackage` | npm Registry | `compiler/js/npm` |
| **Debian Package** | `compilerJVM/debian:packageBin` | APT Repository | `compiler/jvm/target/kaitai-struct-compiler_*_all.deb` |
| **Universal ZIP** | `compilerJVM/universal:packageBin` | GitHub Artifacts | `compiler/jvm/target/universal/kaitai-struct-compiler-*.zip` |

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:49-57]()

## Automated Integration Triggers

Kaitai Struct's deployment process includes "downstream" triggers to ensure the ecosystem stays in sync.

### Web IDE and JS Targets
The `fastOptJS` and `buildNpmJsFile` tasks produce the core logic used by the Kaitai Struct Web IDE. When new versions are pushed, the JS artifacts are updated to ensure the IDE has the latest language features and bug fixes. For details, see [Package Publishing](#3.1).

### Python Docker Image
The repository manages a submodule or helper mechanism (historically `trigger-kaitai_struct_python_docker`) to initiate rebuilds of Docker environments. This ensures that the Python-based tools and runtimes are available in a pre-configured container with the latest compiler version. For details, see [Docker Image Building](#3.2).

## Deployment Pipeline Overview

The high-level flow from code push to distributed package is managed by GitHub Actions.

```mermaid
flowchart TD
    push["git push origin master"] --> CI["GitHub Actions (main.yml)"]
    
    subgraph "Build Phase"
        CI --> compile["sbt compile"]
        compile --> JVM["JVM Artifacts"]
        compile --> JS["JS Artifacts"]
    end
    
    subgraph "Distribution Phase"
        JVM --> DEB["APT Repo (Azure)"]
        JVM --> ZIP["GitHub Artifacts"]
        JS --> NPM["npm Registry"]
    end
    
    subgraph "Downstream"
        DEB --> Docker["Python Docker Image"]
        NPM --> IDE["Web IDE"]
    end
```

Sources: [.github/workflows/main.yml:4-7](), [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:61-68]()

## Security and Signing
To ensure the integrity of distributed packages, the deployment process utilizes several secrets:
*   `AZURE_STORAGE_SAS_TOKEN`: Used to upload `.deb` packages to the APT host.
*   `GPG_PRIV_KEY` & `GPG_PASSPHRASE`: Used by `repo-apt-handle` to sign the Debian repository metadata.

Sources: [.github/workflows/main.yml:63-68]()

---

