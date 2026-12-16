<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [res/ProbeDroidOverview.png](res/ProbeDroidOverview.png)

</details>



ProbeDroid is a dynamic Java code instrumentation kit designed for Android 5.0 applications targeting `Intel x86` and `ARM eabi v7a` architectures [README.md:1-23](). It provides a programmable environment where analysts can trace, profile, or modify the runtime behavior of applications by writing custom instrumentation tools using standard Java practices [README.md:3-7](). The fundamental unit of instrumentation in ProbeDroid is the individual Java method, allowing users to hook runtime execution flows, intercept method entry and exit points, and manipulate boxed input arguments and return values without requiring custom Android framework builds [README.md:3-15]().

Sources: `README.md:1-23`

---

## High-Level Architecture

The ProbeDroid architecture is split across three main tiers: a process launcher injector (`launcher/`), a native instrumentation core (`engine/`), and a Java analysis module (`app/` or `tools/`). The launcher locates the `zygote` process, captures target application forks, and injects the native core library (`libProbeDroid.so`). Once injected, the native bootstrap sequence parses process maps, configures runtime hooks, loads the user analysis APK via `DexClassLoader`, and patches Android Runtime (`ART`) method entrypoints to divert execution to custom instrumentation gadgets.

```mermaid
graph TD
    subgraph LauncherTier ["Launcher Tier"]
        Launcher["launcher.cc"] -->|"EggHunter & Ptrace"| Zygote["Zygote Process"]
    end
    subgraph NativeTier ["Native Engine Tier"]
        Zygote -->|"Injects libProbeDroid.so"| Boot["engine/jni/boot.cc"]
        Boot -->|"Resolves Symbols"| ART["android/art/runtime/ArtMethod"]
        Boot -->|"Loads Module"| AnalysisAPK["DexClassLoader / DexFile"]
    end
    subgraph AnalysisTier ["Java Analysis Tier"]
        AnalysisAPK -->|"Executes Gadgets"| MethodBundle["org.probedroid.support.MethodBundle"]
    end
```
*Figure 1: High-level ProbeDroid architecture mapping launcher injection, native engine bootstrapping, and Java analysis components.*

Sources: `README.md:1-15`, `res/ProbeDroidOverview.png:1-3`

---

## Supported Platforms and Limitations

ProbeDroid targets a specific subset of Android environments and exhibits certain operational constraints:
* **Supported Platforms:** Android 5.0 (API level 21) on `Intel x86` and `ARM eabi v7a` architectures [README.md:22]().
* **Current Limitations:** Instrumentation is strictly limited to Java methods; native method hooking is currently under development [README.md:20-21](). Building ProbeDroid does not require a full Android source tree checkout [README.md:3]().

Sources: `README.md:20-23`

---

## Licensing of Vendored Subtrees

ProbeDroid code is primarily licensed under the MIT license, with specific subtrees retaining their original upstream licenses:
* **AOSP Subtrees:** `android/art/runtime/`, `common/log.*`, `common/stringprintf.*`, `common/utf.*`, and `common/macros.h` belong to the Android Open Source Project (AOSP) and are licensed under Apache v2.0 [README.md:53-54]().
* **libffi Subtree:** `common/libffi/` belongs to the `libffi` project and is licensed under the MIT license [README.md:55]().

Sources: `README.md:52-58`

---

## Child Pages

For more detailed technical documentation, refer to the following child pages:
- [End-to-End Instrumentation Flow](#1.1) — A narrative walkthrough of the injection pipeline, bootstrap routines, class loading interception, method patching, and callback execution.
- [Repository Layout](#1.2) — A complete directory map explaining the contents of `launcher/`, `engine/`, `common/`, `android/`, `tools/`, `app/`, and `auto.py`.

Sources: `README.md:1-67`

---

