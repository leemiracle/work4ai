<!-- source: DeepWiki mcp.deepwiki.com · repo thewhiteh4t/pwnedOrNot · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [install.sh](install.sh)

</details>



This document explains the various installation methods and initial configuration options for pwnedOrNot. It covers native installation on different operating systems, Docker deployment, and the necessary configuration steps to get the tool up and running. For information about using the tool after installation, see [Core Functionality](#3) and [Usage Examples](#4).

## Prerequisites

Before installing pwnedOrNot, ensure you have the following:

- Python 3 and pip3
- Git (for cloning the repository)
- An API key from the HaveIBeenPwned service (https://haveibeenpwned.com/API/v3)
- Internet connection (required for API interactions)

```mermaid
flowchart LR
    subgraph "Prerequisites"
        python["Python 3"]
        pip["pip3"]
        git["Git"]
        api["HIBP API Key"]
        internet["Internet Connection"]
    end
    
    subgraph "Installation Methods"
        native["Native Installation"]
        docker["Docker Deployment"]
        package["Package Manager (BlackArch)"]
    end
    
    python --> native
    pip --> native
    git --> native
    
    python -.-> docker
    pip -.-> docker
    git --> docker
    
    package --> blackarch["BlackArch Linux"]
    
    native --> config["Configuration Setup"]
    docker --> config
    blackarch --> config
    
    api --> config
    config --> ready["Ready to Use"]
```

Sources: [README.md:64-71](), [README.md:22-24]()

## Installation Methods

pwnedOrNot can be installed in three primary ways:

### 1. Native Installation

This method works for Ubuntu, Kali Linux, Nethunter, and Termux environments.

```bash
git clone https://github.com/thewhiteh4t/pwnedOrNot.git
cd pwnedOrNot
chmod +x install.sh
./install.sh
```

The `install.sh` script:
- Installs the required Python packages (`requests` and `html2text`)
- Creates a configuration directory at `~/.config/pwnedornot/`
- Copies the `config.json` file to the configuration directory

Sources: [README.md:72-80](), [install.sh:1-19]()

### 2. BlackArch Linux Installation

If you're using BlackArch Linux, you can install pwnedOrNot directly from the package manager:

```bash
pacman -S pwnedornot
```

This method uses the system's package manager to handle all dependencies and configuration automatically.

Sources: [README.md:82-86]()

### 3. Docker Deployment

For containerized deployment, you can use Docker:

```bash
git clone https://github.com/thewhiteh4t/pwnedOrNot.git
docker build -t pon .
docker run -it pon
```

The Dockerfile:
- Uses Alpine Linux as the base image
- Installs Python 3, pip, and development tools
- Copies the repository contents to the container
- Runs the installation script inside the container

```mermaid
flowchart TD
    subgraph "Docker Deployment Process"
        clone["git clone repository"]
        build["docker build -t pon ."]
        run["docker run -it pon"]
    end
    
    subgraph "Dockerfile Execution"
        alpine["FROM alpine:latest"]
        apk["Install Python and pip"]
        copy["Copy repository files"]
        install["Execute install.sh"]
    end
    
    clone --> build
    build --> run
    
    build --> alpine
    alpine --> apk
    apk --> copy
    copy --> install
```

Sources: [README.md:88-94](), [Dockerfile:1-12]()

## Installation Process Details

The `install.sh` script handles the core installation process:

```mermaid
flowchart TD
    start["Start Installation"]
    deps["Install Dependencies
    - requests
    - html2text"]
    mkdir["Create ~/.config/pwnedornot directory"]
    copy["Copy config.json to configuration directory"]
    finish["Installation Complete"]
    
    start --> deps
    deps --> mkdir
    mkdir --> copy
    copy --> finish
```

Sources: [install.sh:1-19]()

## Configuration Setup

After installation, you need to configure the API key required to use the HaveIBeenPwned service.

### API Key Configuration

1. Purchase an API key from the HaveIBeenPwned website: https://haveibeenpwned.com/API/v3
2. Open the configuration file located at `~/.config/pwnedornot/config.json`
3. Add your API key to the configuration file

The configuration file will be automatically created during installation but requires your API key to be added manually.

### Configuration File Structure

The `config.json` file contains:
- The API key for HaveIBeenPwned API
- Other configuration settings for the tool

```mermaid
flowchart TD
    subgraph "Configuration Process"
        purchase["Purchase API Key from HIBP"]
        locate["Locate config.json in ~/.config/pwnedornot/"]
        edit["Edit config.json"]
        add["Add API Key"]
        save["Save Configuration File"]
    end
    
    purchase --> locate
    locate --> edit
    edit --> add
    add --> save
    
    save --> use["Ready to Use pwnedOrNot"]
```

Sources: [README.md:22-24](), [install.sh:12-16]()

## Verification

To verify your installation is working correctly:

1. Make sure the API key is properly configured in the config file
2. Run a basic command to test the functionality:

```bash
python3 pwnedornot.py -h
```

This should display the help menu with all available options.

Sources: [README.md:103-105]()

## System Compatibility

pwnedOrNot has been tested on various operating systems:

| Operating System | Support |
|------------------|---------|
| Kali Linux       | ✓       |
| BlackArch Linux  | ✓       |
| Kali Nethunter   | ✓       |
| Termux           | ✓       |
| Windows          | Limited (recommended via WSL2 or VM) |

Windows users are advised to use Kali Linux through WSL2 or a virtual machine for the best experience.

Sources: [README.md:64-70]()

## Updates

To update pwnedOrNot to the latest version:

```bash
cd pwnedOrNot
git pull
```

This will fetch and apply any updates from the repository.

Sources: [README.md:96-100]()

## Troubleshooting

Common installation issues and their solutions:

1. **Missing Python dependencies**: If you encounter any errors related to missing Python modules, manually install them using:
   ```bash
   pip3 install requests html2text
   ```

2. **Permission issues**: If you encounter permission issues during installation, ensure you have the necessary permissions to:
   - Execute install.sh
   - Create directories in your home folder
   - Install Python packages

3. **Configuration directory issues**: If the configuration directory isn't created properly, manually create it and copy the config file:
   ```bash
   mkdir -p ~/.config/pwnedornot
   cp config.json ~/.config/pwnedornot/
   ```

Sources: [install.sh:1-19]()

---

