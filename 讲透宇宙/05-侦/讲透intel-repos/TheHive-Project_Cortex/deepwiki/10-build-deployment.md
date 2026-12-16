<!-- source: DeepWiki mcp.deepwiki.com · repo TheHive-Project/Cortex · page 10 Build & Deployment · fetched 2026-11-19 -->

# Build & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [package/rpm/post](package/rpm/post)
- [project/Common.scala](project/Common.scala)
- [project/Dependencies.scala](project/Dependencies.scala)
- [project/DockerSettings.scala](project/DockerSettings.scala)
- [project/FrontEnd.scala](project/FrontEnd.scala)
- [project/PackageSettings.scala](project/PackageSettings.scala)
- [project/build.properties](project/build.properties)
- [project/plugins.sbt](project/plugins.sbt)

</details>



This document provides comprehensive technical documentation for building, packaging, and deploying Cortex from source. It covers the SBT multi-project build system, frontend compilation, artifact generation (Docker images, RPM, and Debian packages), and deployment strategies.

For information about configuring Cortex after deployment, see [Configuration Guide](#2.2). For details about the execution environments that Cortex supports (Process, Docker, Kubernetes), see [Execution Environments](#5.2).

---

## Build System Overview

Cortex uses SBT (Scala Build Tool) version 1.10.2 with a multi-project structure built on top of the Play Framework 2.9.5. The build produces multiple artifact types from a single source tree: Universal ZIP packages, Debian packages, RPM packages, and Docker images.

### Multi-Project Structure

The build is organized into three SBT projects:

**Project Structure:**

```mermaid
graph TB
    subgraph "SBT Projects"
        cortex["cortex<br/>(main project)"]
        elastic4play["elastic4play<br/>(library)"]
        cortexWithDeps["cortexWithDeps<br/>(Docker variant)"]
    end
    
    subgraph "Source Code"
        scalaBackend["Scala Backend<br/>app/, conf/"]
        frontend["Angular.js Frontend<br/>www/"]
        elastic4playLib["Elastic4Play Library<br/>elastic4play/"]
    end
    
    subgraph "Dependencies"
        playFramework["Play Framework 2.9.5"]
        scalaVersion["Scala 2.13.15"]
        dependencies["Dependencies.scala"]
    end
    
    elastic4playLib --> elastic4play
    scalaBackend --> cortex
    frontend --> cortex
    elastic4play --> cortex
    
    playFramework --> cortex
    playFramework --> elastic4play
    scalaVersion --> cortex
    scalaVersion --> elastic4play
    dependencies --> cortex
    
    cortex --> cortexWithDeps
    
    style cortex fill:#f9f9f9
    style cortexWithDeps fill:#f9f9f9
```

Sources: [build.sbt:12-53](), [build.sbt:57-70](), [build.sbt:73-83]()

| Project | Purpose | Key Dependencies |
|---------|---------|-----------------|
| `elastic4play` | Elasticsearch abstraction library | elastic4s 7.17.4, Akka streams |
| `cortex` | Main application (backend + frontend) | Play WS, Play Cache, Docker Java, Kubernetes client |
| `cortexWithDeps` | Docker variant with analysis tools | Inherits from `cortex` |

The `cortex` project depends on `elastic4play`, which provides the Elasticsearch persistence layer. The `cortexWithDeps` project is a virtual project used solely for Docker image generation with pre-installed analysis dependencies.

Sources: [build.sbt:12-14](), [build.sbt:57-70](), [build.sbt:73-83]()

### Key Build Dependencies

The project uses Scala 2.13.15 and Play Framework 2.9.5. Critical dependencies include:

- **Docker execution**: `docker-java-core` 3.4.0 and `docker-java-transport-zerodep` 3.4.0
- **Kubernetes execution**: `kubernetes-client` 6.13.5 (fabric8)
- **Clustering**: `akka-cluster` and `akka-cluster-typed` (version aligned with Play)
- **HTTP client**: `play-ws` and `play-ahc-ws`
- **Elasticsearch**: `elastic4s` 7.17.4 suite (core, http-streams, client-esjava)

Sources: [project/Dependencies.scala:1-28](), [build.sbt:22-36](), [build.sbt:60-68]()

### Version Scheme

Cortex uses a semantic versioning scheme with build numbers:

- **Release versions**: `X.Y.Z+N` (e.g., `3.2.1+1`)
- **Snapshot versions**: `X.Y.Z-SNAPSHOT+N` (e.g., `3.2.1-SNAPSHOT+1`)

Where:
- `X.Y.Z` is the semantic version
- `N` is the build number
- `-SNAPSHOT` indicates a development version

The version scheme is enforced by regex patterns that validate version strings during the build process.

Sources: [project/Common.scala:38-47]()

---

## Frontend Build

The frontend is an Angular.js application built with npm and webpack. The build process is integrated into the SBT build pipeline via the `FrontEnd` SBT auto-plugin.

### Frontend Build Process

```mermaid
graph LR
    subgraph "Frontend Source"
        wwwDir["www/"]
        packageJson["package.json"]
        webpack["webpack.config.js"]
        angularCode["Angular.js Code"]
    end
    
    subgraph "Build Steps"
        npmInstall["npm install<br/>--legacy-peer-deps"]
        npmBuild["npm run build<br/>(webpack 3.5.0)"]
    end
    
    subgraph "Output"
        distDir["www/dist/"]
        assets["Compiled Assets"]
    end
    
    subgraph "Integration"
        sbtTask["frontendFiles<br/>SBT task"]
        packageBin["Assets/packageBin<br/>mappings"]
    end
    
    wwwDir --> npmInstall
    packageJson --> npmInstall
    npmInstall --> npmBuild
    webpack --> npmBuild
    angularCode --> npmBuild
    
    npmBuild --> distDir
    distDir --> assets
    assets --> sbtTask
    sbtTask --> packageBin
    
    style npmInstall fill:#f9f9f9
    style npmBuild fill:#f9f9f9
```

Sources: [project/FrontEnd.scala:1-28]()

The `FrontEnd` auto-plugin defines a `frontendFiles` task that:

1. **Runs `npm install --legacy-peer-deps`** in the `www/` directory to install dependencies
2. **Executes `npm run build`** which invokes webpack 3.5.0 to compile and bundle the frontend
3. **Collects all files** from `www/dist/` directory
4. **Maps them** to the `www/` path in the package

The compiled frontend assets are then integrated into the Universal package via `Assets / packageBin / mappings` in the main `cortex` project.

Sources: [project/FrontEnd.scala:18-27](), [build.sbt:46]()

### Frontend Build Invocation

The frontend build is triggered automatically during SBT packaging tasks. The build process logs output to the SBT console:

```
[info] Building front-end ...
[info] npm install
[info] npm run build
```

Sources: [project/FrontEnd.scala:20-24]()

---

## Docker Images

Cortex produces two Docker image variants: a minimal base image and an extended "withdeps" image that includes pre-installed analysis tools.

### Docker Image Variants

**Image Architecture:**

```mermaid
graph TB
    subgraph "Base Image"
        baselayer["ghcr.io/strangebee/<br/>cortex-baselayer:rolling"]
        javaRuntime["Amazon Corretto 11"]
        minimalTools["Minimal System Tools"]
    end
    
    subgraph "Cortex Base Image"
        baseImage["thehiveproject/cortex:version"]
        cortexBinary["Cortex Application"]
        entrypoint["entrypoint script"]
        logback["logback.xml"]
    end
    
    subgraph "Cortex WithDeps Image"
        withdepsImage["thehiveproject/cortex:version-withdeps"]
        python["Python 2.7 & 3.x"]
        analysisTools["Manalyze, FLOSS"]
        cortexAnalyzers["Cortex-Analyzers<br/>dependencies"]
    end
    
    baselayer --> baseImage
    javaRuntime --> baselayer
    minimalTools --> baselayer
    
    cortexBinary --> baseImage
    entrypoint --> baseImage
    logback --> baseImage
    
    baseImage --> withdepsImage
    python --> withdepsImage
    analysisTools --> withdepsImage
    cortexAnalyzers --> withdepsImage
    
    style baseImage fill:#f9f9f9
    style withdepsImage fill:#f9f9f9
```

Sources: [project/DockerSettings.scala:1-113]()

| Image | Tag Format | Size | Use Case |
|-------|-----------|------|----------|
| Base | `thehiveproject/cortex:X.Y.Z+N` | Minimal | Production with external analyzer execution |
| WithDeps | `thehiveproject/cortex:X.Y.Z+N-withdeps` | Large (~1-2GB) | Development/testing with built-in analyzers |

Sources: [project/DockerSettings.scala:22-56](), [project/DockerSettings.scala:58-112]()

### Base Image Configuration

The base image uses `ghcr.io/strangebee/cortex-baselayer:rolling` as the foundation layer and includes:

- **Java Runtime**: Amazon Corretto 11 at `/usr/lib/jvm/java-11-amazon-corretto`
- **User Configuration**: Creates `cortex` user (UID 1001) and group (GID 1001), adds to `docker` group
- **Volume Mount**: `/var/lib/docker` for Docker-in-Docker scenarios
- **Port Exposure**: TCP port 9001
- **Entrypoint**: `/opt/cortex/entrypoint` script
- **Install Location**: `/opt/cortex`

The Dockerfile commands are constructed programmatically in SBT:

```scala
dockerCommands := Seq(
  Cmd("FROM", "ghcr.io/strangebee/cortex-baselayer:rolling"),
  Cmd("LABEL", "MAINTAINER=...", "repository=..."),
  Cmd("WORKDIR", "/opt/cortex"),
  Cmd("ENV", "JAVA_HOME", "/usr/lib/jvm/java-11-amazon-corretto"),
  run(createDefaultUser, setupDocker),
  Cmd("ADD", "--chown=root:root", "opt", "/opt"),
  Cmd("ADD", "--chown=cortex:cortex", "--chmod=755", "etc", "/etc"),
  Cmd("VOLUME", "/var/lib/docker"),
  ExecCmd("RUN", "chmod", "+x", "/opt/cortex/bin/cortex", "/opt/cortex/entrypoint"),
  Cmd("EXPOSE", "9001"),
  ExecCmd("ENTRYPOINT", "/opt/cortex/entrypoint"),
  ExecCmd("CMD")
)
```

Sources: [project/DockerSettings.scala:42-55]()

### WithDeps Image Configuration

The withdeps variant extends the base image by installing comprehensive analysis dependencies:

**Installed Components:**

1. **System Packages**:
   - `wkhtmltopdf`, `libfuzzy-dev`, `libimage-exiftool-perl`
   - Boost libraries (regex, program-options, system, filesystem)
   - Build tools (cmake, gcc, g++)
   - Image processing libraries (libjpeg, libtiff, libopenjp2, libwebp)

2. **Python Environments**:
   - Python 2.7 with pip
   - Python 3.x with pip
   - setuptools upgraded in both environments

3. **Analysis Tools**:
   - **Manalyze**: PE file analysis tool, built from source
   - **FLOSS**: FireEye's string extraction tool (v1.7.0)

4. **Cortex-Analyzers Dependencies**:
   - Clones `TheHive-Project/Cortex-Analyzers` repository
   - Installs all requirements.txt dependencies in both Python 2 and 3
   - Removes source after installation to reduce image size

The installation is performed in a single `RUN` command to minimize layer count:

Sources: [project/DockerSettings.scala:59-112]()

### Docker Build Settings

Common Docker settings applied to both variants:

- **Repository**: `thehiveproject`
- **Update Latest Tag**: Enabled for release versions (not RC or SNAPSHOT)
- **Group Layers**: Disabled (`PartialFunction.empty`)
- **Additional Mappings**:
  - `package/docker/entrypoint` → `/opt/cortex/entrypoint`
  - `package/logback.xml` → `/etc/cortex/logback.xml`
- **Excluded Files**: `application.conf` and package directory files

Sources: [project/DockerSettings.scala:30-41]()

---

## Package Creation

Cortex generates native packages for Debian and RPM-based Linux distributions. Both package types include systemd service files and init.d scripts for compatibility.

### Universal Package Structure

The Universal package (ZIP format) serves as the foundation for Debian and RPM packages:

**Universal Package Mappings:**

```mermaid
graph TB
    subgraph "Source Files"
        appConf["conf/application.sample"]
        logbackXml["package/logback.xml"]
        serviceFile["package/cortex.service"]
        initScript["package/cortex"]
        binaries["Compiled Binaries"]
    end
    
    subgraph "Universal Package"
        confDir["conf/"]
        packageDir["package/"]
        binDir["bin/"]
    end
    
    subgraph "Target Paths"
        appConfTarget["conf/application.conf"]
        logbackTarget["conf/logback.xml"]
        serviceTarget["package/cortex.service"]
        initTarget["package/cortex"]
    end
    
    appConf --> confDir
    confDir --> appConfTarget
    logbackXml --> confDir
    confDir --> logbackTarget
    serviceFile --> packageDir
    packageDir --> serviceTarget
    initScript --> packageDir
    packageDir --> initTarget
    binaries --> binDir
    
    style appConfTarget fill:#f9f9f9
    style logbackTarget fill:#f9f9f9
```

Sources: [project/PackageSettings.scala:80-91]()

The build process:
1. **Filters out** `conf/application.conf` from the original mappings
2. **Renames** `conf/application.sample` to `conf/application.conf`
3. **Removes** `conf/logback.xml` from original location
4. **Adds** package-specific files (service files, init scripts)

Sources: [project/PackageSettings.scala:80-91]()

### Debian Package Configuration

Debian packages (`.deb`) are configured with:

**Package Metadata:**
- **Version**: Full version string (e.g., `3.2.1+1`)
- **Maintainer**: `TheHive Project <support@thehive-project.org>`
- **Summary**: "Powerful Observable Analysis Engine"
- **Recommends**: `elasticsearch`

**File Mappings:**

| Source File | Target Path | Purpose |
|-------------|-------------|---------|
| `LICENSE` | `/usr/share/doc/cortex/copyright` | License information |
| `conf/application.sample` | `/etc/cortex/application.conf` | Configuration file |
| `package/logback.xml` | `/etc/cortex/logback.xml` | Logging configuration |
| `package/cortex.service` | `/etc/systemd/system/cortex.service` | systemd unit |
| `package/cortex` | `/etc/init.d/cortex` | SysV init script |

**Maintainer Scripts:**
- `postinst`: Post-installation tasks
- `prerm`: Pre-removal tasks
- `postrm`: Post-removal cleanup

The Debian package does not include a start script (`linuxMakeStartScript := None`) as service management is handled by systemd/init.d.

Sources: [project/PackageSettings.scala:59-69](), [project/PackageSettings.scala:101-114]()

### RPM Package Configuration

RPM packages use a two-part version scheme to comply with RPM versioning requirements:

**Version Handling:**

```mermaid
graph LR
    fullVersion["Version String<br/>X.Y.Z+N"]
    
    subgraph "Release Version"
        releaseMain["version = X.Y.Z"]
        releaseRel["release = N"]
    end
    
    subgraph "Snapshot Version"
        snapshotMain["version = X.Y.Z"]
        snapshotRel["release = N~SNAPSHOT"]
    end
    
    fullVersion --> releaseMain
    fullVersion --> releaseRel
    fullVersion --> snapshotMain
    fullVersion --> snapshotRel
    
    style releaseMain fill:#f9f9f9
    style snapshotMain fill:#f9f9f9
```

Sources: [project/PackageSettings.scala:18-31]()

For example:
- `3.2.1+1` becomes version `3.2.1`, release `1`
- `3.2.1-SNAPSHOT+1` becomes version `3.2.1`, release `1~SNAPSHOT`

**Package Metadata:**
- **Vendor**: Organization name from build settings
- **URL**: Organization homepage
- **License**: `AGPL`
- **Prefix**: `/opt` (installation location)

**Maintainer Scripts:**
- `pre`: Pre-installation tasks
- `preun`: Pre-uninstallation tasks
- `post`: Post-installation tasks (creates log directory)
- `postun`: Post-uninstallation cleanup

**RPM Signing:**

The build automatically signs RPM packages using GPG:

```scala
Process(
  "rpm" ::
    "--define" :: "_gpg_name TheHive Project" ::
    "--define" :: "_signature gpg" ::
    "--define" :: "__gpg_check_password_cmd /bin/true" ::
    "--define" :: "__gpg_sign_cmd ..." ::
    "--addsign" :: rpmFile.toString ::
    Nil
).!!
```

Sources: [project/PackageSettings.scala:43-56]()

The `post` script creates the log directory structure:

```bash
mkdir -p /var/log/cortex
touch /var/log/cortex/application.log
chown -R cortex:cortex /var/log/cortex
```

Sources: [package/rpm/post:1-3]()

### Package Artifacts

The build process generates multiple package formats simultaneously via the `packageBin` task:

```scala
packageBin := {
  (Debian / packageBin).value
  (Rpm / packageBin).value
  (Universal / packageBin).value
}
```

This produces:
- `cortex_X.Y.Z+N_all.deb` - Debian package
- `cortex-X.Y.Z-N.noarch.rpm` - RPM package (signed)
- `cortex-X.Y.Z+N.zip` - Universal ZIP package

Sources: [build.sbt:47-51]()

---

## Build Execution

### Building from Source

**Prerequisites:**
- JDK 11 (Amazon Corretto recommended)
- SBT 1.10.2
- Node.js and npm (for frontend)
- Docker (for Docker image builds)

**Build Commands:**

```bash
# Build all artifacts (Debian, RPM, Universal)
sbt packageBin

# Build only Universal ZIP
sbt universal:packageBin

# Build only Debian package
sbt debian:packageBin

# Build only RPM package
sbt rpm:packageBin

# Build Docker base image
sbt docker:publishLocal

# Build Docker withdeps image
sbt cortexWithDeps/docker:publishLocal
```

The frontend build is automatically triggered during any package build task.

Sources: [build.sbt:47-51](), [project/FrontEnd.scala:18-27]()

### Build Artifacts Location

After a successful build, artifacts are located at:

- Debian: `target/cortex_X.Y.Z+N_all.deb`
- RPM: `target/rpm/RPMS/noarch/cortex-X.Y.Z-N.noarch.rpm`
- Universal: `target/universal/cortex-X.Y.Z+N.zip`
- Docker: Local Docker registry (use `docker images` to list)

---

## Deployment Strategies

Cortex supports multiple deployment strategies, each optimized for different use cases.

### Deployment Options Comparison

```mermaid
graph TB
    subgraph "Bare Metal"
        debian["Debian/Ubuntu<br/>.deb package"]
        rpm["RHEL/CentOS<br/>.rpm package"]
        systemd["systemd service"]
    end
    
    subgraph "Containerized"
        docker["Docker<br/>docker run / docker-compose"]
        k8s["Kubernetes<br/>Helm / kubectl"]
    end
    
    subgraph "Requirements"
        elasticsearch["Elasticsearch 6.x/7.x"]
        jobDir["Job Directory<br/>(persistent storage)"]
    end
    
    debian --> systemd
    rpm --> systemd
    systemd --> elasticsearch
    
    docker --> elasticsearch
    k8s --> elasticsearch
    
    debian --> jobDir
    rpm --> jobDir
    docker --> jobDir
    k8s --> jobDir
    
    style debian fill:#f9f9f9
    style docker fill:#f9f9f9
```

Sources: [project/PackageSettings.scala:59-69](), [project/DockerSettings.scala:22-56]()

| Deployment Type | Package | Service Management | Configuration Path | Log Path |
|----------------|---------|-------------------|-------------------|----------|
| Debian/Ubuntu | `.deb` | systemd / init.d | `/etc/cortex/` | `/var/log/cortex/` |
| RHEL/CentOS | `.rpm` | systemd / init.d | `/etc/cortex/` | `/var/log/cortex/` |
| Docker Base | Image | Container lifecycle | Volume mount | Container logs |
| Docker WithDeps | Image | Container lifecycle | Volume mount | Container logs |
| Kubernetes | Image | K8s deployment | ConfigMap | Pod logs |

### Bare Metal Deployment

**Debian/Ubuntu:**

1. Install package: `sudo dpkg -i cortex_X.Y.Z+N_all.deb`
2. Configure: Edit `/etc/cortex/application.conf`
3. Start service: `sudo systemctl start cortex`
4. Enable on boot: `sudo systemctl enable cortex`

**RHEL/CentOS:**

1. Install package: `sudo rpm -i cortex-X.Y.Z-N.noarch.rpm`
2. Configure: Edit `/etc/cortex/application.conf`
3. Start service: `sudo systemctl start cortex`
4. Enable on boot: `sudo systemctl enable cortex`

The package installation creates the `cortex` user and group, sets up log directories, and installs the systemd service unit.

Sources: [project/PackageSettings.scala:101-114](), [package/rpm/post:1-3]()

### Docker Deployment

**Base Image (Minimal):**

```bash
docker run -d \
  --name cortex \
  -p 9001:9001 \
  -v /path/to/application.conf:/etc/cortex/application.conf \
  -v /path/to/job-directory:/tmp/cortex-jobs \
  thehiveproject/cortex:X.Y.Z+N
```

**WithDeps Image (Full Analyzers):**

```bash
docker run -d \
  --name cortex \
  -p 9001:9001 \
  -v /path/to/application.conf:/etc/cortex/application.conf \
  -v /path/to/job-directory:/tmp/cortex-jobs \
  thehiveproject/cortex:X.Y.Z+N-withdeps
```

The entrypoint script handles signal forwarding and graceful shutdown.

Sources: [project/DockerSettings.scala:35-37](), [project/DockerSettings.scala:43-55]()

### Kubernetes Deployment

When deploying to Kubernetes, consider:

1. **ConfigMap**: Mount `application.conf` via ConfigMap
2. **PersistentVolumeClaim**: Required for job directory persistence
3. **Service**: Expose port 9001 for API access
4. **Resource Limits**: Set appropriate CPU and memory limits
5. **Health Checks**: Configure liveness and readiness probes

The Docker images are designed to run as UID 1001 (cortex user) for security compliance.

Sources: [project/DockerSettings.scala:11-16](), [project/DockerSettings.scala:46]()

### Configuration Considerations

For all deployment types, ensure:

- **Elasticsearch connectivity**: Configure `search.uri` in `application.conf`
- **Job directory**: Writable directory for job execution (default: `/tmp/cortex-jobs`)
- **Docker socket**: Mount Docker socket if using Process runner with Docker workers
- **Network access**: Outbound connectivity for worker catalog downloads and analyzer APIs

For detailed configuration options, see [Configuration Guide](#2.2).

---

## Common Build Settings

All projects share common build settings defined in `Common.scala`:

**Scala Compiler Options:**
- Encoding: UTF-8
- Warnings: Deprecation, feature usage, unchecked operations
- Linting: Enabled with dead code and numeric widening warnings

**Test Configuration:**
- Parallel execution: Disabled (`Test / parallelExecution := false`)
- Forked JVM: Enabled (`Test / fork := true`)
- Max heap: 1GB (`javaOptions += "-Xmx1G"`)

**Dependency Management:**
- Log4j routing: `log4j-to-slf4j` redirects log4j2 to SLF4J
- Akka version: Aligned with Play Framework version

Sources: [project/Common.scala:8-36]()

---

## Troubleshooting Build Issues

**Frontend build failures:**
- Ensure Node.js and npm are installed
- Check `www/package.json` for dependency conflicts
- Use `--legacy-peer-deps` flag (already configured)

**Docker build failures:**
- Verify Docker daemon is running
- Check base image availability: `ghcr.io/strangebee/cortex-baselayer:rolling`
- For withdeps image, ensure sufficient disk space (build requires ~2GB)

**Package signing failures (RPM):**
- Ensure GPG key "TheHive Project" is available
- Verify GPG agent is running
- Check file permissions on RPM output directory

**Version parsing errors:**
- Ensure version follows format `X.Y.Z+N` or `X.Y.Z-SNAPSHOT+N`
- Check `version` setting in build configuration

Sources: [project/Common.scala:41-47](), [project/DockerSettings.scala:43](), [project/PackageSettings.scala:43-56]()

---

