<!-- source: DeepWiki mcp.deepwiki.com · repo CoplayDev/unity-mcp · page 9 Deployment and Operations · fetched 2026-11-19 -->

# Deployment and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/beta-release.yml](.github/workflows/beta-release.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Server/uv.lock](Server/uv.lock)
- [tools/UPDATE_DOCS_PROMPT.md](tools/UPDATE_DOCS_PROMPT.md)
- [tools/tests/test_update_versions.py](tools/tests/test_update_versions.py)
- [tools/update_versions.py](tools/update_versions.py)
- [unity-mcp-skill/references/resources-reference.md](unity-mcp-skill/references/resources-reference.md)

</details>



This page documents the deployment strategies, distribution channels, and operational procedures for MCP for Unity. It covers release automation, version management, artifact publishing, and server lifecycle management. For development environment setup and local deployment tools, see [Development Environment Setup](#8.1) and [Local Package Deployment](#8.2). For CI/CD testing workflows, see [Testing Framework](#8.4) and [AI-Driven Testing](#8.5).

---

## Distribution Channels

MCP for Unity distributes artifacts through several primary channels, each targeting different user personas and integration scenarios.

### Channel Overview

| Channel | Artifact | Target Audience | Installation / Usage |
|---------|----------|-----------------|----------------------|
| **PyPI** | `mcpforunityserver` | Python developers, CLI users | `uvx mcpforunityserver` |
| **Docker Hub** | `msanatan/mcp-for-unity-server` | DevOps, containerized deployments | `docker run msanatan/mcp-for-unity-server` |
| **Unity Package Manager** | Git package | Unity developers | Add git URL in Package Manager |
| **MCPB Bundle** | `.mcpb` file | AI client auto-discovery | Import in Claude Desktop/Cursor/etc. |

### Distribution Architecture

```mermaid
graph TB
    subgraph "Source Repository"
        MainBranch["main branch"]
        PackageJson["MCPForUnity/package.json"]
        PyprojectToml["Server/pyproject.toml"]
        ManifestJson["manifest.json"]
    end
    
    subgraph "Release Workflow"
        ReleaseYml[".github/workflows/release.yml"]
        UpdateVersions["tools/update_versions.py"]
        GenerateMcpb["tools/generate_mcpb.py"]
    end
    
    subgraph "PyPI Distribution"
        UvBuild["uv build<br/>Server/dist/"]
        PypiPublish["pypa/gh-action-pypi-publish"]
        PypiRegistry["pypi.org/p/mcpforunityserver"]
    end
    
    subgraph "Docker Distribution"
        DockerBuild["docker build<br/>Server/Dockerfile"]
        DockerHub["msanatan/mcp-for-unity-server"]
    end
    
    subgraph "Unity Package Distribution"
        GitTag["Git tag: vX.Y.Z"]
        UPM["Unity Package Manager"]
    end
    
    MainBranch --> ReleaseYml
    ReleaseYml --> UpdateVersions
    UpdateVersions --> PackageJson
    UpdateVersions --> PyprojectToml
    UpdateVersions --> ManifestJson
    
    ReleaseYml --> UvBuild
    UvBuild --> PypiPublish
    PypiPublish --> PypiRegistry
    
    ReleaseYml --> DockerBuild
    DockerBuild --> DockerHub
    
    ReleaseYml --> GitTag
    GitTag --> UPM
    
    ReleaseYml --> GenerateMcpb
    GenerateMcpb --> GithubRelease["GitHub Release Assets (.mcpb)"]
```

**Sources:** [.github/workflows/release.yml:261-362](), [tools/update_versions.py:1-11](), [tools/generate_mcpb.py]()

For details, see [Distribution Channels](#9.1).

---

## Version Management

MCP for Unity maintains version consistency across the Unity package, the Python server, and various manifests through automated synchronization.

### Version File Synchronization

The `tools/update_versions.py` script acts as the single source of truth for version propagation across the codebase [tools/update_versions.py:1-10]().

```mermaid
graph LR
    subgraph "Version Sources"
        PackageJson["MCPForUnity/package.json"]
        PyprojectToml["Server/pyproject.toml"]
        ManifestJson["manifest.json"]
        UvLock["Server/uv.lock"]
    end
    
    subgraph "Documentation References"
        ServerReadme["Server/README.md"]
        RootReadme["README.md"]
        ZhReadme["docs/i18n/README-zh.md"]
    end
    
    UpdateScript["tools/update_versions.py"]
    
    UpdateScript -.-> PackageJson
    UpdateScript -.-> PyprojectToml
    UpdateScript -.-> ManifestJson
    UpdateScript -.-> UvLock
    UpdateScript -.-> ServerReadme
    UpdateScript -.-> RootReadme
    UpdateScript -.-> ZhReadme
```

**Sources:** [tools/update_versions.py:1-42](), [MCPForUnity/package.json:1-5](), [Server/pyproject.toml:1-10](), [Server/uv.lock:1-15]()

### Versioning Functions
The script implements specific logic for different file formats:
- `update_package_json`: Updates the `version` field in the Unity `package.json` [tools/update_versions.py:61-84]().
- `update_pyproject_toml`: Uses regex to update the `version = "..."` line in the Python project config [tools/update_versions.py:113-143]().
- `update_manifest_json`: Updates the MCP bundle manifest [tools/update_versions.py:87-110]().
- `update_uv_lock`: Updates the `mcpforunityserver` entry in `Server/uv.lock` to ensure `uv sync --locked` passes [tools/update_versions.py:165-190]().

**Sources:** [tools/update_versions.py:61-84](), [tools/update_versions.py:113-143](), [tools/update_versions.py:87-110](), [tools/update_versions.py:165-190]()

---

## Release Workflow Automation

The project utilizes GitHub Actions for stable and pre-release (beta) distribution.

### Release Pipelines

| Workflow | Branch | Purpose |
|----------|--------|---------|
| `release.yml` | `main` | Production release, PyPI stable, Docker `latest`, GitHub Release [ .github/workflows/release.yml:1-20 ]() |
| `beta-release.yml` | `beta` | Pre-release, PyPI `--pre`, version bump automation [ .github/workflows/beta-release.yml:1-14 ]() |

### Release Gates
Both workflows require successful completion of:
- `unity_tests`: EditMode/PlayMode tests [ .github/workflows/release.yml:22-27 ]()
- `python_tests`: Pytest suite for the server [ .github/workflows/release.yml:29-34 ]()

### Beta Automation
The `beta-release.yml` workflow automatically increments the beta suffix (e.g., `9.4.0-beta.1` to `9.4.0-beta.2`) and creates a PR back to the `beta` branch when changes are pushed [ .github/workflows/beta-release.yml:55-75 ](). This ensures that the Unity package version is always a pre-release version on the `beta` branch.

**Sources:** [.github/workflows/release.yml:1-20](), [.github/workflows/beta-release.yml:1-14](), [.github/workflows/release.yml:22-27](), [.github/workflows/release.yml:29-34](), [.github/workflows/beta-release.yml:55-75]()

For details, see [CI/CD Workflows](#9.3).

---

## Server Management

In production and local development, the `ServerManagementService` handles the lifecycle of the Python server process from within Unity.

### Process Lifecycle and Safety
The service ensures that only one server instance manages a specific project port to avoid conflicts. It uses `IPidFileManager` to track PIDs and `IProcessDetector` to verify process identity before termination [MCPForUnity/Editor/Services/ServerManagementService.cs:17-50]().

```mermaid
graph TD
    subgraph "Unity Code Entity Space"
        SMS["ServerManagementService"]
        PFM["PidFileManager"]
        PD["ProcessDetector"]
        TL["TerminalLauncher"]
    end

    SMS -- "Check Running" --> PD
    SMS -- "Read/Write PID" --> PFM
    SMS -- "Launch Headless" --> TL
    
    TL -- "Redirect to" --> LogFile["GetLocalHttpServerLaunchLogPath()"]
    SMS -- "Clear Cache" --> UV["uv cache clean"]
```

**Sources:** [MCPForUnity/Editor/Services/ServerManagementService.cs:17-50](), [MCPForUnity/Editor/Services/ServerManagementService.cs:142-161]()

### Key Operations
- **Auto-Start**: `HttpAutoStartHandler` uses `InitializeOnLoad` to restore sessions on editor load if the user enabled the setting [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:17-43]().
- **Cache Management**: `ClearUvxCache()` allows clearing the `uv` cache if the server package becomes corrupted or stale [MCPForUnity/Editor/Services/ServerManagementService.cs:142-161]().
- **PID Management**: Uses `EditorPrefKeys` to persist server state like `LastLocalHttpServerPid` and `LastLocalHttpServerPort` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:11-12]().
- **Instance Tokens**: Employs `LastLocalHttpServerInstanceToken` to reduce PID reuse risk during process detection [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:16]().

**Sources:** [MCPForUnity/Editor/Services/HttpAutoStartHandler.cs:17-43](), [MCPForUnity/Editor/Services/ServerManagementService.cs:142-161](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:11-12](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:16]()

For details, see [Server Management](#9.4).

---

## Remote Server Operations

For multi-tenant or remote deployments, MCP for Unity supports an API Key authentication system and instance routing.

### Authentication and Security
- **API Key Storage**: Stored in `EditorPrefs` using the key defined in `EditorPrefKeys.ApiKey` [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:67]() and managed via the connection UI [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:161-167]().
- **Transport Modes**: The connection section supports `HTTPLocal`, `HTTPRemote`, and `Stdio` [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:23-28]().
- **Security Policy**: Includes toggles for `AllowLanHttpBind` and `AllowInsecureRemoteHttp` to control network exposure [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-34]().

**Sources:** [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:67](), [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:161-167](), [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:23-28](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:33-34]()

For details, see [Remote Server Authentication](#9.5).

---

## Advanced Operations UI

The `McpConnectionSection` provides the primary interface for managing the connection, including a "Start HTTP Server" button and manual command generation for troubleshooting [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:87-107]().

### Operations Control Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserAction["User clicks Start Server"]
        ConfigAction["User changes Transport"]
    end

    subgraph "Code Entity Space"
        UI["McpConnectionSection"]
        SMS_Int["IServerManagementService"]
        ECC["EditorConfigurationCache"]
        EPK["EditorPrefKeys"]
    end

    UserAction --> UI
    UI -- "Calls" --> SMS_Int
    ConfigAction --> UI
    UI -- "Updates" --> ECC
    ECC -- "Persists to" --> EPK
```

**Sources:** [MCPForUnity/Editor/Windows/Components/Connection/McpConnectionSection.cs:20-50](), [MCPForUnity/Editor/Services/IServerManagementService.cs:63-68](), [MCPForUnity/Editor/Constants/EditorPrefKeys.cs:9-10]()

---

