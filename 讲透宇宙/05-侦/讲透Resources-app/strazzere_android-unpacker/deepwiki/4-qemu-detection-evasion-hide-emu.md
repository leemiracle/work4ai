<!-- source: DeepWiki mcp.deepwiki.com · repo strazzere/android-unpacker · page 4 QEMU Detection Evasion (hide-emu) · fetched 2026-11-16 -->

# QEMU Detection Evasion (hide-emu)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hide-emu/Android.mk](hide-emu/Android.mk)
- [hide-emu/Makefile](hide-emu/Makefile)
- [hide-emu/README.md](hide-emu/README.md)
- [hide-emu/hide.c](hide-emu/hide.c)

</details>



This page documents the `hide-emu` module: an `LD_PRELOAD` shared library (`libhide.so`) that bypasses APKProtect's QEMU detection by intercepting the `strlen` function. The scope is limited to this evasion technique. For unpacking APKProtect-protected apps after bypassing QEMU detection, see the Native Unpacker (kisskiss) documentation at [#2]().

---

## Purpose

APKProtect checks whether it is running inside a QEMU emulator by testing for the presence of `/system/bin/qemud`. The `hide-emu` module intercepts the `strlen` call used during that check and returns a fake result, causing APKProtect to believe it is running on real hardware.

---

## How APKProtect Detects QEMU

APKProtect's anti-emulation routine calls `strlen` on the string `/system/bin/qemud`. A non-zero return value from `strlen` would indicate that the string is non-empty, and the packer uses this as a signal that it is running inside QEMU. By intercepting this specific call, the library can suppress the detection entirely.

---

## The `strlen` Hook

**Diagram: strlen Hook Execution Flow**

```mermaid
flowchart TD
    A["APKProtect calls strlen(s)"]
    B["libhide.so strlen interceptor\n[hide-emu/hide.c:23-37]"]
    C{"s == \"/system/bin/qemud\"?"}
    D["Return 1\n(fake: non-empty, but\ndetection logic defeated)"]
    E["dlsym(RTLD_NEXT, \"strlen\")\nresolve real strlen"]
    F["Call real strlen(s)\nand return result"]

    A --> B
    B --> C
    C -- "yes" --> D
    C -- "no" --> E
    E --> F
```

Sources: [hide-emu/hide.c:23-37]()

The hook is implemented by defining a replacement `strlen` function in [hide-emu/hide.c:23-37](). Because the library is loaded via `LD_PRELOAD`, the dynamic linker resolves `strlen` to this replacement before reaching libc.

Key implementation details:

| Aspect | Detail |
|---|---|
| Intercepted function | `strlen` |
| Trigger condition | Input string equals `"/system/bin/qemud"` |
| Return value when triggered | `1` (non-zero, non-null length) |
| Fallback | Calls real `strlen` via `dlsym(RTLD_NEXT, "strlen")` |
| Real `strlen` resolution | Lazy — resolved once on first call [hide-emu/hide.c:25-29]() |
| Log tag | `StupidHideQemu` |

The static `func_strlen` pointer in [hide-emu/hide.c:25]() is populated via `dlsym(RTLD_NEXT, "strlen")` on the first non-matching call. `RTLD_NEXT` ensures the lookup skips the current library and finds the libc implementation.

The constructor `_libhook_init` [hide-emu/hide.c:18-21]() runs at library load time and emits a logcat message to confirm the hook is active.

---

## Code Structure

**Diagram: Module Components and Code Entities**

```mermaid
graph TD
    Makefile["Makefile\n[hide-emu/Makefile:1-11]"]
    AndroidMk["Android.mk\n[hide-emu/Android.mk:1-16]"]
    hideC["hide.c\n[hide-emu/hide.c:1-37]"]

    libhide["libhide.so\nOUTPUT: libs/armeabi/libhide.so"]

    _libhook_init["_libhook_init()\nconstructor attribute\n[hide-emu/hide.c:18-21]"]
    strlen_hook["strlen(const char* s)\nhook function\n[hide-emu/hide.c:23-37]"]
    func_strlen["func_strlen\nstatic pointer to real strlen\n[hide-emu/hide.c:25]"]
    dlsym_call["dlsym(RTLD_NEXT, \"strlen\")\n[hide-emu/hide.c:29]"]

    Makefile -->|"invokes ndk-build"| AndroidMk
    AndroidMk -->|"compiles"| hideC
    hideC -->|"produces"| libhide
    hideC --> _libhook_init
    hideC --> strlen_hook
    strlen_hook --> func_strlen
    func_strlen --> dlsym_call
```

Sources: [hide-emu/hide.c:1-37](), [hide-emu/Android.mk:1-16](), [hide-emu/Makefile:1-11]()

---

## Build and Installation

### Prerequisites

- Android NDK with `ndk-build` in `PATH`
- `$SYSROOT` environment variable set to the NDK sysroot
- `adb` available for device communication

### Build Targets

The `Makefile` [hide-emu/Makefile:1-11]() exposes three targets:

| Target | Command | Effect |
|---|---|---|
| `all` (default) | `make` | Invokes `ndk-build` to produce `libs/armeabi/libhide.so` |
| `install` | `make install` | `adb push libs/armeabi/libhide.so /data/local/tmp/libhide.so` |
| `clean` | `make clean` | Removes `libs/`, `obj/`, and editor temp files |

The NDK build is configured in [hide-emu/Android.mk:1-16](). The module:

- Sets `LOCAL_MODULE` to `hide`, producing `libhide.so`
- Links against `-llog` for `__android_log_print` support
- Builds as a shared library via `BUILD_SHARED_LIBRARY`
- Compiles in `arm` mode (`LOCAL_ARM_MODE := arm`) [hide-emu/Makefile:1]()

---

## Activation via `setprop`

After pushing the library, it is activated per-package using Android's `wrap.*` system property mechanism:

```
adb shell
setprop wrap.<PACKAGE_NAME> LD_PRELOAD=/data/local/tmp/libhide.so
```

`<PACKAGE_NAME>` is the fully qualified package name of the APKProtect-protected app (e.g., `com.example.protected`).

When the app is launched, the Android runtime reads the `wrap.<PACKAGE_NAME>` property and prepends `LD_PRELOAD=/data/local/tmp/libhide.so` to the process environment. The dynamic linker then loads `libhide.so` before libc, causing all `strlen` calls from the app and its dependencies to route through the hook first.

> **Note:** As stated in [hide-emu/README.md:24](), this technique significantly slows execution because every `strlen` call in the process incurs the extra string comparison overhead.

---

## Interaction with Other Modules

This library is a prerequisite step for unpacking APKProtect-protected apps in an emulator environment. Once QEMU detection is bypassed and the app unpacks itself in memory, the actual DEX extraction is performed by the native unpacker (`kisskiss`) or the GDB scripts. See [#2]() for the native unpacker and [#3]() for the GDB-based approach.

---

