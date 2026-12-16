<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · extra page Unix and Windows Ports · fetched 2026-11-17 -->

# Unix and Windows Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/select.rst](docs/library/select.rst)
- [docs/unix/quickref.rst](docs/unix/quickref.rst)
- [extmod/modselect.c](extmod/modselect.c)
- [logo/vector-logo-2.ico](logo/vector-logo-2.ico)
- [mpy-cross/mpy-cross.vcxproj](mpy-cross/mpy-cross.vcxproj)
- [ports/cc3200/hal/cc3200_asm.h](ports/cc3200/hal/cc3200_asm.h)
- [ports/cc3200/hal/cc3200_hal.c](ports/cc3200/hal/cc3200_hal.c)
- [ports/cc3200/mpthreadport.c](ports/cc3200/mpthreadport.c)
- [ports/cc3200/telnet/telnet.c](ports/cc3200/telnet/telnet.c)
- [ports/esp32/mpthreadport.c](ports/esp32/mpthreadport.c)
- [ports/esp8266/posix_helpers.c](ports/esp8266/posix_helpers.c)
- [ports/renesas-ra/mpthreadport.c](ports/renesas-ra/mpthreadport.c)
- [ports/stm32/gccollect.c](ports/stm32/gccollect.c)
- [ports/stm32/mpconfigport_nanbox.h](ports/stm32/mpconfigport_nanbox.h)
- [ports/stm32/mpthreadport.c](ports/stm32/mpthreadport.c)
- [ports/unix/Makefile](ports/unix/Makefile)
- [ports/unix/README.md](ports/unix/README.md)
- [ports/unix/alloc.c](ports/unix/alloc.c)
- [ports/unix/coverage.c](ports/unix/coverage.c)
- [ports/unix/gccollect.c](ports/unix/gccollect.c)
- [ports/unix/main.c](ports/unix/main.c)
- [ports/unix/modos.c](ports/unix/modos.c)
- [ports/unix/mpconfigport.h](ports/unix/mpconfigport.h)
- [ports/unix/mpconfigport.mk](ports/unix/mpconfigport.mk)
- [ports/unix/mpthreadport.c](ports/unix/mpthreadport.c)
- [ports/unix/mpthreadport.h](ports/unix/mpthreadport.h)
- [ports/unix/stack_size.h](ports/unix/stack_size.h)
- [ports/unix/variants/coverage/frzmpy/frzmpy4.py](ports/unix/variants/coverage/frzmpy/frzmpy4.py)
- [ports/unix/variants/coverage/mpconfigvariant.h](ports/unix/variants/coverage/mpconfigvariant.h)
- [ports/unix/variants/coverage/mpconfigvariant.mk](ports/unix/variants/coverage/mpconfigvariant.mk)
- [ports/unix/variants/longlong/mpconfigvariant.h](ports/unix/variants/longlong/mpconfigvariant.h)
- [ports/unix/variants/longlong/mpconfigvariant.mk](ports/unix/variants/longlong/mpconfigvariant.mk)
- [ports/unix/variants/minimal/mpconfigvariant.h](ports/unix/variants/minimal/mpconfigvariant.h)
- [ports/unix/variants/minimal/mpconfigvariant.mk](ports/unix/variants/minimal/mpconfigvariant.mk)
- [ports/unix/variants/mpconfigvariant_common.h](ports/unix/variants/mpconfigvariant_common.h)
- [ports/unix/variants/nanbox/mpconfigvariant.h](ports/unix/variants/nanbox/mpconfigvariant.h)
- [ports/unix/variants/nanbox/mpconfigvariant.mk](ports/unix/variants/nanbox/mpconfigvariant.mk)
- [ports/unix/variants/standard/mpconfigvariant.h](ports/unix/variants/standard/mpconfigvariant.h)
- [ports/unix/variants/standard/mpconfigvariant.mk](ports/unix/variants/standard/mpconfigvariant.mk)
- [ports/windows/Makefile](ports/windows/Makefile)
- [ports/windows/README.md](ports/windows/README.md)
- [ports/windows/micropython.rc](ports/windows/micropython.rc)
- [ports/windows/micropython.vcxproj](ports/windows/micropython.vcxproj)
- [ports/windows/mpconfigport.h](ports/windows/mpconfigport.h)
- [ports/windows/mpconfigport.mk](ports/windows/mpconfigport.mk)
- [ports/windows/msvc/common.props](ports/windows/msvc/common.props)
- [ports/windows/msvc/debug.props](ports/windows/msvc/debug.props)
- [ports/windows/msvc/genhdr.targets](ports/windows/msvc/genhdr.targets)
- [ports/windows/msvc/paths.props](ports/windows/msvc/paths.props)
- [ports/windows/msvc/release.props](ports/windows/msvc/release.props)
- [ports/windows/msvc/sources.props](ports/windows/msvc/sources.props)
- [ports/windows/msvc/sys/time.h](ports/windows/msvc/sys/time.h)
- [ports/windows/variants/dev/manifest.py](ports/windows/variants/dev/manifest.py)
- [ports/windows/variants/dev/mpconfigvariant.h](ports/windows/variants/dev/mpconfigvariant.h)
- [ports/windows/variants/dev/mpconfigvariant.props](ports/windows/variants/dev/mpconfigvariant.props)
- [ports/windows/variants/manifest.py](ports/windows/variants/manifest.py)
- [ports/windows/variants/standard/mpconfigvariant.props](ports/windows/variants/standard/mpconfigvariant.props)
- [py/malloc.c](py/malloc.c)
- [py/mpthread.h](py/mpthread.h)
- [shared/runtime/pyexec.c](shared/runtime/pyexec.c)
- [shared/runtime/pyexec.h](shared/runtime/pyexec.h)
- [tests/basics/bytearray_byte_operations.py](tests/basics/bytearray_byte_operations.py)
- [tests/basics/bytes_find.py](tests/basics/bytes_find.py)
- [tests/basics/bytes_index.py](tests/basics/bytes_index.py)
- [tests/basics/string_find.py](tests/basics/string_find.py)
- [tests/basics/string_index.py](tests/basics/string_index.py)
- [tests/extmod/select_ipoll.py](tests/extmod/select_ipoll.py)
- [tests/extmod/select_poll_basic.py](tests/extmod/select_poll_basic.py)
- [tests/extmod/select_poll_custom.py](tests/extmod/select_poll_custom.py)
- [tests/extmod/select_poll_custom.py.exp](tests/extmod/select_poll_custom.py.exp)
- [tests/extmod/select_poll_eintr.py](tests/extmod/select_poll_eintr.py)
- [tests/extmod/select_poll_eintr.py.exp](tests/extmod/select_poll_eintr.py.exp)
- [tests/extmod/select_poll_fd.py](tests/extmod/select_poll_fd.py)
- [tests/extmod/select_poll_udp.py](tests/extmod/select_poll_udp.py)
- [tests/extmod/socket_udp_nonblock.py](tests/extmod/socket_udp_nonblock.py)
- [tests/extmod/tls_noleak.py](tests/extmod/tls_noleak.py)
- [tests/extmod/tls_sslcontext_micropython.py](tests/extmod/tls_sslcontext_micropython.py)
- [tests/extmod/tls_threads.py](tests/extmod/tls_threads.py)
- [tests/extmod/vfs_fat_ilistdir_del.py](tests/extmod/vfs_fat_ilistdir_del.py)
- [tests/extmod/vfs_lfs_ilistdir_del.py](tests/extmod/vfs_lfs_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_del.py](tests/extmod/vfs_posix_ilistdir_del.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py](tests/extmod/vfs_posix_ilistdir_filter.py)
- [tests/extmod/vfs_posix_ilistdir_filter.py.exp](tests/extmod/vfs_posix_ilistdir_filter.py.exp)
- [tests/float/math_constants.py](tests/float/math_constants.py)
- [tests/float/math_constants_extra.py](tests/float/math_constants_extra.py)
- [tests/ports/unix/extra_coverage.py](tests/ports/unix/extra_coverage.py)
- [tests/ports/unix/extra_coverage.py.exp](tests/ports/unix/extra_coverage.py.exp)

</details>



## Purpose and Scope

The Unix and Windows ports of MicroPython provide a hosted execution environment, enabling MicroPython to run as an application on general-purpose operating systems including Linux, macOS, FreeBSD, and Microsoft Windows. Unlike bare-metal ports that interface directly with microcontroller hardware, host ports leverage the underlying OS kernel, standard C library, filesystem APIs, and threading libraries. 

These ports are primarily utilized for:
- Developing and testing core MicroPython features and extensions without needing physical hardware.
- Running automated test suites via `run-tests.py`.
- Utilizing MicroPython as a general-purpose scripting language inside host operating systems.
- Code coverage analysis and profiling via specialized build variants.

Sources: `ports/unix/Makefile:1-50`, `ports/unix/mpconfigport.h:1-43`, `ports/windows/Makefile:1-30`, `ports/windows/mpconfigport.h:1-40`

---

## Port Architecture and Variants

Both host ports share core runtime components from `py/` and `extmod/`, but implement port-specific configuration layers (`mpconfigport.h`) and build definitions (`Makefile`). 

The Unix port supports multiple **variants** defined under `ports/unix/variants/` (such as `standard`, `minimal`, `coverage`, `longlong`, and `nanbox`) [ports/unix/Makefile:1-10]. Each variant overrides compile-time feature flags via `mpconfigvariant.h` and `mpconfigvariant.mk`. For instance, the `coverage` variant enables all possible features, split heaps, and memory backup mechanisms to maximize test coverage `[ports/unix/variants/coverage/mpconfigvariant.h:27-59]()`.

```mermaid
graph TD
    sub5["Host OS Environment"] -->|Invocation| sub4["main.c"]
    sub4 --> sub3["mpconfigport.h / mpconfigvariant.h"]
    sub3 --> sub2["MicroPython Core (py/)"]
    sub2 --> sub1["VFS & POSIX Layer (extmod/)"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Host port structural dependency and configuration flow.*

Sources: `ports/unix/Makefile:1-30`, `ports/unix/mpconfigport.h:35-65`, `ports/unix/variants/coverage/mpconfigvariant.h:27-60`

---

## REPL, Initialization, and Execution Loop

The entry point for both Unix and Windows host ports resides in `ports/unix/main.c` [ports/unix/main.c:1-60, ports/windows/Makefile:68-75]. The initialization sequence performs the following steps:
1. Allocates and initializes the garbage collection heap (`heap_size`) [ports/unix/main.c:64-68].
2. Initializes the MicroPython runtime via `mp_init()` (invoked via core startup paths).
3. Mounts the virtual file system (`VFS`) using the POSIX backend (`MICROPY_VFS_POSIX`) [ports/unix/mpconfigport.h:117-123].
4. Parses command-line arguments, sets up `sys.argv` and `sys.path`.
5. Executes scripts provided via arguments, stdin, or enters the Read-Eval-Print Loop (`do_repl()`) [ports/unix/main.c:190-206].

The REPL loop delegates interaction modes to `shared/runtime/pyexec.c`, supporting both raw REPL (`pyexec_raw_repl`) and friendly interactive REPL (`pyexec_friendly_repl`) [ports/unix/main.c:190-206, shared/runtime/pyexec.c:43-60].

```mermaid
graph TD
    A["main() [ports/unix/main.c]"] --> B["gc_init() / mp_init()"]
    B --> C["mp_obj_list_init(sys.argv)"]
    C --> D{"Arguments Provided?"}
    D -->|Yes| E["execute_from_lexer() [ports/unix/main.c]"]
    D -->|No| F["do_repl() [ports/unix/main.c]"]
    F --> G{"Repl Mode"}
    G -->|Raw| H["pyexec_raw_repl() [shared/runtime/pyexec.c]"]
    G -->|Friendly| I["pyexec_friendly_repl() [shared/runtime/pyexec.c]"]
    H --> J["parse_compile_execute() [shared/runtime/pyexec.c]"]
    I --> J

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Execution initialization and REPL flow bridging host main entry to core execution functions.*

Sources: `ports/unix/main.c:60-206`, `shared/runtime/pyexec.c:43-125`

---

## Threading and Garbage Collection Integration

When multi-threading is enabled (`MICROPY_PY_THREAD=1`), the Unix port implements POSIX threads (`pthread`) in `ports/unix/mpthreadport.c` [ports/unix/mpthreadport.c:36-70]. 

Because MicroPython's garbage collector must scan all active thread stacks and CPU registers for root pointers, the Unix port utilizes a POSIX signal-based mechanism (`MP_THREAD_GC_SIGNAL`, typically configured to `SIGRTMIN + 5` or `SIGUSR1`) [ports/unix/mpthreadport.c:45-58]. 

### Garbage Collection Root Scanning Workflow
1. When a garbage collection cycle requires scanning other threads, `mp_thread_gc_others()` broadcasts `MP_THREAD_GC_SIGNAL` to all active `pthread` instances.
2. The registered signal handler `mp_thread_gc()` intercepts the signal on target threads [ports/unix/mpthreadport.c:96-115].
3. The handler invokes `gc_helper_collect_regs_and_stack()` to push CPU registers onto the stack and scan the active stack range [ports/unix/mpthreadport.c:96-103].
4. Pystack roots are inspected if pystack is enabled [ports/unix/mpthreadport.c:105-108].
5. A POSIX semaphore (`sem_post`) is signaled to unblock the collector thread [ports/unix/mpthreadport.c:110-113].

```mermaid
graph TD
    A["gc_collect() [py/gc.c]"] --> B["mp_thread_gc_others() [ports/unix/mpthreadport.c]"]
    B -->|pthread_kill| C["MP_THREAD_GC_SIGNAL"]
    C --> D["mp_thread_gc() [ports/unix/mpthreadport.c]"]
    D --> E["gc_helper_collect_regs_and_stack()"]
    E --> F["sem_post(&thread_signal_done) [ports/unix/mpthreadport.c]"]
    F --> G["Resume Collector Thread"]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 3: POSIX thread signal-based root scanning data flow during garbage collection.*

Sources: `ports/unix/mpthreadport.c:36-115`, `ports/unix/mpconfigport.h:141-146`

---

## Build Systems and MSVC Compilation

### Unix Build System
The Unix port uses a standard GNU Make infrastructure [ports/unix/Makefile:1-50]. It evaluates host system flags via `uname -s` [ports/unix/Makefile:40-41], sets compiler warnings (`-Wall -Wextra`) [ports/unix/Makefile:54-55], links against `libm` and `-lpthread` [ports/unix/Makefile:125-128], and manages optional submodules like `libffi` or `btstack` [ports/unix/Makefile:157-194].

### Windows Build System
The Windows port supports two primary compilation workflows:
1. **MinGW-w64 / GCC**: Driven via `ports/windows/Makefile`, utilizing POSIX emulation layers and Win32 system libraries (`-lws2_32`, `-lbcrypt`) [ports/windows/Makefile:49-96].
2. **Microsoft Visual Studio (MSVC)**: Driven via MSBuild solution and project files under `ports/windows/msvc/` [ports/windows/msvc/genhdr.targets:1-10]. 

The MSVC build process relies on custom MSBuild targets (`GenerateHeaders`, `MakeQstrDefs`, `CollectCompressedData`) defined in `ports/windows/msvc/genhdr.targets` [ports/windows/msvc/genhdr.targets:7-15]. Preprocessed C source files are filtered and passed through Python scripts (`makeqstrdefs.py`) to generate `qstrdefs.generated.h` and `moduledefs.h` prior to compiling object files [ports/windows/msvc/genhdr.targets:36-115].

Sources: `ports/unix/Makefile:40-128`, `ports/windows/Makefile:45-96`, `ports/windows/msvc/genhdr.targets:1-35`

---

