<!-- source: DeepWiki mcp.deepwiki.com · repo foundryzero/binder-trace · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [README.md](README.md)

</details>



This page guides you through the complete installation and setup process for binder-trace, including installing the Python package on your host machine and configuring frida-server on your Android device. For information on running binder-trace after installation, see [Usage Guide](#3). For details on Android version compatibility and structure files, see [Android Version Compatibility](#3.2).

---

## Prerequisites

The following components must be available before installing binder-trace:

| Component | Requirement | Verification Command |
|-----------|-------------|---------------------|
| **Python** | Version ≥ 3.9 | `python --version` |
| **Android Device** | Rooted device or emulator | `adb root` |
| **ADB** | Android Debug Bridge | `adb devices` |
| **Network Access** | For PyPI package download | - |

**Sources:** [README.md:14-21]()

---

## Installation Architecture

The following diagram shows what gets installed where during the setup process:

```mermaid
graph TB
    subgraph HostMachine["Host Machine"]
        PyPI["PyPI Registry<br/>pypi.org"]
        PipInstall["pip install<br/>binder-trace"]
        PythonPkg["Python Package<br/>binder_trace/"]
        
        subgraph InstalledComponents["Installed Components"]
            MainModule["__main__.py<br/>CLI entry point"]
            Generator["generator.py<br/>FridaInjector"]
            Parser["parsing.py<br/>Parsing engine"]
            JSHook["js/interceptbinder.js<br/>Binder hook"]
            Structs["structs/<br/>android-X.X.X_rXX/"]
            Config["config.json<br/>Filter configuration"]
        end
        
        FridaRelease["GitHub<br/>frida/frida/releases"]
        FridaBinary["frida-server<br/>binary download"]
    end
    
    subgraph AndroidDevice["Android Device / Emulator"]
        ADB["ADB Connection"]
        TmpDir["/data/local/tmp/"]
        FridaServer["frida-server<br/>running process"]
        RootAccess["Root Access<br/>Required"]
    end
    
    PyPI --> PipInstall
    PipInstall --> PythonPkg
    PythonPkg --> InstalledComponents
    
    FridaRelease --> FridaBinary
    FridaBinary --> ADB
    ADB --> TmpDir
    TmpDir --> FridaServer
    RootAccess -.->|enables| ADB
    RootAccess -.->|enables| FridaServer
    
    Generator -.->|communicates with| FridaServer
    JSHook -.->|injected by| FridaServer
```

**Diagram: Installation Component Distribution**

**Sources:** [README.md:19-43](), [.github/workflows/publish.yml:1-58]()

---

## Host Machine Installation

### Step 1: Install Optional Dependencies (Linux Only)

For clipboard functionality on Linux systems, install either `xclip` or `xsel`:

```bash
sudo apt-get install xclip
# OR
sudo apt-get install xsel
```

These packages enable the copy-to-clipboard feature (Ctrl+C) within the binder-trace TUI. They are not required for core functionality.

**Sources:** [README.md:23-26]()

### Step 2: Install binder-trace from PyPI

Install the latest version of binder-trace using pip:

```bash
pip install binder-trace
```

This command downloads and installs the binder-trace package along with its Python dependencies, including the frida client library. The package is built and published automatically via the GitHub Actions workflow defined in [.github/workflows/publish.yml:6-58]().

The installation provides the `binder-trace` command-line interface, which serves as the entry point defined in [binder_trace/__main__.py]().

**Sources:** [README.md:28-29](), [.github/workflows/publish.yml:32-38]()

### Step 3: Verify Frida Client Version

Check which version of the frida Python package was installed:

```bash
pip list | grep frida
```

Example output:
```
frida                16.1.4
frida-tools          12.2.1
```

Note the **exact version number** of the `frida` package (e.g., `16.1.4`). This version must match the frida-server binary installed on your Android device.

**Sources:** [README.md:31-32]()

---

## Android Device Setup

### Step 4: Download Matching frida-server Binary

The frida-server version **must exactly match** the frida Python client version:

1. Navigate to the [frida releases page](https://github.com/frida/frida/releases)
2. Locate the release matching your frida version (e.g., `16.1.4`)
3. Download the appropriate binary for your device architecture:
   - `frida-server-VERSION-android-arm64` for 64-bit ARM devices (most modern devices)
   - `frida-server-VERSION-android-arm` for 32-bit ARM devices
   - `frida-server-VERSION-android-x86_64` for x86_64 emulators
   - `frida-server-VERSION-android-x86` for x86 emulators

**Sources:** [README.md:33-33]()

### Step 5: Deploy frida-server to Device

The following sequence diagram illustrates the deployment process:

```mermaid
sequenceDiagram
    participant User
    participant ADB["adb"]
    participant Device["Android Device<br/>/data/local/tmp/"]
    participant Frida["frida-server<br/>process"]
    
    User->>ADB: adb root
    ADB->>Device: Restart adbd as root
    Device-->>ADB: Root access granted
    
    User->>ADB: adb push frida-server /data/local/tmp
    ADB->>Device: Transfer binary
    Device-->>ADB: Transfer complete
    
    User->>ADB: adb shell
    ADB->>Device: Open shell session
    
    User->>Device: chmod u+x /data/local/tmp/frida-server
    Device->>Device: Set execute permission
    
    User->>Device: /data/local/tmp/frida-server
    Device->>Frida: Start frida-server
    Frida-->>Device: Listening on TCP port 27042
    
    Note over Frida: frida-server running<br/>Ready for connections
```

**Diagram: frida-server Deployment Sequence**

Execute the following commands on your host machine:

```bash
# Enable root access for adb
adb root

# Push frida-server to device
adb push frida-server /data/local/tmp

# Open shell on device
adb shell

# Inside the device shell:
chmod u+x /data/local/tmp/frida-server
/data/local/tmp/frida-server
```

After executing the final command, frida-server will start and display:
```
Frida server running on 0.0.0.0:27042
```

Leave this terminal running. The frida-server process must remain active for binder-trace to function. The server listens on TCP port 27042 and accepts connections from the frida client library used by [generator.py]().

**Sources:** [README.md:34-43]()

---

## Verification

### Verify binder-trace Installation

Check that the binder-trace command is available:

```bash
binder-trace -h
```

This should display the help message showing all available command-line arguments. The entry point is defined in [binder_trace/__main__.py]().

### Verify Device Connection

List connected Android devices:

```bash
adb devices
```

Expected output:
```
List of devices attached
emulator-5554   device
```

If your device shows "unauthorized", accept the USB debugging prompt on the device.

### Verify Root Access

Confirm ADB has root access:

```bash
adb root
adb shell id
```

Expected output should include `uid=0(root)`.

### Verify frida-server is Running

From your host machine, list processes using frida-ps:

```bash
frida-ps -U
```

If this command returns a list of processes, frida-server is running correctly and accepting connections. The `-U` flag targets the USB-connected device.

**Sources:** [README.md:46-58](), [README.md:64-78]()

---

## Installation Workflow

The complete installation workflow, from package build to runtime execution:

```mermaid
flowchart TD
    Start["Developer pushes Git tag"]
    
    subgraph CI["GitHub Actions Workflow<br/>.github/workflows/publish.yml"]
        Checkout["Checkout repository"]
        SetupPy["Setup Python 3.10"]
        InstallWheel["Install wheel package"]
        UpdateVer["Update version in setup.py<br/>Replace VERSION_PLACEHOLDER"]
        Build["python setup.py bdist_wheel"]
        Publish["Publish to PyPI<br/>Trusted Publishing"]
        Release["Create GitHub Release<br/>Upload .whl artifact"]
    end
    
    subgraph UserInstall["End User Installation"]
        PipInstall["pip install binder-trace"]
        DownloadPyPI["Download from PyPI"]
        InstallPkg["Install to site-packages"]
        CLIAvailable["binder-trace command available"]
    end
    
    subgraph Runtime["Runtime Execution"]
        UserRun["binder-trace -d device -n proc -a 11"]
        MainEntry["__main__.py<br/>parse arguments"]
        LoadStructs["Load structs/android-11.0.0_r48/"]
        InitFrida["generator.py<br/>FridaInjector.__init__"]
        InjectJS["Inject js/interceptbinder.js"]
        StartParsing["parsing.on_message<br/>Process transactions"]
    end
    
    Start --> Checkout
    Checkout --> SetupPy
    SetupPy --> InstallWheel
    InstallWheel --> UpdateVer
    UpdateVer --> Build
    Build --> Publish
    Build --> Release
    
    Publish --> PipInstall
    PipInstall --> DownloadPyPI
    DownloadPyPI --> InstallPkg
    InstallPkg --> CLIAvailable
    
    CLIAvailable --> UserRun
    UserRun --> MainEntry
    MainEntry --> LoadStructs
    MainEntry --> InitFrida
    InitFrida --> InjectJS
    InjectJS --> StartParsing
```

**Diagram: Complete Installation and Execution Workflow**

This diagram traces the path from source code to running application:

1. **CI Stage**: When a Git tag is pushed, [.github/workflows/publish.yml]() builds a wheel distribution using [setup.py]() and publishes to PyPI
2. **User Install Stage**: Users run `pip install binder-trace`, which downloads from PyPI and makes the CLI available
3. **Runtime Stage**: When users execute `binder-trace`, the flow proceeds through [\_\_main\_\_.py]() → [generator.py]() → [js/interceptbinder.js]() → [parsing.py]()

**Sources:** [.github/workflows/publish.yml:1-58](), [README.md:28-43](), [README.md:59-78]()

---

## Troubleshooting

### frida-server Version Mismatch

**Symptom:** Error when running binder-trace: `Failed to spawn: unable to communicate with remote frida-server`

**Solution:** Ensure frida client and server versions match exactly:
```bash
pip list | grep frida  # Check client version
```
Download the matching frida-server binary from the releases page.

### ADB Connection Issues

**Symptom:** `adb devices` shows device as "offline" or "unauthorized"

**Solution:**
1. Accept the USB debugging prompt on the device
2. Run `adb kill-server && adb start-server`
3. For emulators, ensure the emulator is fully booted

### Root Access Denied

**Symptom:** `adb root` returns `adbd cannot run as root in production builds`

**Solution:** The device must be rooted or use an emulator with root access. Production devices typically cannot be rooted without unlocking the bootloader.

### frida-server Permission Denied

**Symptom:** `/data/local/tmp/frida-server: Permission denied`

**Solution:** Ensure the execute permission was set:
```bash
adb shell chmod u+x /data/local/tmp/frida-server
```

### Missing Python Dependencies

**Symptom:** `ModuleNotFoundError: No module named 'frida'`

**Solution:** Reinstall binder-trace, which includes all dependencies:
```bash
pip install --force-reinstall binder-trace
```

**Sources:** [README.md:34-43]()

---

## Next Steps

After successful installation:

1. **Learn basic usage**: See [Usage Guide](#3) for command-line arguments and starting your first trace
2. **Configure filtering**: See [Configuration and Filtering](#3.1) to customize which Binder transactions are displayed
3. **Understand version requirements**: See [Android Version Compatibility](#3.2) to learn about structure file matching

**Sources:** [README.md:46-153]()

---

