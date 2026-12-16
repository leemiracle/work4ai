<!-- source: DeepWiki mcp.deepwiki.com · repo nmatt0/mithril · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/binver.cpp](src/binver.cpp)
- [src/boot.cpp](src/boot.cpp)
- [src/component.hpp](src/component.hpp)
- [tests/test_boot.py](tests/test_boot.py)
- [tests/unit/unit_tests.cpp](tests/unit/unit_tests.cpp)

</details>



## Purpose and Scope
This page defines the domain-specific terminology, cryptographic concepts, file formats, and architectural primitives used throughout the `mithril` codebase. Each entry details the theoretical background of the term, how it applies to offline IoT and firmware static analysis, and provides explicit code pointers to its implementation within the repository.

---

## Vulnerability and Threat Intelligence Terms

### purl (Package URL)
A standardized specification for expressing the identity of a software package in a uniform, concise string format across various package managers and ecosystems. In `mithril`, `purl` serves as the primary unique identifier for matched SBOM components, enabling precise joins against vulnerability databases.
* **Code Implementation:** Defined as a string field in `ft::Component` at [src/component.hpp:17-41](). Constructed for package databases, language manifests, and heuristics across files like [src/binver.cpp:113-138]().

### CPE (Common Platform Enumeration)
A structured naming scheme for information technology systems, software, and packages. While `mithril` relies primarily on `purl` for modern component tracking, CPE strings are co-derived for curated C/C++ system libraries to bridge compatibility with legacy NVD vulnerability records.
* **Code Implementation:** Stored in `ft::Component::cpe` at [src/component.hpp:17-41]() and generated alongside components in [src/binver.cpp:113-138]().

### OSV (Open Source Vulnerabilities)
An open format and distribution schema for vulnerability data optimized for machine consumption and precise dependency matching. `mithril` uses OSV records as a core backing format for its local vulnerability mirror.
* **Code Implementation:** Indexed and queried via `osvindex` structures defined in [tests/unit/unit_tests.cpp:29-29]() and implemented across [src/osvindex.hpp]() and related files.

### NVD (National Vulnerability Database)
The U.S. government repository of standards-based vulnerability management data. `mithril` incorporates NVD data sources (via the local mirror update pipeline) to supplement CPE-based vulnerability matches.
* **Code Implementation:** Handled through database building routines referenced in [README.md:65-74]().

### KEV (CISA Known Exploited Vulnerabilities)
A catalog maintained by CISA tracking vulnerabilities that are actively exploited in the wild. `mithril` enriches CVE findings with KEV status flags to help prioritize remediation signals.
* **Code Implementation:** Integrated during CVE matching and reconciliation passes described in [README.md:21-21]().

### EPSS (Exploit Prediction Scoring System)
A data-driven effort estimating the probability that a software vulnerability will be exploited in the wild. `mithril` includes EPSS scoring metrics in vulnerability reports.
* **Code Implementation:** Enriched within the CVE matching module cited in [README.md:21-21]().

### mdb index
A compact, memory-mapped binary database index format used by `mithril` to store vulnerability records locally. This architecture allows constant-time lookups and prevents excessive memory overhead during scans.
* **Code Implementation:** Tested and initialized via [tests/unit/unit_tests.cpp:29-29]() and core index logic in [src/osvindex.hpp]().

```
Title: "Vulnerability Intel Pipeline to Code Entities"

graph TD
    subgraph "NaturalLanguageSpace"
        OSV["OSV / NVD Feeds"]
        KEV["CISA KEV Catalog"]
        EPSS["EPSS Scoring"]
    end

    subgraph "StorageSpace"
        MDB["mdb index / Local Mirror"]
    end

    subgraph "CodeEntitySpace"
        CveMatcher["ft::CveMatcher"]
        FindingGen["ft::Finding Assembly"]
    end

    OSV --> MDB
    KEV --> MDB
    EPSS --> MDB
    MDB --> CveMatcher
    CveMatcher --> FindingGen
```
**Sources:** [README.md:21-74](), [tests/unit/unit_tests.cpp:28-29]()

---

## SBOM and Component Modeling Terms

### SBOM (Software Bill of Materials)
A formal record containing the details and supply chain relationships of components associated with a software artifact. `mithril` generates comprehensive SBOMs from package managers, language lockfiles, and binary binary version signatures.
* **Code Implementation:** Managed by component structures in [src/component.hpp:1-43]() and emitted via routines in [tests/unit/unit_tests.cpp:47-48]().

### CycloneDX
An lightweight SBOM standard designed for security use cases and supply chain component analysis. `mithril` natively exports scan results into CycloneDX format.
* **Code Implementation:** Emitted via functions defined in [tests/unit/unit_tests.cpp:48-48]() (`sbom_emit.hpp`).

### SPDX (Software Package Data Exchange)
An open standard for communicating software bill of materials information, including licenses, copyrights, and security references. `mithril` supports SPDX output generation.
* **Code Implementation:** Supported alongside CycloneDX emitters referenced in [README.md:20-45]().

### Component (`ft::Component`)
The internal data representation of a single software package, library, or kernel detected within an unpacked firmware image or file tree.
* **Code Implementation:** Defined as the `ft::Component` struct in [src/component.hpp:17-41]().

### passes
The modular analysis subsystems executed by `mithril`. The engine divides analysis into six distinct functional areas: secrets, SBOM, CVEs, licenses, boot security, and public-key weaknesses.
* **Code Implementation:** Orchestrated across CLI flags and execution routines in [README.md:42-64]() and unit test harnesses [tests/unit/unit_tests.cpp:1-52]().

---

## Boot Security and Firmware Artifact Terms

### AVB (Android Verified Boot)
A sub-system providing cryptographic integrity verification for Android and embedded Linux boot chains, utilizing `vbmeta` descriptors. `mithril` parses AVB metadata to evaluate verification enforcement and inspect embedded public keys.
* **Code Implementation:** Exercised in regression drivers [tests/test_boot.py:8-124]() and evaluated in [src/boot.cpp:1-40]().

### FIT (Flattened Image Tree)
A u-boot image container format used to package kernels, device trees, and ramdisks with optional cryptographic signatures. `mithril` inspects FIT nodes for signature validation and requirement flags.
* **Code Implementation:** Tested in [tests/test_boot.py:35-82]() and parsed within [src/boot.cpp:1-140]().

### FDT (Flattened Device Tree)
A data structure describing hardware components (device tree blob, or `.dtb`), containing critical boot parameters such as `/chosen` command-line arguments (`bootargs`).
* **Code Implementation:** Parsed via helpers in [tests/unit/unit_tests.cpp:25-25]() (`fdt.hpp`) and analyzed in [src/boot.cpp:47-90]().

### PKFAIL
A widespread UEFI Secure Boot vulnerability class involving the inclusion of insecure, default, or leaked Platform Keys (PK) that allow arbitrary firmware modification. `mithril` scans key stores for known-compromised vendor test keys.
* **Code Implementation:** Referenced under key analysis modules in [src/keys.hpp]() and [tests/unit/unit_tests.cpp:18-22]().

### dbx
The UEFI Forbidden Signature Database, which stores hashes and certificates of revoked binaries, drivers, and keys that must be blocked from executing under Secure Boot.
* **Code Implementation:** Examined during boot security posture scans implemented in [src/boot.cpp:1-140]().

### NVAR
A non-volatile UEFI variable store storage format utilized in various firmware implementations to persist system configuration variables.
* **Code Implementation:** Handled within UEFI-related analytical routines in [src/boot.cpp]().

```
Title: "Boot Security Artifacts to Code Entity Mapping"

graph TD
    subgraph "NaturalLanguageSpace"
        AVB["AVB vbmeta"]
        FIT["FIT Image Tree"]
        FDT["Flattened Device Tree"]
        PKFAIL["PKFAIL Test Keys"]
    end

    subgraph "CodeEntitySpace"
        BootPass["ft::scan_boot"]
        Bootargs["ft::analyze_bootargs"]
        KeyCorpus["ft::check_bootkeys"]
    end

    AVB --> BootPass
    FIT --> BootPass
    FDT --> Bootargs
    PKFAIL --> KeyCorpus
```
**Sources:** [tests/test_boot.py:4-124](), [src/boot.cpp:1-90]()

---

## Cryptography and Key Weakness Terms

### ROCA (Return of Coppersmith's Attack)
A vulnerability (CVE-2017-15361) affecting RSA public keys generated by certain Infineon cryptoprocessors due to a structured prime generation flaw, allowing efficient private key derivation from the public key alone.
* **Code Implementation:** Detected via specialized modules in [tests/unit/unit_tests.cpp:22-22]() (`keyweak.hpp`).

### confidence tiers
A deterministic, three-tier grading system used by `mithril` to evaluate the reliability of findings: `Pattern` (textual shape match), `Structural` (syntactically valid object like a PEM block or JWT), and `Validated` (cryptographically or statefully verified, such as an active checksum or valid hash).
* **Code Implementation:** Assigned using the `Confidence` enum and helper methods in findings such as [src/boot.cpp:38-38]() and [tests/unit/unit_tests.cpp:34-34]().

### Finding (`ft::Finding`)
The core data structure representing an individual security issue, configuration flag, or metadata indicator discovered during any analysis pass.
* **Code Implementation:** Defined and instantiated across test utilities [tests/unit/unit_tests.cpp:34-34]() and [src/boot.cpp:31-40]().

---

## Kernel Analysis Terms

### kallsyms
The kernel symbol table mechanism mapping kernel memory addresses to function and variable names. `mithril` parses kernel symbol layouts to inspect internal kernel boundaries and configurations.
* **Code Implementation:** Decoded via utilities defined in [tests/unit/unit_tests.cpp:37-37]() (`kallsyms.hpp`).

### kconfig
The configuration compilation system of the Linux kernel (`.config`). `mithril` infers missing kernel configuration flags from binary features and symbol tables to assess kernel security hardening features.
* **Code Implementation:** Parsed and inferred via modules in [tests/unit/unit_tests.cpp:38-38]() (`kconfig_infer.hpp`).

---

## Ecosystem Companion

### moria
The companion open-source tool designed to identify, parse, and unpack firmware images into extract directories. While `moria` maps and unpacks the raw bytes, `mithril` performs the higher-level static semantic analysis on the resulting file tree.
* **Code Implementation:** Referenced as the structural prerequisite in documentation [README.md:9-16]().

**Sources:** [README.md:9-16](), [tests/unit/unit_tests.cpp:37-38]()