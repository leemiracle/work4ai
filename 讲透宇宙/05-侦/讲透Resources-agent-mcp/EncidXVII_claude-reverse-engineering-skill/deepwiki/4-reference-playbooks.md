<!-- source: DeepWiki mcp.deepwiki.com · repo EncidXVII/claude-reverse-engineering-skill · page 4 Reference Playbooks · fetched 2026-11-16 -->

# Reference Playbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/references/workflow.md](skills/reverse-engineering/references/workflow.md)

</details>



The `references/` directory contains an on-demand library of domain-specific playbooks designed to be loaded progressively by an agent during an analysis session. Rather than stuffing the entire context window with deep execution instructions for every possible architecture and platform, `SKILL.md` employs a routing table that maps triage results to specific reference files. This ensures that agents only ingest instructions relevant to the active target, preserving context capacity for binary maps, decompiled snippets, and runtime logs.

```mermaid
graph TD
    A["SKILL.md"] -->|"triage.py findings"| B["Routing Table"]
    B -->|"ELF/PE/Mach-O/.NET"| C["references/native-binaries.md"]
    B -->|"APK/AAB/IPA"| D["references/android.md / mobile"]
    B -->|"JS/WASM/Electron"| E["references/web.md"]
    B -->|"Firmware/Rootfs"| F["references/firmware.md"]
    B -->|"Dynamic/Malware/Diff"| G["references/dynamic-analysis.md"]
    B -->|"MCP Connected"| H["references/mcp-servers.md"]
    
    classDef default stroke:#000,fill:none;
```
*Sources: [skills/reverse-engineering/SKILL.md:94-124]()*

---

## 4.1 Native Binaries and Managed Bytecode

Native binaries (ELF, PE, Mach-O) and managed runtimes (.NET MSIL, Java bytecode) require distinct toolchains. For native targets, playbooks detail headless Ghidra batch exports using `DecompileExport.java`, interactive disassemblers (`rizin`, `radare2`, `ghidra`), and symbol recovery techniques for stripped binaries. For managed targets, playbooks cover tools like `ILSpy` or `dnSpy` for assembly inspection, and `jadx` or `cfr` for bytecode-to-source recovery. 

For details, see [Native Binaries and Managed Bytecode](#4.1).

*Sources: [skills/reverse-engineering/SKILL.md:105-125]()*

---

## 4.2 Mobile: Android and iOS

Mobile platforms combine container archives (APK, AAB, IPA, `.app`) with specialized application frameworks. Android workflows focus on `apktool` for resource decoding, `jadx` for DEX decompilation, and Smali syntax analysis. iOS and macOS workflows cover bundle inspection, `Info.plist` parsing, code entitlements, and Mach-O binary analysis under sandboxed conditions.

For details, see [Mobile: Android and iOS](#4.2).

*Sources: [skills/reverse-engineering/SKILL.md:72-89]()*

---

## 4.3 Web, Frameworks and Packagers

Client-side applications often bundle full runtime environments, including JavaScript (Node.js, Electron), WebAssembly (WASM), and heavy framework assets (React Native, Flutter, Unity IL2CPP). The reference playbook for this domain outlines bundle unpacking, sourcemap reconstruction, ASM/WASM inspection, and web API endpoint harvesting using `extract_endpoints.py`.

For details, see [Web, Frameworks and Packagers](#4.3).

*Sources: [skills/reverse-engineering/SKILL.md:126-130]()*

---

## 4.4 Firmware and Embedded

Embedded targets and firmware images arrive as raw binary blobs, U-Boot images, or custom filesystem dumps (SquashFS, JFFS2, UBIFS). The firmware playbook details extraction workflows using `binwalk` or `unsquashfs`, bootloader layout identification, root filesystem navigation, and host-based userland emulation via `qemu-static`.

For details, see [Firmware and Embedded](#4.4).

*Sources: [skills/reverse-engineering/SKILL.md:10-15]()*

---

## 4.5 Dynamic Analysis, Malware and Diffing

When static analysis hits obfuscated control flows, encrypted strings, or packed stubs, agents transition to dynamic analysis or binary version diffing. This playbook covers safe VM isolation, debugger attachments (`gdb`, `lldb`), tracer integration (`Frida`, `strace`), automated IOC/YARA report generation, and binary diffing using tools like `BinDiff` or `Diaphora`.

For details, see [Dynamic Analysis, Malware and Diffing](#4.5).

*Sources: [skills/reverse-engineering/SKILL.md:92-95]()*

---

## 4.6 MCP Server Integrations

Model Context Protocol (MCP) servers bridge AI agents directly to running disassembler sessions (e.g., `GhidraMCP`, `ReVa`, `rea`, `re-mcp`, `IDA Pro MCP`, `radare2-mcp`, `jadx MCP`). When an MCP server is active in the session, agents prefer direct RPC calls (renaming functions, navigating xrefs, querying types) over shell-based headless exports.

For details, see [MCP Server Integrations](#4.6).

```mermaid
graph TD
    A["Agent Request"] --> B{"MCP Server Connected?"}
    B -->|Yes| C["Call MCP Tool e.g., decompile_function"]
    B -->|No| D["Execute CLI / Headless Export DecompileExport.java"]
    C --> E["Interactive RE Session"]
    D --> E
    
    classDef default stroke:#000,fill:none;
```
*Sources: [skills/reverse-engineering/SKILL.md:97-102]()*

---

