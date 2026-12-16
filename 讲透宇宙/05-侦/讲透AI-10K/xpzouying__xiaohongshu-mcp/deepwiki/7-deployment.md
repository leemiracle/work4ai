<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 7 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/tag-release.yml](.github/workflows/tag-release.yml)
- [Dockerfile](Dockerfile)
- [docker/README.md](docker/README.md)
- [docker/docker-compose.yml](docker/docker-compose.yml)

</details>



This document covers the deployment options and infrastructure for the xiaohongshu-mcp system, including automated build pipelines, distribution methods, and runtime deployment scenarios. For detailed Docker deployment instructions, see [Docker Deployment](#7.1). For system service configuration, see [System Service Setup](#7.2). For CI/CD pipeline details, see [CI/CD and Release Process](#7.3).

## Deployment Architecture Overview

The xiaohongshu-mcp system supports multiple deployment patterns designed for different use cases, from local development to production service deployment.

### Deployment Options Matrix

| Deployment Method | Use Case | Platform Support | Service Management |
|-------------------|----------|------------------|-------------------|
| Pre-compiled Binaries | Quick setup, testing | macOS, Windows, Linux | Manual or system service |
| Docker Container | Production, isolation | Linux, macOS, Windows | Docker Compose, orchestration |
| Source Compilation | Development, customization | Any Go-supported platform | Manual or system service |
| System Service | Background operation | macOS (launchctl), Linux (systemd) | Automatic startup |

### Core Deployment Components

```mermaid
graph TB
    subgraph "Build Pipeline"
        AutoBuild["Automated Build<br/>.github/workflows/release.yml"]
        ManualRelease["Manual Release<br/>.github/workflows/tag-release.yml"]
        MultiPlatform["Multi-platform Builds<br/>macOS/Windows/Linux"]
    end
    
    subgraph "Distribution Artifacts"
        MainBinary["xiaohongshu-mcp-*<br/>Main MCP Service"]
        LoginTool["xiaohongshu-login-*<br/>Authentication Tool"]
        PackagedRelease["Compressed Archives<br/>.tar.gz/.zip"]
    end
    
    subgraph "Runtime Deployment"
        DirectExecution["Direct Binary Execution<br/>./xiaohongshu-mcp-*"]
        SystemService["Background Service<br/>launchctl/systemd"]
        DockerContainer["Container Deployment<br/>Docker/Compose"]
    end
    
    subgraph "Dependencies"
        ChromeBrowser["Chrome Browser<br/>google-chrome-stable"]
        CookieStorage["Cookie Storage<br/>COOKIES_PATH"]
        DataVolumes["Data Persistence<br/>./data/ /app/images"]
    end
    
    AutoBuild --> PackagedRelease
    ManualRelease --> PackagedRelease
    MultiPlatform --> MainBinary
    MultiPlatform --> LoginTool
    
    PackagedRelease --> DirectExecution
    PackagedRelease --> SystemService
    PackagedRelease --> DockerContainer
    
    DockerContainer --> ChromeBrowser
    DockerContainer --> DataVolumes
    DockerContainer --> CookieStorage
```

**Sources:** [.github/workflows/release.yml:1-168](), [.github/workflows/tag-release.yml:1-161](), [Dockerfile:16-85](), [docker/docker-compose.yml:1-18]()

## Build and Release Pipeline

The system uses GitHub Actions for automated builds and releases, supporting both continuous deployment and manual versioned releases.

### Automated Build Workflow

```mermaid
graph LR
    subgraph "Trigger Conditions"
        PushMain["Push to main<br/>paths-ignore filters"]
        ManualDispatch["workflow_dispatch<br/>Manual trigger"]
    end
    
    subgraph "Build Process"
        GoSetup["Set up Go 1.24<br/>actions/setup-go@v4"]
        VersionGen["Generate version<br/>vYYYY.MM.DD.HHMM-SHA"]
        MultiplatformBuild["Multi-platform Build<br/>CGO_ENABLED=0"]
    end
    
    subgraph "Platform Targets"
        DarwinARM64["darwin-arm64<br/>Apple Silicon"]
        DarwinAMD64["darwin-amd64<br/>Intel Mac"]
        WindowsAMD64["windows-amd64<br/>.exe"]
        LinuxAMD64["linux-amd64<br/>Static binary"]
        LinuxARM64["linux-arm64<br/>Static binary"]
    end
    
    subgraph "Packaging"
        TarGZ["tar.gz archives<br/>Unix platforms"]
        ZipFile["zip archive<br/>Windows platform"]
    end
    
    subgraph "Release Management"
        CleanOld["Clean old releases<br/>Keep 10 latest"]
        CreateRelease["Create GitHub Release<br/>softprops/action-gh-release"]
    end
    
    PushMain --> GoSetup
    ManualDispatch --> GoSetup
    GoSetup --> VersionGen
    VersionGen --> MultiplatformBuild
    
    MultiplatformBuild --> DarwinARM64
    MultiplatformBuild --> DarwinAMD64
    MultiplatformBuild --> WindowsAMD64
    MultiplatformBuild --> LinuxAMD64
    MultiplatformBuild --> LinuxARM64
    
    DarwinARM64 --> TarGZ
    DarwinAMD64 --> TarGZ
    LinuxAMD64 --> TarGZ
    LinuxARM64 --> TarGZ
    WindowsAMD64 --> ZipFile
    
    TarGZ --> CleanOld
    ZipFile --> CleanOld
    CleanOld --> CreateRelease
```

**Sources:** [.github/workflows/release.yml:31-118](), [.github/workflows/release.yml:56-79]()

### Binary Build Configuration

The build process creates statically linked binaries to avoid runtime dependencies (GLIBC issues):

| Platform | GOOS | GOARCH | CGO_ENABLED | Output Pattern |
|----------|------|--------|-------------|----------------|
| macOS Apple Silicon | `darwin` | `arm64` | `0` | `xiaohongshu-mcp-darwin-arm64` |
| macOS Intel | `darwin` | `amd64` | `0` | `xiaohongshu-mcp-darwin-amd64` |
| Windows x64 | `windows` | `amd64` | `0` | `xiaohongshu-mcp-windows-amd64.exe` |
| Linux x64 | `linux` | `amd64` | `0` | `xiaohongshu-mcp-linux-amd64` |
| Linux ARM64 | `linux` | `arm64` | `0` | `xiaohongshu-mcp-linux-arm64` |

Each platform builds both the main service and the login tool:
- Main service: `xiaohongshu-mcp-*` [ .github/workflows/release.yml:61 ]()
- Login tool: `xiaohongshu-login-*` [ .github/workflows/release.yml:62 ]()

**Sources:** [.github/workflows/release.yml:56-79](), [.github/workflows/tag-release.yml:49-71]()

## Distribution Methods

### GitHub Releases

Automated releases use timestamp-based versioning:
```
v{YYYY}.{MM}.{DD}.{HHMM}-{commit-sha}
```
[ .github/workflows/release.yml:50-52 ]()

Manual releases use semantic versioning (e.g., `v1.0.0`) and generate a changelog from the previous tag. [ .github/workflows/tag-release.yml:31-91 ]()

### Package Contents

Each release package contains:
- `xiaohongshu-mcp-*`: Main MCP service binary
- `xiaohongshu-login-*`: Authentication helper tool
[ .github/workflows/release.yml:133-135 ]()

### Download Selection Guide

```mermaid
graph TD
    UserSystem["User's System"]
    
    UserSystem --> MacCheck{"macOS?"}
    UserSystem --> WinCheck{"Windows?"}
    UserSystem --> LinuxCheck{"Linux?"}
    
    MacCheck -->|Yes| MacArch{"Apple Silicon?"}
    MacArch -->|Yes| DarwinARM64["xiaohongshu-mcp-darwin-arm64.tar.gz"]
    MacArch -->|No| DarwinAMD64["xiaohongshu-mcp-darwin-amd64.tar.gz"]
    
    WinCheck -->|Yes| WindowsPackage["xiaohongshu-mcp-windows-amd64.zip"]
    
    LinuxCheck -->|Yes| LinuxArch{"ARM64?"}
    LinuxArch -->|Yes| LinuxARM64["xiaohongshu-mcp-linux-arm64.tar.gz"]
    LinuxArch -->|No| LinuxAMD64["xiaohongshu-mcp-linux-amd64.tar.gz"]
```

**Sources:** [.github/workflows/release.yml:126-131](), [.github/workflows/tag-release.yml:111-125]()

## Runtime Deployment Scenarios

### Direct Binary Execution

Simplest deployment for testing and development:

```bash
# 1. Extract package (macOS/Linux)
tar xzf xiaohongshu-mcp-darwin-arm64.tar.gz

# 2. Run login tool to generate cookies.json
./xiaohongshu-login-darwin-arm64

# 3. Start MCP service
./xiaohongshu-mcp-darwin-arm64
```
[ .github/workflows/release.yml:139-151 ]()

### Production Service Deployment

For production environments, the service should run as a background process. The Docker deployment is the recommended production path.

```mermaid
graph TB
    subgraph "Service Initialization"
        ServiceStart["Service Start Command"]
        DepCheck["Dependency Check<br/>google-chrome-stable"]
        ConfigLoad["Load Configuration<br/>ROD_BROWSER_BIN / COOKIES_PATH"]
    end
    
    subgraph "Runtime Environment"
        HTTPServer["HTTP Server<br/>Port 18060"]
        MCPEndpoint["MCP Endpoint<br/>/mcp"]
        APIEndpoint["API Endpoint<br/>/api/v1"]
    end
    
    subgraph "Persistence Layer"
        CookieStore["Cookie Storage<br/>/app/data/cookies.json"]
        DataDirectory["Data Volume<br/>./data"]
        ImageDirectory["Image Volume<br/>./images"]
    end
    
    subgraph "Browser Automation"
        ChromeInstall["Chrome Package<br/>apt-get install"]
        ProxyConfig["Proxy Support<br/>XHS_PROXY"]
    end
    
    ServiceStart --> DepCheck
    DepCheck --> ConfigLoad
    ConfigLoad --> HTTPServer
    
    HTTPServer --> MCPEndpoint
    HTTPServer --> APIEndpoint
    
    HTTPServer --> CookieStore
    HTTPServer --> DataDirectory
    HTTPServer --> ImageDirectory
    
    DepCheck --> ChromeInstall
    ConfigLoad --> ProxyConfig
```

**Sources:** [Dockerfile:16-85](), [docker/docker-compose.yml:11-18](), [docker/README.md:95-121]()

### Environment Requirements

| Component | Requirement | Configuration |
|-----------|-------------|---------------|
| Chrome Browser | Stable version required | `ROD_BROWSER_BIN` [ Dockerfile:81 ]() |
| Network Access | Internet + Optional Proxy | `XHS_PROXY` [ docker/README.md:97 ]() |
| Storage Space | Persistent volumes | `./data`, `./images` [ docker/docker-compose.yml:12-13 ]() |
| Port | TCP 18060 | `EXPOSE 18060` [ Dockerfile:83 ]() |
| Authentication | Valid cookies.json | `COOKIES_PATH` [ docker/docker-compose.yml:16 ]() |

### Service Configuration Options

The service can be configured through command-line flags and environment variables:

- **Headless mode**: `-headless=false` for visible browser (binary execution only). [ .github/workflows/tag-release.yml:137 ]()
- **Port**: Default `18060`. [ docker/docker-compose.yml:18 ]()
- **Proxy**: Supports HTTP/HTTPS/SOCKS5 via `XHS_PROXY`. [ docker/README.md:113 ]()
- **Data paths**: Custom paths for cookies and local image publishing. [ docker/README.md:7-9 ]()

**Sources:** [docker/README.md:1-138](), [docker/docker-compose.yml:1-18]()

---

