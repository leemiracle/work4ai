<!-- source: DeepWiki mcp.deepwiki.com · repo firmadyne/firmadyne · page 7 System Management · fetched 2026-11-16 -->

# System Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [download.sh](download.sh)
- [scripts/delete.sh](scripts/delete.sh)

</details>



## Purpose and Scope

This document covers the management of FIRMADYNE system instances, including binary dependency management, project cleanup procedures, and system maintenance operations. System management encompasses the lifecycle operations that occur before and after the core firmware analysis workflow.

For information about the firmware processing pipeline itself, see [Firmware Processing Pipeline](#4). For emulation runtime management, see [Firmware Emulation](#5).

## Binary Management

FIRMADYNE requires several binary dependencies for proper operation across different architectures. The system provides automated binary acquisition through the `download.sh` script.

### Binary Dependencies

The system downloads the following components:

| Component | Architecture | Purpose |
|-----------|-------------|---------|
| Kernel 2.6 | MIPS (LE/BE) | MIPS firmware emulation |
| Kernel 4.1 | ARM (LE) | ARM firmware emulation |
| Console | ARM/MIPS | System console access |
| libnvram | ARM/MIPS | NVRAM emulation library |

### Download Process

The `download` function in [download.sh:5-7]() uses `wget` to retrieve binaries with resume capability:

```bash
download(){
 wget -N --continue -P./binaries/ $*
}
```

All binaries are stored in the `./binaries/` directory for use by the emulation system.

**Binary Download Flow:**
```mermaid
flowchart TD
    START["download.sh"] --> SETUP["setup download function"]
    SETUP --> MIPS_K["download MIPS kernels"]
    MIPS_K --> ARM_K["download ARM kernel"]
    ARM_K --> CONSOLE["download console binaries"]
    CONSOLE --> NVRAM["download libnvram libraries"]
    NVRAM --> COMPLETE["binaries ready"]
    
    MIPS_K --> MIPSEL["vmlinux.mipsel"]
    MIPS_K --> MIPSEB["vmlinux.mipseb"]
    ARM_K --> ARMEL["zImage.armel"]
    CONSOLE --> CONS_ARM["console.armel"]
    CONSOLE --> CONS_MIPSEL["console.mipsel"]
    CONSOLE --> CONS_MIPSEB["console.mipseb"]
    NVRAM --> LIB_ARM["libnvram.so.armel"]
    NVRAM --> LIB_MIPSEL["libnvram.so.mipsel"]
    NVRAM --> LIB_MIPSEB["libnvram.so.mipseb"]
```

Sources: [download.sh:1-29]()

## Project Cleanup and Deletion

The `delete.sh` script provides comprehensive cleanup of FIRMADYNE projects, removing all associated resources including processes, network configurations, database entries, and filesystem artifacts.

### Cleanup Workflow

The deletion process follows a systematic approach to ensure complete resource cleanup:

**Project Deletion Process:**
```mermaid
flowchart TD
    START["delete.sh IID"] --> CONFIG["load firmadyne.config"]
    CONFIG --> VALIDATE["validate image ID"]
    VALIDATE --> PROC_CHECK["check running processes"]
    PROC_CHECK --> KILL_QEMU["kill QEMU processes"]
    KILL_QEMU --> KILL_RUN["kill run.sh processes"]
    KILL_RUN --> UMOUNT["unmount filesystems"]
    UMOUNT --> NET_DOWN["tear down network"]
    NET_DOWN --> DB_CLEAN["delete database entries"]
    DB_CLEAN --> FS_CLEAN["cleanup filesystem"]
    FS_CLEAN --> COMPLETE["project deleted"]
    
    PROC_CHECK --> QEMU_PID["ps grep qemu IID"]
    PROC_CHECK --> RUN_PID["ps grep IID/run.sh"]
    NET_DOWN --> TAP0["ifconfig tap IID_0 down"]
    NET_DOWN --> TAP1["ifconfig tap IID_1 down"]
    NET_DOWN --> TAP2["ifconfig tap IID_2 down"]
    NET_DOWN --> TAP3["ifconfig tap IID_3 down"]
    NET_DOWN --> TAP4["ifconfig tap IID_4 down"]
    DB_CLEAN --> DELETE_SQL["DELETE from image WHERE id=IID"]
    FS_CLEAN --> QEMU_TEMP["/tmp/qemu.IID*"]
    FS_CLEAN --> TAR_FILE["images/IID.tar.gz"]
    FS_CLEAN --> KERNEL_FILE["images/IID.kernel"]
    FS_CLEAN --> SCRATCH_DIR["scratch/IID/"]
```

Sources: [scripts/delete.sh:1-67]()

### Configuration Loading

The script first loads the FIRMADYNE configuration using a fallback mechanism [scripts/delete.sh:3-10]():

```bash
if [ -e ./firmadyne.config ]; then
    source ./firmadyne.config
elif [ -e ../firmadyne.config ]; then
    source ../firmadyne.config
else
    echo "Error: Could not find 'firmadyne.config'!"
    exit 1
fi
```

## Process Management

### QEMU Process Termination

The system identifies and terminates running QEMU instances associated with the target image ID [scripts/delete.sh:19-25]():

```bash
echo "checking the process table for a running qemu instance ..."
PID=`ps -ef | grep qemu | grep "${IID}" | grep -v grep | awk '{print $2}'`
if ! [ -z $PID ]; then
    echo "killing process ${PID}"
    sudo kill -9 ${PID}
fi
```

### Run Script Process Termination

Additionally, the system terminates any associated run scripts [scripts/delete.sh:27-31]():

```bash
PID1=`ps -ef | grep "${IID}\/run.sh" | grep -v grep | awk '{print $2}'`
if ! [ -z $PID1 ]; then
    echo "killing process ${PID1}"
    sudo kill ${PID1}
fi
```

Sources: [scripts/delete.sh:19-31]()

## Network Management

### Network Interface Cleanup

The system performs network interface cleanup by bringing down and removing TAP interfaces [scripts/delete.sh:37-42]():

```bash
echo "In case the network is configured, reconfigure it now ..."
for i in 0 .. 4; do
    sudo ifconfig tap${IID}_${i} down
    sudo tunctl -d tap${IID}_${i}
done
```

This ensures that network resources are properly released and interfaces are removed from the system.

Sources: [scripts/delete.sh:37-42]()

## Database Management

### Database Entry Removal

The system removes project metadata from the PostgreSQL database [scripts/delete.sh:44-46]():

```bash
echo "Remove the database entries ..."
psql -d firmware -U firmadyne -h 127.0.0.1 -t -q -c "DELETE from image WHERE id=${IID};"
```

This SQL command removes the image record associated with the specified image ID from the `image` table in the `firmware` database.

Sources: [scripts/delete.sh:44-46]()

## Filesystem Management

### Filesystem Cleanup

The system performs comprehensive filesystem cleanup, removing temporary files, images, and scratch directories [scripts/delete.sh:48-64]():

**Filesystem Cleanup Components:**

| Resource Type | File Pattern | Purpose |
|---------------|--------------|---------|
| QEMU temp files | `/tmp/qemu.${IID}*` | Runtime QEMU artifacts |
| Image archives | `./images/${IID}.tar.gz` | Firmware image archives |
| Kernel files | `./images/${IID}.kernel` | Associated kernel files |
| Scratch directories | `./scratch/${IID}/` | Temporary processing files |

### Unmounting Operations

Prior to filesystem cleanup, the system ensures any mounted filesystems are properly unmounted [scripts/delete.sh:33-35]():

```bash
echo "In case the filesystem is mounted, umount it now ..."
sudo ./scripts/umount.sh ${IID}
```

This calls the `umount.sh` script to safely unmount any filesystem associated with the image ID.

**System Management Architecture:**
```mermaid
graph TB
    subgraph "Binary Management"
        DOWNLOAD["download.sh"]
        BINDIR["./binaries/"]
        KERNELS["kernel binaries"]
        CONSOLE["console binaries"]
        LIBNVRAM["libnvram libraries"]
    end
    
    subgraph "Project Management"
        DELETE["delete.sh"]
        CONFIG_LOAD["firmadyne.config loading"]
        VALIDATION["image ID validation"]
    end
    
    subgraph "Process Management"
        PS_CHECK["ps process checking"]
        QEMU_KILL["QEMU termination"]
        RUN_KILL["run.sh termination"]
    end
    
    subgraph "Network Management"
        IFCONFIG["ifconfig operations"]
        TUNCTL["tunctl operations"]
        TAP_CLEANUP["TAP interface cleanup"]
    end
    
    subgraph "Database Management"
        PSQL["psql operations"]
        IMAGE_DELETE["image table deletion"]
        DB_CONN["firmware database"]
    end
    
    subgraph "Filesystem Management"
        UMOUNT["umount.sh"]
        TEMP_CLEAN["temp file cleanup"]
        IMAGE_CLEAN["image file cleanup"]
        SCRATCH_CLEAN["scratch directory cleanup"]
    end
    
    DOWNLOAD --> BINDIR
    BINDIR --> KERNELS
    BINDIR --> CONSOLE
    BINDIR --> LIBNVRAM
    
    DELETE --> CONFIG_LOAD
    CONFIG_LOAD --> VALIDATION
    VALIDATION --> PS_CHECK
    PS_CHECK --> QEMU_KILL
    PS_CHECK --> RUN_KILL
    
    DELETE --> UMOUNT
    UMOUNT --> TAP_CLEANUP
    TAP_CLEANUP --> IFCONFIG
    TAP_CLEANUP --> TUNCTL
    
    DELETE --> PSQL
    PSQL --> IMAGE_DELETE
    IMAGE_DELETE --> DB_CONN
    
    DELETE --> TEMP_CLEAN
    DELETE --> IMAGE_CLEAN
    DELETE --> SCRATCH_CLEAN
```

Sources: [scripts/delete.sh:33-64]()

---

