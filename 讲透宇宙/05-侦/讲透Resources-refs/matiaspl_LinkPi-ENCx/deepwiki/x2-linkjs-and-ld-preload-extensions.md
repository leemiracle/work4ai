<!-- source: DeepWiki mcp.deepwiki.com · repo matiaspl/LinkPi-ENCx · extra page LinkJS and LD_PRELOAD Extensions · fetched 2026-11-16 -->

# LinkJS and LD_PRELOAD Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This leaf page details the implementation and architecture of LinkJS development mode and RPC services on SmartSens-based platforms (SS524, SS528, SS928), alongside the custom `LD_PRELOAD` hooking mechanism utilized to inject NTP-derived SMPTE 12M-1 (S12M-1) timestamps into H.264/HEVC SEI metadata and override default NDI timecodes [README.md:37-37](), [README.md:48-51]().

---

## LinkJS Development Mode and RPC Service on SmartSens SoCs

Newer iterations of LinkPi encoders built on SmartSens hardware platforms—specifically the SS524V100, SS528V100, and SS928V100 SoCs [README.md:48-51]()—incorporate an auxiliary development environment and remote procedure call (RPC) layer known as **LinkJS**. 

LinkJS operates alongside the core `/link/bin/Encoder` process, exposing administrative and debugging hooks that permit high-level service control. On these upgraded chipsets, LinkJS bridges web-tier control workflows with underlying LinkLib MPP abstractions without relying strictly on traditional PHP-to-binary UNIX socket triggers.

```mermaid
graph TD
    subgraph "WebTier"
        PHP["php-fpm"]
    end
    subgraph "ControlPlane"
        LinkJS["LinkJS_RPC_Service"]
    end
    subgraph "MediaBackend"
        Encoder["Encoder"]
        LinkLib["linklib.so"]
    end
    PHP -->|"JSON-RPC/HTTP"| LinkJS
    LinkJS -->|"IPC_Command"| Encoder
    Encoder -->|"MPP_Control"| LinkLib
```
*Diagram 1: LinkJS Control Flow and RPC Architecture*

Sources: [README.md:37-51]()

---

## LD_PRELOAD Hook Architecture for S12M-1 and NDI Timecodes

Standard firmware distributions rely on vendor-provided mechanisms for embedding timing metadata, such as the regional "sinsam" SEI timecode implementation [README.md:35-37](). However, sinsam is heavily constrained to specific Chinese broadcast specifications and operates at a GOP level rather than per-packet [README.md:35-37](). Furthermore, NDI implementations natively initialize timecodes starting at zero upon encoder boot [README.md:37-37]().

To overcome these firmware limitations without recompiling proprietary binaries, a custom `LD_PRELOAD` shared library is injected into the runtime environment [README.md:37-37](). This interception layer interposes itself between the core application and the underlying `linklib` binaries to rewrite packet headers and SEI payload structures dynamically [README.md:37-37]().

```mermaid
graph TD
    subgraph "RuntimeEnvironment"
        App["Encoder_Process"]
        Preload["LD_PRELOAD_Library_Hook"]
        Lib["linklib_SDK"]
    end
    subgraph "TimingSources"
        NTP["NTP_Daemon"]
    end
    App -->|"Function_Call"| Preload
    NTP -->|"Sync_Time"| Preload
    Preload -->|"Inject_S12M1_SEI"| Lib
    Preload -->|"Overwrite_NDI_Timecodes"| Lib
```
*Diagram 2: LD_PRELOAD Hook Interception Data Flow*

Sources: [README.md:37-37]()

---

## Implementation Details of Timestamp Injection

The `LD_PRELOAD` extension targets specific symbol exports within the proprietary LinkLib runtime to intercept video frame buffers before final encoding and network packetization [README.md:37-37]().

### Key Technical Operations
1. **Time Synchronization**: Queries system time synchronized via NTP to maintain accurate wall-clock references [README.md:37-37]().
2. **SEI Payload Manipulation**: Intercepts H.264 and HEVC encoder registration calls to append or replace Supplemental Enhancement Information (SEI) NAL units containing SMPTE 12M-1 timecode structures [README.md:37-37]().
3. **NDI Timecode Rewriting**: Intercepts NDI SDK frame transmission routines to swap out zero-indexed boot timecodes with absolute NTP-derived values [README.md:37-37]().

Sources: [README.md:37-37]()

---

