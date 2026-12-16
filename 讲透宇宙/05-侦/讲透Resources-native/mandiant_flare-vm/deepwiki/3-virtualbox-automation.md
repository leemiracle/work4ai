<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-vm · page 3 VirtualBox Automation · fetched 2026-11-16 -->

# VirtualBox Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [virtualbox/README.md](virtualbox/README.md)
- [virtualbox/vboxcommon.py](virtualbox/vboxcommon.py)

</details>



The VirtualBox Automation system provides a suite of Python scripts to streamline the creation, configuration, management, and export of FLARE-VM virtual machines. These tools help analysts efficiently set up consistent environments for malware analysis and reverse engineering, manage VM snapshots, control network isolation, and create distributable VMs. For detailed information about creating and building VMs, see [VM Creation and Building](#3.1). For snapshot management specifics, see [Snapshot Management](#3.2).

## 1. Core Architecture

The VirtualBox Automation system is built around a central module (`vboxcommon.py`) that provides common functionality used by specialized scripts for specific VM management tasks.

### VirtualBox Automation Architecture

```mermaid
flowchart TD
    subgraph "FLARE-VM VirtualBox Automation"
        vboxcommon["vboxcommon.py<br>Core VBox Management"]
        
        clean["vbox-clean-snapshots.py<br>Delete Snapshots Recursively"]
        adapter["vbox-adapter-check.py<br>Verify Network Isolation"]
        export["vbox-export-snapshot.py<br>Export VM to OVA"]
        build["vbox-build-flare-vm.py<br>Automate VM Creation"]
        
        vboxcommon --> clean
        vboxcommon --> adapter
        vboxcommon --> export
        vboxcommon --> build
        
        build --> yaml["YAML Configuration Files"]
    end
    
    vboxmanage["VBoxManage CLI Tool"] <--> vboxcommon
    
    user(("User")) --> clean
    user --> adapter
    user --> export
    user --> build
```

The system works by providing Python wrappers around VirtualBox's command-line interface (VBoxManage) to automate common tasks and implement higher-level workflows.

Sources: [virtualbox/vboxcommon.py:45-90](), [virtualbox/README.md:1-13]()

## 2. Core Functionality

The `vboxcommon.py` module serves as the foundation for all VirtualBox automation scripts, providing essential functions for VM management.

### Key Functions in vboxcommon.py

```mermaid
classDiagram
    class "vboxcommon.py" {
        +run_vboxmanage()
        +get_vm_uuid()
        +get_vm_state()
        +ensure_vm_running()
        +ensure_vm_shutdown()
        +restore_snapshot()
        +export_vm()
        +set_network_to_hostonly()
        +ensure_hostonlyif_exists()
    }
    
    class "VirtualBox Management" {
        VM State Control
        Snapshot Operations
        Network Configuration
        VM Export
    }
    
    "vboxcommon.py" --> "VirtualBox Management" : implements
```

### Key Component Functions

The core functionality includes:

1. **VM State Management**
   - `get_vm_state`: Retrieves the current state of a VM (running, poweroff, saved, etc.)
   - `ensure_vm_running`: Ensures a VM is running and a user is logged in
   - `ensure_vm_shutdown`: Safely shuts down a running VM

2. **Snapshot Operations**
   - `restore_snapshot`: Restores a VM to a specified snapshot

3. **Network Configuration**
   - `get_hostonlyif_name`: Gets the name of the host-only network interface
   - `ensure_hostonlyif_exists`: Ensures a host-only interface exists, creating one if needed
   - `set_network_to_hostonly`: Configures a VM to use only a host-only network adapter

4. **VM Export**
   - `export_vm`: Exports a VM to OVA format with SHA256 verification

5. **VBoxManage Integration**
   - `run_vboxmanage`: Core function that executes VBoxManage commands with error handling

Sources: [virtualbox/vboxcommon.py:45-90](), [virtualbox/vboxcommon.py:207-307]()

## 3. VirtualBox Scripts

FLARE-VM provides four main VirtualBox automation scripts, each addressing a specific VM management need.

### Script Functions and Relationships

```mermaid
flowchart LR
    subgraph "Network Management"
        adapter["vbox-adapter-check.py"]
        adapterF1["Check adapter status"]
        adapterF2["Identify security issues"]
        adapterF3["Convert to host-only"]
        adapter --- adapterF1
        adapter --- adapterF2
        adapter --- adapterF3
    end
    
    subgraph "Snapshot Management"
        clean["vbox-clean-snapshots.py"]
        cleanF1["List snapshots"]
        cleanF2["Recursively delete snapshots"]
        cleanF3["Skip specified snapshots"]
        clean --- cleanF1
        clean --- cleanF2
        clean --- cleanF3
        
        export["vbox-export-snapshot.py"]
        exportF1["Restore snapshot"]
        exportF2["Configure network"]
        exportF3["Export to OVA"]
        exportF4["Generate SHA256"]
        export --- exportF1
        export --- exportF2
        export --- exportF3
        export --- exportF4
    end
    
    subgraph "VM Automation"
        build["vbox-build-flare-vm.py"]
        buildF1["Restore base snapshot"]
        buildF2["Install FLARE-VM"]
        buildF3["Create snapshots"]
        buildF4["Apply customizations"]
        buildF5["Export to OVA"]
        build --- buildF1
        build --- buildF2
        build --- buildF3
        build --- buildF4
        build --- buildF5
    end
    
    build -.- export
```

### 3.1 vbox-adapter-check.py

This script checks and manages the network configuration of VirtualBox VMs:

- Displays the status of all network adapters for all VMs
- Identifies dynamic analysis VMs (those with `.dynamic` in the name)
- Detects and optionally corrects network adapters that could enable malware to access the internet
- Can disable non-host-only adapters in dynamic analysis VMs for isolation

Example output:
```
windows10 1: Enabled  HostOnly
windows10 2: Disabled Null
FLARE-VM.20240808.dynamic 1: Enabled  NAT
FLARE-VM.20240808.dynamic 2: Disabled NAT
```

Sources: [virtualbox/README.md:61-94]()

### 3.2 vbox-clean-snapshots.py

This script helps manage VirtualBox VM snapshots:

- Lists all snapshots in a specified VM
- Allows recursive deletion of snapshots and their children
- Can skip snapshots matching specified patterns
- Simplifies cleanup after creating many analysis snapshots

Sources: [virtualbox/README.md:6-58]()

### 3.3 vbox-export-snapshot.py

This script automates the process of exporting VirtualBox snapshots:

- Restores a specified snapshot
- Configures the VM with a single host-only network interface
- Exports the VM to OVA format
- Generates a SHA256 hash file for verification
- Allows custom descriptions and export directories

```mermaid
sequenceDiagram
    participant User
    participant Script as "vbox-export-snapshot.py"
    participant vboxcommon as "vboxcommon.py"
    participant VBox as "VBoxManage"
    
    User->>Script: Run with VM/snapshot names
    Script->>vboxcommon: restore_snapshot()
    vboxcommon->>VBox: Restore snapshot
    Script->>vboxcommon: set_network_to_hostonly()
    vboxcommon->>VBox: Configure network
    Script->>vboxcommon: export_vm()
    vboxcommon->>VBox: Export VM to OVA
    vboxcommon->>Script: Return export path
    Script->>Script: Generate SHA256
    Script->>User: Show completion message
```

Sources: [virtualbox/README.md:96-120](), [virtualbox/vboxcommon.py:168-205]()

### 3.4 vbox-build-flare-vm.py

This script provides end-to-end automation for creating FLARE-VM virtual machines:

- Restores a pre-existing "BUILD-READY" snapshot of a clean Windows installation
- Copies FLARE-VM installation files into the guest VM
- Installs FLARE-VM and required tools
- Creates a "base" snapshot
- Generates subsequent snapshots based on YAML configuration
- Can export VMs as OVA files

The script relies on a YAML configuration file that specifies:
- VM name and export details
- Snapshot information
- Custom commands to execute
- Legal notices to apply
- Files/folders to exclude during cleanup

```mermaid
flowchart TD
    Start(["Start"]) --> RestoreBase["Restore BUILD-READY Snapshot"]
    RestoreBase --> CopyFiles["Copy Installation Files"]
    CopyFiles --> InstallFLARE["Install FLARE-VM"]
    InstallFLARE --> BaseSnapshot["Create base Snapshot"]
    BaseSnapshot --> ReadConfig["Read YAML Configuration"]
    ReadConfig --> ProcessSnapshots["Process Configured Snapshots"]
    
    subgraph "For Each Snapshot"
        ProcessSnapshots --> RestoreParent["Restore Parent Snapshot"]
        RestoreParent --> RunCommands["Run Custom Commands"]
        RunCommands --> ApplyLegal["Apply Legal Notices"]
        ApplyLegal --> Cleanup["Perform Cleanup"]
        Cleanup --> CreateSnap["Create New Snapshot"]
        CreateSnap --> ExportOVA["Export to OVA (Optional)"]
    end
    
    ExportOVA --> End(["Complete"])
```

Sources: [virtualbox/README.md:122-139]()

## 4. Network Isolation Management

For effective malware analysis, proper network isolation is critical. The VirtualBox automation scripts provide several features to manage network isolation:

### 4.1 Host-Only Network Configuration

The `set_network_to_hostonly` function in `vboxcommon.py` configures VMs to use only a host-only network adapter:

1. Ensures the VM is shut down
2. Verifies or creates a host-only interface
3. Sets all network adapters to "none"
4. Configures only NIC 1, setting it to "hostonly"
5. Verifies the configuration was applied correctly

Host-only networking provides an isolated environment where the VM can communicate with the host machine but not access the external network, preventing malware from communicating with command and control servers or downloading additional payloads.

Sources: [virtualbox/vboxcommon.py:121-159]()

### 4.2 Network Adapter Checking

The `vbox-adapter-check.py` script helps maintain network isolation by:

1. Identifying all VM network adapters and their types (NAT, Bridged, Host-Only, etc.)
2. Flagging potential security risks in dynamic analysis VMs
3. Optionally converting non-isolated adapters to host-only adapters

This is particularly important for VMs with `.dynamic` in their name, as these are assumed to be used for dynamic malware analysis and should not have internet access.

Sources: [virtualbox/README.md:61-94]()

## 5. Practical Examples

### 5.1 Exporting a Snapshot

To export a VM snapshot named "Clean" from a VM named "FLARE-VM" with a custom description:

```
./vbox-export-snapshot.py "FLARE-VM" "Clean" --description "Clean FLARE-VM snapshot with all tools installed"
```

The script will:
1. Restore the "Clean" snapshot
2. Configure the VM for host-only networking
3. Export the VM to `~/EXPORTED VMS/Clean.ova`
4. Generate a SHA256 hash file at `~/EXPORTED VMS/Clean.ova.sha256`

Sources: [virtualbox/README.md:96-120]()

### 5.2 Cleaning Up Snapshots

To delete all snapshots in a VM named "FLARE-VM.analysis" except those containing the word "clean":

```
./vbox-clean-snapshots.py "FLARE-VM.analysis" --skip "clean"
```

The script will:
1. List all snapshots in the VM
2. Identify snapshots to be deleted (excluding those with "clean" in the name)
3. Prompt for confirmation
4. Delete the selected snapshots recursively

Sources: [virtualbox/README.md:6-58]()

### 5.3 Automating VM Creation

A typical workflow using `vbox-build-flare-vm.py` involves:

1. Creating a clean Windows VM with VirtualBox
2. Setting up the VM to meet FLARE-VM requirements
3. Creating a "BUILD-READY" snapshot
4. Creating a YAML configuration file
5. Running the build script

Example YAML configuration structure:
```yaml
vm_name: "FLARE-VM.base"
exported_vm_name: "FLARE-VM"
snapshots:
  - name: "base"
    description: "Clean FLARE-VM installation"
    export: true
    custom_commands:
      - "powershell -c \"Set-ExecutionPolicy Unrestricted\""
  - name: "configured"
    parent: "base"
    description: "Configured for analysis"
    export: true
    exclude_cleanup:
      - "C:\\Tools"
```

Sources: [virtualbox/README.md:122-139]()

## Summary

The VirtualBox Automation system in FLARE-VM provides a comprehensive set of tools for managing virtual machines for malware analysis and reverse engineering. By automating common tasks such as snapshot management, network isolation, and VM export, these scripts help analysts maintain efficient, consistent, and secure analysis environments.

The core module `vboxcommon.py` provides the foundation, while specialized scripts address specific needs like cleaning up snapshots, verifying network isolation, exporting VMs, and automating VM creation. Together, these tools streamline the process of setting up and maintaining FLARE-VM environments in VirtualBox.

---

