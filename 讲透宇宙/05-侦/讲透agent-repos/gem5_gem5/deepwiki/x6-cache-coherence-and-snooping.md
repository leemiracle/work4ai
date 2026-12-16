<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · extra page Cache Coherence and Snooping · fetched 2026-11-19 -->

# Cache Coherence and Snooping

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
- [src/mem/cache/mshr.cc](src/mem/cache/mshr.cc)
- [src/mem/cache/mshr.hh](src/mem/cache/mshr.hh)
- [src/mem/cache/mshr_queue.cc](src/mem/cache/mshr_queue.cc)
- [src/mem/cache/mshr_queue.hh](src/mem/cache/mshr_queue.hh)
- [src/mem/cache/noncoherent_cache.cc](src/mem/cache/noncoherent_cache.cc)
- [src/mem/cache/noncoherent_cache.hh](src/mem/cache/noncoherent_cache.hh)
- [src/mem/cache/queue.hh](src/mem/cache/queue.hh)
- [src/mem/cache/queue_entry.hh](src/mem/cache/queue_entry.hh)
- [src/mem/cache/tags/SConscript](src/mem/cache/tags/SConscript)
- [src/mem/cache/tags/Tags.py](src/mem/cache/tags/Tags.py)
- [src/mem/cache/tags/base.cc](src/mem/cache/tags/base.cc)
- [src/mem/cache/tags/base.hh](src/mem/cache/tags/base.hh)
- [src/mem/cache/tags/base_set_assoc.cc](src/mem/cache/tags/base_set_assoc.cc)
- [src/mem/cache/tags/base_set_assoc.hh](src/mem/cache/tags/base_set_assoc.hh)
- [src/mem/cache/tags/fa_lru.cc](src/mem/cache/tags/fa_lru.cc)
- [src/mem/cache/tags/fa_lru.hh](src/mem/cache/tags/fa_lru.hh)
- [src/mem/cache/tags/sector_tags.cc](src/mem/cache/tags/sector_tags.cc)
- [src/mem/cache/tags/sector_tags.hh](src/mem/cache/tags/sector_tags.hh)
- [src/mem/cache/write_queue.cc](src/mem/cache/write_queue.cc)
- [src/mem/cache/write_queue.hh](src/mem/cache/write_queue.hh)
- [src/mem/cache/write_queue_entry.cc](src/mem/cache/write_queue_entry.cc)
- [src/mem/cache/write_queue_entry.hh](src/mem/cache/write_queue_entry.hh)
- [src/mem/coherent_xbar.cc](src/mem/coherent_xbar.cc)
- [src/mem/coherent_xbar.hh](src/mem/coherent_xbar.hh)
- [src/mem/noncoherent_xbar.cc](src/mem/noncoherent_xbar.cc)
- [src/mem/noncoherent_xbar.hh](src/mem/noncoherent_xbar.hh)
- [src/mem/packet.cc](src/mem/packet.cc)
- [src/mem/packet.hh](src/mem/packet.hh)
- [src/mem/request.hh](src/mem/request.hh)
- [src/mem/snoop_filter.cc](src/mem/snoop_filter.cc)
- [src/mem/snoop_filter.hh](src/mem/snoop_filter.hh)
- [src/mem/xbar.cc](src/mem/xbar.cc)
- [src/mem/xbar.hh](src/mem/xbar.hh)

</details>



## Purpose and Scope

This document describes how gem5's classic memory system implements cache coherence using snooping protocols. It covers the packet flags used for coherence coordination, the mechanisms for handling snoop requests and responses, and the state transitions that maintain coherence across the cache hierarchy.

For information about Ruby's directory-based coherence protocols, see [Ruby Memory System](#5.2.3). For details on cache structure and MSHR management, see [Cache Structure and MSHR Management](#5.2.1). For the Packet and Request transaction model, see [Packet and Request Transaction Model](#5.1).

## Coherence Protocol Overview

The classic memory system implements a snooping-based coherence protocol where caches monitor memory transactions on interconnects. The protocol maintains coherence through:

- **Snoop requests**: Caches observe requests from other caches and respond appropriately.
- **Coherence flags**: Packet flags coordinate state transitions and data transfers.
- **Invalidation/downgrade**: Caches invalidate or downgrade their copies when others need exclusive access.
- **Express snoops**: Fast invalidation mechanism for handling Owned state transitions.

The implementation follows MOESI-like semantics where blocks can be in Modified (exclusive dirty), Owned (shared dirty), Exclusive (exclusive clean), Shared (shared clean), or Invalid states.

**Sources:** [src/mem/cache/cache.cc:78-152](), [src/mem/cache/base.cc:1-46]()

## Coherence Packet Flags

The `Packet` class defines several flags specifically for coherence coordination. These flags are set and checked as packets traverse the cache hierarchy to maintain correct coherence state.

### Key Coherence Flags

| Flag | Purpose | Set By | Checked By |
|------|---------|--------|------------|
| `HAS_SHARERS` | Indicates block has sharers in upper caches | Upstream caches during snoop | Caches handling fills |
| `CACHE_RESPONDING` | A cache is responding with data | Responding cache | All caches on path |
| `RESPONDER_HAD_WRITABLE` | Responder had writable copy before responding | Responding cache with Modified/Exclusive | Requesting cache |
| `EXPRESS_SNOOP` | Fast invalidation snoop, bypasses flow control | Cache needing to invalidate others | Interconnects and caches |
| `BLOCK_CACHED` | Block remains cached above during writeback | Cache doing writeback | Snoop filters |
| `WRITE_THROUGH` | Writeback should propagate downstream | Intermediate caches | Downstream caches |

**Sources:** [src/mem/packet.hh:300-364](), [src/mem/cache/cache.cc:78-152]()

### Flag Interactions in satisfyRequest()

The `Cache::satisfyRequest()` function coordinates coherence flag setting based on the block state and request type.

```mermaid
graph TD
    subgraph "satisfyRequest() Logic"
        Entry["Cache::satisfyRequest(pkt, blk)"]
        IsRead["pkt->isRead()?"]
        FromCache["pkt->fromCache()?"]
        NeedsWritable["pkt->needsWritable()?"]
        
        Entry --> IsRead
        IsRead -->|Yes| FromCache
        FromCache -->|Yes| NeedsWritable
        
        NeedsWritable -->|Yes| CheckDirty1["blk->isSet(CacheBlk::DirtyBit)?<br/>[src/mem/cache/cache.cc:98]()"]
        CheckDirty1 -->|Yes| SetCacheResp1["pkt->setCacheResponding()<br/>blk->clearCoherenceBits(CacheBlk::DirtyBit)<br/>[src/mem/cache/cache.cc:99-100]()"]
        
        NeedsWritable -->|No| CheckWritable["blk->isSet(CacheBlk::WritableBit)?<br/>[src/mem/cache/cache.cc:102]()"]
        CheckWritable -->|Yes, no pending_downgrade| CheckDirty2["blk->isSet(CacheBlk::DirtyBit)?<br/>[src/mem/cache/cache.cc:115]()"]
        CheckDirty2 -->|Yes| SetCacheResp2["pkt->setCacheResponding()<br/>blk->clearCoherenceBits(CacheBlk::DirtyBit)<br/>[src/mem/cache/cache.cc:120-137]()"]
        CheckDirty2 -->|No| NoAction["No flag changes"]
        
        CheckWritable -->|No or has sharers| SetSharers["pkt->setHasSharers()<br/>[src/mem/cache/cache.cc:149]()"]
    end
    
    subgraph "Response Processing in handleFill()"
        Response["BaseCache::handleFill()"]
        CheckHasSharers["pkt->hasSharers()?"]
        CheckCacheResp["pkt->cacheResponding()?"]
        
        Response --> CheckHasSharers
        CheckHasSharers -->|Yes| SharedState["Allocate in Shared<br/>ReadableBit only"]
        CheckHasSharers -->|No| CheckResp
        CheckResp --> Exclusive:"pkt->cacheResponding() &&<br/>pkt->responderHadWritable()"
        CheckResp --> Shared: "Otherwise"
        
        Exclusive --> Modified: "pkt->hasData() && dirty"
        Exclusive --> CleanExclusive: "pkt->hasData() && clean"
        
        Shared: "ReadableBit set"
        CleanExclusive: "ReadableBit + WritableBit"
        Modified: "ReadableBit + WritableBit + DirtyBit"
```

**Key Implementation Points:**
- [src/mem/cache/cache.cc:90-101](): For `needsWritable()` requests (like `MemCmd::ReadExReq` or `MemCmd::SCUpgradeFailReq`), if the block is dirty, the cache sets `pkt->setCacheResponding()` and clears the `CacheBlk::DirtyBit` locally.
- [src/mem/cache/cache.cc:102-146](): For read requests where the block is writable, the cache can pass a writable copy if no other cache has sharers and no downgrade is pending. If the block is dirty, `pkt->setCacheResponding()` is set, and the `CacheBlk::DirtyBit` is cleared.
- [src/mem/cache/cache.cc:148-150](): Otherwise, `pkt->setHasSharers()` is set, indicating a shared copy is supplied.

**Sources:** [src/mem/cache/cache.cc:78-153](), [src/mem/cache/base.cc:1239-1366]()

## Snoop Request Processing

When a cache receives a request that may affect coherence (e.g., `MemCmd::ReadExReq`, `MemCmd::UpgradeReq`), other caches must snoop the request and take appropriate action.

### Snoop Flow in Cache Hierarchy

```mermaid
graph TD
    CPU["CPU Request:<br/>ReadExReq"]
    L1["BaseCache::recvTimingReq<br/>[src/mem/cache/base.cc:1780]()"]
    CoherentXBar["CoherentXBar::recvTimingReq<br/>[src/mem/coherent_xbar.cc:149]()"]
    SnoopFilter["SnoopFilter::lookupRequest<br/>[src/mem/snoop_filter.cc:67]()"]
    HandleSnoop["Cache::handleSnoop<br/>[src/mem/cache/cache.cc:137]()"]
    CheckBlock["BaseTags::findBlock<br/>[src/mem/cache/tags/base.cc:82]()"]
    SetFlags["pkt->setCacheResponding()<br/>[src/mem/cache/cache.cc:99]()"]
    InvalidateLocal["BaseCache::invalidateBlock<br/>[src/mem/cache/base.cc:1153]()"]
    
    CPU --> L1
    L1 --> CoherentXBar
    CoherentXBar --> SnoopFilter
    SnoopFilter --> HandleSnoop
    HandleSnoop --> CheckBlock
    CheckBlock -->|"Yes, block found"| SetFlags
    SetFlags --> InvalidateLocal
```

**Sources:** [src/mem/cache/cache.cc:418-489](), [src/mem/cache/base.cc:1153-1237](), [src/mem/coherent_xbar.cc:149-200]()

### Snoop Handling Implementation

The `Cache::handleSnoop()` method processes incoming snoop requests and coordinates coherence actions. This is called during `recvTimingSnoopReq` and `recvAtomicSnoop`.

**Function Signature and Core Logic:**
`uint32_t handleSnoop(PacketPtr pkt, CacheBlk *blk, bool is_timing, bool is_deferred, bool pending_inval)` [src/mem/cache/cache.hh:137-138]()

**Processing Steps:**
1.  **Block Lookup**: `tags->findBlock()` searches for the snooped address [src/mem/cache/tags/base.cc:82-98]().
2.  **State Interrogation**: Checks `blk->isValid()`, `blk->isDirty()`, and `blk->isWritable()` [src/mem/cache/cache_blk.hh:85-89]().
3.  **Response Flag Setting**:
    -   `pkt->setCacheResponding()` if the block is Modified/Owned and supplying data [src/mem/cache/cache.cc:99]().
    -   `pkt->setHasSharers()` if the block exists but is shared [src/mem/cache/cache.cc:149]().
4.  **Local State Updates**:
    -   `invalidateBlock(blk)` for exclusive requests (`pkt->needsWritable()`) [src/mem/cache/base.cc:1153]().
    -   `blk->clearCoherenceBits(CacheBlk::WritableBit)` to downgrade Exclusive to Shared.

**Sources:** [src/mem/cache/cache.cc:137-158](), [src/mem/cache/base.cc:1153-1237](), [src/mem/cache/cache_blk.hh:50-75]()

## State Transitions on Cache Fills

When a cache receives a response, it determines the final coherence state in `BaseCache::handleFill()`.

**Title: MOESI State Assignment in handleFill()**
```mermaid
stateDiagram-v2
    [*] --> CheckFlags: "BaseCache::handleFill()"
    
    CheckFlags --> HasSharers: "pkt->hasSharers()?<br/>[src/mem/cache/base.cc:1253]()"
    HasSharers --> Shared: "Yes"
    HasSharers --> CheckResp: "No"
    
    CheckResp --> Exclusive: "pkt->cacheResponding() &&<br/>pkt->responderHadWritable()<br/>[src/mem/cache/base.cc:1260]()"
    CheckResp --> Shared: "Otherwise"
    
    Exclusive --> Modified: "pkt->hasData() && dirty"
    Exclusive --> CleanExclusive: "pkt->hasData() && clean"
    
    Shared: "ReadableBit set"
    CleanExclusive: "ReadableBit + WritableBit"
    Modified: "ReadableBit + WritableBit + DirtyBit"
```

**Implementation Details:**
- [src/mem/cache/base.cc:1253-1258](): If `pkt->hasSharers()` is true, the block is allocated in Shared state (only `CacheBlk::ReadableBit`).
- [src/mem/cache/base.cc:1260-1275](): If no sharers, and the responder had a writable copy (`pkt->cacheResponding()` and `pkt->responderHadWritable()`), the block is promoted to Exclusive or Modified.
- [src/mem/cache/cache_blk.hh:150-175](): State is managed via `setCoherenceBits` and `clearCoherenceBits`.

**Sources:** [src/mem/cache/base.cc:1239-1366](), [src/mem/cache/cache_blk.hh:50-75]()

## Express Snoop Mechanism

Express snoops are a special fast-path mechanism used to handle the transition from Owned to Modified state. When a cache has a block in Owned state (dirty but shared), and another cache requests exclusive access, an express snoop quickly invalidates all other copies.

**Trigger Condition in Cache::recvTimingReq():**
The express snoop is created when `pkt->cacheResponding()` is true, `pkt->needsWritable()` is true, but `pkt->responderHadWritable()` is false [src/mem/cache/cache.cc:425-450]().

**Implementation:**
- [src/mem/cache/cache.cc:454](): A new packet is created with the `EXPRESS_SNOOP` flag.
- [src/mem/cache/cache.cc:458](): Latency is set to 0 (`headerDelay = payloadDelay = 0`).
- [src/mem/cache/cache.cc:471](): The packet is sent immediately via `memSidePort.sendTimingReq()`.

**Sources:** [src/mem/cache/cache.cc:425-486](), [src/mem/packet.hh:314-315]()

## Writeback Coherence

Writebacks require coordination with snoop filters to ensure that entries are not prematurely removed if upper caches still hold a copy.

### BLOCK_CACHED Flag
When a cache writes back a dirty block but the block is still cached in an upper-level cache, the `BLOCK_CACHED` flag is set.

**Writeback Processing in doWritebacks():**
- [src/mem/cache/cache.cc:200](): `isCachedAbove(wbPkt)` queries upper caches.
- [src/mem/cache/cache.cc:201-207](): `MemCmd::CleanEvict` packets are deleted if the block is still cached above.
- [src/mem/cache/cache.cc:218](): `wbPkt->setBlockCached()` is called for `MemCmd::WritebackDirty` packets if the block remains in an upper cache.

**Sources:** [src/mem/cache/cache.cc:191-230](), [src/mem/cache/cache.cc:158-160]()

## Integration with Snoop Filters

The `SnoopFilter` optimizes coherence by tracking which ports hold copies of a cache line.

**Title: Snoop Filter Lookup and Update**
```mermaid
graph TD
    Entry["SnoopFilter::lookupRequest<br/>[src/mem/snoop_filter.cc:67]()"]
    Hit["sf_it != cachedLocations.end()"]
    Alloc["allocate?"]
    
    Entry --> Hit
    Hit -->|No| Alloc
    Alloc -->|Yes| Create["cachedLocations.emplace<br/>[src/mem/snoop_filter.cc:100]()"]
    
    Hit -->|Yes| Update["sf_item.requested |= req_port<br/>[src/mem/snoop_filter.cc:109]()"]
    Create --> Update
    
    Update --> Return["maskToPortList(interested & ~req_port)<br/>[src/mem/snoop_filter.cc:112]()"]
```

**Implementation Details:**
- [src/mem/snoop_filter.cc:67-157](): `lookupRequest` determines which ports need to receive a snoop.
- [src/mem/snoop_filter.cc:80](): `portToMask` converts a `ResponsePort` to a bitmask for tracking.
- [src/mem/snoop_filter.cc:149-154](): For evictions, if `isBlockCached()` is false, the port is removed from the `holder` mask.

**Sources:** [src/mem/snoop_filter.cc:55-160](), [src/mem/snoop_filter.hh:1-50]()

---

