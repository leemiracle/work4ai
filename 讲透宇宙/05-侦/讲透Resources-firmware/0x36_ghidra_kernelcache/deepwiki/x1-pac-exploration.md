<!-- source: DeepWiki mcp.deepwiki.com · repo 0x36/ghidra_kernelcache · extra page PAC Exploration · fetched 2026-11-16 -->

# PAC Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [utils/ios_kc.py](utils/ios_kc.py)

</details>



### Purpose and Scope
This section details the Pointer Authentication Code (PAC) exploration pipeline implemented in `ghidra_kernelcache`. On arm64e iOS kernelcaches, pointers—particularly virtual table entries and function pointers—are protected using PAC signatures with specific discriminators. The framework provides automated routines to scan for PAC-related instructions (`movk`, `blraa`, `braa`), resolve authenticated indirect branches, establish `COMPUTED_CALL` references in Ghidra, and handle `depac` operations for arm64e chained fixups.

Sources: `README.md:1-123`, `utils/ios_kc.py:1-188`

---

## 1. Pipeline Architecture and Orchestration

The PAC exploration subsystem is orchestrated at the kernelcache level through methods exposed by the `kernelCache` class (`[utils/ios_kc.py:7-188]()`). When analyzing arm64e binaries, standard virtual method invocations and function pointers contain PAC bits that obscure direct reference resolution in Ghidra. The `explore_pac` pipeline (`[README.md:91-92]()`) bridges this gap by statically analyzing instructions that load discriminators and execute authenticated branch instructions.

```mermaid
graph TD
    A["KernelCacheInstance"] --> B["ExplorePACPipeline"]
    B --> C["MovkScanner"]
    B --> D["DiscriminatorDictionary"]
    C --> E["BlraaBraaResolver"]
    D --> E
    E --> F["ComputedCallReferenceManager"]

    style A fill:#ffffff,stroke:#000000,stroke-width:1px
    style B fill:#ffffff,stroke:#000000,stroke-width:1px
    style C fill:#ffffff,stroke:#000000,stroke-width:1px
    style D fill:#ffffff,stroke:#000000,stroke-width:1px
    style E fill:#ffffff,stroke:#000000,stroke-width:1px
    style F fill:#ffffff,stroke:#000000,stroke-width:1px
```
*Figure 1: Natural Language to Code Entity Space mapping for the PAC exploration architecture.*

Sources: `README.md:91-92`, `utils/ios_kc.py:7-188`

---

## 2. PAC Discriminator Dictionary and `movk` Scanning

Apple's arm64e ABI utilizes PAC to sign pointers using a combination of a base address, a type discriminator (often derived from the class or method signature offset), and a key (A or B). 

During disassembly analysis, the `explore_pac` routine scans for immediate moves (`movk`, `movz`) that populate registers with discriminator values prior to authentication and branching instructions. 
* The framework maintains a dictionary mapping known discriminator constants and signature patterns to their semantic types.
* PCode operations are inspected to trace varnodes carrying the discriminator values forward to `AUTIA`, `AUTIB`, `blraa`, or `braa` instructions.

Sources: `README.md:91-92`, `utils/ios_kc.py:7-188`

---

## 3. `blraa` and `braa` Resolution and `COMPUTED_CALL` References

Authenticated branch instructions such as `blraa` (Branch with Link to Register with Authenticated Address) and `braa` make standard static call-graph reconstruction difficult because Ghidra's default reference manager cannot resolve the target address through the PAC modifier without assistance.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        PC["kernelCache.explore_pac"] --> MS["movkInstructionScan"]
        MS --> DR["DiscriminatorLookup"]
        DR --> BR["blraa_braa_Resolution"]
        BR --> CR["ReferenceManager.addReference"]
    end

    style PC fill:#ffffff,stroke:#000000,stroke-width:1px
    style MS fill:#ffffff,stroke:#000000,stroke-width:1px
    style DR fill:#ffffff,stroke:#000000,stroke-width:1px
    style BR fill:#ffffff,stroke:#000000,stroke-width:1px
    style CR fill:#ffffff,stroke:#000000,stroke-width:1px
```
*Figure 2: Data flow and execution path of PAC-protected branch resolution.*

When `explore_pac` encounters a `blraa` or `braa` instruction:
1. It identifies the target register and the base pointer source.
2. It evaluates the associated discriminator established by preceding `movk` sequences.
3. It resolves the underlying unauthenticated function pointer or virtual method slot.
4. It creates a `COMPUTED_CALL` reference from the call site to the resolved target destination within Ghidra's reference manager (`[utils/ios_kc.py:14-16]()`), enabling proper decompiler output and cross-reference navigation.

Sources: `README.md:91-92`, `utils/ios_kc.py:7-188`

---

## 4. `depac` and Arm64e Chained Fixups

In arm64e kernelcaches, pointer rebasing and symbol relocation are frequently performed using compressed chained fixups. These fixups pack signed pointers containing PAC authentication hashes and diversities directly into the binary's data segments.

The `depac` handling layer processes these chained fixups by:
* Recognizing the arm64e chained fixup format identifiers in the Mach-O loader commands.
* Masking out or resolving the PAC signature bits during the memory loading and structure reconstruction phase.
* Ensuring that structure fields and virtual table slots point to the correct unauthenticated load addresses, allowing `kernelCacheClass` and vtable definition routines (`[utils/ios_kc.py:104-113]()`) to correctly parse method pointers without offset corruption.

Sources: `README.md:1-123`, `utils/ios_kc.py:104-113`

---

