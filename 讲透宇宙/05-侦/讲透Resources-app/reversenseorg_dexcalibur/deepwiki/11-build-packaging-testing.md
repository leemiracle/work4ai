<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 11 Build, Packaging & Testing · fetched 2026-11-16 -->

# Build, Packaging & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/CI.yml](.github/workflows/CI.yml)
- [.github/workflows/DockerExtra.yml](.github/workflows/DockerExtra.yml)
- [scripts/os_scripts/darwin.build.sh](scripts/os_scripts/darwin.build.sh)
- [scripts/os_scripts/darwin.prebuild.sh](scripts/os_scripts/darwin.prebuild.sh)
- [scripts/os_scripts/darwin.test.js](scripts/os_scripts/darwin.test.js)
- [scripts/os_scripts/linux.build.sh](scripts/os_scripts/linux.build.sh)
- [scripts/os_scripts/linux.prebuild.sh](scripts/os_scripts/linux.prebuild.sh)
- [src/webserver/WebGuiHelper.ts](src/webserver/WebGuiHelper.ts)

</details>



## Purpose and Scope
This page serves as a high-level overview of the build, packaging, deployment, and testing infrastructure of Dexcalibur. The codebase relies on automated GitHub Actions workflows [/.github/workflows/CI.yml:1-208], containerization pipelines [/.github/workflows/DockerExtra.yml:1-147], platform-specific shell scripts [scripts/os_scripts/linux.build.sh:1-97], and structured unit test suites to maintain cross-platform stability and deployment readiness.

For detailed information, refer to the child pages:
- [CI/CD & Build Scripts](#11.1)
- [Docker Images & Deployment](#11.2)
- [Test Infrastructure](#11.3)

---

## Build and Deployment Pipeline Architecture

The following diagram bridges the natural language concepts of build triggers and packaging steps to their concrete files and build scripts within the repository.

```mermaid
graph TD
    Trigger[Workflow Trigger] -->|github_action| GHWorkflow[".github/workflows/CI.yml"]
    GHWorkflow -->|matrix_test| NodeTest["Node Test Job"]
    GHWorkflow -->|build_core| BuildScript["Build Script Execution"]
    
    subgraph BuildScripts ["OS Build Scripts"]
        LinuxBuild["scripts/os_scripts/linux.build.sh"]
        DarwinBuild["scripts/os_scripts/darwin.build.sh"]
    end
    
    BuildScript --> LinuxBuild
    BuildScript --> DarwinBuild
    
    LinuxBuild -->|transpile| TSC["TypeScript Compiler tsc"]
    DarwinBuild -->|transpile| TSC
    
    TSC --> PackageArtifacts["Tarball & Node Packaging"]
    
    DockerTrigger[Docker Trigger] --> DockerWorkflow[".github/workflows/DockerExtra.yml"]
    DockerWorkflow --> DockerBase["docker/linux_x64/Dockerfile.base"]
```
*Sources: [/.github/workflows/CI.yml:1-158], [/.github/workflows/DockerExtra.yml:35-89], [scripts/os_scripts/linux.build.sh:1-97], [scripts/os_scripts/darwin.build.sh:1-92]*

---

## 11.1 CI/CD & Build Scripts

The continuous integration pipeline is defined via GitHub Actions workflows [/.github/workflows/CI.yml:1-87] which orchestrate automated testing across multiple Node.js versions (`20`, `22`, `24`) [/.github/workflows/CI.yml:88-102] and handle static analysis. Platform-specific build scripts (`linux.build.sh`, `darwin.build.sh`) handle environment preparation, TypeScript transpilation (`tsc`), dependency pruning, and artifact bundling [scripts/os_scripts/linux.build.sh:1-97, scripts/os_scripts/darwin.build.sh:1-92].

For deep dives into GitHub Actions workflows, OS-specific prebuild/build steps, `tsconfig` variants, `.npmignore`, and packaging rules, see [CI/CD & Build Scripts](#11.1).

*Sources: [/.github/workflows/CI.yml:1-208], [scripts/os_scripts/linux.build.sh:1-97], [scripts/os_scripts/darwin.build.sh:1-92], [scripts/os_scripts/linux.prebuild.sh:1-2], [scripts/os_scripts/darwin.prebuild.sh:1-2]*

---

## 11.2 Docker Images & Deployment

Deployment configurations include container definitions for base environments and application runtimes [/.github/workflows/DockerExtra.yml:1-89]. Toolchain provisioning, environment variables, port mappings, and volume mounts are managed to support headless execution and remote engine nodes. Web GUI configurations are parsed via [src/webserver/WebGuiHelper.ts:29-69] to mount specific user interfaces into the web server.

For details on base/app Dockerfiles, toolchain provisioning via `dexcalibur-adm`, environment variables, and UI image mounting, see [Docker Images & Deployment](#11.2).

*Sources: [/.github/workflows/DockerExtra.yml:1-147], [src/webserver/WebGuiHelper.ts:29-69]*

---

## 11.3 Test Infrastructure

The testing framework validates core engine behaviors, authentication services, parsers, and inspectors through automated test suites [/.github/workflows/CI.yml:88-102]. Test execution leverages specialized fixtures, workspace layouts, and execution helpers to simulate runtime environments and inspect analysis outputs.

For information regarding the `test/` directory layout, test fixtures, `TestHelper`/`TestExecHelper`, and unit test patterns across settings and parsers, see [Test Infrastructure](#11.3).

*Sources: [/.github/workflows/CI.yml:88-102], [scripts/os_scripts/darwin.test.js:1-1]*

---

