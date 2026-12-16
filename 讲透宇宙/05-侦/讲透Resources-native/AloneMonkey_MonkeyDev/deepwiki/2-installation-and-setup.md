<!-- source: DeepWiki mcp.deepwiki.com · repo AloneMonkey/MonkeyDev · page 2 Installation and Setup · fetched 2026-11-16 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bin/md-install](bin/md-install)
- [bin/md-update](bin/md-update)

</details>



This document provides detailed instructions for installing, updating, and configuring MonkeyDev on your system. MonkeyDev is a non-jailbreak iOS development toolkit that allows you to modify iOS applications without requiring a jailbroken device. For an overview of MonkeyDev's features and capabilities, see [Features and Capabilities](#1.1).

## System Requirements

Before installing MonkeyDev, ensure your system meets the following requirements:

- macOS (10.12 or later recommended)
- Xcode (latest version recommended)
- Command-line tools for Xcode (can be installed via `xcode-select --install`)
- Administrative privileges (installation requires sudo access)

Sources: [README.md:1-10]()

## Installation Process

MonkeyDev uses a script-based installation process that downloads necessary components, sets up directory structures, and configures environment variables.

```mermaid
flowchart TD
    A["Start Installation"] --> B["Run md-install Script"]
    B --> C["Create /opt/MonkeyDev Directory"]
    C --> D["Download Components"]
    
    D --> D1["MonkeyDev Base Files"]
    D --> D2["Xcode Templates"]
    D --> D3["frida-ios-dump"]
    
    D1 --> E["Set up Directory Structure"]
    D2 --> F["Create Symlink to Templates"]
    D3 --> G["Configure Permissions"]
    
    E --> H["Modify User's Shell Profile"]
    F --> H
    G --> H
    
    H --> I["Configure iOS Command Line Tools"]
    I --> J["Installation Complete"]
```

To install MonkeyDev, follow these steps:

1. Open Terminal
2. Download the installation script and run it with administrator privileges:

```bash
sudo git clone https://github.com/AloneMonkey/MonkeyDev.git
cd MonkeyDev
sudo ./bin/md-install
```

The installation script performs the following tasks:

1. Creates `/opt/MonkeyDev` directory
2. Downloads necessary components from GitHub:
   - MonkeyDev base files
   - Xcode templates
   - frida-ios-dump tools
3. Creates a symbolic link from Xcode templates directory to MonkeyDev templates
4. Modifies your shell profile file (.zshrc, .bash_profile, etc.) to set environment variables:
   - `MonkeyDevPath=/opt/MonkeyDev`
   - `MonkeyDevDeviceIP=` (empty by default, can be configured later)
   - Adds `/opt/MonkeyDev/bin` to your PATH
5. Configures support for iOS command line tools in Xcode

You may need to restart your terminal or run `source ~/.zshrc` (or your corresponding profile file) to apply the environment variable changes.

Sources: [bin/md-install:1-377]()

## Directory Structure After Installation

After installation, MonkeyDev creates the following directory structure:

```mermaid
flowchart TD
    A["/opt/MonkeyDev"] --> B["bin/"]
    A --> C["templates/"]
    A --> D["Framework/"]
    
    B --> B1["md"]
    B --> B2["monkeyparser"]
    B --> B3["dump.py"]
    B --> B4["dump.js"]
    B --> B5["md-install"]
    B --> B6["md-update"]
    
    C --> C1["File Templates"]
    C --> C2["Project Templates"]
    
    userHome["User's Home Directory"] --> userTemplates["~/Library/Developer/Xcode/Templates/"]
    userTemplates --> symlink["MonkeyDev (Symlink to /opt/MonkeyDev/templates)"]
```

The installed directory structure includes:

- `/opt/MonkeyDev/bin/`: Contains executable tools and scripts
- `/opt/MonkeyDev/templates/`: Contains Xcode templates for MonkeyDev projects
- A symbolic link from `~/Library/Developer/Xcode/Templates/MonkeyDev` to `/opt/MonkeyDev/templates`

Sources: [bin/md-install:298-335]()

## Updating MonkeyDev

To update an existing MonkeyDev installation to the latest version:

```bash
sudo /opt/MonkeyDev/bin/md-update
```

The update script performs the following tasks:

1. Downloads the latest versions of:
   - MonkeyDev base files
   - Xcode templates
   - frida-ios-dump tools
2. Replaces the existing files with the downloaded ones

You can also update to a specific branch by specifying it as an argument:

```bash
sudo /opt/MonkeyDev/bin/md-update develop
```

Sources: [bin/md-update:1-153]()

## Configuration

### Environment Variables

MonkeyDev uses the following environment variables:

| Variable | Default Value | Purpose |
|----------|---------------|---------|
| `MonkeyDevPath` | `/opt/MonkeyDev` | Base directory for MonkeyDev installation |
| `MonkeyDevDeviceIP` | (empty) | IP address of the iOS device for remote operations |
| `PATH` | (includes `/opt/MonkeyDev/bin`) | System PATH extended to include MonkeyDev tools |

These variables are set in your shell profile file during installation.

### Configuring Device IP

To use remote debugging features, you need to set the `MonkeyDevDeviceIP` variable to your iOS device's IP address:

1. Open your shell profile file (e.g., `~/.zshrc` or `~/.bash_profile`)
2. Find the line `export MonkeyDevDeviceIP=`
3. Update it with your device's IP address, for example: `export MonkeyDevDeviceIP=192.168.1.100`
4. Save the file and reload it with `source ~/.zshrc` (or the appropriate profile file)

Sources: [bin/md-install:339-344]()

## Uninstalling MonkeyDev

To uninstall MonkeyDev:

1. Remove the MonkeyDev directory:
   ```bash
   sudo rm -rf /opt/MonkeyDev
   ```

2. Remove the symbolic link to Xcode templates:
   ```bash
   rm -rf ~/Library/Developer/Xcode/Templates/MonkeyDev
   ```

3. Edit your shell profile file (e.g., `~/.zshrc` or `~/.bash_profile`) to remove:
   - `export MonkeyDevPath=/opt/MonkeyDev`
   - `export MonkeyDevDeviceIP=`
   - The `/opt/MonkeyDev/bin` addition to your PATH

For more detailed information about uninstallation, see the dedicated [Uninstalling MonkeyDev](#2.3) page.

## Troubleshooting

### Common Installation Issues

1. **Permission Denied**: Ensure you're using `sudo` when running installation and update scripts
2. **Download Failures**: Verify your internet connection and try again
3. **Missing Command Line Tools**: Install Xcode command line tools with `xcode-select --install`

### Verification

To verify your installation is working correctly:

1. Open a new terminal window
2. Run `echo $MonkeyDevPath` to confirm the environment variable is set
3. Run `which monkeyparser` to verify the tools are in your PATH

If these commands don't show the expected output, try reloading your shell profile or restart your terminal.

Sources: [bin/md-install:30-47]()

## Next Steps

After successful installation:

1. Launch Xcode
2. Create a new project and you should see MonkeyDev templates available
3. Follow the [Creating Tweaks](#7.1) guide to start developing with MonkeyDev

For more information about the command-line tools included with MonkeyDev, see [Command-Line Tools](#3).

---

