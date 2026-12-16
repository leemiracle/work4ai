<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-ida · page 2 Shellcode Analysis · fetched 2026-11-16 -->

# Shellcode Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/flare/revil_string_decrypt.py](python/flare/revil_string_decrypt.py)
- [python/flare/shellcode_hash_search.py](python/flare/shellcode_hash_search.py)
- [shellcode_hashes/make_sc_hash_db.py](shellcode_hashes/make_sc_hash_db.py)
- [shellcode_hashes/sc_hashes.db](shellcode_hashes/sc_hashes.db)

</details>



The Shellcode Analysis system provides comprehensive tools for identifying and analyzing shellcode patterns, particularly focusing on API function name hashing techniques commonly used in malware. This system consists of two primary components: hash database generation from PE files and hash search capabilities within IDA Pro databases.

The system implements over 50 different hash algorithms commonly observed in shellcode and malware samples, enabling reverse engineers to automatically identify obfuscated API calls and shellcode patterns. For string recovery and analysis tools, see [String Recovery and Analysis](#3).

## System Architecture

The shellcode analysis ecosystem operates through a two-phase workflow: database creation and hash identification.

```mermaid
graph TB
    subgraph "Database Generation Phase"
        PE_FILES["PE Files\n(DLLs, EXEs)"] --> MAKE_SC_HASH_DB["make_sc_hash_db.py\nShellcodeDbCreator"]
        MAKE_SC_HASH_DB --> HASH_ALGORITHMS["50+ Hash Algorithms\nror13AddHash32, crc32, etc."]
        HASH_ALGORITHMS --> SQLITE_DB["sc_hashes.db\nSQLite Database"]
    end
    
    subgraph "Search & Identification Phase"
        IDA_DATABASE["IDA Pro Database"] --> SEARCH_LAUNCHER["SearchLauncher"]
        SQLITE_DB --> DBSTORE["DbStore"]
        SEARCH_LAUNCHER --> SHELLCODE_SEARCHER["ShellcodeHashSearcher"]
        DBSTORE --> SHELLCODE_SEARCHER
        SHELLCODE_SEARCHER --> IDA_ANNOTATIONS["IDA Annotations\nComments & Structures"]
    end
    
    subgraph "User Interface"
        SHELLCODE_WIDGET["ShellcodeWidget\n(PyQt5 GUI)"] --> SEARCH_LAUNCHER
        MANUAL_PROMPTS["Manual Prompts\n(Fallback)"] --> SEARCH_LAUNCHER
    end
```

Sources: [shellcode_hashes/make_sc_hash_db.py:1218-1401](), [python/flare/shellcode_hash_search.py:421-538]()

## Hash Algorithm Implementation

The system implements a comprehensive collection of hash algorithms through dedicated Python functions, each representing patterns observed in real-world shellcode.

```mermaid
graph LR
    subgraph "Hash Function Categories"
        ROTATE_HASH["Rotate-based Hashes\nror13AddHash32\nrol7AddHash32\nror7AddHash32"]
        XOR_HASH["XOR-based Hashes\nrol7XorHash32\nxorRol9Hash32\nshl7Shr19XorHash32"]
        ADD_HASH["Addition-based Hashes\nadd1505Shl5Hash32\nmult21AddHash32\nimul83hAdd"]
        SPECIALIZED["Specialized Hashes\npoisonIvyHash\nfnv1\ncrc32"]
    end
    
    subgraph "Implementation Structure"
        HASH_TYPES["HASH_TYPES List\n(hashName, hashSize, pseudocode)"] --> HASH_FUNCTIONS["Individual Hash Functions"]
        HASH_FUNCTIONS --> SHELLCODE_DB_CREATOR["ShellcodeDbCreator.initHashesDict()"]
    end
    
    ROTATE_HASH --> HASH_FUNCTIONS
    XOR_HASH --> HASH_FUNCTIONS
    ADD_HASH --> HASH_FUNCTIONS
    SPECIALIZED --> HASH_FUNCTIONS
```

Sources: [shellcode_hashes/make_sc_hash_db.py:1160-1211](), [shellcode_hashes/make_sc_hash_db.py:215-1156]()

## Database Schema and Data Flow

The SQLite database stores hash values with their corresponding symbol information using a relational schema optimized for fast lookups.

```mermaid
graph TD
    subgraph "Database Tables"
        SYMBOL_HASHES["symbol_hashes\nhash_key (PK)\nhash_val\nhash_type (FK)\nlib_key (FK)\nsymbol_name"]
        SOURCE_LIBS["source_libs\nlib_key (PK)\nlib_name"]
        HASH_TYPES_TABLE["hash_types\nhash_type (PK)\nhash_size\nhash_name\nhash_code"]
    end
    
    subgraph "Data Processing Flow"
        PE_EXPORTS["PE Export Symbols"] --> HASH_COMPUTATION["Hash Computation\n50+ Algorithms"]
        HASH_COMPUTATION --> DB_INSERTION["Database Insertion\naddSymbolHash()"]
        DB_INSERTION --> SYMBOL_HASHES
    end
    
    subgraph "Query Operations"
        HASH_LOOKUP["Hash Value Lookup"] --> SQL_QUERIES["SQL Queries\nsql_lookup_hash_value\nsql_lookup_hash_type_value"]
        SQL_QUERIES --> SYMBOL_HASH_OBJECTS["SymbolHash Objects"]
    end
    
    SYMBOL_HASHES --> SQL_QUERIES
    SOURCE_LIBS --> SQL_QUERIES
    HASH_TYPES_TABLE --> SQL_QUERIES
```

Sources: [shellcode_hashes/make_sc_hash_db.py:62-85](), [python/flare/shellcode_hash_search.py:72-114]()

## Search Parameter Configuration

The search system provides flexible configuration through the `SearchParams` class, supporting multiple search strategies and output options.

```mermaid
graph TB
    subgraph "Search Types"
        SEARCH_PARAMS["SearchParams"] --> SEARCH_DWORD["searchDwordArray\nScans memory arrays"]
        SEARCH_PARAMS --> SEARCH_PUSH["searchPushArgs\nAnalyzes instruction operands"]
    end
    
    subgraph "Processing Options"
        SEARCH_PARAMS --> CREATE_STRUCT["createStruct\nGenerates IDA structures"]
        SEARCH_PARAMS --> USE_DECOMPILER["useDecompiler\nAnnotates pseudocode"]
        SEARCH_PARAMS --> XOR_PROCESSING["useXORSeed\nXORSeed value"]
    end
    
    subgraph "Analysis Range"
        SEARCH_PARAMS --> START_ADDR["startAddr\nread_selection_start()"]
        SEARCH_PARAMS --> END_ADDR["endAddr\nread_selection_end()"]
        SEARCH_PARAMS --> HASH_TYPES_PARAM["hashTypes\nList of HashType objects"]
    end
```

Sources: [python/flare/shellcode_hash_search.py:215-236]()

## Core Search Implementation

The `ShellcodeHashSearcher` class performs the actual hash identification by analyzing IDA Pro database contents and matching against the hash database.

| Method | Purpose | Search Target |
|--------|---------|---------------|
| `lookForOpArgs()` | Analyze instruction operands | Immediate values in assembly instructions |
| `lookForDwordArray()` | Scan memory arrays | Consecutive DWORD values in memory |
| `addHit()` | Record matches | Hash matches with deduplication |
| `markupLine()` | Apply annotations | IDA comments and decompiler annotations |

Sources: [python/flare/shellcode_hash_search.py:242-416]()

## Integration with IDA Pro

The system integrates deeply with IDA Pro through multiple APIs, providing both programmatic access and user interface components.

```mermaid
graph LR
    subgraph "IDA Integration Points"
        IDA_API["IDA Pro APIs\nget_operand_value()\nget_dword()\nset_cmt()"] --> SEARCHER_METHODS["Searcher Methods\nlookForOpArgs()\nlookForDwordArray()"]
        
        DECOMPILER_API["Decompiler APIs\ndecompile()\nset_user_cmt()"] --> MARKUP_METHODS["Markup Methods\naddDecompilerComment()\nmarkupLine()"]
        
        STRUCT_API["Structure APIs\nadd_struc()\nadd_struc_member()"] --> STRUCT_CREATION["Structure Creation\nmakeStructFromHits()"]
    end
    
    subgraph "Output Generation"
        SEARCHER_METHODS --> HASH_HITS["HashHit Objects"]
        MARKUP_METHODS --> IDA_COMMENTS["IDA Comments"]
        STRUCT_CREATION --> IDA_STRUCTURES["IDA Structures"]
    end
```

Sources: [python/flare/shellcode_hash_search.py:343-416](), [python/flare/shellcode_hash_search.py:324-342]()

---

