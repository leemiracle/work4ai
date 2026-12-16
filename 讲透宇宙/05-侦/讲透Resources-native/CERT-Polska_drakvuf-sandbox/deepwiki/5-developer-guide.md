<!-- source: DeepWiki mcp.deepwiki.com · repo CERT-Polska/drakvuf-sandbox · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This guide provides essential information for developers who want to contribute to the DRAKVUF Sandbox project. It covers setting up a development environment, understanding the code structure, and following the contribution workflow. For specific information about building from source, see [Building from Source](#5.1). For information about testing procedures, see [Testing](#5.2). For details about how releases are managed, see [Release Process](#5.3).

## Development Environment Setup

Before contributing to DRAKVUF Sandbox, you need to set up a development environment that meets the project's hardware and software requirements.

### Hardware Requirements

DRAKVUF Sandbox requires specific hardware due to its reliance on virtualization technology:

- Intel processor with Intel Virtualization Technology (VT-x) and Extended Page Tables (EPT) features
- At least 2 core CPU and 5 GB RAM

You can verify hardware compatibility by running:

```bash
lscpu | grep -i flags | grep -w ept
```

This should return a non-empty output with exit code 0 if your processor supports the required features.

### Development Environment Options

There are two primary approaches for setting up a development environment:

1. **Local Development**: Install Debian Buster in VMware Workstation 15 Player
2. **Remote Development**: Use a bare-metal server or rent a dedicated server with Debian Buster

**Important**: Nested virtualization support is required:
- Xen works out of the box
- VMware Workstation Player works with "Virtualize EPT" option enabled
- KVM is supported experimentally
- Cloud providers (AWS, GCP, Azure), Hyper-V, and VMWare Fusion are NOT supported

### Development Setup Process

```mermaid
flowchart TD
    start["Start Development Setup"]
    hw["Check Hardware Requirements"]
    option1["Local Development Option"]
    option2["Remote Development Option"]
    clone["Clone Repository with Submodules"]
    build["Build Debian Packages"]
    install["Install Packages"]
    editable["Install Editable Python Packages"]
    ready["Development Environment Ready"]
    
    start --> hw
    hw --> option1
    hw --> option2
    option1 --> clone
    option2 --> clone
    clone --> build
    build --> install
    install --> editable
    editable --> ready
```

Sources: [CONTRIBUTING.md:6-20](), [README.md:19-40]()

### Repository Setup

To obtain the source code:

```bash
git clone --recurse-submodules https://github.com/CERT-Polska/drakvuf-sandbox.git
cd drakvuf-sandbox
```

### Building Debian Packages

DRAKVUF Sandbox uses Docker to build distribution packages:

1. Install Docker
2. Run the build script:
   ```bash
   sh drakcore/package/build.sh
   ```
3. The Debian packages will be produced in the `out/` directory

### Installing for Development

After installing the packages, set up for development with:

```bash
/opt/venvs/drakcore/bin/pip3 install --editable ./drakcore/
/opt/venvs/drakrun/bin/pip3 install --editable ./drakrun/
```

This enables immediate code changes to take effect after restarting the relevant services.

Sources: [CONTRIBUTING.md:24-61]()

## Code Organization and Architecture

Understanding the code structure is essential for effective development. DRAKVUF Sandbox consists of two main components: `drakrun` (analysis engine) and `drakcore` (web interface and API).

### Main Components and Their Relationships

```mermaid
flowchart LR
    developer["Developer"]
    
    subgraph "Code Components"
        drakcore["drakcore/
        Web UI and API"]
        drakrun["drakrun/
        Analysis Engine"]
    end
    
    subgraph "Runtime Components"
        webui["Web UI (Flask)"]
        api["REST API"]
        drakrunService["Drakrun Service"]
        drakvuf["DRAKVUF Engine"]
        vm["Windows Guest VM"]
    end
    
    developer --> drakcore
    developer --> drakrun
    
    drakcore --> webui
    drakcore --> api
    drakrun --> drakrunService
    drakrunService --> drakvuf
    drakvuf --> vm
```

Sources: [README.md:5-10]()

### Component Architecture Details

```mermaid
flowchart TD
    subgraph "drakcore/"
        drakcore_app["app.py
        Flask Web Application"]
        drakcore_api["api.py
        REST API Endpoints"]
        drakcore_frontend["frontend/
        Web UI Components"]
        drakcore_analysis["analysis/
        Analysis Result Processing"]
        drakcore_storage["storage.py
        Storage Interface"]
    end
    
    subgraph "drakrun/"
        drakrun_main["main.py
        Main Service"]
        drakrun_vm["vm.py
        VM Management"]
        drakrun_draksetup["draksetup.py
        VM Setup Utilities"]
        drakrun_analyser["analyser.py
        Sample Analysis"]
        drakrun_drakvuf["drakvuf.py
        DRAKVUF Integration"]
    end
    
    drakcore_app --> drakcore_api
    drakcore_app --> drakcore_frontend
    drakcore_api --> drakcore_analysis
    drakcore_analysis --> drakcore_storage
    
    drakrun_main --> drakrun_vm
    drakrun_main --> drakrun_analyser
    drakrun_analyser --> drakrun_drakvuf
    drakrun_draksetup --> drakrun_vm
```

## Development Workflow

The recommended workflow for contributing to DRAKVUF Sandbox:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Repo as "Git Repository"
    participant CI as "Drone CI"
    participant PR as "Pull Request"
    
    Dev->>Dev: Setup development environment
    Dev->>Repo: Clone repository with submodules
    Dev->>Dev: Create feature branch
    Dev->>Dev: Make code changes
    Dev->>Dev: Test changes locally
    Dev->>Repo: Push changes
    Repo->>PR: Create pull request
    PR->>CI: Trigger CI pipeline
    CI->>CI: Run tests
    CI->>CI: Build packages
    CI->>PR: Report results
    Dev->>Dev: Address review feedback
    PR->>Repo: Merge changes
```

### Testing Local Changes

After making code changes, you need to restart the relevant services:

```bash
# For drakcore changes
systemctl restart drak-web

# For drakrun changes
systemctl restart drak-system
```

Example of adding a test endpoint:

1. Open `drakcore/drakcore/app.py`
2. Add a test route:
   ```python
   @app.route("/hello-world")
   def hello_world():
       return 'hello'
   ```
3. Restart the web service: `systemctl restart drak-web`
4. Navigate to `http://localhost:6300/hello-world` to verify

Sources: [CONTRIBUTING.md:63-74]()

## Continuous Integration

DRAKVUF Sandbox uses Drone CI for automated testing and package building:

1. Automated tests run on all pull requests
2. Debian packages are built as artifacts
3. Artifacts are stored in S3 at `minio.drakvuf.cert.pl/debs`

You can find your build by checking the job number in the PR status checks. The job number is in the URL and breadcrumb, e.g., `Repositories -> CERT-Polska/drakvuf-sandbox -> #200`.

Sources: [CONTRIBUTING.md:45-50]()

## Key Development Areas

When considering contributions, focus on these key areas of the codebase:

### Web UI and API (drakcore)

The web UI is implemented as a Flask application with:
- Frontend components in `drakcore/frontend/`
- REST API endpoints in `drakcore/drakcore/api.py`
- Analysis result processing in `drakcore/drakcore/analysis/`

### Analysis Engine (drakrun)

The analysis engine consists of:
- VM management in `drakrun/drakrun/vm.py`
- Sample analysis in `drakrun/drakrun/analyser.py`
- DRAKVUF integration in `drakrun/drakrun/drakvuf.py`
- VM setup utilities in `drakrun/drakrun/draksetup.py`

## Integration Points

```mermaid
flowchart TD
    subgraph "User Interaction"
        webui["Web UI
        (drakcore/frontend/)"]
        api["REST API
        (drakcore/api.py)"]
    end
    
    subgraph "Task Management"
        karton["Karton System
        Task Orchestration"]
    end
    
    subgraph "Analysis"
        vm["VM Management
        (drakrun/vm.py)"]
        analysis["Sample Analysis
        (drakrun/analyser.py)"]
        drakvuf["DRAKVUF Engine
        (drakrun/drakvuf.py)"]
    end
    
    subgraph "Storage"
        minio["MinIO
        Object Storage"]
        redis["Redis
        Task Queue"]
    end
    
    webui --> api
    api --> karton
    karton --> analysis
    analysis --> vm
    analysis --> drakvuf
    analysis --> minio
    karton --> redis
```

## Development Best Practices

When contributing to DRAKVUF Sandbox:

1. **Code Style**: Follow PEP 8 guidelines for Python code
2. **Documentation**: Document your code and update relevant documentation
3. **Testing**: Write tests for new features and ensure all tests pass
4. **Commits**: Write clear commit messages that explain the changes
5. **Pull Requests**: Keep PRs focused on a single issue or feature

## Getting Help

If you have questions or need assistance:

- Contact the maintainers at info@cert.pl
- Join the project Discord channel: https://discord.gg/Q7eTsHnpn4
- Open an issue on GitHub

The project is maintained by CERT Polska. For questions about the DRAKVUF engine itself, contact tamas@tklengyel.com.

Sources: [README.md:42-62]()

---

