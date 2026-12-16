<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 2 Installation and Setup · fetched 2026-11-12 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bumpversion.cfg](.bumpversion.cfg)
- [docs/install.md](docs/install.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing and configuring easytrader, a utility for automating trading with Chinese brokerages. It covers basic installation, dependency management, client-specific configurations, and deployment considerations. For information about using the core API after installation, see [Core API](#3).

## System Requirements

easytrader is compatible with the following environments:

```mermaid
graph TD
    A["System Requirements"] --> B["Operating Systems"]
    A --> C["Python Versions"]
    A --> D["Third-party Software"]
    
    B --> B1["Windows (Primary)"]
    B --> B2["Linux (with VNC)"]
    
    C --> C1["Python 3.5+"]
    
    D --> D1["Trading Client Applications"]
    D --> D2["Optional: Tesseract OCR"]
    D --> D3["Optional: TightVNC (for cloud)"]
```

Sources: [setup.py:28-32]()

## Basic Installation

### Using pip (Recommended)

The simplest way to install easytrader is using pip:

```bash
pip install easytrader
```

To upgrade an existing installation:

```bash
pip install easytrader -U
```

### Installing Optional Components

For quantitative trading interface (miniqmt) support:

```bash
pip install easytrader[miniqmt]
```

Sources: [docs/install.md:26-34](), [setup.py:25-27]()

## Dependencies

easytrader relies on several dependencies to function properly:

### Core Dependencies

The following packages are automatically installed with easytrader:

| Dependency | Purpose |
|------------|---------|
| requests   | HTTP requests for web APIs |
| six        | Python 2/3 compatibility |
| easyutils  | Utility functions for Chinese trading |
| flask      | Web server for remote operation |
| pywinauto  | Windows GUI automation |
| pillow     | Image processing |
| pandas     | Data manipulation |

### Optional Dependencies

| Dependency | Purpose | Installation |
|------------|---------|-------------|
| xtquant    | Quantitative interface | `pip install easytrader[miniqmt]` |
| tesseract  | OCR for verification codes | Requires separate installation |

```mermaid
graph TD
    A["easytrader Dependencies"] --> B["Core Dependencies"]
    A --> C["Optional Dependencies"]
    
    B --> B1["requests"]
    B --> B2["six"]
    B --> B3["easyutils"]
    B --> B4["flask"]
    B --> B5["pywinauto"]
    B --> B6["pillow"]
    B --> B7["pandas"]
    
    C --> C1["xtquant (miniqmt)"]
    C --> C2["tesseract (verification codes)"]
```

Sources: [setup.py:16-27](), [requirements.txt:1-31]()

## Installation Process Diagram

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Choose Installation Method"}
    B -->|"Basic"| C["pip install easytrader"]
    B -->|"With miniqmt"| D["pip install easytrader[miniqmt]"]
    B -->|"From source"| E["Clone repository\nand run setup.py"]
    
    C --> F["Install External Dependencies"]
    D --> F
    E --> F
    
    F --> F1["Tesseract OCR\n(if needed for verification)"]
    F --> F2["Trading Client Applications\n(e.g., Tonghuashun)"]
    F --> F3["TightVNC\n(if cloud deployment)"]
    
    F --> G["Configure Trading Clients"]
    G --> H["Test Installation"]
    H --> I["Complete"]
```

Sources: [setup.py:5-39](), [docs/install.md:25-34]()

## Trading Client Setup

### Tonghuashun Client Configuration

The Tonghuashun client requires specific settings to work correctly with easytrader:

1. **System Settings > Interface Settings**:
   - Set "Interface inactivity timeout" to 0

2. **System Settings > Trading Settings**:
   - Clear default values for buy price, buy quantity, sell price, and sell quantity

3. **Client Window State**:
   - The client window must not be minimized
   - The client must not be in compact mode

Sources: [docs/install.md:3-10]()

## Handling Verification Codes

If your broker requires verification codes during login:

1. **Install Tesseract OCR**:
   - Download and install from [Tesseract GitHub](https://github.com/tesseract-ocr/tesseract/wiki)
   - Ensure the `tesseract` command is available from the command line

2. **Alternative Approach**:
   - Manually log in to the trading client
   - easytrader will detect the already logged-in window

Sources: [docs/install.md:16-22]()

## Cloud Deployment

When deploying easytrader on cloud servers:

1. **VNC Recommendation**:
   - The built-in remote desktop may cause issues
   - TightVNC is recommended for reliable operation

2. **Display Requirements**:
   - A virtual display is required for GUI automation
   - Trading clients must remain visible (not minimized)

Sources: [docs/install.md:12-14]()

## Installation Verification

After installation, verify that easytrader is working correctly:

```python
import easytrader
print(easytrader.__version__)  # Should show the installed version
```

The installation is successful if this code runs without errors and displays the version number.

## Codebase Integration Map

```mermaid
graph LR
    A["Installation & Setup"] --> B["Package Structure"]
    B --> B1["easytrader/"]
    B --> B2["easytrader/config/"]
    B --> B3["easytrader/utils/"]
    
    A --> C["Entry Points"]
    C --> C1["easytrader.api.use()"]
    
    A --> D["Configuration Files"]
    D --> D1["JSON Configs"]
    D --> D2["Broker-specific Settings"]
    
    A --> E["Dependencies"]
    E --> E1["Core Dependencies"]
    E --> E2["Optional Dependencies"]
    
    style A stroke-width:2px
```

Sources: [setup.py:33-38]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| Missing dependencies | Run `pip install -r requirements.txt` to install all dependencies |
| Tesseract not found | Ensure Tesseract is installed and in your PATH |
| Client automation fails | Verify trading client settings according to documentation |
| Package version conflicts | Create a virtual environment for a clean installation |

Sources: [requirements.txt:1-31](), [docs/install.md:16-22]()

---

