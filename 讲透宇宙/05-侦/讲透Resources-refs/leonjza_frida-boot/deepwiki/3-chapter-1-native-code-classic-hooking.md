<!-- source: DeepWiki mcp.deepwiki.com · repo leonjza/frida-boot · page 3 Chapter 1 — Native Code & Classic Hooking · fetched 2026-11-16 -->

# Chapter 1 — Native Code & Classic Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [course/0-getting-started/code.md](course/0-getting-started/code.md)
- [course/1-chapter-1/compiling.md](course/1-chapter-1/compiling.md)
- [course/1-chapter-1/hooking.md](course/1-chapter-1/hooking.md)
- [course/1-chapter-1/sample-app.md](course/1-chapter-1/sample-app.md)
- [course/credits.md](course/credits.md)

</details>



## Purpose & Scope

Before diving into dynamic instrumentation with Frida, it is essential to understand the underlying mechanics of native binaries, function calls, and classic interception techniques on Unix-like operating systems. This chapter covers the pre-Frida foundations: compiling C target applications with various compiler hardening flags, understanding classic hooking theory using `LD_PRELOAD`, and exploring the low-level ELF dynamic linking mechanisms (PLT and GOT) that make runtime symbol redirection possible [course/1-chapter-1/sample-app.md:1-6, course/1-chapter-1/hooking.md:1-20]().

---

## 3.1. Sample Applications & Compiling

To practice binary instrumentation and hooking, the workshop utilizes custom C sample applications located in the `software/` directory. The primary targets include `pew.c`, which demonstrates continuous execution and library calls like `sleep()`, and `crypt.c`, which implements pin-checking and cryptographic routines [course/1-chapter-1/sample-app.md:1-31](). 

These programs are built using a `Makefile` containing targets for compilation, hardening configurations (`all`, `secure`, `objects`, `fakesleep`, `crypt`, `clean`), and shared library generation. Understanding compiler flags—such as Position Independent Execution (PIE), Read-Only Relocation (RELRO), and stack canaries—is vital because they directly impact how binaries load into memory and how instrumentation tools interact with function prologues.

For details, see [Sample Applications & Compiling](#3.1).

```mermaid
graph TD
    sub5["software/Makefile"] -->|compiles| bin1["pew.c"]
    sub5 -->|compiles| bin2["crypt.c"]
    bin1 -->|calls| fn1["sleep"]
    bin2 -->|implements| fn2["encrypt"]
    bin2 -->|implements| fn3["getKey"]
```

Sources: [course/1-chapter-1/sample-app.md:1-31](), [course/1-chapter-1/compiling.md:1-25]()

---

## 3.2. Hooking 101 and LD_PRELOAD

Hooking function calls allows developers and security analysts to observe or alter program behavior at runtime without modifying the original binary on disk. By intercepting calls—such as redirecting `encrypt()` or inspecting arguments passed to sensitive routines—analysts gain deep visibility into internal program logic [course/1-chapter-1/hooking.md:1-22]().

Classic Linux hooking relies on the dynamic linker's `LD_PRELOAD` environment variable. By writing a custom shared library (such as `fake_sleep.c`) that overrides standard library symbols, and utilizing `dlsym()` combined with `RTLD_NEXT` to invoke the original implementation, developers can intercept calls transparently [course/credits.md:7](). These libraries must be compiled with specific flags like `-fPIC`, `-shared`, and linked against `-ldl`.

For details, see [Hooking 101 and LD_PRELOAD](#3.2).

```mermaid
graph TD
    app["pew"] -->|calls| hook["fake_sleep.c"]
    hook -->|dlsym_RTLD_NEXT| libc["libc.so"]
    libc -->|original_call| target["sleep"]
```

Sources: [course/1-chapter-1/hooking.md:1-35](), [course/credits.md:5-14]()

---

## 3.3. Dynamic Linking Internals (PLT/GOT)

The mechanics of `LD_PRELOAD` and runtime function redirection are governed by ELF (Executable and Linkable Format) dynamic linking internals. When a binary calls an external function, it does not jump directly to the target address in memory; instead, it resolves symbols lazily or eagerly via the Procedure Linkage Table (PLT) and the Global Offset Table (GOT).

By understanding how the dynamic linker populates the GOT and how `LD_PRELOAD` takes precedence during symbol lookup, analysts can visualize how function calls are hijacked. Debugging utilities like `gdb` are instrumental in inspecting these table entries, tracing jump slots, and observing memory modifications in real time.

For details, see [Dynamic Linking Internals (PLT/GOT)](#3.3).

```mermaid
graph TD
    main["main"] -->|calls| plt["ProcedureLinkageTable_plt"]
    plt -->|dereferences| got["GlobalOffsetTable_got"]
    got -->|resolved_to| symbol["DynamicLinker"]
    symbol -->|overridden_by| preload["LD_PRELOAD"]
```

Sources: [course/credits.md:5-14]()

---

