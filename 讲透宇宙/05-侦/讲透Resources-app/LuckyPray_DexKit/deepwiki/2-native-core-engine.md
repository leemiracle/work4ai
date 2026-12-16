<!-- source: DeepWiki mcp.deepwiki.com · repo LuckyPray/DexKit · page 2 Native Core Engine · fetched 2026-11-16 -->

# Native Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_batch_find.cpp](Core/dexkit/dex_item_batch_find.cpp)
- [Core/dexkit/dex_item_find.cpp](Core/dexkit/dex_item_find.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/common.h](Core/dexkit/include/common.h)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [Core/third_party/thread_helper/ThreadPool.h](Core/third_party/thread_helper/ThreadPool.h)
- [Core/third_party/thread_helper/ThreadVariable.h](Core/third_party/thread_helper/ThreadVariable.h)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)

</details>



The Native Core Engine is the high-performance C++ implementation at the heart of DexKit. It provides DEX file parsing, multi-level caching, parallel search execution, and advanced matcher evaluation. This engine operates independently of the Java/Kotlin API layer and communicates via FlatBuffers serialization.

For information about the Java/Kotlin API that wraps this engine, see [Java/Kotlin API](#3). For details on the FlatBuffers schema system, see [FlatBuffers Schema and Serialization](#2.5).

## Architecture Overview

The Native Core Engine consists of two primary classes: `DexKit` (the orchestrator) and `DexItem` (per-DEX instance). The `DexKit` class manages multiple `DexItem` instances, coordinates parallel search execution, and maintains a global class declaration map for cross-DEX reference resolution.

**Native Core Architecture**

```mermaid
graph TB
    DexKit["dexkit::DexKit"]
    
    subgraph "DexKit Members"
        _mutex["_mutex: std::mutex"]
        _put_class_mutex["_put_class_mutex: std::shared_mutex"]
        dex_cnt["dex_cnt: std::atomic&lt;uint32_t&gt;"]
        _thread_num["_thread_num: uint32_t"]
        images["images: vector&lt;shared_ptr&lt;MemMap&gt;&gt;"]
        dex_items["dex_items: vector&lt;unique_ptr&lt;DexItem&gt;&gt;"]
        class_declare_dex_map["class_declare_dex_map<br/>phmap::flat_hash_map&lt;string_view,<br/>pair&lt;dex_id, type_idx&gt;&gt;"]
    end
    
    DI0["dexkit::DexItem[0]"]
    DI1["dexkit::DexItem[1]"]
    DIN["dexkit::DexItem[N]"]
    
    subgraph "DexItem Members"
        dexkit_ptr["dexkit: DexKit*"]
        _image["_image: shared_ptr&lt;MemMap&gt;"]
        reader["reader: dex::Reader"]
        dex_id["dex_id: uint32_t"]
        dex_flag["dex_flag: uint32_t"]
        dex_cross_flag["dex_cross_flag: uint32_t"]
        strings["strings: vector&lt;string_view&gt;"]
        type_names["type_names: vector&lt;string_view&gt;"]
        type_ids_map["type_ids_map: flat_hash_map"]
        class_method_ids["class_method_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
        class_field_ids["class_field_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
        method_codes["method_codes: vector&lt;const dex::Code*&gt;"]
    end
    
    slicer_reader["dex::Reader<br/>(slicer library)"]
    slicer_header["dex::Header<br/>(slicer library)"]
    
    DexKit --> _mutex
    DexKit --> _put_class_mutex
    DexKit --> dex_cnt
    DexKit --> _thread_num
    DexKit --> images
    DexKit --> dex_items
    DexKit --> class_declare_dex_map
    
    dex_items --> DI0
    dex_items --> DI1
    dex_items --> DIN
    
    DI0 --> dexkit_ptr
    DI0 --> _image
    DI0 --> reader
    DI0 --> dex_id
    DI0 --> dex_flag
    DI0 --> dex_cross_flag
    DI0 --> strings
    DI0 --> type_names
    DI0 --> type_ids_map
    DI0 --> class_method_ids
    DI0 --> class_field_ids
    DI0 --> method_codes
    
    dexkit_ptr -.->DexKit
    images -.memory.-> _image
    reader --> slicer_reader
    slicer_reader --> slicer_header
```

**Sources:** [Core/dexkit/include/dexkit.h:41-112](), [Core/dexkit/include/dex_item.h:48-297](), [Core/dexkit/dexkit.cpp:36-43]()

### Initialization and DEX Loading

The `DexKit` constructor accepts an APK path and optional thread count. During initialization, DEX files are extracted from the APK using the `ZipArchive` utility, memory-mapped via `MemMap`, and each logical DEX file creates a `DexItem` instance. Multi-threaded unzipping improves initialization performance for large APKs.

```mermaid
sequenceDiagram
    participant User
    participant DexKit
    participant ZipArchive
    participant MemMap
    participant DexItem
    participant Reader as dex::Reader
    
    User->>DexKit: new DexKit(apk_path, thread_num)
    DexKit->>DexKit: AddZipPath(apk_path)
    DexKit->>MemMap: MemMap(apk_path)
    DexKit->>ZipArchive: Open(map)
    
    loop For each classes*.dex
        ZipArchive->>ZipArchive: Find("classes{N}.dex")
        ZipArchive->>ThreadPool: Unzip Entry
        ThreadPool->>MemMap: GetUncompressData()
        MemMap-->>DexKit: image
    end
    
    DexKit->>DexKit: ParseLogicalDexOffsets(images)
    
    loop For each logical DEX offset
        DexKit->>ThreadPool: Create DexItem
        ThreadPool->>DexItem: new DexItem(dex_id, image, offset)
        DexItem->>Reader: dex::Reader(data, size)
        DexItem->>DexItem: InitBaseCache()
        DexItem->>DexItem: Parse strings, types, classes
        DexItem->>DexKit: PutDeclaredClass(type_name, dex_id, type_idx)
        DexKit->>class_declare_dex_map: Insert mapping
    end
    
    DexKit-->>User: dexkit instance
```

**Sources:** [Core/dexkit/dexkit.cpp:36-43](), [Core/dexkit/dexkit.cpp:121-173](), [Core/dexkit/dex_item.cpp:31-41](), [Core/dexkit/dex_item.cpp:43-243]()

**Key Functions:**
- `DexKit::AddZipPath()` - Extracts and loads DEX files from APK
- `DexItem::DexItem()` - Constructs a DexItem from memory-mapped DEX data
- `DexItem::InitBaseCache()` - Parses base structures (strings, types, classes, methods, fields)
- `DexKit::PutDeclaredClass()` - Registers class declarations for cross-DEX resolution

The `ParseLogicalDexOffsets()` function handles container DEX files that may contain multiple logical DEX sections by parsing headers sequentially.

**Sources:** [Core/dexkit/dexkit.cpp:54-71]()

## DexKit and DexItem Classes

### DexKit Orchestrator

The `DexKit` class manages the entire DEX parsing and search infrastructure. Its primary responsibilities include:

| Responsibility | Implementation | Key Members |
|---------------|----------------|-------------|
| **Multi-DEX Management** | Maintains vector of `DexItem` instances | `dex_items` |
| **Class Declaration Map** | Maps class descriptors to declaring DEX | `class_declare_dex_map` |
| **Cache Coordination** | Analyzes queries and initializes caches | `InitDexCache()` |
| **Thread Management** | Configures parallel execution | `_thread_num` |
| **Query Execution** | Coordinates search across all DEX files | `FindClass()`, `FindMethod()`, `FindField()` |

**Sources:** [Core/dexkit/include/dexkit.h:41-112](), [Core/dexkit/dexkit.cpp:36-586]()

#### Class Declaration Map

The `class_declare_dex_map` is critical for cross-DEX operations. When a class is declared in `DexItem A` but referenced in `DexItem B`, this map enables instant lookup of the declaring DEX.

```cpp
// Type: phmap::flat_hash_map<std::string_view, std::pair<uint16_t, uint32_t>>
// Maps: class_descriptor -> (dex_id, type_idx)
```

The map is populated during `InitBaseCache()` when each `DexItem` calls `PutDeclaredClass()` for its declared types.

**Sources:** [Core/dexkit/include/dexkit.h:94](), [Core/dexkit/dex_item.cpp:236-242]()

### DexItem Instance

Each `DexItem` represents a single logical DEX file. It encapsulates:

```mermaid
graph TB
    subgraph "DexItem Structure"
        DexItem["DexItem Instance"]
        
        subgraph "Base Data (Always Initialized)"
            dex_id["dex_id: uint32_t"]
            reader["reader: dex::Reader"]
            strings["strings: vector&lt;string_view&gt;"]
            type_names["type_names: vector&lt;string_view&gt;"]
            type_ids_map["type_ids_map: flat_hash_map"]
            class_method_ids["class_method_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
            class_field_ids["class_field_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
            method_access_flags["method_access_flags: vector&lt;uint32_t&gt;"]
            method_codes["method_codes: vector&lt;const dex::Code*&gt;"]
        end
        
        subgraph "Lazy Cache (Flag-Controlled)"
            method_opcode_seq["method_opcode_seq<br/>kOpSequence"]
            method_using_string_ids["method_using_string_ids<br/>kUsingString"]
            method_using_field_ids["method_using_field_ids<br/>kMethodUsingField"]
            method_invoking_ids["method_invoking_ids<br/>kMethodInvoking"]
            method_caller_ids["method_caller_ids<br/>kCallerMethod"]
            field_get_method_ids["field_get_method_ids<br/>kRwFieldMethod"]
            class_annotations["class_annotations<br/>kClassAnnotation"]
        end
        
        subgraph "Cross-DEX Data"
            method_cross_info["method_cross_info<br/>optional&lt;pair&lt;dex_id, method_idx&gt;&gt;"]
            field_cross_info["field_cross_info<br/>optional&lt;pair&lt;dex_id, field_idx&gt;&gt;"]
        end
        
        DexItem --> dex_id
        DexItem --> reader
        DexItem --> strings
        DexItem --> type_names
        DexItem --> type_ids_map
        DexItem --> class_method_ids
        DexItem --> class_field_ids
        DexItem --> method_access_flags
        DexItem --> method_codes
        
        DexItem --> method_opcode_seq
        DexItem --> method_using_string_ids
        DexItem --> method_using_field_ids
        DexItem --> method_invoking_ids
        DexItem --> method_caller_ids
        DexItem --> field_get_method_ids
        DexItem --> class_annotations
        
        DexItem --> method_cross_info
        DexItem --> field_cross_info
    end
```

**Sources:** [Core/dexkit/include/dex_item.h:241-297]()

#### Base Cache Initialization

The `InitBaseCache()` method parses fundamental DEX structures immediately upon `DexItem` construction. This includes:

1. **String Pool** - Extract all string constants
2. **Type Descriptors** - Parse type names and array counts
3. **Class Definitions** - Read class access flags, interfaces, source files
4. **Method/Field Tables** - Build method and field ID mappings
5. **Access Flags** - Cache access modifiers for methods and fields
6. **Code Pointers** - Store pointers to method bytecode

**Sources:** [Core/dexkit/dex_item.cpp:43-243]()

**Key Data Structures:**

| Structure | Type | Purpose |
|-----------|------|---------|
| `strings` | `vector<string_view>` | All string constants from DEX |
| `type_names` | `vector<string_view>` | Type descriptors (e.g., "Ljava/lang/String;") |
| `type_ids_map` | `flat_hash_map<string_view, uint32_t>` | Type name → type index |
| `class_method_ids` | `vector<vector<uint32_t>>` | Class → method IDs mapping |
| `method_codes` | `vector<const dex::Code*>` | Method → bytecode pointer |
| `proto_type_list` | `vector<const dex::TypeList*>` | Proto → parameter types |

**Sources:** [Core/dexkit/include/dex_item.h:260-279]()

## Cache System

The cache system uses lazy initialization controlled by bitflags. Caches are only populated when required by a query, minimizing memory usage and initialization time.

### Cache Flags

```cpp
// Core/dexkit/include/constant.h
const uint32_t kOpSequence       = 1 << 0;  // method_opcode_seq
const uint32_t kUsingString      = 1 << 1;  // method_using_string_ids
const uint32_t kMethodUsingField = 1 << 2;  // method_using_field_ids
const uint32_t kMethodInvoking   = 1 << 3;  // method_invoking_ids
const uint32_t kCallerMethod     = 1 << 4;  // method_caller_ids
const uint32_t kRwFieldMethod    = 1 << 5;  // field_get_method_ids, field_put_method_ids
const uint32_t kClassAnnotation  = 1 << 6;  // class_annotations
const uint32_t kFieldAnnotation  = 1 << 7;  // field_annotations
const uint32_t kMethodAnnotation = 1 << 8;  // method_annotations
const uint32_t kParamAnnotation  = 1 << 9;  // method_parameter_annotations
const uint32_t kUsingNumber      = 1 << 10; // method_using_numbers
```

**Sources:** [Core/dexkit/dex_item.cpp:249-296]()

### Cache Initialization Flow

**Query Analysis and Cache Initialization**

```mermaid
sequenceDiagram
    participant DK as dexkit::DexKit
    participant Analyze as Analyze()
    participant IDC as InitDexCache()
    participant DI as dexkit::DexItem
    participant IC as DexItem::InitCache()
    
    DK->>Analyze: Analyze(query->matcher(), 1)
    Analyze->>Analyze: Traverse matcher recursively
    Analyze->>Analyze: Set need_flags based on matcher types
    Analyze-->>DK: AnalyzeResult{need_flags, declare_class}
    
    DK->>IDC: InitDexCache(need_flags)
    
    loop For each dex_items[i]
        IDC->>DI: NeedInitCache(need_flags)
        DI->>DI: Check (dex_flag & need_flags) != need_flags
        DI-->>IDC: true/false
        
        alt Cache not initialized
            IDC->>IC: InitCache(need_flags)
            
            IC->>IC: need_op_seq = need_flags & kOpSequence
            IC->>IC: need_method_using_string = need_flags & kUsingString
            IC->>IC: need_method_invoking = need_flags & kMethodInvoking
            IC->>IC: need_method_caller = need_flags & kCallerMethod
            
            alt need_op_seq
                IC->>IC: method_opcode_seq.resize(MethodIds().size())
            end
            
            alt need_method_using_string
                IC->>IC: method_using_string_ids.resize(MethodIds().size())
            end
            
            IC->>IC: need_foreach_method = any cache needed
            
            alt need_foreach_method
                loop For each ClassDef
                    loop For each method_id in class_method_ids[class_idx]
                        IC->>IC: Get method_codes[method_id]
                        
                        loop Parse bytecode (p < end_p)
                            IC->>IC: op = (uint8_t)*p
                            
                            alt need_op_seq
                                IC->>IC: method_opcode_seq[method_id].push_back(op)
                            end
                            
                            alt need_method_using_string && op in [0x1a, 0x1b]
                                IC->>IC: method_using_string_ids[method_id].push_back(index)
                            end
                            
                            alt need_method_invoking && op in [0x6e-0x72, 0x74-0x78]
                                IC->>IC: method_invoking_ids[method_id].push_back(index)
                            end
                            
                            IC->>IC: p += GetBytecodeWidth(p)
                        end
                    end
                end
            end
            
            alt need_method_caller
                loop For each method's invocations
                    IC->>IC: method_caller_ids[invoke_id].push_back({dex_id, method_id})
                end
            end
            
            IC->>IC: dex_flag |= init_flags
        end
    end
    
    loop For each dex_items[i]
        alt Need cross-DEX caller resolution
            IDC->>DI: NeedPutCrossRef(kCallerMethod)
            DI-->>IDC: true if not yet done
            IDC->>DI: PutCrossRef(kCallerMethod)
            DI->>DI: Merge caller info to declaring DexItem
        end
    end
```

**Sources:** [Core/dexkit/dexkit.cpp:209-275](), [Core/dexkit/dex_item.cpp:249-462]()

### Lazy Cache Implementation

The `DexItem::InitCache()` method implements lazy initialization using bitwise flags:

1. **Check Flags** - Use `(dex_flag & need_flag) != need_flag` to determine what to initialize
2. **Allocate Vectors** - Resize cache vectors only for needed data structures
3. **Single-Pass Parsing** - Iterate through method bytecode once, populating multiple caches simultaneously
4. **Update Flags** - Mark caches as initialized via `dex_flag |= init_flags`

**Key Cache Data Structures:**

| Cache Vector | Flag | Stores | Populated When |
|--------------|------|--------|----------------|
| `method_opcode_seq` | `kOpSequence` | Opcode sequences | Bytecode iteration |
| `method_using_string_ids` | `kUsingString` | String constant indices | Bytecode has const-string opcodes |
| `method_using_field_ids` | `kMethodUsingField` | Field access (get/put) | Bytecode has iget/sget/iput/sput |
| `method_invoking_ids` | `kMethodInvoking` | Invoked method indices | Bytecode has invoke-* opcodes |
| `method_caller_ids` | `kCallerMethod` | Caller method locations | After method_invoking_ids built |
| `field_get_method_ids` | `kRwFieldMethod` | Methods reading field | After method_using_field_ids built |
| `field_put_method_ids` | `kRwFieldMethod` | Methods writing field | After method_using_field_ids built |
| `method_using_numbers` | `kUsingNumber` | Numeric literals | Bytecode has const-* number opcodes |

**Example: String Usage Cache**

```cpp
// Check if kUsingString cache needed (line 255-258)
bool need_method_using_string = init_flags & kUsingString && (dex_flag & kUsingString) == 0;

if (need_method_using_string) {
    method_using_string_ids.resize(reader.MethodIds().size());
    need_foreach_method = true;
}

// During bytecode parsing (line 340-348)
if (need_method_using_string) {
    if (op == 0x1a) { // const-string
        auto index = ReadShort(ptr);
        method_using_string_ptr->emplace_back(index);
    } else if (op == 0x1b) { // const-string-jumbo
        auto index = ReadInt(ptr);
        method_using_string_ptr->emplace_back(index);
    }
}
```

**Sources:** [Core/dexkit/dex_item.cpp:249-462]()

## Search Implementation

Search operations are implemented through parallel execution, specialized string matching, and recursive matcher evaluation.

### Query Execution Pipeline

**DexKit::FindMethod() Execution Flow**

```mermaid
graph TB
    Start["schema::FindMethod* query<br/>(FlatBuffers deserialized)"]
    
    Analyze["Analyze(query->matcher(), 1)"]
    InitCache["DexKit::InitDexCache(need_flags)"]
    
    BuildTrie["trie::PackageTrie packageTrie<br/>BuildPackagesMatchTrie()"]
    
    FastCheck{"query->matcher()->declaring_class()<br/>->class_name() == Equal?"}
    
    FastPath["GetClassDeclaredPair(class_name)"]
    FastSearch["DexItem::FindMethod(query, packageTrie, type_idx)"]
    
    ParallelPath["ThreadPool pool(_thread_num)"]
    
    Loop["Loop: for each dex_items[i]"]
    CheckTypes["CheckAllTypeNamesDeclared(declare_class)"]
    
    EnqueueTasks["DexItem::FindMethod(query, class_set,<br/>method_set, packageTrie, pool,<br/>BATCH_SIZE, find_first_flag)"]
    
    Slice1["pool.enqueue:<br/>FindMethod(0, 5000, ...)"]
    Slice2["pool.enqueue:<br/>FindMethod(5000, 10000, ...)"]
    SliceN["pool.enqueue:<br/>FindMethod(N*5000, ..., ...)"]
    
    Worker1["Worker Thread 1<br/>IsMethodMatched() loop"]
    Worker2["Worker Thread 2<br/>IsMethodMatched() loop"]
    WorkerN["Worker Thread N<br/>IsMethodMatched() loop"]
    
    Futures["vector&lt;future&lt;vector&lt;MethodBean&gt;&gt;&gt;<br/>futures"]
    
    Aggregate["for (auto &f : futures)<br/>result.insert(f.get())"]
    
    Dedupe["Deduplicate by dex_descriptor<br/>using declared_set"]
    
    Serialize["for (auto &bean : result)<br/>bean.CreateMethodMeta(*builder)"]
    
    FlatBuffer["CreateMethodMetaArrayHolder<br/>builder->Finish()"]
    
    Return["unique_ptr&lt;FlatBufferBuilder&gt;"]
    
    Start --> Analyze
    Analyze --> InitCache
    InitCache --> BuildTrie
    BuildTrie --> FastCheck
    
    FastCheck -->|"Yes"| FastPath
    FastCheck -->|"No"| ParallelPath
    
    FastPath --> FastSearch
    FastSearch --> Aggregate
    
    ParallelPath --> Loop
    Loop --> CheckTypes
    CheckTypes --> EnqueueTasks
    
    EnqueueTasks --> Slice1
    EnqueueTasks --> Slice2
    EnqueueTasks --> SliceN
    
    Slice1 --> Worker1
    Slice2 --> Worker2
    SliceN --> WorkerN
    
    Worker1 --> Futures
    Worker2 --> Futures
    WorkerN --> Futures
    
    Futures --> Aggregate
    Aggregate --> Dedupe
    Dedupe --> Serialize
    Serialize --> FlatBuffer
    FlatBuffer --> Return
```

**Sources:** [Core/dexkit/dexkit.cpp:277-357](), [Core/dexkit/dex_item_find.cpp:53-108](), [Core/dexkit/dex_item_find.cpp:149-188]()

### Fast Search Optimization

When a query specifies an exact class name match (Equal matcher, case-sensitive), DexKit uses the `class_declare_dex_map` to locate the declaring `DexItem` directly, avoiding parallel iteration across all DEX files.

**Sources:** [Core/dexkit/dexkit.cpp:300-315]()

### Parallel Search with ThreadPool

For general searches, work is distributed across threads using the `ThreadPool` utility. Each `DexItem` divides its search space into slices (default `BATCH_SIZE = 5000` from `dexkit.h:35`) and enqueues tasks.

**Work Slicing in DexItem::FindMethod()**

```mermaid
graph TB
    Entry["DexItem::FindMethod(query, in_class_set,<br/>in_method_set, packageTrie, pool,<br/>slice_size, find_first_flag)"]
    
    CalcSplit["split_count = (MethodIds().size() + slice_size - 1) / slice_size"]
    Reserve["futures.reserve(split_count)"]
    
    Loop["Loop i from 0 to split_count"]
    
    Enqueue["pool.enqueue([this, query, &in_class_set,<br/>&in_method_set, &packageTrie, i,<br/>slice_size, &find_first_flag] {...})"]
    
    Lambda["Lambda calls:<br/>FindMethod(query, in_class_set, in_method_set,<br/>packageTrie, i * slice_size,<br/>min((i+1) * slice_size, MethodIds().size()),<br/>find_first_flag)"]
    
    WorkerExec["Worker thread executes lambda"]
    
    MethodLoop["for (method_idx = start; method_idx < end; ++method_idx)"]
    
    CheckDef["if (!type_def_flag[method_def.class_idx]) continue"]
    CheckInClasses["if (in_classes && !in_class_set.contains()) continue"]
    CheckPackages["packageTrie.search() - check include/exclude"]
    CheckInMethods["if (in_methods && !in_method_set.contains()) continue"]
    
    MatchMethod["IsMethodMatched(method_idx, query->matcher())"]
    
    AddResult["find_result.emplace_back(method_idx)"]
    
    CheckFirst{"query->find_first()"}
    SetFlag["find_first_flag = true<br/>break"]
    
    BuildBeans["for (auto idx : find_result)<br/>result.emplace_back(GetMethodBean(idx))"]
    
    Future["return future&lt;vector&lt;MethodBean&gt;&gt;"]
    
    Entry --> CalcSplit
    CalcSplit --> Reserve
    Reserve --> Loop
    Loop --> Enqueue
    Enqueue --> Lambda
    Lambda --> WorkerExec
    WorkerExec --> MethodLoop
    MethodLoop --> CheckDef
    CheckDef --> CheckInClasses
    CheckInClasses --> CheckPackages
    CheckPackages --> CheckInMethods
    CheckInMethods --> MatchMethod
    MatchMethod -->|"matched"| AddResult
    AddResult --> CheckFirst
    CheckFirst -->|"true"| SetFlag
    CheckFirst -->|"false"| MethodLoop
    SetFlag --> BuildBeans
    MethodLoop -->|"done"| BuildBeans
    BuildBeans --> Future
```

**Sources:** [Core/dexkit/dex_item_find.cpp:53-79](), [Core/dexkit/dex_item_find.cpp:149-188](), [Core/dexkit/include/dexkit.h:35]()

### String Matching with Aho-Corasick

For batch operations and `usingStrings` matchers, DexKit uses the Aho-Corasick Double Array Trie (ACDAT) for efficient multi-pattern string matching.

**Implementation:**
1. Build keyword set from matchers
2. Construct ACDAT from keywords
3. Parse method strings using `acTrie.ParseText(str)`
4. Verify match positions based on `StringMatchType` (StartsWith, EndsWith, Equal, Contains)

**Sources:** [Core/dexkit/dex_item_matcher.cpp:264-332](), [Core/dexkit/dexkit.cpp:456-461]()

### Hungarian Algorithm for Bipartite Matching

Collection matchers (e.g., `FieldsMatcher`, `MethodsMatcher`, `AnnotationsMatcher`) use the Hungarian algorithm to find maximum bipartite matching between target entities and matcher specifications. This ensures each matcher matches a distinct entity.

**Hungarian Algorithm Implementation:**

```cpp
template<typename T, typename U>
class Hungarian {
private:
    std::vector<U> left;   // Matchers
    std::vector<T> right;  // Target entities
    std::vector<std::vector<int8_t>> map;  // Match results cache
    std::vector<int> p;  // Matched pairs
    std::vector<bool> vis;  // Visited in DFS
    std::function<bool(T&, U&)> judge;  // Match function
    
public:
    Hungarian(const std::vector<T> &targets, const std::vector<U> &matchers, 
              std::function<bool(T&, U&)> match);
    
    bool dfs(int i);  // DFS for augmenting path
    int solve();  // Returns number of matched pairs
};
```

**Use Case Example:**

A class has methods `[methodA, methodB, methodC, methodD]` and the query specifies `MethodsMatcher` with matchers `[matcher1, matcher2]`:

1. Hungarian constructs bipartite graph: matchers (left) ↔ methods (right)
2. For each matcher, try to find an augmenting path using DFS
3. Cache match results in `map[i][j]` to avoid redundant evaluations
4. Return match count - must equal matcher count for success

If `matcher1` matches `[methodA, methodB]` and `matcher2` matches `[methodA, methodC]`, the Hungarian algorithm finds the assignment `matcher1→methodA, matcher2→methodC` (or `matcher1→methodB, matcher2→methodA/C`).

**Usage in IsFieldsMatched:**

```cpp
bool DexItem::IsFieldsMatched(uint32_t type_idx, const schema::FieldsMatcher *matcher) {
    // ... count checks ...
    
    if (matcher->fields()) {
        auto IsFieldMatched = [this](uint32_t field_idx, const schema::FieldMatcher *matcher) {
            return this->IsFieldMatched(field_idx, matcher);
        };
        
        auto &field_ids = class_field_ids[type_idx];
        std::vector<const schema::FieldMatcher *> field_matchers = /* from matcher->fields() */;
        
        Hungarian<uint32_t, const schema::FieldMatcher *> hungarian(
            field_ids, field_matchers, IsFieldMatched
        );
        
        int count = hungarian.solve();
        if (count != field_matchers.size()) return false;
        
        if (matcher->match_type() == schema::MatchType::Equal) {
            if (count != field_ids.size()) return false;
        }
    }
    
    return true;
}
```

**Sources:** [Core/dexkit/dex_item_matcher.cpp:27-84](), [Core/dexkit/dex_item_matcher.cpp:577-617]()

### Matcher Evaluation Engine

The matcher engine implements recursive evaluation through a hierarchy of `Is*Matched()` functions in `DexItem`:

**Matcher Function Call Graph**

```mermaid
graph TB
    IsClassMatched["DexItem::IsClassMatched<br/>(type_idx, ClassMatcher*)"]
    
    IsTypeNameMatched["IsTypeNameMatched<br/>(type_idx, StringMatcher*)"]
    IsAccessFlagsMatched["IsAccessFlagsMatched<br/>(access_flags, AccessFlagsMatcher*)"]
    IsClassSmaliSourceMatched["IsClassSmaliSourceMatched<br/>(type_idx, StringMatcher*)"]
    IsSuperClassMatched["IsSuperClassMatched<br/>(type_idx, ClassMatcher*)"]
    IsInterfacesMatched["IsInterfacesMatched<br/>(type_idx, InterfacesMatcher*)"]
    IsFieldsMatched["IsFieldsMatched<br/>(type_idx, FieldsMatcher*)"]
    IsMethodsMatched["IsMethodsMatched<br/>(type_idx, MethodsMatcher*)"]
    IsClassAnnotationMatched["IsClassAnnotationMatched<br/>(type_idx, AnnotationsMatcher*)"]
    IsClassUsingStringsMatched["IsClassUsingStringsMatched<br/>(type_idx, ClassMatcher*)"]
    
    IsMethodMatched["IsMethodMatched<br/>(method_idx, MethodMatcher*)"]
    IsFieldMatched["IsFieldMatched<br/>(field_idx, FieldMatcher*)"]
    IsAnnotationMatched["IsAnnotationMatched<br/>(ir::Annotation*, AnnotationMatcher*)"]
    IsAnnotationsMatched["IsAnnotationsMatched<br/>(ir::AnnotationSet*, AnnotationsMatcher*)"]
    IsStringMatched["IsStringMatched<br/>(string_view, StringMatcher*)"]
    IsParametersMatched["IsParametersMatched<br/>(method_idx, ParametersMatcher*)"]
    IsOpCodesMatched["IsOpCodesMatched<br/>(method_idx, OpCodesMatcher*)"]
    IsInvokingMethodsMatched["IsInvokingMethodsMatched<br/>(method_idx, MethodsMatcher*)"]
    IsCallMethodsMatched["IsCallMethodsMatched<br/>(method_idx, MethodsMatcher*)"]
    
    Hungarian["Hungarian&lt;T, U&gt;<br/>Bipartite Matching"]
    
    IsClassMatched --> IsTypeNameMatched
    IsClassMatched --> IsAccessFlagsMatched
    IsClassMatched --> IsClassSmaliSourceMatched
    IsClassMatched --> IsSuperClassMatched
    IsClassMatched --> IsInterfacesMatched
    IsClassMatched --> IsFieldsMatched
    IsClassMatched --> IsMethodsMatched
    IsClassMatched --> IsClassAnnotationMatched
    IsClassMatched --> IsClassUsingStringsMatched
    
    IsSuperClassMatched -.recursive.-> IsClassMatched
    IsInterfacesMatched -.uses.-> Hungarian
    IsInterfacesMatched --> IsClassMatched
    IsFieldsMatched -.uses.-> Hungarian
    IsFieldsMatched --> IsFieldMatched
    IsMethodsMatched -.uses.-> Hungarian
    IsMethodsMatched --> IsMethodMatched
    IsClassAnnotationMatched --> IsAnnotationsMatched
    IsAnnotationsMatched -.uses.-> Hungarian
    IsAnnotationsMatched --> IsAnnotationMatched
    
    IsMethodMatched --> IsStringMatched
    IsMethodMatched --> IsClassMatched
    IsMethodMatched --> IsAccessFlagsMatched
    IsMethodMatched --> IsParametersMatched
    IsMethodMatched --> IsOpCodesMatched
    IsMethodMatched --> IsAnnotationsMatched
    IsMethodMatched --> IsInvokingMethodsMatched
    IsMethodMatched --> IsCallMethodsMatched
    
    IsInvokingMethodsMatched --> IsMethodMatched
    IsCallMethodsMatched --> IsMethodMatched
    
    IsFieldMatched --> IsStringMatched
    IsFieldMatched --> IsClassMatched
    IsFieldMatched --> IsAccessFlagsMatched
    IsFieldMatched --> IsAnnotationsMatched
    
    IsAnnotationMatched --> IsClassMatched
    IsAnnotationMatched --> IsStringMatched
```

**Matcher Function Pattern:**

Each `Is*Matched()` function follows this pattern (short-circuit evaluation):

```cpp
bool DexItem::IsMethodMatched(uint32_t method_idx, const schema::MethodMatcher *matcher) {
    if (matcher == nullptr) return true;  // No constraint
    
    // Get method metadata
    auto &method_def = reader.MethodIds()[method_idx];
    auto method_name = strings[method_def.name_idx];
    
    // Short-circuit evaluation - return false on first failure
    if (!IsStringMatched(method_name, matcher->method_name())) return false;
    if (!IsClassMatched(method_def.class_idx, matcher->declaring_class())) return false;
    if (!IsAccessFlagsMatched(method_access_flags[method_idx], matcher->access_flags())) return false;
    if (!IsParametersMatched(method_idx, matcher->parameters())) return false;
    if (!IsOpCodesMatched(method_idx, matcher->op_codes())) return false;
    if (!IsMethodUsingStringsMatched(method_idx, matcher)) return false;
    if (!IsInvokingMethodsMatched(method_idx, matcher->invoke_methods())) return false;
    if (!IsCallMethodsMatched(method_idx, matcher->caller_methods())) return false;
    // ... more checks
    
    return true;  // All constraints passed
}
```

**Sources:** [Core/dexkit/dex_item_matcher.cpp:535-855](), [Core/dexkit/include/dex_item.h:213-239]()

## Thread Pool and Concurrency

### ThreadPool Implementation

DexKit uses a custom `ThreadPool` class for parallel execution. The pool maintains a queue of tasks and a fixed number of worker threads.

**Key Features:**
- Task enqueueing returns `std::future<T>` for result retrieval
- `skip_unexec_tasks()` for early termination (used with `find_first` flag)
- Automatic thread count detection via `std::thread::hardware_concurrency()`

**Sources:** [Core/include/ThreadPool.h:1-150]()

### ThreadVariable for Thread-Local Storage

DexKit implements `ThreadVariable` to cache expensive computations per-thread. This avoids recomputing derived data structures (like ACDAT tries) for each matcher evaluation within the same thread.

**Usage Example:**
```cpp
auto ptr = ThreadVariable::GetThreadVariable<AcTrie>(matcher_pointer);
if (ptr == nullptr) {
    auto trie = std::make_shared<AcTrie>();
    // ... build trie
    ptr = ThreadVariable::SetThreadVariable<AcTrie>(matcher_pointer, trie);
}
// Use cached trie
```

**Sources:** [Core/include/ThreadVariable.h:1-100](), [Core/dexkit/dex_item_matcher.cpp:276-291]()

### Concurrency Safety

The engine employs several concurrency mechanisms:

| Mechanism | Purpose | Location |
|-----------|---------|----------|
| `std::mutex` | Protects shared structures during initialization | `DexKit::_mutex`, `DexKit::_put_class_mutex` |
| `std::shared_mutex` | Allows concurrent reads for class map | `DexKit::_put_class_mutex` |
| `std::lock_guard` | RAII lock acquisition | Throughout codebase |
| Mutex Pool | Reduces contention for type definitions | `DexItem::type_def_mutexes` (32 mutexes) |

**Sources:** [Core/dexkit/include/dexkit.h:88-89](), [Core/dexkit/include/dex_item.h:257](), [Core/dexkit/dex_item.cpp:541-543]()

### Cross-DEX Reference Resolution

When `DexItem A` references a class/method/field declared in `DexItem B`, the `PutCrossRef()` method merges caller/usage data into the declaring DexItem. This is necessary because Android apps often have multiple DEX files where classes in one DEX call methods in another.

**Cross-DEX Resolution Process**

```mermaid
sequenceDiagram
    participant DK as dexkit::DexKit
    participant DIA as DexItem A<br/>(referencing)
    participant Map as class_declare_dex_map
    participant DIB as DexItem B<br/>(declaring)
    participant Mutex as GetTypeDefMutex()
    
    Note over DK: After InitCache(kCallerMethod)
    
    DK->>DIA: NeedPutCrossRef(kCallerMethod)
    DIA->>DIA: Check (dex_cross_flag & kCallerMethod) != kCallerMethod
    DIA-->>DK: true
    
    DK->>DIA: PutCrossRef(kCallerMethod)
    
    loop For type_idx in type_names
        alt !type_def_flag[type_idx] && type_names[type_idx][0] != '['
            DIA->>DIA: type_name = type_names[type_idx]
            DIA->>DK: GetClassDeclaredPair(type_name)
            DK->>Map: class_declare_dex_map[type_name]
            Map-->>DK: {origin_dex_id, origin_type_idx}
            DK-->>DIA: {origin_dex, origin_type_idx}
            
            alt origin_dex == nullptr
                Note over DIA: Skip - not declared in any DEX
            else origin_dex != nullptr
                DIA->>DIB: GetTypeDefMutex(origin_type_idx)
                DIB->>DIB: return type_def_mutexes[origin_type_idx % 32]
                DIB-->>DIA: mutex&
                
                DIA->>Mutex: lock_guard
                
                DIA->>DIA: Swap class_method_ids[type_idx] to local vector
                
                loop For each origin_method_idx in origin_method_ids
                    loop For each curr_method_idx in local method_ids
                        DIA->>DIB: GetMethodDescriptor(origin_method_idx)
                        DIA->>DIA: GetMethodDescriptor(curr_method_idx)
                        
                        alt Descriptors match
                            DIA->>DIA: method_cross_info[curr_method_idx] = {origin_dex_id, origin_method_idx}
                            DIA->>DIA: Get curr_caller_ids for curr_method_idx
                            DIA->>DIB: Append to origin_dex->method_caller_ids[origin_method_idx]
                            Note over DIB: Now origin method has complete caller list
                        end
                    end
                end
                
                DIA->>Mutex: unlock (RAII)
            end
        end
    end
    
    DIA->>DIA: dex_cross_flag |= kCallerMethod
```

**Mutex Pool Design:**

The `type_def_mutexes` is an array of 32 mutexes to reduce lock contention:

```cpp
// Core/dexkit/include/dex_item.h:257
std::unique_ptr<std::array<std::mutex, 32>> type_def_mutexes = std::make_unique<std::array<std::mutex, 32>>();

// Core/dexkit/dex_item.cpp:541-543
std::mutex &DexItem::GetTypeDefMutex(uint32_t type_idx) {
    return (*type_def_mutexes)[type_idx % 32];
}
```

This balances memory usage (32 mutexes vs. one per type) with concurrency (avoids single global lock).

**Sources:** [Core/dexkit/dex_item.cpp:464-539](), [Core/dexkit/dex_item.cpp:541-543](), [Core/dexkit/include/dex_item.h:257]()

## FlatBuffers Schema and Serialization

FlatBuffers provides zero-copy serialization between C++ and Kotlin/Java. The schema defines the contract for all queries and results.

### Schema Structure

```mermaid
graph TB
    subgraph "Query Schemas (schema/fbs/)"
        matchers_fbs["matchers.fbs<br/>InnerClassMatcher<br/>InnerMethodMatcher<br/>InnerFieldMatcher"]
        querys_fbs["querys.fbs<br/>FindClass<br/>FindMethod<br/>FindField"]
        enums_fbs["enums.fbs<br/>StringMatchType<br/>MatchType"]
    end
    
    subgraph "Result Schemas"
        results_fbs["results.fbs<br/>ClassMeta<br/>MethodMeta<br/>FieldMeta"]
    end
    
    subgraph "Generated C++ (Core/dexkit/include/schema/)"
        matchers_h["matchers_generated.h"]
        querys_h["querys_generated.h"]
        results_h["results_generated.h"]
        enums_h["enums_generated.h"]
    end
    
    subgraph "Generated Kotlin (dexkit/src/.../schema/)"
        matchers_kt["MethodMatcher.kt"]
        results_kt["MethodMeta.kt"]
    end
    
    matchers_fbs -->|flatc --cpp| matchers_h
    querys_fbs -->|flatc --cpp| querys_h
    results_fbs -->|flatc --cpp| results_h
    enums_fbs -->|flatc --cpp| enums_h
    
    matchers_fbs -->|flatc --kotlin| matchers_kt
    results_fbs -->|flatc --kotlin| results_kt
    
    matchers_h -.used by.-> CPPImpl["C++ Matcher Engine"]
    results_h -.used by.-> CPPImpl
    
    matchers_kt -.used by.-> KotlinAPI["Kotlin Query Builders"]
    results_kt -.used by.-> KotlinAPI
```

**Sources:** [Core/dexkit/schema/fbs/matchers.fbs:1-500](), [Core/dexkit/schema/fbs/results.fbs:1-300]()

### Bean to Meta Conversion

Internal `Bean` classes store search results in C++. The `Create*Meta()` methods serialize these to FlatBuffers format.

**Bean Classes:**
- `ClassBean` - Internal representation of a class
- `MethodBean` - Internal representation of a method
- `FieldBean` - Internal representation of a field
- `AnnotationBean` - Internal representation of an annotation

**Sources:** [Core/dexkit/include/beans.h:1-150]()

**Conversion Process:**

```mermaid
sequenceDiagram
    participant Search as Search Algorithm
    participant Bean as MethodBean
    participant FBB as FlatBufferBuilder
    participant Meta as MethodMeta
    
    Search->>Bean: Create MethodBean
    Bean->>Bean: Store {dex_id, method_idx, descriptor, etc.}
    
    Search->>Bean: CreateMethodMeta(fbb)
    
    Bean->>FBB: CreateString(dex_descriptor)
    Bean->>FBB: CreateVector(parameter_types)
    
    Bean->>Meta: CreateMethodMeta(fbb, ...)
    Meta->>FBB: Allocate table
    Meta->>FBB: Add fields
    
    FBB-->>Bean: Offset<MethodMeta>
    Bean-->>Search: Offset<MethodMeta>
    
    Search->>FBB: CreateVector(offsets)
    Search->>FBB: CreateMethodMetaArrayHolder(...)
    Search->>FBB: Finish(array_holder)
    Search->>FBB: GetBufferPointer()
```

**Sources:** [Core/dexkit/beans.cpp:1-500]()

### Serialization in JNI Bridge

The `native-bridge.cpp` file handles serialization/deserialization across the JNI boundary:

**Query Flow (Kotlin → C++):**
1. Kotlin `FindMethod` object serialized to FlatBuffers
2. Byte array passed via JNI
3. C++ deserializes using `GetRoot<FindMethod>(bytes)`
4. Execute search
5. Serialize results to FlatBuffers
6. Return byte array via JNI
7. Kotlin deserializes to `MethodDataList`

**Sources:** [dexkit/src/main/cpp/native-bridge.cpp:403-419]()

**Helper Function:**
```cpp
template<typename T>
const T *From(const void *buf) {
    return ::flatbuffers::GetRoot<T>(buf);
}
```

**Sources:** [dexkit/src/main/cpp/native-bridge.cpp:51-54]()

## Summary

The Native Core Engine provides:

- **DexKit Orchestrator** - Manages multiple DexItems, coordinates searches, maintains class declaration map
- **DexItem Instances** - Per-DEX parsing, caching, and search execution using slicer library
- **Multi-Level Cache** - Lazy initialization controlled by bitflags minimizes memory usage
- **Parallel Search** - ThreadPool divides work into batches for CPU utilization
- **Advanced Algorithms** - Aho-Corasick for string matching, Hungarian for bipartite matching
- **Matcher Engine** - Recursive evaluation of arbitrarily complex query specifications
- **Cross-DEX Resolution** - Unified view of classes/methods/fields across multiple DEX files
- **FlatBuffers Integration** - Zero-copy serialization for efficient JNI communication

**Sources:** [Core/dexkit/dexkit.cpp:1-900](), [Core/dexkit/dex_item.cpp:1-1500](), [Core/dexkit/dex_item_matcher.cpp:1-1500]()

---

