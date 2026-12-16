<!-- source: DeepWiki mcp.deepwiki.com · repo pot-app/pot-desktop · page 13 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [.github/ISSUE_TEMPLATE/bug.yml](.github/ISSUE_TEMPLATE/bug.yml)
- [.github/ISSUE_TEMPLATE/feature.yml](.github/ISSUE_TEMPLATE/feature.yml)
- [.github/actions/build-for-linux/action.yml](.github/actions/build-for-linux/action.yml)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [.vscode/extensions.json](.vscode/extensions.json)
- [.vscode/launch.json](.vscode/launch.json)
- [.vscode/tasks.json](.vscode/tasks.json)
- [postcss.config.js](postcss.config.js)
- [src-tauri/.gitignore](src-tauri/.gitignore)
- [src/main.jsx](src/main.jsx)
- [src/services/translate/deepl/Config.jsx](src/services/translate/deepl/Config.jsx)
- [src/services/translate/deepl/index.jsx](src/services/translate/deepl/index.jsx)
- [src/utils/env.js](src/utils/env.js)
- [src/window/Config/components/SideBar/index.jsx](src/window/Config/components/SideBar/index.jsx)
- [src/window/Config/pages/Hotkey/index.jsx](src/window/Config/pages/Hotkey/index.jsx)
- [src/window/Config/routes/index.jsx](src/window/Config/routes/index.jsx)
- [vite.config.js](vite.config.js)

</details>



This guide provides essential information for developers contributing to Pot Desktop. It covers the development environment setup, project structure, coding standards, development workflow, and contribution guidelines. For information about the overall architecture, see [Architecture](). For details on the build and CI/CD pipeline, see [Build and Deployment]().

---

## Development Environment Setup

### System Requirements

The following software versions are required to develop Pot Desktop:

| Tool    | Minimum Version | Purpose                           |
|---------|----------------|-----------------------------------|
| Node.js | 18.0.0         | Frontend development and tooling  |
| pnpm    | 8.5.0          | Package management                |
| Rust    | 1.80.0         | Backend compilation               |

**Sources:** [README.md:418-426](), [README_EN.md:418-426]()

### Platform-Specific Dependencies

#### Linux Development Dependencies

On Linux systems, install the following system libraries before development:

```bash
sudo apt-get install -y libgtk-3-dev libwebkit2gtk-4.0-dev \
    libayatana-appindicator3-dev librsvg2-dev patchelf \
    libxdo-dev libxcb1 libxrandr2 libdbus-1-3
```

These libraries provide GTK support, WebView rendering, system tray functionality, and input simulation capabilities required by Tauri.

**Sources:** [README.md:443-446](), [README_EN.md:442-445]()

### Initial Setup Workflow

```mermaid
graph TB
    Clone["Clone Repository<br/>git clone"]
    Install["Install Dependencies<br/>pnpm install"]
    LinuxDeps["Install Linux Deps<br/>apt-get install"]
    Ready["Development Ready"]
    
    Clone --> Install
    Install --> LinuxDeps
    LinuxDeps --> Ready
    Install --> Ready
    
    LinuxDeps -.->|"Linux Only"| Ready
```

**Setup Commands:**

1. Clone the repository:
   ```bash
   git clone https://github.com/pot-app/pot-desktop.git
   cd pot-desktop
   ```

2. Install JavaScript dependencies:
   ```bash
   pnpm install
   ```

3. (Linux only) Install system dependencies as shown above

**Sources:** [README.md:428-446](), [package.json:1-59]()

---

## Project Structure

### Directory Layout

```mermaid
graph TB
    Root["pot-desktop/"]
    
    SrcTauri["src-tauri/<br/>Rust backend"]
    Src["src/<br/>React frontend"]
    Public["public/<br/>Static assets"]
    Github[".github/<br/>CI/CD workflows"]
    
    TauriSrc["src-tauri/src/<br/>Rust source code"]
    TauriConf["src-tauri/tauri.conf.json<br/>Tauri configuration"]
    TauriCargo["src-tauri/Cargo.toml<br/>Rust dependencies"]
    
    SrcWindow["src/window/<br/>Window components"]
    SrcI18n["src/i18n/<br/>Localization"]
    SrcUtils["src/utils/<br/>Utilities"]
    
    Root --> SrcTauri
    Root --> Src
    Root --> Public
    Root --> Github
    
    SrcTauri --> TauriSrc
    SrcTauri --> TauriConf
    SrcTauri --> TauriCargo
    
    Src --> SrcWindow
    Src --> SrcI18n
    Src --> SrcUtils
```

### Key Configuration Files

| File Path | Purpose | Key Contents |
|-----------|---------|--------------|
| `package.json` | JavaScript project manifest | Dependencies, scripts (`dev`, `build`, `tauri`) |
| `pnpm-lock.yaml` | Locked dependency versions | Reproducible builds |
| `vite.config.js` | Frontend build configuration | Multi-page setup, Tauri integration |
| `src-tauri/tauri.conf.json` | Tauri framework configuration | Windows, security, updater settings |
| `src-tauri/Cargo.toml` | Rust project manifest | Backend dependencies |
| `.prettierrc.json` | Code formatting rules | Enforced formatting standards |
| `.prettierignore` | Formatting exclusions | Ignored directories |

**Sources:** [package.json:1-59](), [vite.config.js:1-35](), [src-tauri/tauri.conf.json:1-133](), [.prettierrc.json:1-22]()

---

## Development Workflow

### Development Mode

The development workflow uses hot-reloading for rapid iteration:

```mermaid
graph LR
    Start["pnpm tauri dev"]
    ViteServer["Vite Dev Server<br/>Port 1420"]
    TauriProcess["Tauri Process<br/>Rust backend"]
    HotReload["Hot Reload<br/>on file changes"]
    
    Start --> ViteServer
    Start --> TauriProcess
    ViteServer --> HotReload
    TauriProcess --> HotReload
```

**Command:**
```bash
pnpm tauri dev
```

This command:
- Executes `beforeDevCommand` from `tauri.conf.json` which runs `pnpm dev` [src-tauri/tauri.conf.json:2-7]()
- Starts Vite development server on port 1420 [vite.config.js:13-16]()
- Launches the Tauri application pointing to `http://localhost:1420`
- Enables hot module replacement for frontend changes
- Automatically recompiles Rust code on backend changes

**Sources:** [src-tauri/tauri.conf.json:2-7](), [package.json:6-7](), [vite.config.js:13-16]()

### Build for Production

Production builds create optimized, platform-specific installers:

```bash
pnpm tauri build
```

This command:
- Executes `beforeBuildCommand` which runs `pnpm build` [src-tauri/tauri.conf.json:2-7]()
- Compiles Vite frontend to `dist/` directory with production optimizations
- Compiles Rust backend with release optimizations
- Bundles into platform-specific packages (`.exe`, `.dmg`, `.deb`, `.rpm`, `.AppImage`)

**Build Configuration:**

The Vite build is configured for multi-page support with two entry points:

```javascript
// vite.config.js rollupOptions.input
{
    index: resolve(__dirname, 'index.html'),
    daemon: resolve(__dirname, 'daemon.html')
}
```
[vite.config.js:21-26]()

Target specifications ensure compatibility:
- Windows: `chrome105` (specified in `vite.config.js:28`)
- macOS/Linux: `safari11` (specified in `vite.config.js:28`)

**Sources:** [package.json:8](), [vite.config.js:20-34](), [src-tauri/tauri.conf.json:2-7]()

### Available npm Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Start Vite development server |
| `build` | `vite build` | Build production frontend |
| `preview` | `vite preview` | Preview production build |
| `tauri` | `tauri` | Tauri CLI passthrough |
| `updater` | `node updater/updater.mjs` | Generate update manifest |
| `updater:fixRuntime` | `node updater/updater-for-fix-runtime.mjs` | Generate fix-runtime update manifest |

**Sources:** [package.json:6-13]()

---

## Code Formatting Standards

### Prettier Configuration

All code must conform to the Prettier configuration defined in `.prettierrc.json`. The project uses **Prettier 3.3.2** for consistent code formatting across all JavaScript/TypeScript files.

**Formatting Rules:**

| Rule | Value | Description |
|------|-------|-------------|
| `printWidth` | 120 | Maximum line length |
| `tabWidth` | 4 | Indentation size |
| `useTabs` | false | Use spaces, not tabs |
| `semi` | true | Require semicolons |
| `singleQuote` | true | Use single quotes for strings |
| `jsxSingleQuote` | true | Use single quotes in JSX |
| `trailingComma` | "es5" | Trailing commas where valid in ES5 |
| `bracketSpacing` | true | Spaces inside object literals |
| `arrowParens` | "always" | Always include parens around arrow function parameters |
| `endOfLine` | "lf" | Unix-style line endings |
| `singleAttributePerLine` | true | Each JSX attribute on separate line |

**Excluded Paths:**

The following directories are excluded from formatting (`.prettierignore`):
- `asset/`
- `dist/`
- `node_modules/`
- `public/`
- `target/`
- `*-lock*` (lock files)

**Enforcement:**

To format code before committing:
```bash
pnpm prettier --write .
```

**Sources:** [.prettierrc.json:1-22](), [.prettierignore:1-7](), [package.json:54]()

---

## Contributing Guidelines

### Issue Reporting

Pot Desktop uses structured issue templates to ensure consistent and actionable bug reports and feature requests.

#### Bug Report Template

When filing a bug report (`.github/ISSUE_TEMPLATE/bug.yml`), provide:

```mermaid
graph TB
    Title["Concise Title"]
    Desc["Description<br/>Simple problem description"]
    Repro["Reproduction Steps<br/>Step-by-step instructions"]
    Platform["Platform Info<br/>Windows/Linux/MacOS"]
    SysVer["System Version<br/>e.g., Windows 11 22621.1702"]
    WinSys["Window System<br/>(Linux: X11/Wayland)"]
    SoftVer["Software Version<br/>e.g., 3.0.7"]
    Log["Log File<br/>pot.log contents"]
    Additional["Additional Information"]
    
    Title --> Desc
    Desc --> Repro
    Repro --> Platform
    Platform --> SysVer
    SysVer --> WinSys
    WinSys --> SoftVer
    SoftVer --> Log
    Log --> Additional
```

**Required Fields:**
- **Description:** Clear explanation of the issue [ .github/ISSUE_TEMPLATE/bug.yml:16-19]()
- **Reproduction:** Step-by-step instructions to reproduce the behavior [ .github/ISSUE_TEMPLATE/bug.yml:22-25]()
- **Platform:** Windows, Linux, or macOS [ .github/ISSUE_TEMPLATE/bug.yml:28-34]()
- **System Version:** Specific OS version [ .github/ISSUE_TEMPLATE/bug.yml:37-40]()
- **Software Version:** Pot version number [ .github/ISSUE_TEMPLATE/bug.yml:49-52]()

**Sources:** [.github/ISSUE_TEMPLATE/bug.yml:1-60]()

#### Feature Request Template

When suggesting a feature (`.github/ISSUE_TEMPLATE/feature.yml`), provide:

**Required Fields:**
- **Description:** Clear explanation of the proposed feature [ .github/ISSUE_TEMPLATE/feature.yml:16-19]()
- **Application Scenario:** Why this feature is needed [ .github/ISSUE_TEMPLATE/feature.yml:22-25]()

**Sources:** [.github/ISSUE_TEMPLATE/feature.yml:1-30]()

### Code Contribution Workflow

```mermaid
graph TB
    Fork["Fork Repository"]
    Clone["Clone Fork"]
    Branch["Create Feature Branch"]
    Develop["Implement Changes"]
    Format["Format Code<br/>pnpm prettier"]
    Test["Test Locally<br/>pnpm tauri dev"]
    Commit["Commit Changes"]
    Push["Push to Fork"]
    PR["Create Pull Request"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Develop
    Develop --> Format
    Format --> Test
    Test --> Commit
    Commit --> Push
    Push --> PR
```

**Sources:** [README.md:418-459](), [README_EN.md:416-457]()

---

## Configuration & UI Implementation Example

When implementing new features (e.g., a translation service or a config page), contributors should follow the existing React component patterns.

### Translation Service Implementation
New services are typically implemented as a directory in `src/services/` containing:
- `index.jsx`: The core translation logic [src/services/translate/deepl/index.jsx:3-16]()
- `Config.jsx`: The configuration UI [src/services/translate/deepl/Config.jsx:17-160]()
- `info.js`: Service metadata

### Config Routing
The settings window uses `react-router-dom` for navigation. New pages should be registered in the route configuration.

```mermaid
graph TD
    subgraph "Navigation Flow"
        SB["SideBar.jsx"] -->|"navigate()"| R["routes/index.jsx"]
        R -->|"renders"| P["Page Component"]
    end

    subgraph "Code Entities"
        SB_C["src/window/Config/components/SideBar/index.jsx"]
        R_C["src/window/Config/routes/index.jsx"]
        H_C["src/window/Config/pages/Hotkey/index.jsx"]
    end

    SB --- SB_C
    R --- R_C
    P --- H_C
```

**Sources:** [src/window/Config/routes/index.jsx:12-49](), [src/window/Config/components/SideBar/index.jsx:24-121](), [src/window/Config/pages/Hotkey/index.jsx:48-185]()

---

## Debugging and Development Tools

### Browser DevTools

To enable browser developer tools in the Tauri application:
1. Run in development mode: `pnpm tauri dev`
2. The DevTools are automatically available in development builds.
3. Production builds disable context menus by default to prevent unwanted DevTools access [src/main.jsx:11-15]().

### Log Files

Application logs are stored in platform-specific locations. When reporting bugs, include relevant log file excerpts [ .github/ISSUE_TEMPLATE/bug.yml:54-57]().

**Sources:** [src/main.jsx:11-15](), [.github/ISSUE_TEMPLATE/bug.yml:54-57]()

---

## Platform-Specific Considerations

### Linux: Wayland vs X11
Linux development and testing should account for both display servers. The bug report template explicitly asks for this information [ .github/ISSUE_TEMPLATE/bug.yml:43-46]().

### macOS & Windows
- **macOS:** OS type is identified as `Darwin` in the codebase for hotkey handling [src/window/Config/pages/Hotkey/index.jsx:70]().
- **Windows:** Specific browser target `chrome105` is used for builds [vite.config.js:28]().

**Sources:** [src/window/Config/pages/Hotkey/index.jsx:70](), [vite.config.js:28](), [.github/ISSUE_TEMPLATE/bug.yml:43-46]()

---

