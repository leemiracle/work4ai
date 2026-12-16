<!-- source: DeepWiki mcp.deepwiki.com · repo attify/firmware-analysis-toolkit · page 5 Troubleshooting and Advanced Topics · fetched 2026-11-16 -->

# Troubleshooting and Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.sh](setup.sh)

</details>



This page covers common troubleshooting scenarios, platform compatibility issues, advanced configuration options, and debugging techniques for the Firmware Analysis Toolkit (FAT). For basic installation and usage instructions, see [Installation and Setup](#2) and [User Guide](#3). For platform-specific compatibility information, see [Platform Compatibility](#5.1).

## Common Installation Issues

### Dependency Installation Failures

The most frequent installation problems occur during dependency setup in `setup.sh`. The script applies multiple patches to handle compatibility issues across different Ubuntu versions and Python environments.

**Binwalk Installation Issues**

FAT patches the binwalk installation process to address several upstream issues:

| Issue | Fix Applied | Lines in setup.sh |
|-------|-------------|-------------------|
| Sasquatch build failure | Apply GitHub patch 47 | [setup.sh:17]() |
| Python 2 dependency on Ubuntu 20.04 | Change to python3 in deps.sh | [setup.sh:20]() |
| ubi_reader branch name change | Apply GitHub patch 639 | [setup.sh:23]() |
| Missing lzallright dependency | Install via pip | [setup.sh:26]() |

**PostgreSQL Database Errors**

FAT eliminates the PostgreSQL dependency by commenting out database operations in Firmadyne scripts. If you encounter `psql` command errors, verify that the patching was successful:

```bash
grep -n "psql" firmadyne/scripts/getArch.sh
# Should show commented out psql commands
```

Sources: [setup.sh:45](), [README.md:15]()

### Permission and Sudo Issues

FAT requires sudo privileges for network interface creation and QEMU operations. Common permission-related problems:

**Sudo Password Configuration**

The `fat.config` file must contain a valid sudo password:

```ini
[DEFAULT]
sudo_password=your_actual_password
firmadyne_path=/path/to/firmadyne
```

**Network Interface Creation Failures**

If network setup fails, check that your user has permission to create bridge interfaces and that the required packages are installed:

```bash
sudo brctl show  # Verify bridge utilities work
sudo tunctl -t test  # Test tun/tap interface creation
```

Sources: [README.md:29-35](), [fat.config]()

## Runtime and Emulation Issues

### Architecture Detection Problems

FAT uses Firmadyne's `getArch.sh` script to identify firmware architecture. Detection can fail due to:

#### Troubleshooting Architecture Detection

```mermaid
flowchart TD
    A["firmware_file"] --> B["extractor.py"]
    B --> C["getArch.sh"]
    C --> D{"Architecture detected?"}
    D -->|Yes| E["mips/mipseb/arm/x86"]
    D -->|No| F["Check extraction logs"]
    F --> G["Verify binwalk output"]
    G --> H["Manual architecture override"]
    
    E --> I["makeImage.sh"]
    I --> J["inferNetwork.sh"]
    J --> K["run.sh with QEMU"]
    
    H --> I
```

**Manual Architecture Override**

If automatic detection fails, you can manually specify the architecture by modifying the Firmadyne workflow or examining the extracted filesystem manually.

Sources: [README.md:76-77](), [firmadyne/scripts/getArch.sh]()

### Network Interface Detection Issues

Network interface detection is performed by `inferNetwork.sh` with a default 60-second timeout. Common issues include:

**Timeout Too Short**

If no network interfaces are detected, increase the timeout value:

```bash
# Edit firmadyne/scripts/inferNetwork.sh
# Change from:
timeout --preserve-status --signal SIGINT 60 "${SCRIPT_DIR}/run.${ARCH}.sh" "${IID}"
# To:
timeout --preserve-status --signal SIGINT 120 "${SCRIPT_DIR}/run.${ARCH}.sh" "${IID}"
```

**Network Configuration Debugging**

```mermaid
graph TD
    A["inferNetwork.sh"] --> B["run.ARCH.sh"]
    B --> C["QEMU boot"]
    C --> D{"Network interfaces found?"}
    D -->|Yes| E["Bridge creation br0, br1, etc."]
    D -->|No| F["Increase timeout"]
    F --> G["Check QEMU boot logs"]
    G --> H["Verify kernel compatibility"]
    
    E --> I["IP assignment"]
    I --> J["Ready for access"]
```

Sources: [README.md:122-126]()

### QEMU Version Compatibility

FAT supports multiple QEMU versions to handle compatibility issues across different platforms and firmware types.

#### QEMU Version Selection Matrix

| Ubuntu Version | Default QEMU | Recommended Static Build | Architecture Support |
|----------------|--------------|--------------------------|---------------------|
| 16.04 | 2.5.0 | 2.5.0 | All (arm, mips, mipsel) |
| 18.04 | 2.11.1 | 2.5.0 or 3.0.0 | Limited with system QEMU |
| 20.04 | 4.2+ | 3.0.0 | Use static builds |

**Using Specific QEMU Versions**

```bash
./fat.py firmware.bin --qemu 2.5.0  # Use bundled 2.5.0
./fat.py firmware.bin --qemu 3.0.0  # Use bundled 3.0.0
./fat.py firmware.bin               # Use system QEMU
```

**ARM Firmware Kernel Issues**

The ARM Firmadyne kernel has known compatibility issues with newer QEMU versions. Use QEMU 2.5.0 for ARM firmware:

```bash
./fat.py arm_firmware.bin --qemu 2.5.0
```

Sources: [README.md:120-121](), [README.md:92-117](), [qemu-builds/]()

## Platform-Specific Issues

### Ubuntu 20.04 Compatibility

Ubuntu 20.04 support required significant patching due to Python 2 deprecation:

#### Python 2/3 Migration Issues

```mermaid
graph LR
    A["Ubuntu 20.04"] --> B["Python 2 deprecated"]
    B --> C["binwalk deps.sh patches"]
    C --> D["extractor.py python3 shebang"]
    D --> E["makeNetwork.py python3 shebang"]
    
    F["Firmadyne scripts"] --> G["Python 2 dependencies"]
    G --> H["Runtime failures"]
    H --> I["setup.sh patches applied"]
    I --> J["Python 3 compatibility"]
```

The setup script applies these fixes automatically:

1. Changes Python requirement in binwalk dependencies
2. Updates shebang lines in Firmadyne scripts
3. Installs Python 3 compatible packages

Sources: [setup.sh:19-20](), [setup.sh:47-48](), [README.md:130-131]()

### Virtual Machine Recommendations

FAT is designed to run in a controlled environment. Virtual machine setup considerations:

**Recommended VM Configuration**

| Component | Specification | Reason |
|-----------|---------------|---------|
| OS | Ubuntu 18.04/20.04 | Tested compatibility |
| RAM | 4GB minimum | QEMU emulation overhead |
| Storage | 20GB+ | Firmware extraction artifacts |
| Network | Bridge mode | Access to emulated firmware |

**Docker/Container Limitations**

FAT requires kernel modules and network interface creation that may not work in containerized environments. Use full VMs for best compatibility.

Sources: [README.md:19]()

## Advanced Configuration Options

### Custom QEMU Builds

FAT includes static QEMU builds for compatibility, but you can build custom versions for specific requirements.

#### Building Static QEMU

The repository includes build instructions for creating static QEMU binaries on Ubuntu 16.04:

**Build Process Overview**

```mermaid
flowchart TD
    A["Ubuntu 16.04 VM"] --> B["Install build dependencies"]
    B --> C["Download QEMU source"]
    C --> D["Configure with static flags"]
    D --> E["Compile for target architectures"]
    E --> F["Install to build directory"]
    
    G["Target Architectures"] --> H["arm-softmmu"]
    G --> I["mips-softmmu"]
    G --> J["mipsel-softmmu"]
    
    H --> E
    I --> E
    J --> E
```

**QEMU 2.5.0 Build Configuration**

```bash
./configure --prefix=$(realpath ../qemu-2.5.0-build) \
  --static \
  --target-list=arm-softmmu,mips-softmmu,mipsel-softmmu \
  --disable-smartcard \
  --disable-libusb \
  --disable-usb-redir
```

Sources: [README.md:155-164]()

### Firmadyne Configuration Customization

Advanced users can modify Firmadyne behavior by editing configuration files and scripts:

**Key Configuration Points**

| File | Purpose | Common Modifications |
|------|---------|---------------------|
| `firmadyne.config` | Core Firmadyne settings | FIRMWARE_DIR path |
| `scripts/inferNetwork.sh` | Network detection | Timeout values |
| `scripts/makeImage.sh` | Disk image creation | Size limits |
| `sources/extractor/extractor.py` | Firmware extraction | File type support |

Sources: [setup.sh:42](), [firmadyne/firmadyne.config]()

## Debugging Techniques

### Log Analysis and Verbose Output

FAT provides limited debugging output by default. To get more detailed information:

**Enable Verbose Logging**

Modify the Firmadyne scripts to add debug output or run components individually:

```bash
# Run extraction manually
cd firmadyne
python3 sources/extractor/extractor.py -b brand -f firmware.bin -r rootfs -k kernel

# Test architecture detection
./scripts/getArch.sh path/to/extracted/filesystem

# Test image creation
./scripts/makeImage.sh 1 /path/to/kernel
```

### Component Isolation Testing

Test individual components to isolate issues:

#### FAT Component Debugging Flow

```mermaid
graph TD
    A["fat.py failure"] --> B{"Which component failed?"}
    B -->|Extraction| C["Test binwalk directly"]
    B -->|Architecture| D["Run getArch.sh manually"]
    B -->|Image build| E["Test makeImage.sh"]
    B -->|Network| F["Run inferNetwork.sh"]
    B -->|QEMU| G["Test QEMU binary directly"]
    
    C --> H["Check binwalk dependencies"]
    D --> I["Verify filesystem extraction"]
    E --> J["Check disk space and permissions"]
    F --> K["Increase timeout values"]
    G --> L["Try different QEMU version"]
```

**Manual Component Testing**

```bash
# Test binwalk extraction
binwalk -e firmware.bin

# Test QEMU binary
./qemu-builds/2.5.0/qemu-system-arm --version

# Test network tools
sudo brctl show
sudo tunctl -t test-interface
```

Sources: [fat.py](), [firmadyne/scripts/]()

### File System and Artifact Inspection

Understanding FAT's file organization helps with debugging:

**Key Directories**

| Directory | Contents | Debugging Use |
|-----------|----------|---------------|
| `firmadyne/images/` | Extracted firmware and disk images | Check extraction results |
| `firmadyne/scratch/` | Temporary build files | Monitor build process |
| `qemu-builds/` | Static QEMU binaries | Verify QEMU availability |
| `binwalk/_*extracted/` | Binwalk extraction output | Raw firmware analysis |

**Cleanup and Reset**

Use `reset.py` to clean up artifacts between debugging sessions:

```bash
./reset.py  # Removes firmadyne/images/* and scratch/*
```

Sources: [reset.py](), [firmadyne/]()

---

