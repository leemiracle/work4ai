<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/playground · page 4 Build System and Dependencies · fetched 2026-11-19 -->

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope
This document explains the build system and dependencies used in the TensorFlow Playground project. It covers how source code is compiled, bundled, and prepared for distribution, as well as the third-party libraries and tools used in the project. For information about the overall code structure, see [Code Structure](#5.2). For setup instructions and development workflows, see [Setup and Development](#5.1).

## Build System Overview

The TensorFlow Playground uses a Node.js-based build system with npm scripts to transform TypeScript source files, CSS styles, and HTML assets into a distributable web application. The build system is designed to be simple yet effective, supporting both development and production workflows.

```mermaid
flowchart TD
    subgraph "Source Files"
        TS["TypeScript Files"]
        CSS["styles.css"]
        HTML["index.html"]
        Assets["Static Assets\n(analytics.js)"]
    end
    
    subgraph "Build Process"
        Browserify["Browserify + Tsify"]
        Uglify["UglifyJS"]
        Concat["Concat"]
        Copy["Copyfiles"]
    end
    
    subgraph "Distribution Files"
        BundleJS["bundle.js"]
        BundleCSS["bundle.css"]
        IndexHTML["index.html"]
        LibJS["lib.js"]
        AnalyticsJS["analytics.js"]
    end
    
    TS --> Browserify
    Browserify --> Uglify
    Uglify --> BundleJS
    
    CSS --> Concat
    MDL["material-design-lite CSS"] --> Concat
    Concat --> BundleCSS
    
    HTML --> Copy
    Copy --> IndexHTML
    
    Assets --> Copy
    Copy --> AnalyticsJS
    
    MDLLib["material-design-lite JS"] --> ConcatLib["Concat"]
    SeedRandomLib["seedrandom JS"] --> ConcatLib
    ConcatLib --> LibJS
```

Sources: [package.json:6-20]()

## Build Scripts

The build system provides several npm scripts defined in the package.json file:

### Main Build Commands

| Command | Description |
|---------|-------------|
| `npm run clean` | Removes the distribution directory using rimraf |
| `npm run build` | Builds the entire project for production |
| `npm run watch` | Watches for changes and rebuilds automatically |
| `npm start` | Starts a development server and watches for changes |

### Component-Specific Build Commands

| Command | Description |
|---------|-------------|
| `npm run prep` | Copies analytics.js and concatenates library files |
| `npm run build-js` | Builds JavaScript using Browserify, Tsify, and UglifyJS |
| `npm run build-css` | Concatenates Material Design Lite CSS with custom CSS |
| `npm run build-html` | Copies the HTML file to the distribution directory |
| `npm run watch-js` | Watches and rebuilds JavaScript using Watchify |
| `npm run watch-css` | Watches and rebuilds CSS when changes occur |
| `npm run watch-html` | Watches and updates HTML when changes occur |
| `npm run serve` | Serves the distribution directory using serve |

Sources: [package.json:6-20]()

## Build Process Details

### Build Flow

```mermaid
flowchart TB
    Start["npm run build"] --> Clean["Clean dist/"]
    Clean --> Prep["Prepare Libraries"]
    Prep --> BuildParallel["Build Components"]
    
    BuildParallel --> BuildJS["Build JavaScript"]
    BuildParallel --> BuildCSS["Build CSS"]
    BuildParallel --> BuildHTML["Build HTML"]
    
    BuildJS --> BundleJS["dist/bundle.js"]
    BuildCSS --> BundleCSS["dist/bundle.css"]
    BuildHTML --> IndexHTML["dist/index.html"]
    
    subgraph "Watch Mode"
        WatchStart["npm run watch"] --> WatchPrep["Prepare Libraries"]
        WatchPrep --> WatchConcurrent["Run Watchers Concurrently"]
        WatchConcurrent --> WatchJS["Watch JavaScript"]
        WatchConcurrent --> WatchCSS["Watch CSS"]
        WatchConcurrent --> WatchHTML["Watch HTML"]
    end
    
    subgraph "Development Server"
        ServeStart["npm start"] --> ServeConcurrent["Run Server + Watch"]
        ServeConcurrent --> Serve["Serve dist/ directory"]
        ServeConcurrent --> WatchStart
    end
```

Sources: [package.json:6-20]()

### JavaScript Build Process

The JavaScript build process is the most complex part of the build system:

```mermaid
flowchart LR
    PlaygroundTS["src/playground.ts"] --> Browserify["Browserify"]
    
    subgraph "Compilation Process"
        Browserify --> Tsify["Tsify Plugin"]
        Tsify --> JavaScript["JavaScript Bundle"]
        JavaScript --> UglifyJS["UglifyJS"]
    end
    
    UglifyJS --> BundleJS["dist/bundle.js"]
```

The process starts with the entry point `src/playground.ts` and follows these steps:

1. Browserify processes the entry point and follows all imports
2. Tsify plugin compiles TypeScript to JavaScript
3. UglifyJS minifies the resulting bundle (in production mode)
4. The final bundle is output as `dist/bundle.js`

Sources: [package.json:14-15]()

### CSS Build Process

The CSS build process is straightforward:

```mermaid
flowchart LR
    MDLCSS["material-design-lite.min.css"] --> Concat["Concat"]
    StylesCSS["styles.css"] --> Concat
    Concat --> BundleCSS["dist/bundle.css"]
```

The process concatenates Material Design Lite CSS with the project's custom styles, outputting to `dist/bundle.css`.

Sources: [package.json:10-11]()

### Library Preparation

The library preparation step bundles external JavaScript libraries:

```mermaid
flowchart LR
    MDLJS["material-design-lite.min.js"] --> Concat["Concat"]
    SeedrandomJS["seedrandom.min.js"] --> Concat
    Concat --> LibJS["dist/lib.js"]
    
    AnalyticsJS["analytics.js"] --> Copy["Copy"]
    Copy --> DistAnalyticsJS["dist/analytics.js"]
```

This step creates a `lib.js` file containing third-party libraries and copies analytics.js to the distribution directory.

Sources: [package.json:9]()

## Dependencies

The TensorFlow Playground relies on several dependencies, divided into runtime dependencies (included in the distributed application) and development dependencies (used only during development).

### Runtime Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| d3 | ^3.5.16 | Data visualization library used for rendering neural network visualizations, heatmaps, and charts |
| material-design-lite | ^1.3.0 | UI component framework providing Material Design style elements and components |
| seedrandom | ^2.4.3 | Deterministic random number generator for consistent neural network initialization |

Sources: [package.json:33-37]()

### Development Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| @types/d3 | ^3.5.34 | TypeScript type definitions for D3 |
| concat | ^1.0.3 | Tool for concatenating CSS and JavaScript files |
| concurrently | 3.1.0 | Runs multiple commands in parallel for watch mode |
| copyfiles | 1.0.0 | Copies static files to the distribution directory |
| rimraf | 2.5.4 | Cross-platform tool for removing directories |
| serve | ^11.3.0 | Static file server for development |
| tsify | ^4.0.0 | Browserify plugin for compiling TypeScript |
| typescript | ^2.9 | TypeScript compiler |
| uglify-js | ^2.8.29 | JavaScript minifier for production builds |
| watchify | ^4.0.0 | Watch mode for Browserify |

Sources: [package.json:21-32]()

## Dependency Relationship Diagram

This diagram illustrates how the dependencies relate to each other and how they're used in the build process:

```mermaid
flowchart TB
    subgraph "Build System Components"
        Browserify["Browserify"] --> Tsify["Tsify"]
        Tsify --> TypeScript["TypeScript Compiler"]
        Browserify --> Watchify["Watchify (Development)"]
        Browserify --> UglifyJS["UglifyJS (Production)"]
        
        Concat["Concat Tool"]
        Copyfiles["Copyfiles Tool"]
        Rimraf["Rimraf Tool"]
        Concurrently["Concurrently Tool"]
        Serve["Serve Tool"]
    end
    
    subgraph "Application Components"
        NeuralNetwork["Neural Network Engine"]
        Visualization["Visualizations"]
        UI["User Interface"]
    end
    
    D3["D3.js"] --> D3Types["@types/d3"]
    D3 --> Visualization
    MaterialDesignLite["Material Design Lite"] --> UI
    Seedrandom["Seedrandom"] --> NeuralNetwork
    
    TypeScript --> "Compiles TS Code"
    Browserify --> "Bundles JS"
    Concat --> "Bundles CSS"
    Copyfiles --> "Copies Static Files"
    Rimraf --> "Cleans Dist Directory"
    Concurrently --> "Runs Watch Commands"
    Serve --> "Development Server"
```

Sources: [package.json:6-37]()

## Development Workflow

The build system supports an efficient development workflow:

1. **Setup**: After cloning the repository, run `npm install` to install all dependencies.

2. **Development**: Run `npm start` to start the development server and watch for changes:
   - Builds the initial version of the application
   - Starts a web server at http://localhost:5000
   - Watches for changes and rebuilds automatically

3. **Production**: Run `npm run build` to create a production-ready build in the `dist` directory.

```mermaid
flowchart LR
    subgraph "Development Workflow"
        direction TB
        Install["npm install"] --> Start["npm start"]
        Start --> EditCode["Edit Code"]
        EditCode --> SaveChanges["Save Changes"]
        SaveChanges --> AutoRebuild["Automatic Rebuild"]
        AutoRebuild --> BrowserRefresh["View in Browser"]
        BrowserRefresh --> EditCode
    end

    subgraph "Production Workflow"
        direction TB
        Install2["npm install"] --> Build["npm run build"]
        Build --> Deploy["Deploy dist/ folder"]
    end
```

Sources: [package.json:6-20]()

## Build Script Implementation Details

Here are the key build scripts implemented in package.json:

- **Clean Script**: `"clean": "rimraf dist"` - Removes the dist directory
- **Prep Script**: `"prep": "copyfiles analytics.js dist && concat node_modules/material-design-lite/material.min.js node_modules/seedrandom/seedrandom.min.js > dist/lib.js"` - Prepares library files
- **Build JavaScript**: `"build-js": "browserify src/playground.ts -p [tsify] | uglifyjs -c > dist/bundle.js"` - Compiles and minifies TypeScript
- **Build CSS**: `"build-css": "concat node_modules/material-design-lite/material.min.css styles.css > dist/bundle.css"` - Bundles CSS files
- **Watch JavaScript**: `"watch-js": "watchify src/playground.ts -p [tsify] -v --debug -o dist/bundle.js"` - Watches and rebuilds JavaScript
- **Build**: `"build": "npm run prep && npm run build-js && npm run build-css && npm run build-html"` - Full build process
- **Watch**: `"watch": "npm run prep && concurrently \"npm run watch-js\" \"npm run watch-css\" \"npm run watch-html\""` - Watch mode for development
- **Serve**: `"serve-watch": "concurrently \"npx serve dist/\" \"npm run watch\""` - Serves files and watches for changes

Sources: [package.json:6-20]()

---

