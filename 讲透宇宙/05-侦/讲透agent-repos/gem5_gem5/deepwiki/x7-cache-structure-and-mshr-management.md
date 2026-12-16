<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Cache Structure and MSHR Management · fetched 2026-11-19 -->

# Cache Structure and MSHR Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpu/checker/cpu.cc](src/cpu/checker/cpu.cc)
- [src/cpu/minor/lsq.cc](src/cpu/minor/lsq.cc)
- [src/cpu/minor/lsq.hh](src/cpu/minor/lsq.hh)
- [src/mem/cache/Cache.py](src/mem/cache/Cache.py)
- [src/mem/cache/SConscript](src/mem/cache/SConscript)
- [src/mem/cache/base.cc](src/mem/cache/base.cc)
- [src/mem/cache/base.hh](src/mem/cache/base.hh)
- [src/mem/cache/cache.cc](src/mem/cache/cache.cc)
- [src/mem/cache/cache.hh](src/mem/cache/cache.hh)
- [src/mem/cache/cache_blk.cc](src/mem/cache/cache_blk.cc)
- [src/mem/cache/cache_blk.hh](src/mem/cache/cache_blk.hh)
- [src/mem/cache/mshr.cc](src/mem/cache/mshr.cc)
- [src/mem/cache/mshr.hh](src/mem/cache/mshr.hh)
- [src/mem/cache/mshr_queue.cc](src/mem/cache/mshr_queue.cc)
- [src/mem/cache/mshr_queue.hh](src/mem/cache/mshr_queue.hh)
- [src/mem/cache/noncoherent_cache.cc](src/mem/cache/noncoherent_cache.cc)
- [src/mem/cache/noncoherent_cache.hh](src/mem/cache/noncoherent_cache.hh)
- [src/mem/cache/queue.hh](src/mem/cache/queue.hh)
- [src/mem/cache/queue_entry.hh](src/mem/cache/queue_entry.hh)
- [src/mem/cache/replacement_policies/ReplacementPolicies.py](src/mem/cache/replacement_policies/ReplacementPolicies.py)
- [src/mem/cache/replacement_policies/SConscript](src/mem/cache/replacement_policies/SConscript)
- [src/mem/cache/replacement_policies/bip_rp.cc](src/mem/cache/replacement_policies/bip_rp.cc)
- [src/mem/cache/replacement_policies/bip_rp.hh](src/mem/cache/replacement_policies/bip_rp.hh)
- [src/mem/cache/replacement_policies/brrip_rp.cc](src/mem/cache/replacement_policies/brrip_rp.cc)
- [src/mem/cache/replacement_policies/brrip_rp.hh](src/mem/cache/replacement_policies/brrip_rp.hh)
- [src/mem/cache/replacement_policies/fifo_rp.cc](src/mem/cache/replacement_policies/fifo_rp.cc)
- [src/mem/cache/replacement_policies/fifo_rp.hh](src/mem/cache/replacement_policies/fifo_rp.hh)
- [src/mem/cache/replacement_policies/fifo_rp.test.cc](src/mem/cache/replacement_policies/fifo_rp.test.cc)
- [src/mem/cache/replacement_policies/lfu_rp.cc](src/mem/cache/replacement_policies/lfu_rp.cc)
- [src/mem/cache/replacement_policies/lfu_rp.hh](src/mem/cache/replacement_policies/lfu_rp.hh)
- [src/mem/cache/replacement_policies/lfu_rp.test.cc](src/mem/cache/replacement_policies/lfu_rp.test.cc)
- [src/mem/cache/replacement_policies/lru_rp.cc](src/mem/cache/replacement_policies/lru_rp.cc)
- [src/mem/cache/replacement_policies/lru_rp.hh](src/mem/cache/replacement_policies/lru_rp.hh)
- [src/mem/cache/replacement_policies/mru_rp.cc](src/mem/cache/replacement_policies/mru_rp.cc)
- [src/mem/cache/replacement_policies/mru_rp.hh](src/mem/cache/replacement_policies/mru_rp.hh)
- [src/mem/cache/replacement_policies/mru_rp.test.cc](src/mem/cache/replacement_policies/mru_rp.test.cc)
- [src/mem/cache/replacement_policies/random_rp.cc](src/mem/cache/replacement_policies/random_rp.cc)
- [src/mem/cache/replacement_policies/random_rp.hh](src/mem/cache/replacement_policies/random_rp.hh)
- [src/mem/cache/replacement_policies/second_chance_rp.cc](src/mem/cache/replacement_policies/second_chance_rp.cc)
- [src/mem/cache/replacement_policies/second_chance_rp.hh](src/mem/cache/replacement_policies/second_chance_rp.hh)
- [src/mem/cache/replacement_policies/tree_plru_rp.cc](src/mem/cache/replacement_policies/tree_plru_rp.cc)
- [src/mem/cache/replacement_policies/tree_plru_rp.hh](src/mem/cache/replacement_policies/tree_plru_rp.hh)
- [src/mem/cache/replacement_policies/tree_plru_rp.test.cc](src/mem/cache/replacement_policies/tree_plru_rp.test.cc)
- [src/mem/cache/replacement_policies/weighted_lru_rp.cc](src/mem/cache/replacement_policies/weighted_lru_rp.cc)
- [src/mem/cache/replacement_policies/weighted_lru_rp.hh](src/mem/cache/replacement_policies/weighted_lru_rp.hh)
- [src/mem/cache/tags/SConscript](src/mem/cache/tags/SConscript)
- [src/mem/cache/tags/Tags.py](src/mem/cache/tags/Tags.py)
- [src/mem/cache/tags/base.cc](src/mem/cache/tags/base.cc)
- [src/mem/cache/tags/base.hh](src/mem/cache/tags/base.hh)
- [src/mem/cache/tags/base_set_assoc.cc](src/mem/cache/tags/base_set_assoc.cc)
- [src/mem/cache/tags/base_set_assoc.hh](src/mem/cache/tags/base_set_assoc.hh)
- [src/mem/cache/tags/compressed_tags.cc](src/mem/cache/tags/compressed_tags.cc)
- [src/mem/cache/tags/compressed_tags.hh](src/mem/cache/tags/compressed_tags.hh)
- [src/mem/cache/tags/fa_lru.cc](src/mem/cache/tags/fa_lru.cc)
- [src/mem/cache/tags/fa_lru.hh](src/mem/cache/tags/fa_lru.hh)
- [src/mem/cache/tags/sector_blk.cc](src/mem/cache/tags/sector_blk.cc)
- [src/mem/cache/tags/sector_blk.hh](src/mem/cache/tags/sector_blk.hh)
- [src/mem/cache/tags/sector_tags.cc](src/mem/cache/tags/sector_tags.cc)
- [src/mem/cache/tags/sector_tags.hh](src/mem/cache/tags/sector_tags.hh)
- [src/mem/cache/tags/super_blk.cc](src/mem/cache/tags/super_blk.cc)
- [src/mem/cache/tags/super_blk.hh](src/mem/cache/tags/super_blk.hh)
- [src/mem/cache/write_queue.cc](src/mem/cache/write_queue.cc)
- [src/mem/cache/write_queue.hh](src/mem/cache/write_queue.hh)
- [src/mem/cache/write_queue_entry.cc](src/mem/cache/write_queue_entry.cc)
- [src/mem/cache/write_queue_entry.hh](src/mem/cache/write_queue_entry.hh)
- [src/mem/packet.cc](src/mem/packet.cc)
- [src/mem/packet.hh](src/mem/packet.hh)
- [src/mem/request.hh](src/mem/request.hh)

</details>



## Purpose and Scope

This document describes the internal structure of gem5 caches, focusing on tag store organization and Miss Status and Handling Register (MSHR) management. It covers the cache block organization, tag lookup mechanisms, and how cache misses are tracked and serviced. For information about cache coherence protocols and snooping mechanisms, see [5.2.2](). For memory controller and interconnect details, see [5.4]().

## Cache Architecture Overview

gem5's cache implementation consists of several key components that work together to implement cache functionality:

```mermaid
graph TB
    subgraph "Cache Class Hierarchy"
        BaseCache["BaseCache<br/>(src/mem/cache/base.hh:103)"]
        Cache["Cache<br/>(src/mem/cache/cache.hh:67)<br/>Coherent cache"]
        NonCoherentCache["NonCoherentCache<br/>(src/mem/cache/noncoherent_cache.hh)<br/>Simple cache"]
        
        BaseCache --> Cache
        BaseCache --> NonCoherentCache
    end
    
    subgraph "Core Components"
        Tags["BaseTags* tags<br/>(src/mem/cache/base.hh:89)<br/>Tag store"]
        MSHRQueue["MSHRQueue mshrQueue<br/>(src/mem/cache/base.hh:87)<br/>Miss handling"]
        WriteBuffer["WriteQueue writeBuffer<br/>(src/mem/cache/base.hh:88)<br/>Writeback buffer"]
        ReplacementPolicy["replacement_policy::Base*<br/>(src/mem/cache/tags/base_set_assoc.hh:88)"]
        Prefetcher["prefetch::Base* prefetcher<br/>(src/mem/cache/base.hh:92)"]
    end
    
    subgraph "Tag Store Implementations"
        FALRU["FALRU<br/>(src/mem/cache/tags/fa_lru.hh:111)<br/>Fully associative"]
        BaseSetAssoc["BaseSetAssoc<br/>(src/mem/cache/tags/base_set_assoc.hh:75)<br/>Set associative"]
        SectorTags["SectorTags<br/>(src/mem/cache/tags/sector_tags.hh)<br/>Sector cache"]
        
        Tags --> FALRU
        Tags --> BaseSetAssoc
        Tags --> SectorTags
    end
    
    BaseCache --> Tags
    BaseCache --> MSHRQueue
    BaseCache --> WriteBuffer
    BaseSetAssoc --> ReplacementPolicy
    BaseCache --> Prefetcher
    
    subgraph "MSHR Components"
        MSHR["MSHR<br/>(src/mem/cache/mshr.hh:74)"]
        TargetList["MSHR::TargetList<br/>(src/mem/cache/mshr.hh:98)"]
        Target["QueueEntry::Target<br/>(src/mem/cache/queue_entry.hh:92)"]
        
        MSHR --> TargetList
        TargetList --> Target
        MSHRQueue --> MSHR
    end
```

**Key Classes:**
- `BaseCache`: Abstract base class providing common cache functionality [src/mem/cache/base.hh:82-118]().
- `Cache`: Coherent cache implementation supporting snooping protocols [src/mem/cache/cache.hh:67-173]().
- `BaseTags`: Abstract interface for tag store implementations [src/mem/cache/tags/base.hh:73-161]().
- `MSHRQueue`: Manages outstanding cache misses [src/mem/cache/mshr_queue.hh:56-168]().

Sources: [src/mem/cache/base.hh:82-118](), [src/mem/cache/cache.hh:67-173](), [src/mem/cache/tags/base.hh:73-161](), [src/mem/cache/mshr_queue.hh:56-168]().

## Tag Store Implementations

Tag stores manage the mapping between memory addresses and cache blocks. gem5 provides several implementations including set-associative, fully-associative, and sector caches.

### Tag Store Architecture

```mermaid
graph LR
    subgraph "BaseTags Members"
        blkSize["blkSize<br/>(src/mem/cache/tags/base.hh:77)"]
        blkMask["blkMask<br/>(src/mem/cache/tags/base.hh:79)"]
        size["size<br/>(src/mem/cache/tags/base.hh:81)"]
        lookupLatency["lookupLatency<br/>(src/mem/cache/tags/base.hh:83)"]
        indexingPolicy["indexingPolicy<br/>(src/mem/cache/tags/base.hh:89)"]
        dataBlks["dataBlks[]<br/>(src/mem/cache/tags/base.hh:106)"]
    end
    
    subgraph "Core Operations"
        findBlock["findBlock()<br/>(src/mem/cache/tags/base.hh:202)"]
        accessBlock["accessBlock()<br/>(src/mem/cache/tags/base.hh:219)"]
        findVictim["findVictim()<br/>(src/mem/cache/tags/base.hh:241)"]
        insertBlock["insertBlock()<br/>(src/mem/cache/tags/base.hh:281)"]
        invalidate["invalidate()<br/>(src/mem/cache/tags/base.hh:230)"]
    end
    
    BaseTags["BaseTags"] --> blkSize
    BaseTags --> indexingPolicy
    BaseTags --> dataBlks
    
    BaseTags --> findBlock
    BaseTags --> accessBlock
    BaseTags --> findVictim
    BaseTags --> insertBlock
```

Sources: [src/mem/cache/tags/base.hh:77-281]().

### Fully Associative LRU (FALRU)

The `FALRU` class implements a fully associative cache with LRU replacement using a doubly-linked list [src/mem/cache/tags/fa_lru.hh:111]().

```mermaid
graph TB
    subgraph "FALRU Structure"
        FALRUClass["FALRU<br/>(src/mem/cache/tags/fa_lru.hh:111)"]
        blks["FALRUBlk* blks<br/>(src/mem/cache/tags/fa_lru.hh:119)<br/>Array of blocks"]
        head["FALRUBlk* head<br/>(src/mem/cache/tags/fa_lru.hh:122)<br/>MRU block"]
        tail["FALRUBlk* tail<br/>(src/mem/cache/tags/fa_lru.hh:124)<br/>LRU block"]
        tagHash["TagHash tagHash<br/>(src/mem/cache/tags/fa_lru.hh:139)<br/>Address→Block map"]
    end
    
    subgraph "FALRUBlk"
        FALRUBlk["FALRUBlk<br/>(src/mem/cache/tags/fa_lru.hh:85)"]
        prev["prev*<br/>(src/mem/cache/tags/fa_lru.hh:92)"]
        next["next*<br/>(src/mem/cache/tags/fa_lru.hh:94)"]
        inCachesMask["inCachesMask<br/>(src/mem/cache/tags/fa_lru.hh:97)"]
    end
    
    subgraph "Operations"
        moveToHead["moveToHead()<br/>(src/mem/cache/tags/fa_lru.hh:146)<br/>Promote on access"]
        moveToTail["moveToTail()<br/>(src/mem/cache/tags/fa_lru.hh:153)<br/>Demote on invalidate"]
        accessBlockFALRU["accessBlock()<br/>(src/mem/cache/tags/fa_lru.hh:186)<br/>Returns cache masks"]
    end
    
    FALRUClass --> blks
    FALRUClass --> head
    FALRUClass --> tail
    FALRUClass --> tagHash
    
    blks --> FALRUBlk
    FALRUBlk --> prev
    FALRUBlk --> next
    FALRUBlk --> inCachesMask
    
    FALRUClass --> moveToHead
    FALRUClass --> moveToTail
    FALRUClass --> accessBlockFALRU
```

**Key Features:**
- Doubly-linked list maintains LRU order [src/mem/cache/tags/fa_lru.hh:92-94]().
- Hash table provides O(1) lookup [src/mem/cache/tags/fa_lru.hh:139]().
- `inCachesMask` tracks which cache sizes a block belongs to [src/mem/cache/tags/fa_lru.hh:97]().
- `moveToHead()` promotes accessed blocks to the MRU position [src/mem/cache/tags/fa_lru.cc:237-250]().
- `tail` always points to the next victim in the `findVictim` operation [src/mem/cache/tags/fa_lru.cc:201-207]().

Sources: [src/mem/cache/tags/fa_lru.hh:85-227](), [src/mem/cache/tags/fa_lru.cc:48-220]().

### Set Associative (BaseSetAssoc)

The `BaseSetAssoc` class implements N-way set-associative caches [src/mem/cache/tags/base_set_assoc.hh:75]().

```mermaid
graph TB
    subgraph "BaseSetAssoc Structure"
        BaseSetAssocClass["BaseSetAssoc<br/>(src/mem/cache/tags/base_set_assoc.hh:75)"]
        allocAssoc["allocAssoc<br/>(src/mem/cache/tags/base_set_assoc.hh:79)<br/>Allocatable ways"]
        blksVector["vector&lt;CacheBlk&gt; blks<br/>(src/mem/cache/tags/base_set_assoc.hh:82)<br/>All cache blocks"]
        sequentialAccess["sequentialAccess<br/>(src/mem/cache/tags/base_set_assoc.hh:85)<br/>Tag/data timing"]
        replacementPolicy["replacementPolicy*<br/>(src/mem/cache/tags/base_set_assoc.hh:88)"]
    end
    
    subgraph "Access Flow"
        getPossibleEntries["indexingPolicy→<br/>getPossibleEntries()<br/>(src/mem/cache/tags/base_set_assoc.hh:176)"]
        findBlockInSet["Search set for<br/>matching tag"]
        touchReplPolicy["replacementPolicy→<br/>touch()<br/>(src/mem/cache/tags/base_set_assoc.hh:149)"]
        getVictim["replacementPolicy→<br/>getVictim()<br/>(src/mem/cache/tags/base_set_assoc.hh:185)"]
    end
    
    BaseSetAssocClass --> allocAssoc
    BaseSetAssocClass --> blksVector
    BaseSetAssocClass --> sequentialAccess
    BaseSetAssocClass --> replacementPolicy
    
    getPossibleEntries --> findBlockInSet
    findBlockInSet --> touchReplPolicy
    getVictim --> replacementPolicy
```

**Cache Access Process:**
1. `indexingPolicy->getPossibleEntries()` maps address to set [src/mem/cache/tags/base_set_assoc.hh:176]().
2. Linear search within set for matching tag [src/mem/cache/tags/base_set_assoc.hh:129]().
3. On hit, `replacementPolicy->touch()` updates replacement data [src/mem/cache/tags/base_set_assoc.hh:149]().
4. On miss, `replacementPolicy->getVictim()` selects eviction candidate [src/mem/cache/tags/base_set_assoc.hh:185]().

**Configuration Parameters:**
| Parameter | Member Variable | Description |
|-----------|----------------|-------------|
| Ways per set | `allocAssoc` | Maximum associativity [src/mem/cache/tags/base_set_assoc.hh:79](). |
| Sequential access | `sequentialAccess` | Whether tag and data accessed serially [src/mem/cache/tags/base_set_assoc.hh:85](). |
| Statistics | `stats.tagAccesses` | Incremented by associativity each access [src/mem/cache/tags/base_set_assoc.hh:134](). |
| Statistics | `stats.dataAccesses` | Depends on `sequentialAccess` mode [src/mem/cache/tags/base_set_assoc.hh:135-141](). |

Sources: [src/mem/cache/tags/base_set_assoc.hh:75-240]().

## MSHR Structure and Operation

Miss Status and Handling Registers (MSHRs) track outstanding cache misses and coalesce multiple requests to the same block.

### MSHR Class Structure

```mermaid
graph TB
    subgraph "MSHR Inheritance"
        QueueEntry["QueueEntry<br/>(src/mem/cache/queue_entry.hh:68)"]
        MSHR["MSHR<br/>(src/mem/cache/mshr.hh:74)"]
        QueueEntry --> MSHR
    end
    
    subgraph "MSHR State"
        downstreamPending["downstreamPending<br/>(src/mem/cache/mshr.hh:63)<br/>Flag from lower cache"]
        pendingModified["pendingModified<br/>(src/mem/cache/mshr.hh:64)<br/>Will become owner"]
        postInvalidate["postInvalidate<br/>(src/mem/cache/mshr.hh:64)<br/>Pending invalidation"]
        postDowngrade["postDowngrade<br/>(src/mem/cache/mshr.hh:64)<br/>Pending downgrade"]
        wasWholeLineWrite["wasWholeLineWrite<br/>(src/mem/cache/mshr.hh:65)<br/>Whole line written"]
        isForward["isForward<br/>(src/mem/cache/mshr.hh:65)<br/>Forwarded request"]
    end
    
    subgraph "Target Management"
        targets["targets<br/>(src/mem/cache/mshr.hh:66)<br/>Primary target list"]
        deferredTargets["deferredTargets<br/>(src/mem/cache/mshr.hh:66)<br/>Deferred targets"]
    end
    
    MSHR --> downstreamPending
    MSHR --> pendingModified
    MSHR --> postInvalidate
    MSHR --> postDowngrade
    MSHR --> wasWholeLineWrite
    MSHR --> isForward
    
    MSHR --> targets
    MSHR --> deferredTargets
```

**MSHR Lifecycle:**
1. **Allocation**: `allocate()` initializes MSHR for new miss [src/mem/cache/mshr.cc:304-330]().
2. **Target Addition**: `allocateTarget()` adds coalesced requests [src/mem/cache/mshr.cc:377-418]().
3. **In-Service**: `markInService()` when request sent downstream [src/mem/cache/mshr.cc:344-361]().
4. **Response Handling**: `serviceMSHRTargets()` processes response [src/mem/cache/cache.cc:699-850]().
5. **Deallocation**: `deallocate()` frees MSHR [src/mem/cache/mshr.cc:365-371]().

Sources: [src/mem/cache/mshr.hh:63-66](), [src/mem/cache/mshr.cc:62-450](), [src/mem/cache/queue_entry.hh:68-165]().

### Target List Management

Each MSHR maintains two target lists to handle coalescing and ordering:

```mermaid
graph TB
    subgraph "MSHR::TargetList"
        TargetList["TargetList<br/>(src/mem/cache/mshr.hh:73)<br/>deque&lt;Target&gt;"]
        needsWritable["needsWritable<br/>(src/mem/cache/mshr.hh:75)<br/>Any target needs write"]
        hasUpgrade["hasUpgrade<br/>(src/mem/cache/mshr.hh:76)<br/>Contains upgrade"]
        allocOnFill["allocOnFill<br/>(src/mem/cache/mshr.hh:77)<br/>Allocate on response"]
        hasFromCache["hasFromCache<br/>(src/mem/cache/mshr.hh:78)<br/>From cache request"]
        writesBitmap["writesBitmap<br/>(src/mem/cache/mshr.hh:80)<br/>Merged write tracking"]
    end
    
    subgraph "Target Structure"
        Target["Target<br/>(src/mem/cache/queue_entry.hh:92)"]
        pkt["pkt<br/>(src/mem/cache/queue_entry.hh:94)<br/>Original packet"]
        source["source<br/>(src/mem/cache/queue_entry.hh:116)<br/>FromCPU/FromSnoop/<br/>FromPrefetcher"]
        recvTime["recvTime<br/>(src/mem/cache/queue_entry.hh:99)<br/>Arrival time"]
        order["order<br/>(src/mem/cache/queue_entry.hh:103)<br/>Ordering counter"]
        markedPending["markedPending<br/>(src/mem/cache/queue_entry.hh:129)<br/>Downstream flag set"]
    end
    
    subgraph "Operations"
        add["add()<br/>(src/mem/cache/mshr.cc:160-182)<br/>Add new target"]
        updateFlags["updateFlags()<br/>(src/mem/cache/mshr.cc:77-102)<br/>Update list flags"]
        extractServiceable["extractServiceableTargets()<br/>(src/mem/cache/mshr.cc:505-595)<br/>Get ready targets"]
    end
    
    TargetList --> needsWritable
    TargetList --> hasUpgrade
    TargetList --> allocOnFill
    TargetList --> hasFromCache
    TargetList --> writesBitmap
    
    TargetList --> Target
    Target --> pkt
    Target --> source
    Target --> recvTime
    Target --> order
    Target --> markedPending
    
    TargetList --> add
    TargetList --> updateFlags
    TargetList --> extractServiceable
```

**Target Coalescing Logic:**

The `allocateTarget()` function determines whether to add to primary or deferred list based on several criteria [src/mem/cache/mshr.cc:395-417]():

| Condition | Action | Reason |
|-----------|--------|--------|
| Request is cache maintenance | Defer | Cannot coalesce with normal operations [src/mem/cache/mshr.cc:399](). |
| Existing target is cache maintenance | Defer | Current MSHR dedicated to maintenance [src/mem/cache/mshr.cc:400](). |
| Has deferred targets | Defer | Maintain ordering [src/mem/cache/mshr.cc:401](). |
| Has postInvalidate | Defer | Block state will change [src/mem/cache/mshr.cc:403](). |
| Needs writable but not pending modified | Defer | Cannot satisfy without upgrade [src/mem/cache/mshr.cc:404-405](). |
| Otherwise | Add to primary | Can coalesce with current request [src/mem/cache/mshr.cc:416-417](). |

**Write Merging:**

The `TargetList` tracks byte-level writes via `writesBitmap` [src/mem/cache/mshr.hh:80]():
- Each write updates bitmap with written byte offsets [src/mem/cache/mshr.cc:147-150]().
- `isWholeLineWrite()` checks if all bytes written [src/mem/cache/queue_entry.hh:150-153]().
- Enables whole-line write optimization [src/mem/cache/cache.cc:518-523]().

Sources: [src/mem/cache/mshr.hh:73-80](), [src/mem/cache/mshr.cc:73-260](), [src/mem/cache/queue_entry.hh:92-165]().

## MSHR Queue Management

The `MSHRQueue` class manages a pool of MSHR entries and handles allocation/deallocation:

```mermaid
graph TB
    subgraph "MSHRQueue Structure"
        MSHRQueue["MSHRQueue<br/>(src/mem/cache/mshr_queue.hh:56)"]
        allocatedList["allocatedList<br/>(src/mem/cache/queue.hh:108)<br/>In-use MSHRs"]
        readyList["readyList<br/>(src/mem/cache/queue.hh:112)<br/>Ready to send"]
        freeList["freeList<br/>(src/mem/cache/queue.hh:116)<br/>Available MSHRs"]
        allocated["allocated<br/>(src/mem/cache/queue.hh:119)<br/>Count in use"]
        reserved["reserved<br/>(src/mem/cache/queue.hh:88)<br/>Reserved entries"]
        numTarget["numTarget<br/>(src/mem/cache/mshr_queue.hh:69)<br/>Targets per MSHR"]
    end
    
    subgraph "Allocation Flow"
        allocate["allocate()<br/>(src/mem/cache/mshr_queue.cc:60-80)"]
        markInService["markInService()<br/>(src/mem/cache/mshr_queue.cc:144-178)"]
        markPending["markPending()<br/>(src/mem/cache/mshr_queue.cc:180-190)"]
        deallocate["deallocate()<br/>(src/mem/cache/mshr_queue.cc:105-142)"]
    end
    
    subgraph "State Checks"
        findMatch["findMatch()<br/>(src/mem/cache/queue.hh:181-191)<br/>Find by address"]
        isFull["isFull()<br/>(src/mem/cache/queue.hh:210-214)"]
        canPrefetch["canPrefetch()<br/>(src/mem/cache/mshr_queue.hh:130-136)"]
    end
    
    MSHRQueue --> allocatedList
    MSHRQueue --> readyList
    MSHRQueue --> freeList
    MSHRQueue --> allocated
    MSHRQueue --> reserved
    MSHRQueue --> numTarget
    
    MSHRQueue --> allocate
    MSHRQueue --> markInService
    MSHRQueue --> markPending
    MSHRQueue --> deallocate
    
    MSHRQueue --> findMatch
    MSHRQueue --> isFull
    MSHRQueue --> canPrefetch
```

**Key Functions:**

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `allocate()` | Remove MSHR from free list and initialize | [src/mem/cache/mshr_queue.cc:60-80]() |
| `markInService()` | Mark MSHR as sent downstream | [src/mem/cache/mshr_queue.cc:144-151]() |
| `markPending()` | Mark MSHR response ready to process | [src/mem/cache/mshr_queue.cc:151]() |
| `deallocate()` | Return MSHR to free list | [src/mem/cache/mshr_queue.cc:105-142]() |
| `findMatch()` | Check if address already has MSHR | [src/mem/cache/queue.hh:181-191]() |

Sources: [src/mem/cache/mshr_queue.hh:56-168](), [src/mem/cache/mshr_queue.cc:46-151](), [src/mem/cache/queue.hh:75-230]().

## Cache Block States and Data Storage

### Cache Block Structure

```mermaid
graph TB
    subgraph "CacheBlk Members"
        CacheBlk["CacheBlk<br/>(src/mem/cache/cache_blk.hh:100)"]
        tag["tag<br/>Block address"]
        data["data*<br/>Pointer to data array"]
        status["status<br/>Coherence bits:<br/>Valid, Writable,<br/>Readable, Dirty"]
        whenReady["whenReady<br/>Available time"]
        refCount["refCount<br/>Reference counter"]
    end
    
    subgraph "Coherence State Bits"
        ValidBit["ValidBit<br/>(src/mem/cache/cache_blk.hh:111)"]
        WritableBit["WritableBit<br/>(src/mem/cache/cache_blk.hh:113)"]
        ReadableBit["ReadableBit<br/>(src/mem/cache/cache_blk.hh:115)"]
        DirtyBit["DirtyBit<br/>(src/mem/cache/cache_blk.hh:117)"]
    end
    
    subgraph "Data Storage"
        BaseTags["BaseTags"]
        dataBlks["dataBlks[]<br/>(src/mem/cache/tags/base.hh:106)<br/>Flat array"]
        blkData["Block data pointer<br/>data = &amp;dataBlks[offset]"]
    end
    
    CacheBlk --> tag
    CacheBlk --> data
    CacheBlk --> status
    CacheBlk --> whenReady
    CacheBlk --> refCount
    
    status --> ValidBit
    status --> WritableBit
    status --> ReadableBit
    status --> DirtyBit
    
    BaseTags --> dataBlks
    dataBlks --> blkData
    data --> blkData
```

**Data Storage Organization:**

The `BaseTags` class allocates a single contiguous data array [src/mem/cache/tags/base.hh:106]():
```cpp
std::unique_ptr<uint8_t[]> dataBlks;
```

Individual blocks point into this array:
- `FALRU`: Sequential assignment `blks[i].data = &dataBlks[blkSize*i]` [src/mem/cache/tags/fa_lru.cc:103]().
- `BaseSetAssoc`: Sequential assignment per way [src/mem/cache/tags/base_set_assoc.cc:83-84]().

Sources: [src/mem/cache/cache_blk.hh:70-350](), [src/mem/cache/tags/base.hh:106](), [src/mem/cache/tags/fa_lru.cc:90-114]().

## Write Buffer Management

The `WriteQueue` manages writebacks and evictions separately from read misses:

```mermaid
graph LR
    subgraph "Write Queue"
        WriteQueue["WriteQueue<br/>(src/mem/cache/write_queue.hh:53)"]
        WriteQueueEntry["WriteQueueEntry<br/>(src/mem/cache/write_queue_entry.hh:60)"]
    end
    
    subgraph "Processing"
        doWritebacks["doWritebacks()<br/>(src/mem/cache/cache.cc:190-229)"]
        allocateWriteBuffer["allocateWriteBuffer()<br/>(src/mem/cache/base.cc:962-987)"]
    end
    
    WriteQueue --> WriteQueueEntry
    doWritebacks --> allocateWriteBuffer
```

**Write Buffer Purpose:**
- Decouple evictions from critical path.
- Separate resource pool from demand MSHRs [src/mem/cache/base.hh:88]().
- Prevents writebacks from blocking read misses.

Sources: [src/mem/cache/write_queue.hh:53-85](), [src/mem/cache/write_queue_entry.hh:60-180](), [src/mem/cache/cache.cc:190-263]().

---

