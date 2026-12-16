<!-- source: DeepWiki mcp.deepwiki.com · repo richards199999/Thinking-Claude · page 4 Development and Build Process · fetched 2026-11-19 -->

# Development and Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [extensions/chrome/package.json](extensions/chrome/package.json)
- [extensions/chrome/public/manifest.json](extensions/chrome/public/manifest.json)
- [extensions/chrome/scripts/check-version-sync.ts](extensions/chrome/scripts/check-version-sync.ts)
- [extensions/chrome/src/content/v3/features/thinking-block/styles.css](extensions/chrome/src/content/v3/features/thinking-block/styles.css)
- [extensions/chrome/src/styles/index.css](extensions/chrome/src/styles/index.css)
- [extensions/chrome/webpack/webpack.common.js](extensions/chrome/webpack/webpack.common.js)
- [package.json](package.json)

</details>



This document outlines the development environment, build configuration, and development workflow for the Thinking Claude Chrome extension. It covers the tools, scripts, and processes used to develop, test, and build the extension.

For information about the CI/CD pipeline that automates building, testing, and releasing the extension, see [CI/CD Pipeline](#4.1). For guidance on contributing to the project, see [Contributing to the Project](#4.2).

## Development Environment

The Thinking Claude Chrome extension is developed using modern web technologies and development tools:

- **TypeScript**: The codebase is written in TypeScript for type safety
- **React**: Used for building UI components
- **Tailwind CSS**: Used for styling with utility classes
- **Webpack**: Used for bundling the extension
- **ESLint & Prettier**: Used for code linting and formatting
- **Bun**: Used as the JavaScript runtime and package manager
- **Vitest**: Used for testing

### Setting Up the Development Environment

To set up the development environment:

1. Clone the repository
2. Install dependencies
3. Run development scripts

```bash
# Clone the repository
git clone https://github.com/richards199999/Thinking-Claude.git
cd Thinking-Claude

# Install dependencies
cd extensions/chrome
bun install

# Start development server
bun start
```

Sources: [extensions/chrome/package.json:6-20](), [package.json:3-9]()

## Project Structure

The Chrome extension follows a standard structure for browser extensions with specific organization for its source files.

```mermaid
graph TD
    subgraph "Project Root"
        Root["Root Directory"]
        Root --> ChromeExt["extensions/chrome/"]
        Root --> RootFiles["package.json, .gitignore, etc."]
    end
    
    subgraph "Chrome Extension"
        ChromeExt --> SrcDir["src/"]
        ChromeExt --> PublicDir["public/"]
        ChromeExt --> ConfigFiles["package.json, tsconfig.json, etc."]
        ChromeExt --> WebpackDir["webpack/"]
        ChromeExt --> ScriptsDir["scripts/"]
        
        SrcDir --> ContentDir["content/"]
        SrcDir --> BackgroundDir["background/"]
        SrcDir --> StylesDir["styles/"]
        
        PublicDir --> Manifest["manifest.json"]
        PublicDir --> Icons["icons/"]
        
        WebpackDir --> WebpackCommon["webpack.common.js"]
        WebpackDir --> WebpackDev["webpack.dev.js"]
        WebpackDir --> WebpackProd["webpack.prod.js"]
    end
```

Key directories and files:

- **src/**: Contains the source code of the extension
  - **background/**: Background script for the extension
  - **content/**: Content scripts injected into Claude.ai pages
  - **styles/**: CSS styles, including Tailwind CSS
- **public/**: Static assets and manifest.json
- **webpack/**: Webpack configuration files
- **scripts/**: Utility scripts for development

Sources: [extensions/chrome/webpack/webpack.common.js:10-72](), [extensions/chrome/package.json:1-80](), [extensions/chrome/public/manifest.json:1-30]()

## Build Configuration

The extension uses Webpack for bundling with separate configurations for development and production builds. The build process is configured to handle TypeScript, CSS with Tailwind, and copy static assets from the public directory.

### Webpack Configuration

The Webpack configuration is split into three files:

1. **webpack.common.js**: Common configuration shared between development and production
2. **webpack.dev.js**: Development-specific configuration
3. **webpack.prod.js**: Production-specific configuration

```mermaid
graph TD
    subgraph "Webpack Configuration"
        Common["webpack.common.js"]
        Dev["webpack.dev.js"]
        Prod["webpack.prod.js"]
        
        Dev --> Common
        Prod --> Common
    end
    
    subgraph "Build Process"
        TS["TypeScript Files"]
        CSS["CSS Files"]
        Static["Static Files (HTML, JSON, Images)"]
        
        TS --> TSLoader["ts-loader"]
        CSS --> PostCSS["PostCSS/Tailwind"]
        Static --> Copy["CopyPlugin"]
        
        TSLoader --> Bundle["Bundle Files"]
        PostCSS --> ExtractCSS["MiniCssExtractPlugin"]
        Copy --> StaticOutput["Copied Files"]
        
        ExtractCSS --> CSSOutput["CSS Output"]
        Bundle --> JSOutput["JS Output"]
        
        CSSOutput --> Dist["dist/"]
        JSOutput --> Dist
        StaticOutput --> Dist
    end
```

The build process:

1. Transpiles TypeScript files using ts-loader
2. Processes CSS with PostCSS and Tailwind
3. Extracts CSS using MiniCssExtractPlugin
4. Copies static assets from the public directory
5. Outputs all files to the dist directory

The entry points defined in webpack.common.js are:
- **background**: The background script for the extension
- **content**: The content script injected into Claude.ai pages

Sources: [extensions/chrome/webpack/webpack.common.js:10-72](), [extensions/chrome/package.json:6-20]()

## Build Scripts

The package.json file contains several scripts for building and development:

| Script | Description |
|--------|-------------|
| `build` | Builds the extension for production using webpack.prod.js |
| `watch` | Watches files for changes and rebuilds using webpack.dev.js |
| `start` | Starts the webpack dev server |
| `test` | Runs tests using Bun test |
| `test:watch` | Runs tests in watch mode |
| `lint` | Lints the code using ESLint |
| `lint:fix` | Lints and fixes code issues |
| `format` | Formats code using Prettier |
| `fix` | Runs format and lint:fix commands |
| `type-check` | Checks TypeScript types without emitting files |
| `check-version-sync` | Checks if versions in package.json and manifest.json are in sync |

Sources: [extensions/chrome/package.json:6-20]()

## Development Workflow

The typical development workflow involves the following steps:

```mermaid
flowchart TD
    Start["Start Development"] --> Install["Install Dependencies"]
    Install --> Code["Write Code"]
    Code --> CheckTypes["Type Check: bun type-check"]
    CheckTypes --> Lint["Lint: bun lint"]
    Lint --> Test["Test: bun test"]
    Test --> Build["Build: bun build"]
    Build --> Debug["Debug in Browser"]
    Debug --> |"Issues found"| Code
    Debug --> |"No issues"| Commit["Commit Changes"]
    Commit --> VersionCheck["Check Version Sync"]
    VersionCheck --> |"Versions match"| Push["Push to Repository"]
    VersionCheck --> |"Versions don't match"| UpdateVersion["Update Version"]
    UpdateVersion --> Commit
```

### Code Style and Quality

The project enforces code quality through several tools:

1. **ESLint**: Configured for TypeScript and React
2. **Prettier**: For consistent code formatting
3. **TypeScript**: For static type checking
4. **lint-staged**: Runs linters on staged files before commit
5. **Husky**: Sets up Git hooks for pre-commit checks

This ensures all code meets the project's quality standards before being committed.

Sources: [extensions/chrome/package.json:37-72](), [extensions/chrome/package.json:73-79]()

## Version Management

The project maintains version synchronization between package.json and manifest.json files to ensure consistency across the codebase.

### Version Check Script

The repository includes a script (`check-version-sync.ts`) that verifies if the versions in package.json and manifest.json are in sync:

```mermaid
flowchart TD
    Start["Start Script"] --> Read["Read package.json & manifest.json"]
    Read --> Compare["Compare Versions"]
    Compare --> |"Versions match"| Success["Success: Versions are in sync"]
    Compare --> |"Versions don't match"| Error["Error: Version mismatch"]
    Error --> Exit1["Exit with code 1"]
    Success --> Exit0["Exit with code 0"]
```

This script is part of the development workflow and helps prevent inconsistencies in version numbers across different files.

Sources: [extensions/chrome/scripts/check-version-sync.ts:1-57](), [extensions/chrome/package.json:20]()

## Style Processing

The extension uses a combination of Tailwind CSS and custom CSS for styling the UI components. The styles are organized as follows:

```mermaid
graph TD
    subgraph "Styles Organization"
        IndexCSS["src/styles/index.css"]
        GlobalCSS["src/styles/globals.css"]
        FeatureCSS["Feature-specific CSS"]
        
        IndexCSS --> GlobalCSS
        IndexCSS --> FeatureCSS
        
        GlobalCSS --> Tailwind["Tailwind Base Styles"]
        FeatureCSS --> ThinkingBlock["thinking-block/styles.css"]
    end
    
    subgraph "CSS Processing"
        StyleFiles["CSS Files"]
        StyleFiles --> PostCSS["PostCSS Processing"]
        PostCSS --> TailwindProcessing["Tailwind Processing"]
        TailwindProcessing --> FinalCSS["Final CSS"]
    end
```

The CSS is processed through PostCSS and Tailwind, then extracted into separate CSS files using MiniCssExtractPlugin during the build process.

Sources: [extensions/chrome/src/styles/index.css:1-4](), [extensions/chrome/src/content/v3/features/thinking-block/styles.css:1-196](), [extensions/chrome/webpack/webpack.common.js:31-43]()

## Ignored Files

The project's `.gitignore` file specifies which files and directories should not be included in version control:

| Category | Ignored Patterns |
|----------|------------------|
| Dependencies | node_modules/, .pnp/, .pnp.js, bun.lockb |
| Build output | dist/, build/, *.tsbuildinfo |
| Development | .DS_Store, .env files, IDE settings |
| Logs | npm-debug.log*, yarn-debug.log*, *.log |
| Extension artifacts | *.crx, *.pem, *.zip |

This ensures that only source code is tracked in version control, while build artifacts, dependencies, and environment-specific files are excluded.

Sources: [.gitignore:1-62]()

## Extension Dependencies

The extension relies on various dependencies for development and runtime:

### Runtime Dependencies

- React ecosystem: react, react-dom
- Radix UI components: for accessible UI elements
- Styling utilities: class-variance-authority, clsx, tailwind-merge

### Development Dependencies

- TypeScript and type definitions
- Testing tools: vitest
- Bundling tools: webpack and related plugins
- Linting and formatting: eslint, prettier
- CSS processing: postcss, tailwindcss

These dependencies are managed through npm/bun and defined in the package.json file.

Sources: [extensions/chrome/package.json:22-72]()

## Summary

The development and build process for the Thinking Claude Chrome extension is set up with modern web development tools and best practices. The workflow is structured to ensure code quality through linting, formatting, and type checking. The build process is configured with Webpack to handle TypeScript, CSS processing, and static asset management. Version management ensures consistency across the codebase.

This setup enables efficient development, testing, and building of the Chrome extension, while maintaining high code quality standards.

---

