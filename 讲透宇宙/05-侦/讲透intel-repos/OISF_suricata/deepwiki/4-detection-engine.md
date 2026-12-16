<!-- source: DeepWiki mcp.deepwiki.com · repo OISF/suricata · page 4 Detection Engine · fetched 2026-11-19 -->

# Detection Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rust/src/encryption.rs](rust/src/encryption.rs)
- [rust/src/quic/detect.rs](rust/src/quic/detect.rs)
- [rust/src/quic/quic.rs](rust/src/quic/quic.rs)
- [rust/src/ssh/detect.rs](rust/src/ssh/detect.rs)
- [src/Makefile.am](src/Makefile.am)
- [src/detect-engine-alert.c](src/detect-engine-alert.c)
- [src/detect-engine-alert.h](src/detect-engine-alert.h)
- [src/detect-engine-analyzer.c](src/detect-engine-analyzer.c)
- [src/detect-engine-analyzer.h](src/detect-engine-analyzer.h)
- [src/detect-engine-build.c](src/detect-engine-build.c)
- [src/detect-engine-loader.c](src/detect-engine-loader.c)
- [src/detect-engine-mpm.c](src/detect-engine-mpm.c)
- [src/detect-engine-mpm.h](src/detect-engine-mpm.h)
- [src/detect-engine-prefilter.c](src/detect-engine-prefilter.c)
- [src/detect-engine-prefilter.h](src/detect-engine-prefilter.h)
- [src/detect-engine-register.c](src/detect-engine-register.c)
- [src/detect-engine-register.h](src/detect-engine-register.h)
- [src/detect-engine-siggroup.c](src/detect-engine-siggroup.c)
- [src/detect-engine-tag.h](src/detect-engine-tag.h)
- [src/detect-engine.c](src/detect-engine.c)
- [src/detect-engine.h](src/detect-engine.h)
- [src/detect-parse.c](src/detect-parse.c)
- [src/detect.c](src/detect.c)
- [src/detect.h](src/detect.h)
- [src/runmode-unittests.c](src/runmode-unittests.c)
- [src/tests/detect-engine-alert.c](src/tests/detect-engine-alert.c)
- [src/util-lua-ssh.c](src/util-lua-ssh.c)

</details>



The Detection Engine is Suricata's core IDS/IPS component responsible for evaluating packets and application layer transactions against loaded rules (signatures) to generate alerts or apply actions. It implements a multi-stage pipeline that optimizes performance through signature grouping, prefiltering, and multi-pattern matching.

**Related Pages:**
- For details on the detection pipeline execution and inspection engines, see [Detection Engine Framework](#4.1)
- For information on the signature table and keyword registration system, see [Signature Registration and Management](#4.2)
- For rule syntax and keyword documentation, see [Rule Language and Keywords](#4.3)
- For packet processing flow before detection, see [Packet Processing Pipeline](#3)
- For application layer parsing that feeds detection, see [Application Layer Parsing](#5)

## Architecture Overview

The Detection Engine consists of several interconnected subsystems that work together to efficiently match rules against network traffic.

```mermaid
graph TB
    subgraph "Rule Loading"
        RULEFILE["Rule Files<br/>(*.rules)"]
        PARSER["Rule Parser<br/>SigParse"]
        SIGTABLE["Signature Table<br/>sigmatch_table[]"]
        SIGLIST["Signature List<br/>DetectEngineCtx->sig_list"]
    end
    
    subgraph "Engine Build Phase"
        ANALYZER["Rule Analyzer<br/>EngineAnalysisCtx"]
        BUILDER["Signature Builder<br/>SigGroupBuild2"]
        IPONLY["IP-Only Engine<br/>IPOnlyCIDRItem"]
        GROUPING["Signature Grouping<br/>SigGroupHead"]
        MPM["MPM Initialization<br/>MpmCtx"]
        PREFILTER["Prefilter Setup<br/>PrefilterEngine"]
    end
    
    subgraph "Runtime Detection"
        PACKET["Packet Input<br/>Packet *p"]
        IPCHECK["IP-Only Check<br/>IPOnlyMatchPacket"]
        GETSGH["Get SigGroupHead<br/>SigMatchSignaturesGetSgh"]
        RUNPREFILTER["Run Prefilters<br/>DetectRunPrefilterPkt"]
        PKTRULES["Packet Rules<br/>DetectRulePacketRules"]
        TXRULES["Transaction Rules<br/>DetectRunTx"]
        ALERT["Alert Generation<br/>PacketAlertAppend"]
    end
    
    RULEFILE --> PARSER
    PARSER --> SIGLIST
    SIGTABLE --> PARSER
    
    SIGLIST --> ANALYZER
    ANALYZER --> BUILDER
    BUILDER --> IPONLY
    BUILDER --> GROUPING
    BUILDER --> MPM
    BUILDER --> PREFILTER
    
    PACKET --> IPCHECK
    IPCHECK --> GETSGH
    GETSGH --> RUNPREFILTER
    RUNPREFILTER --> PKTRULES
    PKTRULES --> TXRULES
    TXRULES --> ALERT
    
    IPONLY -.used by.-> IPCHECK
    GROUPING -.used by.-> GETSGH
    MPM -.used by.-> RUNPREFILTER
    PREFILTER -.used by.-> RUNPREFILTER
```

**Sources:** [src/detect-engine.c:1-300](), [src/detect.c:1-250](), [src/detect-engine-build.c:1-100]()

### Core Data Structures

The Detection Engine's primary data structures organize rules for efficient matching:

| Structure | Purpose | Location |
|-----------|---------|----------|
| `DetectEngineCtx` | Global detection engine context containing all rules and configuration | [src/detect.h:850-1050]() |
| `Signature` | Individual rule representation with match conditions and metadata | [src/detect.h:668-751]() |
| `SigGroupHead` | Group of signatures sharing protocol/port/direction characteristics | [src/detect.h:1308-1388]() |
| `SigTableElmt` | Keyword registration entry in the signature table | [src/detect.h:1422-1470]() |
| `SigMatch` | Single match condition within a signature (linked list) | [src/detect.h:355-361]() |
| `DetectEngineThreadCtx` | Per-thread detection state and match queue | [src/detect.h:1089-1194]() |

**Sources:** [src/detect.h:668-1470](), [src/detect-engine.h:1-100]()

## Detection Pipeline

The detection pipeline processes packets through multiple stages, applying optimizations to avoid unnecessary rule evaluation.

```mermaid
flowchart TB
    START["Packet Arrives<br/>DetectRun()"]
    
    SETUP["Setup Scratchpad<br/>DetectRunSetup()"]
    START --> SETUP
    
    IPONLY["IP-Only Rules Check<br/>DetectRunInspectIPOnly()"]
    SETUP --> IPONLY
    
    GETSGH["Get Signature Group<br/>DetectRunGetRuleGroup()"]
    IPONLY --> GETSGH
    
    CHECKSGH{SigGroupHead<br/>Found?}
    GETSGH --> CHECKSGH
    
    CHECKSGH -->|No| END["Cleanup & Return<br/>DetectRunCleanup()"]
    
    PREFILTER["Run Prefilters<br/>DetectRunPrefilterPkt()"]
    CHECKSGH -->|Yes| PREFILTER
    
    PMQ["Populate Match Queue<br/>PrefilterMatchQueue"]
    PREFILTER --> PMQ
    
    PKTRULES["Packet Rule Inspection<br/>DetectRulePacketRules()"]
    PMQ --> PKTRULES
    
    CHECKPOLICY{Packet Policy<br/>Drop/Accept?}
    PKTRULES --> CHECKPOLICY
    
    CHECKPOLICY -->|Yes| POSTMATCH
    
    CHECKFLOW{Has Flow &<br/>AppLayer State?}
    CHECKPOLICY -->|No| CHECKFLOW
    
    CHECKFLOW -->|No| POSTMATCH
    
    FRAMES["Frame Inspection<br/>DetectRunFrames()"]
    CHECKFLOW -->|Yes| FRAMES
    
    TXINSPECT["Transaction Inspection<br/>DetectRunTx()"]
    FRAMES --> TXINSPECT
    
    POSTMATCH["Post-Match Processing<br/>DetectRunPostRules()"]
    TXINSPECT --> POSTMATCH
    
    POSTMATCH --> END
```

**Sources:** [src/detect.c:110-250](), [src/detect.c:431-503]()

### Pipeline Stages

#### 1. Setup Phase

The setup phase initializes per-packet detection context:

```c
// Simplified from src/detect.c:84-86
static DetectRunScratchpad DetectRunSetup(const DetectEngineCtx *de_ctx,
        DetectEngineThreadCtx *det_ctx, Packet *const p, Flow *const pflow,
        const uint8_t default_action);
```

This determines:
- Application protocol (`alproto`)
- Flow flags (stream state, direction)
- Default action policy (drop vs accept)
- Decoder events presence

**Sources:** [src/detect.c:84-86]()

#### 2. IP-Only Fast Path

IP-only rules are evaluated first for packets at the start of flows:

```c
// From src/detect.c:483-502
static void DetectRunInspectIPOnly(ThreadVars *tv, const DetectEngineCtx *de_ctx,
        DetectEngineThreadCtx *det_ctx, Flow * const pflow, Packet * const p)
{
    if (pflow) {
        if (p->flowflags & (FLOW_PKT_TOSERVER_FIRST | FLOW_PKT_TOCLIENT_FIRST)) {
            IPOnlyMatchPacket(tv, de_ctx, det_ctx, &de_ctx->io_ctx, p);
        }
    } else {
        IPOnlyMatchPacket(tv, de_ctx, det_ctx, &de_ctx->io_ctx, p);
    }
}
```

IP-only rules contain no payload or application layer inspection and can match on addresses, ports, and basic packet properties alone. These are optimized in a separate CIDR tree structure.

**Sources:** [src/detect.c:483-502](), [src/detect-engine-iponly.h:1-50]()

#### 3. Signature Group Selection

Based on packet characteristics (protocol, ports, direction), the appropriate `SigGroupHead` is selected:

```c
// From src/detect.c:282-327
const SigGroupHead *SigMatchSignaturesGetSgh(const DetectEngineCtx *de_ctx,
        const Packet *p)
{
    // Select based on protocol
    int proto = PacketGetIPProto(p);
    const int dir = (p->flowflags & FLOW_PKT_TOCLIENT) == 0;
    
    if (proto == IPPROTO_TCP) {
        DetectPort *list = de_ctx->flow_gh[dir].tcp;
        const uint16_t port = dir ? p->dp : p->sp;
        DetectPort *sghport = DetectPortLookupGroup(list, port);
        if (sghport != NULL)
            sgh = sghport->sh;
    }
    // ... UDP, other protocols
}
```

The signature group head is cached in the flow for subsequent packets.

**Sources:** [src/detect.c:282-327](), [src/detect.c:431-481]()

#### 4. Prefiltering

Prefilters narrow down candidate signatures before full inspection:

```mermaid
graph LR
    PREFILTER_START["Prefilter Engines"]
    
    MPM["MPM Prefilter<br/>Fast Pattern Match"]
    FLOWBITS["Flowbits Prefilter<br/>Check Required Bits"]
    DSIZE["Dsize Prefilter<br/>Packet Size Check"]
    PROTO["Protocol Prefilter<br/>App Proto Check"]
    
    PMQ["PrefilterMatchQueue<br/>Candidate Signatures"]
    
    MATCHARRAY["Build match_array<br/>From PMQ + sig_array"]
    
    PREFILTER_START --> MPM
    PREFILTER_START --> FLOWBITS
    PREFILTER_START --> DSIZE
    PREFILTER_START --> PROTO
    
    MPM --> PMQ
    FLOWBITS --> PMQ
    DSIZE --> PMQ
    PROTO --> PMQ
    
    PMQ --> MATCHARRAY
```

Each prefilter engine adds matching signature IDs to the `PrefilterMatchQueue`. The queue is then deduplicated and converted to a signature pointer array for inspection.

**Sources:** [src/detect.c:329-351](), [src/detect-engine-prefilter.c:1-100]()

#### 5. Rule Inspection

Candidate signatures are inspected through multiple engines:

- **Packet Engines:** Inspect packet headers and payload
- **Application Layer Engines:** Inspect parsed protocol buffers
- **Frame Engines:** Inspect protocol-specific frame data

Each signature contains inspection engines organized by buffer type:

```c
// From src/detect.h:668-751
typedef struct Signature_ {
    // ... metadata fields ...
    
    DetectEngineAppInspectionEngine *app_inspect;
    DetectEnginePktInspectionEngine *pkt_inspect;
    DetectEngineFrameInspectionEngine *frame_inspect;
    
    SigMatchData *sm_arrays[DETECT_SM_LIST_MAX];
} Signature;
```

**Sources:** [src/detect.h:668-751](), [src/detect.c:508-700]()

## Signature Structure

A `Signature` represents a single detection rule in memory after parsing and initialization.

```mermaid
graph TB
    SIG["Signature<br/>struct Signature_"]
    
    META["Metadata<br/>sid, gid, rev, msg<br/>priority, classtype"]
    PROTO["Protocol Match<br/>DetectProto<br/>src/dst addresses<br/>src/dst ports"]
    FLAGS["Flags<br/>SIG_FLAG_TOSERVER<br/>SIG_FLAG_APPLAYER<br/>SIG_FLAG_REQUIRE_STREAM"]
    INIT["Init Data<br/>SignatureInitData<br/>Build-time info"]
    
    ENGINES["Inspection Engines"]
    PKT_ENG["Packet Engines<br/>DetectEnginePktInspectionEngine"]
    APP_ENG["App Layer Engines<br/>DetectEngineAppInspectionEngine"]
    FRAME_ENG["Frame Engines<br/>DetectEngineFrameInspectionEngine"]
    
    SMARRAYS["SigMatch Arrays<br/>sm_arrays[DETECT_SM_LIST_MAX]"]
    MATCH["DETECT_SM_LIST_MATCH<br/>Packet-level matches"]
    PMATCH["DETECT_SM_LIST_PMATCH<br/>Payload matches"]
    POSTMATCH["DETECT_SM_LIST_POSTMATCH<br/>Post-match actions"]
    
    SIG --> META
    SIG --> PROTO
    SIG --> FLAGS
    SIG --> INIT
    SIG --> ENGINES
    SIG --> SMARRAYS
    
    ENGINES --> PKT_ENG
    ENGINES --> APP_ENG
    ENGINES --> FRAME_ENG
    
    SMARRAYS --> MATCH
    SMARRAYS --> PMATCH
    SMARRAYS --> POSTMATCH
```

**Sources:** [src/detect.h:668-751]()

### Signature Types

Rules are classified by type to optimize inspection:

```c
// From src/detect.h:64-80
enum SignatureType {
    SIG_TYPE_NOT_SET = 0,
    SIG_TYPE_IPONLY,       // IP address/port only
    SIG_TYPE_LIKE_IPONLY,  // Packet engine, IP-only effects
    SIG_TYPE_PDONLY,       // Protocol detection only
    SIG_TYPE_DEONLY,       // Decoder event only
    SIG_TYPE_PKT,          // Packet inspection
    SIG_TYPE_PKT_STREAM,   // Packet + stream inspection
    SIG_TYPE_STREAM,       // Stream-only inspection
    SIG_TYPE_APPLAYER,     // App-layer (non-transaction)
    SIG_TYPE_APP_TX,       // Transaction-based
    SIG_TYPE_MAX,
};
```

The type determines which detection table the rule is added to and when it is evaluated.

**Sources:** [src/detect.h:64-80](), [src/detect-engine.h:1-30]()

### Detection Tables

Signatures are organized into detection tables for efficient evaluation:

```c
// From src/detect.h:552-567
enum DetectTable {
    DETECT_TABLE_NOT_SET = 0,
    DETECT_TABLE_PACKET_PRE_FLOW,    // Before flow establishment
    DETECT_TABLE_PACKET_PRE_STREAM,  // Before stream reassembly
    DETECT_TABLE_PACKET_FILTER,      // Packet filtering rules
    DETECT_TABLE_PACKET_TD,          // Packet with threat detection
    DETECT_TABLE_APP_FILTER,         // App-layer filtering
    DETECT_TABLE_APP_TD,             // App-layer threat detection
};
```

**Sources:** [src/detect.h:552-567](), [src/detect-engine.c:131-151]()

## Signature Grouping

Signature grouping organizes rules by common characteristics to minimize the number of rules evaluated per packet.

```mermaid
graph TB
    subgraph "Grouping Hierarchy"
        DIRECTION["Flow Direction<br/>ToServer / ToClient"]
        
        PROTO_TCP["Protocol: TCP"]
        PROTO_UDP["Protocol: UDP"]
        PROTO_OTHER["Protocol: Other"]
        
        PORT_80["Port 80"]
        PORT_443["Port 443"]
        PORT_ANY["Port ANY"]
        
        SGH_80["SigGroupHead<br/>TCP:80:ToServer"]
        SGH_443["SigGroupHead<br/>TCP:443:ToServer"]
        SGH_ANY["SigGroupHead<br/>TCP:ANY:ToServer"]
    end
    
    DIRECTION --> PROTO_TCP
    DIRECTION --> PROTO_UDP
    DIRECTION --> PROTO_OTHER
    
    PROTO_TCP --> PORT_80
    PROTO_TCP --> PORT_443
    PROTO_TCP --> PORT_ANY
    
    PORT_80 --> SGH_80
    PORT_443 --> SGH_443
    PORT_ANY --> SGH_ANY
    
    SGH_80 --> SIG_ARRAY["sig_array<br/>Bitarray of sigs"]
    SGH_80 --> MPM_CTX["mpm_ctx<br/>Multi-Pattern Matcher"]
    SGH_80 --> PREFILTERS["prefilter_engines<br/>Prefilter list"]
    SGH_80 --> MATCH_ARRAY["match_array<br/>Sorted sig pointers"]
```

**Sources:** [src/detect-engine-siggroup.c:1-100](), [src/detect.h:1308-1388]()

### SigGroupHead Structure

The `SigGroupHead` is the central structure for signature grouping:

```c
// From src/detect.h:1308-1388
typedef struct SigGroupHead_ {
    uint16_t sig_cnt;           // Number of sigs in group
    uint32_t flags;             // Group characteristics
    
    // Signature membership
    BitArray *sig_array;        // Which signatures are in this group
    
    // Multi-Pattern Matching
    MpmCtx *mpm_ctx;            // MPM context for fast patterns
    
    // Prefiltering
    PrefilterEngine *prefilter_engines;
    
    // Final signature list for inspection
    Signature **match_array;    // Sorted array of signature pointers
    uint32_t match_array_cnt;
    
    // Statistics
    uint32_t filestore_cnt;     // Filestore keyword count
} SigGroupHead;
```

**Sources:** [src/detect.h:1308-1388]()

### Building Signature Groups

Signature groups are built during the engine initialization:

```c
// From src/detect-engine-build.c
int SigGroupBuild2(DetectEngineCtx *de_ctx)
{
    // 1. Create DetectPort structures for each unique port/range
    // 2. For each port, determine which signatures apply
    // 3. Create SigGroupHead for each unique signature set
    // 4. Initialize MPM contexts in each SigGroupHead
    // 5. Set up prefilter engines
    // 6. Build match_array for efficient iteration
}
```

The algorithm groups signatures with identical protocol/port/direction characteristics to avoid redundant MPM and prefilter initialization.

**Sources:** [src/detect-engine-build.c:1-200](), [src/detect-engine-siggroup.c:100-500]()

## Multi-Pattern Matching (MPM)

The MPM subsystem provides fast pattern matching across all signatures in a group.

```mermaid
graph TB
    EXTRACT["Extract Fast Patterns<br/>DetectMpmPreparePatterns"]
    
    CONTENT["Content Keywords<br/>Longest/most specific"]
    
    MPM_INIT["Initialize MPM<br/>MpmFactoryRegisterMpmCtxProfile"]
    
    ALGO{MPM Algorithm}
    
    AC["Aho-Corasick<br/>util-mpm-ac.c"]
    HS["Hyperscan<br/>util-mpm-hs.c"]
    
    ADD_PATTERNS["Add Patterns<br/>MpmAddPatternCI/CS"]
    
    PREPARE["Prepare MPM<br/>MpmPreparePatterns"]
    
    RUNTIME["Runtime Search<br/>MpmSearch"]
    
    CALLBACKS["Pattern Callbacks<br/>Add to PrefilterMatchQueue"]
    
    EXTRACT --> CONTENT
    CONTENT --> MPM_INIT
    
    MPM_INIT --> ALGO
    
    ALGO --> AC
    ALGO --> HS
    
    AC --> ADD_PATTERNS
    HS --> ADD_PATTERNS
    
    ADD_PATTERNS --> PREPARE
    
    PREPARE --> RUNTIME
    RUNTIME --> CALLBACKS
```

**Sources:** [src/detect-engine-mpm.c:1-150](), [src/util-mpm.h:1-100]()

### Fast Pattern Selection

Each signature can specify a fast pattern using the `fast_pattern` keyword, or the engine automatically selects one:

```c
// From src/detect-engine-mpm.c
static int DetectMpmPreparePatterns(DetectEngineCtx *de_ctx, Signature *s)
{
    // 1. Look for explicit fast_pattern keyword
    // 2. If not found, select longest content match
    // 3. Prefer case-sensitive over case-insensitive
    // 4. Prefer patterns without modifiers (depth, offset, etc)
    // 5. Store selected pattern in s->init_data->mpm_sm
}
```

**Sources:** [src/detect-fast-pattern.c:1-100](), [src/detect-engine-mpm.c:150-300]()

### MPM Context Types

Different MPM contexts are created for different buffer types:

| Context | Purpose | Location |
|---------|---------|----------|
| Packet payload | TCP/UDP payload inspection | [src/detect-engine-mpm.c:400-500]() |
| HTTP URI | HTTP URI buffer inspection | [src/detect-engine-mpm.c:500-600]() |
| HTTP headers | HTTP header buffer inspection | [src/detect-engine-mpm.c:600-700]() |
| DNS query | DNS query name inspection | [src/detect-engine-mpm.c:700-800]() |
| TLS SNI | TLS Server Name Indication | [src/detect-engine-mpm.c:800-900]() |

Each buffer type can have its own MPM configuration and algorithm selection.

**Sources:** [src/detect-engine-mpm.c:66-76]()

## Inspection Engines

Inspection engines implement the actual matching logic for different keyword types.

```mermaid
graph LR
    subgraph "Packet Inspection"
        PKT_BUF["Packet Buffer<br/>InspectionBufferPktInspectFunc"]
        PKT_HDR["Header Fields<br/>ttl, flags, etc"]
    end
    
    subgraph "Application Layer Inspection"
        APP_BUF["App Layer Buffer<br/>InspectionBufferGetDataPtr"]
        HTTP_URI["http.uri"]
        HTTP_HEADER["http.header"]
        DNS_QUERY["dns.query"]
        TLS_SNI["tls.sni"]
    end
    
    subgraph "Frame Inspection"
        FRAME_BUF["Frame Buffer<br/>InspectionBufferFrameInspectFunc"]
        HTTP2_FRAME["HTTP/2 Frames"]
        SMB_FRAME["SMB Frames"]
    end
    
    subgraph "Inspection Functions"
        CONTENT_MATCH["Content Match<br/>DetectEngineContentInspection"]
        PCRE_MATCH["PCRE Match<br/>DetectPcrePayloadMatch"]
        BYTE_TEST["Byte Test<br/>DetectBytetestDoMatch"]
    end
    
    PKT_BUF --> CONTENT_MATCH
    APP_BUF --> CONTENT_MATCH
    FRAME_BUF --> CONTENT_MATCH
    
    PKT_BUF --> PCRE_MATCH
    APP_BUF --> PCRE_MATCH
    
    PKT_BUF --> BYTE_TEST
    APP_BUF --> BYTE_TEST
```

**Sources:** [src/detect.h:396-522](), [src/detect-engine.c:156-192]()

### Inspection Engine Registration

Inspection engines are registered at startup for each buffer type:

```c
// Packet inspection engine registration
void DetectPktInspectEngineRegister(const char *name,
        InspectionBufferGetPktDataPtr GetPktData,
        InspectionBufferPktInspectFunc Callback);

// App-layer inspection engine registration  
void DetectAppLayerInspectEngineRegister(const char *name, AppProto alproto,
        uint32_t dir, int progress,
        InspectEngineFuncPtr Callback,
        InspectionBufferGetDataPtr GetData);

// Frame inspection engine registration
void DetectEngineFrameInspectEngineRegister(DetectEngineCtx *de_ctx,
        const char *name, int dir,
        InspectionBufferFrameInspectFunc Callback,
        AppProto alproto, uint8_t type);
```

**Sources:** [src/detect-engine.c:156-192](), [src/detect-engine.c:196-316](), [src/detect-engine.c:451-492]()

### Generic Inspection Functions

The engine provides generic inspection functions that work across buffer types:

```c
// Generic buffer inspection
uint8_t DetectEngineInspectBufferGeneric(
        DetectEngineCtx *de_ctx, DetectEngineThreadCtx *det_ctx,
        const DetectEngineAppInspectionEngine *engine,
        const Signature *s, Flow *f, uint8_t flags,
        void *alstate, void *txv, uint64_t tx_id);

// Multi-buffer inspection (for buffers with multiple instances)
uint8_t DetectEngineInspectMultiBufferGeneric(
        DetectEngineCtx *de_ctx, DetectEngineThreadCtx *det_ctx,
        const DetectEngineAppInspectionEngine *engine,
        const Signature *s, Flow *f, uint8_t flags,
        void *alstate, void *txv, uint64_t tx_id);
```

These functions retrieve the buffer data and execute the registered `SigMatchData` for each keyword.

**Sources:** [src/detect-engine-content-inspection.c:1-200]()

## Alert Generation

When a signature matches, the detection engine generates alerts and applies rule actions.

```mermaid
flowchart TB
    MATCH["Signature Match"]
    
    THRESHOLD["Check Thresholds<br/>PacketAlertThreshold"]
    MATCH --> THRESHOLD
    
    SUPPRESS{Suppressed?}
    THRESHOLD --> SUPPRESS
    
    SUPPRESS -->|Yes| SKIP["Skip Alert<br/>Apply Action Only"]
    
    APPEND["Append Alert<br/>PacketAlertAppend"]
    SUPPRESS -->|No| APPEND
    
    PA["Create PacketAlert<br/>action, s, tx_id"]
    APPEND --> PA
    
    CHECKDUP{Duplicate?}
    PA --> CHECKDUP
    
    CHECKDUP -->|Yes| MERGE["Merge or Skip"]
    
    STORE["Store in p->alerts[]"]
    CHECKDUP -->|No| STORE
    
    POSTMATCH["Post-Match Processing<br/>DetectRunPostMatch"]
    STORE --> POSTMATCH
    
    FLOWBITS["Set Flowbits<br/>FlowbitSet"]
    TAG["Apply Tags<br/>DetectTagPacket"]
    FILESTORE["File Storage<br/>DetectFilestorePostMatch"]
    
    POSTMATCH --> FLOWBITS
    POSTMATCH --> TAG
    POSTMATCH --> FILESTORE
    
    FINALIZE["Finalize Alerts<br/>PacketAlertFinalize"]
    FLOWBITS --> FINALIZE
    TAG --> FINALIZE
    FILESTORE --> FINALIZE
    
    ACTION["Apply Actions<br/>Pass/Drop/Reject"]
    FINALIZE --> ACTION
```

**Sources:** [src/detect-engine-alert.c:1-150](), [src/detect.c:252-272]()

### PacketAlert Structure

Each alert is stored in a `PacketAlert` structure:

```c
// From src/packet.h
typedef struct PacketAlert_ {
    SigIntId num;              // Signature internal ID
    uint8_t action;            // ACTION_ALERT, ACTION_DROP, etc
    uint8_t flags;             // PACKET_ALERT_FLAG_*
    const Signature *s;        // Pointer to signature
    uint64_t tx_id;            // Transaction ID (or PACKET_ALERT_NOTX)
    int64_t frame_id;          // Frame ID (if frame-based)
} PacketAlert;
```

Alerts are stored in the packet's `alerts[]` array and later processed by output modules.

**Sources:** [src/packet.h:300-350]()

### Threshold and Suppression

Thresholds control alert frequency:

- **threshold:** Alert after N matches within T seconds
- **limit:** Alert at most N times within T seconds  
- **both:** Combination of threshold and limit
- **suppress:** Completely suppress alerts matching criteria

```c
// From src/detect-engine-alert.c:73-131
static int PacketAlertHandle(const DetectEngineCtx *de_ctx,
        DetectEngineThreadCtx *det_ctx, const Signature *s,
        Packet *p, PacketAlert *pa)
{
    // Check suppressions first
    if (s->sm_arrays[DETECT_SM_LIST_SUPPRESS] != NULL) {
        // Returns 0 to suppress, 1 to alert, 2 to apply action only
        ret = PacketAlertThreshold(de_ctx, det_ctx, td, p, s, pa);
    }
    
    // Then check thresholds
    if (s->sm_arrays[DETECT_SM_LIST_THRESHOLD] != NULL) {
        ret = PacketAlertThreshold(de_ctx, det_ctx, td, p, s, pa);
    }
}
```

**Sources:** [src/detect-engine-alert.c:73-131](), [src/detect-engine-threshold.c:1-200]()

## Performance Optimization Techniques

The Detection Engine employs several strategies to maximize throughput:

### 1. IP-Only Fast Path

Rules with only IP/port conditions skip the full pipeline:
- Evaluated once per flow direction
- Stored in CIDR tree for O(log n) lookup
- No payload or app-layer inspection

**Sources:** [src/detect-engine-iponly.c:1-100](), [src/detect-engine-build.c:184-254]()

### 2. Signature Grouping

Groups signatures with identical protocol/port/direction:
- Reduces MPM initialization overhead
- Shares prefilter engines across signatures
- Minimizes per-packet decision tree traversal

**Sources:** [src/detect-engine-siggroup.c:1-100]()

### 3. Prefiltering

Eliminates signatures before expensive inspection:
- MPM prefilter: Only inspect sigs with pattern matches
- Flowbits prefilter: Skip sigs requiring unset flowbits
- Dsize prefilter: Skip sigs with mismatched size constraints
- Protocol prefilter: Skip sigs for wrong app protocol

**Sources:** [src/detect-engine-prefilter.c:1-100]()

### 4. Match Array Optimization

The `match_array` in `SigGroupHead` is pre-sorted by priority:
- Allows early termination on critical matches
- Avoids iterating entire signature list
- Cache-friendly sequential access pattern

**Sources:** [src/detect-engine-siggroup.c:500-700]()

### 5. Flow-Based Caching

Per-flow caching avoids repeated lookups:
- `SigGroupHead` cached in flow after first packet
- Application protocol detection cached
- File tracking flags cached

**Sources:** [src/detect.c:395-429]()

### 6. Stateful Detection

Transaction and flow state tracking enables:
- Skip rules already matched for this transaction
- Track partial matches across packets
- Avoid re-inspection of acknowledged stream data

**Sources:** [src/detect-engine-state.c:1-100]()

## Rule Analyzer

The rule analyzer provides insights into detection engine efficiency:

```c
// From src/detect-engine-analyzer.c
typedef struct EngineAnalysisCtx_ {
    FILE *rule_engine_analysis_fp;  // Rule analysis output
    FILE *fp_engine_analysis_fp;    // Fast pattern analysis output
    
    DetectEngineAnalyzerItems *analyzer_items;  // Per-buffer tracking
    FpPatternStats fp_pattern_stats[DETECT_SM_LIST_MAX];
} EngineAnalysisCtx;
```

Generates reports showing:
- Fast pattern selection per rule
- Buffer usage statistics
- MPM pattern length distribution
- Signature grouping effectiveness

Enabled with:
```
suricata --engine-analysis
```

**Sources:** [src/detect-engine-analyzer.c:1-150](), [src/detect-engine-analyzer.h:1-50]()

---

**Primary Sources:**
- [src/detect.h:1-1470]()
- [src/detect.c:1-700]()
- [src/detect-engine.h:1-200]()
- [src/detect-engine.c:1-1000]()
- [src/detect-parse.c:1-500]()
- [src/detect-engine-build.c:1-500]()
- [src/detect-engine-mpm.c:1-300]()
- [src/detect-engine-prefilter.c:1-200]()
- [src/detect-engine-siggroup.c:1-500]()
- [src/detect-engine-alert.c:1-150]()
- [src/detect-engine-analyzer.c:1-150]()

---

