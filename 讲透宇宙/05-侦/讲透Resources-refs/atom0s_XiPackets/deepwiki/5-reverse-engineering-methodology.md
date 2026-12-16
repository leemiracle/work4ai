<!-- source: DeepWiki mcp.deepwiki.com · repo atom0s/XiPackets · page 5 Reverse Engineering Methodology · fetched 2026-11-16 -->

# Reverse Engineering Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [patch/Reversing.md](patch/Reversing.md)
- [world/server/0x0028/Reversing.md](world/server/0x0028/Reversing.md)
- [world/server/0x0057/README.md](world/server/0x0057/README.md)
- [world/server/0x0063/README.md](world/server/0x0063/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the reverse engineering methodology used to produce the XiPackets documentation. The documentation was compiled through clean-room analysis of the Final Fantasy XI and PlayOnline client binaries, utilizing recovered PS2 beta debug symbols, function patterns within `app.dll` and `polcore.dll`, client handler dispatch tables, and cross-references against game DAT files. 

For comprehensive technical details, consult the following child pages:
- [Client Handler Discovery and Symbol Recovery](#5.1)
- [Patch Server Reversing Notes](#5.2)

---

## Clean-Room Analysis and Binary Disassembly

The analysis relies heavily on static and dynamic disassembly of the client binaries across multiple platforms (PC, PS2). By examining internal routines, string references, and resource definitions found within client asset `DAT` files, packet structures were deduced without copying proprietary server code. Hardware tags and product identifiers (`DWU`, `DWJ`, `W20`, `W2U`, `PS2`) govern client-server compatibility during network handshakes [patch/Reversing.md:12-24]().

```mermaid
graph TD
    A["ClientBinary app.dll"] -->|Disassembly| B["FunctionPatterns"]
    C["AssetDATFiles"] -->|Cross-Reference| D["ResourceTagsAndEnums"]
    B --> E["PacketStructures"]
    D --> E
    E --> F["XiPacketsDocumentation"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: patch/Reversing.md:1-79*

---

## Client Handler Discovery and Symbol Recovery

The FFXI client manages incoming server opcodes via internal dispatch tables (`pCommandRunTbl` and `pCommandRunTbl2`). When a packet is read from the network socket, the client calculates packet sizes using parsing helpers such as `FUNC_enQueAddSizeGet` before routing the payload to specific `Recv*` handler routines (e.g., `RecvBattleCalc2` or `RecvWeather`). 

For opcodes lacking official debug symbols, the documentation adopts a standardized `(UnknownName)` placeholder convention until behavioral analysis reveals their function.

For details, see [Client Handler Discovery and Symbol Recovery](#5.1).

```mermaid
graph TD
    subgraph NetworkLayer
        S["SocketData"] -->|IncomingOpcode| P["FUNC_enQueAddSizeGet"]
    end
    subgraph DispatchTables
        P -->|Lookup| Tbl["pCommandRunTbl / pCommandRunTbl2"]
    end
    subgraph Handlers
        Tbl -->|Dispatch| H1["RecvBattleCalc2"]
        Tbl -->|Dispatch| H2["RecvWeather"]
        Tbl -->|Dispatch| H3["(UnknownName)"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: patch/Reversing.md:1-79, world/server/0x0028/Reversing.md:1-10, world/server/0x0057/README.md:1-10*

---

## Patch Server Reversing Notes

The PlayOnline patch system communicates via state machines and TCP client loops residing in `app.dll` and `polcore.dll`. Main loops like `_sqPatchMain_ProcSub` and `_sqntTcpClient` coordinate version checks and file transfers [patch/Reversing.md:60-66](). Opcodes `0x0001` through `0x0008` handle status requests, file downloads, and error management through serialization functions like `_sqPatchPkt_MakeStatusRequest` and `_sqPatchPkt_CnvStatusReply` [patch/Reversing.md:70-79]().

For details, see [Patch Server Reversing Notes](#5.2).

```mermaid
graph TD
    subgraph PlayOnlineModules
        PolCore["polcore.dll"] -->|Exports| AppDll["app.dll"]
    end
    subgraph PatchStateMachines
        AppDll --> MainLoop["_sqPatchMain_ProcSub"]
        MainLoop --> TcpClient["_sqntTcpClient"]
    end
    subgraph PacketMethods
        TcpClient --> P1["_sqPatchPkt_MakeStatusRequest (0x0001)"]
        TcpClient --> P2["_sqPatchPkt_CnvStatusReply (0x0002)"]
        TcpClient --> P3["_sqPatchPkt_MakeDownLoadRequest (0x0003)"]
    end

    classDef default stroke:#000,fill:#fff;
```
*Sources: patch/Reversing.md:1-79*

---

