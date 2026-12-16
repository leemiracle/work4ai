<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page TLB Implementation · fetched 2026-11-19 -->

# TLB Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/arch/arm/ArmMMU.py](src/arch/arm/ArmMMU.py)
- [src/arch/arm/ArmTLB.py](src/arch/arm/ArmTLB.py)
- [src/arch/arm/mmu.cc](src/arch/arm/mmu.cc)
- [src/arch/arm/mmu.hh](src/arch/arm/mmu.hh)
- [src/arch/arm/pagetable.cc](src/arch/arm/pagetable.cc)
- [src/arch/arm/pagetable.hh](src/arch/arm/pagetable.hh)
- [src/arch/arm/table_walker.cc](src/arch/arm/table_walker.cc)
- [src/arch/arm/table_walker.hh](src/arch/arm/table_walker.hh)
- [src/arch/arm/tlb.cc](src/arch/arm/tlb.cc)
- [src/arch/arm/tlb.hh](src/arch/arm/tlb.hh)
- [src/arch/arm/tlbi_op.cc](src/arch/arm/tlbi_op.cc)
- [src/arch/arm/tlbi_op.hh](src/arch/arm/tlbi_op.hh)
- [src/arch/sparc/tlb.cc](src/arch/sparc/tlb.cc)
- [src/arch/sparc/tlb.hh](src/arch/sparc/tlb.hh)
- [src/arch/x86/X86TLB.py](src/arch/x86/X86TLB.py)
- [src/arch/x86/faults.cc](src/arch/x86/faults.cc)
- [src/arch/x86/faults.hh](src/arch/x86/faults.hh)
- [src/arch/x86/isa/insts/general_purpose/flags/set_and_clear.py](src/arch/x86/isa/insts/general_purpose/flags/set_and_clear.py)
- [src/arch/x86/isa/insts/general_purpose/system_calls.py](src/arch/x86/isa/insts/general_purpose/system_calls.py)
- [src/arch/x86/isa/insts/romutil.py](src/arch/x86/isa/insts/romutil.py)
- [src/arch/x86/pagetable_walker.cc](src/arch/x86/pagetable_walker.cc)
- [src/arch/x86/pagetable_walker.hh](src/arch/x86/pagetable_walker.hh)
- [src/arch/x86/tlb.cc](src/arch/x86/tlb.cc)
- [src/arch/x86/tlb.hh](src/arch/x86/tlb.hh)

</details>



## Purpose and Scope

This page documents the TLB (Translation Lookaside Buffer) implementation in gem5, focusing primarily on the ARM and x86 architectures. It covers TLB structure, entry management (`TlbEntry`), lookup operations, insertion policies, and invalidation mechanisms. The TLB caches virtual-to-physical address translations to accelerate memory access. For information about page table walking when TLB misses occur, see [Page Table Walking](#5.3.2).

## TLB Class Architecture

The TLB implementation consists of a hierarchy with `BaseTLB` as the abstract base and ISA-specific concrete implementations (e.g., `ArmISA::TLB`, `X86ISA::TLB`).

```mermaid
classDiagram
    class BaseTLB {
        <<abstract>>
        +translateAtomic()*
        +translateTiming()*
        +flushAll()*
        +demapPage()*
    }
    
    class ArmTLB["ArmISA::TLB"] {
        -Table table
        -int size
        -bool isStage2
        -TableWalker* tableWalker
        -std::set~Addr~ observedPageSizes
        +lookup(Lookup)
        +multiLookup(Lookup)
        +insert(Lookup, TlbEntry)
        +flush(TLBIOp)
    }
    
    class X86TLB["X86ISA::TLB"] {
        -std::vector~TlbEntry~ tlb
        -TlbEntryTrie trie
        -Walker* walker
        -uint64_t lruSeq
        +lookup(Addr, bool)
        +insert(Addr, TlbEntry, uint64_t)
        +evictLRU()
    }
    
    class ArmTable["ArmISA::TLB::Table"] {
        -TlbEntry* prev
        +accessEntry(KeyType)
        +findEntry(KeyType)
    }
    
    BaseTLB <|-- ArmTLB
    BaseTLB <|-- X86TLB
    ArmTLB *-- ArmTable
```

**Sources:** [src/arch/arm/tlb.hh:104-311](), [src/arch/x86/tlb.hh:60-184](), [src/arch/arm/tlb.cc:101-136]()

### TLB Configuration

TLBs are configured via Python parameters. ARM TLBs support complex indexing and replacement policies, while x86 TLBs typically use a fixed size with LRU eviction managed by a `TlbEntryTrie`.

| Parameter | ISA | Type | Description |
|-----------|-----|------|-------------|
| `size` | ARM/x86 | Int | Number of TLB entries |
| `assoc` | ARM | Int | Associativity |
| `is_stage2` | ARM | Bool | Stage 2 TLB for virtualization |
| `walker` | x86 | Walker | Pointer to the x86 Page Table Walker |

**Sources:** [src/arch/arm/ArmTLB.py:72-84](), [src/arch/x86/X86TLB.py:44-45]()

## TlbEntry Structure

Each `TlbEntry` stores a translation along with metadata for matching and permission checking.

### ARM TlbEntry
ARM entries support both complete and partial translations (for walk caching).
- **Matching:** `vpn`, `asid`, `vmid`, `ss` (security state), and `regime` [src/arch/arm/pagetable.hh:232-260]().
- **Attributes:** `pfn`, `ap` (access permissions), `xn` (execute never), and memory attributes like `shareable` [src/arch/arm/pagetable.hh:265-310]().

### x86 TlbEntry
x86 entries are optimized for the x86 memory model and use a `TrieHandle` for fast lookup in the `TlbEntryTrie`.
- **Fields:** `vaddr`, `paddr`, `logBytes` (page size), and `global` bit [src/arch/x86/pagetable.hh:65-100]().
- **LRU:** `lruSeq` tracks usage order for eviction [src/arch/x86/tlb.hh:108]().

**Sources:** [src/arch/arm/pagetable.hh:232-344](), [src/arch/x86/pagetable.hh:65-100]()

## TLB Lookup Operations

### ARM Lookup Flow
ARM performs a lookup by iterating through `observedPageSizes` to handle multiple page sizes (4KB, 16KB, 64KB, etc.) [src/arch/arm/tlb.cc:157-161](). The `TLB::Table::accessEntry` method first checks a `prev` pointer for locality, then iterates through possible entries provided by the `indexingPolicy` [src/arch/arm/tlb.cc:62-89]().

```mermaid
flowchart TD
    Start["TLB::lookup(Lookup)"] --> IterateSizes["Iterate observedPageSizes"]
    IterateSizes --> TableAccess["table.accessEntry(key)"]
    TableAccess --> PrevCheck{"prev entry matches?"}
    PrevCheck -- Yes --> ReturnPrev["Return prev entry"]
    PrevCheck -- No --> IndexPolicy["indexingPolicy->getPossibleEntries(key)"]
    IndexPolicy --> ForEachCandidate["For each candidate entry"]
    ForEachCandidate --> MatchCheck{"entry->N == key.pageSize && entry->match(key)?"}
    MatchCheck -- Yes --> ReturnEntry["Return entry"]
    MatchCheck -- No --> NextCandidate{"More candidates?"}
    NextCandidate -- Yes --> ForEachCandidate
    NextCandidate -- No --> NextSize{More sizes?}
    NextSize -->|Yes| IterateSizes
    NextSize -->|No| ReturnNull["Return nullptr"]
```
**Sources:** [src/arch/arm/tlb.cc:62-89](), [src/arch/arm/tlb.cc:149-205]()

### x86 Lookup Flow
x86 uses a `TlbEntryTrie` for O(1) or O(log N) lookup based on the virtual address [src/arch/x86/tlb.cc:136-142]().
- **PCID Support:** The virtual address is concatenated with the PCID (Process-Context Identifier) using `concAddrPcid` before insertion/lookup to prevent conflicts between processes [src/arch/x86/tlb.cc:100-107]().

**Sources:** [src/arch/x86/tlb.cc:136-142](), [src/arch/x86/tlb.hh:80-83]()

## TLB Insertion and Eviction

### ARM Insertion
ARM insertions use a replacement policy (e.g., `LRURP`) to find a victim entry in the `AssociativeCache` table [src/arch/arm/tlb.cc:244-259]().

### x86 Insertion and LRU Eviction
If the x86 TLB is full, `evictLRU()` is called to remove the entry with the lowest `lruSeq` [src/arch/x86/tlb.cc:82-97]().

```mermaid
flowchart TD
    Insert["X86ISA::TLB::insert(vpn, entry, pcid)"] --> Concatenate["vpn = concAddrPcid(vpn, pcid)"]
    Concatenate --> TrieCheck["trie.lookup(vpn)"]
    TrieCheck --> Exists{Already exists?}
    Exists -->|Yes| ReturnOld["Return existing entry"]
    Exists -->|No| Capacity{freeList.empty()?}
    Capacity -->|Yes| Evict["evictLRU()"]
    Capacity -->|No| Pop["Get entry from freeList"]
    Evict --> Pop
    Pop --> UpdateEntry["*newEntry = entry; newEntry->lruSeq = nextSeq(); newEntry->vaddr = vpn;"]
    UpdateEntry --> TrieInsert["trie.insert(vpn, size_bits, newEntry)"]
    TrieInsert --> ReturnNew["Return newEntry"]
```
**Sources:** [src/arch/x86/tlb.cc:99-133]()

## TLB Invalidation

### ARM Invalidation (TLBI)
ARM invalidation is driven by `TLBIOp` objects which represent various architectural invalidation instructions (e.g., `TLBI ALL`, `TLBI MVA`) [src/arch/arm/tlbi_op.hh:57-80]().
- `MMU::flush(TLBIOp)` iterates through all TLBs (instruction, data, unified) and applies the match criteria [src/arch/arm/mmu.cc:208-216]().
- Range-based invalidation (`TLBIRMVA`) is supported for FEAT_TLBIRANGE [src/arch/arm/tlbi_op.hh:456]().
- The `TLB::Table::invalidatePrev` method is used to clear the `prev` pointer if the invalidated entry matches the cached one [src/arch/arm/tlb.cc:94-98]().

### x86 Invalidation
- `flushAll()`: Removes all entries from the trie and moves them to the `freeList` [src/arch/x86/tlb.cc:145-155]().
- `flushNonGlobal()`: Invalidates entries where the `global` bit is not set [src/arch/x86/tlb.cc:164-174]().
- `demapPage(va, asn)`: Invalidates a specific virtual address [src/arch/x86/tlb.cc:177-185](). This is called by `PageFault::invoke` to ensure stale TLB entries are removed before handling a page fault [src/arch/x86/faults.cc:140-141]().

**Sources:** [src/arch/arm/tlb.cc:94-98](), [src/arch/arm/tlb.cc:286-322](), [src/arch/x86/tlb.cc:145-185](), [src/arch/arm/mmu.cc:208-216](), [src/arch/x86/faults.cc:140-141]()

## Multi-Level TLB and Walk Caches

### ARM Walk Cache
ARM TLBs can cache partial translations from intermediate levels of the page table walk (L0-L3). This is enabled by setting `partial_levels` in the configuration [src/arch/arm/tlb.cc:111-133]().
- `_walkCache` is set to true if any partial level is configured and it's not the last lookup level [src/arch/arm/tlb.cc:126-128]().
- `multiLookup` and `multiInsert` allow entries to propagate through a hierarchy of TLBs [src/arch/arm/tlb.cc:208-229](), [src/arch/arm/tlb.cc:261-273]().

### SPARC TLB
SPARC implements a 64-entry TLB with a `used` bit replacement policy. If all entries have the `used` bit set, they are cleared except for the most recently inserted one [src/arch/sparc/tlb.cc:187-192](). The `TLB` class manages a `lookupTable` (a map of `TlbRange` to `TlbEntry*`) and a `freeList` [src/arch/sparc/tlb.cc:60-85]().

**Sources:** [src/arch/arm/tlb.cc:111-133](), [src/arch/sparc/tlb.cc:60-85](), [src/arch/sparc/tlb.cc:187-192]()

---

