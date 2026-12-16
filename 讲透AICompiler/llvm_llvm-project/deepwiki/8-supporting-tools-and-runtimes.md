<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/llvm-project · page 8 Supporting Tools and Runtimes · fetched 2026-11-17 -->

# Supporting Tools and Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compiler-rt/lib/tsan/go/tsan_go.cpp](compiler-rt/lib/tsan/go/tsan_go.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_defs.h](compiler-rt/lib/tsan/rtl/tsan_defs.h)
- [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp](compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_interface_ann.cpp](compiler-rt/lib/tsan/rtl/tsan_interface_ann.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_mman.cpp](compiler-rt/lib/tsan/rtl/tsan_mman.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_report.cpp](compiler-rt/lib/tsan/rtl/tsan_report.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_report.h](compiler-rt/lib/tsan/rtl/tsan_report.h)
- [compiler-rt/lib/tsan/rtl/tsan_rtl.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl.h](compiler-rt/lib/tsan/rtl/tsan_rtl.h)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_mutex.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp)
- [compiler-rt/lib/tsan/rtl/tsan_rtl_thread.cpp](compiler-rt/lib/tsan/rtl/tsan_rtl_thread.cpp)
- [compiler-rt/test/tsan/Linux/epoll_oneshot_norace.cpp](compiler-rt/test/tsan/Linux/epoll_oneshot_norace.cpp)
- [compiler-rt/test/tsan/Linux/fd_fcntl_dupfd_cloexec_norace.cpp](compiler-rt/test/tsan/Linux/fd_fcntl_dupfd_cloexec_norace.cpp)
- [compiler-rt/test/tsan/signal_abort_on_error.cpp](compiler-rt/test/tsan/signal_abort_on_error.cpp)
- [compiler-rt/test/tsan/signal_sigctx_clear_shadow.cpp](compiler-rt/test/tsan/signal_sigctx_clear_shadow.cpp)
- [lld/Common/CommonLinkerContext.cpp](lld/Common/CommonLinkerContext.cpp)
- [lld/ELF/Arch/ARM.cpp](lld/ELF/Arch/ARM.cpp)
- [lld/ELF/Config.h](lld/ELF/Config.h)
- [lld/ELF/Driver.cpp](lld/ELF/Driver.cpp)
- [lld/ELF/DriverUtils.cpp](lld/ELF/DriverUtils.cpp)
- [lld/ELF/EhFrame.cpp](lld/ELF/EhFrame.cpp)
- [lld/ELF/EhFrame.h](lld/ELF/EhFrame.h)
- [lld/ELF/InputFiles.cpp](lld/ELF/InputFiles.cpp)
- [lld/ELF/InputFiles.h](lld/ELF/InputFiles.h)
- [lld/ELF/InputSection.cpp](lld/ELF/InputSection.cpp)
- [lld/ELF/InputSection.h](lld/ELF/InputSection.h)
- [lld/ELF/LinkerScript.cpp](lld/ELF/LinkerScript.cpp)
- [lld/ELF/MapFile.cpp](lld/ELF/MapFile.cpp)
- [lld/ELF/MarkLive.cpp](lld/ELF/MarkLive.cpp)
- [lld/ELF/Options.td](lld/ELF/Options.td)
- [lld/ELF/OutputSections.cpp](lld/ELF/OutputSections.cpp)
- [lld/ELF/Relocations.cpp](lld/ELF/Relocations.cpp)
- [lld/ELF/SymbolTable.cpp](lld/ELF/SymbolTable.cpp)
- [lld/ELF/SymbolTable.h](lld/ELF/SymbolTable.h)
- [lld/ELF/Symbols.cpp](lld/ELF/Symbols.cpp)
- [lld/ELF/Symbols.h](lld/ELF/Symbols.h)
- [lld/ELF/SyntheticSections.cpp](lld/ELF/SyntheticSections.cpp)
- [lld/ELF/SyntheticSections.h](lld/ELF/SyntheticSections.h)
- [lld/ELF/Writer.cpp](lld/ELF/Writer.cpp)
- [lld/docs/ReleaseNotes.md](lld/docs/ReleaseNotes.md)
- [lld/docs/ld.lld.1](lld/docs/ld.lld.1)
- [lld/test/ELF/common-archive-lookup.s](lld/test/ELF/common-archive-lookup.s)
- [lld/test/ELF/driver.test](lld/test/ELF/driver.test)
- [lld/test/ELF/eh-frame-dynrel-offset.s](lld/test/ELF/eh-frame-dynrel-offset.s)
- [lld/test/ELF/eh-frame-fde-encoding.s](lld/test/ELF/eh-frame-fde-encoding.s)
- [lld/test/ELF/eh-frame-hdr-sdata8.s](lld/test/ELF/eh-frame-hdr-sdata8.s)
- [lld/test/ELF/eh-frame-hdr-zero-range.s](lld/test/ELF/eh-frame-hdr-zero-range.s)
- [lld/test/ELF/eh-frame-merge.s](lld/test/ELF/eh-frame-merge.s)
- [lld/test/ELF/eh-frame-negative-pcrel-sdata2.s](lld/test/ELF/eh-frame-negative-pcrel-sdata2.s)
- [lld/test/ELF/eh-frame-negative-pcrel-sdata4.s](lld/test/ELF/eh-frame-negative-pcrel-sdata4.s)
- [lld/test/ELF/invalid-cie-reference.s](lld/test/ELF/invalid-cie-reference.s)
- [lld/test/ELF/invalid/ehframe-broken-relocation.test](lld/test/ELF/invalid/ehframe-broken-relocation.test)
- [lld/test/ELF/keep-data-section-prefix.s](lld/test/ELF/keep-data-section-prefix.s)
- [lld/test/ELF/link-open-file.test](lld/test/ELF/link-open-file.test)
- [lld/test/ELF/linkerscript/nobits-offset.s](lld/test/ELF/linkerscript/nobits-offset.s)
- [lld/test/ELF/loongarch-eh-frame-hdr-zero-range.s](lld/test/ELF/loongarch-eh-frame-hdr-zero-range.s)
- [lld/test/ELF/map-file.s](lld/test/ELF/map-file.s)
- [lld/test/ELF/ppc64-long-branch-rel14.s](lld/test/ELF/ppc64-long-branch-rel14.s)
- [lld/test/ELF/randomize-section-padding.test](lld/test/ELF/randomize-section-padding.test)
- [lld/test/ELF/riscv-eh-frame-hdr-zero-range.s](lld/test/ELF/riscv-eh-frame-hdr-zero-range.s)
- [lld/test/ELF/sectionstart.s](lld/test/ELF/sectionstart.s)
- [lld/test/ELF/systemz-gotent-relax-align.s](lld/test/ELF/systemz-gotent-relax-align.s)
- [lld/test/ELF/tls-mismatch.s](lld/test/ELF/tls-mismatch.s)
- [lld/test/ELF/warn-backrefs.s](lld/test/ELF/warn-backrefs.s)
- [lld/test/ELF/why-live.test](lld/test/ELF/why-live.test)
- [lld/test/ELF/wrap-dynamic-debug.test](lld/test/ELF/wrap-dynamic-debug.test)
- [lld/test/ELF/x86-64-gotpc-relax-too-far-relr.s](lld/test/ELF/x86-64-gotpc-relax-too-far-relr.s)
- [lld/test/ELF/x86-64-plt.s](lld/test/ELF/x86-64-plt.s)
- [lld/test/ELF/x86-64-relax-jump-tables-eh-frame-hdr.s](lld/test/ELF/x86-64-relax-jump-tables-eh-frame-hdr.s)
- [lldb/include/lldb/Host/windows/PseudoConsole.h](lldb/include/lldb/Host/windows/PseudoConsole.h)
- [lldb/include/lldb/Target/Memory.h](lldb/include/lldb/Target/Memory.h)
- [lldb/include/lldb/Target/Process.h](lldb/include/lldb/Target/Process.h)
- [lldb/include/lldb/Target/ThreadPlanStack.h](lldb/include/lldb/Target/ThreadPlanStack.h)
- [lldb/source/API/SBProcess.cpp](lldb/source/API/SBProcess.cpp)
- [lldb/source/Host/windows/ConnectionConPTYWindows.cpp](lldb/source/Host/windows/ConnectionConPTYWindows.cpp)
- [lldb/source/Host/windows/PseudoConsole.cpp](lldb/source/Host/windows/PseudoConsole.cpp)
- [lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.cpp](lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.cpp)
- [lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.h](lldb/source/Plugins/Platform/POSIX/PlatformPOSIX.h)
- [lldb/source/Plugins/Platform/Windows/PlatformWindows.cpp](lldb/source/Plugins/Platform/Windows/PlatformWindows.cpp)
- [lldb/source/Plugins/Platform/Windows/PlatformWindows.h](lldb/source/Plugins/Platform/Windows/PlatformWindows.h)
- [lldb/source/Plugins/Process/Windows/Common/ProcessWindows.cpp](lldb/source/Plugins/Process/Windows/Common/ProcessWindows.cpp)
- [lldb/source/Plugins/Process/Windows/Common/ProcessWindows.h](lldb/source/Plugins/Process/Windows/Common/ProcessWindows.h)
- [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp](lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp)
- [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h](lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.h)
- [lldb/source/Plugins/Trace/intel-pt/TraceIntelPT.cpp](lldb/source/Plugins/Trace/intel-pt/TraceIntelPT.cpp)
- [lldb/source/Plugins/Trace/intel-pt/TraceIntelPTBundleLoader.cpp](lldb/source/Plugins/Trace/intel-pt/TraceIntelPTBundleLoader.cpp)
- [lldb/source/Target/Memory.cpp](lldb/source/Target/Memory.cpp)
- [lldb/source/Target/Process.cpp](lldb/source/Target/Process.cpp)
- [lldb/source/Target/ThreadList.cpp](lldb/source/Target/ThreadList.cpp)
- [lldb/source/Target/ThreadPlanSingleThreadTimeout.cpp](lldb/source/Target/ThreadPlanSingleThreadTimeout.cpp)
- [lldb/source/Target/ThreadPlanStack.cpp](lldb/source/Target/ThreadPlanStack.cpp)
- [lldb/test/API/functionalities/gdb_remote_client/TestAttachWaitConnected.py](lldb/test/API/functionalities/gdb_remote_client/TestAttachWaitConnected.py)
- [lldb/test/API/functionalities/gdb_remote_client/TestEmptyThreadList.py](lldb/test/API/functionalities/gdb_remote_client/TestEmptyThreadList.py)
- [lldb/test/API/functionalities/gdb_remote_client/TestObjCRuntimeNoInferiorCall.py](lldb/test/API/functionalities/gdb_remote_client/TestObjCRuntimeNoInferiorCall.py)
- [lldb/test/API/functionalities/gdb_remote_client/libobjc.A.dylib.yaml](lldb/test/API/functionalities/gdb_remote_client/libobjc.A.dylib.yaml)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/Makefile](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/Makefile)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/TestProcessLoadErrorPostmortem.py](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/TestProcessLoadErrorPostmortem.py)
- [lldb/test/API/functionalities/load_unload/process-load-error-postmortem/main.c](lldb/test/API/functionalities/load_unload/process-load-error-postmortem/main.c)
- [lldb/test/API/functionalities/postmortem/wow64_minidump/TestWow64MiniDump.py](lldb/test/API/functionalities/postmortem/wow64_minidump/TestWow64MiniDump.py)
- [lldb/test/API/python_api/process/address-masks/TestAddressMasks.py](lldb/test/API/python_api/process/address-masks/TestAddressMasks.py)
- [lldb/unittests/Target/CMakeLists.txt](lldb/unittests/Target/CMakeLists.txt)
- [lldb/unittests/Target/MemoryTest.cpp](lldb/unittests/Target/MemoryTest.cpp)
- [lldb/unittests/Target/ThreadPlanStackTest.cpp](lldb/unittests/Target/ThreadPlanStackTest.cpp)
- [llvm/docs/DynamicDebugging.md](llvm/docs/DynamicDebugging.md)
- [llvm/include/llvm/Support/Compiler.h](llvm/include/llvm/Support/Compiler.h)
- [llvm/include/llvm/Support/FileOutputBuffer.h](llvm/include/llvm/Support/FileOutputBuffer.h)
- [llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp](llvm/lib/ExecutionEngine/Orc/TargetProcess/RegisterEHFrames.cpp)
- [llvm/lib/Support/FileOutputBuffer.cpp](llvm/lib/Support/FileOutputBuffer.cpp)
- [llvm/unittests/Support/FileOutputBufferTest.cpp](llvm/unittests/Support/FileOutputBufferTest.cpp)
- [orc-rt/CMakeLists.txt](orc-rt/CMakeLists.txt)
- [orc-rt/include/CMakeLists.txt](orc-rt/include/CMakeLists.txt)
- [orc-rt/include/orc-rt-c/bedrock/Session.h](orc-rt/include/orc-rt-c/bedrock/Session.h)
- [orc-rt/include/orc-rt-c/config.h.in](orc-rt/include/orc-rt-c/config.h.in)
- [orc-rt/include/orc-rt-c/support/Compiler.h](orc-rt/include/orc-rt-c/support/Compiler.h)
- [orc-rt/include/orc-rt-c/support/LogLevel.h](orc-rt/include/orc-rt-c/support/LogLevel.h)
- [orc-rt/include/orc-rt-c/support/Logging.h](orc-rt/include/orc-rt-c/support/Logging.h)
- [orc-rt/include/orc-rt-internal/bedrock/sys/Memory.h](orc-rt/include/orc-rt-internal/bedrock/sys/Memory.h)
- [orc-rt/include/orc-rt-internal/support/Environment.h](orc-rt/include/orc-rt-internal/support/Environment.h)
- [orc-rt/include/orc-rt-internal/support/sys/CacheControl.h](orc-rt/include/orc-rt-internal/support/sys/CacheControl.h)
- [orc-rt/include/orc-rt-internal/support/sys/Errno.h](orc-rt/include/orc-rt-internal/support/sys/Errno.h)
- [orc-rt/include/orc-rt-internal/tools/OptionParser.h](orc-rt/include/orc-rt-internal/tools/OptionParser.h)
- [orc-rt/include/orc-rt/connect-tcp/TCPConnector.h](orc-rt/include/orc-rt/connect-tcp/TCPConnector.h)
- [orc-rt/include/orc-rt/support/BitmaskEnum.h](orc-rt/include/orc-rt/support/BitmaskEnum.h)
- [orc-rt/include/orc-rt/support/Compiler.h](orc-rt/include/orc-rt/support/Compiler.h)
- [orc-rt/include/orc-rt/support/ExecutorAddress.h](orc-rt/include/orc-rt/support/ExecutorAddress.h)
- [orc-rt/include/orc-rt/support/Mangling.h](orc-rt/include/orc-rt/support/Mangling.h)
- [orc-rt/include/orc-rt/support/bit.h](orc-rt/include/orc-rt/support/bit.h)
- [orc-rt/lib/bedrock/CMakeLists.txt](orc-rt/lib/bedrock/CMakeLists.txt)
- [orc-rt/lib/bedrock/GDBJITRegistrar.cpp](orc-rt/lib/bedrock/GDBJITRegistrar.cpp)
- [orc-rt/lib/connect-socket/CMakeLists.txt](orc-rt/lib/connect-socket/CMakeLists.txt)
- [orc-rt/lib/connect-socket/sys/windows/sps/SimpleRemoteCAOverSocket.cpp](orc-rt/lib/connect-socket/sys/windows/sps/SimpleRemoteCAOverSocket.cpp)
- [orc-rt/lib/connect-tcp/CMakeLists.txt](orc-rt/lib/connect-tcp/CMakeLists.txt)
- [orc-rt/lib/connect-tcp/TCPConnectConnector.cpp](orc-rt/lib/connect-tcp/TCPConnectConnector.cpp)
- [orc-rt/lib/connect-tcp/TCPConnectorHelpers.cpp](orc-rt/lib/connect-tcp/TCPConnectorHelpers.cpp)
- [orc-rt/lib/connect-tcp/TCPConnectorHelpers.h](orc-rt/lib/connect-tcp/TCPConnectorHelpers.h)
- [orc-rt/lib/connect-tcp/TCPListenConnector.cpp](orc-rt/lib/connect-tcp/TCPListenConnector.cpp)
- [orc-rt/lib/connect-tcp/sys/windows/TCPConnect.cpp](orc-rt/lib/connect-tcp/sys/windows/TCPConnect.cpp)
- [orc-rt/lib/connect-tcp/sys/windows/TCPListen.cpp](orc-rt/lib/connect-tcp/sys/windows/TCPListen.cpp)
- [orc-rt/lib/connect/CMakeLists.txt](orc-rt/lib/connect/CMakeLists.txt)
- [orc-rt/lib/support/CMakeLists.txt](orc-rt/lib/support/CMakeLists.txt)
- [orc-rt/test/tools/CMakeLists.txt](orc-rt/test/tools/CMakeLists.txt)
- [orc-rt/test/tools/orc-rt-log-check.cpp](orc-rt/test/tools/orc-rt-log-check.cpp)
- [orc-rt/test/tools/orc-rt-process-info-check.cpp](orc-rt/test/tools/orc-rt-process-info-check.cpp)
- [orc-rt/test/unit/CMakeLists.txt](orc-rt/test/unit/CMakeLists.txt)
- [orc-rt/test/unit/support/CAPICompileTest.c](orc-rt/test/unit/support/CAPICompileTest.c)
- [orc-rt/test/unit/support/CompilerTest.cpp](orc-rt/test/unit/support/CompilerTest.cpp)
- [orc-rt/test/unit/support/LoggingTest.cpp](orc-rt/test/unit/support/LoggingTest.cpp)
- [orc-rt/test/unit/support/ManglingTest.cpp](orc-rt/test/unit/support/ManglingTest.cpp)
- [orc-rt/test/unit/tools/OptionParserTest.cpp](orc-rt/test/unit/tools/OptionParserTest.cpp)
- [orc-rt/tools/ogre/CMakeLists.txt](orc-rt/tools/ogre/CMakeLists.txt)
- [orc-rt/tools/ogre/ogre.cpp](orc-rt/tools/ogre/ogre.cpp)

</details>



The LLVM project extends beyond the core compiler and optimizer, providing a comprehensive ecosystem of tools and runtime libraries required for modern software development. These components handle everything from final binary generation and debugging to post-link optimization, standard libraries, and high-performance parallel or heterogeneous execution, orchestrated via the top-level runtimes build infrastructure.

### LLD Linker
LLD is a high-performance linker that acts as a drop-in replacement for system linkers. It is designed for speed and supports multiple binary formats including ELF, COFF, MachO, and WebAssembly. The linker architecture is divided into target-independent logic and architecture-specific backends. For example, the ELF linker manages relocation processing and synthetic sections like `GnuPropertySection` [lld/ELF/SyntheticSections.cpp:148-191]() and `EhFrameSection` [lld/ELF/SyntheticSections.h:45-67](), driven by the main driver logic [lld/ELF/Driver.cpp:1-176]().

For details, see [LLD Linker](#8.1).

Sources: [lld/ELF/SyntheticSections.cpp:148-191](), [lld/ELF/SyntheticSections.h:45-67](), [lld/ELF/Driver.cpp:1-176]()

### LLDB Debugger
LLDB is a next-generation debugger built as a set of reusable components. It leverages the Clang AST for expression evaluation and type resolution. LLDB provides a robust platform abstraction layer to handle OS-specific process and symbol management. The core `Process` class [lldb/include/lldb/Target/Process.h:1-200]() and its implementation [lldb/source/Target/Process.cpp:1-186]() manage the debuggee's state, including memory, threads, and breakpoints, with protocol plugins like `ProcessGDBRemote` [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201](). It also includes a Debug Adapter Protocol (DAP) server (`lldb-dap`) for integration with modern IDEs.

For details, see [LLDB Debugger](#8.2).

Sources: [lldb/include/lldb/Target/Process.h:1-200](), [lldb/source/Target/Process.cpp:1-186](), [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201]()

### Compiler-RT: Sanitizers and Builtins
The `compiler-rt` project provides low-level target-specific hooks and runtime libraries. This includes the "Sanitizers" (ASan, MSan, TSan, HWASan, UBSan, etc.) which detect memory errors and data races at runtime. For example, ThreadSanitizer (`TSan`) implements report formatting and stack symbolization via `SymbolizeStack` in `tsan_rtl_report.cpp` [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136]() and POSIX interceptors in `tsan_interceptors_posix.cpp` [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp:1-202](). Additionally, it contains the `builtins` library, which provides generic and architecture-optimized implementations for core runtime functions.

For details, see [Compiler-RT: Sanitizers and Runtime Libraries](#8.3).

Sources: [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136](), [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp:1-202]()

### libcxx and libcxxabi: C++ Standard Library
LLVM's C++ standard library, `libc++`, is a high-performance implementation of the C++ standard. It is modularized into headers to improve compilation times and follows a strict ABI policy. The project also includes `libc++abi` for low-level features like exception handling and demangling, and `libunwind` for stack unwinding, all managed under the runtimes infrastructure.

For details, see [libcxx and libcxxabi: C++ Standard Library](#8.4).

Sources: [orc-rt/lib/bedrock/CMakeLists.txt:1-110]()

### BOLT Post-Link Optimizer
BOLT (Binary Optimization and Layout Tool) is a post-link optimizer that reorders code within a binary based on execution profiles to improve cache utilization and branch prediction. It operates on a rewriting pipeline, transforming functions into `BinaryFunction` objects stored in a `BinaryContext` to apply advanced optimization passes like identical code folding and long jump relaxation.

For details, see [BOLT Post-Link Optimizer](#8.5).

Sources: [orc-rt/tools/ogre/ogre.cpp:1-176]()

### OpenMP Runtime and Offload Infrastructure
The OpenMP implementation provides a runtime library (`libomp`) for multi-threaded execution on CPUs and an "offload" infrastructure for GPU execution. The offload system supports AMDGPU, CUDA, and Level Zero through a plugin architecture and `liboffload`. The `OMPIRBuilder` handles the generation of OpenMP-specific LLVM IR to ensure efficient execution on heterogeneous systems.

For details, see [OpenMP Runtime and Offload Infrastructure](#8.6).

Sources: [orc-rt/include/CMakeLists.txt:1-112]()

### libclc, ORC JIT Runtime, libsycl, and Polly
This section covers specialized runtimes and optimization tools:
*   **libclc**: An implementation of the OpenCL C standard library for GPU targets like AMDGPU, NVPTX, and SPIR-V.
*   **ORC JIT**: A modular JIT infrastructure (`orc-rt`) for on-request compilation of LLVM IR, structured around bedrock services (`Session`, `SimpleNativeMemoryMap`, `NativeDylibManager`, `ThreadPoolRunner`) [orc-rt/lib/bedrock/CMakeLists.txt:1-110](), Simple Packed Serialization (SPS), and tools like the ORC Generic Runtime Environment (`ogre`) [orc-rt/tools/ogre/ogre.cpp:1-176]() and `OrcRTUnitTests` [orc-rt/test/unit/CMakeLists.txt:1-193]().
*   **libsycl**: The SYCL 2020 runtime library implementation.
*   **Polly**: A polyhedral loop optimizer that performs advanced loop transformations to improve data locality and parallelism.

For details, see [libclc, ORC JIT Runtime, libsycl, and Polly](#8.7).

Sources: [orc-rt/lib/bedrock/CMakeLists.txt:1-110](), [orc-rt/tools/ogre/ogre.cpp:1-176](), [orc-rt/test/unit/CMakeLists.txt:1-193](), [orc-rt/include/CMakeLists.txt:1-112]()

---

## Tooling Interaction Overview

The following diagram illustrates how these supporting tools interact during the lifecycle of a program, from linking to post-link optimization and debugging.

### Lifecycle of an LLVM-based Binary
```mermaid
graph TD
    subgraph "Build_Time"
        OBJ["Object_Files_(.o)" ] --> LLD["lld::elf::link"]
        LLD --> BIN["Linked_Binary"]
    end

    subgraph "Post_Link"
        BIN --> BOLT["bolt::RewriteInstance"]
        PROF["Profile_Data"] --> BOLT
        BOLT --> OPT_BIN["Optimized_Binary"]
    end

    subgraph "Runtime"
        OPT_BIN --> CR["compiler-rt_Sanitizers"]
        OPT_BIN --> ORCRT["orc_rt::Session"]
        OPT_BIN --> OMP["OpenMP_/_Offload"]
    end

    subgraph "Debugging"
        OPT_BIN --> LLDB["lldb_private::Process"]
        LLDB -- "DWARF" --> SYM["Symbol_File"]
    end

    style LLD stroke-width:2px
    style LLDB stroke-width:2px
    style BOLT stroke-width:2px
```
Sources: [lld/ELF/Driver.cpp:1-176](), [orc-rt/tools/ogre/ogre.cpp:1-176]()

---

## System Entities to Code Mapping

This table and diagram bridge high-level system components to their primary implementation files and configurations.

| System Component | Core Code Entity | Primary Location |
| :--- | :--- | :--- |
| **LLD ELF Driver** | `lld::elf::link` | [lld/ELF/Driver.cpp:1-176]() |
| **LLD Synthetic Sections** | `GnuPropertySection` | [lld/ELF/SyntheticSections.cpp:148-191]() |
| **LLDB Process Abstraction** | `lldb_private::Process` | [lldb/include/lldb/Target/Process.h:1-200]() |
| **GDB-Remote Process Plugin** | `lldb_private::process_gdb_remote::ProcessGDBRemote` | [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201]() |
| **ThreadSanitizer Reports** | `__tsan::SymbolizeStack` | [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136]() |
| **ORC JIT Runtime Bedrock** | `orc_rt::Session` | [orc-rt/lib/bedrock/CMakeLists.txt:1-110]() |
| **ORC Generic Runtime Environment** | `ogre` tool | [orc-rt/tools/ogre/ogre.cpp:1-176]() |

### Code Entity Relationship Diagram
```mermaid
graph LR
    subgraph "Linker_Space"
        Driver["lld/ELF/Driver.cpp::link"]
        Synth["lld/ELF/SyntheticSections.cpp::GnuPropertySection"]
    end

    subgraph "Debugger_Space"
        ProcH["lldb/include/lldb/Target/Process.h::Process"]
        ProcCPP["lldb/source/Target/Process.cpp::Process"]
        GDBRemote["lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp::ProcessGDBRemote"]
    end

    subgraph "Sanitizer_Space"
        TsanReport["compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp::SymbolizeStack"]
        TsanInter["compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp"]
    end

    subgraph "ORC_JIT_Space"
        Bedrock["orc-rt/lib/bedrock/CMakeLists.txt::orc-rt-bedrock"]
        Ogre["orc-rt/tools/ogre/ogre.cpp::main"]
    end

    Driver -- "Constructs" --> Synth
    ProcH -- "Implemented_by" --> ProcCPP
    ProcCPP -- "Delegates_To" --> GDBRemote
    TsanReport -- "Uses" --> TsanInter
    Ogre -- "Initializes" --> Bedrock
```
Sources: [lld/ELF/Driver.cpp:1-176](), [lld/ELF/SyntheticSections.cpp:148-191](), [lldb/include/lldb/Target/Process.h:1-200](), [lldb/source/Target/Process.cpp:1-186](), [lldb/source/Plugins/Process/gdb-remote/ProcessGDBRemote.cpp:1-201](), [compiler-rt/lib/tsan/rtl/tsan_rtl_report.cpp:103-136](), [compiler-rt/lib/tsan/rtl/tsan_interceptors_posix.cpp:1-202](), [orc-rt/lib/bedrock/CMakeLists.txt:1-110](), [orc-rt/tools/ogre/ogre.cpp:1-176]()

---

