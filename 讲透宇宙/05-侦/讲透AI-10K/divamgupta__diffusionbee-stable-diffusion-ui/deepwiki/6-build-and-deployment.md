<!-- source: DeepWiki mcp.deepwiki.com · repo divamgupta/diffusionbee-stable-diffusion-ui · page 6 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backends/model_converter/.gitignore](backends/model_converter/.gitignore)
- [backends/model_converter/constants.py](backends/model_converter/constants.py)
- [electron_app/.gitignore](electron_app/.gitignore)
- [electron_app/package-lock.json](electron_app/package-lock.json)
- [electron_app/package.json](electron_app/package.json)
- [electron_app/vue.config.js](electron_app/vue.config.js)
- [package-lock.json](package-lock.json)

</details>



This document explains the build system and deployment process for DiffusionBee, including how to build the application for different platforms, configure build parameters, and package the application for distribution.

## Overview

DiffusionBee uses Electron as its application framework, Vue.js for the frontend UI, and includes a Python backend for Stable Diffusion functionality. The build system leverages `electron-builder` to package the application for macOS and Windows platforms.

```mermaid
flowchart TD
    subgraph "Build System Architecture"
        A["Vue CLI"] --> B["Vue.js Frontend"]
        B --> C["Electron Application"]
        D["Python Backend"] --> E["Backend Build"]
        E --> F["Packaged Resources"]
        F --> C
        C --> G["electron-builder"]
        G --> H["Platform-specific Packages"]
        H --> I["macOS .dmg"]
        H --> J["Windows .exe"]
    end
```

Sources: [electron_app/package.json:1-90](), [electron_app/vue.config.js:1-62]()

## Build Dependencies

DiffusionBee requires the following key dependencies for building:

| Dependency | Purpose | Version |
|------------|---------|---------|
| Vue.js | Frontend UI framework | ^2.6.14 |
| Electron | Desktop application framework | ^13.6.9 |
| electron-builder | Packaging tool | ^23.3.3 |
| Vue CLI | Build toolchain | ~5.0.0 |
| electron-notarize | macOS notarization | ^1.2.1 |

The full list of dependencies includes numerous Vue components and supporting libraries for functionality like charting, UI components, and utilities.

Sources: [electron_app/package.json:21-52](), [electron_app/package.json:53-67]()

## Build Configuration

The build configuration is primarily defined in two files:

1. `package.json` - Contains basic application metadata and dependencies
2. `vue.config.js` - Contains Electron-specific build settings

The build can be customized using an optional `build_config.json` file, which can specify parameters like minimum OS version and build name.

```mermaid
flowchart TD
    A["build_config.json"] --> B["vue.config.js"]
    B --> C["electron-builder"]
    D["package.json"] --> C
    E["Environment Variables"] --> B
    E --> |"BACKEND_BUILD_PATH"| F["Python Backend Location"]
    E --> |"BUILD_ARCH"| G["Target Architecture"]
    C --> H["Application Package"]
```

Sources: [electron_app/vue.config.js:1-7](), [electron_app/package.json:1-10]()

## Build Scripts

The following npm scripts are available for the build process:

| Script | Purpose |
|--------|---------|
| `serve` | Run development server for Vue app |
| `build` | Build production Vue app |
| `electron:build` | Build production Electron app |
| `electron:serve` | Run Electron app in development mode |

To build the application, the standard command would be:

```
npm run electron:build
```

Sources: [electron_app/package.json:9-19]()

## Platform-Specific Build Configuration

### macOS Build Configuration

The macOS build is configured with the following settings:

- Icon: `build/Icon-1024.png`
- Hardened runtime enabled (for security)
- Entitlements for macOS permissions
- Minimum macOS version (default: 12.6.0 if not specified in `build_config.json`)
- Architecture: Determined by `BUILD_ARCH` environment variable (arm64 or x64)
- Output format: DMG installer

The build is also configured for Apple's notarization process through the `afterSign` hook which points to `afterSignHook.js`.

Sources: [electron_app/vue.config.js:30-46]()

### Windows Build Configuration

The Windows build is configured with:

- Icon: `build/Icon-1024.png`
- Target: NSIS installer
- Architecture: Based on the current architecture (`process.arch`)

Sources: [electron_app/vue.config.js:48-56]()

## Backend Integration

The Python backend is packaged as part of the build process. The backend build path is specified through the `BACKEND_BUILD_PATH` environment variable and is copied to the `core` directory in the application's resources.

```mermaid
sequenceDiagram
    participant F as "Frontend Build"
    participant B as "Backend Build"
    participant E as "electron-builder"
    participant P as "Final Package"
    
    F->>F: Build Vue.js frontend
    B->>B: Build Python backend
    F->>E: Pass frontend assets
    B->>E: Pass backend from BACKEND_BUILD_PATH
    E->>E: Package application
    E->>E: Add backend to extraResources/core
    E->>P: Create platform-specific package
```

Sources: [electron_app/vue.config.js:22-28]()

## Build Process

The complete build process follows these steps:

1. Prepare the environment variables (`BACKEND_BUILD_PATH`, `BUILD_ARCH`)
2. Optionally create a `build_config.json` with custom settings
3. Build the Python backend separately
4. Run `npm run electron:build` to:
   - Build the Vue.js frontend
   - Package everything with electron-builder
   - Include the backend from the specified path
   - Create platform-specific installers

The output will be a `.dmg` file for macOS or an NSIS installer for Windows, located in the `dist_electron` directory.

Sources: [electron_app/package.json:15-16](), [electron_app/vue.config.js:11-61](), [electron_app/.gitignore:5-6]()

## Artifacts and Outputs

Build artifacts that aren't included in version control:

- `dist_electron/` - Contains the final packaged application
- `dist/` - Contains the built Vue.js application
- `build_config.json` - Custom build configuration

The final output filename is determined by the pattern:

```
DiffusionBee[build_name]-[version].[ext]
```

Where `[build_name]` is an optional suffix from `build_config.json`, `[version]` is from `package.json`, and `[ext]` is the platform-specific extension (e.g., `dmg` for macOS).

Sources: [electron_app/vue.config.js:19](), [electron_app/.gitignore:1-30](), [electron_app/package.json:1-5]()

## Release and Deployment

The application is designed to be distributed through the website specified in the package.json: https://diffusionbee.com

Once built, the application packaging includes:

1. The Vue.js frontend
2. The Electron application wrapper
3. The Python backend and all its dependencies
4. Required models and resources

For macOS, the application is signed and notarized using Apple's process to ensure it can be run without security warnings.

Sources: [electron_app/package.json:4-5](), [electron_app/vue.config.js:21-22]()

---

