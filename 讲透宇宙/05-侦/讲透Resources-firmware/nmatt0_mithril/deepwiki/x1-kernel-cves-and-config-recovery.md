<!-- source: DeepWiki mcp.deepwiki.com · repo nmatt0/mithril · extra page Kernel CVEs and Config Recovery · fetched 2026-11-16 -->

# Kernel CVEs and Context Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/kernel-config-recovery.md](docs/kernel-config-recovery.md)
- [src/kallsyms.cpp](src/kallsyms.cpp)
- [src/kallsyms.hpp](src/kallsyms.hpp)
- [src/kconfig.cpp](src/kconfig.cpp)
- [src/kconfig_infer.cpp](src/kconfig_infer.cpp)
- [src/kconfig_infer.hpp](src/kconfig_infer.hpp)
- [src/kernelcve.cpp](src/kernelcve.cpp)
- [src/kernelcve.hpp](src/kernelcve.hpp)
- [src/kernelfeed.cpp](src/kernelfeed.cpp)
- [tests/test_kconfig_recovery.py](tests/test_kconfig_recovery.py)

</details>



## Purpose and Scope

This page covers the technical implementation of Mithril’s kernel security analysis sub-system. Standard vulnerability scanners suffer from high noise rates when matching Linux kernel versions because thousands of CVEs exist per release, and most vendor kernels modify backports or compile out vulnerable subsystems. Mithril solves this via **subsystem-gated triage**: it combines a hand-curated high-signal kernel CVE checklist with robust configuration recovery. When embedded configuration (`CONFIG_IKCONFIG`) is absent—as is typical in vendor IoT firmware—Mithril infers configuration state through descending layers of evidence: on-disk configuration files, `/lib/modules` inventories, self-anchored decoding of compressed `kallsyms` symbol tables, and binary string heuristics. 

Sources: `src/kernelcve.hpp` [src/kernelcve.hpp:1-83](), `src/kconfig_infer.hpp` [src/kconfig_infer.hpp:1-75](), `src/kallsyms.hpp` [src/kallsyms.hpp:1-40](), `tests/test_kconfig_recovery.py` [tests/test_kconfig_recovery.py:1-137]().

---

## 1. Curated Kernel CVE Checklist and Gating Model

The kernel CVE scanning logic avoids noisy version-only matches by evaluating vulnerabilities against required and mitigating `CONFIG` options [src/kernelcve.hpp:1-16](). Each entry in the curated table is represented by the internal `KCve` struct, specifying mainline introduction/fix versions, impact types (such as `LPE` or `RCE`), required CONFIG options, and mitigating CONFIG options [src/kernelcve.cpp:13-22]().

The evaluation produces a `KernelCveResult` containing a tri-state outcome (`KcveState::Applicable`, `KcveState::RuledOut`, or `KcveState::Unknown`) [src/kernelcve.hpp:27-44](). Unlike standard binary gating, config knowledge is non-binary: a subsystem can be proven present (`Applicable`), proven absent (`RuledOut`), or left undetermined when evidence is incomplete (`Unknown`) [src/kernelcve.hpp:27-30]().

Diagram: Subsystem Gating Concept to Code Entities
```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Subsystem Enabled?"] --> B["Required CONFIG Options"]
        A --> C["Mitigating CONFIG Options"]
        D["Kernel Version Range"] --> E["Exploit Feasibility"]
    end

    subgraph CodeSpace["Code Entity Space"]
        F["ft::KCve"] --> G["ft::kernel_cve_scan"]
        H["ft::KernelConfigView"] --> G
        G --> I["ft::KernelCveResult"]
        I --> J["ft::KcveState::Applicable"]
        I --> K["ft::KcveState::RuledOut"]
        I --> L["ft::KcveState::Unknown"]
    end

    B -.-> F
    C -.-> F
    D -.-> F
    H -.-> G
```
Sources: `src/kernelcve.hpp` [src/kernelcve.hpp:1-83](), `src/kernelcve.cpp` [src/kernelcve.cpp:1-94]().

---

## 2. Kernel Config Recovery and Tri-State Evidence Model

When `CONFIG_IKCONFIG` is missing from the kernel binary, Mithril accumulates configuration knowledge into a `KernelConfigView` struct [src/kernelcve.hpp:51-64](). Sources are applied in descending order of trust [docs/kernel-config-recovery.md:12-21]():

1. **On-Disk `.config`**: Recovered via `IKCONFIG` extraction or from rootfs paths like `/boot/config-*` or `/proc/config.gz`. This is authoritative (`authoritative = true`), meaning any option not explicitly enabled is considered disabled [docs/kernel-config-recovery.md:16]().
2. **Module Inventories**: `/lib/modules/<ver>/modules.builtin` and loadable `.ko` files under `/lib/modules` prove specific subsystems are built-in (`=y`) or available as modules (`=m`) [docs/kernel-config-recovery.md:17-18]().
3. **Decoded `kallsyms` Table**: Built-in symbol presence proves compilation; on complete tables, missing built-in-only symbols rule out subsystems [docs/kernel-config-recovery.md:19]().
4. **Kernel Image Strings**: Low-trust heuristic strings indicating probable presence [docs/kernel-config-recovery.md:20]().

Diagram: Config Recovery Data Flow
```mermaid
graph TD
    subgraph Filesystem["Target Filesystem"]
        A["/boot/config-*"] --> B["ft::infer_from_kconfig_text"]
        C["modules.builtin"] --> D["ft::infer_from_modules_builtin"]
        E["/lib/modules/**/*.ko"] --> F["ft::infer_from_ko_path"]
        G["Kernel Binary"] --> H["ft::decode_kallsyms"]
    end

    subgraph Inference["Inference Engine"]
        B --> I["ft::KernelConfigView"]
        D --> I
        F --> I
        H --> J["ft::Kallsyms"]
        J --> K["ft::infer_from_kallsyms"]
        K --> I
    end

    subgraph Evaluation["Gating Engine"]
        I --> L["ft::config_option_state"]
        L --> M["ft::kernel_cve_scan"]
    end
```
Sources: `src/kconfig_infer.hpp` [src/kconfig_infer.hpp:1-75](), `src/kconfig_infer.cpp` [src/kconfig_infer.cpp:1-132](), `docs/kernel-config-recovery.md` [docs/kernel-config-recovery.md:1-57]().

Hardening features (such as stack protectors, fortify source, KASLR, and unprivileged BPF defaults) are evaluated across varying kernel version aliases via `kernel_hardening()`, reporting tri-state postures (`HardState::On`, `HardState::Off`, `HardState::Absent`) [src/kconfig_infer.hpp:63-74]().

Sources: `src/kconfig_infer.hpp` [src/kconfig_infer.hpp:1-75](), `src/kconfig.cpp` [src/kconfig.cpp:40-61]().

---

## 3. Symbol Table Decoders: `kallsyms` and Token Compression

Production kernels compiled with `CONFIG_KALLSYMS=y` embed a compressed symbol table [src/kallsyms.hpp:1-10](). Because symbols are token-compressed using a 256-entry token table and length-prefixed indices, plain string sweeps fail to recover complete data [docs/kernel-config-recovery.md:58-62](). 

The self-anchoring decoder implemented in `src/kallsyms.cpp` operates on raw kernel binaries across architectures without ELF headers:
1. **Token Table Location**: Scans for `kallsyms_token_index`, validating 256 little-endian `uint16` values that start at `0` and increase strictly by small step bounds [src/kallsyms.cpp:44-59]().
2. **Name Resolution via Address Arrays**: Leverages the monotonic run of `kallsyms_addresses` or `kallsyms_offsets`, where the word immediately following equals `num_syms` [src/kallsyms.cpp:160-166]().
3. **Marker Fallback**: Uses `kallsyms_markers` for base-relative kernels where offsets are not strictly monotonic [docs/kernel-config-recovery.md:73-75]().

Every read is bounds-checked; malformed structures return `std::nullopt` to guarantee the decoder never fabricates false symbols [src/kallsyms.hpp:11-15](), [docs/kernel-config-recovery.md:76-80]().

Sources: `src/kallsyms.hpp` [src/kallsyms.hpp:1-40](), `src/kallsyms.cpp` [src/kallsyms.cpp:1-166](), `docs/kernel-config-recovery.md` [docs/kernel-config-recovery.md:58-81]().

---

## 4. Kernel.org CNA Feed Integration

In addition to the curated high-signal checklist, Mithril supports parsing vulnerability feeds from the kernel.org Common Numbering Authority (CNA) JSON records via `kernel_feed_entry_from_cna()` [src/kernelfeed.cpp:64-131](). 

The parser processes two `affected` blocks from the CNA schema:
- Default-unaffected blocks detailing explicit `[version, lessThan)` intervals per stable branch [src/kernelfeed.cpp:52-60]().
- Default-affected blocks identifying mainline introduction points (`version: "0"`, `lessThan: M`) and branch fix points (`version: F`, `lessThanOrEqual: "S.*"`), reconstructing missing interval bounds for affected stable branches [src/kernelfeed.cpp:52-111]().

These parsed entries are serialized into an on-disk index format (`write_kernel_feed_index()`) schema `mithril-kernel-cve-1` for offline CVE correlation [src/kernelfeed.cpp:134-156]().

Sources: `src/kernelfeed.cpp` [src/kernelfeed.cpp:1-156]().

---

## 5. End-to-End Execution Flow and Integration Testing

Integration tests in `tests/test_kconfig_recovery.py` validate the walker wiring, configuration precedence, and JSON report generation [tests/test_kconfig_recovery.py:1-16]() without requiring external network mirrors [tests/test_kconfig_recovery.py:62-69](). 

The test suite asserts two primary operational modes:
1. **On-Disk Configuration Recovery**: Verifies that an authoritative `/etc/kernel.config` file successfully gates CVE applicability (e.g., confirming `CVE-2021-22600` is applicable due to `CONFIG_PACKET=y`, while ruling out `CVE-2024-1086` via `CONFIG_NF_TABLES` being unset) [tests/test_kconfig_recovery.py:71-114]().
2. **Module Subsystem Inference**: Asserts that a loadable `.ko` path under `/lib/modules` rules its respective subsystem in, while leaving unrelated modular subsystems in an honest tri-state `undetermined` state rather than falsely ruling them out [tests/test_kconfig_recovery.py:116-137]().

Sources: `tests/test_kconfig_recovery.py` [tests/test_kconfig_recovery.py:1-137]().

---

