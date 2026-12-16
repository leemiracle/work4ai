<!-- source: DeepWiki mcp.deepwiki.com · repo micropython/micropython · page 8 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/develop/extendingmicropython.rst](docs/develop/extendingmicropython.rst)
- [docs/develop/img/bitmap.png](docs/develop/img/bitmap.png)
- [docs/develop/img/collision.png](docs/develop/img/collision.png)
- [docs/develop/img/linprob.png](docs/develop/img/linprob.png)
- [docs/develop/index.rst](docs/develop/index.rst)
- [docs/develop/library.rst](docs/develop/library.rst)
- [docs/develop/maps.rst](docs/develop/maps.rst)
- [docs/develop/memorymgt.rst](docs/develop/memorymgt.rst)
- [docs/develop/natmod.rst](docs/develop/natmod.rst)
- [docs/develop/optimizations.rst](docs/develop/optimizations.rst)
- [docs/develop/qstr.rst](docs/develop/qstr.rst)
- [docs/esp8266/tutorial/intro.rst](docs/esp8266/tutorial/intro.rst)
- [docs/library/gc.rst](docs/library/gc.rst)
- [docs/library/micropython.rst](docs/library/micropython.rst)
- [docs/library/neopixel.rst](docs/library/neopixel.rst)
- [docs/library/sys.rst](docs/library/sys.rst)
- [docs/pyboard/tutorial/lcd160cr_skin.rst](docs/pyboard/tutorial/lcd160cr_skin.rst)
- [docs/reference/constrained.rst](docs/reference/constrained.rst)
- [docs/reference/glossary.rst](docs/reference/glossary.rst)
- [docs/reference/mpyfiles.rst](docs/reference/mpyfiles.rst)
- [docs/reference/speed_python.rst](docs/reference/speed_python.rst)
- [examples/hwapi/README.md](examples/hwapi/README.md)
- [examples/natmod/features1/features1.c](examples/natmod/features1/features1.c)
- [examples/natmod/features2/Makefile](examples/natmod/features2/Makefile)
- [examples/natmod/features2/main.c](examples/natmod/features2/main.c)
- [examples/natmod/features2/prod.c](examples/natmod/features2/prod.c)
- [examples/natmod/features2/prod.h](examples/natmod/features2/prod.h)
- [extmod/vfs.c](extmod/vfs.c)
- [extmod/vfs.h](extmod/vfs.h)
- [extmod/vfs_blockdev.c](extmod/vfs_blockdev.c)
- [extmod/vfs_fat_diskio.c](extmod/vfs_fat_diskio.c)
- [mpy-cross/main.c](mpy-cross/main.c)
- [ports/esp8266/README.md](ports/esp8266/README.md)
- [ports/nrf/.gitignore](ports/nrf/.gitignore)
- [py/dynruntime.h](py/dynruntime.h)
- [py/dynruntime.mk](py/dynruntime.mk)
- [py/emitglue.c](py/emitglue.c)
- [py/emitglue.h](py/emitglue.h)
- [py/emitnarm.c](py/emitnarm.c)
- [py/emitnthumb.c](py/emitnthumb.c)
- [py/emitnx64.c](py/emitnx64.c)
- [py/emitnx86.c](py/emitnx86.c)
- [py/emitnxtensa.c](py/emitnxtensa.c)
- [py/emitnxtensawin.c](py/emitnxtensawin.c)
- [py/misc.h](py/misc.h)
- [py/modbuiltins.c](py/modbuiltins.c)
- [py/modmicropython.c](py/modmicropython.c)
- [py/modstring.c](py/modstring.c)
- [py/modsys.c](py/modsys.c)
- [py/mpconfig.h](py/mpconfig.h)
- [py/mphal.h](py/mphal.h)
- [py/mpstate.h](py/mpstate.h)
- [py/nativeglue.c](py/nativeglue.c)
- [py/nativeglue.h](py/nativeglue.h)
- [py/obj.c](py/obj.c)
- [py/obj.h](py/obj.h)
- [py/objexcept.c](py/objexcept.c)
- [py/objnamedtuple.c](py/objnamedtuple.c)
- [py/objstr.c](py/objstr.c)
- [py/objstrunicode.c](py/objstrunicode.c)
- [py/objtemplate.c](py/objtemplate.c)
- [py/objtuple.c](py/objtuple.c)
- [py/objtuple.h](py/objtuple.h)
- [py/objtype.c](py/objtype.c)
- [py/objtype.h](py/objtype.h)
- [py/persistentcode.c](py/persistentcode.c)
- [py/persistentcode.h](py/persistentcode.h)
- [py/qstrdefs.h](py/qstrdefs.h)
- [py/runtime.c](py/runtime.c)
- [py/runtime.h](py/runtime.h)
- [py/runtime0.h](py/runtime0.h)
- [py/scheduler.c](py/scheduler.c)
- [tests/basics/attrtuple2.py](tests/basics/attrtuple2.py)
- [tests/basics/namedtuple1.py](tests/basics/namedtuple1.py)
- [tests/basics/namedtuple_asdict.py](tests/basics/namedtuple_asdict.py)
- [tests/basics/string_tstring_basic.py](tests/basics/string_tstring_basic.py)
- [tests/basics/string_tstring_basic.py.exp](tests/basics/string_tstring_basic.py.exp)
- [tests/basics/sys1.py](tests/basics/sys1.py)
- [tests/basics/sys_exit.py](tests/basics/sys_exit.py)
- [tests/basics/tuple_subclass.py](tests/basics/tuple_subclass.py)
- [tests/cmdline/repl_paste.py](tests/cmdline/repl_paste.py)
- [tests/extmod/vfs_basic.py](tests/extmod/vfs_basic.py)
- [tests/extmod/vfs_basic.py.exp](tests/extmod/vfs_basic.py.exp)
- [tests/extmod/vfs_blockdev_invalid.py](tests/extmod/vfs_blockdev_invalid.py)
- [tests/extmod/vfs_blockdev_invalid.py.exp](tests/extmod/vfs_blockdev_invalid.py.exp)
- [tests/extmod/vfs_blockdev_invalid2.py](tests/extmod/vfs_blockdev_invalid2.py)
- [tests/extmod/vfs_blockdev_invalid2.py.exp](tests/extmod/vfs_blockdev_invalid2.py.exp)
- [tests/micropython/const_alltypes.py](tests/micropython/const_alltypes.py)
- [tests/micropython/const_alltypes.py.exp](tests/micropython/const_alltypes.py.exp)
- [tests/micropython/heapalloc_traceback.py](tests/micropython/heapalloc_traceback.py)
- [tests/micropython/heapalloc_traceback.py.exp](tests/micropython/heapalloc_traceback.py.exp)
- [tests/micropython/heapalloc_traceback.py.native.exp](tests/micropython/heapalloc_traceback.py.native.exp)
- [tests/micropython/import_mpy_native_gc.py](tests/micropython/import_mpy_native_gc.py)
- [tests/micropython/import_mpy_native_gc.py.exp](tests/micropython/import_mpy_native_gc.py.exp)
- [tests/micropython/import_mpy_native_gc_module/Makefile](tests/micropython/import_mpy_native_gc_module/Makefile)
- [tests/micropython/import_mpy_native_gc_module/test.c](tests/micropython/import_mpy_native_gc_module/test.c)
- [tests/micropython/schedule_kbd_intr.py](tests/micropython/schedule_kbd_intr.py)
- [tests/micropython/schedule_kbd_intr.py.exp](tests/micropython/schedule_kbd_intr.py.exp)
- [tests/ports/esp32/check_err_str.py](tests/ports/esp32/check_err_str.py)
- [tests/ports/esp32/check_err_str.py.exp](tests/ports/esp32/check_err_str.py.exp)
- [tests/thread/thread_exc2.py.exp](tests/thread/thread_exc2.py.exp)
- [tests/thread/thread_exc2.py.native.exp](tests/thread/thread_exc2.py.native.exp)
- [tools/ar_util.py](tools/ar_util.py)
- [tools/mpy-tool.py](tools/mpy-tool.py)
- [tools/mpy_ld.py](tools/mpy_ld.py)

</details>



## Purpose and Scope
This page provides a comprehensive reference of MicroPython-specific technical terms, jargon, abbreviations, data structures, and architectural concepts. Each entry includes detailed descriptions of its runtime role, implementation mechanics, and direct code pointers to the MicroPython repository.

---

## 1. QSTR (Quark String / Quick String)
* **Definition**: An interned string system used throughout MicroPython to reduce memory usage and speed up identifier lookups (such as variable names, attribute lookups, and keywords). Strings are mapped to unique integer IDs (of type `qstr`), allowing symbol comparisons to occur via fast integer operations rather than string character matching.
* **Implementation Details**: QSTRs are stored in compressed memory pools (`qstr_pool_t`). Static QSTRs are generated at compile-time by `makeqstrdata.py`, while dynamic QSTRs are added to the pool at runtime via `qstr_from_strn()` [py/persistentcode.h]().
* **Code Pointers**:
  - Definition & pool management: `py/qstr.h`
  - Runtime initialization: `py/runtime.h:102-103`

Sources: `py/qstr.h`, `py/runtime.h`

---

## 2. `mp_obj_t`
* **Definition**: The fundamental, opaque data type representing any MicroPython object instance [py/obj.h:37-46](). 
* **Implementation Details**: Depending on the object representation configuration (`MICROPY_OBJ_REPR` A, B, C, or D), an `mp_obj_t` is either a pointer-sized machine word (where low bits are used for type tagging) or a 64-bit value [py/mpconfig.h:120-144](). Concrete objects have `mp_obj_base_t` as their first member, containing a pointer to an `mp_obj_type_t` [py/obj.h:52-57]().
* **Code Pointers**:
  - Object type definition: `py/obj.h:37-46`
  - Base object layout: `py/obj.h:52-57`
  - Object representation macros: `py/mpconfig.h:120-144`

Sources: `py/obj.h`, `py/mpconfig.h`

---

## 3. Small Int (Small Integer)
* **Definition**: An integer optimization where small integer values are stored directly inside the `mp_obj_t` word rather than allocating a heap object (`mp_obj_int_t`) [py/mpconfig.h:120-144]().
* **Implementation Details**: Small integers are identified via low-bit tagging (e.g., ending with bit `1` in `MICROPY_OBJ_REPR_A`) [py/mpconfig.h:120-144](). The remaining bits hold the signed integer value shifted left, providing 31 bits of integer range on 32-bit platforms [py/obj.h:84-91]().
* **Code Pointers**:
  - Small int predicates and value extraction: `py/obj.h:84-91`
  - Configuration details: `py/mpconfig.h:120-144`

Sources: `py/obj.h`, `py/mpconfig.h`

---

## 4. NLR (Non-Local Return)
* **Definition**: MicroPython’s custom exception handling and stack-unwinding mechanism [py/mpstate.h:34]().
* **Implementation Details**: NLR replaces standard C library `setjmp`/`longjmp` or heavy platform-specific exception handling. An `nlr_buf_t` saves registers, the stack pointer, and the previous NLR buffer pointer. When an exception is raised, MicroPython unwinds the stack to the nearest active `nlr_buf_t` without depending on OS-level exception handling.
* **Code Pointers**:
  - NLR buffer structures: `py/mpstate.h:34`
  - Jump callbacks: `py/runtime.h:33-39`

Sources: `py/mpstate.h`, `py/runtime.h`

---

## 5. MPY File and Persistent Code
* **Definition**: A compiled binary file format (`.mpy`) containing precompiled MicroPython bytecode, native code, or Viper blocks, along with associated constant tables and QSTR maps [tools/mpy-tool.py:81-85]().
* **Implementation Details**: `.mpy` files allow source files to be cross-compiled offline using `mpy-cross` and loaded directly onto constrained microcontrollers. The loader parses the file header, resolves static QSTRs, and allocates executable memory or internal structures [py/persistentcode.c:102-155]().
* **Code Pointers**:
  - MPY tool definitions: `tools/mpy-tool.py:81-85`
  - Native relocation logic: `py/persistentcode.c:102-155`
  - Compilation execution: `mpy-cross/main.c:108-112`

Sources: `tools/mpy-tool.py`, `py/persistentcode.c`, `mpy-cross/main.c`

---

## 6. VFS (Virtual File System)
* **Definition**: An abstraction layer that permits MicroPython to mount and interact with multiple underlying filesystem backends (such as `littlefs`, `FAT`, or `ROMFS`) using a unified standard interface [extmod/vfs.h]().
* **Implementation Details**: The VFS subsystem hooks into Python's built-in `open`, `os`, and import machinery, routing file operations to the currently active filesystem or mount table entry [py/runtime.c:139-143]().
* **Code Pointers**:
  - VFS interface declarations: `extmod/vfs.h`
  - VFS subsystem initialization: `py/runtime.c:139-143`

Sources: `extmod/vfs.h`, `py/runtime.c`

---

## 7. Viper and Native Emitters
* **Definition**: High-performance execution modes that compile Python functions into CPU-specific native machine code instead of standard bytecode [mpy-cross/main.c:159-163]().
* **Implementation Details**: 
  - **Native Emitter**: Compiles standard Python syntax into native machine instructions, leveraging boxed MicroPython objects.
  - **Viper Emitter**: A restricted subset of Python with explicit C-like type annotations (`int`, `uint`, `ptr`), bypassing object boxing to achieve near-C execution speeds.
* **Code Pointers**:
  - Emitter definitions and options: `tools/mpy-tool.py:81-85`
  - Compiler command-line setup: `mpy-cross/main.c:159-163`

Sources: `tools/mpy-tool.py`, `mpy-cross/main.c`

---

## 8. ROM Feature Levels
* **Definition**: Predefined feature sets used at compile-time to scale MicroPython's footprint depending on target microcontroller flash size (`MICROPY_CONFIG_ROM_LEVEL_*`) [py/mpconfig.h:85-95]().
* **Implementation Details**: Levels range from `MICROPY_CONFIG_ROM_LEVEL_MINIMUM` (0) up to `MICROPY_CONFIG_ROM_LEVEL_EVERYTHING` (50). Each level automatically enables or disables standard libraries and built-in features [py/mpconfig.h:85-95]().
* **Code Pointers**:
  - ROM level definitions: `py/mpconfig.h:85-95`
  - Level checking macros: `py/mpconfig.h:108-113`

Sources: `py/mpconfig.h`

---

## 9. Root Pointer
* **Definition**: A pointer referenced in global state, thread state, or VM state that must be scanned during garbage collection to prevent active objects from being reclaimed [py/mpstate.h:170-176]().
* **Implementation Details**: Because MicroPython uses a conservative/precise garbage collector over designated heap pools, any object references held outside the heap (in VM registers, global dicts, or thread contexts) must be explicitly registered as root pointers [py/mpstate.h:170-176]().
* **Code Pointers**:
  - VM state and root pointer section: `py/mpstate.h:170-176`
  - Persistent code root tracking: `py/persistentcode.c:84-91`

Sources: `py/mpstate.h`, `py/persistentcode.c`

---

## Architectural Mapping Diagrams

### Object Tagging and Representation Architecture
The following diagram maps natural language concepts of MicroPython's object tagging model to the corresponding C structures and evaluation functions defined in `py/obj.h` and `py/mpconfig.h`.

```mermaid
graph TD
    NL_Obj[""MicroPython_Object_Word""] --> C_Obj[""mp_obj_t (py/obj.h)""]
    
    C_Obj --> Tag_SmallInt[""Small_Integer (Bit 0 = 1)""]
    C_Obj --> Tag_Qstr[""QSTR_ID (Bits 0-2 = 010)""]
    C_Obj --> Tag_Imm[""Immediate_Object (Bits 0-2 = 110)""]
    C_Obj --> Tag_Ptr[""Heap_Pointer (Bits 0-1 = 00)""]

    Tag_SmallInt --> Fn_SI[""mp_obj_is_small_int / MP_OBJ_SMALL_INT_VALUE (py/obj.h)""]
    Tag_Qstr --> Fn_QS[""mp_obj_is_qstr / MP_OBJ_QSTR_VALUE (py/obj.h)""]
    Tag_Ptr --> Struct_Base[""mp_obj_base_t type pointer (py/obj.h)""]

    style NL_Obj fill:#fff,stroke:#333,stroke-width:2px
    style C_Obj fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `py/obj.h`, `py/mpconfig.h`

---

### Compilation and Persistent Code Pipeline Architecture
The following diagram connects the natural language workflow of cross-compiling Python source files into `.mpy` persistent modules to the code entities responsible for compilation and loading.

```mermaid
graph TD
    NL_Source[""Python_Source_Code""] --> Lexer[""mp_lexer_t (mpy-cross/main.c)""]
    Lexer --> Parser[""mp_parse_tree_t (mpy-cross/main.c)""]
    Parser --> Compiler[""mp_compile_to_raw_code (mpy-cross/main.c)""]
    
    Compiler --> RawCode[""mp_compiled_module_t (py/persistentcode.c)""]
    RawCode --> Saver[""mp_raw_code_save_file (mpy-cross/main.c)""]
    Saver --> MPYFile[""Binary_MPY_File""]

    MPYFile --> Loader[""mp_native_relocate (py/persistentcode.c)""]
    Loader --> VM[""Virtual_Machine_Execution""]

    style NL_Source fill:#fff,stroke:#333,stroke-width:2px
    style MPYFile fill:#fff,stroke:#333,stroke-width:2px
```
Sources: `mpy-cross/main.c`, `py/persistentcode.c`