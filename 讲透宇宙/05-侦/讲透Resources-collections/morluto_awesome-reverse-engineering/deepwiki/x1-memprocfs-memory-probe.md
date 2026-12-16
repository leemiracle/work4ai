<!-- source: DeepWiki mcp.deepwiki.com · repo morluto/awesome-reverse-engineering · extra page MemProcFS Memory Probe · fetched 2026-11-16 -->

# MemProcFS Memory Probe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/resource-intake/memprocfs_probe.py](examples/resource-intake/memprocfs_probe.py)
- [examples/resource-intake/verify.py](examples/resource-intake/verify.py)
- [tests/test_resource_prerequisites.py](tests/test_resource_prerequisites.py)

</details>



This page details the implementation of the MemProcFS memory verification probe within the resource intake suite. It covers synthetic raw memory image generation, x86_64 page-table construction (PML4, PDPT, PD, PT), Directory Table Base (DTB) handling, virtual-to-physical address translation (`virt2phys`), and the native LeechCore and `libusb` runtime dependencies required for operation.

Sources: `examples/resource-intake/memprocfs_probe.py`, `examples/resource-intake/verify.py`, `tests/test_resource_prerequisites.py`

---

## Synthetic Raw Image and Page-Table Construction

The MemProcFS probe validates memory analysis capabilities by constructing a synthetic raw physical memory image coupled with a minimal, valid x86_64 paging hierarchy. Rather than depending on a full OS hibernation file or physical memory dump, the verification harness builds custom physical layouts in memory or temporary files.

The paging structures and target virtual addresses are defined via constants in the verification harness:

- `PML4`, `PDPT`, `PD`, `PT`: Physical offsets for page map level 4, page directory pointer, page directory, and page table structures [examples/resource-intake/verify.py:45-45]().
- `PAGE`: Physical base offset for mapped page data [examples/resource-intake/verify.py:45-45]().
- `FIXTURE_VA`: The target virtual address resolved during probing [examples/resource-intake/verify.py:46-46]().

```
Title: "Synthetic Page-Table Hierarchy Mapping"

graph TD
    subgraph "Natural Language Space"
        DTB["Directory Table Base"]
        PML4_DESC["Page Map Level 4"]
        PDPT_DESC["Page Directory Pointer Table"]
        PD_DESC["Page Directory"]
        PT_DESC["Page Table"]
        PHYS_PAGE["Physical Target Page"]
    end

    subgraph "Code Entity Space"
        DTB_CONST["dtb (sys.argv[2])"] --> PML4_NODE["PML4 (0x10000)"]
        PML4_NODE --> PDPT_NODE["PDPT (0x11000)"]
        PDPT_NODE --> PD_NODE["PD (0x12000)"]
        PD_NODE --> PT_NODE["PT (0x13000)"]
        PT_NODE --> PAGE_NODE["PAGE (0x345000)"]
    end

    DTB --> DTB_CONST
    PML4_DESC --> PML4_NODE
    PDPT_DESC --> PDPT_NODE
    PD_DESC --> PD_NODE
    PT_DESC --> PT_NODE
    PHYS_PAGE --> PAGE_NODE
```

Sources: `examples/resource-intake/verify.py`, `examples/resource-intake/memprocfs_probe.py`

---

## DTB Handling and Virtual-to-Physical Translation (`virt2phys`)

Once the synthetic raw memory image and its associated page tables are written, `memprocfs_probe.py` initializes the MemProcFS Virtual Machine Manager (`memprocfs.Vmm`) instance [examples/resource-intake/memprocfs_probe.py:8-8]().

### Key Initialization Parameters
- `-device image`: Points to the raw physical memory image file.
- `-dtb hex(dtb)`: Specifies the physical address of the Directory Table Base, instructing the VMM where to root address translation.
- `-disable-python` and `-disable-symbolserver`: Bypasses external network calls and secondary interpreter bindings during verification.

### Code Entity Integration (`memprocfs_probe.py`)
The script extracts process lists, reads physical memory directly, accesses virtual addresses via process contexts, and executes hardware-emulated virtual-to-physical translation:

```python
image, dtb, va = sys.argv[1], int(sys.argv[2], 0), int(sys.argv[3], 0)
vmm = memprocfs.Vmm(["-device", image, "-dtb", hex(dtb), "-disable-python", "-disable-symbolserver"])
process = vmm.process_list()[0]
```
[examples/resource-intake/memprocfs_probe.py:7-9]()

The probe evaluates several memory introspection primitives:
- `vmm.memory.read(0x1000, 16)`: Reads raw physical memory bytes [examples/resource-intake/memprocfs_probe.py:11-11]().
- `process.memory.read(va, 16)`: Reads virtual memory through the process page tables [examples/resource-intake/memprocfs_probe.py:13-13]().
- `process.memory.virt2phys(va)`: Translates the virtual address `va` to its physical counterpart using the constructed paging structures [examples/resource-intake/memprocfs_probe.py:14-14]().
- `vmm.vfs.read("/memory.pmem", 16, 0x1000)`: Accesses physical memory via the Virtual File System interface [examples/resource-intake/memprocfs_probe.py:15-15]().

Sources: `examples/resource-intake/memprocfs_probe.py`

---

## LeechCore and `libusb` Native Requirements

MemProcFS relies heavily on LeechCore and underlying native libraries for hardware and file-backed memory acquisition. The test suite enforces platform restrictions, ensuring MemProcFS probes execute strictly on supported architectures (primarily Linux x86-64).

```
Title: "Native Dependency Resolution Pipeline"

graph TD
    subgraph "Natural Language Space"
        PackageCheck["Python Package Pin Check"]
        DynamicLib["Shared Library Search (ctypes.util)"]
        EnvPathConfig["LD_LIBRARY_PATH Configuration"]
        VMMInit["memprocfs.Vmm Initialization"]
    end

    subgraph "Code Entity Space"
        REQ_PINS["MEMPROCFS_PACKAGES"] --> VERIFY_MEM["verify_memprocfs()"]
        VERIFY_MEM --> FIND_LIB["ctypes.util.find_library('usb-1.0')"]
        FIND_LIB --> ENV_CONF["memprocfs_env()"]
        ENV_CONF --> EXEC_PROBE["memprocfs_probe.py"]
    end

    PackageCheck --> REQ_PINS
    DynamicLib --> FIND_LIB
    EnvPathConfig --> ENV_CONF
    VMMInit --> EXEC_PROBE
```

### Dependency Validation Rules
- **Python Packages**: Pinned via `MEMPROCFS_PACKAGES` (`memprocfs == 5.19.0`, `leechcorepyc == 2.23.3`) [examples/resource-intake/verify.py:44-44]().
- **Native Library (`libusb`)**: Checked dynamically using `ctypes.util.find_library("usb-1.0")`. If missing, the verifier aborts with an actionable error message [tests/test_resource_prerequisites.py:112-114]().
- **Environment Isolation**: `memprocfs_env()` manages library paths, appending wheel directories to `LD_LIBRARY_PATH` without overwriting existing entries [tests/test_resource_prerequisites.py:94-100]().

Sources: `examples/resource-intake/verify.py`, `tests/test_resource_prerequisites.py`

---

