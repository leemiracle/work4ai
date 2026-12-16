<!-- source: DeepWiki mcp.deepwiki.com · repo khast3x/h8mail · page 2 Installation · fetched 2026-11-19 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [h8mail/__init__.py](h8mail/__init__.py)
- [setup.py](setup.py)

</details>



This document describes the different methods available for installing and setting up h8mail, an email OSINT and breach hunting tool. h8mail can be installed via package managers, Docker, or from source code, depending on your requirements and environment.

For information about configuring h8mail after installation, see [Configuration](#4.1).

## System Requirements

Before installing h8mail, ensure your system meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Python Version | 3.6 or 3.7 |
| Dependencies | `requests` library |
| Operating Systems | Windows, Linux, macOS |

Sources: [setup.py:32-34]()

## Installation Methods Overview

There are three primary methods to install h8mail:

```mermaid
graph TD
    Install["Installation Methods"] --> Pip["pip package manager"]
    Install --> Docker["Docker container"]
    Install --> Source["Source code installation"]
    
    Pip --> PyPI["PyPI repository"]
    PyPI --> PipCommand["pip3 install h8mail"]
    
    Docker --> DockerHub["Docker Hub"]
    DockerHub --> DockerImage["kh4st3x00/h8mail image"]
    
    Source --> GitHub["GitHub repository"]
    GitHub --> Clone["git clone"]
    Clone --> Setup["setup.py install"]
```

Sources: [README.md:57](), [README.md:7]()

## Package Installation

The recommended and simplest method to install h8mail is using pip:

```bash
pip3 install h8mail
```

This command installs h8mail from the Python Package Index (PyPI) along with its dependencies. When installed via pip, h8mail creates a console script entry point that makes the `h8mail` command available system-wide.

```mermaid
flowchart TD
    PipInstall["pip3 install h8mail"] --> SetupPy["setup.py execution"]
    SetupPy --> InstallDeps["Install dependencies (requests)"]
    SetupPy --> CreateEntryPoint["Create console script entry point"]
    CreateEntryPoint --> EntryPointMapping["h8mail = h8mail.__main__:main"]
    EntryPointMapping --> CommandAvailable["h8mail command available"]
```

Sources: [README.md:57](), [setup.py:46](), [setup.py:18-22]()

The package requires only the `requests` library as a dependency, which pip will automatically install if not already present on your system.

## Docker Installation

For containerized usage, h8mail is available as a Docker image:

```bash
# Pull the Docker image
docker pull kh4st3x00/h8mail

# Run h8mail within a container
docker run -it kh4st3x00/h8mail --help
```

Running h8mail in a Docker container provides isolation and ensures consistent environment across different systems. This method is particularly useful in security-focused environments or when you don't want to install Python packages directly on your system.

Sources: [README.md:7]()

## Installation from Source

To install h8mail directly from the source code:

```bash
# Clone the repository
git clone https://github.com/khast3x/h8mail.git

# Enter the directory
cd h8mail

# Install dependencies
pip3 install -r requirements.txt

# Install h8mail
python3 setup.py install
```

This method is useful for accessing the latest unreleased features or for development purposes.

Sources: [setup.py:25-50]()

## Package Structure

After installation, h8mail has the following package structure:

```mermaid
graph TD
    Package["h8mail Package"] --> Init["__init__.py: Top-level package"]
    Package --> Main["__main__.py: CLI entry point"]
    Package --> Utils["utils/: Helper modules"]
    
    Utils --> Version["version.py: Version information"]
    Utils --> Helpers["Other utility modules"]
    
    Main --> ArgumentParser["Argument parsing functionality"]
    Main --> Runner["Core runner execution"]
```

Sources: [h8mail/__init__.py:1-9](), [setup.py:46]()

## Verification

To verify that h8mail has been correctly installed, run:

```bash
h8mail --help
```

This command should display the help message showing all available command-line options. If this command works, h8mail is properly installed and ready to use.

The output should look similar to this:

```
usage: h8mail [-h] [-t USER_TARGETS [USER_TARGETS ...]]
              [-u USER_URLS [USER_URLS ...]] [-q USER_QUERY] [--loose]
              [-c CONFIG_FILE [CONFIG_FILE ...]] [-o OUTPUT_FILE]
              [-j OUTPUT_JSON] [-bc BC_PATH] [-sk]
              [-k CLI_APIKEYS [CLI_APIKEYS ...]]
              [-lb LOCAL_BREACH_SRC [LOCAL_BREACH_SRC ...]]
              [-gz LOCAL_GZIP_SRC [LOCAL_GZIP_SRC ...]] [-sf]
              [-ch [CHASE_LIMIT]] [--power-chase] [--hide] [--debug]
              [--gen-config]

Email information and password lookup tool
```

Sources: [README.md:87-157]()

## Integration with Other Systems

h8mail has been included in several security-focused Linux distributions:

- BlackArch Linux
- Tsurugi DFIR VM
- CSI Linux
- Trace Labs OSINT VM

This indicates its utility and reliability for security research and digital forensics.

Sources: [README.md:232-236]()

---

