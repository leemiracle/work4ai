<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/r2ai · page 6 Knowledge and Context Systems · fetched 2026-11-16 -->

# Knowledge and Context Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [autogen.sh](autogen.sh)
- [prompts/README.md](prompts/README.md)
- [src/meson.build](src/meson.build)
- [src/vdb.c](src/vdb.c)
- [src/vdb_embed.inc.c](src/vdb_embed.inc.c)

</details>



The Knowledge and Context Systems provide mechanisms for enriching LLM interactions with relevant information from external sources, radare2 analysis results, and reusable prompt templates. These systems enable Retrieval-Augmented Generation (RAG), semantic search over documentation, variable substitution from environment and radare2 commands, and structured query templates.

**Scope**: This document covers the vector database (`RVdb`) for RAG, the TF-IDF embedding system, prompt template parsing (`.r2ai.txt`/`.r2ai.md` files), variable substitution mechanisms, and how these components integrate into the LLM request pipeline. For information on how contexts are used during auto mode tool execution, see [Auto Mode and ReAct Agent](#3.3). For LLM provider integration details, see [LLM Integration Layer](#5).

## System Architecture

The knowledge systems operate in three layers: data ingestion/storage, context retrieval, and prompt assembly. The vector database provides semantic search capabilities, prompt templates offer reusable query patterns, and the assembly layer combines these with runtime radare2 state.

### High-Level Knowledge Flow

```mermaid
graph TD
    subgraph "Data Sources"
        CtxFiles["Context Files<br/>r2ai.data.path/*.txt"]
        PromptFiles["Prompt Templates<br/>prompts/*.r2ai.txt<br/>prompts/*.r2ai.md"]
        R2State["radare2 State<br/>Commands: pdc, afl, etc"]
        EnvVars["Environment Variables<br/>${VAR}"]
    end
    
    subgraph "Storage Layer"
        RVdb["RVdb<br/>Vector Database"]
        PromptCache["R2AIPrompt<br/>Parsed Templates"]
    end
    
    subgraph "Processing Layer"
        EmbedFunc["compute_embedding()<br/>TF-IDF Vectorization"]
        KDTree["KD-Tree Index<br/>kd_insert_recursive()"]
        PromptParser["parse_prompt_file()<br/>Metadata Extraction"]
        VarReplace["replace_vars()<br/>$(cmd) ${VAR}"]
    end
    
    subgraph "Retrieval Layer"
        KNN["r_vdb_query()<br/>K-Nearest Neighbors"]
        CmdExec["run_commands()<br/>r_core_cmd_str()"]
        PromptLookup["r2ai_cmd_q()<br/>Template Discovery"]
    end
    
    subgraph "Assembly Layer"
        MsgBuilder["r2ai_msgs_add()<br/>Context Injection"]
        FinalPrompt["Final LLM Prompt"]
    end
    
    CtxFiles --> EmbedFunc
    EmbedFunc --> KDTree
    KDTree --> RVdb
    
    PromptFiles --> PromptParser
    PromptParser --> PromptCache
    
    RVdb --> KNN
    KNN --> MsgBuilder
    
    PromptCache --> VarReplace
    VarReplace --> CmdExec
    CmdExec --> R2State
    
    PromptCache --> PromptLookup
    PromptLookup --> MsgBuilder
    
    R2State --> MsgBuilder
    EnvVars --> VarReplace
    
    MsgBuilder --> FinalPrompt
```

Sources: [src/vdb.c:1-255](), [src/query.c:1-346](), [src/llm.c:96-122]()

## Vector Database (RVdb)

The vector database enables semantic search over text documents using TF-IDF embeddings and KD-tree spatial indexing. It supports RAG by injecting relevant context snippets into user queries based on semantic similarity. For details, see [Vector Database and RAG](#6.1).

### Data Structures

| Structure | File | Purpose |
|-----------|------|---------|
| `RVdb` | [src/r2ai.h:0-0]() | Main database container with dimension, root node, token list |
| `Vector` | [src/vdb.c:5-10]() | Fixed-dimension float array representing embeddings |
| `KDNode` | [src/vdb.c:38-48]() | KD-tree node with point, text, split dimension, children |
| `RVdbToken` | [src/vdb_embed.inc.c:8-13]() | Global token frequency tracking for TF-IDF |
| `RVdbResultSet` | [src/vdb.c:112-118]() | K-NN search results with nodes and distances |

### Vector Database Architecture

```mermaid
graph LR
    subgraph "RVdb Structure"
        RVdb_Main["RVdb<br/>dimension: int<br/>size: int<br/>total_docs: int"]
        TokenList["tokens: RList*<br/>Global DF Stats"]
        RootNode["root: KDNode*<br/>KD-Tree Entry"]
    end
    
    subgraph "KDNode Tree"
        Node1["KDNode<br/>point: Vector<br/>text: char*<br/>split_dim: int"]
        Node2["KDNode<br/>left"]
        Node3["KDNode<br/>right"]
    end
    
    subgraph "Token Statistics"
        Token1["RVdbToken<br/>token: 'function'<br/>count: 15<br/>df: 8.0"]
        Token2["RVdbToken<br/>token: 'analysis'<br/>count: 22<br/>df: 12.0"]
    end
    
    RVdb_Main --> TokenList
    RVdb_Main --> RootNode
    RootNode --> Node1
    Node1 --> Node2
    Node1 --> Node3
    TokenList --> Token1
    TokenList --> Token2
```

Sources: [src/vdb.c:64-77](), [src/vdb_embed.inc.c:8-24]()

### Embedding Computation (TF-IDF)

The `compute_embedding` function implements a TF-IDF (Term Frequency-Inverse Document Frequency) vectorization scheme that converts text into fixed-dimension embeddings. The implementation uses hash-based bucketing to map tokens to vector dimensions.

**Algorithm Overview**:

1. **Tokenization**: Split text by whitespace, normalize to lowercase, remove non-alphanumeric characters ([src/vdb_embed.inc.c:85-112]())
2. **Local Frequency**: Count token occurrences within the current document ([src/vdb_embed.inc.c:93-112]())
3. **Global Frequency Update**: Increment document frequency for each unique token ([src/vdb_embed.inc.c:116-130]())
4. **TF-IDF Calculation**: `weight = (1 + log(tf)) * (log((N+1)/(df+1)) + 1)` ([src/vdb_embed.inc.c:135-142]())
5. **Hash Bucketing**: `index = hash(token) % dimension` ([src/vdb_embed.inc.c:144-147]())
6. **L2 Normalization**: Normalize vector to unit length ([src/vdb_embed.inc.c:153-164]())

Sources: [src/vdb_embed.inc.c:77-172]()

## Prompt Template System

The prompt template system provides reusable query patterns stored as files with metadata and variable substitution. Templates support two formats: `.r2ai.txt` (key-value pairs) and `.r2ai.md` (YAML frontmatter with markdown). For details, see [Prompt Template System](#6.2).

### Template File Formats

#### .r2ai.txt Format

Key-value pairs separated by colons, supporting commands and prompt text ([prompts/README.md:7-21]()):

- `Title`: The title of the prompt (required)
- `Command` or `Commands`: r2 commands to execute before sending the prompt
- `Prompt` or `Query`: The main prompt text sent to the LLM
- `If-Empty`: Alternative prompt if the command output is empty

#### .r2ai.md Format

YAML frontmatter delimited by `---`, followed by markdown content. It supports fields like `title`, `description`, `author`, `command`, `model`, and `provider`.

Sources: [prompts/README.md:1-43](), [src/query.c:30-113]()

### Variable Substitution

The `replace_vars` function supports two substitution patterns ([prompts/README.md:22-28]()):

- **Environment Variables**: `${VAR}` is replaced with the value of the environment variable `VAR`.
- **radare2 Commands**: `$(cmd)` is replaced with the output of the radare2 command `cmd`.

```mermaid
flowchart LR
    Input["Input Text<br/>'$(-e r2ai.lang)'"]
    Scan["Scan for $ { ( }"]
    
    EnvVar["Environment Variable<br/>${VAR}"]
    GetEnv["getenv(VAR)"]
    
    R2Cmd["radare2 Command<br/>$(cmd)"]
    ExecCmd["r_core_cmd_str(core, cmd)"]
    Trim["r_str_trim(output)"]
    
    Output["Substituted Text"]
    
    Input --> Scan
    Scan --> EnvVar
    Scan --> R2Cmd
    
    EnvVar --> GetEnv
    GetEnv --> Output
    
    R2Cmd --> ExecCmd
    ExecCmd --> Trim
    Trim --> Output
```

Sources: [src/query.c:141-184](), [prompts/README.md:22-28]()

## Context Assembly and Prompt Engineering

Context assembly combines multiple information sources into a coherent prompt for the LLM. This happens at various points in the request lifecycle. For details, see [Context Assembly and Prompt Engineering](#6.3).

### Message Construction

```mermaid
flowchart TD
    Start["LLM Call Initiated"]
    
    subgraph "RAG Context"
        CheckRAG{"r2ai.data<br/>enabled?"}
        QueryVDB["r_vdb_query(db, input, K)"]
        BuildCtx["Format: '## Query\\n{input}\\n## Context\\n- {doc1}\\n- {doc2}'"]
        AddCtxMsg["r2ai_msgs_add(messages, context_msg)"]
    end
    
    subgraph "Prompt Template"
        CheckTemplate{"Using r2ai -q?"}
        ParseTemplate["parse_prompt_file(path)"]
        ExecCommands["run_commands(prompt->command)"]
        ReplaceVars["replace_vars(prompt->prompt)"]
        CombineTemplate["Combine replaced_prompt + cmd_output"]
    end
    
    subgraph "System Prompt"
        SysPrompt["r2ai.system config"]
        SetSysMsg["args.system_prompt"]
    end
    
    subgraph "User Message"
        UserInput["Original user input"]
        AddUserMsg["r2ai_msgs_add(messages, user_msg)"]
    end
    
    subgraph "Final Assembly"
        Assemble["R2AIArgs{<br/>  .messages = all_messages,<br/>  .system_prompt = sys,<br/>  .input = user_input<br/>}"]
        Send["Send to r2ai_llmcall()"]
    end
    
    Start --> CheckRAG
    Start --> CheckTemplate
    Start --> SysPrompt
    
    CheckRAG -->|yes| QueryVDB
    QueryVDB --> BuildCtx
    BuildCtx --> AddCtxMsg
    
    CheckRAG -->|no| UserInput
    AddCtxMsg --> UserInput
    
    CheckTemplate -->|yes| ParseTemplate
    ParseTemplate --> ExecCommands
    ExecCommands --> ReplaceVars
    ReplaceVars --> CombineTemplate
    CombineTemplate --> UserInput
    
    CheckTemplate -->|no| UserInput
    
    SysPrompt --> SetSysMsg
    SetSysMsg --> Assemble
    
    UserInput --> AddUserMsg
    AddUserMsg --> Assemble
    
    Assemble --> Send
```

Sources: [src/llm.c:33-151](), [src/query.c:186-346](), [src/messages.c:1-100]()

### RAG Integration

When `r2ai.data` is enabled, the system automatically performs RAG during LLM calls by querying the `RVdb` and injecting context snippets ([src/llm.c:98-122]()). If the database is not initialized, `r2ai_refresh_embeddings` is called to populate it from the directory specified in `r2ai.data.path` ([src/llm.c:327-364]()).

Sources: [src/llm.c:98-122](), [src/llm.c:327-364](), [src/vdb.c:96-109]()

---

