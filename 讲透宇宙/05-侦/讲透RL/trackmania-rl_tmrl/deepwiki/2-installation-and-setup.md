<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 2 Installation and Setup · fetched 2026-12-07 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [readme/Install.md](readme/Install.md)
- [readme/get_started.md](readme/get_started.md)
- [readme/install_linux.md](readme/install_linux.md)
- [readme/reference_guide.md](readme/reference_guide.md)
- [setup.py](setup.py)
- [tmrl/config/config_constants.py](tmrl/config/config_constants.py)
- [tmrl/config/config_objects.py](tmrl/config/config_objects.py)
- [tmrl/networking.py](tmrl/networking.py)
- [tmrl/tools/init_package/__init__.py](tmrl/tools/init_package/__init__.py)
- [tmrl/tools/init_package/init_pywin32.py](tmrl/tools/init_package/init_pywin32.py)
- [tmrl/tools/init_package/init_tmrl.py](tmrl/tools/init_package/init_tmrl.py)
- [tmrl/tools/record.py](tmrl/tools/record.py)

</details>



This page guides you through installing the TMRL library, its dependencies, and initializing the `TmrlData` folder. It covers prerequisites, the main installation process, and verification steps that apply across all platforms.

For platform-specific instructions, see [Windows Installation](#2.1) or [Linux Installation](#2.2). For details about the TmrlData folder organization, see [TmrlData Folder Structure](#2.3). For configuring TMRL after installation, see [Configuration System](#4).

---

## Prerequisites

TMRL requires the following base dependencies:

| Requirement | Details |
|-------------|---------|
| **Python** | Version >= 3.7 (checked at [setup.py:16-17]()) |
| **Operating System** | Windows or Linux |
| **NVIDIA GPU** | Required only on training computer (CUDA support) |
| **TrackMania 2020** | Required only on machines running the environment |
| **OpenPlanet** | Required only on machines running TrackMania environment |

**Important**: TMRL can be installed on machines that will only run the `Trainer` (e.g., HPC cluster) without TrackMania or OpenPlanet. Only machines running `RolloutWorker` or testing commands require the game.

Sources: [setup.py:16-17](), [readme/Install.md:1-4]()

---

## Installation Process

### Core Installation via pip

```mermaid
flowchart TD
    PIP["pip install tmrl"]
    CheckPython["Check Python >= 3.7<br/>[setup.py:16-17]"]
    PlatformDetect["Detect Platform<br/>[setup.py:129-134]"]
    
    InstallCore["Install Core Dependencies<br/>numpy, torch, gymnasium,<br/>rtgym, wandb, etc.<br/>[setup.py:111-126]"]
    
    InstallWindows["Install Windows Dependencies<br/>pywin32>=303<br/>vgamepad<br/>[setup.py:130-131]"]
    
    InstallLinux["Install Linux Dependencies<br/>mss<br/>vgamepad>=0.1.0<br/>[setup.py:133-134]"]
    
    CheckTmrlFolder{"TmrlData folder<br/>exists?<br/>[setup.py:47]"}
    
    CreateFolders["Create Folder Structure<br/>checkpoints, dataset,<br/>reward, weights, config<br/>[setup.py:48-57]"]
    
    DownloadResources["Download resources.zip<br/>from GitHub release<br/>[setup.py:24, 61]"]
    
    ExtractResources["Extract resources<br/>[setup.py:64-65]"]
    
    CopyFiles["Copy Files:<br/>config.json → config/<br/>reward.pkl → reward/<br/>*.tmod → weights/<br/>[setup.py:72-75]"]
    
    WindowsOpenPlanet{"Windows +<br/>OpenplanetNext<br/>exists?<br/>[setup.py:78-81]"}
    
    CopyPlugins["Copy OpenPlanet Plugins<br/>TMRL_GrabData.op<br/>TMRL_SaveGhost.op<br/>[setup.py:97-100]"]
    
    Complete["Installation Complete"]
    
    PIP --> CheckPython
    CheckPython --> PlatformDetect
    PlatformDetect -->|"Windows"| InstallWindows
    PlatformDetect -->|"Linux"| InstallLinux
    PlatformDetect --> InstallCore
    InstallWindows --> CheckTmrlFolder
    InstallLinux --> CheckTmrlFolder
    InstallCore --> CheckTmrlFolder
    
    CheckTmrlFolder -->|"No"| CreateFolders
    CheckTmrlFolder -->|"Yes"| Complete
    
    CreateFolders --> DownloadResources
    DownloadResources --> ExtractResources
    ExtractResources --> CopyFiles
    CopyFiles --> WindowsOpenPlanet
    
    WindowsOpenPlanet -->|"Yes"| CopyPlugins
    WindowsOpenPlanet -->|"No"| Complete
    CopyPlugins --> Complete
```

**Installation Flow: setup.py execution during pip install**

Sources: [setup.py:1-169]()

### Step-by-Step Installation

1. **Install TMRL from PyPI:**

```bash
pip install tmrl
```

This command triggers [setup.py]() which installs all dependencies based on your platform.

2. **Validate Installation:**

```bash
python -m tmrl --install
```

This command performs two functions:
- Displays the location of your `TmrlData` folder
- Re-initializes the `TmrlData` folder if it was deleted

The validation process is handled by [tmrl/tools/init_package/init_tmrl.py:17-115](), which downloads and extracts resources if the folder doesn't exist at [Path.home() / "TmrlData"]() (defined at [tmrl/config/config_constants.py:19]()).

Sources: [readme/Install.md:43-55](), [tmrl/tools/init_package/init_tmrl.py:17-122]()

---

## TmrlData Folder Initialization

```mermaid
flowchart LR
    subgraph "Home Directory"
        Home["~/"]
    end
    
    subgraph "TmrlData Folder<br/>[config_constants.py:19]"
        Root["TmrlData/"]
        
        subgraph Subfolders
            Checkpoints["checkpoints/<br/>[setup.py:48]<br/>Trainer state"]
            Weights["weights/<br/>[setup.py:51]<br/>Model files (.tmod)"]
            Reward["reward/<br/>[setup.py:50]<br/>reward.pkl"]
            Dataset["dataset/<br/>[setup.py:49]<br/>Custom datasets"]
            Config["config/<br/>[setup.py:52]<br/>config.json"]
            Resources["resources/<br/>Temporary extraction"]
        end
    end
    
    Home --> Root
    Root --> Checkpoints
    Root --> Weights
    Root --> Reward
    Root --> Dataset
    Root --> Config
    Root --> Resources
```

**TmrlData Folder Structure: Created during installation**

When `TmrlData` doesn't exist, the installation process:

1. **Creates Directory Structure** at [setup.py:48-57]():
   - `checkpoints/` - Stores `TrainingOffline` checkpoint files
   - `dataset/` - For custom replay buffer datasets
   - `reward/` - Contains `reward.pkl` checkpoint array
   - `weights/` - Stores `ActorModule` weight files (`.tmod`)
   - `config/` - Contains `config.json` configuration file

2. **Downloads Resources** from GitHub ([setup.py:24, 61]()):
   ```python
   RESOURCES_URL = "https://github.com/trackmania-rl/tmrl/releases/download/v0.6.0/resources.zip"
   ```

3. **Extracts and Copies Files** ([setup.py:64-75]()):
   - `config.json` → `config/`
   - `reward.pkl` → `reward/`
   - `SAC_4_LIDAR_pretrained.tmod` → `weights/`
   - `SAC_4_imgs_pretrained.tmod` → `weights/`

Sources: [setup.py:42-76](), [tmrl/config/config_constants.py:19-28]()

### File Paths in Configuration

The `TmrlData` folder location is referenced throughout the codebase:

| Constant | Definition | Path |
|----------|------------|------|
| `TMRL_FOLDER` | [config_constants.py:19]() | `Path.home() / "TmrlData"` |
| `CHECKPOINTS_FOLDER` | [config_constants.py:24]() | `TMRL_FOLDER / "checkpoints"` |
| `WEIGHTS_FOLDER` | [config_constants.py:27]() | `TMRL_FOLDER / "weights"` |
| `REWARD_FOLDER` | [config_constants.py:26]() | `TMRL_FOLDER / "reward"` |
| `CONFIG_FOLDER` | [config_constants.py:28]() | `TMRL_FOLDER / "config"` |
| `CONFIG_FILE` | [config_constants.py:30]() | `CONFIG_FOLDER / "config.json"` |

Sources: [tmrl/config/config_constants.py:19-32]()

---

## Platform-Specific Dependencies

The installation process automatically detects your platform and installs appropriate dependencies:

```mermaid
flowchart TD
    Setup["setup.py Installation"]
    
    Platform{"platform.system()<br/>[setup.py:129]"}
    
    Windows["Windows Dependencies"]
    Linux["Linux Dependencies"]
    
    PyWin32["pywin32>=303<br/>[setup.py:130]<br/>Windows API access"]
    VGamepadWin["vgamepad<br/>[setup.py:131]<br/>Virtual gamepad"]
    
    MSS["mss<br/>[setup.py:133]<br/>Screenshot capture"]
    VGamepadLinux["vgamepad>=0.1.0<br/>[setup.py:134]<br/>uinput-based gamepad"]
    
    PyWin32Post["pywin32_postinstall.py<br/>[init_pywin32.py]<br/>System DLL registration"]
    
    Setup --> Platform
    Platform -->|"Windows"| Windows
    Platform -->|"Linux"| Linux
    
    Windows --> PyWin32
    Windows --> VGamepadWin
    PyWin32 --> PyWin32Post
    
    Linux --> MSS
    Linux --> VGamepadLinux
```

**Platform-Specific Dependency Installation**

### Windows-Specific

On Windows, TMRL installs:
- **pywin32>=303** ([setup.py:130]()): Provides Windows API access for window manipulation
- **vgamepad** ([setup.py:131]()): Creates virtual Xbox 360 controller for game input

The pywin32 installation requires post-installation setup handled by [tmrl/tools/init_package/init_pywin32.py](), which:
- Copies DLLs to system directories ([init_pywin32.py:438-455]())
- Registers COM objects ([init_pywin32.py:238-254]())
- Creates Python shortcuts ([init_pywin32.py:545-570]())

### Linux-Specific

On Linux, TMRL installs:
- **mss** ([setup.py:133]()): Fast screenshot capture library
- **vgamepad>=0.1.0** ([setup.py:134]()): Virtual gamepad using `uinput` kernel module

Additional manual setup is required on Linux (see [Linux Installation](#2.2)):
- Grant access to `/dev/uinput`
- Install `xdotool` for window management
- Setup TrackMania via Steam/Proton
- Install OpenPlanet plugins manually

Sources: [setup.py:129-134](), [tmrl/tools/init_package/init_pywin32.py:407-584](), [readme/install_linux.md]()

---

## OpenPlanet Plugin Installation

```mermaid
flowchart TD
    Setup["Installation Process"]
    
    WindowsCheck{"Windows +<br/>OpenplanetNext<br/>folder exists?<br/>[setup.py:78-81]"}
    
    FindPlugins["Locate Plugin Files<br/>resources/Plugins/<br/>TMRL_GrabData.op<br/>TMRL_SaveGhost.op<br/>[setup.py:97-98]"]
    
    RemoveOld["Remove Old Script Files<br/>Plugin_GrabData_0_1.as<br/>Plugin_GrabData_0_2.as<br/>[setup.py:87-93]"]
    
    CopyNew["Copy .op Files to<br/>OpenplanetNext/Plugins/<br/>[setup.py:99-100]"]
    
    WarnUser["Print Warning:<br/>Manual copy required<br/>[setup.py:107-108]"]
    
    LinuxManual["Linux: Manual Installation<br/>Copy to Proton prefix<br/>[install_linux.md:95-96]"]
    
    Complete["Plugins Installed"]
    
    Setup --> WindowsCheck
    WindowsCheck -->|"Yes"| FindPlugins
    WindowsCheck -->|"No"| WarnUser
    
    FindPlugins --> RemoveOld
    RemoveOld --> CopyNew
    CopyNew --> Complete
    
    WarnUser --> Complete
    
    Setup -->|"Linux"| LinuxManual
    LinuxManual --> Complete
```

**OpenPlanet Plugin Installation Process**

The OpenPlanet plugins are essential for TrackMania integration:

| Plugin | Purpose |
|--------|---------|
| `TMRL_GrabData.op` | Socket server (port 9000) that streams game state data |
| `TMRL_SaveGhost.op` | Records race replays for creating videos |

**Windows Automatic Installation:**

The installation attempts to automatically copy plugins to `~/OpenplanetNext/Plugins/` ([setup.py:78-108]()):
1. Checks if `OpenplanetNext` folder exists in home directory
2. Removes legacy `.as` script files
3. Copies `.op` plugin files from `TmrlData/resources/Plugins/`

**Linux Manual Installation:**

On Linux with Steam/Proton, plugins must be copied manually to the Proton prefix ([readme/install_linux.md:95-96]()):
```bash
cd ~/.steam/steam/steamapps/compatdata/xxxxxxx/pfx/drive_c/users/steamuser
cp ~/TmrlData/resources/Plugins/TMRL_GrabData.op OpenplanetNext/Plugins/.
```

Sources: [setup.py:77-108](), [readme/install_linux.md:33-46, 93-99]()

---

## Post-Installation Verification

After installation, verify the setup before training:

### 1. Check TmrlData Location

```bash
python -m tmrl --install
```

Output shows the `TmrlData` folder path and confirms initialization.

Sources: [readme/Install.md:110-122]()

### 2. Test Pre-trained Models

```bash
python -m tmrl --test
```

This command ([networking.py]() called via CLI):
- Loads a pre-trained model from `weights/` folder
- Creates a `RolloutWorker` in standalone mode ([networking.py:502]())
- Deploys the policy in the TrackMania environment
- Does not collect samples or connect to server

Sources: [readme/get_started.md:106-112]()

### 3. Verify Environment Connection

```bash
python -m tmrl --check-environment
```

This command:
- Tests communication with OpenPlanet plugin
- Displays observations (screenshots or LIDAR)
- Shows computed rewards in real-time
- Useful for debugging camera settings and reward function

Sources: [readme/get_started.md:167-173]()

### 4. Check OpenPlanet Plugin Status

Launch TrackMania 2020, press `F3` to open OpenPlanet menu, navigate to `Developer > (Re)load plugin > TMRL Grab Data`. The logs should show "waiting for incoming connection".

Sources: [readme/Install.md:119-122]()

---

## Configuration File Initialization

The `config.json` file is automatically copied during installation from resources:

```mermaid
flowchart LR
    Resources["resources/<br/>config.json<br/>[setup.py:72]"]
    
    ConfigFolder["TmrlData/config/<br/>config.json<br/>[config_constants.py:30-31]"]
    
    Loaded["TMRL_CONFIG dict<br/>[config_constants.py:32]"]
    
    Constants["config_constants.py<br/>Variables like RUN_NAME,<br/>PORT, WANDB_PROJECT"]
    
    Objects["config_objects.py<br/>Partial objects:<br/>ENV_CLS, MEMORY,<br/>AGENT, TRAINER"]
    
    Resources -->|"copy2()"| ConfigFolder
    ConfigFolder -->|"json.load()"| Loaded
    Loaded --> Constants
    Loaded --> Objects
```

**Configuration Flow: From installation to runtime**

The configuration system is initialized in two stages:

1. **Installation Stage** ([setup.py:72]()):
   - Default `config.json` copied from resources to `TmrlData/config/`

2. **Runtime Stage** ([config_constants.py:30-32]()):
   ```python
   CONFIG_FILE = TMRL_FOLDER / "config" / "config.json"
   with open(CONFIG_FILE) as f:
       TMRL_CONFIG = json.load(f)
   ```
   - Loaded into `TMRL_CONFIG` dictionary
   - Parsed into constants (e.g., `RUN_NAME`, `PORT`)
   - Used to build partial objects in [config_objects.py]()

For detailed configuration options, see [Configuration System](#4).

Sources: [setup.py:72](), [tmrl/config/config_constants.py:30-32]()

---

## Clean Re-installation

To perform a clean re-installation of TMRL:

1. **Uninstall the package:**
```bash
pip uninstall tmrl
```

2. **Delete the TmrlData folder:**
```bash
# On Windows (PowerShell)
Remove-Item -Recurse -Force ~/TmrlData

# On Linux/Mac
rm -rf ~/TmrlData
```

3. **Re-install:**
```bash
pip install tmrl
python -m tmrl --install
```

The `init_tmrl_data()` function at [tmrl/tools/init_package/init_tmrl.py:17-114]() handles re-initialization by:
- Checking if `TMRL_FOLDER` exists ([init_tmrl.py:119]())
- Downloading and extracting resources if missing
- Logging the process ([init_tmrl.py:120-122]())

**Note**: Uninstalling via pip does not delete the `TmrlData` folder, preserving your checkpoints, weights, and configuration.

Sources: [readme/Install.md:76-82](), [tmrl/tools/init_package/init_tmrl.py:117-122]()

---

## Next Steps

After successful installation:

1. **Configure TMRL** - See [Configuration System](#4) to customize network, environment, and algorithm settings
2. **Platform-Specific Setup** - Complete setup for [Windows](#2.1) or [Linux](#2.2)
3. **Test Pre-trained Models** - See [Testing Pre-trained Models](#3.1)
4. **Train Custom Models** - See [Quick Start Guide](#3)

Sources: [readme/get_started.md](), [readme/Install.md]()

---

