<!-- source: DeepWiki mcp.deepwiki.com · repo 0x36/ghidra_kernelcache · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [signatures/kernel.h](signatures/kernel.h)
- [utils/helpers.py](utils/helpers.py)
- [utils/ios_kc.py](utils/ios_kc.py)
- [utils/references.py](utils/references.py)

</details>



This section provides technical definitions of domain-specific terms, architectural concepts, and internal representations used across the `ghidra_kernelcache` framework. Each term includes code pointers, underlying data flows, and structural roles within the Ghidra Python plugin architecture.

---

### Kernel & Binary Architecture Terms

*   **kernelcache**: The monolithic, pre-linked Mach-O binary containing the iOS or macOS kernel (`xnu`) and all bundled in-kernel extensions (`KEXT`s). In `ghidra_kernelcache`, the `kernelCache` class orchestrates global symbolication, vtable reconstruction, and hierarchy layout across this binary [utils/ios_kc.py:7-27]().
*   **KEXT (Kernel Extension)**: A dynamically loaded kernel module or statically linked component within a kernelcache that implements specific device drivers, filesystems, or subsystems (e.g., IOKit drivers). Single KEXT binaries and monolithic kernelcaches share the same C++ class structure handling logic [README.md:4-5]().
*   **bundle**: An identifying string (e.g., `com.apple.iokit.IOSurface`) representing a logical grouping of KEXT classes and binaries. The framework uses bundle identifiers to selectively symbolicate subsets of the kernelcache [README.md:76-80]().
*   **KDK/dsym**: Kernel Development Kit and debug symbol files provided by Apple. The `dwarf4_fix.py` helper script parses these debugging artifacts to import rich DWARF type definitions and original symbol names into Ghidra programs.
*   **project archive**: A shared Ghidra DataTypeManager database storage mechanism allowing structures, classes, and function definitions to be exported from an old analysis project and imported into a new one (`load_structs.py`) [README.md:21]().

Sources: [README.md:4-80](), [utils/ios_kc.py:7-27]()

---

### Object-Oriented IOKit & C++ Constructs

*   **vtable (Virtual Method Table)**: An array of virtual function pointers associated with a C++ class. In the framework, vtables are parsed from `iometa` outputs, defined as distinct structures (`<ClassName>_vtable`), and bound to class definitions to resolve polymorphic calls [utils/ios_kc.py:107-113]().
*   **OSMetaClass**: The runtime type identification (RTTI) and instantiation metadata structure for IOKit objects inheriting from `OSObject`. It tracks class hierarchy chains, instance counts, and parent-child relationships.
*   **thiscall**: The custom calling convention utilized in IOKit C++ methods where the `this` pointer is passed in a specific register (e.g., `x0` on ARM64) prior to function arguments.
*   **iometa**: A standalone standalone analysis tool (by Siguza) that extracts C++ class layouts, vtable addresses, bundle affiliations, and inheritance trees from kernel binaries, serving as the primary ingestion format for `ghidra_kernelcache` [README.md:41-42]().

Sources: [README.md:41-42](), [utils/ios_kc.py:107-113]()

---

### IOKit Communication & Dispatch

*   **IOExternalMethod**: Structures and arrays (`getTargetAndMethodForIndex`) that map userland client selectors to specific kernel-side method handlers within an `IOUserClient` subclass.
*   **IOExternalMethodDispatch**: A dispatch table structure containing function pointers, argument counts, and input/output scalar validation rules for secure method invocation [signatures/kernel.h:31]().
*   **kIOUC* flags**: User client access control flags (e.g., `kIOUCFiscalPrivileged`, `kIOUCNoScalarRestriction`) that govern permission checks and parameter buffer validation during external method dispatching.
*   **selector**: An integer index passed from user space via `IOConnectCallMethod` to select a specific virtual method or dispatch entry on an `IOUserClient` [signatures/kernel.h:31]().

Sources: [signatures/kernel.h:31](), [utils/helpers.py:165-185]()

---

### Decompiler, PAC & Low-Level Representation

*   **PAC (Pointer Authentication Code)**: Cryptographic signatures embedded in the unused upper bits of pointers on arm64e architectures to prevent pointer tampering. The framework's `explore_pac` pipeline resolves PAC discriminators and resolves `blraa`/`braa` instructions [README.md:91-92]().
*   **pcode**: Ghidra's intermediate language (IR) used by the decompiler to represent assembly instructions in a simplified, machine-independent form. Pcode operations (`PcodeOp`) are analyzed during reference fixing (`utils/references.py`) [utils/references.py:43-131]().
*   **varnode**: The fundamental data unit in Ghidra's pcode representing registers, memory locations, or temporary compiler variables.
*   **HighVariable**: A decompiler abstraction representing a high-level C variable (such as a local variable or function parameter) linked to underlying varnodes and data types.
*   **_ptmf2ptf**: A kernel helper function used to convert pointer-to-member-functions (ptmf) into standard pointer-to-function (ptf) targets. The framework intercepts calls to `_ptmf2ptf` to establish precise cross-references to virtual methods [signatures/kernel.h:36](), [utils/references.py:133-196]().
*   **tagged pointer**: A pointer whose upper or lower bits are "tagged" with metadata or type flags. Handled by `handle_tagged_pointer` to establish `COMPUTED_CALL` references to dynamic functions [utils/helpers.py:35-46]().
*   **DataTypeManager**: Ghidra's core API service (`DataTypeManagerService`) responsible for managing primitive types, structures, typedefs, and namespaces across open programs and shared project archives [utils/helpers.py:48-57]().

Sources: [README.md:91-92](), [signatures/kernel.h:36](), [utils/helpers.py:35-57](), [utils/references.py:43-196]()

---

### System-to-Code Architecture Mapping

```mermaid
graph TD
    NL_KCache["Monolithic Kernelcache"] --> Code_KC["kernelCache class (utils/ios_kc.py)"]
    NL_KExt["Kernel Extension (KEXT)"] --> Code_KExt["Kext class (utils/kext.py)"]
    NL_IOMeta["iometa Metadata Output"] --> Code_IOMeta["ParseIOMeta (utils/iometa.py)"]
    NL_VTable["Virtual Method Table"] --> Code_VTable["_vtable StructureDefinition"]

    subgraph NaturalLanguageSpace
        NL_KCache
        NL_KExt
        NL_IOMeta
        NL_VTable
    end

    subgraph CodeEntitySpace
        Code_KC
        Code_KExt
        Code_IOMeta
        Code_VTable
    end
```
Sources: [README.md:41-42](), [utils/ios_kc.py:7-113]()

```mermaid
graph TD
    NL_PCode["Decompiler Intermediate Representation"] --> Code_PcodeOp["PcodeOp & HighFunction API (utils/references.py)"]
    NL_PAC["Pointer Authentication (PAC)"] --> Code_ExplorePAC["explore_pac pipeline (kc.py)"]
    NL_PTMF["Member Function Conversion"] --> Code_PTMF2PTF["_ptmf2ptf Resolver (utils/references.py)"]
    NL_Tag["Tagged Pointer"] --> Code_Tag["handle_tagged_pointer (utils/helpers.py)"]

    subgraph NaturalLanguageSpace2["Natural Language Space"]
        NL_PCode
        NL_PAC
        NL_PTMF
        NL_Tag
    end

    subgraph CodeEntitySpace2["Code Entity Space"]
        Code_PcodeOp
        Code_ExplorePAC
        Code_PTMF2PTF
        Code_Tag
    end
```
Sources: [README.md:91-92](), [utils/helpers.py:35-46](), [utils/references.py:43-196]()