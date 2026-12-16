<!-- source: DeepWiki mcp.deepwiki.com · repo Tanq16/ExpenseOwl · page 6 Development Guide · fetched 2026-11-12 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/api/import-export.go](internal/api/import-export.go)
- [internal/web/templates/manifest.json](internal/web/templates/manifest.json)
- [kubernetes/README.md](kubernetes/README.md)

</details>



This guide provides a comprehensive overview for developers who want to contribute to or modify ExpenseOwl. It covers setting up a development environment, understanding the codebase structure, and following proper contribution practices. For information about deploying ExpenseOwl in various environments, please refer to the [Deployment Options](#5) page.

## Setting Up the Development Environment

### Prerequisites

To develop ExpenseOwl, you'll need:

- Go 1.23 or later
- Git
- A code editor (VSCode recommended)
- Docker (optional, for container-based development)

### Getting the Source Code

Clone the repository and navigate to the project directory:

```bash
git clone https://github.com/Tanq16/ExpenseOwl.git
cd ExpenseOwl
```

### Building from Source

To build the application locally:

```bash
go build ./cmd/expenseowl
```

This will create an executable in your current directory. Run it with:

```bash
./expenseowl
```

For development, you can also use:

```bash
go run ./cmd/expenseowl
```

Sources: [README.md:129-142](), [go.mod:1-5]()

## Project Structure

The ExpenseOwl codebase follows a standard Go project layout:

```mermaid
graph TD
    subgraph "Project Structure"
        root["ExpenseOwl Repository"]
        cmd["cmd/expenseowl - Main application entry points"]
        internal["internal/ - Internal packages"]
        kubernetes["kubernetes/ - Kubernetes deployment files"]
        assets["assets/ - Static assets like logos"]
        
        root --> cmd
        root --> internal
        root --> kubernetes
        root --> assets
        
        subgraph "Internal Packages"
            api["api/ - API handlers"]
            config["config/ - Configuration management"]
            storage["storage/ - Storage interface"]
            web["web/ - Web UI templates and static files"]
        end
        
        internal --> api
        internal --> config
        internal --> storage
        internal --> web
    end
```

Sources: [README.md:249-255]()

## Development Workflow

### Key Architecture Components

Before diving into development, it's important to understand how the components interact:

```mermaid
flowchart TD
    subgraph "Development Architecture"
        main["cmd/expenseowl/main.go\nApplication Entry Point"]
        handlers["internal/api/handlers.go\nAPI Endpoints"]
        storage["internal/storage/storage.go\nStorage Interface"]
        jsonStorage["internal/storage/jsonfile/storage.go\nJSON Implementation"]
        config["internal/config/config.go\nConfiguration"]
        webUI["internal/web/\nFrontend Assets"]
        
        main --> handlers
        main --> config
        main --> storage
        main --> webUI
        
        handlers --> config
        handlers --> storage
        storage --> jsonStorage
        
        subgraph "Frontend Components"
            dashboard["index.html\nDashboard View"]
            tableView["table.html\nTable View"]
            settings["settings.html\nSettings View"]
            js["JavaScript Files"]
            css["CSS Styles"]
        end
        
        webUI --> dashboard
        webUI --> tableView
        webUI --> settings
        webUI --> js
        webUI --> css
    end
```

Sources: [README.md:29-37](), [README.md:249-255]()

### Making Changes

When developing new features or fixing bugs, follow these guidelines:

1. **Frontend Changes**:
   - Modify files in the `internal/web/templates/` directory
   - Test changes by viewing the UI at `http://localhost:8080`

2. **Backend Changes**:
   - Modify the relevant Go files in the `internal/` directory
   - Follow Go's code conventions
   - Test your changes with appropriate test cases

3. **Configuration Changes**:
   - Update the configuration system in `internal/config/`
   - Consider backward compatibility

### Testing

ExpenseOwl doesn't have automated tests yet, but you should manually test:

1. UI responsiveness across different screen sizes
2. Dark and light theme appearance
3. Core functionality (adding, viewing, deleting expenses)
4. Import/export functionality

## Building and Packaging

### Building for Different Platforms

ExpenseOwl supports cross-compilation for various platforms:

```bash
# Build for Linux (amd64)
GOOS=linux GOARCH=amd64 go build -o expenseowl-linux-amd64 ./cmd/expenseowl

# Build for Windows (amd64)
GOOS=windows GOARCH=amd64 go build -o expenseowl-windows-amd64.exe ./cmd/expenseowl

# Build for macOS (arm64)
GOOS=darwin GOARCH=arm64 go build -o expenseowl-darwin-arm64 ./cmd/expenseowl
```

### Building Docker Images

To build a Docker image locally:

```bash
docker build -t expenseowl:local .
```

To run the image:

```bash
docker run -p 8080:8080 -v $HOME/expenseowl:/app/data expenseowl:local
```

Sources: [Dockerfile:1-26](), [README.md:95-109]()

## Continuous Integration and Deployment

ExpenseOwl uses GitHub Actions for CI/CD:

```mermaid
flowchart TD
    push["Push to main branch"] --> workflow["GitHub Actions Workflow\n.github/workflows/release.yml"]
    workflow --> version["Determine New Version"]
    version --> release["Create GitHub Release"]
    release --> build["Build Binaries\n(Linux, Windows, macOS)"]
    build --> upload["Upload Release Assets"]
    upload --> publish["Publish Release"]
    publish --> docker["Build & Push Docker Images"]
    
    subgraph "Docker Images"
        tag1["tanq16/expenseowl:main"]
        tag2["tanq16/expenseowl:vX.Y"]
    end
    
    docker --> tag1
    docker --> tag2
```

The workflow:

1. When code is pushed to the `main` branch, the workflow automatically triggers
2. It determines the new version number based on previous releases
3. Creates a new GitHub release
4. Builds binaries for multiple platforms and architectures
5. Uploads the binaries to the GitHub release
6. Builds and pushes Docker images to Docker Hub

Sources: [.github/workflows/release.yml:1-113]()

## Progressive Web App Development

ExpenseOwl includes PWA capabilities:

```mermaid
flowchart LR
    subgraph "PWA Components"
        manifest["manifest.json\nPWA Configuration"]
        serviceWorker["Service Worker\nOffline Capabilities"]
        icons["PWA Icons\nFor App Installation"]
    end
    
    manifest --> installable["Installable App Experience"]
    serviceWorker --> offline["Offline Functionality"]
    icons --> branding["App Branding on Devices"]
```

The manifest.json file contains the PWA configuration:
- App name and shortname
- Icons in different sizes
- Display type (standalone)
- Theme and background colors

Sources: [internal/web/templates/manifest.json:1-23](), [README.md:64-71]()

## Import/Export System Development

When working with the import/export functionality:

```mermaid
flowchart TD
    subgraph "Import/Export Flow"
        exportReq["Export Request"] --> getAll["Get All Expenses"]
        getAll --> format["Format as CSV/JSON"]
        format --> send["Send as Attachment"]
        
        importReq["Import Request"] --> parse["Parse File"]
        parse --> validate["Validate Data"]
        validate --> transform["Transform to Internal Format"]
        transform --> save["Save to Storage"]
        save --> updateCats["Update Categories if Needed"]
    end
```

The system supports multiple date formats and handles category mapping intelligently:
- New categories from imports are added to the configuration
- Import processes are throttled to avoid overwhelming storage
- Data is sanitized to ensure integrity

Sources: [internal/api/import-export.go:1-335]()

## Contributing Guidelines

### Pull Request Process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request
6. Wait for review and address feedback

### Code Style

Follow these guidelines:
- Use Go's standard formatting (`go fmt`)
- Keep code simple and focused
- Maintain the project's philosophy of simplicity
- Ensure sensible defaults for new features
- Use environment variables for configuration when appropriate

Sources: [README.md:242-248]()

## Kubernetes Development

For Kubernetes development:

```mermaid
flowchart TD
    subgraph "Kubernetes Resources"
        namespace["_namespace.yml\nExpenseOwl Namespace"]
        deployment["Expenseowl-Deployment.yml\nDeployment Configuration"]
        configmap["Expenseowl-configmap.yml\nConfiguration"]
        service["Expenseowl-svc.yml\nService Definition"]
        pvc["Expenseowl-pvc.yml\nPersistent Volume Claim"]
        ingress["Expenseowl-ingress.yml\nIngress Configuration"]
    end
    
    namespace --> deployment
    configmap --> deployment
    deployment --> service
    pvc --> deployment
    service --> ingress
```

The Kubernetes deployment files are community-supported and provide a sample implementation for running ExpenseOwl in a Kubernetes environment.

Sources: [kubernetes/README.md:1-18]()

## Testing with Mock Data

When testing ExpenseOwl during development, you can:

1. Use the import functionality to load test data
2. Create a sample CSV file with test expenses
3. Import it through the UI at Settings > Import Data
4. Alternatively, use the API to add test expenses programmatically

This allows you to quickly populate the application with data for testing visualizations and functionality.

## Troubleshooting Common Development Issues

### Frontend Issues
- If changes don't appear, clear your browser cache
- For PWA issues, uninstall and reinstall the app

### Backend Issues
- Check the console logs for error messages
- Ensure the data directory is writable
- Verify JSON file integrity if experiencing data issues

### Building Issues
- Ensure you have the correct Go version (1.23+)
- Check for dependency issues with `go mod tidy`

## Conclusion

ExpenseOwl follows a philosophy of simplicity and practicality. When contributing, maintain this approach by keeping features focused and ensuring the application remains easy to deploy and use. For questions or issues not covered in this guide, please open an issue on the GitHub repository.

---

