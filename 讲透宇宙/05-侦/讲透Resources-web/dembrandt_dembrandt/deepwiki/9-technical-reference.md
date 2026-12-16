<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 9 Technical Reference · fetched 2026-11-16 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides technical specifications for the Dembrandt project, including dependency information, configuration files, runtime requirements, and licensing. This reference is intended for developers who need to understand the project's technical foundation, dependency management, or build/distribution configuration.

For information about setting up a development environment and contributing code, see [Development Guide](#6). For dependency installation troubleshooting, see [Troubleshooting](#8).

---

## Project Metadata

Dembrandt is distributed as an npm package with the following specifications:

| Property | Value |
|----------|-------|
| Package Name | `dembrandt` |
| Current Version | `0.4.0` |
| Package Type | ES Module (`"type": "module"`) |
| Entry Point | `index.js` |
| Binary Command | `dembrandt` |
| License | MIT |
| Repository | `https://github.com/thevangelist/dembrandt.git` |
| Homepage | `https://dembrandt.com` |
| Author | thevangelist <info@esajuhana.com> |

**Sources:** [package.json:1-49]()

---

## Core Dependencies

Dembrandt relies on five primary dependencies, each serving a specific architectural role:

### Browser Automation

| Package | Version | Purpose |
|---------|---------|---------|
| `playwright-core` | ^1.57.0 | Provides browser automation API without bundled browser binaries |
| `@playwright/browser-chromium` | ^1.57.0 | Chromium browser binary for Playwright automation |

**Sources:** [package.json:39-45]()

### Command-Line Interface

| Package | Version | Purpose |
|---------|---------|---------|
| `commander` | ^11.1.0 | CLI framework for argument parsing and command definition |

**Sources:** [package.json:42]()

### Terminal User Interface

| Package | Version | Purpose |
|---------|---------|---------|
| `chalk` | ^5.3.0 | Terminal string styling with color and formatting |
| `ora` | ^7.0.1 | Terminal spinners and progress indicators |

**Sources:** [package.json:41-43]()

---

## Dependency Architecture

### Core Dependency Relationships

```mermaid
graph TB
    subgraph "Dembrandt Core Files"
        indexjs["index.js<br/>(CLI Orchestrator)"]
        extractorsjs["lib/extractors.js<br/>(Extraction Engine)"]
        displayjs["lib/display.js<br/>(Display Layer)"]
    end
    
    subgraph "Direct Dependencies"
        commander["commander@11.1.0<br/>(CLI Framework)"]
        pwcore["playwright-core@1.57.0<br/>(Browser API)"]
        pwbrowser["@playwright/browser-chromium@1.57.0<br/>(Browser Binary)"]
        chalk["chalk@5.3.0<br/>(Terminal Styling)"]
        ora["ora@7.0.1<br/>(Progress Spinners)"]
    end
    
    subgraph "Ora Sub-Dependencies"
        cliCursor["cli-cursor@4.0.0"]
        logSymbols["log-symbols@5.1.0"]
        stripAnsi["strip-ansi@7.1.0"]
        stringWidth["string-width@6.1.0"]
    end
    
    indexjs -->|"Argument Parsing"| commander
    indexjs -->|"Browser Launch"| pwcore
    indexjs -->|"Progress Feedback"| ora
    
    extractorsjs -->|"Page Automation"| pwcore
    
    displayjs -->|"Color Output"| chalk
    displayjs -->|"Status Updates"| ora
    
    pwcore -->|"Uses Browser"| pwbrowser
    
    ora -->|"Depends on"| cliCursor
    ora -->|"Depends on"| logSymbols
    ora -->|"Depends on"| stripAnsi
    ora -->|"Depends on"| stringWidth
    ora -->|"Depends on"| chalk
```

**Sources:** [package.json:39-45](), [package-lock.json:1-428]()

---

## Complete Dependency Tree

The following table lists all dependencies including transitive dependencies:

| Package | Version | Type | License | Purpose |
|---------|---------|------|---------|---------|
| `@playwright/browser-chromium` | 1.57.0 | Direct | Apache-2.0 | Chromium browser binary |
| `playwright-core` | 1.57.0 | Direct | Apache-2.0 | Browser automation core |
| `commander` | 11.1.0 | Direct | MIT | CLI argument parsing |
| `chalk` | 5.6.2 | Direct | MIT | Terminal color styling |
| `ora` | 7.0.1 | Direct | MIT | Terminal spinners |
| `cli-cursor` | 4.0.0 | Transitive | MIT | Cursor visibility control |
| `cli-spinners` | 2.9.2 | Transitive | MIT | Spinner animation definitions |
| `log-symbols` | 5.1.0 | Transitive | MIT | Cross-platform log symbols |
| `strip-ansi` | 7.1.2 | Transitive | MIT | Remove ANSI escape codes |
| `string-width` | 6.1.0 | Transitive | MIT | Calculate string width |
| `is-interactive` | 2.0.0 | Transitive | MIT | Detect interactive terminal |
| `is-unicode-supported` | 1.3.0 | Transitive | MIT | Check Unicode support |
| `stdin-discarder` | 0.1.0 | Transitive | MIT | Discard stdin input |
| `ansi-regex` | 6.2.2 | Transitive | MIT | ANSI escape code regex |
| `restore-cursor` | 4.0.0 | Transitive | MIT | Restore cursor position |
| `onetime` | 5.1.2 | Transitive | MIT | Run function once |
| `mimic-fn` | 2.1.0 | Transitive | MIT | Copy function properties |
| `signal-exit` | 3.0.7 | Transitive | ISC | Handle process exit |
| `eastasianwidth` | 0.2.0 | Transitive | MIT | East Asian character width |
| `emoji-regex` | 10.6.0 | Transitive | MIT | Emoji detection regex |
| `bl` | 5.1.0 | Transitive | MIT | Buffer list abstraction |
| `buffer` | 6.0.3 | Transitive | MIT | Node.js Buffer API |
| `base64-js` | 1.5.1 | Transitive | MIT | Base64 encoding/decoding |
| `ieee754` | 1.2.1 | Transitive | BSD-3-Clause | IEEE754 floating point |
| `readable-stream` | 3.6.2 | Transitive | MIT | Stream implementation |
| `inherits` | 2.0.4 | Transitive | ISC | Prototype inheritance |
| `string_decoder` | 1.3.0 | Transitive | MIT | String decoder for buffers |
| `safe-buffer` | 5.2.1 | Transitive | MIT | Safer Buffer API |
| `util-deprecate` | 1.0.2 | Transitive | MIT | Deprecation utility |
| `fsevents` | 2.3.2 | Optional | MIT | macOS file system events |

**Sources:** [package-lock.json:1-428]()

---

## Package Configuration Structure

### NPM Package Manifest

```mermaid
graph LR
    subgraph "package.json Structure"
        pkgJson["package.json"]
        
        metadata["Metadata<br/>name, version, description<br/>author, license"]
        entrypoints["Entry Points<br/>main: index.js<br/>bin: dembrandt"]
        files["Published Files<br/>index.js<br/>lib/"]
        deps["Dependencies<br/>5 direct dependencies"]
        scripts["NPM Scripts<br/>start, brand-challenge<br/>install-browser"]
        engines["Runtime Requirements<br/>node: >=18.0.0"]
        
        pkgJson --> metadata
        pkgJson --> entrypoints
        pkgJson --> files
        pkgJson --> deps
        pkgJson --> scripts
        pkgJson --> engines
    end
```

**Sources:** [package.json:1-49]()

### Published Files

The npm package includes only the following files (as specified in the `files` field):

- `index.js` - CLI entry point and orchestration logic
- `lib/` - Directory containing all library modules
  - `lib/extractors.js` - Core extraction functions
  - `lib/display.js` - Terminal output formatting

This minimal file set ensures the published package contains only runtime-necessary code, excluding development files like tests, documentation sources, and CI configuration.

**Sources:** [package.json:10-13]()

---

## NPM Scripts

The following scripts are defined in [package.json:14-18]():

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `node index.js` | Execute the CLI tool directly |
| `brand-challenge` | `node run-no-login-challenge.mjs` | Run brand extraction challenge suite (fails if any test fails) |
| `brand-challenge:report` | `node run-no-login-challenge.mjs \|\| true` | Run challenge suite and always exit 0 (for reporting) |
| `install-browser` | `npx playwright install chromium \|\| echo 'Playwright browser installation failed...'` | Install Chromium browser with error handling |

**Usage:**
```bash
npm start -- <url> [options]
npm run brand-challenge
npm run install-browser
```

**Sources:** [package.json:14-18]()

---

## Runtime Requirements

### Node.js Version

Dembrandt requires **Node.js 18.0.0 or higher**. This requirement is enforced by the `engines` field in [package.json:46-48]().

The Node.js 18+ requirement is driven by:
- ES Module support with top-level `await`
- Modern JavaScript features used in the codebase
- Playwright's Node.js compatibility requirements
- Dependency requirements (e.g., `ora` requires Node >=16)

### Browser Binary

Dembrandt requires the Chromium browser binary, which is provided by `@playwright/browser-chromium`. The browser is automatically installed when the package is installed via npm, or can be manually installed using:

```bash
npm run install-browser
```

The `install-browser` script includes error handling for systems that may require manual dependency installation (e.g., Linux systems needing system libraries).

**Sources:** [package.json:40](), [package.json:18]()

---

## Module System

Dembrandt uses **ES Modules** (ESM) as specified by `"type": "module"` in [package.json:6](). This means:

- All `.js` files are treated as ES Modules
- `import`/`export` syntax is used instead of `require()`/`module.exports`
- Top-level `await` is supported
- File extensions are required in import statements (e.g., `import { something } from './file.js'`)

All dependencies are also ESM-compatible, with `chalk` and `ora` specifically requiring ESM (they are "pure ESM" packages that do not support CommonJS).

**Sources:** [package.json:6]()

---

## Binary Command Configuration

The package is configured to install a global binary command `dembrandt` that maps to `./index.js`:

```json
"bin": {
  "dembrandt": "./index.js"
}
```

When the package is installed globally (`npm install -g dembrandt`) or run via `npx dembrandt`, the system executes `index.js`, which has a shebang line (`#!/usr/bin/env node`) to ensure it runs with Node.js.

**Sources:** [package.json:7-9]()

---

## Keywords and Discoverability

The package is tagged with the following keywords for npm search discoverability:

- `design-tokens`
- `design-system`
- `branding`
- `web-scraping`
- `cli`
- `playwright`
- `extraction`

These keywords reflect the tool's primary use cases and technical implementation.

**Sources:** [package.json:20-28]()

---

## Repository and Issue Tracking

| Resource | URL |
|----------|-----|
| Source Repository | `https://github.com/thevangelist/dembrandt.git` |
| Issue Tracker | `https://github.com/thevangelist/dembrandt/issues` |
| Project Homepage | `https://dembrandt.com` |

**Sources:** [package.json:29-36]()

---

## Version History

### Version 0.4.0 (Current)

The current version is `0.4.0` as specified in [package.json:3]().

**Note:** The lockfile at [package-lock.json:3]() shows version `0.3.0`, indicating it may not have been updated during the 0.4.0 release. The canonical version is in `package.json`.

### Dependency Version History

The package-lock.json shows that the project previously used `playwright@^1.40.0` (as seen in the lockfile's `requires` field), but has since upgraded to `playwright-core@^1.57.0` with a separate browser binary package (`@playwright/browser-chromium@^1.57.0`). This change likely improved installation reliability by decoupling the browser binary from the core library.

**Sources:** [package.json:3](), [package-lock.json:3](), [package-lock.json:16](), [package.json:40-44]()

---

## License Information

### MIT License

Dembrandt is licensed under the **MIT License**, as specified in [package.json:38]() and detailed in [LICENSE:1-22]().

**Copyright:** (c) 2025 thevangelist

**Key Terms:**
- **Permission Granted:** Use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software
- **Conditions:** Copyright notice and permission notice must be included in all copies or substantial portions
- **Warranty:** Provided "as is" without warranty of any kind
- **Liability:** Authors not liable for any claims, damages, or other liability

### Full License Text

```
MIT License

Copyright (c) 2025 thevangelist

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Sources:** [LICENSE:1-22](), [package.json:38]()

---

## Dependency Licenses

All dependencies are licensed under permissive open-source licenses:

| License Type | Packages |
|--------------|----------|
| MIT | 28 packages (majority) |
| Apache-2.0 | 2 packages (playwright-core, @playwright/browser-chromium) |
| ISC | 2 packages (inherits, signal-exit) |
| BSD-3-Clause | 1 package (ieee754) |

All licenses are compatible with commercial use and redistribution.

**Sources:** [package-lock.json:1-428]()

---

