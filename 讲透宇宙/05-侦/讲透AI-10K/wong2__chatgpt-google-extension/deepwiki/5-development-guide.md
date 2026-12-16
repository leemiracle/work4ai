<!-- source: DeepWiki mcp.deepwiki.com · repo wong2/chatgpt-google-extension · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.mjs](build.mjs)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This guide provides information for developers who want to understand, modify, or contribute to the ChatGPT for Google extension. It covers setting up a development environment, understanding the build system, following code style guidelines, and ensuring cross-browser compatibility.

For information about the extension's architecture, see [Extension Architecture](#2), or for details about the provider system, see [Provider System](#3).

## Development Environment Setup

### Prerequisites

To develop for the ChatGPT for Google extension, you'll need the following tools:

- Node.js (v14 or higher)
- npm (v6 or higher)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/wong2/chatgpt-google-extension.git
   cd chatgpt-google-extension
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create a `.env` file (optional, for custom environment variables)

4. Start developing:
   ```bash
   npm run watch
   ```

This will watch for changes and automatically rebuild the extension.

Sources: [package.json:1-64]()

## Project Structure

```mermaid
graph TD
    subgraph "Source Code Structure"
        src["src/"]
        content["content-script/"]
        background["background/"]
        options["options/"]
        popup["popup/"]
        locales["_locales/"]
        
        src --> content
        src --> background
        src --> options
        src --> popup
        src --> locales
    end
    
    subgraph "Build Outputs"
        build["build/"]
        chromium["chromium/"]
        firefox["firefox/"]
        
        build --> chromium
        build --> firefox
    end
    
    src -.-> build
```

The codebase follows a structure typical for browser extensions:

| Directory | Purpose |
|-----------|---------|
| `src/content-script/` | Code that runs on search engine pages |
| `src/background/` | Background service worker code |
| `src/options/` | Extension settings page |
| `src/popup/` | Extension popup UI |
| `src/_locales/` | Internationalization files |
| `build/` | Output directory for built files |

Sources: [build.mjs:12-16](), [build.mjs:74-86]()

## Build System

The extension uses a custom build system powered by esbuild to create optimized bundles for different browser targets.

### Build Process

```mermaid
flowchart TD
    sources["Source Files (.tsx, .ts, .css)"]
    esbuild["esbuild"]
    tailwind["TailwindCSS"]
    autopref["Autoprefixer"]
    buildDir["build/ Directory"]
    chromium["build/chromium/"]
    firefox["build/firefox/"]
    zipChr["chromium.zip"]
    zipFF["firefox.zip"]
    
    sources --> esbuild
    esbuild --> |"Processes"| buildDir
    tailwind --> |"Processes CSS"| esbuild
    autopref --> |"Processes CSS"| esbuild
    buildDir --> |"Copy Files"| chromium
    buildDir --> |"Copy Files"| firefox
    chromium --> |"Zip"| zipChr
    firefox --> |"Zip"| zipFF
```

The build process:

1. Deletes previous build outputs
2. Bundles and processes JavaScript/TypeScript using esbuild
3. Processes CSS with TailwindCSS and Autoprefixer
4. Creates separate builds for Chromium and Firefox
5. Packages each build into a zip file

### Entry Points

The main entry points that get built:

- `src/content-script/index.tsx`
- `src/background/index.ts`
- `src/options/index.tsx`
- `src/popup/index.tsx`

### Build Configuration

The build configuration optimizes the extension with:

- Tree shaking to eliminate unused code
- Minification for smaller files
- Automatic JSX transformation
- Environment variable handling
- CSS processing with TailwindCSS

### Build Commands

| Command | Purpose |
|---------|---------|
| `npm run build` | Build the extension for production |
| `npm run watch` | Watch for changes and rebuild automatically |

Sources: [build.mjs:18-49](), [build.mjs:70-107](), [package.json:4-10]()

## Code Style and Linting

The project enforces consistent code style through ESLint and Prettier.

### Linting Setup

ESLint is configured with TypeScript support and rules for React/Preact components. The project uses:

- TypeScript-specific linting (`@typescript-eslint/eslint-plugin`)
- React linting rules (`eslint-plugin-react`)
- React Hooks rules (`eslint-plugin-react-hooks`)
- Prettier integration (`eslint-config-prettier`)

### Code Style Guidelines

- The project uses Prettier for consistent formatting
- Imports are automatically organized using `prettier-plugin-organize-imports`
- Git hooks (using Husky) run linting checks before commits

### Linting Commands

| Command | Purpose |
|---------|---------|
| `npm run lint` | Check for linting issues |
| `npm run lint:fix` | Fix linting issues automatically |

Sources: [package.json:6-7](), [package.json:29-53](), [package.json:58-63]()

## Cross-Browser Compatibility

The extension supports both Chromium-based browsers and Firefox, which require different manifest versions and potentially different APIs.

```mermaid
graph TD
    subgraph "Browser Compatibility"
        code["Common Codebase"]
        polyfill["WebExtension Polyfill"]
        manifestV3["manifest.json (V3)"]
        manifestV2["manifest.v2.json (V2)"]
        chrBuild["Chromium Build"]
        ffBuild["Firefox Build"]
        
        code --> chrBuild
        code --> ffBuild
        polyfill --> |"API compatibility"| code
        manifestV3 --> chrBuild
        manifestV2 --> ffBuild
    end
```

### Manifest Versions

The extension maintains two manifest files:
- `src/manifest.json` - Manifest V3 for Chromium-based browsers
- `src/manifest.v2.json` - Manifest V2 for Firefox

The build process automatically uses the appropriate manifest for each target.

### Browser API Compatibility

The project uses the `webextension-polyfill` package to provide a consistent API across browsers. This allows the codebase to use the Promise-based WebExtension API regardless of the browser's native support.

### Building for Different Browsers

The build process creates separate directories for each target browser:

- `build/chromium/` - Contains the build for Chromium-based browsers
- `build/firefox/` - Contains the build for Firefox

Each directory includes the appropriate manifest and any browser-specific modifications.

Sources: [build.mjs:88-103](), [package.json:56]()

## Technology Stack

The extension is built using a modern JavaScript/TypeScript stack:

```mermaid
graph TD
    subgraph "Frontend Stack"
        preact["Preact/React"]
        geistUI["@geist-ui/core"]
        reactMarkdown["react-markdown"]
        tailwind["TailwindCSS"]
    end
    
    subgraph "Build Tools"
        esbuild["esbuild"]
        postcss["PostCSS"]
        typescript["TypeScript"]
    end
    
    subgraph "External Services"
        openAI["OpenAI API"]
        chatGPT["ChatGPT Web"]
    end
    
    preact --> |"UI Components"| extension
    geistUI --> |"UI Framework"| extension
    reactMarkdown --> |"Markdown Rendering"| extension
    tailwind --> |"Styling"| extension
    
    typescript --> |"Type Safety"| extension
    esbuild --> |"Build Process"| extension
    postcss --> |"CSS Processing"| extension
    
    extension["ChatGPT Extension"] --> |"Communicates with"| openAI
    extension --> |"Communicates with"| chatGPT
```

### Core Libraries

- **UI Framework**: Preact with React compatibility
- **UI Components**: Geist UI
- **Styling**: TailwindCSS
- **Content Rendering**: React Markdown with syntax highlighting

### Key Dependencies

| Dependency | Purpose |
|------------|---------|
| `preact` | Lightweight alternative to React for UI components |
| `@geist-ui/core` | UI component library |
| `eventsource-parser` | Parse server-sent events from APIs |
| `react-markdown` | Render markdown content |
| `swr` | Data fetching and caching |
| `webextension-polyfill` | Browser API compatibility layer |

Sources: [package.json:11-27]()

## Debugging Tips

### Loading an Unpacked Extension

1. Build the extension: `npm run build`
2. Open your browser's extension page:
   - Chrome: `chrome://extensions`
   - Edge: `edge://extensions`
   - Firefox: `about:debugging#/runtime/this-firefox`
3. Enable "Developer mode"
4. Load the extension:
   - For Chromium browsers: Load unpacked → select `build/chromium`
   - For Firefox: Load Temporary Add-on → select `build/firefox/manifest.json`

### Common Issues

- **Build errors**: Make sure all dependencies are installed with `npm install`
- **Manifest errors**: Check for syntax errors in the manifest files
- **Browser API issues**: Ensure compatibility differences are handled properly
- **Content script not injecting**: Check the URL patterns in the manifest

## Contributing to the Project

### Making Changes

1. Create a feature branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Ensure linting passes: `npm run lint`
4. Build and test: `npm run build`
5. Load the extension locally and verify your changes
6. Commit your changes using conventional commit messages

### Pull Request Process

1. Push your changes to your fork of the repository
2. Create a pull request to the main repository
3. Describe your changes and their purpose
4. Wait for code review and address any feedback

The project uses Husky to run linting checks on commit, which helps maintain code quality.

Sources: [package.json:8](), [package.json:58-63]()

---

