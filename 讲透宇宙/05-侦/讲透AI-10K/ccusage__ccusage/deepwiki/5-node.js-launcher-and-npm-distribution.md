<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 5 Node.js Launcher and npm Distribution · fetched 2026-11-19 -->

# Node.js Launcher and npm Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ccusage/package.json](apps/ccusage/package.json)
- [docs/package.json](docs/package.json)
- [package.json](package.json)
- [packages/ccusage-darwin-arm64/package.json](packages/ccusage-darwin-arm64/package.json)
- [packages/ccusage-darwin-x64/package.json](packages/ccusage-darwin-x64/package.json)
- [packages/ccusage-linux-arm64/package.json](packages/ccusage-linux-arm64/package.json)
- [packages/ccusage-linux-x64/package.json](packages/ccusage-linux-x64/package.json)
- [packages/ccusage-win32-arm64/package.json](packages/ccusage-win32-arm64/package.json)
- [packages/ccusage-win32-x64/package.json](packages/ccusage-win32-x64/package.json)

</details>



The `ccusage` tool is implemented in Rust for performance and portability, but it is distributed primarily via npm to provide a seamless installation experience for developers using `npx` or `pnpm`. This distribution strategy involves a "launcher" package and six platform-specific "native" packages containing the compiled Rust binaries.

### Distribution Architecture

The system uses a parent-child package relationship. The main `ccusage` package acts as a thin wrapper that detects the user's operating system and architecture, then delegates execution to the appropriate native binary. The main package lists all platform-specific packages as `optionalDependencies` [apps/ccusage/package.json:32-39](), allowing package managers to install only the one matching the current system.

Title: Distribution Flow
```mermaid
graph TD
    subgraph "apps/ccusage [Main Package]"
        CLI["src/cli.js (Launcher)"]
    end

    subgraph "packages/* (Native Packages)"
        D_A64["@ccusage/ccusage-darwin-arm64"]
        D_X64["@ccusage/ccusage-darwin-x64"]
        L_A64["@ccusage/ccusage-linux-arm64"]
        L_X64["@ccusage/ccusage-linux-x64"]
        W_A64["@ccusage/ccusage-win32-arm64"]
        W_X64["@ccusage/ccusage-win32-x64"]
    end

    CLI -- "1. Detect Platform" --> Resolve["resolveNativeBinary()"]
    Resolve -- "2. Load Binary" --> D_A64
    Resolve -- "2. Load Binary" --> L_X64
    Resolve -- "..." --> W_X64
    CLI -- "3. Execute" --> Spawn["spawn(native_binary)"]
```

**Sources:**
- [apps/ccusage/src/cli.js:24-55]() (Platform detection logic)
- [apps/ccusage/src/cli.js:69-84]() (`resolveNativeBinary` implementation)
- [apps/ccusage/package.json:32-39]() (Optional dependencies list)

---

### Platform-Specific Packages

The Rust binary is compiled for six distinct targets. Each target is published as its own npm package with specific `os` and `cpu` fields in its `package.json` to ensure that package managers only download the binary relevant to the host machine [packages/ccusage-darwin-arm64/package.json:14-19]().

| Package Name | OS | Architecture | Binary Path |
|--------------|----|--------------|-------------|
| `@ccusage/ccusage-darwin-arm64` | `darwin` | `arm64` | `bin/ccusage` |
| `@ccusage/ccusage-darwin-x64` | `darwin` | `x64` | `bin/ccusage` |
| `@ccusage/ccusage-linux-arm64` | `linux` | `arm64` | `bin/ccusage` |
| `@ccusage/ccusage-linux-x64` | `linux` | `x64` | `bin/ccusage` |
| `@ccusage/ccusage-win32-arm64` | `win32` | `arm64` | `bin/ccusage.exe` |
| `@ccusage/ccusage-win32-x64` | `win32` | `x64` | `bin/ccusage.exe` |

Each native package includes a `prepack` script that runs `verify-native-package.nu` to ensure the binary exists and is correctly formatted before publication [packages/ccusage-linux-arm64/package.json:25-25](). Linux binaries are specifically noted as "static" in their descriptions to imply compatibility across different distributions [packages/ccusage-linux-x64/package.json:4-4]().

For details, see [Platform-Specific Packages](#5.1).

**Sources:**
- [packages/ccusage-darwin-arm64/package.json:14-19]() (Target constraints)
- [packages/ccusage-linux-x64/package.json:11-13]() (Linux binary file list)
- [packages/ccusage-win32-x64/package.json:12-12]() (Windows exe suffix)
- [packages/ccusage-linux-arm64/package.json:25-25]() (Prepack verification script)
- [packages/ccusage-linux-x64/package.json:4-4]() (Static binary description)

---

### Node Launcher (cli.js)

The `apps/ccusage/src/cli.js` file is the entry point for the npm distribution [apps/ccusage/package.json:17-19](). Its primary responsibility is to bridge the Node.js environment to the native Rust execution.

Title: Launcher Execution Logic
```mermaid
flowchart TD
    START["runCli(process.argv)"] --> RESOLVE["resolveCliRuntime()"]
    RESOLVE --> PKG_NAME["getNativePackageName()"]
    PKG_NAME --> FIND["require.resolve(native_path)"]
    
    FIND -- "Found" --> CHMOD["ensureNativeBinaryExecutable()"]
    FIND -- "Not Found" --> ERROR["Print Error: Reinstall ccusage"]
    
    CHMOD -- "Unix: chmod +x" --> SPAWN["createNativeSpawner()"]
    CHMOD -- "Windows: Skip" --> SPAWN
    
    SPAWN --> EXIT["process.exit(status)"]
```

Key behaviors of the launcher include:
- **Binary Resolution**: Uses `require.resolve` to find the path to the native binary within `node_modules` [apps/ccusage/src/cli.js:72-80]().
- **Permission Management**: Automatically applies `chmod +x` to the binary on Unix-like systems if it lacks executable bits [apps/ccusage/src/cli.js:120-140]().
- **Signal Forwarding**: Correctly handles process signals (like `SIGINT`) by killing the parent process with the same signal received by the child [apps/ccusage/src/cli.js:207-210]().

For details, see [Node Launcher (cli.js)](#5.2).

**Sources:**
- [apps/ccusage/src/cli.js:120-140]() (`ensureNativeBinaryExecutable` implementation)
- [apps/ccusage/src/cli.js:187-212]() (`runCli` main loop)
- [apps/ccusage/src/cli.test.ts:10-35]() (Resolution tests)
- [apps/ccusage/src/cli.test.ts:65-81]() (Chmod repair tests)

---

