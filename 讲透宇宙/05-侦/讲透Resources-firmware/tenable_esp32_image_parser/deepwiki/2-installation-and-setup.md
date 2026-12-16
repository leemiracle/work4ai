<!-- source: DeepWiki mcp.deepwiki.com · repo tenable/esp32_image_parser · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document covers the installation and initial setup process for the ESP32 Image Parser toolkit. It provides step-by-step instructions for installing dependencies, configuring the environment, and verifying that the system is ready for firmware analysis operations.

For information about using the installed tool, see [Command Line Interface](#3). For technical details about the external dependencies, see [External Dependencies](#5).

## Prerequisites

The ESP32 Image Parser requires Python 3.x and access to standard system tools. The system integrates with several external utilities that must be properly installed and accessible in the system PATH.

### System Requirements

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | Version 3.6+ | Core runtime environment |
| pip | Latest version | Package installation |
| System PATH | Write access | External tool integration |

### Target Platform Support

The toolkit operates on standard Unix-like environments and Windows systems that support Python package installation. The external dependencies are cross-platform compatible.

Sources: [README.md:1-41]()

## Dependency Architecture

The installation process establishes a dependency chain that connects the main parser to external tools and libraries. Understanding this relationship helps ensure proper setup.

### External Dependency Graph

```mermaid
graph TD
    A["esp32_image_parser.py"] --> B["esptool"]
    A --> C["makeelf"] 
    A --> D["hexdump"]
    A --> E["Python Standard Library"]
    
    F["requirements.txt"] --> B
    F --> C  
    F --> D
    
    B --> G["ESP32 Firmware Loading"]
    C --> H["ELF File Generation"]
    D --> I["Binary Data Inspection"]
    
    J["ESP32 Flash Images"] --> A
    A --> K["Generated ELF Files"]
    A --> L["Extracted Partitions"]
    A --> M["NVS Data Analysis"]
```

This diagram shows how the installation dependencies in `requirements.txt` enable the main parser to interact with ESP32 firmware through specialized external tools.

Sources: [requirements.txt:1-4](), [README.md:12-13]()

### Installation Flow Process

```mermaid
flowchart TD
    A["Start Installation"] --> B["Verify Python 3.6+"]
    B --> C["Clone/Download Repository"] 
    C --> D["Navigate to Project Directory"]
    D --> E["Execute pip install -r requirements.txt"]
    
    E --> F["Install esptool"]
    E --> G["Install makeelf"]
    E --> H["Install hexdump"]
    
    F --> I["Verify esptool Installation"]
    G --> J["Verify makeelf Installation"] 
    H --> K["Verify hexdump Installation"]
    
    I --> L["Test Basic Functionality"]
    J --> L
    K --> L
    
    L --> M["Installation Complete"]
    
    B --> N["Python Version Error"]
    E --> O["pip Installation Error"]
    L --> P["Verification Failed"]
```

Sources: [README.md:12-13](), [requirements.txt:1-4]()

## Installation Process

### Step 1: Environment Preparation

Ensure Python 3.6 or later is installed and accessible via the `python3` command:

```bash
python3 --version
```

Verify that `pip` is available for package installation:

```bash
pip --version
```

### Step 2: Repository Setup

Navigate to the directory containing the ESP32 Image Parser files. The repository should contain these key files:

| File | Purpose |
|------|---------|
| `esp32_image_parser.py` | Main CLI tool |
| `requirements.txt` | Dependency specifications |
| `esp32_firmware_reader.py` | Partition parsing module |
| `read_nvs.py` | NVS analysis module |

### Step 3: Dependency Installation

Execute the primary installation command from the project directory:

```bash
pip install -r requirements.txt
```

This command installs the three core external dependencies specified in [requirements.txt:1-3]():

- **esptool**: ESP32 firmware manipulation library
- **makeelf**: ELF file construction utilities  
- **hexdump**: Binary data inspection tools

### Step 4: Installation Verification

Verify that each external dependency is properly installed and accessible:

```bash
# Test esptool availability
python3 -c "import esptool; print('esptool installed successfully')"

# Test makeelf availability  
python3 -c "import makeelf; print('makeelf installed successfully')"

# Test hexdump availability (may require system-level installation)
hexdump -C /dev/null | head -1
```

### Step 5: Functional Testing

Test the main parser with a basic command to ensure the installation is complete:

```bash
python3 esp32_image_parser.py --help
```

This should display the available actions without errors, confirming that all dependencies are properly linked.

Sources: [README.md:12-13](), [requirements.txt:1-4]()

## Post-Installation Configuration

### Path Configuration

Ensure that the installed packages are accessible to the `esp32_image_parser.py` module. The parser imports and utilizes these dependencies through Python's module system as shown in the main parser implementation.

### Symbol Files Setup

For enhanced ELF generation capabilities, place any available `symbols_dump.txt` files in the project directory. These files provide symbol information that improves the quality of generated ELF files during the `create_elf` operation.

### Workspace Preparation  

Create a working directory for firmware analysis operations:

```bash
mkdir esp32_analysis
cd esp32_analysis
```

This directory will contain input firmware images and generated output files during analysis operations.

Sources: [README.md:28-31]()

## Troubleshooting Common Issues

### Dependency Resolution Problems

If `pip install` fails, try upgrading pip first:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Module Import Errors

If the main parser reports missing modules, verify the installation location matches the Python environment being used:

```bash
python3 -m pip list | grep -E "(esptool|makeelf|hexdump)"
```

### Permission Issues

On some systems, user-level installation may be required:

```bash
pip install --user -r requirements.txt
```

### System Tool Dependencies

The `hexdump` utility may require system-level installation on some platforms:

```bash
# Ubuntu/Debian
sudo apt-get install bsdmainutils

# macOS  
brew install hexdump

# Windows
# hexdump functionality provided by Python hexdump package
```

Sources: [requirements.txt:1-4]()

## Verification Checklist

After completing installation, verify these components are working:

- [ ] Python 3.6+ is accessible via `python3` command
- [ ] `pip install -r requirements.txt` executed without errors
- [ ] `esptool` module imports successfully in Python
- [ ] `makeelf` module imports successfully in Python  
- [ ] `hexdump` utility or Python package is accessible
- [ ] `python3 esp32_image_parser.py --help` displays usage information
- [ ] Working directory is prepared for analysis operations

The system is now ready for ESP32 firmware analysis operations as documented in [Command Line Interface](#3).

Sources: [README.md:1-41](), [requirements.txt:1-4]()

---

