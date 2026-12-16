<!-- source: DeepWiki mcp.deepwiki.com · repo winfunc/opcode · page 7 Configuration and Settings · fetched 2026-11-19 -->

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)
- [src/components/CheckpointSettings.tsx](src/components/CheckpointSettings.tsx)
- [src/components/ClaudeVersionSelector.tsx](src/components/ClaudeVersionSelector.tsx)
- [src/components/MCPManager.tsx](src/components/MCPManager.tsx)
- [src/components/MarkdownEditor.tsx](src/components/MarkdownEditor.tsx)
- [src/components/SessionList.tsx](src/components/SessionList.tsx)
- [src/components/Settings.tsx](src/components/Settings.tsx)
- [src/contexts/ThemeContext.tsx](src/contexts/ThemeContext.tsx)

</details>



This document covers the comprehensive configuration and settings system in opcode, including application preferences, Claude Code integration settings, permission management, theme customization, and advanced configuration options. The settings system provides both a user-friendly interface and programmatic access to configure all aspects of the application's behavior.

For information about the overall application architecture, see [Architecture Overview](#3). For details about the user interface components, see [User Interface](#5).

## Settings System Architecture

The configuration system is built around a centralized settings management approach with multiple configuration domains and persistence mechanisms.

```mermaid
graph TB
    subgraph "Frontend Configuration"
        SettingsComponent["Settings.tsx"]
        ThemeContext["ThemeContext.tsx"]
        MCPManager["MCPManager.tsx"]
        ClaudeVersionSelector["ClaudeVersionSelector.tsx"]
        CheckpointSettings["CheckpointSettings.tsx"]
    end
    
    subgraph "Configuration Storage"
        LocalStorage["Browser LocalStorage"]
        TauriSettings["Tauri Settings API"]
        ClaudeSettings["~/.claude/settings.json"]
        ProjectSettings["Project-specific configs"]
    end
    
    subgraph "Backend Configuration"
        TauriCommands["Tauri Command Handlers"]
        SettingsAPI["Settings API Layer"]
        FileSystem["File System Access"]
    end
    
    subgraph "Configuration Files"
        TauriConf["tauri.conf.json"]
        ClaudeJSON["settings.json"]
        ProjectMD["CLAUDE.md files"]
        MCPConfigs["MCP server configs"]
    end
    
    SettingsComponent --> TauriSettings
    SettingsComponent --> ClaudeSettings
    ThemeContext --> LocalStorage
    MCPManager --> TauriCommands
    ClaudeVersionSelector --> SettingsAPI
    CheckpointSettings --> TauriCommands
    
    TauriSettings --> SettingsAPI
    SettingsAPI --> FileSystem
    FileSystem --> ClaudeJSON
    FileSystem --> ProjectMD
    FileSystem --> MCPConfigs
    
    style SettingsComponent fill:#e1f5fe
    style ClaudeSettings fill:#e8f5e8
    style TauriConf fill:#fff3e0
```

Sources: [src/components/Settings.tsx](), [src/contexts/ThemeContext.tsx](), [src/components/MCPManager.tsx](), [src-tauri/tauri.conf.json]()

## General Application Settings

The primary settings interface is implemented in the `Settings` component, which provides a tabbed interface for managing different configuration aspects.

### Core Settings Structure

```mermaid
graph LR
    subgraph "Settings Tabs"
        GeneralTab["General"]
        PermissionsTab["Permissions"]
        EnvironmentTab["Environment"]
        AdvancedTab["Advanced"]
        HooksTab["Hooks"]
        CommandsTab["Commands"]
        StorageTab["Storage"]
        ProxyTab["Proxy"]
    end
    
    subgraph "Settings State Management"
        SettingsState["settings: ClaudeSettings"]
        LoadingState["loading: boolean"]
        ErrorState["error: string"]
        ToastState["toast: Toast"]
    end
    
    subgraph "API Integration"
        GetClaudeSettings["api.getClaudeSettings()"]
        SaveClaudeSettings["api.saveClaudeSettings()"]
        GetClaudeBinaryPath["api.getClaudeBinaryPath()"]
        SetClaudeBinaryPath["api.setClaudeBinaryPath()"]
    end
    
    GeneralTab --> SettingsState
    PermissionsTab --> SettingsState
    EnvironmentTab --> SettingsState
    
    SettingsState --> GetClaudeSettings
    SettingsState --> SaveClaudeSettings
    
    style SettingsState fill:#e1f5fe
    style GetClaudeSettings fill:#f3e5f5
```

The settings component manages several key configuration areas:

| Setting | Type | Description | Default |
|---------|------|-------------|---------|
| `includeCoAuthoredBy` | boolean | Add Claude attribution to git commits | true |
| `verbose` | boolean | Show full bash and command outputs | false |
| `cleanupPeriodDays` | number | Chat transcript retention period | 30 |
| `analyticsEnabled` | boolean | Enable anonymous usage analytics | false |
| `tabPersistenceEnabled` | boolean | Restore tabs on restart | true |
| `startupIntroEnabled` | boolean | Show welcome animation | true |

Sources: [src/components/Settings.tsx:602-769]()

## Theme Configuration System

The theme system supports multiple predefined themes and custom color schemes through the `ThemeContext`.

### Theme Architecture

```mermaid
graph TB
    subgraph "Theme Management"
        ThemeProvider["ThemeProvider"]
        ThemeContext["ThemeContext"]
        useThemeContext["useThemeContext()"]
        useTheme["useTheme()"]
    end
    
    subgraph "Theme Types"
        ThemeDark["theme-dark"]
        ThemeGray["theme-gray"]  
        ThemeLight["theme-light"]
        ThemeCustom["theme-custom"]
    end
    
    subgraph "Storage Layer"
        ThemeStorage["THEME_STORAGE_KEY"]
        CustomColorsStorage["CUSTOM_COLORS_STORAGE_KEY"]
        APISaveSetting["api.saveSetting()"]
        APIGetSetting["api.getSetting()"]
    end
    
    subgraph "CSS Variables"
        CSSRoot["document.documentElement"]
        CSSVars["--color-* CSS variables"]
        ThemeClasses["theme-* CSS classes"]
    end
    
    ThemeProvider --> ThemeContext
    ThemeContext --> ThemeStorage
    ThemeContext --> CustomColorsStorage
    ThemeStorage --> APISaveSetting
    ThemeStorage --> APIGetSetting
    
    ThemeContext --> CSSRoot
    CSSRoot --> CSSVars
    CSSRoot --> ThemeClasses
    
    style ThemeProvider fill:#e1f5fe
    style CSSVars fill:#e8f5e8
```

### Custom Theme Colors

The `CustomThemeColors` interface defines the complete color palette:

```typescript
interface CustomThemeColors {
  background: string;      // Main background color
  foreground: string;      // Main text color
  card: string;           // Card background
  primary: string;        // Primary accent color
  accent: string;         // Secondary accent
  destructive: string;    // Error/danger color
  border: string;         // Border color
  // ... additional color properties
}
```

Sources: [src/contexts/ThemeContext.tsx:6-24](), [src/contexts/ThemeContext.tsx:40-58]()

## Claude Code Integration Settings

The application provides comprehensive configuration for Claude Code installations and execution settings.

### Claude Installation Management

```mermaid
graph LR
    subgraph "Installation Detection"
        ClaudeVersionSelector["ClaudeVersionSelector"]
        listClaudeInstallations["api.listClaudeInstallations()"]
        ClaudeInstallation["ClaudeInstallation[]"]
    end
    
    subgraph "Installation Types"
        SystemInstallation["System"]
        CustomInstallation["Custom"]
    end
    
    subgraph "Installation Properties"
        InstallationPath["path: string"]
        InstallationVersion["version: string"]
        InstallationSource["source: string"]
        InstallationType["installation_type: string"]
    end
    
    subgraph "Binary Path Management"
        CurrentBinaryPath["currentBinaryPath"]
        getClaudeBinaryPath["api.getClaudeBinaryPath()"]
        setClaudeBinaryPath["api.setClaudeBinaryPath()"]
    end
    
    ClaudeVersionSelector --> listClaudeInstallations
    listClaudeInstallations --> ClaudeInstallation
    ClaudeInstallation --> SystemInstallation
    ClaudeInstallation --> CustomInstallation
    
    ClaudeInstallation --> InstallationPath
    ClaudeInstallation --> InstallationVersion
    ClaudeInstallation --> InstallationSource
    ClaudeInstallation --> InstallationType
    
    CurrentBinaryPath --> getClaudeBinaryPath
    CurrentBinaryPath --> setClaudeBinaryPath
    
    style ClaudeVersionSelector fill:#e1f5fe
    style getClaudeBinaryPath fill:#f3e5f5
```

The `ClaudeVersionSelector` component handles detection and selection of Claude Code installations with support for both system-wide and custom installations.

Sources: [src/components/ClaudeVersionSelector.tsx:52-379](), [src/components/Settings.tsx:656-668]()

## Permission System Configuration

The permission system controls which tools Claude Code can execute automatically versus requiring manual approval.

### Permission Rules Architecture

```mermaid
graph TB
    subgraph "Permission Rule Types"
        AllowRules["allowRules: PermissionRule[]"]
        DenyRules["denyRules: PermissionRule[]"]
    end
    
    subgraph "Rule Management Functions"
        addPermissionRule["addPermissionRule(type)"]
        updatePermissionRule["updatePermissionRule(type, id, value)"]
        removePermissionRule["removePermissionRule(type, id)"]
    end
    
    subgraph "Permission Rule Structure"
        RuleId["id: string"]
        RuleValue["value: string"]
        RulePattern["Pattern matching"]
    end
    
    subgraph "Settings Persistence"
        PermissionsObject["permissions: {allow: [], deny: []}"]
        ClaudeSettingsAPI["api.saveClaudeSettings()"]
    end
    
    AllowRules --> addPermissionRule
    DenyRules --> addPermissionRule
    addPermissionRule --> RuleId
    addPermissionRule --> RuleValue
    
    updatePermissionRule --> RulePattern
    removePermissionRule --> PermissionsObject
    
    PermissionsObject --> ClaudeSettingsAPI
    
    style AllowRules fill:#e8f5e8
    style DenyRules fill:#ffebee
    style ClaudeSettingsAPI fill:#f3e5f5
```

### Permission Rule Examples

| Rule Type | Pattern | Description |
|-----------|---------|-------------|
| Allow | `Bash` | Allow all bash commands |
| Allow | `Bash(npm run test:*)` | Allow npm test commands |
| Deny | `Bash(curl:*)` | Deny all curl commands |
| Deny | `FileEdit(*)` | Deny all file editing |

Sources: [src/components/Settings.tsx:257-297](), [src/components/Settings.tsx:775-881]()

## Environment Variables Configuration

The settings system provides management for environment variables passed to Claude Code execution contexts.

### Environment Variable Management

```mermaid
graph LR
    subgraph "Environment State"
        EnvVars["envVars: EnvironmentVariable[]"]
        EnvVarStructure["{ id, key, value }"]
    end
    
    subgraph "Environment Functions"
        addEnvVar["addEnvVar()"]
        updateEnvVar["updateEnvVar(id, field, value)"]
        removeEnvVar["removeEnvVar(id)"]
    end
    
    subgraph "Persistence Format"
        EnvObject["env: Record<string, string>"]
        SettingsObject["ClaudeSettings.env"]
    end
    
    EnvVars --> EnvVarStructure
    EnvVarStructure --> addEnvVar
    EnvVarStructure --> updateEnvVar
    EnvVarStructure --> removeEnvVar
    
    addEnvVar --> EnvObject
    updateEnvVar --> EnvObject
    removeEnvVar --> SettingsObject
    
    style EnvVars fill:#e1f5fe
    style EnvObject fill:#e8f5e8
```

The environment variables are filtered during save to ensure only valid key-value pairs with non-empty values are persisted.

Sources: [src/components/Settings.tsx:300-325](), [src/components/Settings.tsx:209-215]()

## MCP Server Management

The Model Context Protocol (MCP) server management system allows configuration of external MCP servers for enhanced Claude Code functionality.

### MCP Manager Architecture

```mermaid
graph TB
    subgraph "MCP Manager Components"
        MCPManager["MCPManager"]
        MCPServerList["MCPServerList"]
        MCPAddServer["MCPAddServer"]
        MCPImportExport["MCPImportExport"]
    end
    
    subgraph "MCP Server Operations"
        mcpList["api.mcpList()"]
        mcpAdd["api.mcpAdd()"]
        mcpRemove["api.mcpRemove()"]
        mcpImport["api.mcpImport()"]
    end
    
    subgraph "MCP Server Properties"
        ServerName["name: string"]
        ServerConfig["config: object"]
        ServerStatus["status: string"]
    end
    
    subgraph "Tab Management"
        ServersTab["servers"]
        AddTab["add"]
        ImportTab["import"]
    end
    
    MCPManager --> MCPServerList
    MCPManager --> MCPAddServer
    MCPManager --> MCPImportExport
    
    MCPServerList --> mcpList
    MCPAddServer --> mcpAdd
    MCPServerList --> mcpRemove
    MCPImportExport --> mcpImport
    
    mcpList --> ServerName
    mcpList --> ServerConfig
    mcpList --> ServerStatus
    
    MCPManager --> ServersTab
    MCPManager --> AddTab
    MCPManager --> ImportTab
    
    style MCPManager fill:#e1f5fe
    style mcpList fill:#f3e5f5
```

Sources: [src/components/MCPManager.tsx:27-194]()

## Checkpoint Configuration

The checkpoint system provides session state management and recovery capabilities through the `CheckpointSettings` component.

### Checkpoint Strategy Configuration

```mermaid
graph LR
    subgraph "Checkpoint Settings"
        AutoCheckpointEnabled["autoCheckpointEnabled: boolean"]
        CheckpointStrategy["checkpointStrategy: CheckpointStrategy"]
        TotalCheckpoints["totalCheckpoints: number"]
        KeepCount["keepCount: number"]
    end
    
    subgraph "Strategy Options"
        ManualStrategy["manual"]
        PerPromptStrategy["per_prompt"]
        PerToolUseStrategy["per_tool_use"]
        SmartStrategy["smart"]
    end
    
    subgraph "Checkpoint API Operations"
        getCheckpointSettings["api.getCheckpointSettings()"]
        updateCheckpointSettings["api.updateCheckpointSettings()"]
        cleanupOldCheckpoints["api.cleanupOldCheckpoints()"]
    end
    
    subgraph "Session Context"
        SessionId["sessionId: string"]
        ProjectId["projectId: string"]
        ProjectPath["projectPath: string"]
    end
    
    AutoCheckpointEnabled --> CheckpointStrategy
    CheckpointStrategy --> ManualStrategy
    CheckpointStrategy --> PerPromptStrategy
    CheckpointStrategy --> PerToolUseStrategy
    CheckpointStrategy --> SmartStrategy
    
    CheckpointStrategy --> getCheckpointSettings
    AutoCheckpointEnabled --> updateCheckpointSettings
    TotalCheckpoints --> cleanupOldCheckpoints
    
    getCheckpointSettings --> SessionId
    getCheckpointSettings --> ProjectId
    getCheckpointSettings --> ProjectPath
    
    style CheckpointStrategy fill:#e1f5fe
    style getCheckpointSettings fill:#f3e5f5
```

Sources: [src/components/CheckpointSettings.tsx:38-302]()

## Storage and Data Management

The application uses multiple storage mechanisms for different types of configuration data.

### Storage Architecture

```mermaid
graph TB
    subgraph "Storage Types"
        BrowserStorage["Browser LocalStorage"]
        TauriStorage["Tauri Settings API"]
        FileSystemStorage["File System Storage"]
        SQLiteStorage["SQLite Database"]
    end
    
    subgraph "Configuration Domains"
        ThemeSettings["Theme Preferences"]
        AppSettings["Application Settings"]
        ClaudeSettings["Claude Code Settings"]
        ProjectSettings["Project-specific Settings"]
    end
    
    subgraph "Storage Keys"
        ThemeStorageKey["THEME_STORAGE_KEY"]
        CustomColorsKey["CUSTOM_COLORS_STORAGE_KEY"]
        TabPersistenceKey["tab_persistence_enabled"]
        StartupIntroKey["startup_intro_enabled"]
    end
    
    subgraph "File Locations"
        ClaudeDir["~/.claude/"]
        SettingsJSON["settings.json"]
        ClaudeMD["CLAUDE.md"]
        ProjectDirs["project directories"]
    end
    
    ThemeSettings --> BrowserStorage
    ThemeSettings --> ThemeStorageKey
    ThemeSettings --> CustomColorsKey
    
    AppSettings --> TauriStorage
    AppSettings --> TabPersistenceKey
    AppSettings --> StartupIntroKey
    
    ClaudeSettings --> FileSystemStorage
    ClaudeSettings --> ClaudeDir
    ClaudeSettings --> SettingsJSON
    
    ProjectSettings --> FileSystemStorage
    ProjectSettings --> ClaudeMD
    ProjectSettings --> ProjectDirs
    
    style BrowserStorage fill:#e1f5fe
    style FileSystemStorage fill:#e8f5e8
    style ClaudeDir fill:#fff3e0
```

Sources: [src/contexts/ThemeContext.tsx:36-37](), [src/components/Settings.tsx:105-111]()

## Advanced Configuration

### Tauri Application Configuration

The `tauri.conf.json` file contains low-level application configuration including security policies, window settings, and build configuration.

| Configuration Section | Purpose |
|----------------------|---------|
| `app.windows` | Window appearance and behavior |
| `app.security.csp` | Content Security Policy |
| `plugins.fs` | File system access permissions |
| `plugins.shell` | Shell command permissions |
| `bundle` | Application packaging settings |

### File System Permissions

The Tauri configuration grants specific file system permissions:

```json
"fs": {
  "scope": ["$HOME/**"],
  "allow": [
    "readFile", "writeFile", "readDir", 
    "copyFile", "createDir", "removeDir",
    "removeFile", "renameFile", "exists"
  ]
}
```

Sources: [src-tauri/tauri.conf.json:38-53]()

## System Prompt Configuration

The `MarkdownEditor` component provides editing capabilities for the CLAUDE.md system prompt file.

### Markdown Editor Features

```mermaid
graph LR
    subgraph "Editor State"
        Content["content: string"]
        OriginalContent["originalContent: string"]
        HasChanges["hasChanges: boolean"]
        Loading["loading: boolean"]
        Saving["saving: boolean"]
    end
    
    subgraph "API Operations"
        GetSystemPrompt["api.getSystemPrompt()"]
        SaveSystemPrompt["api.saveSystemPrompt()"]
    end
    
    subgraph "Editor Component"
        MDEditor["@uiw/react-md-editor"]
        SaveButton["Save Button"]
        ToastNotification["Toast Notification"]
    end
    
    Content --> HasChanges
    OriginalContent --> HasChanges
    HasChanges --> SaveButton
    
    Content --> GetSystemPrompt
    Content --> SaveSystemPrompt
    
    MDEditor --> Content
    SaveButton --> SaveSystemPrompt
    SaveSystemPrompt --> ToastNotification
    
    style Content fill:#e1f5fe
    style GetSystemPrompt fill:#f3e5f5
    style MDEditor fill:#e8f5e8
```

Sources: [src/components/MarkdownEditor.tsx:27-153]()

---

