<!-- source: DeepWiki mcp.deepwiki.com · repo packing-box/awesome-executable-packing · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides a comprehensive reference for technical terms, domain concepts, and repository-specific jargon used within the **Awesome Executable Packing** project. It serves as a foundational resource for engineers and researchers to understand the mechanics of executable protection and the organizational structure of this curated list.

## Core Domain Concepts

### Packing and Unpacking
**Packing** is the process of modifying an executable to change its appearance or structure while preserving its original functional purpose [README.md:5-5](). This is achieved through various transformations:
*   **Bundling**: Combining multiple files into a single executable [README.md:6-6]().
*   **Compression**: Reducing the physical size of the binary [README.md:7-7]().
*   **Encoding/Encryption**: Obfuscating code and data to prevent static analysis [README.md:8-9]().
*   **Mutation**: Altering instructions (e.g., oligomorphism) to change the binary signature [README.md:10-10]().

**Unpacking** is the reverse process, aimed at recovering the original code. This can be done via **Static Analysis** (examining the file without execution) or **Dynamic Analysis** (observing the file during execution, often using emulators or debuggers) [README.md:3-3]().

### Executable Formats
The repository covers a wide range of binary formats across different operating systems:
*   **PE (Portable Executable)**: The standard format for Windows executables [README.md:3-3]().
*   **ELF (Executable and Linkable Format)**: The standard format for Linux and Unix-like systems [README.md:3-3]().
*   **Mach-O**: The executable format used by macOS and iOS [README.md:74-76]().
*   **Legacy Formats**: Includes `a.out` [README.md:34-35](), `COM` [README.md:50-50](), and `COFF` [README.md:51-51]().

### Advanced Protection Techniques
*   **OEP (Original Entry Point)**: The address of the first instruction of the original program before it was packed. Finding the OEP is the primary goal of most unpacking workflows [README.md:71-71]().
*   **Virtualization-based Packing**: A sophisticated technique where the original instructions are converted into a custom bytecode format and executed by an embedded virtual machine (stub) [README.md:12-12]().
*   **Anti-Debugging**: Code snippets designed to detect if the program is being run under a debugger (e.g., checking for breakpoints or specific system flags) [README.md:11-11](), [README.md:36-36]().
*   **IAT (Import Address Table)**: A table in PE files used to look up function addresses in DLLs. Packers often obfuscate the IAT to prevent analysts from seeing which APIs the program calls [README.md:41-41]().
*   **Entropy**: A mathematical measure of randomness. High entropy in an executable section often indicates that the data is compressed or encrypted, a common sign of packing [README.md:60-60]().

### Analysis Components
*   **Stub**: The small piece of code added by a packer that executes first. Its job is to decrypt/decompress the main payload into memory and then jump to the OEP [README.md:78-78]().
*   **DBI (Dynamic Binary Instrumentation)**: Tools like **DynamoRIO** or **Triton** that allow for the injection of code into a running binary to monitor its behavior [README.md:58-58]().
*   **YARA**: A tool used to identify and classify malware samples based on textual or binary patterns (rules) [README.md:113-113]().

### Data Flow: Packing and Detection
The following diagram illustrates the lifecycle of a packed executable and the points where different tools and concepts interact.

**Packed Executable Lifecycle**
```mermaid
graph TD
    subgraph "Development Space"
        "Original_Binary"["Original Binary"] --> "Packer_Engine"["Packer Engine"]
        "Packer_Engine" --> "Stub_Injection"["Stub Injection (LIEF)"]
    end

    subgraph "Execution Space"
        "Stub_Injection" --> "Runtime"["Runtime Execution"]
        "Runtime" --> "Anti_Debug"{"Anti-Debug Check"}
        "Anti_Debug" -- "Detected" --> "Terminate"["Terminate/Payload Destruction"]
        "Anti_Debug" -- "Clear" --> "Decompression"["Decompression/Decryption"]
        "Decompression" --> "OEP_Jump"["Jump to OEP"]
    end

    subgraph "Analysis Space"
        "Stub_Injection" -- "Static" --> "Entropy_Analysis"["Entropy Analysis"]
        "Stub_Injection" -- "Signature" --> "YARA_Rules"["YARA Rules"]
        "Runtime" -- "Dynamic" --> "DBI_Tools"["DBI Tools (DynamoRIO/Triton)"]
        "OEP_Jump" --> "Memory_Dump"["Memory Dump (Unpacking)"]
    end
```
Sources: [README.md:5-12](), [README.md:58-60](), [README.md:71-73]()

---

## Codebase and Contribution Terms

### Slugified Name
In the context of this repository, a **slugified name** is a URL-friendly, lowercase string used in commit messages to identify a specific resource. It typically replaces spaces with hyphens [CONTRIBUTING.md:10-14]().
*   *Example*: `Add bibliography: generic-unpacking-techniques` [CONTRIBUTING.md:12-12]().

### CC0 1.0 Universal
The repository is licensed under **CC0 1.0 Universal**, which is a public domain dedication [LICENSE:3-3](). This means:
*   **No Rights Reserved**: The authors have waived all copyright and related rights [LICENSE:64-78]().
*   **Commercial Use**: You can copy, modify, and distribute the work, even for commercial purposes, without asking permission [LICENSE:21-26]().
*   **Limitations**: It does not affect trademark or patent rights [LICENSE:104-105]().

### Contribution Workflow
The repository follows a strict organizational structure to maintain the quality of the "Awesome" list:
*   **Alphabetical Ordering**: Entries within each section must be sorted alphabetically [CONTRIBUTING.md:17-17]().
*   **Format**: Every entry must follow the `[Item Name](link) <newline> description` format [CONTRIBUTING.md:18-18]().
*   **Atomic Commits**: Contributors are encouraged to use one commit per suggestion [CONTRIBUTING.md:9-9]().

### Code Entity Mapping
This diagram maps the repository's file structure to the logical concepts described in the documentation.

**Repository Structure to Concept Mapping**
```mermaid
graph LR
    "Repository_Root"["/"] --> "README.md"["README.md (The List)"]
    "Repository_Root" --> "CONTRIBUTING.md"["CONTRIBUTING.md (Rules)"]
    "Repository_Root" --> "LICENSE"["LICENSE (CC0)"]

    subgraph "README Sections"
        "README.md" --> "Literature_Section"["## Literature (Documentation/Research)"]
        "README.md" --> "Packers_Section"["## Packers (After 2010/2000-2010/Before 2000)"]
        "README.md" --> "Tools_Section"["## Tools (Detection/Unpacking)"]
    end

    subgraph "Standard Practices"
        "CONTRIBUTING.md" --> "Slug_Convention"["Commit Format: Add [section]: [slug]"]
        "CONTRIBUTING.md" --> "Sort_Rule"["Alphabetical Ordering"]
    end
```
Sources: [README.md:15-25](), [CONTRIBUTING.md:10-18](), [LICENSE:1-4]()