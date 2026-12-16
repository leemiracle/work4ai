<!-- source: DeepWiki mcp.deepwiki.com · repo kaitai-io/kaitai_struct · page 4 Integration with Dependent Systems · fetched 2026-11-16 -->

# Integration with Dependent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [trigger-kaitai_struct_python_docker](trigger-kaitai_struct_python_docker)

</details>



This page documents how Kaitai Struct integrates with its dependent systems, specifically how updates to the core Kaitai Struct components automatically trigger rebuilds of dependent projects. For information about the CI/CD pipeline itself, see [CI/CD Pipeline](#2).

## Overview

The Kaitai Struct ecosystem includes several interdependent systems that need to be updated whenever the core compiler changes. To maintain synchronization, Kaitai Struct employs an automated trigger system that notifies dependent projects when new compiler versions are available, initiating their rebuild processes.

```mermaid
graph TD
    subgraph "Kaitai Struct Core"
        [ksc_main]:::code --> [buildNpmJsFile]:::code
        [ksc_main]:::code --> [packageBin_deb]:::code
    end

    subgraph "Artifacts"
        [buildNpmJsFile]:::code --> [npm_Package]
        [packageBin_deb]:::code --> [Debian_Package]
    end

    subgraph "Dependent Systems"
        [npm_Package] -.-> [WebIDE_Integration]
        [Debian_Package] -.-> [Python_Docker_Trigger]
    end

    [WebIDE_Integration] --> [ide_kaitai_io]
    [Python_Docker_Trigger] --> [Python_Docker_Image]

    classDef code font-family:monospace
```

**Diagram: Kaitai Struct Dependent Systems Integration**

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:48-56](), [trigger-kaitai_struct_python_docker:3-6]()

## Trigger System Architecture

The trigger system consists of specialized scripts and workflow steps that are called by the CI pipeline after successful builds and deployments. These mechanisms use API calls to initiate builds in the dependent systems.

### Key Components

| Component | Purpose | Location |
|-----------|---------|----------|
| Main CI Workflow | Orchestrates the build and artifact publication | [.github/workflows/main.yml:1-93]() |
| Python Docker Trigger | Script to initiate GitLab CI for Python Docker images | [trigger-kaitai_struct_python_docker:1-12]() |
| JS/npm Build Path | Prepares the compiler for Web IDE consumption | [.github/workflows/main.yml:40-42]() |

```mermaid
sequenceDiagram
    participant GHA as "GitHub Actions (.github/workflows/main.yml)"
    participant SBT as "sbt (compiler build)"
    participant APT as "kaitai-io/repo-apt-handle"
    participant PY_DOCKER as "trigger-kaitai_struct_python_docker"
    participant GL as "GitLab API"

    GHA->>SBT: run [fastOptJS], [buildNpmJsFile], [packageBin]
    SBT-->>GHA: compiler artifacts (.js, .deb, .zip)
    GHA->>APT: publish .deb to [packageskaitai] storage
    GHA->>PY_DOCKER: execute trigger script
    PY_DOCKER->>GL: curl -F [token] to [projects/10444125/trigger]
```

**Diagram: Trigger System Workflow**

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:60-68](), [trigger-kaitai_struct_python_docker:8-11]()

## Web IDE Integration

The Web IDE integration ensures that the online development environment at `ide.kaitai.io` always uses the latest compiler version. This is achieved by compiling the Scala source code into JavaScript.

For details, see [Web IDE Integration](#4.1).

### Build Process
The integration relies on the Scala.js target of the compiler. The CI pipeline executes specific `sbt` tasks to generate these artifacts:
* `fastOptJS`: Compiles the Scala code to a optimized JavaScript file [[.github/workflows/main.yml:40-40]()].
* `buildNpmJsFile`: Generates the primary JavaScript entry point for the compiler [[.github/workflows/main.yml:41-41]()].
* `buildNpmPackage`: Packages the resulting JS and metadata for distribution [[.github/workflows/main.yml:42-42]()].

Sources: [.github/workflows/main.yml:37-44](), [.github/workflows/main.yml:53-54]()

## Python Docker Image Integration

The Python Docker Image integration ensures that Docker containers using Kaitai Struct for Python include the latest unstable compiler build.

For details, see [Python Docker Image Trigger](#4.2).

### Trigger Process
1. **Debian Publication**: The CI workflow publishes the latest `.deb` package to the unstable repository using the `kaitai-io/repo-apt-handle` action [[.github/workflows/main.yml:60-68]()].
2. **Trigger Execution**: The `trigger-kaitai_struct_python_docker` script is invoked [[trigger-kaitai_struct_python_docker:1-12]()].
3. **GitLab Notification**: The script uses a `curl` command to send a POST request to the GitLab API for project `10444125`, passing a secure `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` [[trigger-kaitai_struct_python_docker:9-11]()].
4. **Image Rebuild**: The GitLab CI pipeline pulls the fresh `.deb` from the APT repository and rebuilds the image [[trigger-kaitai_struct_python_docker:3-6]()].

Sources: [.github/workflows/main.yml:60-68](), [trigger-kaitai_struct_python_docker:1-12]()

## Environment Variables and Secrets

The following table lists the environment variables and secrets used by the trigger system:

| Name | Type | Purpose | Used In |
|------|------|---------|---------|
| `KAITAI_STRUCT_PYTHON_DOCKER_TOKEN` | Secret | Authentication for GitLab API trigger | [trigger-kaitai_struct_python_docker:9-10]() |
| `AZURE_STORAGE_SAS_TOKEN` | Secret | Permission to upload .deb to apt repository | [.github/workflows/main.yml:63-63]() |
| `GPG_PRIV_KEY` / `GPG_PASSPHRASE` | Secret | Signing the Debian packages | [.github/workflows/main.yml:67-68]() |

Sources: [.github/workflows/main.yml:63-68](), [trigger-kaitai_struct_python_docker:9-10]()

---

