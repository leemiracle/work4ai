<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · page 6 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [config.mk](config.mk)
- [icebox/Makefile](icebox/Makefile)
- [icebram/Makefile](icebram/Makefile)
- [icemulti/Makefile](icemulti/Makefile)
- [icemulti/icemulti.cc](icemulti/icemulti.cc)
- [icepack/Makefile](icepack/Makefile)
- [icepll/Makefile](icepll/Makefile)
- [iceprog/Makefile](iceprog/Makefile)
- [iceprog/iceprog.c](iceprog/iceprog.c)
- [iceprog/mpsse.c](iceprog/mpsse.c)
- [iceprog/mpsse.h](iceprog/mpsse.h)

</details>



This page documents how the IceStorm repository is compiled and installed: the shared `config.mk` configuration file, the top-level `Makefile` delegation model, per-tool Makefiles, the chipdb generation targets, the `icebox` install target's Python import rewriting, and the `libftdi` dependency detection in `iceprog`. For information about what the individual tools do at runtime, see the tool-specific pages (e.g., [icepack and iceunpack](#2.1), [iceprog](#2.4), [icebox Python Library](#2.2)).

---

## Configuration Variables (`config.mk`)

All build configuration is centralized in [config.mk:1-44](). Every per-tool Makefile begins with `include ../config.mk`.

| Variable | Default | Purpose |
|---|---|---|
| `PREFIX` | `/usr/local` | Installation root; binaries go to `$(PREFIX)/bin`, data to `$(PREFIX)/share/...` |
| `DESTDIR` | _(empty)_ | Staging directory prefix, prepended to all install paths |
| `PROGRAM_PREFIX` | _(empty)_ | String prepended to all installed binary and data names |
| `CXX` | `clang++` | C++ compiler used for all C++ tools |
| `CC` | `clang` | C compiler used for `iceprog` |
| `PKG_CONFIG` | `pkg-config` | Used by `iceprog` to locate `libftdi` |
| `PYTHON3` | `python3` | Python interpreter for `icebox` scripts and chipdb generation |
| `DEBUG` | `0` | Set to `1` to build with `-ggdb` and `-O0` instead of `-O2` |
| `ICEPROG` | `1` | Set to `0` to exclude `iceprog` from the build (useful when `libftdi` is unavailable) |
| `C_STD` | `c99` | C language standard passed to `$(CC)` |
| `CXX_STD` | `c++11` | C++ language standard passed to `$(CXX)` |
| `CHIPDB_SUBDIR` | `$(PROGRAM_PREFIX)icebox` | Subdirectory under `$(PREFIX)/share/` where chipdb files are installed |
| `STATIC` | _(unset)_ | Set to `1` to add `-static` to `LDFLAGS` |
| `MXE` | _(unset)_ | Set to `1` to cross-compile for Windows using the MXE toolchain |
| `EMCC` | _(unset)_ | Set to `1` to build WebAssembly output via Emscripten (`emcc`) |

The `DEBUG` flag controls compiler flags:

- `DEBUG=0` (default): `OPT_LEVEL=2`, no debug symbols
- `DEBUG=1`: `OPT_LEVEL=0`, `DBG_LEVEL=-ggdb`

These feed into `CFLAGS` and `CXXFLAGS` via [config.mk:22-23]():

```
CFLAGS  += -MD -MP -O$(OPT_LEVEL) $(DBG_LEVEL) -Wall -std=$(C_STD) -I$(PREFIX)/include
CXXFLAGS += -MD -MP -O$(OPT_LEVEL) $(DBG_LEVEL) -Wall -std=$(CXX_STD) -I$(PREFIX)/include
```

The `-MD -MP` flags generate `.d` dependency files, which each per-tool Makefile includes with `-include *.d`.

Sources: [config.mk:1-44]()

---

## Top-Level Makefile Structure

[Makefile:1-25]() defines the set of subdirectories to build and delegates all targets to them.

**Subdirectory list:**

```
SUBDIRS := icebox icepack icemulti icepll icebram icetime
```

`iceprog` is conditionally appended [Makefile:4-6]():

```make
ifeq ($(ICEPROG),1)
SUBDIRS += iceprog
endif
```

**Target delegation:**

The `all`, `clean`, `install`, and `uninstall` targets each loop over `$(SUBDIRS)` and invoke `$(MAKE) -C <dir> <target>`. The `all` target uses pattern rules with the `.all` suffix for parallel make compatibility.

```mermaid
graph TD
    TL["Makefile (top-level)"]
    TL -->|"make -C icebox"| MB["icebox/Makefile"]
    TL -->|"make -C icepack"| MC["icepack/Makefile"]
    TL -->|"make -C icemulti"| MD["icemulti/Makefile"]
    TL -->|"make -C icepll"| ME["icepll/Makefile"]
    TL -->|"make -C icebram"| MF["icebram/Makefile"]
    TL -->|"make -C icetime"| MG["icetime/Makefile"]
    TL -->|"make -C iceprog\n(if ICEPROG=1)"| MH["iceprog/Makefile"]
    CM["config.mk"] -->|"include ../config.mk"| MB
    CM -->|"include ../config.mk"| MC
    CM -->|"include ../config.mk"| MD
    CM -->|"include ../config.mk"| ME
    CM -->|"include ../config.mk"| MF
    CM -->|"include ../config.mk"| MG
    CM -->|"include ../config.mk"| MH
```

Sources: [Makefile:1-25](), [config.mk:1-44]()

**Windows binary distribution target:**

`make mxebin` [Makefile:17-22]() performs a clean MXE cross-compile (`MXE=1`) and then collects all `.exe` files plus the icebox chipdb `.txt` files into an `icestorm-win32/` directory, zipped as `icestorm-win32.zip`.

---

## Per-Tool Makefiles

All C/C++ tool Makefiles follow the same pattern. The table below summarizes the key aspects of each.

| Tool | Makefile | Source(s) | Output binary |
|---|---|---|---|
| `icepack`/`iceunpack` | [icepack/Makefile]() | `icepack.o` | `$(PROGRAM_PREFIX)icepack$(EXE)`; `iceunpack` is a symlink |
| `icemulti` | [icemulti/Makefile]() | `icemulti.o` | `$(PROGRAM_PREFIX)icemulti$(EXE)` |
| `icepll` | [icepll/Makefile]() | `icepll.o` | `$(PROGRAM_PREFIX)icepll$(EXE)` |
| `icebram` | [icebram/Makefile]() | `icebram.o` | `$(PROGRAM_PREFIX)icebram$(EXE)` |
| `iceprog` | [iceprog/Makefile]() | `iceprog.o mpsse.o` | `$(PROGRAM_PREFIX)iceprog$(EXE)` |

Each tool's Makefile:
1. Includes `../config.mk`.
2. Defines an `all` target that compiles and links.
3. Defines `install` (copies binary to `$(DESTDIR)$(PREFIX)/bin/`), `uninstall`, and `clean`.
4. Includes generated `.d` dependency files via `-include *.d`.

### `icepack` / `iceunpack`

`iceunpack` is not a separate binary. On non-Windows platforms, it is a symlink to `icepack` [icepack/Makefile:13-14]():

```make
$(PROGRAM_PREFIX)iceunpack$(EXE): $(PROGRAM_PREFIX)icepack$(EXE)
    ln -sf $(PROGRAM_PREFIX)icepack$(EXE) $(PROGRAM_PREFIX)iceunpack$(EXE)
```

On Windows (`$(EXE) = .exe`), the `$(PROGRAM_PREFIX)iceunpack.exe` target is a no-op [icepack/Makefile:16-17]() — `icepack -u` is used instead.

The `install` target likewise creates the symlink in the destination bin directory [icepack/Makefile:19-22]().

Sources: [icepack/Makefile:1-37]()

---

## `iceprog` and `libftdi` Detection

`iceprog` requires the `libftdi` library (either `libftdi1` or the older `libftdi`). The Makefile detects the available version using `pkg-config` at build time rather than at configure time [iceprog/Makefile:3-10]():

```make
LDLIBS += $(shell for pkg in libftdi1 libftdi; do \
    $(PKG_CONFIG) --silence-errors --libs $$pkg && exit; \
done; echo -lftdi; )
CFLAGS += $(shell for pkg in libftdi1 libftdi; do \
    $(PKG_CONFIG) --silence-errors --cflags $$pkg && exit; \
done; )
```

The loop tries `libftdi1` first (the newer C library), then `libftdi`, and falls back to `-lftdi` if neither is found via `pkg-config`. The same probing logic is applied to both `LDLIBS` and `CFLAGS`, and is repeated for static builds with `--static`.

To skip building `iceprog` entirely (e.g., on systems without any `libftdi` variant), pass `ICEPROG=0` to the top-level make invocation.

```mermaid
flowchart TD
    A["make (top-level)"]
    B{"ICEPROG=1?"}
    A --> B
    B -- "yes (default)" --> C["iceprog/Makefile"]
    B -- "no" --> D["iceprog skipped"]
    C --> E["pkg-config probe loop"]
    E --> F{"libftdi1 found?"}
    F -- "yes" --> G["Use libftdi1 flags"]
    F -- "no" --> H{"libftdi found?"}
    H -- "yes" --> I["Use libftdi flags"]
    H -- "no" --> J["Fallback: -lftdi"]
    G --> K["Link iceprog.o + mpsse.o"]
    I --> K
    J --> K
```

Sources: [iceprog/Makefile:1-32](), [Makefile:3-6]()

---

## `icebox` Makefile: chipdb Generation and Install

The `icebox/Makefile` [icebox/Makefile:1-108]() is more complex than the C/C++ tool Makefiles. It has two distinct responsibilities: generating the chipdb files and installing all Python scripts with rewritten imports.

### chipdb Generation

The `all` target generates six chipdb files by invoking `icebox_chipdb.py` with a device flag [icebox/Makefile:9-34]():

| Target file | Command flag | Device |
|---|---|---|
| `chipdb-384.txt` | `-3` | iCE40 LP/HX 384 |
| `chipdb-1k.txt` | _(none)_ | iCE40 LP/HX 1K |
| `chipdb-8k.txt` | `-8` | iCE40 LP/HX 8K |
| `chipdb-5k.txt` | `-5` | iCE40 UP 5K |
| `chipdb-u4k.txt` | `-u` | iCE40 UltraLite 4K |
| `chipdb-lm4k.txt` | `-4` | iCE40 LM 4K |

Each rule follows the same pattern — generate to a `.new` staging file, then atomically rename [icebox/Makefile:11-13]():

```make
chipdb-1k.txt: icebox.py iceboxdb.py icebox_chipdb.py
    $(PYTHON3) icebox_chipdb.py > chipdb-1k.new
    mv chipdb-1k.new chipdb-1k.txt
```

The chipdb files are listed as prerequisites for `install`, so they are built first if missing.

Sources: [icebox/Makefile:9-41]()

### Install Target and Python Import Rewriting

Because `icebox.py` and `iceboxdb.py` are Python library files that may be installed with a custom `PROGRAM_PREFIX`, their `import` statements must be rewritten at install time to use the prefixed module names. This is done with `sed` immediately after copying [icebox/Makefile:44-86]().

**macOS compatibility:** `sed -i` requires an explicit backup suffix on macOS. The Makefile detects the OS and sets `SED_I` accordingly [icebox/Makefile:3-7]():

```make
ifneq ($(shell uname -s),Darwin)
  SED_I = sed -i
else
  SED_I = sed -i ''
endif
```

**Naming rules for installed scripts:**

The library modules use `$(subst -,_,$(PROGRAM_PREFIX))` (hyphens replaced by underscores, since Python identifiers cannot contain hyphens). The executable scripts use the raw `$(PROGRAM_PREFIX)`.

| Source file | Installed as |
|---|---|
| `icebox.py` | `$(subst -,_,$(PROGRAM_PREFIX))icebox.py` |
| `iceboxdb.py` | `$(subst -,_,$(PROGRAM_PREFIX))iceboxdb.py` |
| `icebox_chipdb.py` | `$(PROGRAM_PREFIX)icebox_chipdb$(PY_EXE)` |
| `icebox_diff.py` | `$(PROGRAM_PREFIX)icebox_diff$(PY_EXE)` |
| `icebox_explain.py` | `$(PROGRAM_PREFIX)icebox_explain$(PY_EXE)` |
| `icebox_asc2hlc.py` | `$(PROGRAM_PREFIX)icebox_asc2hlc$(PY_EXE)` |
| `icebox_hlc2asc.py` | `$(PROGRAM_PREFIX)icebox_hlc2asc$(PY_EXE)` |
| `icebox_colbuf.py` | `$(PROGRAM_PREFIX)icebox_colbuf$(PY_EXE)` |
| `icebox_html.py` | `$(PROGRAM_PREFIX)icebox_html$(PY_EXE)` |
| `icebox_maps.py` | `$(PROGRAM_PREFIX)icebox_maps$(PY_EXE)` |
| `icebox_vlog.py` | `$(PROGRAM_PREFIX)icebox_vlog$(PY_EXE)` |
| `icebox_stat.py` | `$(PROGRAM_PREFIX)icebox_stat$(PY_EXE)` |

**Sed rewrites applied per script:**

The following diagram maps each installed file to the `sed` substitutions applied to it:

```mermaid
graph LR
    subgraph "icebox.py (installed as PREFIX_icebox.py)"
        A1["import iceboxdb\n→ import PREFIX_iceboxdb as iceboxdb"]
    end
    subgraph "icebox_chipdb.py / icebox_diff.py / etc."
        B1["import icebox\n→ import PREFIX_icebox as icebox"]
        B2["from icebox ...\n→ from PREFIX_icebox ..."]
    end
    subgraph "icebox_vlog.py (additional rewrite)"
        C1["import icebox → PREFIX_icebox"]
        C2["from icebox → from PREFIX_icebox"]
        C3["/usr/local/share/icebox\n→ PREFIX/share/PROGRAM_PREFIX_icebox"]
    end
```

The chipdb path rewrite in `icebox_vlog.py` [icebox/Makefile:83]() is critical: the script has a hardcoded fallback path `/usr/local/share/icebox` for locating chipdb files, which is replaced at install time with the actual `$(PREFIX)/share/$(PROGRAM_PREFIX)icebox` path.

**chipdb install path:**

All six chipdb `.txt` files are installed to `$(DESTDIR)$(PREFIX)/share/$(PROGRAM_PREFIX)icebox/` [icebox/Makefile:45-52]().

Sources: [icebox/Makefile:1-108]()

---

## Special Build Modes

### MXE Cross-Compilation (`MXE=1`)

[config.mk:28-33]() activates Windows cross-compilation:

- `EXE = .exe`
- `CXX` and `CC` are set to the MXE MinGW GCC wrapper
- `PKG_CONFIG` is set to the MXE pkg-config

`make mxebin` at the top level runs this mode and packages the output [Makefile:17-22]().

### Emscripten / WebAssembly (`EMCC=1`)

[config.mk:35-42]() activates WebAssembly output:

- `EXE = .js`
- `CC = emcc`, `CXX = emcc`
- `PREFIX = /`
- `LDFLAGS` includes memory and optimization flags
- `SUBDIRS` is overridden to exclude `iceprog` and `icetime` (hardware-dependent or timing-sensitive tools)

### Static Linking (`STATIC=1`)

Supported by `icepack`, `icemulti`, `icepll`, `icebram`, and `iceprog` Makefiles. Sets `-static` in `LDFLAGS`. For `iceprog`, also passes `--static` to `pkg-config` when querying `libftdi` flags [iceprog/Makefile:3-6]().

Sources: [config.mk:28-44](), [iceprog/Makefile:3-10]()

---

## Build and Install Flow Summary

```mermaid
flowchart TD
    CM["config.mk"]
    CM --> TL["Makefile"]

    TL -->|"all"| IB["icebox/Makefile\nall: chipdb-*.txt"]
    TL -->|"all"| IP["icepack/Makefile\nall: icepack + iceunpack symlink"]
    TL -->|"all"| IM["icemulti/Makefile\nall: icemulti"]
    TL -->|"all"| IL["icepll/Makefile\nall: icepll"]
    TL -->|"all"| IG["icebram/Makefile\nall: icebram"]
    TL -->|"all"| IT["icetime/Makefile\nall: icetime"]
    TL -->|"all (ICEPROG=1)"| IPR["iceprog/Makefile\nall: iceprog (needs libftdi)"]

    IB -->|"install"| SI1["PREFIX/share/PROGRAM_PREFIX_icebox/\nchipdb-*.txt"]
    IB -->|"install + sed rewrite"| SI2["PREFIX/bin/\nPREFIX_icebox.py\nPREFIX_iceboxdb.py\nPREFIX_icebox_*.py"]
    IP -->|"install"| SI3["PREFIX/bin/\nicepack + iceunpack symlink"]
    IM -->|"install"| SI4["PREFIX/bin/icemulti"]
    IL -->|"install"| SI5["PREFIX/bin/icepll"]
    IG -->|"install"| SI6["PREFIX/bin/icebram"]
    IT -->|"install"| SI7["PREFIX/bin/icetime"]
    IPR -->|"install"| SI8["PREFIX/bin/iceprog"]
```

Sources: [Makefile:1-25](), [icebox/Makefile:44-86](), [icepack/Makefile:19-22](), [icemulti/Makefile:13-14](), [icepll/Makefile:13-14](), [icebram/Makefile:15-17](), [iceprog/Makefile:17-19]()