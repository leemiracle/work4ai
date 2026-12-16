<!-- source: DeepWiki mcp.deepwiki.com · repo uyoufu/UZonMail · page 7 Build and Deployment · fetched 2026-11-17 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/.vuepress/public/assets/docker/app.config.json](docs/docs/.vuepress/public/assets/docker/app.config.json)
- [docs/docs/.vuepress/public/assets/docker/appsettings.Production.json](docs/docs/.vuepress/public/assets/docker/appsettings.Production.json)
- [docs/docs/guide/installation/docker.md](docs/docs/guide/installation/docker.md)
- [docs/docs/guide/setup/README.md](docs/docs/guide/setup/README.md)
- [scripts/build-all.ps1](scripts/build-all.ps1)
- [scripts/build-core.ps1](scripts/build-core.ps1)
- [scripts/docker-compose.yml](scripts/docker-compose.yml)

</details>



This document describes the build process and deployment methods for the UZonMail system. It covers the PowerShell build scripts, Docker containerization, and production deployment configurations.

For information about system configuration after deployment, see [System Configuration](#6). For details about the backend service architecture, see [Backend Services](#3).

## Build Process Overview

The UZonMail build system uses PowerShell scripts to compile multiple platform targets and create deployable packages. The primary build script handles frontend compilation, backend service compilation, plugin building, and optional desktop application packaging.

### Build Architecture

```mermaid
graph TD
    BuildCore["build-core.ps1<br/>Main Build Script"]
    BuildAll["build-all.ps1<br/>Multi-Platform Builder"]
    
    subgraph "Environment Check"
        CheckYarn["yarn command check"]
        CheckNode["node command check"] 
        CheckDotnet["dotnet command check"]
        Check7z["7z.exe command check"]
    end
    
    subgraph "Frontend Build"
        UISource["ui-src/<br/>Vue.js Application"]
        YarnInstall["yarn install"]
        YarnBuild["yarn build"]
        DistSPA["dist/spa/<br/>Built Frontend"]
    end
    
    subgraph "Backend Build"
        ServiceSrc["backend-src/UZonMailService"]
        DotnetPublish["dotnet publish"]
        ServiceDest["build/service-{platform}"]
        
        CorePlugin["UZonMailCorePlugin"]
        ProPlugin["UZonMailProPlugin"]
        PluginsDest["Plugins/ directory"]
    end
    
    subgraph "Desktop Build"
        DesktopSrc["backend-src/UzonMailDesktop"]
        DesktopDest["build/desktop/"]
        ServiceIntegration["Embedded Service"]
    end
    
    subgraph "Packaging"
        SevenZip["7z archive creation"]
        ZipOutput["uzonmail-{type}-{platform}-{version}.zip"]
        DockerImage["gmxgalens/uzon-mail:latest"]
    end
    
    BuildCore --> CheckYarn
    BuildCore --> CheckNode
    BuildCore --> CheckDotnet
    BuildCore --> Check7z
    
    BuildCore --> UISource
    UISource --> YarnInstall
    YarnInstall --> YarnBuild
    YarnBuild --> DistSPA
    
    BuildCore --> ServiceSrc
    ServiceSrc --> DotnetPublish
    DotnetPublish --> ServiceDest
    
    BuildCore --> CorePlugin
    BuildCore --> ProPlugin
    CorePlugin --> PluginsDest
    ProPlugin --> PluginsDest
    
    BuildCore --> DesktopSrc
    DesktopSrc --> DesktopDest
    ServiceDest --> ServiceIntegration
    ServiceIntegration --> DesktopDest
    
    ServiceDest --> SevenZip
    DesktopDest --> SevenZip
    SevenZip --> ZipOutput
    
    ServiceDest --> DockerImage
```

**Sources:** [scripts/build-core.ps1:1-394]()

### Build Script Parameters

The main build script accepts several parameters to control the build process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `platform` | string | "win" | Target platform (win/linux) |
| `desktop` | bool | false | Include desktop application |
| `rebuildFrontend` | bool | true | Rebuild frontend assets |
| `docker` | bool | false | Build Docker images |

**Sources:** [scripts/build-core.ps1:4-9]()

## Build Environment Requirements

### Required Tools

The build process requires the following tools to be available in the system PATH:

```mermaid
graph LR
    subgraph "Development Tools"
        Yarn["yarn<br/>Package Manager"]
        Node["node<br/>JavaScript Runtime"]
        Dotnet["dotnet<br/>.NET CLI"]
        SevenZip["7z.exe<br/>Archive Tool"]
        Git["git<br/>Version Control"]
    end
    
    subgraph "Build Process"
        EnvCheck["Environment Check<br/>Lines 27-60"]
        FrontendBuild["Frontend Build<br/>Lines 98-119"]
        BackendBuild["Backend Build<br/>Lines 122-149"]
        Packaging["Archive Creation<br/>Lines 337-355"]
    end
    
    Yarn --> FrontendBuild
    Node --> FrontendBuild
    Dotnet --> BackendBuild
    SevenZip --> Packaging
    Git --> EnvCheck
```

**Sources:** [scripts/build-core.ps1:27-60]()

### Environment Validation

The build script performs comprehensive environment validation before proceeding:

- **Yarn Check:** Verifies `yarn` command availability for frontend package management
- **Node.js Check:** Ensures Node.js runtime is installed for frontend compilation
- **.NET CLI Check:** Validates `dotnet` command for backend compilation
- **7-Zip Check:** Confirms 7z.exe availability for archive creation
- **Git Repository Check:** Validates script execution within the UZonMail repository

**Sources:** [scripts/build-core.ps1:27-87]()

## Frontend Build Process

The frontend build process handles Vue.js application compilation and asset preparation:

### Frontend Build Steps

```mermaid
graph TD
    RebuildCheck["rebuildFrontend parameter check"]
    NodeModules["Check node_modules existence"]
    YarnInstall["yarn install<br/>Dependency installation"]
    YarnBuild["yarn build<br/>Production build"]
    DistOutput["dist/spa/ output"]
    WwwrootCopy["Copy to wwwroot/<br/>Lines 276-281"]
    
    RebuildCheck -->|true| NodeModules
    NodeModules -->|missing| YarnInstall
    NodeModules -->|exists| YarnBuild
    YarnInstall --> YarnBuild
    YarnBuild --> DistOutput
    DistOutput --> WwwrootCopy
```

**Sources:** [scripts/build-core.ps1:98-119](), [scripts/build-core.ps1:276-281]()

The frontend build process:
1. Checks if `rebuildFrontend` parameter is enabled
2. Navigates to `ui-src` directory
3. Installs dependencies if `node_modules` doesn't exist
4. Executes `yarn build` to create production assets
5. Copies built assets to the service `wwwroot` directory

## Backend Build Process

The backend compilation involves multiple components built in sequence:

### Backend Build Architecture

```mermaid
graph TD
    subgraph "Main Service"
        ServiceSrc["UZonMailService<br/>backend-src/UZonMailService"]
        ServiceBuild["dotnet publish<br/>Lines 127-136"]
        ServiceDest["build/service-{platform}"]
        
        DirectorySetup["Directory Creation<br/>public, wwwroot, Plugins, Assembly"]
        QuartzCopy["Quartz DB Copy<br/>Lines 147-148"]
    end
    
    subgraph "Core Plugin"
        CorePluginSrc["UZonMailCorePlugin<br/>backend-src/Plugins/UZonMailCorePlugin"]
        CorePluginBuild["dotnet publish<br/>Lines 215-216"]
        CorePluginDest["Plugins/UZonMailCorePlugin/"]
        
        CoreAssembly["Assembly Management<br/>Copy-Assembly function"]
        CoreAssets["Assets Copy<br/>data directory"]
    end
    
    subgraph "Pro Plugin"
        ProPluginSrc["UZonMailProPlugin<br/>../UZonMailProPlugins/UZonMailProPlugin"]
        ProPluginBuild["dotnet publish<br/>Lines 254-255"]
        ProPluginDest["Plugins/UZonMailProPlugin/"]
        
        ProAssembly["Assembly Management"]
        ProAssets["Assets Copy<br/>Scripts directory"]
    end
    
    ServiceSrc --> ServiceBuild
    ServiceBuild --> ServiceDest
    ServiceDest --> DirectorySetup
    DirectorySetup --> QuartzCopy
    
    CorePluginSrc --> CorePluginBuild
    CorePluginBuild --> CorePluginDest
    CorePluginDest --> CoreAssembly
    CoreAssembly --> CoreAssets
    
    ProPluginSrc --> ProPluginBuild
    ProPluginBuild --> ProPluginDest
    ProPluginDest --> ProAssembly
    ProAssembly --> ProAssets
```

**Sources:** [scripts/build-core.ps1:122-273]()

### Assembly Management

The build process includes sophisticated assembly management through the `Copy-Assembly` function:

```mermaid
graph LR
    MainDlls["Main Service DLLs<br/>build/service-{platform}/*.dll"]
    PluginDlls["Plugin DLLs<br/>Plugin output/*.dll"]
    Compare["Compare-Object<br/>Lines 183-184"]
    FilterDups["Filter Duplicates<br/>Exclude Plugin.* files"]
    AssemblyDir["Assembly/ directory<br/>Lines 185-191"]
    
    MainDlls --> Compare
    PluginDlls --> Compare
    Compare --> FilterDups
    FilterDups --> AssemblyDir
```

**Sources:** [scripts/build-core.ps1:171-192]()

The assembly management process:
1. Compares DLL files between main service and plugin outputs
2. Identifies unique dependencies not present in main service
3. Excludes plugin-specific DLLs (files matching "Plugin.*" pattern)
4. Copies unique assemblies to the `Assembly/` directory

## Desktop Application Build

The desktop build process creates a WPF application that embeds the web service:

### Desktop Build Process

```mermaid
graph TD
    DesktopCheck["desktop parameter check"]
    DesktopSrc["UzonMailDesktop<br/>backend-src/UzonMailDesktop"]
    DesktopPublish["dotnet publish<br/>Lines 308-309"]
    DesktopDest["build/desktop/"]
    
    ServiceIntegration["Service Integration<br/>Lines 316-318"]
    ServiceCopy["Copy service files<br/>to desktop/service/"]
    
    VersionRead["Read Desktop Version<br/>Lines 323-324"]
    ZipCreate["Create Desktop Package<br/>Lines 326-327"]
    
    DesktopCheck -->|true| DesktopSrc
    DesktopSrc --> DesktopPublish
    DesktopPublish --> DesktopDest
    DesktopDest --> ServiceIntegration
    ServiceIntegration --> ServiceCopy
    ServiceCopy --> VersionRead
    VersionRead --> ZipCreate
```

**Sources:** [scripts/build-core.ps1:293-329]()

The desktop build:
1. Compiles the WPF desktop application (`UzonMailDesktop`)
2. Creates a `service` subdirectory within the desktop output
3. Copies the entire compiled service into the desktop package
4. Reads the desktop executable version for package naming
5. Creates a self-contained desktop package with embedded service

## Docker Build and Deployment

### Docker Image Creation

The build script can optionally create Docker images for the service:

```mermaid
graph TD
    DockerCheck["docker parameter check"]
    LinuxPlatform["Platform: linux check"]
    
    ImageVersion["Extract Service Version<br/>Lines 367-368"]
    DockerBuild["docker build<br/>Lines 370-371"]
    
    subgraph "Docker Images"
        VersionedImage["gmxgalens/uzon-mail:{version}"]
        LatestImage["gmxgalens/uzon-mail:latest"]
    end
    
    DockerLogin["docker login<br/>Line 376"]
    DockerPush["docker push<br/>Lines 379-381"]
    
    DockerCheck -->|true| LinuxPlatform
    LinuxPlatform -->|linux| ImageVersion
    ImageVersion --> DockerBuild
    DockerBuild --> VersionedImage
    DockerBuild --> LatestImage
    
    VersionedImage --> DockerLogin
    LatestImage --> DockerLogin
    DockerLogin --> DockerPush
```

**Sources:** [scripts/build-core.ps1:358-387]()

### Docker Compose Configuration

The Docker deployment uses a multi-service architecture defined in `docker-compose.yml`:

```mermaid
graph TD
    subgraph "Docker Services"
        MySQL["uzon-mysql<br/>mysql:8.4.0"]
        Redis["uzon-redis<br/>redis:latest"]
        UzonMail["uzon-mail<br/>gmxgalens/uzon-mail:latest"]
    end
    
    subgraph "Networks"
        MySQLNet["uzon_mysql_network"]
        RedisNet["uzon_redis_network"]
        MainNet["uzonmail_network"]
    end
    
    subgraph "Volume Mounts"
        MySQLData["./data/mysql/data:/var/lib/mysql"]
        RedisData["./data/redis/data:/data"]
        AppSettings["./data/appsettings.Production.json:/app/appsettings.Production.json"]
        AppData["./data/data:/app/data"]
        AppConfig["./data/app.config.json:/app/wwwroot/app.config.json"]
    end
    
    MySQL --> MySQLNet
    Redis --> RedisNet
    UzonMail --> MainNet
    UzonMail --> MySQLNet
    UzonMail --> RedisNet
    
    MySQL --> MySQLData
    Redis --> RedisData
    UzonMail --> AppSettings
    UzonMail --> AppData
    UzonMail --> AppConfig
```

**Sources:** [scripts/docker-compose.yml:1-66]()

### Docker Service Configuration

| Service | Image | Port | Key Configuration |
|---------|-------|------|-------------------|
| `uzon-mysql` | mysql:8.4.0 | 3306 | UTF-8 charset, persistent data |
| `uzon-redis` | redis:latest | 6379 | Persistent data storage |
| `uzon-mail` | gmxgalens/uzon-mail:latest | 22345 | Main application service |

**Sources:** [scripts/docker-compose.yml:8-61]()

## Production Configuration

### Backend Configuration Files

Production deployment requires configuration through `appsettings.Production.json`:

```mermaid
graph TD
    subgraph "Security Configuration"
        TokenParams["TokenParams<br/>JWT Secret, Issuer, Audience"]
        UserConfig["User Configuration<br/>Admin credentials"]
    end
    
    subgraph "Database Configuration"
        SQLite["SQLite Configuration<br/>Enable: false"]
        MySQL["MySQL Configuration<br/>Enable: true, Host: uzon-mysql"]
        Redis["Redis Configuration<br/>Enable: true, Host: uzon-redis"]
    end
    
    subgraph "Runtime Configuration"
        Logging["Logging Configuration"]
        CORS["CORS Settings"]
        FileStorage["File Storage Settings"]
        Quartz["Quartz Job Store"]
    end
    
    TokenParams --> UserConfig
    MySQL --> Redis
    SQLite --> MySQL
```

**Sources:** [docs/docs/.vuepress/public/assets/docker/appsettings.Production.json:1-51]()

### Frontend Configuration

Frontend configuration is managed through `app.config.json`:

```json
{
  "baseUrl": "http://localhost:22345",
  "api": "/api/v1", 
  "signalRHub": "/hubs/uzonMailHub",
  "logger": {
    "level": "info"
  }
}
```

**Sources:** [docs/docs/.vuepress/public/assets/docker/app.config.json:1-8]()

### Critical Security Settings

Production deployments must modify these security-critical settings:

| Setting | Location | Purpose | Default Value |
|---------|----------|---------|---------------|
| `TokenParams.Secret` | appsettings.Production.json | JWT token signing | Must be changed |
| `User.AdminUser.Password` | appsettings.Production.json | Admin login | "admin1234" |
| `baseUrl` | app.config.json | Frontend API endpoint | "http://localhost:22345" |

**Sources:** [docs/docs/guide/setup/README.md:183-243]()

## Build Output and Packaging

### Package Structure

The build process creates versioned packages with the following structure:

```mermaid
graph TD
    subgraph "Service Package"
        ServiceExe["UZonMailService.exe/.dll"]
        ServiceWwwroot["wwwroot/<br/>Frontend assets"]
        ServicePlugins["Plugins/<br/>UZonMailCorePlugin, UZonMailProPlugin"]
        ServiceAssembly["Assembly/<br/>Shared dependencies"]
        ServiceData["data/<br/>Database files"]
        ServicePublic["public/<br/>Static files"]
    end
    
    subgraph "Desktop Package"
        DesktopExe["UzonMailDesktop.exe"]
        DesktopService["service/<br/>Embedded service files"]
    end
    
    subgraph "Docker Files"
        DockerFile["Dockerfile"]
        DockerCompose["docker-compose.yml"]
        DeployScript["docker-deploy.sh"]
    end
    
    subgraph "Linux Files"
        InstallScript["install.sh"]
        SystemService["uzon-mail.service"]
    end
```

**Sources:** [scripts/build-core.ps1:137-155](), [scripts/build-core.ps1:342-355]()

### Package Naming Convention

Packages are named using the following pattern:
- Service: `uzonmail-service-{platform}-{version}.zip`
- Desktop: `uzonmail-desktop-{platform}-{version}.zip`
- Platform values: `win-x64`, `linux-x64`

**Sources:** [scripts/build-core.ps1:288-290](), [scripts/build-core.ps1:324-327]()

### Multi-Platform Build

The `build-all.ps1` script orchestrates building all platform targets:

```mermaid
graph LR
    BuildAll["build-all.ps1"]
    WinDesktop["Windows Desktop<br/>build-core.ps1 -platform win -desktop true"]
    WinServer["Windows Server<br/>build-core.ps1 -platform win"]
    LinuxServer["Linux Server<br/>build-core.ps1 -platform linux -docker true"]
    Upload["Network Upload<br/>od minio soft"]
    
    BuildAll --> WinDesktop
    WinDesktop --> WinServer
    WinServer --> LinuxServer
    LinuxServer --> Upload
```

**Sources:** [scripts/build-all.ps1:1-41]()

This comprehensive build and deployment system provides flexible options for development, testing, and production deployment across Windows and Linux platforms, with both desktop and server deployment modes supported.

---

