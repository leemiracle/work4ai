<!-- source: DeepWiki mcp.deepwiki.com · repo oramasearch/orama · page 5 Data Structures · fetched 2026-11-19 -->

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/orama/src/components/groups.ts](packages/orama/src/components/groups.ts)
- [packages/orama/src/components/levenshtein.ts](packages/orama/src/components/levenshtein.ts)
- [packages/orama/src/trees/avl.ts](packages/orama/src/trees/avl.ts)
- [packages/orama/src/trees/radix.ts](packages/orama/src/trees/radix.ts)
- [packages/orama/src/trees/zip.ts](packages/orama/src/trees/zip.ts)
- [packages/orama/tests/array.test.ts](packages/orama/tests/array.test.ts)
- [packages/orama/tests/create.test.ts](packages/orama/tests/create.test.ts)
- [packages/orama/tests/dataset.test.ts](packages/orama/tests/dataset.test.ts)
- [packages/orama/tests/group.test.ts](packages/orama/tests/group.test.ts)
- [packages/orama/tests/insert.test.ts](packages/orama/tests/insert.test.ts)
- [packages/orama/tests/issue-866.test.ts](packages/orama/tests/issue-866.test.ts)
- [packages/orama/tests/levenshtein.test.ts](packages/orama/tests/levenshtein.test.ts)
- [packages/orama/tests/remove.test.ts](packages/orama/tests/remove.test.ts)
- [packages/orama/tests/search.test.ts](packages/orama/tests/search.test.ts)
- [packages/orama/tests/snapshots/events.json](packages/orama/tests/snapshots/events.json)
- [packages/orama/tests/tree.zip.test.ts](packages/orama/tests/tree.zip.test.ts)
- [packages/orama/tests/update.test.ts](packages/orama/tests/update.test.ts)
- [packages/plugin-astro/src/index.ts](packages/plugin-astro/src/index.ts)
- [scripts/version.mjs](scripts/version.mjs)

</details>



This page provides an overview of the key data structures used within the Orama search engine. These structures power Orama's capabilities for full-text search, vector search, and search result organization.

This document focuses on the internal data structures that handle indexing, searching, and sorting. For information about the Schema System that defines document structure, see [Schema System](#2.2).

## Overview of Core Data Structures

Orama uses specialized data structures optimized for different types of data and search operations.

```mermaid
graph TD
    subgraph "Document Processing"
        Doc["Document"] --> Insert["insert()"]
        Doc --> Update["update()"]
        Doc --> Remove["remove()"]
    end

    subgraph "Core Data Structures"
        RadixT["RadixTree<br>(Text Indexing)"]
        FlatT["FlatTree<br>(Enum Indexing)"]
        ZipT["ZipTree<br>(Numeric Indexing)"]
        Sort["Sorter<br>(Result Ordering)"]
    end

    Insert --> |"For text fields"| RadixT
    Insert --> |"For enum fields"| FlatT
    Insert --> |"For numeric fields"| ZipT
    Insert --> |"For sortable values"| Sort

    subgraph "Search Operations"
        TermS["Term Search"] --> RadixT
        FuzzyS["Fuzzy Search"] --> |"Uses Levenshtein"| RadixT
        EnumF["Enum Filtering"] --> FlatT
        NumF["Numeric Filtering"] --> ZipT
        SortOp["Sort Results"] --> Sort
    end
```

Sources: [packages/orama/src/trees/radix.ts](packages/orama/src/trees/radix.ts), [packages/orama/src/trees/flat.ts](packages/orama/src/trees/flat.ts), [packages/orama/src/trees/zip.ts](packages/orama/src/trees/zip.ts), [packages/orama/src/components/sorter.ts](packages/orama/src/components/sorter.ts)

## RadixTree for Text Indexing

The RadixTree is the most critical data structure in Orama, powering the full-text search capabilities. It efficiently stores and retrieves text tokens for fast lookups.

### Structure and Implementation

The RadixTree is implemented as a tree of `RadixNode` objects, with optimizations for space efficiency and fast lookups:

```mermaid
classDiagram
    class RadixTree {
        +constructor()
        +fromJSON(json)
        +toJSON()
    }
    
    class RadixNode {
        +string k
        +string s
        +Map~string, RadixNode~ c
        +Set~InternalDocumentID~ d
        +boolean e
        +string w
        +constructor(key, subWord, end)
        +updateParent(parent)
        +addDocument(docID)
        +removeDocument(docID)
        +findAllWords(output, term, exact, tolerance)
        +insert(word, docId)
        +find(params)
        +contains(term)
        +removeWord(term)
        +removeDocumentByWord(term, docID, exact)
        +toJSON()
        +fromJSON(json)
    }
    
    RadixTree --|> RadixNode : extends
```

Each `RadixNode` contains:
- `k`: The first character of the node's subword (key)
- `s`: The subword stored at this node
- `c`: A Map of child nodes, keyed by the first character of their subwords
- `d`: A Set of document IDs that contain this word
- `e`: A boolean indicating if this node represents the end of a word
- `w`: The complete word formed by traversing from root to this node

Sources: [packages/orama/src/trees/radix.ts:14-423](packages/orama/src/trees/radix.ts:14-423)

### Operation: Word Insertion

When inserting a word, the RadixTree:
1. Traverses the tree to find the appropriate insertion point
2. If a partial match exists, splits nodes as needed
3. Creates new nodes for the remaining characters
4. Associates the document ID with the word's terminal node

```mermaid
graph TD
    Start([Start: Insert "team"]) --> CheckRoot["Check if root has<br>child starting with 't'"]
    CheckRoot --> |"If exists"| TraverseChild["Traverse to child<br>Compare 'team' with node word"]
    CheckRoot --> |"If not<br>exists"| CreateNode["Create new node<br>with key='t', subword='team'"]
    
    TraverseChild --> |"Partial match<br>(e.g., node has 'test')"| SplitNode["Split node:<br>1. Create common prefix node 'te'<br>2. Create 'am' node<br>3. Adjust 'st' node"]
    TraverseChild --> |"Full match"| UpdateNode["Update existing node:<br>Mark as word end<br>Add document ID"]
    TraverseChild --> |"No match"| CreateNewBranch["Create new branch"]
    
    SplitNode --> FinishInsert["Associate document ID<br>with terminal node"]
    UpdateNode --> FinishInsert
    CreateNewBranch --> FinishInsert
    CreateNode --> FinishInsert
    
    FinishInsert --> End([End])
```

Sources: [packages/orama/src/trees/radix.ts:95-172](packages/orama/src/trees/radix.ts:95-172)

### Search Operations

The RadixTree supports several search operations:

1. **Exact Match**: Find words that exactly match the search term
2. **Prefix Match**: Find words that start with the search term
3. **Fuzzy Match**: Find words within a specified Levenshtein distance of the search term

For fuzzy matching, Orama implements the Levenshtein distance algorithm with bounded computation to efficiently find similar words.

Sources: [packages/orama/src/trees/radix.ts:240-303](packages/orama/src/trees/radix.ts:240-303), [packages/orama/src/components/levenshtein.ts:1-136](packages/orama/src/components/levenshtein.ts:1-136)

## FlatTree for Enum Indexing

The FlatTree data structure is a simple but efficient structure used for indexing and filtering enum values. It maps enum values directly to the document IDs that contain them.

### Structure and Implementation

```mermaid
classDiagram
    class FlatTree {
        +Map~ScalarSearchableValue, Set~InternalDocumentID~~ numberToDocumentId
        +constructor()
        +insert(key, value)
        +find(key)
        +remove(key)
        +removeDocument(id, key)
        +contains(key)
        +getSize()
        +filter(operation)
        +filterArr(operation)
        +fromJSON(json)
        +toJSON()
    }
```

The FlatTree uses a Map where:
- Keys are the scalar values (strings or numbers)
- Values are Sets of document IDs that contain that value

This simple structure enables efficient lookups and filtering operations.

Sources: [packages/orama/src/trees/flat.ts:1-145](packages/orama/src/trees/flat.ts:1-145)

### Supported Operations

The FlatTree supports different filtering operations based on whether it's indexing regular enum fields or array enum fields:

**For enum fields (`enum`)**:
- `eq`: Equal to a specific value
- `in`: Match any value in an array
- `nin`: Not match any value in an array

**For array enum fields (`enum[]`)**:
- `containsAll`: Document array contains all specified values
- `containsAny`: Document array contains at least one of the specified values

Sources: [packages/orama/src/trees/flat.ts:50-126](packages/orama/src/trees/flat.ts:50-126), [packages/orama/tests/enum.test.ts:15-575](packages/orama/tests/enum.test.ts:15-575)

## Sorter Implementation

The Sorter is responsible for efficiently ordering search results based on specified properties. It maintains pre-sorted lists of documents for each sortable property.

### Structure and Implementation

```mermaid
classDiagram
    class Sorter {
        +InternalDocumentIDStore sharedInternalDocumentStore
        +boolean isSorted
        +string language
        +boolean enabled
        +string[] sortableProperties
        +Record~string, SortType~ sortablePropertiesWithTypes
        +Record~string, PropertySort~ sorts
    }
    
    class PropertySort {
        +Map~InternalDocumentID, number~ docs
        +[InternalDocumentID, K][] orderedDocs
        +Map~InternalDocumentID, boolean~ orderedDocsToRemove
        +SortType type
    }
    
    class ISorter {
        +create()
        +insert()
        +remove()
        +save()
        +load()
        +sortBy()
        +getSortableProperties()
        +getSortablePropertiesWithTypes()
    }
    
    ISorter --> Sorter : operates on
    Sorter --> PropertySort : contains
```

Key components:
- `sortableProperties`: List of properties that can be sorted
- `sorts`: Record mapping property names to their sorting information
- `PropertySort`: Structure holding the ordered documents and their positions
- `orderedDocs`: Array of document IDs paired with their values for a specific property

Sources: [packages/orama/src/components/sorter.ts:22-383](packages/orama/src/components/sorter.ts:22-383)

### Sort Operation Flow

When sorting search results, the following process occurs:

```mermaid
flowchart TD
    Start([Start: sortBy()]) --> CheckEnabled["Check if sorting<br>is enabled"]
    CheckEnabled --> |"Disabled"| ThrowError["Throw SORT_DISABLED error"]
    CheckEnabled --> |"Enabled"| ValidateProperty["Validate property<br>is sortable"]
    
    ValidateProperty --> |"Invalid"| ThrowPropertyError["Throw UNABLE_TO_SORT_ON_UNKNOWN_FIELD error"]
    ValidateProperty --> |"Valid"| CleanupRemoved["Remove marked documents<br>from ordered list"]
    
    CleanupRemoved --> EnsureSorted["Ensure data is sorted<br>if isSorted=false"]
    EnsureSorted --> SortResults["Sort documents based<br>on their position in orderedDocs"]
    
    SortResults --> HandlesNonIndexed["Special handling for<br>non-indexed documents<br>(place at end)"]
    
    HandlesNonIndexed --> ApplyOrder["Apply ASC/DESC order"]
    
    ApplyOrder --> ReturnResult["Return sorted document array"]
    
    ThrowError --> End([End])
    ThrowPropertyError --> End
    ReturnResult --> End
```

Key sorting methods:
- String sorting: Uses `localeCompare()` with the appropriate locale
- Number sorting: Direct numerical comparison
- Boolean sorting: `true` values come before `false` values

Sources: [packages/orama/src/components/sorter.ts:166-195](packages/orama/src/components/sorter.ts:166-195), [packages/orama/src/components/sorter.ts:239-283](packages/orama/src/components/sorter.ts:239-283)

## Document-to-Index Mapping

Documents are mapped to their respective indexes based on field types. This diagram shows how different field types are routed to the appropriate data structures:

```mermaid
graph TD
    Doc["Document"] --> SchemaAnalysis["Schema Analysis"]
    
    SchemaAnalysis --> |"string fields"| TokenizeFields["Tokenize Text Fields"]
    SchemaAnalysis --> |"number fields"| ExtractNumbers["Extract Numeric Values"]
    SchemaAnalysis --> |"enum fields"| ExtractEnums["Extract Enum Values"]
    SchemaAnalysis --> |"boolean fields"| ExtractBooleans["Extract Boolean Values"]
    
    TokenizeFields --> |"tokens"| RadixTree["RadixTree"]
    ExtractNumbers --> ZipTree["ZipTree"]
    ExtractEnums --> FlatTree["FlatTree"]
    ExtractBooleans --> BooleanIdx["Boolean Index"]
    
    SchemaAnalysis --> |"sortable fields"| ExtractSortables["Extract Sortable Values"]
    ExtractSortables --> Sorter["Sorter Component"]
```

Sources: [packages/orama/src/components/sorter.ts:43-113](packages/orama/src/components/sorter.ts:43-113), [packages/orama/src/components/defaults.ts:37-113](packages/orama/src/components/defaults.ts:37-113)

## Levenshtein Distance for Fuzzy Search

For fuzzy search capabilities, Orama implements the Levenshtein distance algorithm with optimizations for bounded computation.

### Implementation and Optimization

The Levenshtein distance implementation in Orama includes:

1. Standard Levenshtein distance calculation
2. Bounded Levenshtein calculation that returns early if the distance exceeds a tolerance
3. Special handling for prefixes and term length differences
4. Optimizations to reduce computational overhead

```mermaid
flowchart TD
    Start([Start: syncBoundedLevenshtein]) --> CheckTolerance["Check if tolerance < 0"]
    CheckTolerance --> |"Yes"| ReturnNegative["Return {distance: -1, isBounded: false}"]
    
    CheckTolerance --> |"No"| CheckExactMatch["Check if words are identical"]
    CheckExactMatch --> |"Yes"| ReturnZero["Return {distance: 0, isBounded: true}"]
    
    CheckExactMatch --> |"No"| CheckEmpty["Check for empty strings"]
    CheckEmpty --> |"Either empty"| CheckEmptyTolerance["Check if length within tolerance"]
    
    CheckEmptyTolerance --> |"Yes"| ReturnLength["Return {distance: length, isBounded: true}"]
    CheckEmptyTolerance --> |"No"| ReturnNegative
    
    CheckEmpty --> |"Neither empty"| CheckPrefix["Check for prefix relationship"]
    CheckPrefix --> |"Is prefix"| CheckDiffTolerance["Check if difference within tolerance"]
    
    CheckDiffTolerance --> |"Yes"| ReturnDiff["Return {distance: diff, isBounded: true}"]
    CheckDiffTolerance --> |"No"| ReturnNegative
    
    CheckPrefix --> |"Not prefix"| ComputeDistance["Compute matrix-based<br>Levenshtein distance"]
    
    ComputeDistance --> ReturnResult["Return {distance, isBounded: distance >= 0}"]
    
    ReturnZero --> End([End])
    ReturnNegative --> End
    ReturnLength --> End
    ReturnDiff --> End
    ReturnResult --> End
```

Sources: [packages/orama/src/components/levenshtein.ts:10-73](packages/orama/src/components/levenshtein.ts:10-73), [packages/orama/tests/levenshtein.test.ts:7-261](packages/orama/tests/levenshtein.test.ts:7-261)

## Data Type Support and Structure Selection

The following table summarizes which data structure is used for each data type in Orama:

| Data Type | Primary Data Structure | Used For |
|-----------|------------------------|----------|
| `string` | RadixTree | Full-text search, exact match filtering |
| `number` | ZipTree | Range queries, numeric comparisons |
| `boolean` | Simple maps | Boolean filters |
| `enum` | FlatTree | Categorical filters with eq, in, nin operations |
| `enum[]` | FlatTree | Array containment queries with containsAll, containsAny |
| `vector[n]` | Vector indexes | Vector similarity search |

For sortable fields (which can be strings, numbers, or booleans), the Sorter component maintains ordered lists of documents.

Sources: [packages/orama/src/components/defaults.ts:37-161](packages/orama/src/components/defaults.ts:37-161), [packages/orama/src/components/sorter.ts:82-108](packages/orama/src/components/sorter.ts:82-108)

## Serialization Support

All data structures in Orama support serialization via `toJSON()` and `fromJSON()` methods, enabling persistence and restoration of search indexes.

```mermaid
flowchart TD
    subgraph "In-Memory Structures"
        RT["RadixTree"]
        FT["FlatTree"]
        ZT["ZipTree"]
        ST["Sorter"]
    end
    
    subgraph "Serialization"
        Save["save()"]
        Load["load()"]
    end
    
    subgraph "Serialized JSON"
        RadixJSON["RadixTree JSON"]
        FlatJSON["FlatTree JSON"]
        ZipJSON["ZipTree JSON"]
        SorterJSON["Sorter JSON"]
    end
    
    RT --> |"toJSON()"| RadixJSON
    FT --> |"toJSON()"| FlatJSON
    ZT --> |"toJSON()"| ZipJSON
    ST --> |"save()"| SorterJSON
    
    RadixJSON --> |"fromJSON()"| RT
    FlatJSON --> |"fromJSON()"| FT
    ZipJSON --> |"fromJSON()"| ZT
    SorterJSON --> |"load()"| ST
    
    Save --> RT
    Save --> FT
    Save --> ZT
    Save --> ST
    
    Load --> RT
    Load --> FT
    Load --> ZT
    Load --> ST
```

Sources: [packages/orama/src/trees/radix.ts:405-443](packages/orama/src/trees/radix.ts:405-443), [packages/orama/src/trees/flat.ts:128-144](packages/orama/src/trees/flat.ts:128-144), [packages/orama/src/trees/zip.ts:245-279](packages/orama/src/trees/zip.ts:245-279), [packages/orama/src/components/sorter.ts:301-371](packages/orama/src/components/sorter.ts:301-371)

## Performance Characteristics

The data structures in Orama are designed for performance, with the following characteristics:

- **RadixTree**: O(k) lookups where k is the length of the search term, with space efficiency from sharing common prefixes
- **FlatTree**: O(1) lookups for exact matches, with linear performance for set operations
- **ZipTree**: O(log n) operations for insertion, deletion and lookups, with randomized balancing
- **Sorter**: Initial sorting cost of O(n log n), but subsequent lookups are O(1) when accessing position information

The bounding of Levenshtein distance calculations also provides significant performance improvements for fuzzy search scenarios, avoiding unnecessary computations when terms differ significantly.

Sources: [packages/orama/src/trees/radix.ts:174-238](packages/orama/src/trees/radix.ts:174-238), [packages/orama/src/components/levenshtein.ts:81-96](packages/orama/src/components/levenshtein.ts:81-96)

---

