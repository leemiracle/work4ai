<!-- source: DeepWiki mcp.deepwiki.com · repo Marlamin/wow.tools.local · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SettingsManager.cs](SettingsManager.cs)
- [config.json](config.json)

</details>



This guide covers the essential steps to install, configure, and run wow.tools.local for the first time. It focuses on getting a basic working installation that can browse WoW game files and databases.

For detailed information about specific subsystems, see [Core Architecture](#3), [API Reference](#4), or [Configuration](#2.2) for advanced configuration options.

## System Requirements and Prerequisites

wow.tools.local requires significant system resources due to the large amount of WoW game data it processes:

| Requirement | Specification |
|-------------|---------------|
| RAM | Minimum 6-8GB free (more for global DB2 search features) |
| Storage | Several GB for cached data and extracted files |
| WoW Installation | Local WoW installation (optional but recommended) |
| Network | Internet connection for initial setup and external dependencies |

The application can run in two modes:
- **Local Mode**: Uses local WoW installation files for fast access
- **Online Mode**: Streams files from internet (slower but doesn't require local WoW)

Sources: [README.md:5-5]()

## Installation Process

The installation process involves downloading the release, setting up configuration, and optionally obtaining the pre-built database.

```mermaid
flowchart TD
    Download["Download Release<br/>wow.tools.local.exe"] 
    Extract["Extract to Directory"]
    ConfigSetup["Create/Edit config.json"]
    OptionalDB["Download WTL.db<br/>(Optional)"]
    FirstRun["First Run<br/>wow.tools.local.exe"]
    
    Download --> Extract
    Extract --> ConfigSetup
    ConfigSetup --> OptionalDB
    OptionalDB --> FirstRun
    
    style Download fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style FirstRun fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

**Step 1: Download Release**
Download the latest version from the GitHub releases page. The release includes all required dependencies.

**Step 2: Extract and Setup**
Extract the downloaded archive to your preferred directory. Ensure `wow.tools.local.exe` and `config.json` are in the same folder.

**Step 3: Optional Database Download**
For full File History and File Links features, download `WTL.db` from the latest GitHub release to the same directory as the executable.

Sources: [README.md:7-10](), [README.md:33-34]()

## Essential Configuration

Configuration is handled through `config.json` and the `SettingsManager` class. The minimum required configuration involves setting the WoW installation path and product.

```mermaid
flowchart LR
    ConfigFile["config.json"]
    SettingsManager["SettingsManager.cs"]
    CommandLine["Command Line Args"]
    
    ConfigFile --> SettingsManager
    CommandLine --> SettingsManager
    
    SettingsManager --> CASCService["CASC Service"]
    SettingsManager --> WebHost["ASP.NET Core Host"]
    
    style SettingsManager fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

### Core Configuration Settings

Edit `config.json` with these essential settings:

| Setting | Description | Example Value |
|---------|-------------|---------------|
| `wowFolder` | Path to WoW installation root | `"C:\\World of Warcraft"` |
| `wowProduct` | WoW product to load | `"wow"`, `"wow_classic"`, `"wowt"` |
| `region` | Your region | `"us"`, `"eu"`, `"tw"`, `"cn"` |
| `locale` | Game locale | `"enUS"`, `"deDE"`, `"zhCN"` |

**Critical Configuration Rules:**
- Use `\\` or `/` for path separators, never `\`
- Point `wowFolder` to the main "World of Warcraft" directory, not subdirectories like `_retail_`
- Leave `wowFolder` empty for online-only mode (slower)

Sources: [README.md:12-18](), [config.json:1-18](), [SettingsManager.cs:67-126]()

### Command Line Override

The `SettingsManager` supports command line arguments to override `config.json` settings:

```bash
wow.tools.local.exe -wowFolder "D:\Games\World of Warcraft" -product wow_classic
```

Available command line flags include:
- `-wowFolder` - Override WoW installation path  
- `-product` - Override WoW product
- `-region` - Override region setting
- `-locale` - Override locale setting

Sources: [SettingsManager.cs:20-40](), [README.md:20-29]()

## Startup and Initialization Flow

The application follows a specific initialization sequence that loads external dependencies, configures services, and starts the web server.

```mermaid
flowchart TD
    ProgramStart["Program.cs<br/>Application Entry"]
    LoadSettings["SettingsManager.LoadSettings()<br/>config.json + CLI args"]
    ValidateWoW["ValidateWowFolder()<br/>Check .build.info"]
    
    InitChoice{"wowFolder<br/>configured?"}
    CASCLibInit["CASCLib Initialization<br/>Local Files"]
    TACTSharpInit["TACTSharp Initialization<br/>Online Mode"]
    
    ExternalDeps["Download External Dependencies<br/>WoWDBDefs, Listfile, TACTKeys"]
    CASCService["CASC Service Ready"]
    WebServer["ASP.NET Core Host<br/>Port 5000"]
    Ready["Ready: http://localhost:5000"]
    
    ProgramStart --> LoadSettings
    LoadSettings --> ValidateWoW
    ValidateWoW --> InitChoice
    InitChoice -->|Local Mode| CASCLibInit
    InitChoice -->|Online Mode| TACTSharpInit
    CASCLibInit --> ExternalDeps
    TACTSharpInit --> ExternalDeps
    ExternalDeps --> CASCService
    CASCService --> WebServer
    WebServer --> Ready
    
    style ProgramStart fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style CASCService fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    style Ready fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
```

**Key Initialization Steps:**

1. **Settings Loading**: `SettingsManager.LoadSettings()` processes `config.json` and command line arguments
2. **WoW Validation**: Checks for `.build.info` file to verify WoW installation
3. **CASC Backend**: Initializes either `CASCLib` (local) or `TACTSharp` (online) 
4. **External Dependencies**: Downloads `WoWDBDefs`, community listfile, and `TACTKeys`
5. **Web Server**: Starts ASP.NET Core host on `http://localhost:5000`

Sources: [SettingsManager.cs:52-65](), [SettingsManager.cs:295-315](), [README.md:36-38]()

## First Run and Verification

### Starting the Application

1. Close WoW and Battle.net applications to avoid file locking issues
2. Run `wow.tools.local.exe` from command line or file explorer  
3. Monitor console output for initialization progress
4. Wait for "Now listening on: http://localhost:5000" message

**Expected Startup Output:**
- Configuration loading confirmation
- External dependency downloads (first run only)
- CASC initialization progress  
- Web server startup confirmation

### Verification Steps

Once startup completes, verify functionality by accessing these endpoints:

| URL | Purpose | Expected Result |
|-----|---------|-----------------|
| `http://localhost:5000` | Main file browser | File listing interface |
| `http://localhost:5000/builds` | Build management | Current build information |
| `http://localhost:5000/dbc` | Database browser | DBC/DB2 table list |

**Troubleshooting Common Issues:**

- **Long startup times**: Normal for mainline builds due to file volume
- **Memory usage warnings**: Expected with large datasets
- **Missing external files**: Check internet connection for dependency downloads

Sources: [README.md:31-38](), [README.md:71-79]()

## Key Concepts for New Users

### File Access Modes
- **Named Files**: Files with known names from the community listfile
- **Unknown Files**: Files identified by FileDataID only
- **Encrypted Files**: Require TACT keys for access

### Database Systems  
- **DBC/DB2**: Game database files containing structured data
- **Hotfixes**: Runtime patches applied to database content
- **WoWDBDefs**: External schema definitions for reading database files

### Caching and Performance
- **Manifest Caching**: Build manifests cached locally for faster subsequent loads
- **SQLite Database**: `WTL.db` stores file links and history data
- **Memory Usage**: Significant RAM required for full functionality

Sources: [README.md:40-69](), [README.md:71-82]()

## Next Steps

After successful installation and verification:

1. **Explore the Interface**: Use the main file browser to navigate WoW files
2. **Configure Advanced Features**: See [Configuration](#2.2) for detailed settings
3. **Learn the APIs**: Review [API Reference](#4) for programmatic access
4. **Understand Core Systems**: Read [Core Architecture](#3) for deeper knowledge

For specialized features like file linking or voiceover management, see [Specialized Systems](#6).

Sources: [README.md:1-95]()

---

