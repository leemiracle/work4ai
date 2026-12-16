<!-- source: DeepWiki mcp.deepwiki.com · repo Vector35/binaryninja-api · page 6 Plugin and Extension System · fetched 2026-11-16 -->

# Plugin and Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [LICENSE.txt](LICENSE.txt)
- [README.md](README.md)
- [binaryninjaapi.cpp](binaryninjaapi.cpp)
- [docs/about/open-source.md](docs/about/open-source.md)
- [docs/dev/documentation.md](docs/dev/documentation.md)
- [docs/dev/plugins.md](docs/dev/plugins.md)
- [docs/guide/types/debuginfo.md](docs/guide/types/debuginfo.md)
- [docs/img/import-debug-info.png](docs/img/import-debug-info.png)
- [pluginmanager.cpp](pluginmanager.cpp)
- [python/examples/mock_extension_server.py](python/examples/mock_extension_server.py)
- [python/pluginmanager.py](python/pluginmanager.py)
- [rust/src/headless.rs](rust/src/headless.rs)
- [rust/src/repository.rs](rust/src/repository.rs)
- [rust/src/repository/manager.rs](rust/src/repository/manager.rs)
- [rust/src/repository/plugin.rs](rust/src/repository/plugin.rs)
- [rust/tests/repository.rs](rust/tests/repository.rs)
- [ui/pane.h](ui/pane.h)
- [ui/splitter.h](ui/splitter.h)

</details>



The Plugin and Extension System provides Binary Ninja's extensibility mechanism, allowing users to add support for new architectures, binary formats, UI components, analysis workflows, and other functionality. The system manages plugin discovery, loading, dependencies, and lifecycle across multiple source locations (bundled, user-installed, and repository-based plugins).

For information about specific plugin types and their implementation patterns, see [Plugin Architecture](#6.1). For details on creating and registering plugin commands, see [Plugin Commands and UI Actions](#6.3). For extending the analysis pipeline, see [Workflow System](#6.4). For Python scripting integration, see [Scripting Integration](#6.5).

## System Overview

The plugin system operates at multiple layers: a core C API manages plugin loading and lifecycle, while language-specific APIs (C++, Python, Rust) provide convenient wrappers. The `RepositoryManager` tracks installed plugins and their states, while individual `Extension` (or `RepoPlugin`) objects represent plugin entries.

### Plugin Discovery Sources

Binary Ninja discovers plugins from three primary locations, loaded in a specific order:

| Source Type | Location | Purpose | Initialization Function |
|------------|----------|---------|------------------------|
| Bundled | Installation directory | Officially shipped plugins (architectures, views, platforms) | `BNInitCorePlugins()` |
| User | `~/.binaryninja/plugins/` | User-developed or manually installed plugins | `BNInitUserPlugins()` |
| Repository | `~/.binaryninja/repositories/` | Community and official plugins from plugin manager | `BNInitRepoPlugins()` |

**Plugin Initialization Flow**

```mermaid
graph TB
    Start["Application Start"]
    CheckEnabled{"BNIsPluginsEnabled()"}
    DisableCheck["Plugins Disabled"]
    
    InitPlugins["BNInitPlugins(allowUserPlugins)"]
    InitCore["BNInitCorePlugins()"]
    LoadBundled["Load Bundled Plugins"]
    
    CheckUserPlugins{"allowUserPlugins?"}
    InitUser["BNInitUserPlugins()"]
    LoadUser["Load User Plugins"]
    
    InitRepo["BNInitRepoPlugins()"]
    LoadRepo["Load Repository Plugins"]
    
    ProcessDeps["Process Plugin Dependencies"]
    RegisterTypes["Register Plugin Types"]
    Complete["Plugin System Ready"]
    
    Start --> CheckEnabled
    CheckEnabled -->|false| DisableCheck
    CheckEnabled -->|true| InitPlugins
    
    InitPlugins --> InitCore
    InitCore --> LoadBundled
    LoadBundled --> CheckUserPlugins
    
    CheckUserPlugins -->|true| InitUser
    CheckUserPlugins -->|false| InitRepo
    InitUser --> LoadUser
    LoadUser --> InitRepo
    
    InitRepo --> LoadRepo
    LoadRepo --> ProcessDeps
    ProcessDeps --> RegisterTypes
    RegisterTypes --> Complete
```

Sources: [binaryninjaapi.cpp:34-67](), [rust/src/headless.rs:177-236]()

## Plugin Types and Categories

The plugin system supports multiple plugin categories, each extending different aspects of Binary Ninja:

```mermaid
graph LR
    PluginTypes["Plugin Types"]
    
    PluginTypes --> ArchPlugin["Architecture Plugin"]
    PluginTypes --> BinaryViewPlugin["BinaryView Plugin"]
    PluginTypes --> CorePlugin["Core Plugin"]
    PluginTypes --> UIPlugin["UI Plugin"]
    PluginTypes --> HelperPlugin["Helper Plugin"]
    
    ArchPlugin --> ArchExample["x86, ARM, MIPS, PPC"]
    BinaryViewPlugin --> BVExample["ELF, PE, Mach-O"]
    CorePlugin --> CoreExample["Analysis Extensions"]
    UIPlugin --> UIExample["Sidebar Widgets, Views"]
    HelperPlugin --> HelperExample["Utilities, Scripts"]
    
    subgraph "Implementation Requirements"
        ArchPlugin -.->|"Implements"| ILLifting["IL Lifting Interface"]
        BinaryViewPlugin -.->|"Implements"| BVInterface["BinaryView Interface"]
        CorePlugin -.->|"Exports"| CoreInit["CorePluginInit()"]
        UIPlugin -.->|"Exports"| UIInit["UIPluginInit()"]
    end
```

Sources: [python/pluginmanager.py:201-213](), [docs/dev/plugins.md:1-177]()

### Plugin Type Characteristics

| Plugin Type | Language Support | Load Time | Can Hot Reload | Primary Use Case |
|------------|-----------------|-----------|----------------|------------------|
| Architecture | C++, Rust | Startup | No | CPU architecture support |
| BinaryView | C++, Python, Rust | Startup | No | Binary format parsing |
| Core | C++, Python, Rust | Startup | Partial (Python) | Analysis extensions |
| UI | C++, Python | Startup | Partial (Python) | UI components |
| Helper | Python | Runtime | Yes | Scripts and utilities |

## Repository System Architecture

The repository system manages plugin discovery, installation, and updates through a multi-tier architecture involving repositories and extension metadata.

**Repository System Components**

```mermaid
graph TB
    subgraph "Repository Management"
        RM["RepositoryManager"]
        DefaultRepo["Default Repository<br/>(Official Plugins)"]
        CustomRepo["Custom Repositories<br/>(Third-Party)"]
    end
    
    subgraph "Repository Structure"
        Repo["Repository"]
        RepoURL["url: String"]
        RepoPath["path: String"]
        PluginsJSON["plugins.json"]
    end
    
    subgraph "Extension Metadata"
        RP["Extension"]
        PluginAttrs["name, version, author<br/>description, dependencies"]
        PluginState["installed, enabled<br/>update_available"]
        PluginMeta["minimum_version_info<br/>install_platforms, apis"]
    end
    
    subgraph "Plugin States"
        NotInstalled["Not Installed"]
        Installed["Installed"]
        Enabled["Enabled"]
        UpdatePending["Update Pending"]
        DisablePending["Disable Pending"]
        DeletePending["Delete Pending"]
    end
    
    RM -->|"manages"| DefaultRepo
    RM -->|"manages"| CustomRepo
    RM -->|"BNRepositoryManagerGetRepositories()"| Repo
    
    Repo -->|"contains"| PluginsJSON
    Repo -->|"BNRepositoryGetPlugins()"| RP
    
    RP -->|"has"| PluginAttrs
    RP -->|"tracks"| PluginState
    RP -->|"validates"| PluginMeta
    
    NotInstalled -->|"BNPluginInstall()"| Installed
    Installed -->|"BNPluginEnable()"| Enabled
    Enabled -->|"BNPluginUpdate()"| UpdatePending
    Enabled -->|"BNPluginDisable()"| DisablePending
    Installed -->|"BNPluginUninstall()"| DeletePending
```

Sources: [python/pluginmanager.py:51-133](), [pluginmanager.cpp:15-191](), [rust/src/repository/manager.rs:14-113]()

### RepositoryManager API

The `RepositoryManager` is the primary interface for plugin management:

**Key Methods (Python API):**
```python
RepositoryManager.check_for_updates() -> bool
RepositoryManager.repositories -> List[Repository]
RepositoryManager.plugins -> Dict[str, List[Extension]]
RepositoryManager.default_repository -> Repository
RepositoryManager.add_repository(url: str, repopath: str) -> bool
```

**Key Methods (C++ API):**
```cpp
BNGetRepositoryManager() -> BNRepositoryManager*
BNRepositoryManagerCheckForUpdates(mgr) -> bool
BNRepositoryManagerGetRepositories(mgr, count) -> BNRepository**
BNRepositoryManagerAddRepository(mgr, url, repoPath) -> bool
```

Sources: [python/pluginmanager.py:333-410](), [pluginmanager.cpp:315-362](), [rust/src/repository/manager.rs:17-84]()

## Plugin Lifecycle and State Management

Plugins transition through multiple states during their lifecycle. The system tracks these states to coordinate operations that require restart (installation, deletion, updates).

### Plugin State Transitions

```mermaid
stateDiagram-v2
    [*] --> NotInstalled: Plugin Discovered
    
    NotInstalled --> Installing: BNPluginInstall()
    Installing --> Installed: Install Complete
    Installing --> NotInstalled: Install Failed
    
    Installed --> Enabling: BNPluginEnable()
    Enabling --> Enabled: Enable Complete
    Enabling --> Installed: Enable Failed
    
    Enabled --> Running: Plugin Loaded
    Running --> Enabled: Plugin Unloaded
    
    Enabled --> DisablePending: BNPluginDisable()
    DisablePending --> Installed: Restart
    
    Installed --> DeletePending: BNPluginUninstall()
    Enabled --> DeletePending: BNPluginUninstall()
    DeletePending --> [*]: Restart
    
    Enabled --> UpdatePending: BNPluginUpdate()
    UpdatePending --> Enabled: Restart
    
    state "Update Available" as UpdateAvail
    Enabled --> UpdateAvail: Repository Check
    UpdateAvail --> Enabled: No Action
```

### Plugin State Properties

The `Extension` (Python) or `BNPlugin` (C) class tracks multiple boolean state properties:

| Property | Description | Query Function |
|----------|-------------|----------------|
| `installed` | Plugin files are on disk | `BNPluginIsInstalled()` |
| `enabled` | Plugin will load on startup | `BNPluginIsEnabled()` |
| `running` | Plugin is currently active | `BNPluginIsRunning()` |
| `being_deleted` | Deletion in progress | `BNPluginIsBeingDeleted()` |
| `being_updated` | Update in progress | `BNPluginIsBeingUpdated()` |
| `update_pending` | Update on next restart | `BNPluginIsUpdatePending()` |
| `disable_pending` | Disable on next restart | `BNPluginIsDisablePending()` |
| `delete_pending` | Delete on next restart | `BNPluginIsDeletePending()` |
| `update_available` | Newer version available | `BNPluginIsUpdateAvailable()` |

Sources: [python/pluginmanager.py:88-133](), [pluginmanager.cpp:35-48](), [rust/src/repository/plugin.rs:205-254]()

## Plugin Installation and Dependencies

The plugin system manages dependencies between plugins to ensure correct load order and availability of required functionality.

### Dependency Management Flow

```mermaid
graph TB
    PluginInstall["Plugin Installation Request<br/>BNPluginInstall()"]
    
    CheckDeps{"Has Dependencies?"}
    InstallDeps["Install Dependencies<br/>BNPluginInstallDependencies()"]
    
    CheckVersions{"Version Compatible?"}
    CheckPlatform{"Platform Compatible?"}
    
    DownloadPlugin["Download Plugin Package"]
    ExtractFiles["Extract to Plugin Directory"]
    UpdateManifest["Update enabled_plugins.json"]
    
    MarkPending["Mark for Enable on Restart"]
    Complete["Installation Complete"]
    
    Fail["Installation Failed"]
    
    PluginInstall --> CheckDeps
    CheckDeps -->|Yes| InstallDeps
    CheckDeps -->|No| CheckVersions
    
    InstallDeps --> CheckVersions
    CheckVersions -->|No| Fail
    CheckVersions -->|Yes| CheckPlatform
    
    CheckPlatform -->|No| Fail
    CheckPlatform -->|Yes| DownloadPlugin
    
    DownloadPlugin --> ExtractFiles
    ExtractFiles --> UpdateManifest
    UpdateManifest --> MarkPending
    MarkPending --> Complete
```

### Declaring Plugin Dependencies

Plugins declare dependencies during initialization:

**Native Plugin Dependencies (C++):**
```cpp
BINARYNINJAPLUGIN void CorePluginDependencies()
{
    // Required dependency - plugin load fails if missing
    BNAddRequiredPluginDependency("arch_x86");
    
    // Optional dependency - plugin loads even if missing
    BNAddOptionalPluginDependency("helper_plugin");
}
```

**Load Order Control:**
```cpp
// Set plugin load order
BNSetCurrentPluginLoadOrder(EarlyPluginLoadOrder);  // Load before most plugins
BNSetCurrentPluginLoadOrder(NormalPluginLoadOrder); // Default load order
BNSetCurrentPluginLoadOrder(LatePluginLoadOrder);   // Load after most plugins
```

Sources: [binaryninjaapi.cpp:293-308](), [docs/dev/plugins.md:186-198]()

## Plugin Metadata and Versioning

Each plugin includes comprehensive metadata that controls installation, compatibility, and discoverability.

### Plugin Metadata Structure

| Field | Type | Purpose | Required |
|-------|------|---------|----------|
| `name` | String | Display name | Yes |
| `version` | String | Semantic version | Yes |
| `author` | String | Plugin author | Yes |
| `description` | String | Short description | Yes |
| `long_description` | String | Detailed description | No |
| `license_text` | String | Full license text | Yes |
| `path` | String | Repository relative path | Yes |
| `subdir` | String | Code subdirectory | No |
| `dependencies` | String | Dependency list | No |
| `api` | List[String] | API languages (python, cpp, rust) | Yes |
| `plugin_types` | List[PluginType] | Plugin categories | Yes |
| `minimum_version_info`| VersionInfo | Minimum BN version | Yes |
| `maximum_version_info`| VersionInfo | Maximum BN version | No |
| `install_platforms` | List[String] | Supported platforms | Yes |

### Version Compatibility

The plugin system validates version compatibility before installation:

```mermaid
graph LR
    Plugin["Plugin"]
    MinVer["minimum_version_info"]
    MaxVer["maximum_version_info"]
    CurrentVer["Current BN Version"]
    
    Plugin -->|"has"| MinVer
    Plugin -->|"has"| MaxVer
    
    Check{"Version Check"}
    Compatible["Compatible"]
    Incompatible["Incompatible"]
    
    MinVer --> Check
    MaxVer --> Check
    CurrentVer --> Check
    
    Check -->|"MinVer ≤ Current ≤ MaxVer"| Compatible
    Check -->|"otherwise"| Incompatible
```

**Version Info Structure:**
```
VersionInfo {
    major: int
    minor: int
    build: int
    channel: string (stable, dev, etc.)
}
```

Sources: [python/pluginmanager.py:172-191](), [rust/src/repository/plugin.rs:114-123]()

## Directory Structure and File Locations

The plugin system uses specific directory structures for plugin storage and management:

### Plugin Directory Hierarchy

```
Binary Ninja Installation/
├── plugins/                          # Bundled plugins (read-only)
│   ├── arch_x86/
│   ├── arch_arm64/
│   ├── view_elf/
│   └── view_pe/

User Directory (~/.binaryninja/ or %APPDATA%/Binary Ninja/)
├── plugins/                          # User plugins (writable)
│   ├── my_plugin/
│   │   ├── __init__.py
│   │   ├── plugin.json
│   │   └── requirements.txt
│   └── another_plugin.py
│
├── repositories/                     # Plugin repositories
│   ├── default/                      # Official repository
│   │   ├── plugins.json
│   │   └── plugins/
│   │       ├── plugin1/
│   │       └── plugin2/
│   └── custom_repo/                  # Custom repositories
│
└── enabled_plugins.json              # Plugin state tracking
```

### Directory Access Functions

**C++ API:**
```cpp
string BNGetBundledPluginDirectory()
void BNSetBundledPluginDirectory(const char* path)
string BNGetUserPluginDirectory()
string BNGetUserDirectory()
string BNGetRepositoriesDirectory()

string BNGetPathRelativeToBundledPluginDirectory(const char* rel)
string BNGetPathRelativeToUserPluginDirectory(const char* rel)
string BNGetPathRelativeToUserDirectory(const char* rel)
```

Sources: [binaryninjaapi.cpp:52-176]()

## Plugin Manager Integration

The plugin manager provides a UI and API for browsing, installing, and managing plugins from repositories.

### Repository Operations

**Adding a Custom Repository:**

```python
from binaryninja.pluginmanager import RepositoryManager

mgr = RepositoryManager()

# Add a custom repository
mgr.add_repository(
    url="https://example.com/plugins.json",
    repopath="custom_repo"
)

# Check for updates across all repositories
mgr.check_for_updates()

# Access plugins
for repo in mgr.repositories:
    print(f"Repository: {repo.url}")
    for plugin in repo.plugins:
        print(f"  - {plugin.name}")
```

Sources: [python/pluginmanager.py:333-410](), [docs/dev/plugins.md:28-33]()

## Native vs Script Plugin Differences

Plugins can be written in different languages, each with distinct characteristics:

### Implementation Comparison

| Aspect | Python Plugins | Native (C++/Rust) Plugins |
|--------|---------------|---------------------------|
| Build Required | No | Yes (CMake/Cargo) |
| Hot Reload | Yes | No (requires restart) |
| Performance | Moderate | High |
| API Access | Full Python API | Full C++/Rust API |
| UI Integration | Via `binaryninjaui` | Via Qt directly |
| Distribution | Source or `.pyc` | Compiled binaries per platform |

Sources: [docs/dev/plugins.md:91-133]()

## Initialization Options and Headless Operation

For headless scripts and automation, the plugin system provides flexible initialization:

### Headless Initialization (Rust)

```rust
use binaryninja::headless::{init_with_opts, InitializationOptions};

let options = InitializationOptions::new()
    .with_license("[license json]")
    .with_user_plugins(false)
    .with_repo_plugins(false);
    
init_with_opts(options)?;
```

Sources: [rust/src/headless.rs:86-175]()

### Plugin Control Functions

```cpp
// Disable all plugin loading
void BNDisablePlugins()

// Check if plugins enabled
bool BNIsPluginsEnabled()

// Initialize with control over user plugins
bool BNInitPlugins(bool allowUserPlugins)
```

Sources: [binaryninjaapi.cpp:34-49]()

## Error Handling and Validation

The plugin system performs validation at multiple stages:

1. **Platform Compatibility**: Verify plugin lists current platform in `install_platforms`.
2. **API Compatibility**: Check plugin's `api` field matches available APIs.
3. **Version Compatibility**: Validate `minimum_version_info` ≤ current ≤ `maximum_version_info`.
4. **ABI Version**: Native plugins must match `BN_DECLARE_CORE_ABI_VERSION`.

Sources: [python/pluginmanager.py:135-147](), [pluginmanager.cpp:209-212](), [rust/src/repository/plugin.rs:85-90]()

---

