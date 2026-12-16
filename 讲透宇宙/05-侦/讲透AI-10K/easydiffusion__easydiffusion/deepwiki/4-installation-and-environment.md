<!-- source: DeepWiki mcp.deepwiki.com · repo easydiffusion/easydiffusion · page 4 Installation and Environment · fetched 2026-11-19 -->

# Installation and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/config-v3.jpg](media/config-v3.jpg)
- [media/ding.mp3](media/ding.mp3)
- [scripts/on_env_start.bat](scripts/on_env_start.bat)
- [scripts/on_env_start.sh](scripts/on_env_start.sh)
- [scripts/on_sd_start.bat](scripts/on_sd_start.bat)
- [scripts/on_sd_start.sh](scripts/on_sd_start.sh)

</details>



This document covers the installation process and environment setup for Easy Diffusion, explaining how the system bootstraps itself, manages dependencies, and prepares the runtime environment. For information about developing your own environment for contributing to the project, see [Development Environment Setup](#5.1).

## Overview

Easy Diffusion is designed for effortless installation across Windows, Linux, and macOS platforms with minimal technical knowledge required. The installation process handles all necessary dependencies, environment configuration, and initial setup automatically.

```mermaid
flowchart TD
    start["User Downloads Package"] --> detect{OS Detection}
    detect -->|Windows| windows["Run Easy-Diffusion-Windows.exe"]
    detect -->|Linux/Mac| unix["Extract zip & Run start.sh"]
    
    windows --> nsis["NSIS Installer Process"]
    nsis --> extractWin["Extract Files"]
    extractWin --> bootstrapWin["on_env_start.bat"]
    
    unix --> extractUnix["Extract Files"]
    extractUnix --> bootstrapUnix["on_env_start.sh"]
    
    bootstrapWin --> checkEnvWin["Environment Setup"]
    bootstrapUnix --> checkEnvUnix["Environment Setup"]
    
    checkEnvWin --> startScriptWin["on_sd_start.bat"]
    checkEnvUnix --> startScriptUnix["on_sd_start.sh"]
    
    startScriptWin --> checkModulesWin["check_modules.py"]
    startScriptUnix --> checkModulesUnix["check_modules.py"]
    
    checkModulesWin --> launchWin["Launch Server"]
    checkModulesUnix --> launchUnix["Launch Server"]
```

Sources: [scripts/on_env_start.bat](), [scripts/on_env_start.sh](), [scripts/on_sd_start.bat](), [scripts/on_sd_start.sh](), [README.md:14-47]()

## Hardware Requirements

The system requirements vary slightly depending on the platform:

| Platform | GPU Support | Minimum RAM | Storage |
|----------|-------------|-------------|---------|
| Windows  | NVIDIA¹ or AMD (min 2GB VRAM), or CPU | 8GB | 25GB |
| Linux    | NVIDIA¹ or AMD² (min 2GB VRAM), or CPU | 8GB | 25GB |
| Mac      | M1/M2/M3/M4 or AMD (Intel Mac), or CPU | 8GB | 25GB |

¹ CUDA Compute capability level of 3.7 or higher required.  
² ROCm 5.2 (or newer) support required.

Sources: [README.md:23-32]()

## Installation Process

### Windows Installation

```mermaid
flowchart TD
    download["User Downloads Easy-Diffusion-Windows.exe"] --> run["Run Installer"]
    run --> smartscreen{Windows SmartScreen?}
    smartscreen -->|Block| moreInfo["Click 'More info'"]
    moreInfo --> runAnyway["Click 'Run anyway'"]
    smartscreen -->|No Block| continue["Continue Installation"]
    runAnyway --> continue
    continue --> extract["Extract Files to Installation Directory"]
    extract --> createShortcuts["Create Shortcuts"]
    createShortcuts --> finish["Installation Complete"]
    finish --> launch["Run 'Easy Diffusion' from Start Menu or Desktop"]
```

For Windows, the installation process uses an NSIS installer that:
1. Extracts necessary files to the installation directory
2. Creates shortcuts in the Start Menu and optionally on the desktop
3. Prepares the environment for first launch

**Note:** It's recommended to install at the top level of a drive (e.g., `C:\EasyDiffusion`) on Windows 10 to avoid file path length limitations.

Sources: [README.md:36-42]()

### Linux/Mac Installation

```mermaid
flowchart TD
    download["User Downloads ZIP Package"] --> extract["Extract 'easy-diffusion' folder"]
    extract --> terminal["Open Terminal"]
    terminal --> navigate["Navigate to extracted directory"]
    navigate --> run["Run './start.sh' or 'bash start.sh'"]
    run --> bootstrap["Bootstrap Environment"]
    bootstrap --> launch["Launch Application"]
```

For Linux and Mac systems, the installation involves:
1. Extracting the downloaded ZIP file
2. Running the start script which handles environment setup and dependency installation

Sources: [README.md:44-47](), [scripts/on_env_start.sh:1-62]()

## Startup Process

The startup process is a carefully orchestrated sequence that bridges installation and runtime, ensuring all dependencies are present and correctly configured.

```mermaid
sequenceDiagram
    participant User as "User"
    participant Launcher as "Start Script"
    participant EnvStart as "on_env_start"
    participant SDStart as "on_sd_start"
    participant CheckModules as "check_modules.py"
    participant Server as "Uvicorn Server"
    
    User->>Launcher: Execute
    Launcher->>EnvStart: Run script
    EnvStart->>EnvStart: Clone/update repository
    EnvStart->>EnvStart: Copy UI files
    EnvStart->>SDStart: Execute
    SDStart->>SDStart: Set environment variables
    SDStart->>SDStart: Configure paths
    SDStart->>CheckModules: Install dependencies
    CheckModules->>CheckModules: Check required modules
    CheckModules->>CheckModules: Install missing packages
    CheckModules->>Server: Launch uvicorn
    Server->>User: Open browser UI
```

### Bootstrap Sequence

The bootstrap sequence is the initial part of the startup process:

1. The user executes the appropriate start script for their platform
2. The system checks if this is a first-time run or an update
3. For first-time runs, it clones the Easy Diffusion repository
4. For updates, it pulls the latest changes from the configured branch
5. UI files and scripts are copied to the appropriate locations

Sources: [scripts/on_env_start.bat:43-76](), [scripts/on_env_start.sh:27-59]()

### Environment Configuration

```mermaid
flowchart TD
    start["Start Application"] --> configCheck["Check for config files"]
    configCheck --> load["Load configuration"]
    load --> setEnv["Set environment variables"]
    setEnv --> pythonPath["Configure PYTHONPATH"]
    pythonPath --> condaActivate["Activate conda environment"]
    condaActivate --> checkEnv["Check environment status"]
    checkEnv --> dirs["Create necessary directories"]
    dirs --> paths["Configure system paths"]
```

During startup, the system:

1. Looks for configuration files (`config.bat`/`config.sh` and `user_config.bat`/`user_config.sh`)
2. Sets up environment variables including `PYTHONPATH` and conda paths
3. Configures necessary directories and temporary paths
4. Ensures proper activation of the conda environment

Sources: [scripts/on_env_start.bat:1-42](), [scripts/on_env_start.sh:1-26](), [scripts/on_sd_start.bat:10-67](), [scripts/on_sd_start.sh:10-52]()

## Dependency Management

The system uses an automated dependency management approach through the `check_modules.py` script, which:

1. Checks for required Python packages
2. Installs or updates missing or outdated packages
3. Ensures compatible versions are used

This process happens during each startup to make sure the environment is correctly configured.

```mermaid
flowchart TD
    checkModules["check_modules.py"] --> parseArgs["Parse command line arguments"]
    parseArgs --> checkTorch["Check PyTorch installation"]
    checkTorch --> checkSDK["Check sdkit dependencies"]
    checkSDK --> checkOther["Check other dependencies"]
    checkOther --> installMissing["Install missing packages"]
    installMissing --> updateOutdated["Update outdated packages"]
    updateOutdated --> launch["Launch application if requested"]
```

Key dependencies that are managed include:
- PyTorch and torchruntime
- sdkit (Stable Diffusion toolkit)
- FastAPI and Uvicorn for the web server
- Required AI model libraries

Sources: [scripts/on_sd_start.bat:70-76](), [scripts/on_sd_start.sh:50-54]()

## File Structure and Code Organization

The installation creates a specific file structure that supports the application runtime:

```mermaid
flowchart TD
    root["Root Directory"] --> scripts["scripts/"]
    root --> ui["ui/"]
    root --> sdUI["sd-ui-files/"]
    root --> models["models/"]
    root --> tmp["tmp/"]
    root --> profiles["profile/"]
    
    scripts --> onEnvStart["on_env_start scripts"]
    scripts --> onSDStart["on_sd_start scripts"]
    scripts --> checkModules["check_modules.py"]
    scripts --> getConfig["get_config.py"]
    
    sdUI --> repoFiles["Repository Files"]
    
    models --> stableDiffusion["stable-diffusion/"]
    models --> vae["vae/"]
    models --> lora["lora/"]
    models --> controlnet["controlnet/"]
    
    ui --> frontend["Frontend Files"]
    ui --> plugins["plugins/"]
```

During installation and first run, the system creates these directories and populates them with necessary files. The `sd-ui-files` directory contains the cloned repository, while other directories are used for the runtime environment.

Sources: [scripts/on_env_start.bat:6-9](), [scripts/on_env_start.sh:3-8](), [scripts/on_sd_start.bat:3-10]()

## Uninstallation

Easy Diffusion provides a straightforward uninstallation process:

1. Simply delete the installation directory (e.g., `EasyDiffusion` folder)
2. No registry entries or system-wide files are created during installation

Sources: [README.md:49-50]()

## Platform-Specific Considerations

### Windows

On Windows, the system:
- Uses batch scripts for environment setup and application launching
- Sets Windows-specific environment variables
- Handles path length limitations that can affect Windows installations

Sources: [scripts/on_env_start.bat:31-40](), [scripts/on_sd_start.bat:15-21]()

### Linux/Mac

For Linux and Mac systems:
- Shell scripts handle environment setup and launch
- Platform-specific environment variables are configured
- Different GPU support is provided based on hardware detection

Sources: [scripts/on_env_start.sh](), [scripts/on_sd_start.sh]()

## Troubleshooting

Common installation issues include:
- Windows path length limitations
- Missing GPU drivers or incompatible versions
- Conda activation failures
- Network issues when downloading dependencies

The system provides error messages with troubleshooting suggestions when problems occur, including references to:
- The troubleshooting wiki
- Discord community for assistance
- GitHub issue reporting

Sources: [scripts/on_sd_start.bat:29-32](), [scripts/on_env_start.bat:62-66]()

## Update Mechanism

Easy Diffusion includes an auto-update mechanism:

```mermaid
flowchart TD
    start["Start Application"] --> configRead["Read config.yaml"]
    configRead --> branchCheck["Check update_branch setting"]
    branchCheck --> gitCheck["Check if repository exists"]
    
    gitCheck -->|Yes| update["Update from Git"]
    gitCheck -->|No| clone["Clone Repository"]
    
    update --> stash["Git stash changes"]
    stash --> reset["Git reset --hard"]
    reset --> checkout["Git checkout branch"]
    checkout --> pull["Git pull"]
    
    clone --> markInstalled["Mark as installed"]
    pull --> copyFiles["Copy updated files"]
    markInstalled --> copyFiles
    
    copyFiles --> continue["Continue startup"]
```

The update process:
1. Reads the configuration to determine which branch to use (default: `main`)
2. Updates the local repository from GitHub or clones it if it doesn't exist
3. Copies updated files to their proper locations before continuing the startup process

Sources: [scripts/on_env_start.bat:19-27](), [scripts/on_env_start.bat:43-67](), [scripts/on_env_start.sh:19-48]()

## Conclusion

The installation and environment setup for Easy Diffusion is designed to provide a seamless experience across platforms while handling complex dependencies automatically. The system uses a combination of platform-specific scripts and Python-based dependency management to ensure that users can quickly get started with Stable Diffusion without manual configuration.

---

