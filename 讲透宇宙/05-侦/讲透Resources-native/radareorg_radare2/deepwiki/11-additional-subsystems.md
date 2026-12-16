<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2 · page 11 Additional Subsystems · fetched 2026-11-16 -->

# Additional Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libr/arch/p/ppc_nz/plugin.c](libr/arch/p/ppc_nz/plugin.c)
- [libr/core/cmd_cmp.inc.c](libr/core/cmd_cmp.inc.c)
- [libr/core/cmd_egg.inc.c](libr/core/cmd_egg.inc.c)
- [libr/core/cmd_log.inc.c](libr/core/cmd_log.inc.c)
- [libr/core/cmd_magic.inc.c](libr/core/cmd_magic.inc.c)
- [libr/core/cmd_mount.inc.c](libr/core/cmd_mount.inc.c)
- [libr/egg/Makefile](libr/egg/Makefile)
- [libr/egg/egg.c](libr/egg/egg.c)
- [libr/egg/egg_lang.c](libr/egg/egg_lang.c)
- [libr/egg/emit_a64.c](libr/egg/emit_a64.c)
- [libr/egg/emit_arm.c](libr/egg/emit_arm.c)
- [libr/egg/emit_arm64.c](libr/egg/emit_arm64.c)
- [libr/egg/emit_esil.c](libr/egg/emit_esil.c)
- [libr/egg/emit_ppc.c](libr/egg/emit_ppc.c)
- [libr/egg/emit_ppc64.c](libr/egg/emit_ppc64.c)
- [libr/egg/emit_trace.c](libr/egg/emit_trace.c)
- [libr/egg/emit_x86.c](libr/egg/emit_x86.c)
- [libr/egg/meson.build](libr/egg/meson.build)
- [libr/fs/fs.c](libr/fs/fs.c)
- [libr/fs/fs_file.c](libr/fs/fs_file.c)
- [libr/fs/fs_shell.c](libr/fs/fs_shell.c)
- [libr/fs/meson.build](libr/fs/meson.build)
- [libr/fs/p/Makefile](libr/fs/p/Makefile)
- [libr/fs/p/fossil.mk](libr/fs/p/fossil.mk)
- [libr/fs/p/fs_fossil.c](libr/fs/p/fs_fossil.c)
- [libr/fs/p/fs_tmp.c](libr/fs/p/fs_tmp.c)
- [libr/fs/p/tmp.mk](libr/fs/p/tmp.mk)
- [libr/include/r_egg.h](libr/include/r_egg.h)
- [libr/include/r_fs.h](libr/include/r_fs.h)
- [libr/include/r_magic.h](libr/include/r_magic.h)
- [libr/magic/apprentice.c](libr/magic/apprentice.c)
- [libr/magic/ascmagic.c](libr/magic/ascmagic.c)
- [libr/magic/d/default/microsoft](libr/magic/d/default/microsoft)
- [libr/magic/file.h](libr/magic/file.h)
- [libr/magic/funcs.c](libr/magic/funcs.c)
- [libr/magic/is_tar.c](libr/magic/is_tar.c)
- [libr/magic/magic.c](libr/magic/magic.c)
- [libr/magic/mdump.c](libr/magic/mdump.c)
- [libr/magic/softmagic.c](libr/magic/softmagic.c)
- [libr/main/ragg2.c](libr/main/ragg2.c)
- [man/3/r_magic.3](man/3/r_magic.3)
- [test/db/tools/ragg2](test/db/tools/ragg2)
- [test/unit/legacy_unit/ragg2/fastcall-basic.r](test/unit/legacy_unit/ragg2/fastcall-basic.r)
- [test/unit/legacy_unit/ragg2/fastcall-decls.r](test/unit/legacy_unit/ragg2/fastcall-decls.r)
- [test/unit/legacy_unit/ragg2/fastcall-deref.r](test/unit/legacy_unit/ragg2/fastcall-deref.r)
- [test/unit/test_magic.c](test/unit/test_magic.c)

</details>



This section documents the supplementary subsystems of radare2 that provide high-level abstractions for filesystems, operating system interfaces, project persistence, and networking. These components extend the core analysis capabilities by allowing radare2 to interact with complex data containers, manage long-term research state, and communicate over networks.

## Filesystem and Syscall Abstraction

The **RFS** (Radare Filesystem) subsystem provides a virtual filesystem layer that allows radare2 to mount and navigate various disk images and partition formats as if they were local directories. It supports a wide range of filesystems including ext2/3/4, FAT, NTFS, HFS+, and specialized formats like APFS or SquashFS [libr/fs/fs.c:25-51](). The system uses a `libstore` to manage `RFSPlugin` instances [libr/fs/fs.c:70]().

Complementing this is the **RSyscall** database, which provides a mapping of syscall numbers to names and signatures across different operating systems and architectures. The **RMagic** system (based on libmagic) is also integrated here to facilitate file type detection by checking magic numbers and patterns within buffers [libr/magic/funcs.c:115-157]().

| Feature | Description | Command |
| --- | --- | --- |
| **Mounting** | Mount a filesystem at a specific offset | `m /mnt [type] [offset]` |
| **Listing** | List files in a mounted directory | `md /mnt` |
| **Extraction** | Copy a file from the virtual FS to local disk | `mg /mnt/file [local]` |
| **Partitions** | List partitions in a disk image | `mp` |

For details, see [Filesystem and Syscall Abstraction](#11.1).

**Subsystem Mapping: RFS and RMagic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Mount Point"
        "Filesystem Plugin"
        "File Type Detection"
    end

    subgraph "Code Entity Space"
        RFS["RFS (struct)"]
        RFSRoot["RFSRoot (struct)"]
        RFSPlugin["RFSPlugin (struct)"]
        RMagic["RMagic (struct)"]
        r_fs_mount["r_fs_mount()"]
        magic_buffer["__magic_file_buffer()"]
        
        RFS -- "contains" --> RFSRoot
        RFSRoot -- "uses" --> RFSPlugin
        r_fs_mount -- "creates" --> RFSRoot
        magic_buffer -- "uses" --> RMagic
    end

    "Mount Point" <--> RFSRoot
    "Filesystem Plugin" <--> RFSPlugin
    "File Type Detection" <--> RMagic
```
Sources: [libr/include/r_fs.h:21-97](), [libr/fs/fs.c:131-231](), [libr/core/cmd_mount.inc.c:7-40](), [libr/magic/funcs.c:115-157]()

---

## Project Management and Diffing Tools

Radare2 features a project management system for serializing analysis states. Projects allow users to save their work, including flags, comments, and function definitions. The framework also includes a suite of diffing and comparison tools accessible via the `c` command family [libr/core/cmd_cmp.inc.c:44-77]().

Key features include:
* **Compare Watchers**: Monitor memory changes at specific addresses using `cw` [libr/core/cmd_cmp.inc.c:16-26]().
* **Unified Diffing**: Compare memory or disassembly between two addresses using `cu` or `cud` [libr/core/cmd_cmp.inc.c:79-90]().
* **Binary Object Comparison**: Compare symbols, imports, and exports between different binary objects using `ci` [libr/core/cmd_cmp.inc.c:28-35]().

For details, see [Project Management and Diffing Tools](#11.2).

**Comparison Subsystem Lifecycle**
| Command | Action | Implementation |
| --- | --- | --- |
| `cw [addr] [sz]` | Add a compare watcher | `r_core_cmpwatch_add()` |
| `cwu [addr]` | Update watcher data | `r_core_cmpwatch_update()` |
| `cg [file]` | Graph diff current vs file | `help_msg_cg` |
| `cc [at]` | Compare hex columns | `help_msg_c` |

Sources: [libr/core/cmd_cmp.inc.c:123-156](), [libr/core/cmd_cmp.inc.c:44-77](), [libr/core/cmd_cmp.inc.c:92-99]()

---

## Shellcode Compiler and Networking

This section covers the connectivity and payload generation capabilities of the framework. 
* **r_egg (ragg2)**: A shellcode compiler that transforms C-like syntax into small, position-independent executables or payloads [libr/egg/egg.c:33-76](). It supports multiple architectures including x86, ARM, and PowerPC [libr/egg/egg.c:144-200]().
* **r_socket**: The networking abstraction layer providing support for TCP, UDP, and HTTP/HTTPS.
* **Remote Access**: Tools like `r2pipe` for IPC and the `T=` commands for syncing logs with remote r2 instances [libr/core/cmd_log.inc.c:48-65]().

**Shellcode and Compiler Entities**
```mermaid
graph LR
    subgraph "Compiler (ragg2)"
        REgg["REgg (struct)"]
        REggEmit["REggEmit (struct)"]
        r_egg_setup["r_egg_setup()"]
        r_egg_compile["r_egg_compile()"]
    end

    subgraph "Architecture Backends"
        emit_x86["emit_x86"]
        emit_arm["emit_arm"]
        emit_ppc["emit_ppc"]
    end

    REgg -- "uses" --> REggEmit
    r_egg_setup -- "assigns" --> REggEmit
    emit_x86 -- "implements" --> REggEmit
    emit_arm -- "implements" --> REggEmit
```

For details, see [Shellcode Compiler and Networking](#11.3).

Sources: [libr/egg/egg.c:132-205](), [libr/main/ragg2.c:203-246](), [libr/egg/egg_lang.c:107-165]()

---

