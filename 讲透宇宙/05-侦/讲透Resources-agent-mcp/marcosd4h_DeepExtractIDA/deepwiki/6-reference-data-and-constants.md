<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · page 6 Reference Data and Constants · fetched 2026-11-16 -->

# Reference Data and Constants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/constants.py](deep_extract/constants.py)

</details>



The DeepExtract IDA Pro plugin relies on a centralized repository of tunable parameters, heuristic thresholds, classification flags, and bundled static data files. These reference data structures govern everything from analysis limits and batch sizing to API-set mapping and dangerous function identification. 

This is a parent page providing a high-level overview of the reference data layer. For detailed breakdowns of specific constants, blacklists, or bundled assets, see the child pages:
- [constants.py Tunables and Heuristics](#6.1)
- [Bundled Data and Dependencies](#6.2)

```mermaid
graph TD
    Root["ReferenceDataLayer"] --> Constants["constants.py Tunables"]
    Root --> Bundled["Bundled Data Files"]
    
    Constants --> FunctionFlags["Function Classification FT_*"]
    Constants --> Limits["Analysis & Extraction Limits"]
    Constants --> Sentinels["Decompilation Sentinels"]
    
    Bundled --> ApiSets["apisets.json Mapping"]
    Bundled --> DangApis["dangerous_apis.json"]
    Bundled --> Vendored["Vendored peutils/ordlookup"]

    sub-graph-sources
    classDef default stroke:#000,fill:none;
```
*Sources: [deep_extract/constants.py:1-149]()*

## Natural Language to Code Mapping

The following diagram bridges conceptual data categories to their concrete code entities within the DeepExtract codebase, allowing developers to quickly locate relevant definitions and configuration points.

```mermaid
graph LR
    ConceptClassification["Function Type Flags"] --> CodeFT["deep_extract/constants.py: FT_UNK, FT_GEN, FT_LIB, FT_API, FT_MEM, FT_VTB, FT_SYS"]
    ConceptLimits["Execution & Size Limits"] --> CodeLimits["deep_extract/constants.py: MAX_ASSEMBLY_LINES, DECOMPILATION_TIMEOUT, CACHE_MAX_SIZE"]
    ConceptSentinels["Decompilation Failures"] --> CodeSentinels["deep_extract/constants.py: DECOMPILATION_FAILURE_EXACT, is_decompilation_failure()"]
    ConceptAPIs["API-Set & Security Data"] --> CodeData["deep_extract/data/: apisets.json, dangerous_apis.json"]

    classDef default stroke:#000,fill:none;
```
*Sources: [deep_extract/constants.py:6-80]*

---

## 6.1. constants.py Tunables and Heuristics

The `deep_extract/constants.py` module defines all system-wide magic numbers, thresholds, function classification flags, and fallback error handling sentinels. Centralizing these values prevents hardcoded configurations scattered across analysis passes and ensures consistent behavior between interactive GUI runs and headless automation.

Key areas covered include:
- **Function Type Flags (`FT_*`)**: Integer bitflags like `FT_UNK`, `FT_GEN`, `FT_LIB`, `FT_API`, `FT_MEM`, `FT_VTB`, and `FT_SYS` used across extraction modules to tag function categories [deep_extract/constants.py:6-14]().
- **Analysis and Extraction Limits**: Bounded recursion depths, memory guards such as `MAX_ASSEMBLY_LINES` (900,000 lines), and search ranges [deep_extract/constants.py:19-31]().
- **Decompilation Sentinels and Blacklists**: Error strings (`DECOMPILATION_FAILURE_EXACT`) and module-specific blacklists (`DECOMPILATION_BLACKLIST`) used to skip problematic functions [deep_extract/constants.py:64-115]().

For deep technical specifications, validation scores, and exact threshold values, see [constants.py Tunables and Heuristics](#6.1).

*Sources: [deep_extract/constants.py:1-149]()*

---

## 6.2. Bundled Data and Dependencies

In addition to Python code constants, DeepExtract packages essential JSON datasets and vendored libraries to operate independently of external parsing tools or outdated system libraries.

Key assets include:
- **`apisets.json`**: Maps modern Windows API-Set schema redirects to their concrete DLL targets.
- **`dangerous_apis.json`**: Catalogs high-risk function signatures and dangerous API patterns for security posture evaluations.
- **Vendored Dependencies**: Embedded fallbacks for `pefile`, `peutils`, and `ordlookup` ensuring compatibility across diverse IDA Pro Python environments.

For information on file schemas, lookup mechanisms, and vendored integration, see [Bundled Data and Dependencies](#6.2).

*Sources: [deep_extract/constants.py:1-149]()*

---

