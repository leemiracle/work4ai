<!-- source: DeepWiki mcp.deepwiki.com · repo upscayl/upscayl · page 7 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [renderer/components/sidebar/settings-tab/auto-update-toggle.tsx](renderer/components/sidebar/settings-tab/auto-update-toggle.tsx)
- [renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx](renderer/components/sidebar/settings-tab/enable-contributions-toggle.tsx)

</details>



This guide provides essential information for developers who want to contribute to Upscayl, focusing on setting up the development environment and understanding the contribution process. For information about the application architecture and core systems, see [Application Architecture](#2).

## Development Environment Setup

### Prerequisites

Before you begin development, ensure you have:

- Git for version control
- Node.js (preferably managed with Volta)
- A Vulkan-compatible GPU for testing upscaling functionality
- Platform-specific build tools (if building for distribution)

### Installation Steps

1. **Install Volta (recommended):**
   ```bash
   curl https://get.volta.sh | bash
   # Or follow instructions at https://volta.sh
   ```

   Upscayl uses Volta to manage Node.js versions (specified in `package.json`).

2. **Install Node.js using Volta:**
   ```bash
   volta install node@18.20.5
   ```

3. **Clone the repository:**
   ```bash
   git clone https://github.com/upscayl/upscayl
   cd upscayl
   ```

4. **Install dependencies:**
   ```bash
   npm install
   ```

5. **Start the development server:**
   ```bash
   npm run start
   # or
   npm run dev
   ```

This will compile TypeScript files and launch the application. Your logs will appear in the terminal.

Sources: [package.json:38-41](), [package.json:257-259]()

## Development Workflow

### Project Structure Diagram

```mermaid
graph TD
    subgraph "Core Application Structure"
        MainProcess["Electron Main Process"]
        Renderer["React Renderer Process"]
        Resources["Application Resources"]
        Common["Common Modules"]
    end
    
    subgraph "Main Process (main/)"
        MainIndex["index.ts - Entry point"]
        Commands["commands/ - IPC handlers"]
        Utils["utils/ - Utility functions"]
        UpscaylSpawner["spawnUpscayl.ts - Core upscaling process"]
    end
    
    subgraph "Renderer Process (renderer/)"
        Pages["pages/ - Next.js pages"]
        Components["components/ - UI components"]
        StateAtoms["atoms/ - Jotai state atoms"]
        Styles["styles/ - Tailwind CSS"]
        Lib["lib/ - Utility functions"]
    end
    
    subgraph "Common (common/)"
        Types["types.ts - Shared type definitions"]
        Constants["constants.ts - Shared constants"]
        FeatureFlags["feature-flags.ts - Feature toggles"]
    end
    
    subgraph "Resources (resources/)"
        Models["models/ - AI models"]
        Binaries["bin/ - Platform binaries"]
        Icons["icons/ - Application icons"]
        Entitlements["entitlements.*.plist - macOS entitlements"]
    end
    
    MainProcess --> MainIndex
    MainIndex --> Commands
    MainIndex --> Utils
    Utils --> UpscaylSpawner
    
    Renderer --> Pages
    Renderer --> Components
    Renderer --> StateAtoms
    Renderer --> Styles
    Renderer --> Lib
    
    Common --> Types
    Common --> Constants
    Common --> FeatureFlags
    
    Resources --> Models
    Resources --> Binaries
    Resources --> Icons
    Resources --> Entitlements
    
    MainProcess <--> Renderer
    MainProcess --> Resources
    MainProcess --> Common
    Renderer --> Resources
    Renderer --> Common
```

Sources: [package.json:37](), [package.json:196-199](), [renderer/tsconfig.json:17-22](), [resources/entitlements.mas.plist]()

### Development Process Flow

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Repository"
    participant NPM as "NPM Scripts"
    participant TSC as "TypeScript Compiler"
    participant Electron as "Electron Process"
    participant Next as "Next.js Renderer"
    
    Dev->>Git: git clone repository
    Dev->>NPM: npm install
    NPM-->>Dev: Dependencies installed
    Dev->>NPM: npm run start
    NPM->>TSC: tsc (TypeScript compile)
    Note over TSC: Compiles main process code
    TSC->>Electron: Compiled JavaScript
    Electron->>Next: Start renderer process
    Next-->>Dev: Development environment running
    
    loop Development Cycle
        Dev->>Next: Make renderer changes
        Next-->>Dev: Hot reload UI changes
        Dev->>TSC: Make main process changes
        Dev->>NPM: npm run start (restart for main process changes)
        NPM->>TSC: Recompile TypeScript
        TSC->>Electron: Restart with new code
        Dev->>NPM: npm run build (to test production build)
        NPM->>TSC: tsc
        NPM->>Next: next build renderer
        NPM->>NPM: validate-schema
        NPM-->>Dev: Build verification
    end
    
    Dev->>Git: Commit and push changes
    Dev->>Git: Create pull request
```

Sources: [package.json:38-42](), [package.json:71]()

## Building and Packaging

Upscayl supports multiple build targets and platforms. The build process is handled by Electron Builder, which packages the application with all necessary resources.

### Available Build Commands

| Command | Description |
|---------|-------------|
| `npm run dist` | Build for all platforms |
| `npm run dist:win` | Build for Windows (exe) |
| `npm run dist:mac` | Build for macOS (universal) |
| `npm run dist:mac-arm64` | Build for macOS (Apple Silicon) |
| `npm run dist:linux` | Build for Linux (all formats) |
| `npm run dist:appimage` | Build Linux AppImage |
| `npm run dist:flatpak` | Build Linux Flatpak |
| `npm run dist:deb` | Build Debian package |
| `npm run dist:rpm` | Build RPM package |
| `npm run dist:zip` | Build Linux zip package |
| `npm run dist:mac-zip` | Build macOS zip package |
| `npm run dist:dmg` | Build macOS DMG |
| `npm run dist:mas` | Build for Mac App Store |
| `npm run dist:mas-dev` | Build for Mac App Store (development) |

For publishing to distribution channels:

| Command | Description |
|---------|-------------|
| `npm run publish-app` | Publish for all platforms |
| `npm run publish-linux-app` | Publish Linux builds |
| `npm run publish-win-app` | Publish Windows builds |
| `npm run publish-mac-universal-app` | Publish macOS universal builds |
| `npm run publish-mac-app` | Publish macOS x64 builds |
| `npm run publish-mac-arm-app` | Publish macOS arm64 builds |

Sources: [package.json:45-67](), [package.json:62-67]()

### Build Process Diagram

```mermaid
graph TD
    subgraph "Build Process"
        Start["npm run dist"]
        TSC["TypeScript Compilation (tsc)"]
        ValidateSchema["Schema Validation"]
        Next["Next.js Build (renderer)"]
        ElectronBuilder["Electron Builder"]
        Packaging["Package Application"]
        Result["Distribution Files"]
    end
    
    Start --> TSC
    TSC --> ValidateSchema
    ValidateSchema --> Next
    Next --> ElectronBuilder
    ElectronBuilder --> Packaging
    
    subgraph "Resources Bundled"
        Models["AI Models\n(resources/models/)"]
        Binaries["Platform-specific Binaries\n(resources/${os}/bin/)"]
        Icons["Application Icons\n(resources/icons/)"]
        Entitlements["Platform Entitlements\n(resources/entitlements.*.plist)"]
    end
    
    Packaging --> Models
    Packaging --> Binaries
    Packaging --> Icons
    Packaging --> Entitlements
    
    subgraph "Platform-Specific Steps"
        Notarize["macOS: Notarize App\n(notarize.js)"]
        CodeSign["macOS: Code Signing"]
        Entitlement["macOS: Apply Entitlements"]
    end
    
    ElectronBuilder --> Notarize
    ElectronBuilder --> CodeSign
    ElectronBuilder --> Entitlement
    
    Models --> Result
    Binaries --> Result
    Icons --> Result
    Notarize --> Result
    CodeSign --> Result
    Entitlement --> Result
    
    subgraph "Output Formats"
        Windows["Windows: .exe, .msi, .zip"]
        MacOS["macOS: .dmg, .zip, .pkg, App Store"]
        Linux["Linux: AppImage, Flatpak, .deb, .rpm, .zip"]
    end
    
    Result --> Windows
    Result --> MacOS
    Result --> Linux
```

Sources: [package.json:42-70](), [package.json:73-202](), [notarize.js:1-19](), [resources/entitlements.mas.plist]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository and create a feature branch
2. Make your changes, following the code style guidelines
3. Test your changes thoroughly
4. Submit a pull request with a clear description

### Contribution Workflow Diagram

```mermaid
graph TD
    subgraph "Contribution Process"
        Issue["Find/Create Issue"]
        Fork["Fork Repository"]
        Branch["Create Feature Branch"]
        Develop["Develop Solution"]
        Test["Test Changes"]
        Validate["Validate Schema"]
        PR["Submit Pull Request"]
        Review["Maintainer Review"]
        Merge["Merge into Main"]
    end
    
    Issue --> Fork
    Fork --> Branch
    Branch --> Develop
    Develop --> Test
    Test --> Validate
    Validate --> PR
    PR --> Review
    Review --> Merge
    
    subgraph "Issue Lifecycle"
        Open["Open Issue"]
        Discussion["Discussion"]
        InProgress["In Progress"]
        Stale["Stale (30 days inactive)"]
        Closed["Closed"]
    end
    
    Open --> Discussion
    Discussion --> InProgress
    InProgress --> Closed
    Open --> Stale
    Stale --> Closed
    
    subgraph "Testing Requirements"
        UnitTests["Unit Tests"]
        UITests["UI Testing"]
        PlatformTests["Platform-Specific Testing"]
        SchemaValidation["Schema Validation\n(npm run validate-schema)"]
    end
    
    Test --> UnitTests
    Test --> UITests
    Test --> PlatformTests
    Test --> SchemaValidation
```

Sources: [package.json:71](), [.gitignore:1-57]()

### Code Style Guidelines

- Use TypeScript for type safety
- Follow existing code patterns in the repository
- Keep components small and focused
- Use Tailwind CSS and DaisyUI for styling
- Use Jotai for state management
- Format code with Prettier (configured in the project)
- Comment complex logic to explain your approach

### Schema Validation

Before submitting a PR, run the schema validation to ensure all localization files and other schema-based resources are valid:

```bash
npm run validate-schema
```

This validation is also part of the build process and will fail the build if schemas are invalid.

Sources: [package.json:71]()

## Debugging Tips

### Electron Process Debugging

The Electron main process logs can be viewed in the terminal where you run `npm run start`. These logs are crucial for debugging issues related to file system operations, upscaling processes, and IPC communication.

For more detailed debugging, you can use the `DEBUG` environment variable:

```bash
cross-env DEBUG=* npm run start
```

This is especially useful when debugging build issues:

```bash
cross-env DEBUG=* npm run dist
```

Sources: [package.json:45]()

### Renderer Process Debugging

For the React renderer process:

1. Use Chrome DevTools by pressing `Ctrl+Shift+I` (or `Cmd+Option+I` on macOS) in the running application
2. Check the Console tab for errors and warnings
3. Use the Elements tab to inspect the UI components
4. Use the Network tab to debug network requests (for Upscayl Cloud API)
5. Use the React DevTools extension for component debugging

### Logging System

Upscayl uses `electron-log` for logging. This provides consistent logging across platforms and persists logs to disk for debugging production builds:

```mermaid
graph TD
    subgraph "Logging System"
        AppCode["Application Code"]
        ElectronLog["electron-log"]
        Console["Console Output"]
        FileSystem["Log Files on Disk"]
    end
    
    AppCode -->|"log.info()"| ElectronLog
    AppCode -->|"log.error()"| ElectronLog
    AppCode -->|"log.warn()"| ElectronLog
    AppCode -->|"log.debug()"| ElectronLog
    
    ElectronLog --> Console
    ElectronLog --> FileSystem
    
    subgraph "Log File Locations"
        Windows["Windows:\n%USERPROFILE%\\AppData\\Roaming\\Upscayl\\logs"]
        MacOS["macOS:\n~/Library/Logs/Upscayl"]
        Linux["Linux:\n~/.config/Upscayl/logs"]
    end
    
    FileSystem --> Windows
    FileSystem --> MacOS
    FileSystem --> Linux
```

Sources: [package.json:236]()

## Platform-Specific Development

### macOS Development

For macOS App Store development:
- Use `npm run dist:mas-dev` to create a development build for Mac App Store
- Note that App Store builds have special entitlements and restrictions

### Linux Development

When developing for Linux:
- Test on the specific distribution you're targeting if possible
- Use `npm run dist:appimage` for the most portable format during testing

### Windows Development

For Windows development:
- Ensure you have Administrator privileges when installing dependencies
- Use `npm run dist:win` to test Windows-specific packaging

## Additional Resources

- For model conversion and custom models, see the [Wiki](https://github.com/upscayl/upscayl/wiki)
- For troubleshooting during development, refer to the [Troubleshooting](https://github.com/upscayl/upscayl/wiki/Troubleshooting) page

Remember that Upscayl requires a Vulkan-compatible GPU to function correctly. Most integrated GPUs do not support the required features for the upscaling process.

---

