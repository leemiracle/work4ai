<!-- source: DeepWiki mcp.deepwiki.com · repo MoatLab/FEMU · page 2 Installation and Setup · fetched 2026-11-22 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [femu-scripts/femu-compile.sh](femu-scripts/femu-compile.sh)
- [femu-scripts/femu-copy-scripts.sh](femu-scripts/femu-copy-scripts.sh)
- [femu-scripts/pin.sh](femu-scripts/pin.sh)

</details>



This page provides detailed instructions for setting up FEMU (Fast EMUlator), including how to install dependencies, compile the source code, prepare the virtual machine environment, and get it running. For information about FEMU's architecture and internals, please see [System Architecture](#3).

## 1. Overview of Installation Process

The FEMU installation process consists of four main steps:

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Compile FEMU"]
    C --> D["Prepare VM Image"]
    D --> E["Run FEMU"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

Sources: [README.md:100-224]()

## 2. System Requirements

Before proceeding with installation, ensure your system meets these requirements:

| Component | Minimum Requirement |
|-----------|---------------------|
| CPU       | 8 cores (physical machine, not VM) |
| Memory    | 12GB RAM |
| Storage   | 10GB for FEMU + 80GB for VM image |
| OS        | Linux (Ubuntu preferred) |
| Software  | Git, GCC/G++, Make, Python 3 |

FEMU is designed to run on a physical machine. Running it inside a VM with nested virtualization is possible but not recommended due to performance degradation.

Sources: [README.md:228-240]()

## 3. Installation Steps

### 3.1 Cloning the Repository

First, clone the FEMU repository from GitHub:

```bash
git clone https://github.com/vtess/femu.git
cd femu
```

Sources: [README.md:108-109]()

### 3.2 Setting Up the Build Environment

Create and prepare the build directory:

```mermaid
flowchart TD
    A["Create build-femu/ directory"] --> B["Copy build scripts"]
    B --> C["Install dependencies"]
    C --> D["Configure FEMU"]
    D --> E["Compile FEMU"]
    
    subgraph "Scripts Used"
    F["femu-copy-scripts.sh"]
    G["pkgdep.sh"]
    H["femu-compile.sh"]
    end
    
    F -.-> B
    G -.-> C
    H -.-> D
    H -.-> E
```

Execute the following commands:

```bash
mkdir build-femu
cd build-femu
cp ../femu-scripts/femu-copy-scripts.sh .
./femu-copy-scripts.sh .
sudo ./pkgdep.sh
```

The `femu-copy-scripts.sh` script copies essential run scripts to your build directory.

Sources: [README.md:110-117](), [femu-scripts/femu-copy-scripts.sh:7-18]()

### 3.3 Compiling FEMU

Compile FEMU using the provided script:

```bash
./femu-compile.sh
```

This script:
1. Detects the number of CPU cores on your system
2. Cleans any previous build
3. Configures QEMU with KVM support, x86_64 target, and network support
4. Compiles FEMU using multiple cores for faster build

After successful compilation, the FEMU binary will be available at `x86_64-softmmu/qemu-system-x86_64`.

Sources: [README.md:122-125](), [femu-scripts/femu-compile.sh:1-13]()

## 4. Preparing a VM Image

FEMU runs as a virtual machine, so you need a VM image. There are two options:

### 4.1 Option 1: Using Pre-built VM Image (Recommended)

The FEMU project provides a pre-built VM image:

1. Fill in the form at the FEMU-VM-image-site: https://forms.gle/nEZaEe2fkj5B1bxt9
2. Download instructions will be sent to your email

This is the quickest way to get started with FEMU.

Sources: [README.md:153-158]()

### 4.2 Option 2: Building Your Own VM Image

```mermaid
flowchart TD
    A["Download Ubuntu Server ISO"] --> B["Create QCOW2 disk image"]
    B --> C["Install OS to disk image"]
    C --> D["Configure GRUB for serial console"]
    D --> E["Update GRUB and shutdown VM"]
    
    subgraph "GRUB Configuration"
    F["Edit /etc/default/grub:<br/>- Set console to ttyS0<br/>- Enable serial terminal<br/>- Configure serial params"]
    end
    
    C --> F
    F --> D
```

If you prefer to build your own VM image:

1. Download a Ubuntu server ISO:
```bash
mkdir -p ~/images/
cd ~/images
wget http://releases.ubuntu.com/20.04/ubuntu-20.04.3-live-server-amd64.iso
```

2. Create a QCOW2 disk image:
```bash
qemu-img create -f qcow2 femu.qcow2 80G
```

3. Install the guest OS to the disk image:
```bash
qemu-system-x86_64 -cdrom ubuntu-20.04.3-live-server-amd64.iso -hda femu.qcow2 -boot d -net nic -net user -m 8192 -localtime -smp 8 -cpu host -enable-kvm
```

4. After installation, boot the VM:
```bash
qemu-system-x86_64 -hda femu.qcow2 -net nic -net user -m 8192 -localtime -smp 8 -cpu host -enable-kvm
```

5. Inside the VM, configure GRUB for serial console:
   - Edit `/etc/default/grub`
   - Add or modify these lines:
     ```
     GRUB_CMDLINE_LINUX="ip=dhcp console=ttyS0,115200 console=tty console=ttyS0"
     GRUB_TERMINAL=serial
     GRUB_SERIAL_COMMAND="serial --unit=0 --speed=115200 --word=8 --parity=no --stop=1"
     ```

6. Update GRUB and shutdown:
```bash
sudo update-grub
sudo shutdown -h now
```

Sources: [README.md:159-203]()

## 5. Running FEMU

FEMU supports multiple operating modes. Select the appropriate script based on your needs:

```mermaid
flowchart LR
    FEMU["FEMU Executable<br/>(qemu-system-x86_64)"]
    
    subgraph "Mode Selection Scripts"
    BB["run-blackbox.sh"]
    WB["run-whitebox.sh"]
    NS["run-nossd.sh"]
    ZN["run-zns.sh"]
    end
    
    subgraph "Operating Modes"
    BBSSD["BlackBox SSD Mode<br/>(Device-managed FTL)"]
    OCSSD["WhiteBox SSD Mode<br/>(OpenChannel SSD)"]
    NOSSD["NoSSD Mode<br/>(Fast NVMe)"]
    ZNSSSD["ZNS SSD Mode<br/>(Zoned Namespace)"]
    end
    
    BB --> FEMU
    WB --> FEMU
    NS --> FEMU
    ZN --> FEMU
    
    FEMU --> BBSSD
    FEMU --> OCSSD
    FEMU --> NOSSD
    FEMU --> ZNSSSD
```

### 5.1 BlackBox SSD Mode

Emulates a traditional SSD with device-managed FTL:

```bash
./run-blackbox.sh
```

Note: BlackBox SSD parameters are currently hard-coded in `hw/femu/ftl/ftl.c`. You may need to modify them according to your requirements and recompile.

Sources: [README.md:242-252]()

### 5.2 WhiteBox SSD Mode (OpenChannel SSD)

Emulates an OpenChannel SSD that exposes internal flash management to the host:

```bash
./run-whitebox.sh
```

By default, this runs in OCSSD 2.0 mode. To use OCSSD 1.2, edit `run-whitebox.sh` and set `OCVER=1`.

Sources: [README.md:254-272]()

### 5.3 NoSSD Mode

Provides fast NVMe emulation without SSD-specific logic:

```bash
./run-nossd.sh
```

This mode is useful for basic performance benchmarking or emulating storage-class memory (SCM) like Intel Optane.

Sources: [README.md:274-284]()

### 5.4 ZNS SSD Mode

Emulates a Zoned Namespace SSD:

```bash
./run-zns.sh
```

Sources: [README.md:286-290]()

## 6. Accessing the FEMU VM

### 6.1 Console Access

If you configured your VM correctly, you should see a text-based login prompt in the terminal where you launched FEMU.

### 6.2 SSH Access

FEMU's run scripts map host port 8080 to guest port 22, allowing SSH access:

1. Install OpenSSH server in the VM:
```bash
sudo apt-get install openssh-server
```

2. From your host machine, connect via SSH:
```bash
ssh -p8080 username@localhost
```

Sources: [README.md:210-222]()

## 7. Performance Optimization

For optimal performance, you can use CPU pinning to assign specific CPU cores to the VM:

```bash
./pin.sh
```

The `pin.sh` script:
1. Pins virtual CPUs to specific physical CPUs
2. Pins the QEMU main thread to the remaining CPUs

This improves performance by reducing CPU contention and context switching.

Sources: [README.md:228-240](), [femu-scripts/pin.sh:1-14]()

## 8. Tested Environment Compatibility

### 8.1 Host Environment

FEMU has been successfully compiled and tested on:

| Linux Distribution | Kernel | GCC    | Ninja  | Python |
| :---------------- | :----- | :----- | :----- | :----- |
| Gentoo           | 5.10   | 9.3.0  | 1.10.1 | 3.7.9  |
| Ubuntu 16.04.5   | 4.15.0 | 5.4.0  | 1.8.2  | 3.6.0  |
| Ubuntu 20.04.1   | 5.4.0  | 9.3.0  | 1.10.0 | 3.8.2  |
| Ubuntu 22.04.2   | 5.15.0 | 11.3.0 | 1.10.1 | 3.10.6 |

### 8.2 Guest Environment

Compatibility of FEMU modes with different guest kernel versions:

| Mode \ Guest Kernel | 4.16 | 4.20 | 5.4 | 5.10 | 6.1 | 6.9 |
| :----------------- | :--: | :--: | :--: | :--: | :--: | :--: |
| NoSSD              | ✓    | ✓    | ✓    | ✓    | ✓    | ✓    |
| BlackBox SSD       | ✓    | ✓    | ✓    | ✓    | ✓    | ✓    |
| OpenChannel-SSD v1.2 | ✓  | ✓    | ✓    | ✓    | ✗    | ✗    |
| OpenChannel-SSD v2.0 | ✗  | ✓    | ✓    | ✓    | ✗    | ✗    |
| Zoned-Namespace (ZNS) SSD | ✗ | ✗  | ✗    | ✓    | ✓    | ✓    |

Sources: [README.md:128-146]()

## 9. Troubleshooting

### 9.1 Common Issues

1. **Compilation Failures**:
   - Ensure all dependencies are installed (`pkgdep.sh`)
   - Check host system compatibility (see Section 8.1)

2. **VM Won't Boot**:
   - Verify KVM is enabled and functioning
   - Ensure your CPU supports virtualization and it's enabled in BIOS
   - Check you have sufficient memory (at least 12GB recommended)

3. **Poor Performance**:
   - Use CPU pinning (`pin.sh`)
   - Ensure you're running on a physical machine, not inside another VM
   - Allocate sufficient memory to the VM

For additional assistance, refer to the [FEMU GitHub page](https://github.com/vtess/FEMU) or submit an issue.

---

