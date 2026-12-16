<!-- source: DeepWiki mcp.deepwiki.com · repo redcanaryco/atomic-red-team · page 5 Linux and macOS Techniques · fetched 2026-11-19 -->

# Linux and macOS Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [atomics/T1082/T1082.md](atomics/T1082/T1082.md)
- [atomics/T1082/T1082.yaml](atomics/T1082/T1082.yaml)
- [atomics/T1113/T1113.md](atomics/T1113/T1113.md)
- [atomics/T1113/T1113.yaml](atomics/T1113/T1113.yaml)

</details>



This page documents the Linux and macOS specific atomic tests available in the Atomic Red Team repository. These tests allow you to simulate attacker behaviors on Unix-like systems to validate your security controls. For Windows-specific techniques, see [Windows-specific Techniques](#4).

## Overview of Atomic Tests for Unix-like Systems

The Atomic Red Team repository includes numerous tests specifically designed for Linux and macOS environments. These tests simulate various adversary tactics and techniques as mapped to the MITRE ATT&CK framework.

```mermaid
flowchart TD
    subgraph "Linux and macOS Tests"
        LinuxTests["Linux Tests<br>143 Tests"]
        MacOSTests["macOS Tests<br>131 Tests"]
        FreeBSDTests["FreeBSD Tests"]
    end
    
    subgraph "ATT&CK Tactics Categories"
        Discovery["Discovery Techniques"]
        Collection["Collection Techniques"]
        Execution["Execution Techniques"]
        PersistencePrivesc["Persistence & Privilege Escalation"]
        DefenseEvasion["Defense Evasion"]
        CommandControl["Command and Control"]
    end
    
    LinuxTests --> Discovery
    LinuxTests --> Collection
    LinuxTests --> Execution
    LinuxTests --> PersistencePrivesc
    LinuxTests --> DefenseEvasion
    LinuxTests --> CommandControl
    
    MacOSTests --> Discovery
    MacOSTests --> Collection
    MacOSTests --> Execution
    MacOSTests --> PersistencePrivesc
    MacOSTests --> DefenseEvasion
    
    FreeBSDTests --> Discovery
    FreeBSDTests --> Collection
```

Sources: [atomics/T1082/T1082.yaml:20-39](), [atomics/T1082/T1082.yaml:87-114]()

## Atomic Test Structure for Unix-like Systems

Linux and macOS atomic tests follow a consistent YAML structure that defines key components for test execution:

```mermaid
flowchart TD
    YAML["YAML Test Definition"] --> Technique["ATT&CK Technique ID"]
    YAML --> DisplayName["Display Name"]
    YAML --> AtomicTests["Atomic Tests Array"]
    
    AtomicTests --> Test["Atomic Test"]
    Test --> Name["Test Name"]
    Test --> GUID["Auto-Generated GUID"]
    Test --> Description["Description"]
    Test --> Platforms["Supported Platforms<br>linux, macos"]
    Test --> InputArgs["Input Arguments"]
    Test --> Dependencies["Dependencies"]
    Test --> Executor["Executor"]
    
    InputArgs --> ArgName["Argument Name"]
    InputArgs --> ArgDesc["Argument Description"]
    InputArgs --> ArgType["Argument Type"]
    InputArgs --> ArgDefault["Argument Default Value"]
    
    Dependencies --> DepDesc["Dependency Description"]
    Dependencies --> PrereqCmd["Prerequisite Command"]
    Dependencies --> GetPrereqCmd["Get Prerequisite Command"]
    
    Executor --> ExecName["Executor Name<br>(sh, bash)"]
    Executor --> ExecCommand["Command"]
    Executor --> CleanupCmd["Cleanup Command"]
    Executor --> Elevation["Elevation Required"]
```

Sources: [atomics/T1082/T1082.yaml:1-5](), [atomics/T1113/T1113.yaml:1-3]()

## Common Executors for Unix-like Systems

Linux and macOS tests in Atomic Red Team commonly use the following executors:

| Executor | Description | Platforms |
|----------|-------------|-----------|
| `sh` | POSIX-compatible shell | Linux, macOS, FreeBSD |
| `bash` | Bash shell (with Bash-specific features) | Linux, macOS |
| `command_prompt` | For tests involving Windows tools connecting to Linux servers | Executed from Windows targeting Linux |

Sources: [atomics/T1082/T1082.yaml:107-114](), [atomics/T1113/T1113.yaml:20-25]()

## Discovery Techniques

Discovery techniques are used by adversaries to gain knowledge about the target system. Linux and macOS offer various system commands for gathering information.

### System Information Discovery

These techniques help gather basic operating system and hardware information:

```mermaid
flowchart LR
    subgraph "System Information Commands"
        uname["uname -a<br>Basic OS Info"]
        sysfiles["OS Release Files<br>/etc/os-release<br>/etc/lsb-release"]
        uptime["uptime<br>System Uptime"]
        hwinfo["Hardware Info Commands<br>system_profiler (macOS)<br>dmidecode (Linux)"]
        kernel_mods["Kernel Modules<br>lsmod<br>kmod list"]
    end
    
    subgraph "VM Detection Methods"
        product_name["Product Name Check<br>/sys/class/dmi/id/*"]
        virt_modules["VM Kernel Modules<br>vmware, vbox, xen"]
        hardware_check["Hardware Signature<br>Check"]
    end
    
    subgraph "Other Discovery"
        hostname["hostname<br>System Name"]
        env_vars["env<br>Environment Variables"]
        sip["csrutil status<br>macOS SIP Status"]
    end
    
    uname --> OS_INFO["OS Information"]
    sysfiles --> OS_INFO
    uptime --> SYS_STATUS["System Status"]
    hwinfo --> HW_INFO["Hardware Information"]
    kernel_mods --> KERNEL_INFO["Kernel Information"]
    
    product_name --> VM_DETECT["Virtual Machine Detection"]
    virt_modules --> VM_DETECT
    hardware_check --> VM_DETECT
    
    hostname --> HOST_INFO["Host Information"]
    env_vars --> ENV_INFO["Environment Information"]
    sip --> SECURITY_INFO["Security Configuration"]
```

Sources: [atomics/T1082/T1082.yaml:26-47](), [atomics/T1082/T1082.yaml:50-81](), [atomics/T1082/T1082.yaml:104-114](), [atomics/T1082/T1082.yaml:162-172](), [atomics/T1082/T1082.yaml:173-182]()

#### Example Linux System Information Discovery Commands

```bash
# Basic OS information
uname -a
cat /etc/os-release
cat /etc/lsb-release
cat /etc/redhat-release
cat /etc/issue

# Hardware and VM detection
cat /sys/class/dmi/id/product_name
cat /sys/class/dmi/id/chassis_vendor
lsmod | grep -i "vmware\|vbox\|virtualbox"
dmidecode | grep -i "vmware\|virtualbox\|qemu"

# Kernel modules
lsmod
kmod list
grep vmw /proc/modules

# System name
hostname
```

Sources: [atomics/T1082/T1082.yaml:26-47](), [atomics/T1082/T1082.yaml:50-81]()

#### Example macOS System Information Discovery Commands

```bash
# System information
system_profiler
ls -al /Applications

# Hardware information
sysctl -n hw.model

# Security configuration
csrutil status

# Environment variables
env
```

Sources: [atomics/T1082/T1082.yaml:15-25](), [atomics/T1082/T1082.yaml:173-182](), [atomics/T1082/T1082.yaml:162-172](), [atomics/T1082/T1082.yaml:516-522]()

### VM Detection Techniques

Many Linux and macOS atomic tests include methods for detecting virtualized environments, which is a common technique used by malware to avoid analysis in sandboxes:

| Detection Target | Linux Command | Purpose |
|------------------|---------------|---------|
| BIOS/Firmware | `cat /sys/class/dmi/id/bios_version` | Check for hypervisor BIOS signatures |
| Product Name | `cat /sys/class/dmi/id/product_name` | Look for VM product names |
| Chassis Vendor | `cat /sys/class/dmi/id/chassis_vendor` | Check for virtualization vendor names |
| Hardware Info | `dmidecode` | Get detailed hardware info that may reveal VM |
| Virtual Devices | `cat /proc/scsi/scsi` | Check for virtual SCSI devices |
| Kernel Modules | `lsmod \| grep -i "vbox\|vmw"` | Detect VM-specific kernel modules |
| macOS Hardware | `sysctl -n hw.model` | Get Mac hardware model, may indicate VM |

Sources: [atomics/T1082/T1082.yaml:50-81](), [atomics/T1082/T1082.yaml:83-98](), [atomics/T1082/T1082.yaml:347-357](), [atomics/T1082/T1082.yaml:516-522]()

## Collection Techniques

Collection techniques involve gathering and exfiltrating data from the target system.

### Screen Capture

Screen capture tests demonstrate different methods adversaries may use to collect visual information from the target system:

```mermaid
flowchart TD
    subgraph "Screen Capture Techniques"
        direction LR
        subgraph "macOS"
            screencapture["screencapture<br>Native macOS utility"]
            screencapture_silent["screencapture -x<br>Silent capture (no sound)"]
        end
        
        subgraph "Linux"
            xwd["xwd<br>X Window Dump"]
            xwud["xwud<br>Display X Window Dump"]
            import["import<br>ImageMagick tool"]
        end
    end
    
    screencapture --> PNG["PNG Screenshot"]
    screencapture_silent --> PNG
    
    xwd --> XWD["XWD Format Screenshot"]
    XWD --> xwud
    import --> PNG
```

Sources: [atomics/T1113/T1113.yaml:4-37](), [atomics/T1113/T1113.yaml:38-98](), [atomics/T1113/T1113.yaml:100-147]()

#### Example Screen Capture Commands

**macOS Screen Capture:**
```bash
# Standard capture (with camera shutter sound)
screencapture /tmp/screenshot.png

# Silent capture (no camera shutter sound)
screencapture -x /tmp/screenshot.png
```

Sources: [atomics/T1113/T1113.yaml:4-37]()

**Linux Screen Capture:**
```bash
# X Window Dump method
xwd -root -out /tmp/screenshot.xwd
xwud -in /tmp/screenshot.xwd  # To view the captured image

# ImageMagick method
import -window root /tmp/screenshot.png
```

Sources: [atomics/T1113/T1113.yaml:38-98](), [atomics/T1113/T1113.yaml:100-147]()

## Common Dependencies and Prerequisites

Many Linux and macOS tests require specific packages to be installed. The test definitions include commands to check for and install these dependencies.

### Example Dependencies for Screen Capture

**Linux X Windows Dependencies:**
```bash
# Check if X11 apps are installed (Red Hat based)
rpm -q xorg-x11-apps

# Install if needed
yum install -y xorg-x11-apps

# For Debian-based systems
dpkg -s x11-apps
apt-get install x11-apps
```

Sources: [atomics/T1113/T1113.yaml:38-71]()

**Linux ImageMagick Dependencies:**
```bash
# Check if import tool is available
import -help > /dev/null 2>&1

# Install if needed (Debian-based)
sudo apt install graphicsmagick-imagemagick-compat

# For FreeBSD
pkg install -y ImageMagick7
```

Sources: [atomics/T1113/T1113.yaml:111-141]()

## Execution Flow for Linux/macOS Tests

The typical execution flow for Linux and macOS atomic tests includes:

```mermaid
flowchart LR
    Start["Start Test"] --> CheckDeps["Check Dependencies"]
    CheckDeps -->|"Missing"| InstallDeps["Install Dependencies"]
    CheckDeps -->|"Satisfied"| RunTest["Run Test Command"]
    InstallDeps --> RunTest
    RunTest --> CleanUp["Run Cleanup Command"]
    CleanUp --> End["End Test"]
```

Sources: [atomics/T1082/T1082.yaml:26-49](), [atomics/T1113/T1113.yaml:38-71]()

## Executing Linux/macOS Atomic Tests

To execute a Linux or macOS atomic test, you'll typically:

1. Clone the Atomic Red Team repository
2. Navigate to the specific technique directory
3. Review the test YAML to understand prerequisites
4. Run the test command using appropriate shell (bash, sh)
5. Execute cleanup commands afterward

For example, to execute a System Information Discovery test on Linux:

```bash
# Execute a system information discovery test
uname -a >> /tmp/T1082.txt
cat /etc/os-release >> /tmp/T1082.txt
cat /tmp/T1082.txt
rm /tmp/T1082.txt  # Cleanup
```

Sources: [atomics/T1082/T1082.yaml:39-48]()

## Key Differences Between Linux and macOS Testing

While many tests work across both platforms, there are some platform-specific differences to be aware of:

| Feature | Linux | macOS |
|---------|-------|-------|
| Screen Capture | Uses X11 tools (`xwd`, `import`) | Uses `screencapture` utility |
| VM Detection | Checks kernel modules, DMI info | Uses `sysctl` and `system_profiler` |
| Security Features | Various depending on distribution | Checks System Integrity Protection (SIP) |
| Package Management | `apt`, `yum`, `dnf` depending on distro | `brew` for dependencies |
| Shell Environment | Primarily `bash` or `sh` | Primarily `bash` or `zsh` |

Sources: [atomics/T1113/T1113.yaml:4-37](), [atomics/T1113/T1113.yaml:38-98](), [atomics/T1082/T1082.yaml:173-182](), [atomics/T1082/T1082.yaml:516-522]()

## Conclusion

Linux and macOS atomic tests provide a powerful way to validate security controls on Unix-like operating systems. By simulating real adversary techniques with these atomic tests, security teams can verify their detection and prevention mechanisms are effective across different MITRE ATT&CK tactics and techniques.

Remember to execute these tests only in controlled environments with proper authorization, as they simulate actual adversary behaviors that could potentially impact system stability or security.

Sources: [atomics/T1082/T1082.yaml](), [atomics/T1113/T1113.yaml]()

---

