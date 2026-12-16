<!-- source: DeepWiki mcp.deepwiki.com · repo jindrapetrik/jpexs-decompiler · page 6 Debugging System · fetched 2026-11-16 -->

# Debugging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/flashdebugger.jar](lib/flashdebugger.jar)
- [libsrc/ffdec_lib/lib/flashdebugger.jar](libsrc/ffdec_lib/lib/flashdebugger.jar)
- [src/com/jpexs/decompiler/flash/gui/DebugPanel.java](src/com/jpexs/decompiler/flash/gui/DebugPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java](src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java](src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java)
- [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java](src/com/jpexs/decompiler/flash/gui/DebuggerSession.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java](src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java](src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java)
- [src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java](src/com/jpexs/decompiler/flash/gui/abc/DetailPanel.java)
- [src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java](src/com/jpexs/decompiler/flash/gui/abc/MethodCodePanel.java)
- [src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java](src/com/jpexs/decompiler/flash/gui/action/ActionPanel.java)
- [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java](src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java)

</details>



The debugging system provides runtime debugging and inspection capabilities for Flash applications. It supports two main pillars: interactive ActionScript debugging (breakpoints, stack frames, variables, and protocol integration via `lib/flashdebugger.jar`) and runtime debugging instrumentation (SWF debug code injection, loader interception, and SWD generation).

For details on session management, breakpoints, and UI panels, see [ActionScript Debugging](#6.1).
For details on SWF instrumentation, debug.swf sources, and script pack injection, see [Debug Injection and debug.swf](#6.2).

## Architecture Overview

The debugging architecture spans across the FFDec Swing GUI, backend session handlers (`DebuggerHandler` and `DebuggerSession`), and injected ActionScript components running inside the Flash player runtime.

```mermaid
graph TB
    subgraph "FFDec Core & GUI"
        DH["DebuggerHandler<br/>src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java"]
        DS["DebuggerSession<br/>src/com/jpexs/decompiler/flash/gui/DebuggerSession.java"]
        DP["DebugPanel<br/>src/com/jpexs/decompiler/flash/gui/DebugPanel.java"]
        DSP["DebugStackPanel<br/>src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java"]
    end
    
    subgraph "Debugger Protocol Library"
        FD["flashdebugger.jar<br/>com.jpexs.debugger.flash.*"]
    end
    
    subgraph "Injected Runtime & SWF"
        DT["DebuggerTools<br/>src/com/jpexs/decompiler/flash/gui/debugger/DebuggerTools.java"]
        DSWF["debug.swf / libsrc/debugswf"]
    end

    DH --> DS
    DS --> FD
    DP --> DS
    DSP --> DS
    DT --> DSWF
```
Sources: [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java:1-203](), [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java:1-185](), [src/com/jpexs/decompiler/flash/gui/DebugPanel.java:1-174](), [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java:50-94](), [lib/flashdebugger.jar:1-10]()

---

## 6.1. ActionScript Debugging

ActionScript debugging in FFDec revolves around `DebuggerHandler` and `DebuggerSession`, which manage active debug connections, execution pausing, step controls, and breakpoint synchronization. The GUI integrates these capabilities through `DebugPanel` (locals, registers, watches, scope chain, and constant pool tables) and `DebugStackPanel` (call stack inspection), communicating via the bundled `lib/flashdebugger.jar` library.

For detailed information on session handling, breakpoint toggling in editors (`DebuggableEditorPane`), variable inspection, and flashdebugger integration, see [ActionScript Debugging](#6.1).

Sources: [src/com/jpexs/decompiler/flash/gui/DebuggerHandler.java:42-203](), [src/com/jpexs/decompiler/flash/gui/DebuggerSession.java:84-185](), [src/com/jpexs/decompiler/flash/gui/DebugPanel.java:72-174](), [src/com/jpexs/decompiler/flash/gui/DebugStackPanel.java:50-176](), [src/com/jpexs/decompiler/flash/gui/editor/DebuggableEditorPane.java:36-115]()

---

## 6.2. Debug Injection and debug.swf

To debug SWF files at runtime, FFDec provides instrumentation tools via `DebuggerTools` and associated utilities. This subsystem injects debugging stubs, replaces loader and trace references, packages runtime components from `libsrc/debugswf`, and generates SWD (SWF Debug) metadata and script pack debug information necessary for the Flash player to map bytecode instructions back to source lines.

For detailed information on SWF instrumentation, the `libsrc/debugswf` ActionScript source tree, debug info injection into `ScriptPacks`, and SWD file generation, see [Debug Injection and debug.swf](#6.2).

Sources: [src/com/jpexs/decompiler/flash/gui/abc/ABCPanel.java:19-65](), [src/com/jpexs/decompiler/flash/gui/abc/DecompiledEditorPane.java:17-43](), [src/com/jpexs/decompiler/flash/gui/abc/ASMSourceEditorPane.java:17-40]()

---

