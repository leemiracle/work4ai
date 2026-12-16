<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic.run · page 5 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This guide provides comprehensive information for developers who want to set up, understand, and contribute to the pydantic.run project. It covers the development environment setup, project structure, build processes, and contribution guidelines. For information about system architecture, see [System Architecture](#2).

## Project Setup and Environment

### Prerequisites

To work on pydantic.run, you'll need:

- Node.js (version 18 or higher)
- npm (usually comes with Node.js)
- Git

### Setting Up the Development Environment

1. Clone the repository:
   ```bash
   git clone https://github.com/pydantic/pydantic.run.git
   cd pydantic.run
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

This will install all the necessary dependencies for both the frontend and backend workspaces thanks to the workspace configuration in package.json.

Sources: [package.json:6-8](), [package.json:9-17]()

## Project Structure

pydantic.run uses a workspace structure with separate packages for the frontend and backend components.

```mermaid
graph TD
    subgraph "Project Root"
        PJ["package.json"]
        RC["README.md"]
        SRC["src/"]
    end
    
    subgraph "Source Directories"
        SRC --> FE["frontend/"]
        SRC --> BE["backend/"]
    end
    
    subgraph "Frontend Package"
        FE --> FE_SRC["src/"]
        FE --> FE_PJ["package.json"]
    end
    
    subgraph "Backend Package"
        BE --> BE_SRC["src/"]
        BE --> BE_PJ["package.json"]
    end
```

Sources: [package.json:6-8]()

### Key Files and Directories

- `/src/frontend`: Contains the React-based frontend application
- `/src/backend`: Contains the Cloudflare Workers backend for storing and retrieving code

### Development Scripts

The project includes several npm scripts to assist with development:

| Script | Description |
|--------|-------------|
| `npm run format` | Format all code using Prettier |
| `npm run lint` | Run ESLint and Prettier checks |
| `npm run typecheck` | Run TypeScript type checking across all workspaces |
| `npm run build` | Build the frontend application |
| `npm run dev` | Start the frontend development server |
| `npm run cf-typegen` | Generate TypeScript types for Cloudflare Worker |
| `npm run dev-backend` | Start the backend development server |

Sources: [package.json:9-17]()

## Development Workflow

### Running the Application Locally

To work on the frontend, run:

```bash
npm run dev
```

This starts a development server with hot reloading enabled.

To work on the backend, run:

```bash
npm run dev-backend
```

This runs the Cloudflare Worker locally using Wrangler.

Sources: [package.json:14-16]()

### Build Process

The build process compiles the frontend application for production:

```bash
npm run build
```

This creates optimized production assets in the frontend build directory.

Sources: [package.json:13]()

## Code Organization

The project is organized into two main components - the frontend and the backend. Let's look at how these components are structured.

```mermaid
graph TD
    subgraph "Frontend Components"
        App["app.tsx"] --> Editor["editor.tsx"]
        App --> Store["store.ts"]
        Editor --> Monaco["monacoEditor.ts"]
        Editor --> Tabs["tabs.tsx"]
    end
    
    subgraph "Python Execution"
        App --> Worker["worker.ts"]
        Worker --> Pyodide["Pyodide Runtime"]
        Pyodide --> PrepEnv["prepare_env.py"]
    end
    
    subgraph "Backend Components"
        Store --> CloudflareAPI["Cloudflare API"]
        CloudflareAPI --> R2Storage["R2 Storage"]
    end
```

Sources: [README.md:1-7]()

### Frontend Architecture

The frontend is built with React and includes several key components:

1. **App Component** - The main application container
2. **Editor Component** - Manages the code editor using Monaco Editor
3. **Store Module** - Handles state management and persistence
4. **Worker Module** - Communicates with the Pyodide runtime

### Backend Architecture

The backend uses Cloudflare Workers and R2 Storage:

1. **Cloudflare Worker** - Handles API requests for storing and retrieving code
2. **R2 Storage** - Persistent storage for code snippets

## Development Tasks

### Adding Dependencies

Dependencies in the pydantic.run Python sandbox are detected in two ways:

1. **Inferred from imports** - The system automatically detects imports in the code
2. **Inline script metadata** - Using PEP 723 format in comment blocks

When adding features that require new Python packages, you should test both dependency detection methods.

Sources: [README.md:11-58]()

### Working with the Python Execution Environment

The Python execution environment uses Pyodide to run Python code in the browser. The diagram below shows the communication flow between the main thread and the web worker that executes Python code:

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Worker as "Web Worker"
    participant Pyodide as "Pyodide Runtime"
    
    Main->>Worker: "Send code files to execute"
    Worker->>Worker: "Initialize Pyodide"
    Worker->>Pyodide: "Set up environment"
    Worker->>Pyodide: "Install dependencies"
    Worker->>Pyodide: "Execute Python code"
    
    loop During execution
        Pyodide-->>Worker: "Output chunks"
        Worker-->>Main: "Output data"
    end
    
    Worker-->>Main: "Execution status"
    Worker-->>Main: "Completion signal"
```

When working with the Python execution environment, you need to understand:

1. The worker.ts file initializes Pyodide and manages the communication
2. prepare_env.py sets up the Python environment before code execution
3. Dependencies are installed using micropip

Sources: [README.md:11-58]()

### Creating a Sandbox via Link

You can programmatically create a sandbox with pre-filled code by using the `/new` endpoint:

```mermaid
graph TD
    subgraph "Sandbox Creation"
        A["Build files array"] --> B["Construct URL with files parameter"]
        B --> C["Make GET request to /new endpoint"]
        C --> D["Redirect to new sandbox"]
    end
```

The files parameter should be a JSON object containing the file configuration:

```javascript
[
  {
    name: "main.py",
    content: "print('Hello World')",
    activeIndex: 1
  }
]
```

Sources: [README.md:60-96]()

## Contributing Guidelines

### Code Style and Formatting

The project uses Prettier for code formatting with the following configuration:

- Single quotes
- No semicolons
- All trailing commas
- 2 spaces for tabs
- 119 character line width

Run the formatter before submitting code:

```bash
npm run format
```

Sources: [package.json:18-28]()

### TypeScript and Linting

The project uses TypeScript for type safety. Always run the type checker before submitting code:

```bash
npm run typecheck
```

For linting, run:

```bash
npm run lint
```

This ensures your code meets the project's style guidelines and catches potential issues.

Sources: [package.json:9-12]()

### Pull Request Process

When contributing to the project:

1. Create a new branch for your feature or bugfix
2. Implement your changes
3. Ensure all linting and type checks pass
4. Write tests if applicable
5. Submit a pull request with a clear description of the changes

## Deployment

The deployment process for pydantic.run involves deploying both the frontend assets and the Cloudflare Worker.

```mermaid
graph TD
    subgraph "Deployment Process"
        A["Build frontend assets"] --> B["Deploy frontend to hosting"]
        C["Deploy Cloudflare Worker"] --> D["Configure R2 storage"]
    end
```

### Frontend Deployment

The frontend is built with:

```bash
npm run build
```

The resulting assets can be deployed to any static hosting service.

### Backend Deployment

The Cloudflare Worker is deployed using Wrangler:

```bash
npm run --workspace=backend deploy
```

This deploys the worker to Cloudflare's edge network.

Sources: [package.json:13-16]()

## Troubleshooting

### Common Issues

When developing for pydantic.run, you might encounter these common issues:

1. **Python package compatibility** - Not all Python packages work in Pyodide
2. **Web Worker communication** - Issues with transferring data between threads
3. **Browser compatibility** - Pyodide has specific browser requirements

Always test your changes in multiple browsers to ensure compatibility.

## Conclusion

This development guide provides the essential information needed to set up, understand, and contribute to the pydantic.run project. By following these guidelines, you can effectively work with the codebase and contribute to its development.

---

