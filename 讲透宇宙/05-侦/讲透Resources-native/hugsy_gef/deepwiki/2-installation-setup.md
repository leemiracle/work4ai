<!-- source: DeepWiki mcp.deepwiki.com · repo hugsy/gef · page 2 Installation & Setup · fetched 2026-11-16 -->

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/config.md](docs/config.md)
- [docs/index.md](docs/index.md)
- [scripts/gef.sh](scripts/gef.sh)
- [tests/requirements.txt](tests/requirements.txt)
- [tests/scripts/__init__.py](tests/scripts/__init__.py)
- [tests/scripts/test_gef.py](tests/scripts/test_gef.py)

</details>



This document provides comprehensive instructions for installing and configuring GEF (GDB Enhanced Features), a powerful set of extensions for the GNU Debugger (GDB). This guide covers system requirements, installation methods, configuration options, and troubleshooting steps to help you get started with GEF.

## System Requirements

Before installing GEF, ensure your system meets the following requirements:

### GDB and Python Requirements

GEF requires specific versions of GDB and Python to function properly:

```mermaid
graph TD
    subgraph "GEF Requirements"
        GDB["GDB ≥ 10.0"]
        Python["Python ≥ 3.10"]
        GDB --> Python["Must be compiled with Python 3.10+ support"]
    end
    
    subgraph "Version Compatibility"
        GEF2018["GEF 2018.02"] --> GDB72["GDB 7.2+, Python 2.7/3.4+"]
        GEF2020["GEF 2020.03"] --> GDB74["GDB 7.4+, Python 2.7/3.4+"]
        GEF2022["GEF 2022.01"] --> GDB80["GDB 8.0+, Python 3.6+"]
        GEF2024["GEF 2024.09"] --> GDB100["GDB 10.0+, Python 3.10+"]
    end
    
    style GDB stroke-width:2px
    style Python stroke-width:2px
```

Sources: [docs/install.md:19-20](), [docs/compat.md:1-11](), [.python-version:1-2]()

You can verify your GDB's Python version with:

```bash
gdb -nx -ex 'pi print(sys.version)' -ex quit
```

The output should show Python 3.10 or higher.

### System Utilities

GEF uses common Unix utilities to extract information from binaries:

| Utility | Purpose |
|---------|---------|
| `file` | Determines file types |
| `readelf` | Displays information about ELF files |
| `nm` | Lists symbols from object files |
| `ps` | Reports current processes |
| `python3` | Python interpreter |

These utilities are included by default in most modern Linux distributions. You can install any missing tools using your distribution's package manager.

Sources: [docs/install.md:3-15]()

## Installation Methods

There are several ways to install GEF, depending on your preference and use case.

### Automated Installation (Recommended)

The quickest way to install GEF is through the automated installation script:

```mermaid
graph LR
    Start["Start"] --> Curl["Run curl command"]
    Start --> Wget["Run wget command"]
    Start --> GDB["Run Python command in GDB"]
    
    Curl --> |"bash -c \"$(curl -fsSL https://gef.blah.cat/sh)\""| Script["Installation Script"]
    Wget --> |"bash -c \"$(wget https://gef.blah.cat/sh -O -)\""| Script
    GDB --> |"pi import urllib.request as u, tempfile as t; g=t.NamedTemporaryFile..."| Script
    
    Script --> Config["Creates/modifies ~/.gdbinit"]
    Config --> Source["Adds source ~/.gdbinit-gef.py line"]
    Source --> Done["Installation Complete"]
    
    style Start stroke-width:2px
    style Done stroke-width:2px
```

#### Using curl:
```bash
bash -c "$(curl -fsSL https://gef.blah.cat/sh)"
```

#### Using wget:
```bash
bash -c "$(wget https://gef.blah.cat/sh -O -)"
```

#### From inside GDB:
```bash
gdb -q
(gdb) pi import urllib.request as u, tempfile as t; g=t.NamedTemporaryFile(suffix='-gef.py'); open(g.name, 'wb+').write(u.urlopen('https://tinyurl.com/gef-main').read()); gdb.execute('source %s' % g.name)
```

These commands will download GEF and add it to your GDB configuration automatically. The installation adds a line to your `~/.gdbinit` file that sources GEF:

```
source ~/.gdbinit-gef.py
```

Sources: [docs/install.md:56-84](), [README.md:19-38]()

### Manual Installation Using Git

If you want to contribute to GEF or need more control over the installation, you can clone the repository:

```bash
git clone https://github.com/hugsy/gef.git
echo source `pwd`/gef/gef.py >> ~/.gdbinit
```

This method allows you to track updates through Git and contribute changes back to the project.

Sources: [docs/install.md:99-106]()

### Verifying Installation

To verify that GEF is correctly installed, simply run GDB:

```bash
gdb -q
```

You should see the GEF banner and prompt instead of the standard GDB prompt:

```
gef➤  
```

You can also run basic GEF commands to verify functionality:

```bash
gdb -q
gef➤  gef help
```

Sources: [README.md:40-43]()

## Installing GEF-Extras

GEF-Extras is a community repository containing additional scripts and extensions for GEF.

```mermaid
graph TD
    GEF["GEF Core"] --> |"extends"| GEFSystem["GEF System"]
    GEFExtras["GEF-Extras Repository"] --> |"provides additional features"| GEFSystem
    
    subgraph "GEF-Extras Components"
        Scripts["Custom scripts/commands"]
        Structures["Custom data structures"]
        Architectures["Additional architectures"]
    end
    
    GEFExtras --> Scripts
    GEFExtras --> Structures
    GEFExtras --> Architectures
    
    style GEF stroke-width:2px
    style GEFExtras stroke-width:2px
```

### Installing GEF-Extras

#### Using the automated script:
```bash
bash -c "$(wget https://github.com/hugsy/gef/raw/main/scripts/gef-extras.sh -O -)"
```

#### Manual installation:
```bash
# Clone the repository
git clone --branch main https://github.com/hugsy/gef-extras.git

# Configure GEF to load custom scripts
gdb -ex 'gef config gef.extra_plugins_dir "/path/to/gef-extras/scripts"' -ex 'gef save' -ex quit

# Configure GEF to use custom structures
gdb -ex 'gef config pcustom.struct_path "/path/to/gef-extras/structs"' -ex 'gef save' -ex quit
```

Sources: [docs/install.md:109-138]()

## Configuration

GEF provides a comprehensive configuration system for customizing its behavior.

```mermaid
graph TD
    Start["Configuration System"] --> ConfigFile["~/.gef.rc file"]
    Start --> ConfigCommand["gef config command"]
    
    ConfigFile --> |"stores"| Settings["Configuration Settings"]
    ConfigCommand --> |"modifies"| Settings
    
    ConfigCommand --> List["gef config (list all settings)"]
    ConfigCommand --> Set["gef config section.setting value (change setting)"]
    ConfigCommand --> Save["gef save (save changes permanently)"]
    
    Settings --> |"affects"| GEFBehavior["GEF Runtime Behavior"]
    
    style Start stroke-width:2px
    style ConfigFile stroke-width:2px
    style ConfigCommand stroke-width:2px
```

### Configuration File

GEF stores its configuration in `~/.gef.rc`. If this file doesn't exist, GEF will use default settings. You can create a basic configuration file with default values using:

```bash
gdb -ex 'gef save' -ex quit
```

### Managing Configuration

The `gef config` command allows you to view and modify GEF settings:

1. **Viewing all settings**:
   ```
   gef➤  gef config
   ```

2. **Changing a setting**:
   ```
   gef➤  gef config section.setting value
   ```
   For example:
   ```
   gef➤  gef config context.enable True
   ```

3. **Saving configuration permanently**:
   ```
   gef➤  gef save
   ```

Configuration changes made with `gef config` are session-specific unless saved with `gef save`.

Sources: [docs/config.md:1-38]()

## Updating GEF

GEF includes a built-in update mechanism to keep it current without reinstalling:

```bash
python ~/.gdbinit-gef.py --update
```

This command will download the latest version of GEF from the main branch on GitHub. If GEF is already up to date, you'll see "No update" message.

Sources: [docs/install.md:87-97]()

## Uninstalling or Disabling GEF

### Temporarily Disabling GEF

To start GDB without loading GEF:

```bash
gdb -nx
```

The `-nx` flag prevents GDB from executing commands in the `~/.gdbinit` file.

### Permanently Disabling GEF

To disable GEF without removing it, edit your `~/.gdbinit` file and comment out or remove the line that sources GEF:

```bash
# Before:
source /path/to/gef.py

# After (commented out):
# source /path/to/gef.py
```

### Completely Removing GEF

Since GEF is a single Python file, removing it is straightforward:

1. Locate the GEF file referenced in your `~/.gdbinit`
2. Remove that file and the GEF configuration file:
   ```bash
   rm /path/to/gef.py ~/.gef.rc
   ```
3. Remove or comment out the GEF source line from `~/.gdbinit`

Sources: [docs/install.md:142-191]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Error**: If GDB reports Python version issues, verify that GDB was compiled with Python 3.10+ support.

2. **Missing Dependencies**: If GEF commands fail due to missing utilities, install them using your package manager.

3. **Configuration Issues**: If GEF doesn't load correctly, check your `~/.gdbinit` file to ensure the path to GEF is correct.

4. **Permission Problems**: If installation fails due to permission issues, try using the `--user` flag when installing Python dependencies or use `sudo` when appropriate.

### Getting Help

If you encounter problems not covered here, you can:

- Visit the [GEF repository](https://github.com/hugsy/gef) for documentation and issues
- Join the Discord channel mentioned in the documentation for community support
- For bugs or feature requests, create an issue in the GitHub repository

Sources: [docs/index.md:75-85](), [README.md:79-90]()

---

