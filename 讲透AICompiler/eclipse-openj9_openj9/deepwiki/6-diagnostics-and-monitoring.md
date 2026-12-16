<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-openj9/openj9 · page 6 Diagnostics and Monitoring · fetched 2026-11-17 -->

# Diagnostics and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debugtools/DDR_VM/data/superset-constants.dat](debugtools/DDR_VM/data/superset-constants.dat)
- [doc/diagnostics/VMState.md](doc/diagnostics/VMState.md)
- [jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/format/ProcessorSection.java](jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/format/ProcessorSection.java)
- [jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/trace/format/api/ProcessorSection.java](jcl/src/openj9.traceformat/share/classes/com/ibm/jvm/trace/format/api/ProcessorSection.java)
- [runtime/cfdumper/romdump.c](runtime/cfdumper/romdump.c)
- [runtime/codert_vm/CodertVMHelpers.cpp](runtime/codert_vm/CodertVMHelpers.cpp)
- [runtime/codert_vm/decomp.cpp](runtime/codert_vm/decomp.cpp)
- [runtime/codert_vm/jswalk.c](runtime/codert_vm/jswalk.c)
- [runtime/compiler/runtime/MethodMetaData.c](runtime/compiler/runtime/MethodMetaData.c)
- [runtime/compiler/runtime/MethodMetaData.h](runtime/compiler/runtime/MethodMetaData.h)
- [runtime/exelib/common/libargs.c](runtime/exelib/common/libargs.c)
- [runtime/jit_vm/cthelpers.cpp](runtime/jit_vm/cthelpers.cpp)
- [runtime/oti/j9arch.h](runtime/oti/j9arch.h)
- [runtime/oti/j9dump.h](runtime/oti/j9dump.h)
- [runtime/oti/j9port.h](runtime/oti/j9port.h)
- [runtime/oti/j9protos.h](runtime/oti/j9protos.h)
- [runtime/port/unix/j9sysinfo.c](runtime/port/unix/j9sysinfo.c)
- [runtime/rasdump/TextFileStream.cpp](runtime/rasdump/TextFileStream.cpp)
- [runtime/rasdump/TextFileStream.hpp](runtime/rasdump/TextFileStream.hpp)
- [runtime/rasdump/dmpagent.c](runtime/rasdump/dmpagent.c)
- [runtime/rasdump/dmpsup.c](runtime/rasdump/dmpsup.c)
- [runtime/rasdump/javadump.cpp](runtime/rasdump/javadump.cpp)
- [runtime/rasdump/rasdump_internal.h](runtime/rasdump/rasdump_internal.h)
- [runtime/rasdump/trigger.c](runtime/rasdump/trigger.c)
- [runtime/rastrace/trclog.c](runtime/rastrace/trclog.c)
- [runtime/tests/port/j9strTest.c](runtime/tests/port/j9strTest.c)
- [runtime/tests/port/si.c](runtime/tests/port/si.c)
- [runtime/tests/shared/CompiledMethodTest.cpp](runtime/tests/shared/CompiledMethodTest.cpp)
- [runtime/vm/exceptiondescribe.c](runtime/vm/exceptiondescribe.c)
- [runtime/vm/gphandle.c](runtime/vm/gphandle.c)
- [runtime/vm/ownedmonitors.c](runtime/vm/ownedmonitors.c)
- [runtime/vm/swalk.c](runtime/vm/swalk.c)

</details>



This document describes the diagnostic and monitoring capabilities available in Eclipse OpenJ9. These features help developers troubleshoot issues, analyze JVM behavior, and optimize application performance. For information about methods performance monitoring specifically, see [Performance Monitoring](#).

## Overview of Diagnostic Features

OpenJ9 provides several diagnostic mechanisms that capture different aspects of the JVM state:

| Feature | Description | Trigger Mechanism |
|---------|-------------|-------------------|
| Java Core Dumps | Text-based snapshots of JVM state (threads, memory, locks) | Events, user-requested, JVM crashes |
| Heap Dumps | Binary snapshots of Java heap objects and references | Events, thresholds, user-requested |
| System Dumps | OS-level core dumps for forensic analysis | Serious JVM errors, user-requested |
| JIT Dumps | Information about Just-In-Time compilation | JIT failures, specific options |
| Trace | Runtime event tracking | Configuration options |
| Verbose Output | Detailed logging of specific subsystems | Command-line options |

## Diagnostic Architecture

OpenJ9's diagnostic system is designed to be configurable, extensible, and minimally impactful to application performance. The architecture follows an event-driven model:

```mermaid
graph TD
    subgraph "Diagnostic System Architecture"
        JVMEvents["JVM Events (Exceptions, GC, etc.)"] --> EventHooks["Event Hooks"]
        UserRequests["User Requests"] --> EventHooks
        SystemSignals["System Signals (SIGSEGV, etc.)"] --> EventHooks
        
        EventHooks --> DumpAgents["Dump Agents"]
        DumpAgents --> |"configures"| DumpSettings["Dump Settings\n(filters, ranges, etc.)"]
        
        DumpAgents --> JavaDumpWriter["JavaCoreDumpWriter"]
        DumpAgents --> HeapDumpWriter["Heap Dump Writer"]
        DumpAgents --> SystemDumpWriter["System Dump Writer"]
        DumpAgents --> JITDumpWriter["JIT Dump Writer"]
        
        JavaDumpWriter --> |"writes"| JavaCoreDump["Java Core Dump"]
        HeapDumpWriter --> |"writes"| HeapDump["Heap Dump"]
        SystemDumpWriter --> |"writes"| SystemDump["System Dump"]
        JITDumpWriter --> |"writes"| JITDump["JIT Dump"]
    end
```

Sources: [runtime/rasdump/javadump.cpp:227-402](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:227-402), [runtime/rasdump/dmpsup.c:73-101](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/dmpsup.c:73-101), [runtime/rasdump/trigger.c:58-87](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:58-87)

## Dump Configuration

The `-Xdump` command-line option is used to configure dump agents. The syntax is:

```
-Xdump:what[:[events][,filter][,range][,priority][,request][,opts]]
```

Where:
- `what`: Type of dump (java, heap, system, snap, jit)
- `events`: Events that trigger the dump (gpf, abort, throw, catch, user, etc.)
- `filter`: Filter based on class name or exception
- `range`: Number of dumps to produce
- `priority`: Order in which dumps are produced
- `request`: Special requests (e.g., exclusive, compact)
- `opts`: Additional options specific to the dump type

### Default Dump Settings

OpenJ9 includes default dump agent settings, which provide basic diagnostic coverage without requiring configuration:

```mermaid
graph LR
    subgraph "Default Dump Settings"
        OOM["OutOfMemoryError"] --- |"triggers"| HeapDump["Heap Dump"]
        OOM --- |"triggers"| JavaDump["Java Dump"]
        OOM --- |"triggers"| SystemDump["System Dump"]
        
        GPF["General Protection Fault"] --- |"triggers"| JavaDump
        GPF --- |"triggers"| SystemDump
        
        Abort["Abort Signal"] --- |"triggers"| JavaDump
        Abort --- |"triggers"| SystemDump
    end
```

Sources: [runtime/rasdump/dmpsup.c:73-101](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/dmpsup.c:73-101)

## Java Core Dumps

Java core dumps provide a comprehensive textual view of the JVM state at the time of dump creation. Their content includes:

```mermaid
graph TD
    subgraph "Java Core Dump Sections"
        TITLE["1TISIGINFO - Title & Trigger Information"]
        PROC["1CICPUINFO - Processor Information"]
        ENV["1CIENVINFO - Environment Variables"]
        MEM["1MEMINFO - Memory Information"]
        MON["1LKMONITOR - Lock Information"]
        THREAD["1XMTHDINFO - Thread Information"]
        CLASS["1CLSSINFO - Class Information"]
        SHARED["1SCLTINFO - Shared Classes Information"]
    end
```

### Key Sections Overview

1. **Title Section**
   - Timestamp and reason for the dump
   - JVM version and build information

2. **Processor Section**
   - CPU type, architecture, and features
   - Number of cores and processors

3. **Environment Section**
   - System properties
   - Command-line arguments
   - Environment variables

4. **Memory Section**
   - Heap usage statistics
   - Memory manager information
   - Memory segments details

5. **Monitor Section**
   - Java monitor locks
   - System monitor locks
   - Potential deadlocks

6. **Thread Section**
   - Thread states and stacks
   - Native threads information
   - Thread synchronization details
   - Monitor ownership information

7. **Class Section**
   - Classloader information
   - Loaded classes
   - Class path information

Sources: [runtime/rasdump/javadump.cpp:227-402](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:227-402), [runtime/rasdump/javadump.cpp:604-835](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:604-835)

## Stack Walking and Trace Mechanism

A critical component of diagnostics is the ability to walk thread stacks to generate stack traces. OpenJ9 implements sophisticated stack walking for both interpreter and JIT-compiled code.

```mermaid
graph TD
    subgraph "Stack Walking Components"
        JVMEvent["Exception or Dump Request"] --> WalkStackFrames["walkStackFrames()"]
        
        WalkStackFrames --> InterpFrame["Walk Interpreter Frames"]
        WalkStackFrames --> JITFrame["Walk JIT Frames"]
        WalkStackFrames --> NativeFrame["Walk Native Frames"]
        
        InterpFrame --> FrameInfo["- Method\n- Bytecode Offset\n- Line Number"]
        JITFrame --> JITInfo["- Method\n- JIT PC\n- Inlined Methods"]
        NativeFrame --> NativeInfo["- Native Method\n- Library\n- Address"]
        
        FrameInfo --> Formatter["Stack Trace Formatter"]
        JITInfo --> Formatter
        NativeInfo --> Formatter
        
        Formatter --> Output["Stack Trace Output"]
    end
```

The stack walking system handles:

- **Interpreter frames**: Standard Java method frames executed by the interpreter
- **JIT frames**: Methods compiled by the JIT compiler, including inlined methods
- **Native frames**: JNI method implementations and VM internal frames
- **Special frames**: Method handle invocation, JSR 292 frames, etc.

Sources: [runtime/vm/swalk.c:124-146](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/swalk.c:124-146), [runtime/codert_vm/jswalk.c](https://github.com/eclipse-openj9/openj9/blob/master/runtime/codert_vm/jswalk.c), [runtime/vm/exceptiondescribe.c:357-444](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/exceptiondescribe.c:357-444)

## Dump Trigger Mechanism

OpenJ9 provides multiple ways to trigger dumps:

1. **Automatic triggers**:
   - JVM errors (crashes, OutOfMemoryError)
   - Runtime events (excessive GC, class loading issues)
   - Performance issues (slow monitor enter, allocation failure)

2. **Programmatic triggers**:
   - `com.ibm.jvm.Dump.JavaDump()` - Produces a Java dump
   - `com.ibm.jvm.Dump.HeapDump()` - Produces a heap dump
   - `com.ibm.jvm.Dump.SystemDump()` - Produces a system dump
   - `com.ibm.jvm.Dump.SnapDump()` - Produces a snap dump

3. **External triggers**:
   - `kill -3` signal on Unix/Linux (SIGQUIT)
   - CTRL+BREAK on Windows
   - Management tools via JMX

```mermaid
sequenceDiagram
    participant App as Java Application
    participant JVM as OpenJ9 JVM
    participant Hooks as Event Hooks
    participant Agents as Dump Agents
    participant Writer as Dump Writers
    
    Note over App,JVM: Normal Execution
    
    alt Exception Thrown
        App->>JVM: throw OutOfMemoryError
        JVM->>Hooks: Exception Throw Event
        Hooks->>Agents: Check if dump needed
        Agents->>Agents: Check filters and config
        Agents->>Writer: Request dump
    else User Request
        App->>JVM: com.ibm.jvm.Dump.JavaDump()
        JVM->>Hooks: User Requested Event
        Hooks->>Agents: Check if dump needed
        Agents->>Writer: Request dump
    else Signal
        JVM->>JVM: Receive SIGQUIT
        JVM->>Hooks: Signal Event
        Hooks->>Agents: Check if dump needed
        Agents->>Writer: Request dump
    end
    
    Writer->>JVM: Collect JVM state
    Writer->>Writer: Format and write dump
    Writer->>App: Continue execution
```

Sources: [runtime/rasdump/trigger.c:89-106](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:89-106), [runtime/rasdump/dmpagent.c:74-89](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/dmpagent.c:74-89)

## System Information Gathering

OpenJ9 collects detailed system information for diagnostics, including:

- **Hardware information**: CPU type, cache sizes, features
- **Operating system details**: Version, patches, configuration
- **Process information**: Process ID, user, memory limits
- **Memory utilization**: Physical memory, swap space, memory segments
- **Thread states**: JVM threads, native threads, synchronization

Sources: [runtime/port/unix/j9sysinfo.c:228-276](https://github.com/eclipse-openj9/openj9/blob/master/runtime/port/unix/j9sysinfo.c:228-276), [runtime/rasdump/javadump.cpp:844-877](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:844-877)

## Monitor Information

OpenJ9 tracks Java monitor usage and can report:

- **Monitor owners**: Threads holding locks
- **Waiting threads**: Threads waiting to acquire locks
- **Monitor contention**: High-contention monitors
- **Potential deadlocks**: Circular dependencies in lock acquisition

This information is valuable for diagnosing thread contention issues and deadlocks.

Sources: [runtime/vm/ownedmonitors.c](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/ownedmonitors.c), [runtime/rasdump/javadump.cpp:336-337](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/javadump.cpp:336-337)

## General Protection Fault Handling

OpenJ9 includes specialized handling for General Protection Faults (GPFs) and other serious errors:

1. **Signal handling**: Captures signals like SIGSEGV, SIGBUS, SIGILL
2. **Crash analysis**: Attempts to determine the cause of the crash
3. **Register state capture**: Records CPU register values at crash time
4. **Dump generation**: Produces dumps to aid post-mortem analysis

Sources: [runtime/vm/gphandle.c:47-56](https://github.com/eclipse-openj9/openj9/blob/master/runtime/vm/gphandle.c:47-56), [runtime/rasdump/trigger.c:147-152](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:147-152)

## Integration with JVM Subsystems

The diagnostic system integrates with multiple JVM subsystems:

1. **Garbage Collection**: Tracks memory allocation/deallocation patterns
2. **JIT Compilation**: Records method compilation information
3. **Class Loading**: Monitors class loading/unloading activities
4. **Thread Management**: Observes thread creation/termination and states
5. **Lock Management**: Monitors lock acquisition/release patterns

Sources: [runtime/rasdump/trigger.c:89-106](https://github.com/eclipse-openj9/openj9/blob/master/runtime/rasdump/trigger.c:89-106)

## Conclusion

OpenJ9's diagnostic and monitoring capabilities provide comprehensive tools for understanding JVM behavior, troubleshooting issues, and optimizing performance. Using the features described in this document, developers can:

- Generate various types of dumps for analysis
- Configure dump behavior based on specific events
- Capture detailed information about the JVM state
- Analyze thread stacks and lock contention
- Integrate with external monitoring tools

These capabilities help make OpenJ9 a robust platform for enterprise Java applications, providing the necessary visibility into JVM internals when problems occur.

---

