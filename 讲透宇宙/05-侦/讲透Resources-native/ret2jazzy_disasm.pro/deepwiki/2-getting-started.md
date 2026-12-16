<!-- source: DeepWiki mcp.deepwiki.com · repo ret2jazzy/disasm.pro · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



This document provides step-by-step instructions for installing and running disasm.pro locally. It covers cloning the repository with submodules, building the Keystone fork, installing dependencies, and launching the application.

For information about the system architecture and how components interact, see [System Architecture](#3). For details on using the application features, see [Core Features](#4).

---

## Overview

The installation process involves four main stages:

1. **Repository cloning** - Fetching the main codebase and the Keystone submodule
2. **Keystone compilation** - Building and installing the custom Keystone fork
3. **Dependency installation** - Installing Python packages and libraries
4. **Application launch** - Running the Flask application

The entire process typically takes 5-10 minutes depending on system performance.

---

## Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"]
    Clone["git clone --recursive<br/>disasm.pro repository"]
    CheckSubmodule{"Keystone submodule<br/>cloned?"}
    InitSubmodule["git submodule update<br/>--init --recursive"]
    CDKeystone["cd keystone"]
    MkBuild["mkdir build && cd build"]
    MakeShare["../make-share.sh"]
    MakeInstall["sudo make install"]
    CDBindings["cd bindings/python"]
    InstallKeystone["sudo make install3"]
    CDRoot["cd back to repo root"]
    InstallPip["pip3 install -r requirements.txt"]
    RunApp["python3 ninja.py"]
    Verify["Access http://127.0.0.1:5000"]
    End["Installation Complete"]
    
    Start --> Clone
    Clone --> CheckSubmodule
    CheckSubmodule -->|Yes| CDKeystone
    CheckSubmodule -->|No| InitSubmodule
    InitSubmodule --> CDKeystone
    CDKeystone --> MkBuild
    MkBuild --> MakeShare
    MakeShare --> MakeInstall
    MakeInstall --> CDBindings
    CDBindings --> InstallKeystone
    InstallKeystone --> CDRoot
    CDRoot --> InstallPip
    InstallPip --> RunApp
    RunApp --> Verify
    Verify --> End
```

**Installation Workflow Diagram** - This diagram shows the complete sequence of commands required to install and run disasm.pro.

Sources: [README.md:20-58]()

---

## Prerequisites

Before beginning installation, ensure your system has the following:

| Requirement | Purpose | Verification Command |
|------------|---------|---------------------|
| Git | Clone repository and manage submodules | `git --version` |
| Python 3 | Run Flask application | `python3 --version` |
| pip3 | Install Python dependencies | `pip3 --version` |
| C/C++ Compiler | Build Keystone from source | `gcc --version` or `clang --version` |
| CMake | Build Keystone | `cmake --version` |
| sudo privileges | Install system libraries | N/A |

The application has been tested on Linux and macOS systems. Windows support may require additional configuration.

---

## Step 1: Clone Repository with Submodules

The repository contains a Git submodule that points to a custom Keystone fork. This fork must be cloned recursively:

```bash
git clone https://github.com/ret2got/disasm.pro.git --recursive
cd disasm.pro
```

The `--recursive` flag ensures that the `keystone` submodule is automatically initialized and cloned. The submodule configuration is defined in [.gitmodules:1-3]().

### If Submodule Was Not Cloned

If you cloned without the `--recursive` flag, initialize the submodule manually:

```bash
git submodule update --init --recursive
```

### Verify Submodule Status

Check that the `keystone` directory exists and is populated:

```bash
ls keystone/
```

You should see source files and directories including `CMakeLists.txt`, `make-share.sh`, and `bindings/`.

Sources: [README.md:24-29](), [.gitmodules:1-3]()

---

## Step 2: Build and Install Keystone Fork

The application requires a custom fork of Keystone that provides line-to-line assembly correlation. This must be built from source.

### Build Process

Navigate to the Keystone submodule and create a build directory:

```bash
cd keystone
mkdir build
cd build
```

Run the build script and install the library:

```bash
../make-share.sh
sudo make install
```

The `make-share.sh` script configures CMake with shared library options. The `sudo make install` command installs the Keystone library system-wide (typically to `/usr/local/lib`).

### Install Python Bindings

The Python bindings must be installed separately:

```bash
cd bindings/python
sudo make install3
```

This installs the `keystone` Python module that the application uses to interface with the Keystone library.

### Post-Installation

After installation, you may need to update the dynamic linker cache:

```bash
sudo ldconfig
```

Return to the repository root:

```bash
cd ../../..
```

Sources: [README.md:31-46]()

---

## Step 3: Install Python Dependencies

The application requires several Python packages defined in `requirements.txt`:

```bash
pip3 install -r requirements.txt
```

### Required Packages

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| Flask | Any | Web framework |
| Flask-SocketIO | Any | WebSocket support for real-time communication |
| Flask-Session | Any | Server-side session management |
| capstone | Any | Disassembly engine |

The `requirements.txt` file may specify version constraints to ensure compatibility. The Capstone library (unlike Keystone) is installed via pip and does not require separate compilation.

Sources: [README.md:48-52]()

---

## Step 4: Run the Application

Launch the Flask application using the `ninja.py` entry point:

```bash
python3 ninja.py
```

### Expected Output

Upon successful startup, you should see output similar to:

```
 * Serving Flask app 'app'
 * Running on http://127.0.0.1:5000
```

The application listens on port 5000 by default. The Flask-SocketIO server initializes and prepares WebSocket connections.

### Access the Interface

Open a web browser and navigate to:

```
http://127.0.0.1:5000
```

You should see the disasm.pro interface with dual code editors and architecture configuration controls.

Sources: [README.md:54-58]()

---

## Runtime Architecture Overview

```mermaid
flowchart TB
    subgraph "Entry Point"
        NinjaPy["ninja.py<br/>(main entry point)"]
    end
    
    subgraph "Application Layer"
        FlaskApp["app/__init__.py<br/>(Flask app + SocketIO)"]
        Routes["app/routes/index.py<br/>(HTTP routes)"]
        Handlers["app/handlers/<br/>(WebSocket handlers)"]
    end
    
    subgraph "Engine Layer"
        KeystoneLib["Keystone Library<br/>(installed in /usr/local/lib)"]
        CapstoneLib["Capstone Library<br/>(installed via pip)"]
    end
    
    subgraph "Static Assets"
        IndexHTML["templates/index.html"]
        StaticJS["static/js/*.js"]
        StaticCSS["static/css/*.css"]
    end
    
    NinjaPy --> FlaskApp
    FlaskApp --> Routes
    FlaskApp --> Handlers
    Routes --> IndexHTML
    IndexHTML --> StaticJS
    IndexHTML --> StaticCSS
    Handlers --> KeystoneLib
    Handlers --> CapstoneLib
```

**Runtime Component Loading** - Shows how `ninja.py` initializes the Flask application and loads dependencies.

Sources: [README.md:54-58]()

---

## Verification Checklist

After installation, verify that all components are functioning correctly:

### 1. Backend Verification

- [ ] Flask server starts without errors
- [ ] No missing module errors in console output
- [ ] Port 5000 is accessible

### 2. Frontend Verification

- [ ] Web interface loads at http://127.0.0.1:5000
- [ ] Ace Editor instances are visible (two editor panes)
- [ ] Architecture dropdown contains options (x86, ARM, MIPS, etc.)
- [ ] Mode and Endian dropdowns populate based on architecture selection

### 3. Assembly Verification

Test basic assembly functionality:

1. Select **x86** architecture, **32-bit** mode
2. Type in the assembly editor: `mov eax, 0x41414141`
3. Verify machine code appears in the right editor: `b8 41 41 41 41`

### 4. Disassembly Verification

Test basic disassembly functionality:

1. Clear both editors
2. Type in the machine code editor: `b8 41 41 41 41`
3. Verify assembly appears in the left editor: `mov eax, 0x41414141`

### 5. WebSocket Verification

Open browser developer tools (F12) and check:

- [ ] WebSocket connection established to `ws://127.0.0.1:5000/socket.io/...`
- [ ] No connection errors in console
- [ ] Real-time updates occur when typing in editors

Sources: [README.md:1-19]()

---

## Troubleshooting Common Issues

### Issue: Keystone Build Fails

**Symptom**: Errors during `make-share.sh` or `make install`

**Solutions**:
- Ensure CMake is installed and up-to-date
- Check that C/C++ compiler is available
- Verify sufficient disk space for build artifacts
- Try cleaning build directory: `rm -rf build && mkdir build`

### Issue: Python Module Not Found

**Symptom**: `ImportError: No module named 'keystone'` or similar

**Solutions**:
- Verify Keystone Python bindings installed: `python3 -c "import keystone; print(keystone.__version__)"`
- Run `sudo ldconfig` to update library cache
- Check that `keystone.so` exists in Python site-packages
- Re-run `sudo make install3` in `keystone/bindings/python`

### Issue: Port Already in Use

**Symptom**: `OSError: [Errno 48] Address already in use`

**Solutions**:
- Kill existing process on port 5000: `lsof -ti:5000 | xargs kill`
- Modify port in Flask configuration
- Use a different port: `python3 ninja.py --port 5001` (if supported)

### Issue: WebSocket Connection Failed

**Symptom**: Real-time updates not working, console shows WebSocket errors

**Solutions**:
- Verify Flask-SocketIO installed: `pip3 show Flask-SocketIO`
- Check browser compatibility (use modern browsers)
- Disable browser extensions that block WebSocket
- Check firewall/proxy settings

Sources: [README.md:60-62]()

---

## Next Steps

After successful installation and verification:

1. **Explore the Interface** - Familiarize yourself with the dual-editor layout and configuration controls. See [Main Interface Layout](#5.1) for detailed documentation.

2. **Understand Architecture Support** - Learn about the five supported architectures and their modes. See [Multi-Architecture Support](#4.3).

3. **Learn Assembly/Disassembly** - Understand how the real-time assembly and disassembly processes work. See [Assembly Process](#4.1) and [Disassembly Process](#4.2).

4. **Review System Architecture** - Understand how the backend and frontend communicate. See [System Architecture](#3).

5. **Development Setup** - If contributing to the project, review the development guide. See [Development Guide](#7).

Sources: [README.md:1-19]()

---

## Dependency Installation Chain

```mermaid
flowchart LR
    subgraph "Source Control"
        GitClone["git clone --recursive"]
        GitModules[".gitmodules<br/>(submodule config)"]
        RepoFiles["disasm.pro/<br/>(main files)"]
        KeystoneSubmodule["keystone/<br/>(submodule)"]
    end
    
    subgraph "Build Artifacts"
        KeystoneSO["libkeystone.so<br/>(/usr/local/lib)"]
        KeystonePy["keystone module<br/>(site-packages)"]
    end
    
    subgraph "Python Dependencies"
        RequirementsTxt["requirements.txt"]
        FlaskPkg["Flask package"]
        SocketIOPkg["Flask-SocketIO package"]
        SessionPkg["Flask-Session package"]
        CapstonePkg["capstone package"]
    end
    
    subgraph "Runtime"
        NinjaEntry["ninja.py<br/>(executable)"]
        AppInit["app/__init__.py<br/>(imports modules)"]
    end
    
    GitClone --> GitModules
    GitModules --> KeystoneSubmodule
    GitClone --> RepoFiles
    
    KeystoneSubmodule -->|"make-share.sh<br/>make install"| KeystoneSO
    KeystoneSubmodule -->|"make install3"| KeystonePy
    
    RepoFiles --> RequirementsTxt
    RequirementsTxt -->|"pip3 install"| FlaskPkg
    RequirementsTxt -->|"pip3 install"| SocketIOPkg
    RequirementsTxt -->|"pip3 install"| SessionPkg
    RequirementsTxt -->|"pip3 install"| CapstonePkg
    
    KeystoneSO --> AppInit
    KeystonePy --> AppInit
    FlaskPkg --> AppInit
    SocketIOPkg --> AppInit
    SessionPkg --> AppInit
    CapstonePkg --> AppInit
    
    NinjaEntry --> AppInit
```

**Dependency Installation Chain** - Maps installation steps to actual files and build artifacts, showing how components depend on each other.

Sources: [README.md:20-58](), [.gitmodules:1-3]()

---

