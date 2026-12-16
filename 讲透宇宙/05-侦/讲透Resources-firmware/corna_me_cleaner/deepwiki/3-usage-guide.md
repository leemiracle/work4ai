<!-- source: DeepWiki mcp.deepwiki.com · repo corna/me_cleaner · page 3 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [man/me_cleaner.1](man/me_cleaner.1)
- [man/me_cleaner.md](man/me_cleaner.md)

</details>



This guide provides comprehensive instructions on how to use me_cleaner to modify Intel ME/TXE firmware. We'll cover the basic workflow, requirements, and important considerations when using the tool to reduce the capabilities of Intel ME/TXE. 

For detailed information about specific command-line options, see [Command-Line Options](#3.1). For practical examples of common operations, see [Usage Examples](#3.2).

## Basic Workflow

The typical workflow for using me_cleaner involves extracting firmware, modifying it, and then flashing it back to the system:

**Diagram: me_cleaner Workflow**
```mermaid
flowchart TD
    SPI["SPI Programmer"] -->|"1. Read firmware"| DUMP["Full Firmware Dump"]
    DUMP -->|"2. Create"| BACKUP["Original Firmware Backup"]
    DUMP -->|"3. Process with"| ME["me_cleaner.py"]
    ME -->|"4. Generates"| MOD_FW["Modified Firmware"]
    MOD_FW -->|"5. Verify with --check"| VERIFY["Verification"]
    VERIFY -->|"6. Flash"| SPI
```

Sources: [README.md:45-55](), [man/me_cleaner.md:20-35]()

## Requirements

To use me_cleaner effectively, you need:

1. **Firmware Image**: Either a full firmware dump or an isolated ME/TXE region image.
   - A full dump is preferred as it allows for more cleaning options (like setting the disable bit)
   - Most operations work on either image type, but some require a full dump

2. **External SPI Programmer**: In most cases, you'll need an external SPI programmer to read and write the firmware, as the Intel ME firmware region is often non-writable from the operating system.

3. **Python**: me_cleaner is a Python script that requires Python to run.

Sources: [README.md:52-56](), [man/me_cleaner.md:32-35]()

## Standard Usage

The most common and recommended way to use me_cleaner is:

```
python me_cleaner.py -S -O modified_image.bin original_dump.bin
```

This command:
- Removes non-essential modules based on ME/TXE version
- Sets the HAP/AltMeDisable bit to disable ME/TXE after hardware initialization
- Saves the modified image to a separate file

Sources: [README.md:47-50]()

## ME/TXE Processing

me_cleaner processes firmware differently based on the ME/TXE generation:

**Diagram: Generation-Specific Processing**
```mermaid
flowchart TD
    INPUT["Input Firmware"] --> DETECT["detect_ME_type()"]
    DETECT --> VERSION{"ME/TXE Version"}
    VERSION -->|"Gen 1 (≤5.x)"| GEN1["Complete Removal"]
    VERSION -->|"Gen 2 (6.x-10.x)"| GEN2["Keep ROMP + BUP\n~90kB final size"]
    VERSION -->|"Gen 3 (≥11.x)"| GEN3["Keep rbe + kernel + syslib + bup\n~300kB final size"]
    
    GEN1 --> OUTPUT["Modified Firmware"]
    GEN2 --> OUTPUT
    GEN3 --> OUTPUT
    
    subgraph "Operations"
        OPS["Additional Operations"]
        OPS -->|"--soft-disable (-S)"| HAP["set_HAP_bit() / store_AltMeDisable()"]
        OPS -->|"--relocate (-r)"| REL["relocate_partition()"]
        OPS -->|"--truncate (-t)"| TRU["truncate_region()"]
        OPS -->|"--descriptor (-d)"| DES["modify_flashes_permission()"]
    end
    
    OUTPUT --> OPS
```

Sources: [README.md:58-78](), [man/me_cleaner.md:20-28]()

## Firmware Structure

Understanding the firmware structure helps in using me_cleaner effectively:

**Diagram: Firmware Structure and me_cleaner Operations**
```mermaid
graph TD
    subgraph "Full Firmware Image"
        FD["Flash Descriptor"]
        ME["ME/TXE Region"]
        BIOS["BIOS Region"]
        GBE["GbE Region"]
    end
    
    subgraph "ME/TXE Region"
        FPT["FPT Header (parsed by parse_firmware())"]
        PARTS["Partitions"]
        FTPR["FTPR Partition (find_ftpr())"]
        MODS["Modules (check_and_remove_modules())"]
        
        FPT --> PARTS
        PARTS --> FTPR
        PARTS --> OTHER_P["Other Partitions"]
        FTPR --> MODS
        MODS --> ESS["Essential Modules (kept)"]
        MODS --> NESS["Non-essential Modules (removed)"]
    end
    
    FD -->|"RegionFile access"| ME
    
    ME -->|"Before cleaning"| BEFORE["Large ME/TXE with many modules\n(1.5-7MB)"]
    ME -->|"After cleaning"| AFTER["Minimal ME/TXE with essential modules\n(90-300KB)"]
```

Sources: [README.md:62-71]()

## Command Options and Corresponding Functions

Each command-line option triggers specific functions in the me_cleaner code:

**Diagram: Command Options and Functions**
```mermaid
flowchart LR
    subgraph "Command Options"
        OP_S["-S --soft-disable"] 
        OP_r["-r --relocate"] 
        OP_t["-t --truncate"] 
        OP_d["-d --descriptor"] 
        OP_k["-k --keep-modules"] 
        OP_w["-w --whitelist"] 
        OP_b["-b --blacklist"] 
        OP_c["-c --check"] 
    end
    
    subgraph "me_cleaner Functions"
        FN_HAP["set_HAP_bit() / store_AltMeDisable()"]
        FN_REL["relocate_partition()"]
        FN_TRU["truncate_region()"]
        FN_DES["modify_flashes_permission()"]
        FN_MOD["check_and_remove_modules()"]
        FN_WL["remove_partition() with whitelist"]
        FN_BL["remove_partition() with blacklist"]
        FN_CHK["check_partition_signature()"]
    end
    
    OP_S --> FN_HAP
    OP_r --> FN_REL
    OP_t --> FN_TRU
    OP_d --> FN_DES
    OP_k --> FN_MOD
    OP_w --> FN_WL
    OP_b --> FN_BL
    OP_c --> FN_CHK
```

Sources: [man/me_cleaner.1:44-98](), [man/me_cleaner.md:53-109]()

## Important Considerations

### Safety Warnings

- **RISK OF BRICKING**: Modifying the Intel ME/TXE firmware is **extremely dangerous** and can potentially render your system unusable.
- Always backup your original firmware before making any modifications.
- Have a recovery plan in case the modified firmware doesn't work.

### Hardware Compatibility

| Consideration | Details |
|---------------|---------|
| Boot issues | Some motherboards may not boot without a valid ME firmware |
| Platform-specific behavior | Different platforms may behave differently with a modified ME/TXE firmware |
| ME/TXE features | All ME/TXE features become non-functional after cleaning |
| Flash protection | Many systems have write protection mechanisms requiring external hardware programmers |

Sources: [README.md:73-78](), [man/me_cleaner.md:41-45]()

## Verification

Always verify your modified firmware with the check option before flashing:

```
python me_cleaner.py -c modified_image.bin
```

This ensures that the essential parts of the firmware are still intact and valid.

Sources: [man/me_cleaner.md:139-140]()

## Supported Platforms

me_cleaner works on most Intel platforms from pre-Nehalem through Coffee Lake, including:

| PCH | CPU | ME Version | Status |
|-----|-----|------------|--------|
| Pre-Nehalem | Various | 1.x-5.x | Complete removal |
| Ibex Peak | Nehalem/Westmere | 6.x | Module removal |
| Cougar Point | Sandy Bridge | 7.x | Module removal |
| Panther Point | Ivy Bridge | 8.x | Module removal |
| Lynx/Wildcat Point | Haswell/Broadwell | 9.x | Module removal |
| Sunrise Point | Skylake/Kabylake | 11.x | Module removal |
| Union Point | Kabylake | 11.x | Module removal |
| Braswell/Cherry Trail | Various | TXE 2.x | Module removal |

Sources: [man/me_cleaner.1:100-133](), [man/me_cleaner.md:114-130]()

## Next Steps

For detailed information about all available command-line options, see [Command-Line Options](#3.1).

For practical examples of common operations and specific use cases, see [Usage Examples](#3.2).

For technical details about the ME/TXE firmware structure and how me_cleaner modifies it, see [Technical Documentation](#4).

Sources: [README.md:80-88]()

---

