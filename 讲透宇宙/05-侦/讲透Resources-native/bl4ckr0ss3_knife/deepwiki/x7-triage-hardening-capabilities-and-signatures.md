<!-- source: DeepWiki mcp.deepwiki.com · repo bl4ckr0ss3/knife · extra page Triage, Hardening, Capabilities and Signatures · fetched 2026-11-16 -->

# Triage, Hardening, Capabilities and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [src/analysis/capabilities.rs](src/analysis/capabilities.rs)
- [src/analysis/entropy.rs](src/analysis/entropy.rs)
- [src/analysis/hardening.rs](src/analysis/hardening.rs)
- [src/analysis/hashes.rs](src/analysis/hashes.rs)
- [src/analysis/signatures.rs](src/analysis/signatures.rs)
- [src/analysis/signing.rs](src/analysis/signing.rs)
- [src/analysis/strings.rs](src/analysis/strings.rs)
- [src/analysis/triage.rs](src/analysis/triage.rs)

</details>



This page details the implementation of various security analysis features within the `knife` codebase. It covers how the system performs triage verdict scoring, evaluates exploit mitigations, catalogs capabilities, identifies packer and cryptographic signatures, analyzes entropy, extracts strings and Indicators of Compromise (IOCs), computes file hashes and imphash, and gathers Authenticode signing information.

## Triage Verdict Scoring

The triage verdict scoring system, implemented in `src/analysis/triage.rs` [src/analysis/triage.rs:1-218](), assigns a `Verdict` [src/analysis/triage.rs:9-15]() (Clean, LowRisk, Suspicious, Malicious) to a binary based on a cumulative score derived from various `Signal`s [src/analysis/triage.rs:29-33](). Each signal represents a detected characteristic or anomaly, contributing a specific `weight` [src/analysis/triage.rs:30]() to the overall score.

The `triage::run` function [src/analysis/triage.rs:42-218]() orchestrates this process. It initializes a score and a list of signals, then iteratively adds signals based on different analysis results:

*   **Authenticode Signature**: Checks for the presence of an embedded Authenticode signature in PE files. Its absence adds a `warn` signal [src/analysis/triage.rs:51-61]().
*   **Packing/Entropy**: Identifies sections with high Shannon entropy (above `PACK_THRESHOLD` [src/analysis/triage.rs:7]()), indicating packed or encrypted data. RWX sections are also flagged [src/analysis/triage.rs:65-86](). Known packer section names like "UPX" or "ASPACK" trigger `bad` signals [src/analysis/triage.rs:88-103]().
*   **Limited Imports with Packing**: If a binary has few imports but also packed sections, it suggests runtime import resolution, a common packer technique [src/analysis/triage.rs:105-113]().
*   **Overlay Data**: Detects overlay data appended to the binary. High entropy in the overlay also contributes to the score [src/analysis/triage.rs:116-131]().
*   **Capability Clusters**: Analyzes clusters of detected API capabilities. For example, multiple "injection" APIs or a combination of "injection" and "network" capabilities significantly increase the score [src/analysis/triage.rs:136-202]().

The final `score` [src/analysis/triage.rs:204]() is then mapped to a `Verdict` [src/analysis/triage.rs:205-210]().

```mermaid
graph TD
    A[Binary Input] --> B{triage::run(bin, matches)};
    B --> C{Check Authenticode Signature};
    C -- No Signature --> C1[Add "No embedded signature" Signal (weight 1)];
    C -- Signature Present --> C2[Add "Embedded Authenticode signature present" Signal (weight 0)];
    B --> D{Check Section Entropy};
    D -- High Entropy Section --> D1[Add "High-entropy section" Signal (weight 2)];
    D -- RWX Section --> D2[Add "RWX section" Signal (weight 2)];
    D -- Packer Section Name --> D3[Add "UPX/ASPack section name" Signal (weight 2)];
    B --> E{Check Limited Imports + Packing};
    E -- Few Imports & Packed Sections --> E1[Add "Only X imports with packed sections" Signal (weight 2)];
    B --> F{Check Overlay Data};
    F -- Overlay Present & High Entropy --> F1[Add "Overlay: X past end of image" Signal (weight 2)];
    B --> G{Analyze Capability Clusters};
    G -- "injection" >= 2 --> G1[Add "Process-injection API cluster" Signal (weight 2)];
    G -- "anti-debug" --> G2[Add "Anti-debug APIs" Signal (weight 1)];
    G -- "theft" --> G3[Add "Credential / data-theft APIs" Signal (weight 2)];
    G -- "surveillance" --> G4[Add "Keylogging / screen-capture APIs" Signal (weight 1)];
    G -- "dynamic" + "evasion" --> G5[Add "Dynamic API resolution + RWX changes" Signal (weight 1)];
    G -- ("injection" or "theft") + "network" --> G6[Add "Networking with injection/theft" Signal (weight 2)];
    G -- ("injection" or "theft") + Packed --> G7[Add "Injection/theft capability in a packed binary" Signal (weight 2)];
    B --> H[Calculate Total Score];
    H --> I{Map Score to Verdict};
    I --> J[TriageResult (score, verdict, signals)];
```
Sources: `src/analysis/triage.rs` [src/analysis/triage.rs:1-218]()

## Exploit Mitigation Evaluation (Hardening)

The hardening analysis, implemented in `src/analysis/hardening.rs` [src/analysis/hardening.rs:1-153](), assesses the exploit mitigations present in a binary. It generates a `Report` [src/analysis/hardening.rs:78-86]() containing a list of `Finding`s [src/analysis/hardening.rs:48-57](), each describing the `State` [src/analysis/hardening.rs:15-25]() of a particular mitigation (On, Partial, Off, NotApplicable).

The `hardening::run` function [src/analysis/hardening.rs:111-153]() dispatches to format-specific functions like `pe_findings` [src/analysis/hardening.rs:114]() to evaluate mitigations. For PE files, it examines `DLL characteristics` [src/analysis/hardening.rs:89-96]() and `load config guard flags` [src/analysis/hardening.rs:99-104]().

Key mitigations evaluated for PE files include:

*   **ASLR (Address Space Layout Randomization)**: Checks the `DYNAMIC_BASE` flag and the presence of a `.reloc` section. If `DYNAMIC_BASE` is set but no relocation table exists, ASLR is considered `Partial` [src/analysis/hardening.rs:179-202]().
*   **High-entropy ASLR**: Applicable only to 64-bit images, it checks the `HIGH_ENTROPY_VA` flag [src/analysis/hardening.rs:204-215]().
*   **DEP (Data Execution Prevention)**: Evaluates the `NX_COMPAT` flag [src/analysis/hardening.rs:217-227]().
*   **SafeSEH (Safe Structured Exception Handling)**: Checks the `NO_SEH` flag and the presence of a `SafeSEH` table [src/analysis/hardening.rs:229-249]().
*   **CFG (Control Flow Guard)**: Examines `GUARD_CF` and `GUARD_CF_FUNCTION_TABLE_PRESENT` flags, along with the actual presence of a guard function table [src/analysis/hardening.rs:251-279]().
*   **GS (Stack Canary)**: Checks for the `SecurityCookie` in the load config [src/analysis/hardening.rs:281-291]().
*   **Authenticode Signing**: Verifies the `FORCE_INTEGRITY` flag [src/analysis/hardening.rs:293-303]().

Each finding contributes a `weight` [src/analysis/hardening.rs:57]() to an overall `exposure score` [src/analysis/hardening.rs:120-127](), which is then mapped to an `Exposure` level (Hardened, Moderate, Weak, Bare) [src/analysis/hardening.rs:60-74]().

```mermaid
graph TD
    A[Binary Input] --> B{hardening::run(bin)};
    B -- PE Format --> C{pe_findings(bin, hardening_facts)};
    C --> C1{Check ASLR (DYNAMIC_BASE & .reloc)};
    C1 -- DYNAMIC_BASE & .reloc --> C1a[State: On];
    C1 -- DYNAMIC_BASE, no .reloc --> C1b[State: Partial];
    C1 -- No DYNAMIC_BASE --> C1c[State: Off];
    C --> C2{Check High-entropy ASLR (64-bit & HIGH_ENTROPY_VA)};
    C2 -- 32-bit --> C2a[State: NotApplicable];
    C2 -- 64-bit & HIGH_ENTROPY_VA --> C2b[State: On];
    C2 -- 64-bit, no HIGH_ENTROPY_VA --> C2c[State: Off];
    C --> C3{Check DEP (NX_COMPAT)};
    C3 -- NX_COMPAT --> C3a[State: On];
    C3 -- No NX_COMPAT --> C3b[State: Off];
    C --> C4{Check SafeSEH (NO_SEH & SafeSEH table)};
    C4 -- NO_SEH & SafeSEH table --> C4a[State: On];
    C4 -- NO_SEH, no SafeSEH table --> C4b[State: Partial];
    C4 -- No NO_SEH --> C4c[State: Off];
    C --> C5{Check CFG (GUARD_CF & GUARD_CF_FUNCTION_TABLE_PRESENT)};
    C5 -- GUARD_CF & GUARD_CF_FUNCTION_TABLE_PRESENT --> C5a[State: On];
    C5 -- GUARD_CF, no table --> C5b[State: Partial];
    C5 -- No GUARD_CF --> C5c[State: Off];
    C --> C6{Check GS (SecurityCookie)};
    C6 -- SecurityCookie --> C6a[State: On];
    C6 -- No SecurityCookie --> C6b[State: Off];
    C --> C7{Check Authenticode Signing (FORCE_INTEGRITY)};
    C7 -- FORCE_INTEGRITY --> C7a[State: On];
    C7 -- No FORCE_INTEGRITY --> C7b[State: Off];
    B -- ELF Format --> D{elf_findings(bin, hardening_facts)};
    B -- Mach-O Format --> E{macho_findings(bin, hardening_facts)};
    C,D,E --> F[Collect Findings];
    F --> G[Calculate Total Score];
    G --> H{Map Score to Exposure};
    H --> I[Report (findings, score, exposure, missing, applicable)];
```
Sources: `src/analysis/hardening.rs` [src/analysis/hardening.rs:1-153]()

## Capability Catalog

The capability catalog, defined in `src/analysis/capabilities.rs` [src/analysis/capabilities.rs:1-162](), identifies potential functionalities of a binary by matching imported or dynamic symbol names against a predefined list of `ApiFlag`s [src/analysis/capabilities.rs:7-12](). Each `ApiFlag` has an `api` name, a `category` (e.g., "injection", "network", "theft"), a `why` explanation, and a `weight` [src/analysis/capabilities.rs:8-11]().

The `capabilities::CATALOG` [src/analysis/capabilities.rs:25-162]() is a static array of these flags, covering a wide range of suspicious or interesting APIs across Windows and POSIX environments.

The `capabilities::matches` function [src/analysis/capabilities.rs:172-192]() takes an iterator of symbol names, strips leading underscores (common in Mach-O and some ABIs), and checks if each symbol exists in the `CATALOG`. It returns a deduped list of `Match`es [src/analysis/capabilities.rs:164-169](), sorted by weight.

The `capabilities::cluster` function [src/analysis/capabilities.rs:194-195]() aggregates these matches by category, returning a `BTreeMap` where keys are categories and values are the count of matched APIs within that category. This clustering helps in understanding the overall "attack surface" or intent of the binary.

```mermaid
graph TD
    A[Symbol Names Iterator] --> B{capabilities::matches(symbols)};
    B --> C{Iterate through symbols};
    C --> D{Strip leading underscore (if any)};
    D --> E{Lookup symbol in CATALOG};
    E -- Match Found --> F{Create Match object};
    F --> G{Add to output if not seen};
    G --> H[List of Match objects];
    H --> I{Sort Matches by weight};
    I --> J[Sorted, Deduped Matches];
    J --> K{capabilities::cluster(matches)};
    K --> L{Aggregate Matches by Category};
    L --> M[BTreeMap<Category, Count>];
```
Sources: `src/analysis/capabilities.rs` [src/analysis/capabilities.rs:1-195]()

## Packer/Crypto Signature and Entropy Heuristics

### Signatures

The `src/analysis/signatures.rs` [src/analysis/signatures.rs:1-200]() module is responsible for scanning binary data for known byte sequences that indicate the presence of packers, cryptographic primitives, or embedded file formats.

The `signatures::scan` function [src/analysis/signatures.rs:19-64]() iterates through a list of `fixed_signatures` [src/analysis/signatures.rs:97-100]() and searches for their `needle` byte sequences within the input binary. For each match, a `Hit` [src/analysis/signatures.rs:9-15]() is recorded, including the signature's `name`, `category` (e.g., "crypto", "packer", "embedded"), `offset`, and `section` [src/analysis/signatures.rs:27-33]().

The `fixed_signatures` [src/analysis/signatures.rs:97-100]() are initialized once using an `OnceLock` [src/analysis/signatures.rs:98]() and include:
*   **AES S-boxes and T-tables** [src/analysis/signatures.rs:103-120]()
*   **SHA-1, SHA-256, MD5, CRC32 initialization constants** [src/analysis/signatures.rs:122-164]()
*   **Base64 alphabets** [src/analysis/signatures.rs:167-179]()
*   **Packer markers** like "UPX!" and "MPRESS" [src/analysis/signatures.rs:182-183]()
*   **Embedded format magic bytes** such as ".NET metadata (BSJB)", "PK zip", and "7-Zip" [src/analysis/signatures.rs:186-200]()

Additionally, `signatures::scan` [src/analysis/signatures.rs:19-64]() includes logic to specifically detect embedded PE files by looking for the "MZ" magic bytes and then validating the DOS header's `e_lfanew` field points to a "PE\0\0" signature [src/analysis/signatures.rs:44-60](). The `is_pe_at` function [src/analysis/signatures.rs:68-81]() performs this validation.

### Entropy Heuristics

The `src/analysis/entropy.rs` [src/analysis/entropy.rs:1-21]() module calculates the Shannon entropy of byte sequences. High entropy (close to 8.0 bits per byte) is a strong indicator of compressed, encrypted, or packed data.

The `entropy::entropy` function [src/analysis/entropy.rs:3-21]() computes the Shannon entropy for a given byte slice. It counts byte frequencies, calculates probabilities, and applies the entropy formula.

This entropy calculation is used in `triage::run` [src/analysis/triage.rs:65-79]() to identify high-entropy sections and overlays, contributing to the overall triage score.

```mermaid
graph TD
    A[Binary Bytes] --> B{signatures::scan(bin, bytes)};
    B --> C{Iterate fixed_signatures};
    C --> D{Search for needle in bytes};
    D -- Match Found --> D1[Create Hit (name, category, offset, section, note)];
    D1 --> E[Collect Hits];
    B --> F{Search for "MZ" magic};
    F -- "MZ" Found --> G{is_pe_at(bytes, offset)};
    G -- Valid PE Header --> G1[Create Hit ("embedded PE", "embedded", offset, section, note)];
    G1 --> E;
    E --> H[Sort Hits by offset];
    H --> I[List of Signature Hits];

    J[Binary Data] --> K{entropy::entropy(data)};
    K --> L[Calculate byte frequencies];
    L --> M[Compute Shannon entropy];
    M --> N[Entropy Value (0-8)];
```
Sources: `src/analysis/signatures.rs` [src/analysis/signatures.rs:1-200](), `src/analysis/entropy.rs` [src/analysis/entropy.rs:1-21](), `src/analysis/triage.rs` [src/analysis/triage.rs:65-79]()

## Strings and IOCs

The `src/analysis/strings.rs` [src/analysis/strings.rs:1-221]() module extracts printable strings and identifies Indicators of Compromise (IOCs) within them.

The `strings::extract_located` function [src/analysis/strings.rs:27-31]() extracts both ASCII and UTF-16LE strings from the binary data. It identifies contiguous sequences of printable characters (0x20-0x7f for ASCII, and `lo` byte in 0x20-0x7f with `hi` byte 0 for UTF-16LE) that meet a minimum length requirement. Each extracted string is returned as a `Located` struct [src/analysis/strings.rs:9-17](), which includes its `offset`, `text`, `wide` flag, and raw byte `len`.

The `strings::find_iocs` function [src/analysis/strings.rs:115-168]() takes a list of extracted strings and applies a set of regular expressions to identify various IOC types:
*   URLs [src/analysis/strings.rs:103]()
*   IPv4 addresses [src/analysis/strings.rs:104]()
*   Domains [src/analysis/strings.rs:105]()
*   Email addresses [src/analysis/strings.rs:106]()
*   Windows Registry keys [src/analysis/strings.rs:107]()
*   Windows and Unix file paths [src/analysis/strings.rs:108-109]()
*   GUIDs [src/analysis/strings.rs:110]()
*   Bitcoin addresses [src/analysis/strings.rs:111]()

Each identified IOC is stored as an `Ioc` struct [src/analysis/strings.rs:82-86]() with its `kind` and `value`. The `pats` function [src/analysis/strings.rs:100-112]() initializes these regular expressions using an `OnceLock` [src/analysis/strings.rs:102](). Duplicate IOCs are prevented using a `HashSet` [src/analysis/strings.rs:118](). The `plausible_ip` function [src/analysis/strings.rs:189-206]() filters out unlikely IPv4 addresses (e.g., `0.0.0.0`, `127.x.x.x`, `255.x.x.x`, or those with too many zeros).

The `strings::defang` function [src/analysis/strings.rs:218-221]() provides a mechanism to "defang" IOCs for safe sharing, for example, by replacing "https://" with "hxxps://".

```mermaid
graph TD
    A[Binary Data] --> B{strings::extract_located(data, min_len)};
    B --> C{ascii_run(data, min_len, out)};
    C --> C1[Extract ASCII strings];
    B --> D{utf16_run(data, min_len, out)};
    D --> D1[Extract UTF-16LE strings];
    C1,D1 --> E[List of Located Strings];
    E --> F{strings::find_iocs(strings)};
    F --> G{Initialize Regex Patterns (pats())};
    G --> H{Iterate through Located Strings};
    H --> I{Apply Regex for URL, IP, Domain, Email, RegKey, Path, GUID, BTC};
    I -- Match Found --> J{Create Ioc (kind, value)};
    J --> K{Add to output if not seen (HashSet)};
    K --> L[List of Ioc objects];
    L --> M{Sort IOCs by rank};
    M --> N[Sorted IOCs];
```
Sources: `src/analysis/strings.rs` [src/analysis/strings.rs:1-221]()

## Hashes and Imphash

The `src/analysis/hashes.rs` [src/analysis/hashes.rs:1-68]() module provides functionality to compute various cryptographic hashes of a binary and its PE import hash (imphash).

The `hashes::file_hashes` function [src/analysis/hashes.rs:20-25]() calculates the MD5, SHA-1, and SHA-256 hashes of the entire binary content. These are returned in a `FileHashes` struct [src/analysis/hashes.9-13](). The `sha256_hex` function [src/analysis/hashes.rs:16-18]() provides a convenient way to get just the SHA-256 hash.

The `hashes::imphash` function [src/analysis/hashes.rs:31-60]() computes the PE import hash, a common fingerprint for malware family clustering. This is done by:
1.  Checking if the binary is a PE file and has imports [src/analysis/hashes.rs:32]().
2.  Iterating through each imported DLL (`lib` in `bin.imports`) [src/analysis/hashes.rs:36]().
3.  Stripping common extensions (DLL, SYS, OCX, DRV) from the module name and converting it to lowercase [src/analysis/hashes.rs:37-51]().
4.  For each function imported from that DLL, concatenating the lowercase module name and function name with a dot (e.g., "kernel32.createfilea") [src/analysis/hashes.rs:52-53]().
5.  Joining all these `module.function` strings with commas [src/analysis/hashes.rs:59]().
6.  Calculating the MD5 hash of the resulting string [src/analysis/hashes.rs:59]().

The `hex` helper function [src/analysis/hashes.rs:62-67]() converts byte arrays to hexadecimal strings.

```mermaid
graph TD
    A[Binary Bytes] --> B{hashes::file_hashes(bytes)};
    B --> B1[Calculate MD5];
    B --> B2[Calculate SHA-1];
    B --> B3[Calculate SHA-256];
    B1,B2,B3 --> C[FileHashes (md5, sha1, sha256)];

    D[Binary Object] --> E{hashes::imphash(bin)};
    E -- Not PE or No Imports --> F[Return None];
    E -- PE with Imports --> G{Iterate bin.imports};
    G --> H{Process each imported DLL};
    H --> I{Strip extension, lowercase module name};
    H --> J{Iterate functions in DLL};
    J --> K{Format "module.function" (lowercase)};
    K --> L[Collect formatted strings];
    L --> M{Join strings with ","};
    M --> N{Calculate MD5 of joined string};
    N --> O[Imphash (hex string)];
```
Sources: `src/analysis/hashes.rs` [src/analysis/hashes.rs:1-68]()

## Authenticode Signing Info

The `src/analysis/signing.rs` [src/analysis/signing.rs:1-186]() module extracts summary information from the Authenticode signature block of a PE file without requiring a full ASN.1 parser. It focuses on identifying common names (subjects) and SHA-1 thumbprints of certificates.

The `signing::summarize` function [src/analysis/signing.rs:134-186]() is the entry point. It first checks if a signature region (`bin.sig_region`) exists [src/analysis/signing.rs:135](). If present, it parses the `WIN_CERTIFICATE` entries within this region [src/analysis/signing.rs:146-166](). For each valid certificate blob, it:
1.  Collects all certificate blobs [src/analysis/signing.rs:147]().
2.  Extracts Common Names (CNs) from the DER-encoded certificate data using `common_names` [src/analysis/signing.rs:76-95](). This function specifically looks for the `2.5.4.3` OID attribute and its string value.
3.  Identifies plausible X.509 certificates within the collected blobs using `certificates` [src/analysis/signing.rs:100-121](), which looks for `SEQUENCE`s containing other `SEQUENCE`s (TBSCertificate).
4.  Computes the SHA-1 thumbprint for each identified certificate using `sha1_hex` [src/analysis/signing.rs:123-131]().

The results are aggregated into a `SigningSummary` struct [src/analysis/signing.rs:23-32](), which includes whether the file is `signed`, the number of `entries`, a deduped list of `subjects` (Common Names), and a deduped list of `thumbprints`.

Helper functions `der_len` [src/analysis/signing.rs:35-49]() and `der_content` [src/analysis/signing.rs:51-71]() are used for basic DER length and content parsing.

```mermaid
graph TD
    A[Binary Object] --> B{signing::summarize(bin, bytes)};
    B -- No sig_region --> C[Return Default SigningSummary];
    B -- sig_region Present --> D{Extract raw signature bytes};
    D --> E{Parse WIN_CERTIFICATE entries};
    E --> F[Collect all certificate blobs];
    F --> G{common_names(all_blobs)};
    G --> G1[Extract Common Names (2.5.4.3 OID)];
    G1 --> H[Deduped Subjects];
    F --> I{certificates(all_blobs)};
    I --> I1[Identify X.509 certificate structures];
    I1 --> J{For each certificate, sha1_hex(cert)};
    J --> J1[Compute SHA-1 thumbprint];
    J1 --> K[Deduped Thumbprints];
    H,K,E --> L[SigningSummary (signed, entries, subjects, thumbprints)];
```
Sources: `src/analysis/signing.rs` [src/analysis/signing.rs:1-186]()

---

