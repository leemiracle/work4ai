<!-- source: DeepWiki mcp.deepwiki.com · repo bethington/ghidra-mcp · page 4 Cross-Binary Documentation Propagation · fetched 2026-11-16 -->

# Cross-Binary Documentation Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fun-doc/README.md](fun-doc/README.md)
- [fun-doc/storage/__init__.py](fun-doc/storage/__init__.py)
- [ghidra_scripts/BSimBulkQuery.java](ghidra_scripts/BSimBulkQuery.java)
- [ghidra_scripts/BSimIngestProgram.java](ghidra_scripts/BSimIngestProgram.java)
- [ghidra_scripts/BSimQueryAndPropagate.java](ghidra_scripts/BSimQueryAndPropagate.java)
- [ghidra_scripts/BSimTestConnection.java](ghidra_scripts/BSimTestConnection.java)
- [src/main/java/com/xebyte/core/AnalysisService.java](src/main/java/com/xebyte/core/AnalysisService.java)
- [src/main/java/com/xebyte/core/CommentService.java](src/main/java/com/xebyte/core/CommentService.java)
- [src/main/java/com/xebyte/core/DataTypeService.java](src/main/java/com/xebyte/core/DataTypeService.java)
- [src/main/java/com/xebyte/core/DocumentationHashService.java](src/main/java/com/xebyte/core/DocumentationHashService.java)
- [src/main/java/com/xebyte/core/FunctionService.java](src/main/java/com/xebyte/core/FunctionService.java)
- [src/main/java/com/xebyte/core/ListingService.java](src/main/java/com/xebyte/core/ListingService.java)
- [src/main/java/com/xebyte/core/MalwareSecurityService.java](src/main/java/com/xebyte/core/MalwareSecurityService.java)
- [src/main/java/com/xebyte/core/ProgramScriptService.java](src/main/java/com/xebyte/core/ProgramScriptService.java)
- [src/main/java/com/xebyte/core/SymbolLabelService.java](src/main/java/com/xebyte/core/SymbolLabelService.java)
- [src/main/java/com/xebyte/core/XrefCallGraphService.java](src/main/java/com/xebyte/core/XrefCallGraphService.java)

</details>



## Purpose and Scope

Cross-Binary Documentation Propagation is a hash-based system that enables automatic transfer of function documentation across different versions or builds of the same binary. When a function's implementation remains identical but its address changes (common in software updates), this system uses normalized opcode hashing to match and propagate documentation from well-documented binaries to undocumented ones.

This page covers the high-level system architecture, workflow, and API integration. For detailed information about the index file structure and hash algorithm, see [Function Hash Index](#4.1). For implementation details of the Ghidra scripts, see [BuildHashIndex and PropagateFromIndex Scripts](#4.2).

**Key Capabilities:**
- Position-independent function matching across binaries with different base addresses [src/main/java/com/xebyte/core/DocumentationHashService.java:55-63]().
- Propagation of function names, plate comments, signatures, and data types [src/main/java/com/xebyte/core/DocumentationHashService.java:26-30]().
- Persistent storage of documentation in SQL backends (SQLite/Postgres) via the `fun-doc` storage layer [fun-doc/storage/__init__.py:1-11]().
- Support for custom data types (structs, unions, enums) [src/main/java/com/xebyte/core/DataTypeService.java:32-33]().
- Completeness scoring to guide documentation priorities [src/main/java/com/xebyte/core/AnalysisService.java:47-49]().

**Sources:** [src/main/java/com/xebyte/core/DocumentationHashService.java:25-62](), [src/main/java/com/xebyte/core/AnalysisService.java:42-48](), [fun-doc/storage/__init__.py:1-29]()

---

## System Architecture

The cross-binary propagation system operates through a persistent index or SQL database that maps normalized function hashes to documentation metadata. The system consists of three layers: Ghidra scripts for index management, REST API endpoints for programmatic access via `DocumentationHashService`, and the `fun-doc` external storage layer for large-scale knowledge retention.

```mermaid
graph TB
    subgraph "Natural Language Space (AI/User)"
        [AI_Worker] -- "apply_function_documentation" --> [MCP_Bridge]
        [User_Script] -- "PropagateFromIndex" --> [Ghidra_Java]
    end

    subgraph "Code Entity Space (GhidraMCP Java Core)"
        [Ghidra_Java] --> [DocumentationHashService]
        [DocumentationHashService] -- "computeNormalizedFunctionHash" --> [Listing_Model]
        [DocumentationHashService] -- "apply" --> [FunctionService]
        [DocumentationHashService] -- "apply" --> [CommentService]
    end
    
    subgraph "Storage Layer (fun-doc / SQL)"
        [Repository_py] -- "SQLAlchemy" --> [SQL_DB]
        [SQL_DB] -- "knowledge_schema.sql" --> [Function_Knowledge]
    end
    
    [DocumentationHashService] -. "JSON Export" .-> [Function_Knowledge]
```

**Key Components:**
- `DocumentationHashService`: The core Java service responsible for computing hashes and serializing/deserializing documentation [src/main/java/com/xebyte/core/DocumentationHashService.java:29-41]().
- `AnalysisService`: Provides function classification (thunk, leaf, wrapper, worker) to filter which functions are suitable for propagation [src/main/java/com/xebyte/core/AnalysisService.java:112-116]().
- `Repository`: The Python storage abstraction in `fun-doc` that manages the SQL backend (SQLite or Postgres) for persistent cross-binary state [fun-doc/storage/repository.py:1-20]().

**Sources:** [src/main/java/com/xebyte/core/DocumentationHashService.java:29-108](), [fun-doc/storage/__init__.py:1-29](), [src/main/java/com/xebyte/core/AnalysisService.java:112-151]()

---

## Hash Normalization Algorithm

The hash computation normalizes function opcodes to enable position-independent matching. The algorithm, implemented in `computeNormalizedFunctionHash`, converts absolute addresses into relative references and replaces variable data with placeholders.

```mermaid
graph LR
    subgraph "Ghidra Code Entities"
        [Instruction] -- "getMnemonicString" --> [Mnemonic]
        [Instruction] -- "getOperandReferences" --> [Refs]
    end
    
    subgraph "Normalization Logic (DocumentationHashService)"
        [Refs] -- "Internal?" --> [REL_Offset]
        [Refs] -- "External Call?" --> [CALL_EXT]
        [Refs] -- "External Data?" --> [DATA_EXT]
    end
    
    subgraph "Final Output"
        [Mnemonic] --> [NormalizedString]
        [REL_Offset] --> [NormalizedString]
        [CALL_EXT] --> [NormalizedString]
        [DATA_EXT] --> [NormalizedString]
        [NormalizedString] -- "MessageDigest SHA-256" --> [FinalHash]
    end
```

**Normalization Rules:**

| Address Type | Detection Logic | Normalized Form |
|--------------|-----------------|-----------------|
| Internal Jump | `functionBody.contains(targetAddr)` | `REL+offset` [src/main/java/com/xebyte/core/DocumentationHashService.java:145-148]() |
| External Call | `refType.isCall()` | `CALL_EXT` [src/main/java/com/xebyte/core/DocumentationHashService.java:152-155]() |
| External Data | `refType.isData()` | `DATA_EXT` [src/main/java/com/xebyte/core/DocumentationHashService.java:152-155]() |
| Register | `OperandType.REGISTER` | Preserved (e.g., `EAX`) [src/main/java/com/xebyte/core/DocumentationHashService.java:59-60]() |

**Sources:** [src/main/java/com/xebyte/core/DocumentationHashService.java:115-156](), [src/main/java/com/xebyte/core/DocumentationHashService.java:64-72]()

---

## Index Building and Propagation Workflow

The propagation system relies on the `DocumentationHashService` to export documentation from source binaries and apply it to targets.

### Exporting Documentation
The service extracts function names, signatures (parameters, return types), and comments (plate, pre, post, EOL). It identifies if a function has a custom name (not auto-generated) before indexing [src/main/java/com/xebyte/core/DocumentationHashService.java:92-100]().

### Applying Documentation
When applying documentation, the system uses a transaction-guaranteed process:
1. **Name Application**: Updates the function name via `SymbolLabelService` or `FunctionService` [src/main/java/com/xebyte/core/SymbolLabelService.java:89-101]().
2. **Comment Application**: Sets plate and decompiler comments via `CommentService` [src/main/java/com/xebyte/core/CommentService.java:49-52]().
3. **Signature Application**: Updates calling conventions and prototypes [src/main/java/com/xebyte/core/FunctionService.java:45-47]().
4. **Data Type Resolution**: Uses `DataTypeService` to ensure custom structures or enums exist in the target program [src/main/java/com/xebyte/core/DataTypeService.java:93-107]().

**Sources:** [src/main/java/com/xebyte/core/DocumentationHashService.java:30-42](), [src/main/java/com/xebyte/core/FunctionService.java:44-50](), [src/main/java/com/xebyte/core/CommentService.java:19-22]()

---

## REST API and MCP Tools

The `DocumentationHashService` exposes several endpoints as MCP tools for automated workflows.

| MCP Tool | Path | Description |
|----------|------|-------------|
| `get_function_hash` | `/get_function_hash` | Computes the normalized opcode hash for a function [src/main/java/com/xebyte/core/DocumentationHashService.java:64-72](). |
| `list_methods` | `/list_methods` | Lists function names to identify candidates for hashing [src/main/java/com/xebyte/core/ListingService.java:33-37](). |
| `get_comment` | `/get_comment` | Retrieves listing comments at any address [src/main/java/com/xebyte/core/CommentService.java:118-123](). |
| `run_auto_analysis` | (internal) | Persists changes after propagation by marking programs as analyzed [src/main/java/com/xebyte/core/ProgramScriptService.java:109-135](). |

**Sources:** [src/main/java/com/xebyte/core/DocumentationHashService.java:64-104](), [src/main/java/com/xebyte/core/ListingService.java:31-45](), [src/main/java/com/xebyte/core/ProgramScriptService.java:109-141]()

---

## Completeness Scoring System

To ensure the "best" documentation is propagated, the system calculates a completeness score. This guides `fun-doc` workers and propagation scripts to prioritize high-impact functions.

| Documentation Aspect | Points (Approx) |
|----------------------|-----------------|
| Custom Function Name | +30 |
| Plate Comment        | +30 |
| Custom Return Type   | +15 |
| Named Parameters     | +15 |
| Typed Parameters     | +10 |

The `AnalysisService` provides function classification (e.g., "leaf", "thunk", "worker") to help determine the ROI of documenting a specific function [src/main/java/com/xebyte/core/AnalysisService.java:112-151]().

**Sources:** [src/main/java/com/xebyte/core/AnalysisService.java:112-151](), [fun-doc/README.md:7-9]()

---

## Data Type Propagation

Custom data types are serialized into the index and recreated in target programs. The `DataTypeService` handles the resolution and creation of these types, ensuring that function signatures remain fully typed after propagation.

```mermaid
graph TB
    subgraph "DataTypeService Logic"
        [list_data_types] -- "Check Existence" --> [getCategoryName]
        [DataTypeManager] -- "dtm.getAllDataTypes" --> [Existing_Types]
    end
    
    subgraph "Target Program State"
        [Existing_Types] -- "Missing?" --> [Create_New_Type]
        [Create_New_Type] -- "apply_data_type" --> [Listing_Model]
    end
```

**Sources:** [src/main/java/com/xebyte/core/DataTypeService.java:93-132](), [src/main/java/com/xebyte/core/DataTypeService.java:159-164]()

---

