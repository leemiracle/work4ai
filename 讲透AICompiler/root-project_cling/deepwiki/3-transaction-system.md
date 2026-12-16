<!-- source: DeepWiki mcp.deepwiki.com · repo root-project/cling · page 3 Transaction System · fetched 2026-11-17 -->

# Transaction System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cling/Interpreter/Transaction.h](include/cling/Interpreter/Transaction.h)
- [lib/Interpreter/ASTTransformer.cpp](lib/Interpreter/ASTTransformer.cpp)
- [lib/Interpreter/ASTTransformer.h](lib/Interpreter/ASTTransformer.h)
- [lib/Interpreter/CheckEmptyTransactionTransformer.cpp](lib/Interpreter/CheckEmptyTransactionTransformer.cpp)
- [lib/Interpreter/CheckEmptyTransactionTransformer.h](lib/Interpreter/CheckEmptyTransactionTransformer.h)
- [lib/Interpreter/DeclCollector.cpp](lib/Interpreter/DeclCollector.cpp)
- [lib/Interpreter/DeclCollector.h](lib/Interpreter/DeclCollector.h)
- [lib/Interpreter/Transaction.cpp](lib/Interpreter/Transaction.cpp)
- [lib/Interpreter/TransactionPool.h](lib/Interpreter/TransactionPool.h)
- [test/CodeUnloading/TransactionPool.C](test/CodeUnloading/TransactionPool.C)

</details>



The transaction system is Cling's fundamental mechanism for organizing incremental C++ input into manageable units of work. Each transaction represents a discrete batch of declarations, macros, and code that can be parsed, transformed, compiled, and potentially unloaded as a cohesive unit. Transactions enable Cling's interactive capabilities by tracking what was added when, allowing code to be rolled back or unloaded during experimentation.

For information about the AST transformation pipeline that operates on transactions, see [AST Transformation System](#3.1). For details on dynamic symbol resolution within transactions, see [Dynamic Lookup System](#3.2).

## Transaction Class Overview

The `Transaction` class ([include/cling/Interpreter/Transaction.h:54-541]()) serves as a container for all declarations, macros, and metadata associated with a single unit of parsed input. It maintains both the AST-level declarations and the generated LLVM IR module, providing a complete snapshot of incrementally added code.

**Core responsibilities:**
- Store declarations collected during parsing via `DeclGroupRef` containers
- Track transaction state through a well-defined state machine
- Maintain compilation options specific to this unit of code
- Support nesting for hierarchical code organization
- Enable code unloading by retaining module information
- Provide iteration over declarations, macros, and nested transactions

Sources: [include/cling/Interpreter/Transaction.h:45-53](), [lib/Interpreter/Transaction.cpp:28-51]()

## Transaction State Machine

Transactions progress through a well-defined lifecycle with five possible states, each representing a distinct phase of processing.

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> kCollecting: Transaction created
    
    kCollecting --> kCompleted: endTransaction()
    kCollecting --> kRolledBack: Parse error
    
    kCompleted --> kCommitted: Code generation succeeds
    kCompleted --> kRolledBackWithErrors: Transformation fails
    
    kCommitted --> [*]: Transaction complete
    kRolledBack --> [*]: Transaction aborted
    kRolledBackWithErrors --> [*]: Transaction aborted with errors
    
    note right of kCollecting
        Declarations being appended
        State: m_State = 0
    end note
    
    note right of kCompleted
        Parsing complete
        Ready for transformation
        State: m_State = 1
    end note
    
    note right of kCommitted
        Code generated and loaded
        Executable in memory
        State: m_State = 4
    end note
```

**State definitions** ([include/cling/Interpreter/Transaction.h:207-214]()):

| State | Value | Description |
|-------|-------|-------------|
| `kCollecting` | 0 | Transaction is actively collecting declarations from the parser |
| `kCompleted` | 1 | Parsing finished; declarations ready for transformation |
| `kRolledBack` | 2 | Transaction aborted cleanly without errors |
| `kRolledBackWithErrors` | 3 | Transaction aborted due to compilation errors |
| `kCommitted` | 4 | Code successfully generated, compiled, and loaded into memory |

The state field is stored compactly as a 3-bit unsigned integer ([include/cling/Interpreter/Transaction.h:138]()).

Sources: [include/cling/Interpreter/Transaction.h:207-214](), [lib/Interpreter/Transaction.cpp:41](), [lib/Interpreter/Transaction.cpp:345-353]()

## Transaction Structure

### Core Data Members

```mermaid
classDiagram
    class Transaction {
        -DeclQueue m_DeclQueue
        -DeclQueue m_DeserializedDeclQueue
        -unique_ptr~NestedTransactions~ m_NestedTransactions
        -Transaction* m_Parent
        -unsigned m_State : 3
        -unsigned m_IssuedDiags : 2
        -bool m_Unloading : 1
        -CompilationOptions m_Opts
        -NamespaceDecl* m_DefinitionShadowNS
        -unique_ptr~Module~ m_Module
        -Module* m_CompiledModule
        -IncrementalExecutor* m_Exe
        -FunctionDecl* m_WrapperFD
        -Transaction* m_Next
        -Sema& m_Sema
        -MacroDirectiveInfoQueue m_MacroDirectiveInfoQueue
        -FileID m_BufferFID
        +append(DelayCallInfo)
        +getState() State
        +setState(State)
        +getModule() Module*
        +getWrapperFD() FunctionDecl*
    }
    
    class DelayCallInfo {
        +DeclGroupRef m_DGR
        +ConsumerCallInfo m_Call
        +print()
        +dump()
    }
    
    class MacroDirectiveInfo {
        +IdentifierInfo* m_II
        +MacroDirective* m_MD
        +print()
        +dump()
    }
    
    Transaction "1" *-- "0..*" DelayCallInfo : m_DeclQueue
    Transaction "1" *-- "0..*" MacroDirectiveInfo : m_MacroDirectiveInfoQueue
    Transaction "1" o-- "0..*" Transaction : m_NestedTransactions
    Transaction "0..1" --> "0..1" Transaction : m_Parent
    Transaction --> "1" Sema : m_Sema
```

**Declaration queues** ([include/cling/Interpreter/Transaction.h:116-128]()):
- `m_DeclQueue`: Primary declarations from direct parsing
- `m_DeserializedDeclQueue`: Declarations loaded from PCH/PCM files

Each entry is a `DelayCallInfo` structure ([include/cling/Interpreter/Transaction.h:72-88]()) that records not just the declaration but also which Clang consumer callback (`ConsumerCallInfo`) originally produced it (e.g., `kCCIHandleTopLevelDecl`, `kCCIHandleVTable`). This preserves the exact sequence of Clang's internal processing.

**Module and execution state** ([include/cling/Interpreter/Transaction.h:156-172]()):
- `m_Module`: Unique pointer to the LLVM IR module generated for this transaction
- `m_CompiledModule`: Raw pointer used for ORCv2 unloading compatibility
- `m_Exe`: Pointer to `IncrementalExecutor` for code unloading operations
- `m_WrapperFD`: The wrapper function declaration if one exists

**Compilation metadata**:
- `m_Opts`: `CompilationOptions` controlling transformers and code generation
- `m_IssuedDiags`: Tracks whether errors or warnings occurred (2 bits)
- `m_BufferFID`: Source file ID for the input buffer that started this transaction

Sources: [include/cling/Interpreter/Transaction.h:113-198](), [lib/Interpreter/Transaction.cpp:38-51]()

### Nested Transactions

Transactions support hierarchical nesting, allowing child transactions to be created within a parent transaction. This structure reflects nested scopes or includes processed during parsing.

```mermaid
graph TB
    ParentTx["Transaction (Parent)<br/>m_Parent = nullptr"]
    NestedTx1["Transaction (Nested 1)<br/>m_Parent = Parent"]
    NestedTx2["Transaction (Nested 2)<br/>m_Parent = Parent"]
    Marker1["DelayCallInfo<br/>m_DGR = null<br/>m_Call = kCCINone"]
    Marker2["DelayCallInfo<br/>m_DGR = null<br/>m_Call = kCCINone"]
    
    ParentTx --> Marker1
    ParentTx --> Marker2
    Marker1 -.marks start of.-> NestedTx1
    Marker2 -.marks start of.-> NestedTx2
    
    ParentTx -- "m_NestedTransactions[0]" --> NestedTx1
    ParentTx -- "m_NestedTransactions[1]" --> NestedTx2
```

When a nested transaction is added ([lib/Interpreter/Transaction.cpp:97-109]()), a marker with null `DeclGroupRef` is inserted into the parent's declaration queue to indicate where the nested transaction begins. The `removeNestedTransaction()` method ([lib/Interpreter/Transaction.cpp:111-134]()) removes both the nested transaction and its corresponding marker.

Sources: [lib/Interpreter/Transaction.cpp:97-134](), [include/cling/Interpreter/Transaction.h:421-437]()

## Declaration Collection

The `DeclCollector` class ([lib/Interpreter/DeclCollector.h:43-116]()) acts as the bridge between Clang's AST parsing infrastructure and Cling's transaction system. It implements `clang::ASTConsumer` and intercepts all declarations produced by the parser, appending them to the current transaction.

### DeclCollector Architecture

```mermaid
graph LR
    ClangParser["Clang Parser<br/>clang::Parser"]
    ClangSema["Clang Sema<br/>clang::Sema"]
    DeclCollector["DeclCollector<br/>ASTConsumer"]
    Transaction["Transaction<br/>m_CurTransaction"]
    Transformers["AST Transformers<br/>m_TransactionTransformers"]
    CodeGen["Code Generator<br/>m_Consumer"]
    
    ClangParser --> ClangSema
    ClangSema --> DeclCollector
    DeclCollector --> Transaction
    DeclCollector --> Transformers
    DeclCollector --> CodeGen
    
    DeclCollector -- "append(DelayCallInfo)" --> Transaction
    Transformers -- "Transform(Decl*)" --> DeclCollector
```

**Key methods** ([lib/Interpreter/DeclCollector.h:96-104]()):
- `HandleTopLevelDecl(DeclGroupRef)`: Receives top-level declarations
- `HandleInterestingDecl(DeclGroupRef)`: Receives declarations of special interest
- `HandleTagDeclDefinition(TagDecl*)`: Receives complete struct/class definitions
- `HandleVTable(CXXRecordDecl*)`: Receives vtable generation requests
- `HandleCXXImplicitFunctionInstantiation(FunctionDecl*)`: Receives template instantiations
- `HandleCXXStaticMemberVarInstantiation(VarDecl*)`: Receives static member instantiations
- `CompleteTentativeDefinition(VarDecl*)`: Receives tentative definition completions

Each callback creates a `DelayCallInfo` with the appropriate `ConsumerCallInfo` tag and appends it to the current transaction.

Sources: [lib/Interpreter/DeclCollector.h:43-116](), [lib/Interpreter/DeclCollector.cpp:191-332]()

### DelayCallInfo Structure

The `DelayCallInfo` structure ([include/cling/Interpreter/Transaction.h:72-88]()) captures both the declaration content and its processing context:

```cpp
struct DelayCallInfo {
  clang::DeclGroupRef m_DGR;     // The declaration(s)
  ConsumerCallInfo m_Call;        // How it was received
};
```

**ConsumerCallInfo enumeration** ([include/cling/Interpreter/Transaction.h:56-66]()):

| Value | Callback Origin |
|-------|----------------|
| `kCCINone` | Marker for nested transaction boundaries |
| `kCCIHandleTopLevelDecl` | Standard top-level declaration |
| `kCCIHandleInterestingDecl` | Declaration flagged as interesting by Sema |
| `kCCIHandleTagDeclDefinition` | Complete tag (struct/class/enum) definition |
| `kCCIHandleVTable` | Virtual table generation request |
| `kCCIHandleCXXImplicitFunctionInstantiation` | Template function instantiation |
| `kCCIHandleCXXStaticMemberVarInstantiation` | Static member variable instantiation |
| `kCCICompleteTentativeDefinition` | Tentative definition (C language feature) |

This information allows Cling to replay the exact sequence of events if needed, maintaining compatibility with Clang's internal processing order.

Sources: [include/cling/Interpreter/Transaction.h:56-88](), [lib/Interpreter/Transaction.cpp:246-287]()

### Macro Collection

Macros are collected separately through a `PPCallbacks` adapter ([lib/Interpreter/DeclCollector.cpp:76-104]()). The `PPAdapter` class intercepts `MacroDefined` and `MacroUndefined` callbacks and stores them as `MacroDirectiveInfo` structures in the transaction.

```mermaid
sequenceDiagram
    participant PP as Preprocessor
    participant Adapter as DeclCollector::PPAdapter
    participant Tx as Transaction
    
    PP->>Adapter: MacroDefined(Token, MacroDirective)
    Adapter->>Tx: append(MacroDirectiveInfo)
    
    PP->>Adapter: MacroUndefined(Token, MacroDirective)
    Adapter->>Tx: append(MacroDirectiveInfo)
```

The `MacroDirectiveInfo` structure ([include/cling/Interpreter/Transaction.h:95-111]()) stores both the `IdentifierInfo` (macro name) and the `MacroDirective` (definition) to enable unloading:

```cpp
struct MacroDirectiveInfo {
  clang::IdentifierInfo* m_II;
  const clang::MacroDirective* m_MD;
};
```

Sources: [lib/Interpreter/DeclCollector.cpp:76-104](), [include/cling/Interpreter/Transaction.h:95-111](), [lib/Interpreter/Transaction.cpp:207-233]()

## Transaction Lifecycle Operations

### Creation and Initialization

Transactions are created by `IncrementalParser` through the `TransactionPool` (see next section). Upon construction ([lib/Interpreter/Transaction.cpp:28-36]()), the `Initialize()` method ([lib/Interpreter/Transaction.cpp:38-51]()) resets all members to their default state.

### Appending Declarations

The `append()` family of methods adds content to a transaction:

```cpp
// Append with full DelayCallInfo
void append(DelayCallInfo DCI);

// Convenience: wrap DeclGroupRef with kCCIHandleTopLevelDecl
void append(clang::DeclGroupRef DGR);

// Convenience: wrap single Decl
void append(clang::Decl* D);

// Force append even if transaction completed
void forceAppend(DelayCallInfo DCI);
```

The standard `append()` asserts that the transaction is in `kCollecting` state ([lib/Interpreter/Transaction.cpp:136-141]()). The `forceAppend()` variant ([lib/Interpreter/Transaction.cpp:143-193]()) allows adding declarations to completed transactions, used by transformers that inject additional declarations.

**Deserialized declarations** are segregated into `m_DeserializedDeclQueue` ([lib/Interpreter/Transaction.cpp:189-192]()). The `comesFromASTReader()` method ([lib/Interpreter/Transaction.cpp:389-416]()) determines if a declaration originated from a PCH/PCM file, considering both `isFromASTFile()` and module compilation contexts.

Sources: [lib/Interpreter/Transaction.cpp:136-204](), [lib/Interpreter/Transaction.cpp:389-416]()

### Transaction Completion

When `IncrementalParser::endTransaction()` is called, the transaction transitions from `kCollecting` to `kCompleted`. At this point:
1. No more declarations can be appended via standard `append()`
2. The declaration queue is finalized
3. AST transformers can begin processing
4. Nested transactions must be committed or rolled back

### Commit and Rollback

**Commit** ([include/cling/Interpreter/Transaction.h:212]()): Transitions the transaction to `kCommitted` state after successful code generation. The generated `llvm::Module` is stored in `m_Module`, and the `m_CompiledModule` pointer is set for unloading support.

**Rollback**: Transitions to either `kRolledBack` or `kRolledBackWithErrors`. This can occur due to:
- Parse errors during `kCollecting`
- Transformation failures during `kCompleted`
- Explicit undo requests (`.undo` meta-command)

Nested transactions must reach `kCommitted` or rolled back state before their parent can be finalized ([lib/Interpreter/Transaction.cpp:56-62]()).

Sources: [include/cling/Interpreter/Transaction.h:207-214](), [lib/Interpreter/Transaction.cpp:53-63]()

### Code Unloading

Committed transactions retain their LLVM module to enable code unloading. The `m_Module` field ([include/cling/Interpreter/Transaction.h:158]()) provides the unique pointer to the module, while `m_CompiledModule` ([include/cling/Interpreter/Transaction.h:168]()) is a raw pointer hack for ORCv2 compatibility ([include/cling/Interpreter/Transaction.h:160-168]()).

The `m_Exe` field ([include/cling/Interpreter/Transaction.h:172]()) points to the `IncrementalExecutor` responsible for unloading this transaction's code. The `m_Unloading` flag ([include/cling/Interpreter/Transaction.h:145]()) prevents nested transactions from being created during unload operations.

Sources: [include/cling/Interpreter/Transaction.h:156-172](), [lib/Interpreter/Transaction.cpp:42-50]()

## Transaction Pool

The `TransactionPool` class ([lib/Interpreter/TransactionPool.h:22-86]()) manages memory reuse for transactions, avoiding repeated heap allocations during interactive sessions.

### Pool Architecture

```mermaid
graph TB
    Pool["TransactionPool<br/>m_Transactions"]
    T1["Transaction 1<br/>State: kNumStates"]
    T2["Transaction 2<br/>State: kNumStates"]
    T3["Transaction 3<br/>State: kNumStates"]
    Active["Active Transaction<br/>State: kCollecting"]
    
    Pool -.contains.-> T1
    Pool -.contains.-> T2
    Pool -.contains.-> T3
    
    subgraph "Pool Size"
        T1
        T2
        T3
    end
    
    Pool -- "takeTransaction()" --> Active
    Active -- "releaseTransaction()" --> Pool
    
    note1["kPoolSize = 16<br/>SmallVector capacity"]
    note2["Destructed but memory retained<br/>State set to kNumStates"]
```

### Memory Management Strategy

**Taking a transaction** ([lib/Interpreter/TransactionPool.h:48-56]()):
```cpp
Transaction* takeTransaction(clang::Sema& S) {
  if (kDebugMode || m_Transactions.empty())
    T = new Transaction(S);
  else
    T = new (m_Transactions.pop_back_val()) Transaction(S);  // Placement new
  return T;
}
```

In release builds, if the pool is non-empty, placement new constructs a new `Transaction` over the existing memory.

**Releasing a transaction** ([lib/Interpreter/TransactionPool.h:60-84]()):
```cpp
void releaseTransaction(Transaction* T, bool reuse = true) {
  // Must be completed or rolled back
  assert((T->getState() == Transaction::kCompleted ||
          T->getState() == Transaction::kRolledBack));
  
  // Remove from parent if nested
  if (T->getParent())
    T->getParent()->removeNestedTransaction(T);
  
  if (reuse && m_Transactions.size() < kPoolSize) {
    T->m_State = Transaction::kNumStates;  // Mark as recycled
    T->~Transaction();                      // Explicit destructor
    m_Transactions.push_back(T);            // Return to pool
  } else {
    delete T;                               // Exceed capacity, deallocate
  }
}
```

The transaction's destructor is called explicitly, but the memory is retained. The state is set to `kNumStates` ([lib/Interpreter/TransactionPool.h:78]()) to mark it as invalid and catch accidental reuse.

**Debug mode**: In debug builds (`kDebugMode = 1`), the pool is disabled and transactions are always freshly allocated ([lib/Interpreter/TransactionPool.h:24-28]()). This helps detect use-after-free bugs during development.

Sources: [lib/Interpreter/TransactionPool.h:22-86](), [include/cling/Interpreter/Transaction.h:200-201]()

## Integration with AST Transformers

Transactions serve as the context for AST transformation. The `ASTTransformer` base class ([lib/Interpreter/ASTTransformer.h:34-113]()) receives a pointer to the current transaction when transforming declarations.

### Transformer-Transaction Interface

```mermaid
graph LR
    DeclCollector["DeclCollector<br/>m_CurTransaction"]
    TT1["TransactionTransformer 1"]
    TT2["TransactionTransformer 2"]
    WT1["WrapperTransformer 1"]
    WT2["WrapperTransformer 2"]
    Transaction["Transaction"]
    
    DeclCollector --> TT1
    TT1 --> TT2
    TT2 --> WT1
    WT1 --> WT2
    
    DeclCollector -. "getTransaction()" .-> Transaction
    TT1 -. "m_Transaction" .-> Transaction
    TT2 -. "m_Transaction" .-> Transaction
    WT1 -. "m_Transaction" .-> Transaction
    WT2 -. "m_Transaction" .-> Transaction
```

**Key transformer methods** ([lib/Interpreter/ASTTransformer.h:96-99]()):
```cpp
Result Transform(clang::Decl* D, Transaction* T) {
  m_Transaction = T;
  return Transform(D);
}
```

Transformers can:
- Access transaction state via `getTransaction()`
- Read compilation options via `getCompilationOpts()`
- Emit new declarations via `Emit()`, which appends to the transaction
- Query transaction metadata (parent, nesting, module)

The `DeclCollector` applies transformers in sequence ([lib/Interpreter/DeclCollector.cpp:134-160]()), setting error diagnostics on the transaction if any transformer fails.

Sources: [lib/Interpreter/ASTTransformer.h:34-113](), [lib/Interpreter/DeclCollector.cpp:134-189](), [lib/Interpreter/ASTTransformer.cpp:21-24]()

## Diagnostic and Debug Support

Transactions provide extensive introspection capabilities for debugging and logging.

### Print Methods

```cpp
void dump() const;                  // Print with AST context settings
void dumpPretty() const;            // Print with language options
void print(llvm::raw_ostream&, const PrintingPolicy&, 
           unsigned Indent, bool PrintInstantiation) const;
void printStructure(size_t nindent) const;        // Hierarchical structure
void printStructureBrief(size_t nindent) const;   // Concise summary
```

The `print()` method ([lib/Interpreter/Transaction.cpp:310-342]()) iterates through all declarations, printing nested transactions inline with markers, and displays deserialized declarations separately.

**Structure output example** ([lib/Interpreter/Transaction.cpp:344-373]()):
```
Transaction @0x12345678: 
   state: Committed decl groups, 
   currently unloading, 2 nested transactions
   wrapper: 0x87654321, parent: 0x0, next: 0x11111111
      Transaction @0xABCDEF00:
         state: Collecting decl groups, 0 nested transactions
         wrapper: 0x0, parent: 0x12345678, next: 0x0
```

### Declaration Search

The `containsNamedDecl()` method ([lib/Interpreter/Transaction.cpp:72-95]()) searches for a declaration by name, including inside `LinkageSpecDecl` nodes (e.g., `extern "C"` blocks). This is used by meta-commands to locate symbols within specific transactions.

### Unique Identification

Each transaction has a unique ID derived from its buffer file ID hash ([lib/Interpreter/Transaction.cpp:235-237]()):
```cpp
unsigned getUniqueID() const {
  return m_BufferFID.getHashValue();
}
```

This provides a stable identifier for tracking transactions across interpreter sessions, useful for clients checking whether new input has been processed.

Sources: [lib/Interpreter/Transaction.cpp:298-342](), [lib/Interpreter/Transaction.cpp:344-387](), [lib/Interpreter/Transaction.cpp:72-95](), [lib/Interpreter/Transaction.cpp:235-237]()

---

