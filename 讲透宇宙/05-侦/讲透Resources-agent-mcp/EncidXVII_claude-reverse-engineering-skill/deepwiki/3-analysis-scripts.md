<!-- source: DeepWiki mcp.deepwiki.com · repo EncidXVII/claude-reverse-engineering-skill · page 3 Analysis Scripts · fetched 2026-11-16 -->

# Analysis Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/scripts/app_inspect.py](skills/reverse-engineering/scripts/app_inspect.py)
- [skills/reverse-engineering/scripts/check_tools.py](skills/reverse-engineering/scripts/check_tools.py)
- [skills/reverse-engineering/scripts/extract_endpoints.py](skills/reverse-engineering/scripts/extract_endpoints.py)
- [skills/reverse-engineering/scripts/triage.py](skills/reverse-engineering/scripts/triage.py)

</details>



## Purpose and Scope
The `skills/reverse-engineering/scripts/` directory provides zero-dependency (Python standard library only) command-line utilities designed for AI coding agents and human analysts to inspect, classify, parse, and extract attack surface from untrusted reverse-engineering artifacts. These scripts operate locally without executing untrusted code, adhering to strict isolation and privacy requirements.

For details on individual child topics, see the specific subsections below.

Sources: `[skills/reverse-engineering/scripts/triage.py:1-25]`, `[skills/reverse-engineering/scripts/check_tools.py:1-19]()`

---

## Script Suite Architecture
The analysis scripts provide a structured pipeline for target discovery, environment validation, metadata inspection, and surface extraction before engaging deep disassemblers or reference playbooks.

```mermaid
graph TD
    A["SKILL.md Task Dispatch"] --> B["check_tools.py"]
    A --> C["triage.py"]
    C --> D["app_inspect.py"]
    C --> E["extract_endpoints.py"]
    
    subgraph "Code Entity Space"
        B -->|Probes Environment| F["PY_LIBS and TOOLS / check_tools.py"]
        C -->|Evaluates Headers| G["SIGNATURES and ROUTES / triage.py"]
        D -->|Inspects Bundles| H["parse_axml / app_inspect.py"]
        E -->|Scans Code Trees| I["PATTERNS and URL_RE / extract_endpoints.py"]
    end
```
Sources: `[skills/reverse-engineering/scripts/check_tools.py:32-128]`, `[skills/reverse-engineering/scripts/triage.py:47-110]`, `[skills/reverse-engineering/scripts/app_inspect.py:37-48]`, `[skills/reverse-engineering/scripts/extract_endpoints.py:52-62]()`

---

## 3.1. triage.py — Artifact Identification
For details, see [triage.py — Artifact Identification](#3.1).

`triage.py` performs a single-pass classification of unknown files or directories by evaluating magic-byte signatures defined in `SIGNATURES`, header attributes (PE, ELF, Mach-O), entropy metrics, framework/packer fingerprints, and container contents. It outputs structured findings and routes analysts to the appropriate reference playbooks via `ROUTES`.

Sources: `[skills/reverse-engineering/scripts/triage.py:2-110]()`

---

## 3.2. app_inspect.py — Platform Metadata
For details, see [app_inspect.py — Platform Metadata](#3.2).

`app_inspect.py` extracts platform-specific metadata from packages such as APKs (`parse_axml`), IPAs, iOS/macOS `.app` bundles, PE binaries, and game directories. It enforces defensive parsing caps (`MAX_AXML_STRINGS`, `MAX_META_BYTES`, `MAX_EXE_BYTES`) to protect against malformed or hostile archives.

Sources: `[skills/reverse-engineering/scripts/app_inspect.py:2-48]()`

---

## 3.3. extract_endpoints.py — Network and Crypto Surface
For details, see [extract_endpoints.py — Network and Crypto Surface](#3.3).

`extract_endpoints.py` scans decompiled source trees, JS bundles, or firmware root filesystems using regular expressions (`URL_RE`, `HOST_RE`, `PATTERNS`) to surface network endpoints, Retrofit annotations, HTTP client calls, crypto library references, and secret-shaped strings while filtering out noise hosts.

Sources: `[skills/reverse-engineering/scripts/extract_endpoints.py:2-83]()`

---

## 3.4. check_tools.py — Environment Discovery
For details, see [check_tools.py — Environment Discovery](#3.4).

`check_tools.py` inspects the host environment for installed reverse-engineering tools, task groupings, Python libraries (`PY_LIBS`), and Java Runtime versions (`java_version()`) to assist agents in planning workflows based on available capabilities.

```mermaid
graph TD
    A["check_tools.py Execution"] --> B["python_libs()"]
    A --> C["java_version()"]
    A --> D["TOOLS Dictionary Probing"]
    
    subgraph "Code Entity Space"
        B --> E["PY_LIBS: frida, capstone, lief"]
        C --> F["subprocess.run: java -version"]
        D --> G["shutil.which: ghidra, analyzeHeadless, jadx"]
    end
```
Sources: `[skills/reverse-engineering/scripts/check_tools.py:33-128]()`

---

## 3.5. Ghidra Headless Export Scripts
For details, see [Ghidra Headless Export Scripts](#3.5).

`DecompileExport.java` and `decompile_export.py` execute headless Ghidra batch analysis to generate structured program maps, import listings, string extractions, call graphs, and filtered function summaries while ignoring runtime helper functions and thunks via `API_GROUPS`.

Sources: `[skills/reverse-engineering/scripts/check_tools.py:75-76]()`

---

