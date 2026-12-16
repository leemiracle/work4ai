<!-- source: DeepWiki mcp.deepwiki.com · repo nmatt0/mithril · page 3 Analysis Passes · fetched 2026-11-16 -->

# Analysis Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.cpp](src/main.cpp)

</details>



mithril evaluates firmware and IoT software contents through six discrete analysis passes. Each pass targets a specific domain—from embedded credentials and software components to known vulnerabilities, boot postures, cryptographic key weaknesses, and open-source licenses. 

As a parent page, this section provides a high-level architectural overview of the six analysis passes. For detailed deep-dives into each pass's mechanics, detectors, algorithms, and data formats, refer to the respective child pages.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A[""Secrets Detection""]
        B[""SBOM Generation""]
        C[""CVE Matching""]
        D[""Boot Security Analysis""]
        E[""Public-Key Analysis""]
        F[""License Identification""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        G["src/main.cpp"]
        H["src/cve.hpp"]
        I["src/sbom_emit.hpp"]
        J["src/userrules.hpp"]
    end

    A --> G
    B --> I
    C --> H
    D --> G
    E --> G
    F --> G
    G --> J

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [README.md:41-59](), [src/main.cpp:127-138]()

---

## Secrets Detection

The secrets detection pass scans file content for credential and key material, including cloud keys, auth tokens, JWTs, private keys, and high-entropy assignments [README.md:77-77](). It executes a deterministic offline confidence ladder progressing from pattern matching to structural parsing and validation [README.md:22-22](). System files such as `/etc/shadow` and `htpasswd` files are evaluated for weak hashing algorithms and empty passwords [README.md:77-77]().

For details, see [Secrets Detection](#3.1).

Sources: [README.md:22-22](), [README.md:77-77]()

---

## SBOM Generation

The software bill of materials (SBOM) pass inventories software components, versions, and package databases (such as `dpkg`, `opkg`, `apk`, and `rpm`) [README.md:20-20](). Beyond standard package managers, it uses heuristics to recover components from ELF version banners, versioned `libc` filenames, and kernel banners [README.md:20-20](). Results can be emitted in CycloneDX and SPDX formats [README.md:20-20]().

For details, see [SBOM Generation](#3.2).

Sources: [README.md:20-20](), [src/main.cpp:27-27]()

---

## CVE Matching

The CVE matching pass evaluates recovered components against a local vulnerability mirror containing OSV and NVD data [README.md:21-21](). It enriches matches with CISA KEV (Known Exploited Vulnerabilities) and EPSS (Exploit Prediction Scoring System) metrics, utilizing version and kernel configuration gating to eliminate false positives [README.md:21-21]().

For details, see [CVE Matching](#3.3).

Sources: [README.md:21-21](), [src/main.cpp:18-23]()

---

## Boot Security Analysis

The boot security analysis pass (`scan_boot`) inspects firmware boot configurations and artifacts [README.md:51-51](). It parses U-Boot environments, device tree blobs (FDT/FIT), Android Verified Boot (`vbmeta` images), and UEFI Secure Boot variable stores (including detection of known vulnerabilities like PKFAIL) [README.md:51-51]().

For details, see [Boot Security Analysis](#3.4).

Sources: [README.md:51-51](), [src/main.cpp:57-57]()

---

## Public-Key Weakness Analysis

The public-key weakness analysis pass parses DER and PEM formatted public keys recovered from certificates, SSH authorized keys, and embedded stores [README.md:23-23](). It evaluates keys against a compiled-in corpus of known-bad or default keys, checks for the ROCA vulnerability (CVE-2017-15361), identifies undersized RSA keys, and attempts deterministic factor recoveries via Fermat, Wiener, and batch-GCD algorithms [README.md:23-23]().

For details, see [Public-Key Weakness Analysis](#3.5).

Sources: [README.md:23-23](), [src/main.cpp:58-58]()

---

## License Identification

The license identification pass scans codebases and text assets to identify open-source licenses based on SPDX identification rules [README.md:49-50](). When invoked with path tracking flags, it aggregates and lists the exact file locations associated with each discovered license [README.md:49-50]().

For details, see [License Identification](#3.6).

Sources: [README.md:49-50](), [src/main.cpp:56-60]()

---

```mermaid
graph TD
    CLI["cli_entry: main.cpp"] --> PassSecrets["Pass: --secrets"]
    CLI --> PassSBOM["Pass: --sbom"]
    CLI --> PassCVE["Pass: --cve"]
    CLI --> PassLicenses["Pass: --licenses"]
    CLI --> PassBoot["Pass: --boot"]
    CLI --> PassKeys["Pass: --keys"]

    PassCVE --> LocalDB["osvindex.cpp / dbpath.hpp"]
    PassSBOM --> SbomEmit["sbom_emit.hpp"]
    PassSecrets --> UserRules["userrules.hpp"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [src/main.cpp:88-151](), [src/cve.hpp:1-15]()

---

