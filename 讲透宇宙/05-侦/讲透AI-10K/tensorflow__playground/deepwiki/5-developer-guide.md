<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/playground · page 5 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to or modify the TensorFlow Playground codebase. It covers development environment setup, code structure, and development workflows. For information about using the playground as an end user, see [TensorFlow Playground Overview](#1). For details about the core functionality, see [Core Functionality](#3).

## Development Environment Setup

### Prerequisites

Before working with the TensorFlow Playground codebase, ensure you have:

- [Node.js](https://nodejs.org/) (version 12 or later recommended)
- npm (comes with Node.js)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/tensorflow/playground.git
   cd playground
   ```

2. Install dependencies:
   ```bash
   npm i
   ```

3. Build the project:
   ```bash
   npm run build
   ```

4. Run the local development server:
   ```bash
   npm run serve
   ```

For active development with automatic rebuilding when files change:
```bash
npm run serve-watch
```

Sources: [README.md:10-18]()

## Development Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies<br>(npm i)"]
    B --> C["Build Project<br>(npm run build)"]
    C --> D["Run Local Server<br>(npm run serve)"]
    
    subgraph "Development Cycle"
        E["Edit Source Files<br>(TypeScript, HTML, CSS)"] --> F["Automatic Rebuild<br>(npm run serve-watch)"]
        F --> G["View Changes<br>(Browser)"]
        G --> E
    end
    
    D --> E
    
    subgraph "Production Deployment"
        H["Build for Production<br>(npm run build)"] --> I["Deploy to GitHub Pages<br>(git subtree push)"]
    end
    
    G --> H
```

Sources: [README.md:10-21]()

## Project Structure

The TensorFlow Playground codebase is organized as follows:

```mermaid
graph TD
    subgraph "Source Code"
        S["src/"] --> TS["TypeScript Files (.ts)"]
        S --> HTML["HTML Templates"]
        S --> CSS["CSS Styles"]
    end
    
    subgraph "Build Output"
        D["dist/"] --> BJS["bundle.js"]
        D --> BCSS["bundle.css"]
        D --> IHTML["index.html"]
    end
    
    subgraph "Configuration"
        PKG["package.json"] --> Scripts["Build Scripts"]
        PKG --> Deps["Dependencies"]
        TSC["tsconfig.json"] --> TSConfig["TypeScript Configuration"]
    end
    
    S -- "npm run build" --> D
```

Sources: [README.md:11-14](), [.gitignore:1-4]()

## Key Components and Code Organization

The playground is built with a modular architecture. Here's how the main components are organized:

```mermaid
graph TD
    P["playground.ts"] --> |"Main controller"| NN["nn.ts"]
    P --> |"Data generation"| DS["dataset.ts"]
    P --> |"State management"| SM["state.ts"]
    P --> |"Visualization"| VIZ["visualizations/"]
    
    VIZ --> HM["heatmap.ts"]
    VIZ --> LC["linechart.ts"]
    
    NN --> NODE["Node class"]
    NN --> LINK["Link class"]
    NN --> FP["forwardProp()"]
    NN --> BP["backProp()"]
    
    DS --> CDS["Classification Datasets"]
    DS --> RDS["Regression Datasets"]
    
    SM --> SER["Serialization"]
    SM --> URL["URL Parameters"]
```

### Core Component Interactions

The following diagram illustrates how components interact during the training process:

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant PG as "playground.ts"
    participant NN as "nn.ts"
    participant DS as "dataset.ts"
    participant VIZ as "Visualizations"
    
    UI->>PG: User changes parameter
    PG->>SM: Update state
    PG->>DS: Generate dataset
    DS->>PG: Return training data
    PG->>NN: Initialize network
    
    loop Training iteration
        PG->>NN: Run training step
        NN->>NN: Forward propagation
        NN->>NN: Backward propagation
        NN->>NN: Update weights
        NN->>PG: Return results
        PG->>VIZ: Update visualizations
        VIZ->>UI: Render updated view
    end
```

## Adding New Features

When adding new features to the TensorFlow Playground, follow these guidelines:

### Adding a New Dataset

1. Locate the dataset generator in `dataset.ts`
2. Create a new function that implements the dataset interface
3. Register the new dataset in the state management system
4. Update the UI to display the new dataset option

### Adding a New Neural Network Feature

1. Make modifications to `nn.ts` for core neural network functionality
2. Update state management in `state.ts` to persist new parameters
3. Add UI controls in the HTML/CSS templates
4. Update visualizations to reflect the new feature

### Adding a New Visualization

1. Create a new visualization module in the `visualizations/` directory
2. Implement the drawing and update logic
3. Connect the visualization to the training process in `playground.ts`
4. Add UI elements to allow users to interact with the visualization

## Building for Production

When you're ready to deploy your changes:

1. Ensure all changes are committed to your branch
2. Run a production build:
   ```bash
   npm run build
   ```
3. For repository owners, deploy to GitHub Pages:
   ```bash
   git subtree push --prefix dist origin gh-pages
   ```

Sources: [README.md:20-21]()

## Contribution Guidelines

Before contributing to the project:

1. Review the contribution guidelines file referenced in the README
2. Create a new branch for your changes
3. Make your changes following the code style of the project
4. Write tests if applicable
5. Ensure all tests pass with `npm test`
6. Submit a pull request with a clear description of your changes

Sources: [README.md:7]()

## Troubleshooting

Common issues you might encounter during development:

| Issue | Possible Solution |
|-------|-------------------|
| Build fails | Run `npm i` to ensure all dependencies are installed |
| Changes not reflecting | Ensure you're running `npm run serve-watch` for auto-rebuilding |
| TypeScript errors | Check `tsconfig.json` settings and verify type definitions |
| Visualization not updating | Check browser console for errors and verify data flow |

## Debugging Tips

1. Use browser developer tools to inspect network requests, JavaScript execution, and DOM elements
2. Add console.log statements in key functions to trace data flow
3. Use breakpoints in browser dev tools to step through code execution
4. Check the state serialization in the URL to understand the current configuration

---

