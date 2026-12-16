# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the **awesome-frida** repository ([README.md:1-3]()): its purpose, what Frida is, and how the resource catalog is organized. It is a starting point for navigating this wiki.

- For a detailed explanation of Frida's architecture and runtime model, see [What Is Frida](#1.1).
- For the full resource catalog with per-entry documentation, see [Resource Catalog](#2).
- For contribution rules, see [Contributing](#3).

---

## What Is This Repository?

`dweinstein/awesome-frida` is a community-curated "awesome list" — a structured index of projects, libraries, tools, talks, blog posts, and community resources centered on [Frida](http://www.frida.re/), the open-source dynamic code instrumentation toolkit.

The repository contains three files:

| File | Role |
|---|---|
| `README.md` | Primary content — the curated resource list |
| `CONTRIBUTING.md` | Rules for submitting additions or deprecations |
| `LICENSE` | CC0 1.0 Universal (public domain dedication) |

Sources: [README.md:1-11](), [CONTRIBUTING.md](), [LICENSE]()

---

## What Is Frida?

As stated in [README.md:7]():

> Frida is Greasemonkey for native apps, or, put in more technical terms, it's a dynamic code instrumentation toolkit. It lets you inject snippets of JavaScript into native apps that run on Windows, Mac, Linux, iOS and Android.

In practice, Frida works by deploying a `frida-server` binary on the target device, which accepts connections from a Frida client on the developer's machine. The client injects a JavaScript agent into a running native process. Scripts may be written directly or bundled from Node.js modules using tools like `frida-compile`.

For the full technical breakdown of this architecture, see [What Is Frida](#1.1).

Sources: [README.md:5-11]()

---

## Resource Category Taxonomy

The README organizes resources into seven top-level categories. The table below maps each category to its wiki page.

| Category | Description | Wiki Page |
|---|---|---|
| **Libraries** | Reusable modules that extend or simplify Frida scripting | [Libraries](#2.1) |
| **Projects** | Script collections and integrations with other RE tools | [Projects and Scripts](#2.2) |
| **Powered by Frida** | Full tools and frameworks that use Frida as their engine | [Powered by Frida](#2.3) |
| **Talks & Papers** | Conference presentations and academic work | [Talks and Papers](#2.4) |
| **Videos & Blog Posts** | Demos, tutorials, and written guides | [Videos and Blog Posts](#2.5) |
| **Community** | Support channels, snippet sharing, social platforms | [Community](#2.6) |

Sources: [README.md:13-24]()

---

## Repository Structure Diagram

**Diagram: Repository File Layout and Relationships**

```mermaid
graph TD
    REPO["dweinstein/awesome-frida"]
    README["README.md\nPrimary content: curated resource list"]
    CONTRIB["CONTRIBUTING.md\nSubmission and deprecation rules"]
    LICENSE["LICENSE\nCC0 1.0 — public domain"]

    REPO --> README
    REPO --> CONTRIB
    REPO --> LICENSE

    README --> CAT1["Libraries\n(frida-compile, frida-trace, frida-push, ...)"]
    README --> CAT2["Projects\n(r2frida, XposedFridaBridge, IDA Pro plugin, ...)"]
    README --> CAT3["Powered by Frida\n(objection, brida, Fridump, Appmon, ...)"]
    README --> CAT4["Talks and Papers"]
    README --> CAT5["Videos and Blog Posts"]
    README --> CAT6["Community\n(Stack Overflow, CodeShare, Twitter)"]

    CONTRIB -->|"governs additions to"| README
```

Sources: [README.md:1-168](), [CONTRIBUTING.md](), [LICENSE]()

---

## Frida Ecosystem Diagram

This diagram maps the three tiers of the Frida ecosystem as represented in `README.md`: libraries that extend Frida, projects that integrate it with other tools, and full applications built on top of it.

**Diagram: README.md Ecosystem Tiers**

```mermaid
graph TD
    FRIDA["frida\nCore dynamic instrumentation engine\n(frida-server + JavaScript agent)"]

    subgraph LIBS["Libraries (README.md lines 29-43)"]
        L1["frida-compile\nBundle Node.js modules"]
        L2["frida-trace\nDeclarative API tracing"]
        L3["frida-push\nadb push frida-server automatically"]
        L4["frida-android-hooks\nAndroid method hooking"]
        L5["frida-screenshot / frida-uikit\niOS UI instrumentation"]
    end

    subgraph PROJECTS["Projects (README.md lines 48-61)"]
        P1["r2frida\nRadare2 integration"]
        P2["as0ler/frida-scripts\niOS reversing scripts"]
        P3["IDA Pro plugin\nDisassembler integration"]
        P4["XposedFridaBridge\nXposed module loader via Frida"]
    end

    subgraph POWERED["Powered by Frida (README.md lines 87-109)"]
        T1["objection\nRuntime mobile exploration"]
        T2["brida\nBurp Suite bridge"]
        T3["Fridump\nMemory dumper"]
        T4["Appmon\nRuntime security testing"]
        T5["Dexcalibur\nAndroid DBI tool"]
        T6["google/ssl_logger\nSSL traffic decryptor"]
        T7["House / Aurora\nWeb GUI analysis toolkits"]
    end

    FRIDA -->|"extended by"| LIBS
    FRIDA -->|"integrated via"| PROJECTS
    FRIDA -->|"engine for"| POWERED
```

Sources: [README.md:26-109]()

---

## Platform Coverage Summary

Many resources in the catalog target specific platforms. The table below summarizes platform coverage across the major tool categories.

| Platform | Example Libraries | Example Powered-By Tools |
|---|---|---|
| Android | `frida-android-hooks`, `frida-push`, `FridaAndroidTracer` | `Dexcalibur`, `PAPIMonitor`, `diff-gui` |
| iOS | `frida-screenshot`, `frida-uikit`, `frida-uiwebview` | `objection`, `passionfruit`, `bagbak` |
| Windows | — | `CryptoShark`, `google/tcp_killer` |
| macOS | — | `Appmon`, `CatFrida` |
| Cross-platform | `frida-compile`, `frida-trace` | `objection`, `Fridump`, `brida`, `friTap` |

Sources: [README.md:29-109]()

---

## How to Use This Wiki

| Goal | Start here |
|---|---|
| Understand Frida's architecture | [What Is Frida](#1.1) |
| Find a library for a specific task | [Libraries](#2.1) |
| Find a full tool built on Frida | [Powered by Frida](#2.3) |
| Find reverse engineering scripts | [Projects and Scripts](#2.2) |
| Learn from talks or blog posts | [Talks and Papers](#2.4) · [Videos and Blog Posts](#2.5) |
| Get community help | [Community](#2.6) |
| Add an entry to the list | [Contributing](#3) |
| Check licensing terms | [License](#4) |

---

# Page: What Is Frida

# What Is Frida

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page explains Frida itself: what it does, the technical model behind it, and the platforms it supports. It is the conceptual foundation for everything else in this wiki. For information about the tools, libraries, and resources that are built on top of Frida, see the [Resource Catalog](#2).

---

## Definition

Frida is a **dynamic code instrumentation toolkit**. It allows a developer or security researcher to inject JavaScript snippets into running native processes and observe or modify their behavior at runtime — without requiring source code or recompilation of the target application.

The README describes it concisely:

> "Frida is Greasemonkey for native apps… it's a dynamic code instrumentation toolkit. It lets you inject snippets of JavaScript into native apps that run on Windows, Mac, Linux, iOS and Android."

[README.md:5-11]()

Frida is open source software.

---

## Core Concepts

| Concept | Description |
|---|---|
| **Dynamic instrumentation** | Code is modified or observed at runtime, inside a live process |
| **JavaScript runtime** | Instrumentation logic is written in JavaScript; Frida embeds a JS engine into the target |
| **Native process targeting** | Works against compiled binaries (C, C++, Objective-C, Java, etc.) |
| **No source required** | The target application does not need to be rebuilt or modified on disk |
| **Cross-platform** | A single mental model works across Windows, macOS, Linux, iOS, and Android |

---

## Architecture: The Agent/Server Model

Frida uses a **client/server split**. The developer runs a client on their own machine; a small server component (`frida-server`) runs on the target device. The client sends JavaScript payloads to the server, which injects them into the target process as a **Frida agent**.

**Diagram: Frida Runtime Architecture**

```mermaid
sequenceDiagram
    participant Dev as "Developer Machine"
    participant Script as "JS Script\n(.js file)"
    participant Client as "frida-client\n(Python / Node.js API)"
    participant FridaPush as "frida-push\n(adb push helper)"
    participant Server as "frida-server\n(on target device)"
    participant Agent as "Frida Agent\n(injected into process)"
    participant Target as "Native Process\n(target app)"

    Dev->>Script: "Write instrumentation logic"
    FridaPush->>Server: "Deploy frida-server binary via adb"
    Script->>Client: "Load script"
    Client->>Server: "Connect over USB or TCP"
    Server->>Target: "Inject Frida Agent into process memory"
    Client->>Agent: "Send JavaScript payload"
    Agent-->>Client: "Events, return values, memory reads"
    Client-->>Dev: "Output / logs"
```

Sources: [README.md:5-11]()

---

## Key Components

**Diagram: Frida Component Map**

```mermaid
graph TD
    subgraph "Developer Side"
        PyAPI["frida Python API\n(frida package)"]
        NodeAPI["frida Node.js API\n(frida npm package)"]
        FridaCompile["frida-compile\n(bundles Node.js modules into a single script)"]
        FridaLoad["frida-load\n(deprecated — use frida-compile)"]
    end

    subgraph "Transport / Deployment"
        FridaPush["frida-push\n(adb pushes correct frida-server binary)"]
        USB["USB transport"]
        TCP["TCP/network transport"]
    end

    subgraph "Target Device"
        FridaServer["frida-server\n(daemon running on device)"]
        FridaGadget["frida-gadget\n(library injected into app, no-jailbreak mode)"]
        Agent["Frida Agent\n(JS engine embedded in target process)"]
        TargetProc["Native Process\n(target application)"]
    end

    PyAPI -->|"sends script"| FridaServer
    NodeAPI -->|"sends script"| FridaServer
    FridaCompile -->|"produces script for"| PyAPI
    FridaCompile -->|"produces script for"| NodeAPI
    FridaLoad -.->|"deprecated, replaced by"| FridaCompile
    FridaPush -->|"deploys"| FridaServer
    PyAPI --> USB
    PyAPI --> TCP
    USB --> FridaServer
    TCP --> FridaServer
    FridaServer -->|"injects"| Agent
    FridaGadget -->|"alternative to frida-server\n(no root/jailbreak needed)"| Agent
    Agent -->|"runs inside"| TargetProc
```

Sources: [README.md:32-43]()

### Component Roles

| Component | Where It Runs | Role |
|---|---|---|
| `frida-server` | Target device (requires root/jailbreak) | Accepts connections, injects agent into target process |
| `frida-gadget` | Inside the target app (re-packaged) | Alternative to `frida-server`; no root required |
| Frida Agent | Inside the target process | Executes JavaScript; exposes interception APIs |
| `frida-client` (Python/Node.js) | Developer machine | Sends scripts; receives messages from agent |
| `frida-compile` | Developer machine (build step) | Bundles multi-file Node.js script projects into one payload |
| `frida-push` | Developer machine | Automates `adb push` of the correct `frida-server` binary |

Sources: [README.md:32-43]()

---

## What JavaScript Can Do Inside a Process

Once the agent is running inside a target process, the JavaScript environment exposes APIs that allow instrumentation scripts to:

- **Hook function calls** — intercept calls to native functions or Objective-C/Java methods, read and modify arguments and return values
- **Read and write process memory** — inspect or patch arbitrary memory addresses
- **Enumerate modules, exports, classes, and methods** — introspect the loaded binary layout at runtime
- **Call functions** — invoke functions in the target process from script
- **Trace APIs declaratively** — via `frida-trace`, generate hooks automatically based on function name patterns

Libraries listed in this repository extend this baseline with higher-level abstractions. See [Libraries](#2.1) for the full list.

---

## Platform Support

Frida operates across five platforms. Support depth varies by platform.

| Platform | Delivery Method | Notes |
|---|---|---|
| **Android** | `frida-server` (root) or `frida-gadget` | Java method hooking via `Java.use()`; native hooking via `Interceptor` |
| **iOS** | `frida-server` (jailbroken) or `frida-gadget` | Objective-C hooking via `ObjC.classes`; also works without jailbreak via gadget |
| **Linux** | `frida-server` or direct process attachment | Full native hooking |
| **macOS** | Direct attachment or `frida-gadget` | Native and Objective-C hooking |
| **Windows** | Direct attachment | Native hooking; COM/.NET interop possible via scripts |

**Diagram: Platform Coverage**

```mermaid
graph LR
    FridaCore["frida-core\n(instrumentation engine)"]

    FridaCore --> Android["Android\nfrida-server (root)\nfrida-gadget (no-root)"]
    FridaCore --> iOS["iOS\nfrida-server (jailbreak)\nfrida-gadget (no-jailbreak)"]
    FridaCore --> Linux["Linux\ndirect attach"]
    FridaCore --> macOS["macOS\ndirect attach"]
    FridaCore --> Windows["Windows\ndirect attach"]

    Android -->|"Java API"| JavaHook["Java.use()\nJava.perform()"]
    iOS -->|"ObjC API"| ObjCHook["ObjC.classes\nObjC.choose()"]
    Linux -->|"native API"| NativeHook["Interceptor.attach()\nMemory.read*()"]
    macOS --> NativeHook
    Windows --> NativeHook
```

Sources: [README.md:5-11](), [README.md:29-110]()

---

## Relationship to This Repository

The `dweinstein/awesome-frida` repository ([README.md:1-168]()) does not contain Frida itself. It is a curated index of libraries, tools, scripts, talks, videos, and community resources that are built on top of Frida or help users learn it. The categories are:

- **Libraries** — modules that extend Frida's scripting API (see [Libraries](#2.1))
- **Projects & Scripts** — standalone script collections and integrations (see [Projects and Scripts](#2.2))
- **Powered by Frida** — full tools using Frida as their engine (see [Powered by Frida](#2.3))
- **Talks & Papers**, **Videos**, **Blog Posts** — learning resources (see [2.4](#2.4), [2.5](#2.5))
- **Community** — support channels (see [Community](#2.6))

Sources: [README.md:13-24]()

---

# Page: Resource Catalog

# Resource Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page describes the full taxonomy of resources catalogued in [README.md:13-24]() and explains how each category is organized. It is the entry point for navigating the seven resource sections in the list. For background on Frida itself (the instrumentation engine that all these resources are built around), see [What Is Frida](#1.1). For instructions on submitting new entries, see [Contributing](#3).

---

## Taxonomy Overview

The `README.md` organizes resources into seven top-level categories, each anchored by an HTML `<a name="...">` tag. The table below maps each category to its anchor, its child wiki page, and the type of content it contains.

| Category | README Anchor | Child Page | Content Type |
|---|---|---|---|
| Libraries | `#libraries` | [Libraries](#2.1) | Reusable modules that extend or simplify Frida scripting |
| Projects | `#projects` | [Projects and Scripts](#2.2) | Script collections and integrations with other RE tools |
| Talks & Papers | `#talks-and-papers` | [Talks and Papers](#2.4) | Conference presentations and academic/industry research |
| Powered by Frida | `#frida-powered-by` | [Powered by Frida](#2.3) | Full applications and frameworks using Frida as their engine |
| Videos | `#videos` | [Videos and Blog Posts](#2.5) | Video demonstrations and tutorials |
| Blog Posts | `#blogs` | [Videos and Blog Posts](#2.5) | Written walkthroughs and research articles |
| Community | `#community` | [Community](#2.6) | Platforms for questions, sharing scripts, and news |

Sources: [README.md:13-24]()

---

## Category Relationships

The diagram below maps the README sections to their anchor identifiers and the child wiki pages that document them in detail.

**Diagram: README Category Structure**

```mermaid
graph TD
    README["README.md"]

    README --> LIB["\"Libraries\"\n#libraries\n→ Wiki page 2.1"]
    README --> PROJ["\"Projects\"\n#projects\n→ Wiki page 2.2"]
    README --> TALKS["\"Talks & Papers\"\n#talks-and-papers\n→ Wiki page 2.4"]
    README --> POWERED["\"Powered by Frida\"\n#frida-powered-by\n→ Wiki page 2.3"]
    README --> VIDEOS["\"Videos\"\n#videos\n→ Wiki page 2.5"]
    README --> BLOGS["\"Blog Posts\"\n#blogs\n→ Wiki page 2.5"]
    README --> COMM["\"Community\"\n#community\n→ Wiki page 2.6"]
```

Sources: [README.md:13-24](), [README.md:26-168]()

---

## Distinction Between Categories

The three code-focused categories are worth distinguishing precisely, as their boundaries can overlap:

- **Libraries** ([README.md:28-43]()): Packages you import or invoke from your own Frida scripts. Examples: `frida-compile`, `frida-trace`, `frida-push`. They extend what scripts can do but are not standalone tools.
- **Projects** ([README.md:47-62]()): Standalone scripts, script repositories, or integrations that pair Frida with another RE tool (IDA Pro, Radare2). They are ready-to-use but not full application frameworks.
- **Powered by Frida** ([README.md:86-110]()): Complete applications or frameworks that treat Frida as a backend engine. The end user typically does not write Frida scripts themselves. Examples: `objection`, `brida`, `Fridump`, `Dexcalibur`.

**Diagram: Resource Layer Model**

```mermaid
graph BT
    FRIDA["frida-core\n(Frida Runtime)"]

    subgraph LAYER1["Layer 1 — Libraries (Wiki 2.1)"]
        frida_compile["frida-compile"]
        frida_trace["frida-trace"]
        frida_push["frida-push"]
        frida_contrib["frida-contrib\n(node-frida-contrib)"]
    end

    subgraph LAYER2["Layer 2 — Projects / Scripts (Wiki 2.2)"]
        r2frida["r2frida"]
        frida_scripts_as0ler["as0ler/frida-scripts"]
        frida_scripts_0xdea["0xdea/frida-scripts"]
        XposedFridaBridge["XposedFridaBridge"]
    end

    subgraph LAYER3["Layer 3 — Powered By Frida (Wiki 2.3)"]
        objection["objection"]
        brida["brida"]
        Fridump["Fridump"]
        Dexcalibur["Dexcalibur"]
        Appmon["Appmon"]
        House["House"]
    end

    LAYER1 --> FRIDA
    LAYER2 --> FRIDA
    LAYER3 --> FRIDA
    LAYER3 --> LAYER1
```

Sources: [README.md:28-43](), [README.md:47-62](), [README.md:86-110]()

---

## Platform Coverage Summary

Resources in the catalog target a range of platforms. The table below summarizes coverage per category.

| Category | Android | iOS | Windows | macOS | Linux | Cross-Platform |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| Libraries | ✓ | ✓ | | | | ✓ |
| Projects | ✓ | ✓ | ✓ | | | ✓ |
| Powered by Frida | ✓ | ✓ | | ✓ | | ✓ |
| Videos | ✓ | ✓ | ✓ | | | |
| Blog Posts | ✓ | ✓ | | | | |

Sources: [README.md:28-145]()

---

## Deprecated Entries

The list uses strikethrough formatting (`~~entry~~`) to mark deprecated items rather than removing them. As of the current state of `README.md`, the following entries are deprecated:

| Entry | Category | Reason implied |
|---|---|---|
| `frida-load` | Libraries | Superseded by `frida-compile` |
| `Lobotomy` (original repo) | Powered by Frida | Replaced by a fork |
| `Lobotomy - Frida Demo` (video) | Videos | Associated with deprecated project |

Sources: [README.md:38](), [README.md:91](), [README.md:119]()

---

## Navigation

Each child page of this catalog covers one or two categories in depth:

- **[Libraries](#2.1)** — `frida-android-hooks`, `frida-compile`, `frida-trace`, `frida-push`, `frida-screenshot`, `frida-uikit`, and others.
- **[Projects and Scripts](#2.2)** — `r2frida`, `as0ler/frida-scripts`, `0xdea/frida-scripts`, IDA Pro plugin, `XposedFridaBridge`, `Dexcalibur`, and others.
- **[Powered by Frida](#2.3)** — `objection`, `brida`, `Fridump`, `CryptoShark`, `Appmon`, `google/ssl_logger`, `House`, `Aurora`, `PAPIMonitor`, and others.
- **[Talks and Papers](#2.4)** — OSDC 2015, NLUUG 2015, ZeroNights 2015, r2con 2016, RMLL 2017.
- **[Videos and Blog Posts](#2.5)** — Video demos and written guides covering instrumentation, memory hacking, reverse engineering, and anti-instrumentation detection.
- **[Community](#2.6)** — Stack Overflow, Twitter (`@fridadotre`, `@oleavr`), Reddit (`r/frida`), Frida CodeShare.

---

# Page: Libraries

# Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the reusable libraries listed in [README.md:28-43]() that extend or simplify Frida scripting and deployment. These are not standalone tools; they are building blocks used when writing or distributing Frida-based instrumentation. For full tools that use Frida as an engine, see [Powered by Frida](#2.3). For standalone script collections, see [Projects and Scripts](#2.2).

---

## Overview

The libraries fall into three platform focus areas: **Android**, **iOS**, and **General/Cross-platform**. Several of them deal specifically with script bundling and deployment infrastructure rather than instrumentation logic itself.

**Library taxonomy diagram:**

```mermaid
graph TD
    FRIDA["Frida Instrumentation Toolkit"]

    subgraph ANDROID["Android-Focused"]
        A1["frida-android-hooks"]
        A2["FridaAndroidTracer"]
        A3["frida-push"]
        A4["frida-definitions-generator"]
    end

    subgraph IOS["iOS-Focused"]
        I1["frida-screenshot"]
        I2["frida-uiwebview"]
        I3["frida-uikit"]
    end

    subgraph GENERAL["General / Cross-Platform"]
        G1["frida-compile"]
        G2["frida-trace"]
        G3["frida-panic"]
        G4["frida-contrib\n(node-frida-contrib)"]
        G5["frida-remote-stream"]
        G6["frida-memory-stream"]
        G7["frida-fs"]
        G8["frida-load\n(deprecated)"]
    end

    FRIDA --> ANDROID
    FRIDA --> IOS
    FRIDA --> GENERAL
```

Sources: [README.md:28-43]()

---

## Android Libraries

These libraries target Android-specific instrumentation tasks.

| Library | Description |
|---|---|
| `frida-android-hooks` | Hooks method calls in Android processes. Provides a straightforward entry point for intercepting Java/native calls on Android. |
| `FridaAndroidTracer` | A runnable JAR that generates JavaScript hook scripts for Android classes. Automates the script-writing step for class tracing. |
| `frida-push` | Automates `adb push` to deploy the correct `frida-server` binary to a device, matched to the currently installed Frida version. |
| `frida-definitions-generator` | Generates TypeScript definitions from a given APK file or unpacked APK directory. Useful for type-safe Frida script development. |

Sources: [README.md:29-43]()

**How `frida-push` fits into the deployment pipeline:**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant frida_push as "frida-push"
    participant adb as "adb"
    participant Device as "Android Device"

    Dev->>frida_push: "invoke with target device"
    frida_push->>frida_push: "detect installed frida version"
    frida_push->>frida_push: "select matching frida-server binary"
    frida_push->>adb: "adb push frida-server"
    adb->>Device: "upload frida-server binary"
    Device-->>Dev: "frida-server ready"
```

Sources: [README.md:42]()

---

## iOS Libraries

These libraries expose iOS UI and system functionality to Frida scripts.

| Library | Description |
|---|---|
| `frida-screenshot` | Captures screenshots from an iOS device. Wraps the native screenshot API for access via Frida scripting. |
| `frida-uiwebview` | Inspects and manipulates `UIWebView`-hosted GUIs on iOS. |
| `frida-uikit` | Inspects and manipulates `UIKit`-based GUIs on iOS. Provides access to the view hierarchy from a Frida script. |

Sources: [README.md:34-36]()

---

## General / Cross-Platform Libraries

These libraries handle script bundling, streaming, filesystem access, crash reporting, and declarative tracing — applicable across platforms.

| Library | Status | Description |
|---|---|---|
| `frida-compile` | Active | Compiles a Frida script composed of one or more Node.js modules into a single deployable bundle. |
| `frida-load` | **Deprecated** | Loaded a multi-module Frida script. Superseded by `frida-compile`. |
| `frida-trace` | Active | Enables declarative API tracing. Lets you specify which functions to trace without writing explicit hook callbacks. |
| `frida-panic` | Active | Adds crash-reporting to Frida-based applications. |
| `frida-contrib` | Active | Utility belt (`node-frida-contrib`): a collection of helper utilities for Frida Node.js bindings. |
| `frida-remote-stream` | Active | Creates an outbound stream over a Frida message transport channel. |
| `frida-memory-stream` | Active | Creates a readable stream from one or more memory regions in the target process. |
| `frida-fs` | Active | Creates a stream from a filesystem resource inside the target process context. |

Sources: [README.md:31-41]()

**How `frida-compile`, `frida-remote-stream`, `frida-memory-stream`, and `frida-fs` relate to each other in a script lifecycle:**

```mermaid
graph LR
    SRC["Agent Source\n(multiple .js / Node.js modules)"]
    COMPILE["frida-compile\nbundles into single script"]
    INJECT["Injected Frida Agent\n(running in target process)"]

    MEMSTREAM["frida-memory-stream\nreads from process memory regions"]
    FSSTREAM["frida-fs\nreads from filesystem resource"]
    REMSTREAM["frida-remote-stream\nsends data via message transport"]

    HOST["Host Process\n(Node.js Frida client)"]

    SRC --> COMPILE
    COMPILE --> INJECT
    INJECT --> MEMSTREAM
    INJECT --> FSSTREAM
    MEMSTREAM --> REMSTREAM
    FSSTREAM --> REMSTREAM
    REMSTREAM --> HOST
```

Sources: [README.md:32-41]()

---

## `frida-compile` and `frida-load` Relationship

`frida-load` is explicitly listed as deprecated in the README in favor of `frida-compile` [README.md:38](). Both serve the same purpose — bundling multi-module Frida scripts — but `frida-compile` is the current supported implementation. Any new tooling should use `frida-compile`.

---

## Summary by Platform

```mermaid
graph LR
    subgraph "Android"
        direction TB
        A1["frida-android-hooks"]
        A2["FridaAndroidTracer"]
        A3["frida-push"]
        A4["frida-definitions-generator"]
    end

    subgraph "iOS"
        direction TB
        I1["frida-screenshot"]
        I2["frida-uiwebview"]
        I3["frida-uikit"]
    end

    subgraph "Cross-Platform"
        direction TB
        G1["frida-compile"]
        G2["frida-trace"]
        G3["frida-panic"]
        G4["frida-contrib"]
        G5["frida-remote-stream"]
        G6["frida-memory-stream"]
        G7["frida-fs"]
    end
```

Sources: [README.md:28-43]()

---

# Page: Projects and Scripts

# Projects and Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the standalone projects, script collections, and tool integrations listed under the **Projects** section of the `awesome-frida` curated list ([README.md:45-62]()). Entries here are distinct from reusable libraries (see [Libraries](#2.1)) and from complete frameworks that use Frida as their foundational engine (see [Powered by Frida](#2.3)). The items on this page are primarily script repositories, disassembler integrations, runtime bridges, and developer utilities.

---

## Overview

The Projects category covers two broad groups:

1. **Script repositories** — collections of ready-to-use Frida scripts targeting specific platforms (iOS, Android, Windows) or use cases (memory access, heap tracing, COM/.NET interop).
2. **Tool integrations and utilities** — projects that connect Frida to external tools (IDA Pro, Radare2, Cycript, Xposed) or provide scaffolding for agent development.

**Categorization summary:**

| Entry | Primary Platform | Type |
|---|---|---|
| `as0ler/frida-scripts` | iOS | Script collection |
| `0xdea/frida-scripts` | iOS, Android | Script collection |
| `roxanagogonea/frida-scripts` | Android | Script collection |
| `iddoeldor/frida-snippets` | General | Script snippets |
| `davuxcom/frida-scripts` | Windows | Script collection |
| `poxyran/misc` | General | Misc scripts |
| `easy-frida` | General | Dev utility |
| `IDA Pro plugin` | General | Disassembler integration |
| `r2frida` | General | Disassembler integration |
| `frida-cycript` | iOS | Runtime bridge |
| `ios-inject-custom` | iOS | Injection utility |
| `XposedFridaBridge` | Android | Framework bridge |
| `Arida` | General | RPC utility |
| `RoboDroid` | Android | Automation utility |

Sources: [README.md:45-62]()

---

## Script Collections

These repositories provide pre-written Frida scripts that can be used directly or adapted for common reverse engineering tasks.

**Diagram: Script repositories and their target scopes**

```mermaid
graph TD
    FRIDA["Frida Agent Runtime"]

    subgraph iOS_Scripts["iOS Script Collections"]
        AS0LER["as0ler/frida-scripts"]
        OXDEA["0xdea/frida-scripts"]
    end

    subgraph Android_Scripts["Android Script Collections"]
        ROXANA["roxanagogonea/frida-scripts"]
        OXDEA2["0xdea/frida-scripts"]
    end

    subgraph Windows_Scripts["Windows Script Collections"]
        DAVUX["davuxcom/frida-scripts\n(COM, .NET, WinRT)"]
    end

    subgraph General_Scripts["General / Cross-Platform"]
        IDDOELDOR["iddoeldor/frida-snippets"]
        POXYRAN["poxyran/misc\n(read-process-memory.py\nwrite-process-memory.py\nfrida-heap-trace.py)"]
        EASYFRIDA["easy-frida"]
    end

    FRIDA --> iOS_Scripts
    FRIDA --> Android_Scripts
    FRIDA --> Windows_Scripts
    FRIDA --> General_Scripts
```

Sources: [README.md:48-61]()

### as0ler/frida-scripts

A repository of Frida scripts focused on **iOS reversing**. Scripts in this collection help with tasks such as inspecting Objective-C class hierarchies, hooking methods, and bypassing common security controls in iOS apps.

### 0xdea/frida-scripts

Instrumentation scripts targeting both **Android and iOS** apps. Emphasizes facilitating the reverse engineering workflow — method tracing, argument inspection, and return value modification.

### roxanagogonea/frida-scripts

A set of Frida scripts for **Android** reversing, hosted on GitLab. Covers common hooking patterns for Android Java and native layers.

### iddoeldor/frida-snippets

A general-purpose snippet repository with short, focused Frida code samples covering a range of use cases. Useful as a reference for constructing custom scripts.

### davuxcom/frida-scripts

Windows-oriented script collection covering interop with **COM**, **.NET**, and **WinRT** APIs. Extends Frida's reach into the Windows ecosystem beyond native C/C++ code.

### poxyran/misc

Miscellaneous Frida utilities. Key scripts include:
- `frida-read-process-memory.py` — reads memory from a running process
- `frida-write-process-memory.py` — writes arbitrary data into a process
- `frida-heap-trace.py` — traces heap allocations

### easy-frida

A developer utility designed to streamline iterative development of Frida agent scripts. Bundles useful helper scripts and simplifies the edit-deploy-test cycle when building instrumentation modules.

Sources: [README.md:48-61]()

---

## Disassembler and Reverse Engineering Tool Integrations

These projects bridge Frida's dynamic analysis capabilities with established static analysis tools.

**Diagram: Frida integration with external RE tools**

```mermaid
graph LR
    subgraph Static_Analysis["Static Analysis Layer"]
        IDA["IDA Pro\n(Frida_For_Ida_Pro plugin)"]
        R2["Radare2 / r2"]
    end

    subgraph Frida_Bridge["Frida Bridge Layer"]
        R2FRIDA["r2frida\n(r2frida plugin)"]
        IDAPLUGIN["IDA Pro plugin\n(Frida_For_Ida_Pro)"]
    end

    subgraph Dynamic_Analysis["Dynamic Analysis Layer"]
        FRIDA_RT["Frida Agent\n(target process)"]
    end

    IDA --> IDAPLUGIN
    R2 --> R2FRIDA
    IDAPLUGIN --> FRIDA_RT
    R2FRIDA --> FRIDA_RT
```

Sources: [README.md:52-55]()

### IDA Pro Plugin

Repository: `techbliss/Frida_For_Ida_Pro`

An IDA Pro plugin that connects the IDA Pro disassembler with Frida. Allows users to trigger Frida-based dynamic analysis directly from within the IDA Pro UI, bridging static disassembly with live instrumentation.

### r2frida

Repository: `nowsecure/r2frida`

Integrates **Radare2** (`r2`) with Frida, enabling combined static and dynamic analysis in a single session. Commands issued in the Radare2 shell can invoke Frida operations on the live process — for example, reading memory, resolving symbols, or tracing function calls. An unofficial wiki (`r2frida-wiki`) with practical usage examples is listed separately in [Powered by Frida](#2.3) alongside the `r2frida` memory-search blog post entry.

> **Note:** `r2frida` also appears in the [Powered by Frida](#2.3) section of the README due to its depth of integration. The core project is documented here; extended usage resources are in section 2.3.

Sources: [README.md:52-55](), [README.md:95-96]()

---

## iOS Utilities

### frida-cycript

Repository: `nowsecure/frida-cycript`

A fork of **Cycript** (a scripting language for iOS runtime exploration) that replaces Cycript's original runtime with **Mjølner** (`nowsecure/mjolner`), a Frida-powered backend. This allows Cycript-style interactive introspection of iOS processes while using Frida as the underlying injection and execution engine.

### ios-inject-custom

Repository: `oleavr/ios-inject-custom`

Demonstrates how to use Frida for **standalone injection** of a custom payload into an iOS process — without depending on an existing Frida server installation. Useful as a reference for building self-contained iOS instrumentation tools.

Sources: [README.md:54-56]()

---

## Android Utilities

### XposedFridaBridge

Repository: `monkeylord/XposedFridaBridge`

A Frida script that implements the **XposedBridge API** and loads Xposed modules at runtime — without requiring the Xposed Framework to be installed. This allows security researchers and developers to run existing Xposed modules on devices where installing Xposed is not feasible, using Frida as the injection mechanism instead.

**Diagram: XposedFridaBridge architecture**

```mermaid
graph TD
    XPOSED_MODULE["Xposed Module\n(.apk / .jar)"]
    XFB["XposedFridaBridge\n(frida-script)"]
    FRIDA_AGENT["Frida Agent\n(injected into target process)"]
    TARGET["Target Android App"]

    XPOSED_MODULE -->|"loaded by"| XFB
    XFB -->|"implements XposedBridge API via"| FRIDA_AGENT
    FRIDA_AGENT -->|"hooks methods in"| TARGET
```

Sources: [README.md:58]()

### RoboDroid

Repository: `cybersecsi/robodroid`

A tool for managing and deploying **Android machines with pre-defined behaviors** in Cyber Range environments. Uses Frida to script and automate app behaviors, allowing reproducible test scenarios for security training and evaluation.

Sources: [README.md:61]()

---

## RPC and Development Utilities

### Arida

Repository: `lateautumn4lin/arida`

A **Frida-RPC** tool built on **FastAPI**. Exposes Frida instrumentation results as HTTP API endpoints, enabling other services or automation pipelines to consume Frida output over a standard REST interface.

**Diagram: Arida request flow**

```mermaid
sequenceDiagram
    participant Client as "HTTP Client"
    participant Arida as "Arida\n(FastAPI server)"
    participant FridaRT as "Frida Agent\n(target process)"

    Client->>Arida: "HTTP Request (RPC call)"
    Arida->>FridaRT: "Invoke instrumentation via Frida"
    FridaRT-->>Arida: "Return value / event"
    Arida-->>Client: "JSON Response"
```

Sources: [README.md:59]()

---

## Summary Table

| Project | Platform | Key Capability | Integration Point |
|---|---|---|---|
| `as0ler/frida-scripts` | iOS | Method hooking, security bypass | Frida agent |
| `0xdea/frida-scripts` | iOS, Android | RE instrumentation scripts | Frida agent |
| `roxanagogonea/frida-scripts` | Android | Android hooking scripts | Frida agent |
| `iddoeldor/frida-snippets` | General | Reusable snippets | Frida agent |
| `davuxcom/frida-scripts` | Windows | COM, .NET, WinRT tracing | Frida agent |
| `poxyran/misc` | General | Memory read/write, heap trace | `frida` CLI / Python |
| `easy-frida` | General | Agent dev workflow | Frida agent |
| `Frida_For_Ida_Pro` | General | Live analysis inside IDA Pro | IDA Pro plugin API |
| `r2frida` | General | Static + dynamic analysis | Radare2 shell |
| `frida-cycript` + `mjolner` | iOS | Cycript-style REPL via Frida | Frida agent |
| `ios-inject-custom` | iOS | Standalone payload injection | Frida agent |
| `XposedFridaBridge` | Android | Run Xposed modules without Xposed | Frida agent |
| `Arida` | General | Frida over HTTP/RPC (FastAPI) | FastAPI + Frida |
| `RoboDroid` | Android | Scripted Android behavior for Cyber Range | Frida agent |

Sources: [README.md:47-62]()

---

# Page: Powered by Frida

# Powered by Frida

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents tools and frameworks that use Frida as their core instrumentation engine. These are not Frida libraries or utility scripts — they are complete, standalone applications and toolkits where Frida acts as the runtime backbone. For reusable libraries that extend Frida's API, see [Libraries](#2.1). For script collections and tool integrations, see [Projects and Scripts](#2.2).

---

## Overview

The "Powered by Frida" category in [README.md:86-110]() contains tools spanning mobile security, SSL interception, memory analysis, debugging, and web-based analysis GUIs. The common thread is that each tool delegates the actual process instrumentation to Frida and builds a higher-level interface — CLI, web UI, or desktop app — on top of it.

**Tool Summary Table**

| Tool | Platform(s) | Primary Purpose |
|---|---|---|
| `objection` | iOS, Android | Runtime mobile exploration |
| `brida` | iOS, Android, multi | Burp Suite ↔ Frida bridge |
| `Fridump` | Universal | Memory dumping |
| `CryptoShark` | Cross-platform | Code tracing via dynamic recompilation |
| `Appmon` | iOS, macOS, Android | Runtime security testing framework |
| `google/ssl_logger` | Multi-platform | SSL traffic decryption and logging |
| `friTap` | All major platforms | SSL/TLS traffic decryption + key logging |
| `google/tcp_killer` | Multi-platform | TCP connection termination |
| `House` | iOS, Android | Web GUI mobile analysis toolkit |
| `Aurora` | Multi-platform | Web app built on Frida |
| `CloudSpy` | Multi-platform | Web app built on Frida |
| `diff-gui` | Android | Web GUI for Android instrumentation |
| `passionfruit` | iOS | iOS app analyzer with web UI |
| `Dexcalibur` | Android | Dynamic binary instrumentation |
| `PAPIMonitor` | Android | Python API monitor |
| `frida-extract` | Windows | RunPE injection extraction |
| `Dwarf` | Multi-platform | PyQt5-based debugger |
| `bagbak` | iOS (jailbroken) | AppStore app decryption |
| `Runtime Mobile Security (RMS)` | Android, iOS | Web interface for runtime manipulation |
| `CatFrida` | iOS (via macOS) | macOS app for iOS process inspection |
| `Lobotomy` / `Lobotomy Fork` | Android | Android RE framework (archived/forked) |
| `r2frida` (memory search) | Multi-platform | Memory search via r2frida integration |

Sources: [README.md:86-110]()

---

## Architecture: How These Tools Sit on Frida

The following diagram shows how "Powered by Frida" tools map to the underlying Frida client/server pipeline. Tool names correspond directly to their repository identifiers.

**Diagram: Tool Layer Positioning over the Frida Agent Pipeline**

```mermaid
graph TD
    subgraph "User Interfaces"
        UI1["objection (CLI)"]
        UI2["House / Aurora / CloudSpy / diff-gui / passionfruit / RMS (Web GUI)"]
        UI3["brida (Burp Suite Plugin)"]
        UI4["Dwarf (PyQt5 Desktop)"]
        UI5["CatFrida (macOS App)"]
    end

    subgraph "Domain Logic Layer"
        D1["Appmon\n(Security test orchestration)"]
        D2["Fridump / frida-extract\n(Memory dump / PE reconstruction)"]
        D3["google/ssl_logger / friTap\n(SSL interception)"]
        D4["CryptoShark\n(Dynamic recompilation tracing)"]
        D5["Dexcalibur\n(Android DBI engine)"]
        D6["PAPIMonitor\n(API call monitoring)"]
        D7["bagbak\n(App decryption)"]
        D8["google/tcp_killer\n(TCP teardown)"]
    end

    subgraph "Frida Core"
        FC["frida-server\n(target device)"]
        FA["Frida Agent\n(injected into target process)"]
        FC --> FA
    end

    UI1 --> D1
    UI1 --> D2
    UI2 --> D5
    UI2 --> D6
    UI3 --> D3
    UI4 --> FA
    UI5 --> FA

    D1 --> FC
    D2 --> FC
    D3 --> FC
    D4 --> FC
    D5 --> FC
    D6 --> FC
    D7 --> FC
    D8 --> FC
```

Sources: [README.md:86-110]()

---

## Platform Coverage

**Diagram: Tools by Target Platform**

```mermaid
graph LR
    subgraph "Android"
        A1["objection"]
        A2["Appmon"]
        A3["Dexcalibur"]
        A4["PAPIMonitor"]
        A5["diff-gui"]
        A6["Lobotomy Fork"]
        A7["Runtime Mobile Security (RMS)"]
        A8["Fridump"]
    end

    subgraph "iOS"
        I1["objection"]
        I2["Appmon"]
        I3["House"]
        I4["passionfruit"]
        I5["bagbak"]
        I6["CatFrida"]
        I7["Runtime Mobile Security (RMS)"]
        I8["Fridump"]
    end

    subgraph "Cross-Platform / Multi"
        C1["brida"]
        C2["google/ssl_logger"]
        C3["friTap"]
        C4["CryptoShark"]
        C5["Aurora"]
        C6["CloudSpy"]
        C7["Dwarf"]
        C8["frida-extract (Windows PE)"]
        C9["google/tcp_killer"]
    end
```

Sources: [README.md:86-110]()

---

## Tool Details by Category

### Mobile Exploration and Security Testing

**`objection`** ([README.md:101]())  
Runtime mobile exploration toolkit for iOS and Android. Provides a CLI interface over Frida to enumerate running processes, bypass SSL pinning, explore the filesystem, dump memory, and interact with the Objective-C or Java runtime without needing a jailbreak for many features.

**`Appmon`** ([README.md:92]())  
Runtime security testing framework targeting iOS, macOS, and Android. Intercepts and monitors API calls to provide a detailed log of an application's runtime behavior. Useful for auditing how apps interact with security-sensitive APIs.

**`House`** ([README.md:103]())  
Runtime mobile application analysis toolkit with a web-based GUI. Provides a browser interface to Frida instrumentation capabilities, targeting both iOS and Android.

**`passionfruit`** ([README.md:102]())  
iOS app analyzer with a web UI. Surfaces information about a running iOS application including class hierarchies, bundle data, and dynamic method calls, all through a browser interface backed by Frida hooks.

**`Runtime Mobile Security (RMS)`** ([README.md:107]())  
Web interface for runtime manipulation of Android and iOS apps. Provides a dashboard to monitor and modify app behavior live without writing custom scripts.

**`CatFrida`** ([README.md:108]())  
macOS desktop app built using `frida-swift` that connects to a running iOS app for inspection. Provides an accessible GUI for users who prefer native macOS tooling over web UIs or CLIs.

---

### Memory Analysis and Extraction

**`Fridump`** ([README.md:93]())  
Universal memory dumper. Uses Frida to enumerate and read memory regions of a target process and writes them to disk. Works across platforms due to Frida's cross-platform agent model. See the [Introduction to Fridump](https://pentestcorner.com/introduction-to-fridump/) blog post referenced in [README.md:129]().

**`frida-extract`** ([README.md:94]())  
Specializes in Windows PE environments. Monitors for the RunPE injection technique — where a PE file is written into the memory of another process — and automatically extracts and reconstructs the injected PE image to disk.

**`CryptoShark`** ([README.md:89]())  
Cross-platform code tracer using dynamic recompilation. Hooks into executable code paths at runtime and self-optimizes its tracing approach. Uses Frida for injection and the Capstone disassembly framework for instruction-level analysis.

---

### SSL/TLS and Network Traffic Interception

**`google/ssl_logger`** ([README.md:98]())  
Hooks SSL read/write functions in a target process using Frida and logs the plaintext traffic. Produces output compatible with Wireshark's SSLKEYLOGFILE format.

**`friTap`** ([README.md:97]())  
Similar in purpose to `google/ssl_logger` but extended to all major platforms and also intercepts the generation of encryption keys, logging them as an `SSLKEYLOGFILE`. More actively maintained and broader in scope.

**`brida`** ([README.md:100]())  
Bridges Burp Suite (a widely used web application security proxy) with Frida. Allows Burp Suite extensions to call Frida scripts and vice versa, enabling combined static proxy interception with dynamic process-level instrumentation. Particularly useful for testing apps with custom TLS certificate pinning.

**`google/tcp_killer`** ([README.md:99]())  
Uses Frida to tear down TCP connections based on `netstat` output. Enables forced disconnection of specific network sessions from a target process.

---

### Android-Specific Tools

**`Dexcalibur`** ([README.md:105]())  
Dynamic binary instrumentation tool designed specifically for Android apps. Provides automated hook generation, an interactive web UI, and integrates with Frida to trace Dalvik/ART method calls.

**`PAPIMonitor`** ([README.md:109]())  
Python API Monitor (`PAPIMonitor`) for Android. A Frida-powered tool that lets the user specify which Android APIs to monitor during app execution and then logs all observed calls with arguments and return values.

**`diff-gui`** ([README.md:90]())  
Web GUI specifically for instrumenting Android apps via Frida. Provides a browser-based control surface for hooking and observing Android process behavior.

**`Lobotomy` / `Lobotomy Fork`** ([README.md:91]())  
Android reverse engineering framework. The original `Lobotomy` is archived; the `Lobotomy Fork` by `AndroidSecurityTools` continues it. Uses Frida for runtime instrumentation of Android components.

---

### Web Application GUIs (General)

**`Aurora`** ([README.md:87]())  
A web application built directly on top of Frida, from the Frida project's own GitHub organization. Provides a hosted interface to Frida's instrumentation capabilities.

**`CloudSpy`** ([README.md:88]())  
Another web application from the Frida project organization. Built on Frida for cloud-accessible instrumentation sessions.

---

### App Decryption

**`bagbak`** ([README.md:106]())  
Decrypts App Store applications on jailbroken iOS devices using Frida. Also supports decrypting app extensions bundled within an app, which simpler tools often miss.

---

### Debugging

**`Dwarf`** ([README.md:104]())  
A debugger with a desktop GUI built using PyQt5 and backed by Frida for process attachment and instrumentation. Combines the visual experience of a traditional debugger with Frida's dynamic hooking capabilities.

---

### r2frida (Memory Search Context)

**`r2frida` (memory search)** ([README.md:95-96]())  
While `r2frida` is also listed under Projects (see [Projects and Scripts](#2.2)), it appears here in the context of its memory search capabilities, with a link to NowSecure's documentation on `r2frida` memory search. The `r2frida-wiki` provides an unofficial reference for practical usage examples.

---

## Relationship Between Tools and Frida Internals

The diagram below maps each tool to the specific Frida subsystem or API surface it primarily depends on, using names that correspond to Frida's own architecture.

**Diagram: Tool-to-Frida API Surface Mapping**

```mermaid
graph TD
    subgraph "Frida API Surfaces"
        S1["Java API\n(Android runtime hooking)"]
        S2["ObjC API\n(iOS Objective-C runtime)"]
        S3["Interceptor API\n(native function hooking)"]
        S4["Memory API\n(read/write/scan)"]
        S5["Socket / Stream APIs\n(network layer)"]
        S6["Process / Module APIs\n(enumeration)"]
    end

    subgraph "Powered-By Tools"
        T1["objection"]
        T2["Appmon"]
        T3["Dexcalibur"]
        T4["PAPIMonitor"]
        T5["google/ssl_logger\nfriTap"]
        T6["Fridump\nfrida-extract"]
        T7["CryptoShark"]
        T8["bagbak"]
        T9["brida"]
        T10["passionfruit\nCatFrida\nHouse\nRMS"]
    end

    T1 --> S1
    T1 --> S2
    T1 --> S6
    T2 --> S1
    T2 --> S2
    T2 --> S3
    T3 --> S1
    T4 --> S1
    T5 --> S3
    T5 --> S5
    T6 --> S4
    T7 --> S3
    T7 --> S4
    T8 --> S4
    T9 --> S3
    T9 --> S5
    T10 --> S1
    T10 --> S2
    T10 --> S6
```

Sources: [README.md:86-110]()

---

# Page: Talks and Papers

# Talks and Papers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page catalogs the conference presentations and workshop materials listed in the awesome-frida repository under the **Talks & Papers** section. These resources document Frida's public introduction, core architecture, and use in cross-platform reverse engineering, as presented at security and open-source conferences between 2015 and 2017.

For community discussion platforms and informal learning resources, see [Community](#2.6). For video demonstrations and blog-post walkthroughs, see [Videos and Blog Posts](#2.5).

---

## Overview

The talks and papers listed in the repository were primarily authored by Ole Avr (`@oleavr`), Frida's primary author, and cover the tool's philosophy, internals, and practical application. Three of the entries link to local PDF files committed directly in the repository root, while others link to external slide hosts and video recordings.

Sources: [README.md:63-82]()

---

## Catalog

| Year | Venue | Title | Author(s) | Formats Available |
|------|-------|-------|-----------|-------------------|
| 2015 | OSDC 2015 | Putting the open back into closed software | @oleavr | PDF · Recording |
| 2015 | OSDC 2015 | The engineering behind the reverse engineering | @oleavr | PDF · Recording |
| 2015 | NLUUG 2015 | Frida: Putting the open back into closed software | @oleavr | Slides · Demos · Recording |
| 2015 | ZeroNights 2015 | Cross-platform reversing with Frida | @oleavr | PDF · Demos |
| 2016 | r2con 2016 | r2frida | — | PDF · Recording |
| 2017 | RMLL 2017 | Unlocking secrets of proprietary software | @oleavr | Slides · Recording |

Sources: [README.md:66-82]()

---

## Entry Details

### OSDC 2015 — Putting the open back into closed software

- **File:** `osdc-2015-putting-the-open-back-into-closed-software.pdf` (committed in the repository root)
- **Topic:** Introduces Frida as a tool for re-opening closed, proprietary native applications to inspection and modification via JavaScript injection.
- **Recording:** Available on YouTube.

Sources: [README.md:66-68]()

---

### OSDC 2015 — The engineering behind the reverse engineering

- **File:** `osdc-2015-the-engineering-behind-the-reverse-engineering.pdf` (committed in the repository root)
- **Topic:** Covers the internal engineering decisions that make Frida's agent injection and JavaScript bridge work across operating systems.
- **Recording:** Available on YouTube.

Sources: [README.md:69-71]()

---

### NLUUG 2015 — Frida: Putting the open back into closed software

- **Slides:** Hosted on slides.com.
- **Demos:** Located in the `frida/frida-presentations` GitHub repository under the `NLUUG2015/` subdirectory.
- **Topic:** Expanded version of the OSDC 2015 talk, delivered to a Dutch Unix user group audience. Includes live demonstration materials.
- **Recording:** Available on YouTube.

Sources: [README.md:72-76]()

---

### ZeroNights 2015 — Cross-platform reversing with Frida

- **File:** `zeronights-2015-cross-platform-reversing-with-frida.pdf` (committed in the repository root)
- **Demos:** Located in the `frida/frida-presentations` GitHub repository under the `ZeroNights2015/` subdirectory.
- **Topic:** Workshop-style presentation demonstrating Frida's cross-platform capabilities (iOS, Android, Windows, macOS, Linux) for reverse engineering.
- **Venue:** ZeroNights 2015 security conference, workshops track.

Sources: [README.md:77-80]()

---

### r2con 2016 — r2frida

- **File:** PDF hosted in the `radareorg/r2con` GitHub repository under `2016/talks/08-r2frida/r2frida.pdf`.
- **Topic:** Introduces `r2frida`, the integration between the Radare2 disassembler and Frida. Demonstrates how static analysis (r2) and dynamic instrumentation (Frida) can be combined in a single workflow.
- **Recording:** Available on YouTube.
- **Related tool:** `r2frida` is also documented in [Projects and Scripts](#2.2) and [Powered by Frida](#2.3).

Sources: [README.md:81]()

---

### RMLL 2017 — Unlocking secrets of proprietary software

- **Slides:** Hosted on slides.com under `frida-rmll-2017`.
- **Topic:** Demonstrates Frida's use in extracting secrets and understanding behavior from closed-source software, presented at the Rencontres Mondiales du Logiciel Libre.
- **Author:** @oleavr
- **Recording:** Hosted on the RMLL UbiCast platform.

Sources: [README.md:82]()

---

## Resource Format Map

The following diagram maps each talk to its associated artifacts, including files committed in this repository.

**Diagram: Talk Artifacts and Linked Resources**

```mermaid
graph TD
    subgraph "Repository Root Files"
        PDF1["osdc-2015-putting-the-open-back-into-closed-software.pdf"]
        PDF2["osdc-2015-the-engineering-behind-the-reverse-engineering.pdf"]
        PDF3["zeronights-2015-cross-platform-reversing-with-frida.pdf"]
    end

    subgraph "External Demo Repos"
        NLUUGDEMOS["frida/frida-presentations/NLUUG2015/"]
        ZN2015DEMOS["frida/frida-presentations/ZeroNights2015/"]
        R2CON["radareorg/r2con/2016/talks/08-r2frida/r2frida.pdf"]
    end

    OSDC1["OSDC 2015\nPutting the open back\ninto closed software"] --> PDF1
    OSDC2["OSDC 2015\nThe engineering behind\nthe reverse engineering"] --> PDF2
    NLUUG["NLUUG 2015\nFrida: Putting the open back\ninto closed software"] --> NLUUGDEMOS
    ZN["ZeroNights 2015\nCross-platform reversing\nwith Frida"] --> PDF3
    ZN --> ZN2015DEMOS
    R2CON_TALK["r2con 2016\nr2frida"] --> R2CON
    RMLL["RMLL 2017\nUnlocking secrets of\nproprietary software"] --> RMLLSLIDES["slides.com/oleavr/frida-rmll-2017"]
```

Sources: [README.md:66-82]()

---

## Topic Coverage by Talk

**Diagram: Talk Topics Mapped to Frida Subsystems**

```mermaid
graph LR
    subgraph "Topics Covered"
        INJECT["JavaScript Injection\ninto Native Processes"]
        XPLAT["Cross-Platform\nReversing"]
        INTERNALS["Frida Agent\nInternals"]
        R2INT["r2frida Integration\n(r2 + Frida)"]
        PROPSOFT["Proprietary Software\nAnalysis"]
    end

    OSDC1T["OSDC 2015\nPutting the open back..."] --> INJECT
    OSDC1T --> PROPSOFT
    OSDC2T["OSDC 2015\nEngineering behind..."] --> INTERNALS
    NLUUGT["NLUUG 2015"] --> INJECT
    NLUUGT --> INTERNALS
    ZNT["ZeroNights 2015"] --> XPLAT
    ZNT --> INJECT
    R2CONT["r2con 2016"] --> R2INT
    RMLLT["RMLL 2017"] --> PROPSOFT
    RMLLT --> INJECT
```

Sources: [README.md:63-82]()

---

## Chronological Summary

```mermaid
timeline
    title "Frida Conference Talks Timeline"
    2015 : "OSDC 2015 — Putting the open back into closed software"
         : "OSDC 2015 — The engineering behind the reverse engineering"
         : "NLUUG 2015 — Frida: Putting the open back into closed software"
         : "ZeroNights 2015 — Cross-platform reversing with Frida"
    2016 : "r2con 2016 — r2frida"
    2017 : "RMLL 2017 — Unlocking secrets of proprietary software"
```

Sources: [README.md:66-82]()

---

## Notes on Repository-Committed PDFs

Three PDF files are committed directly to the repository root rather than linked to an external host. These are:

- `osdc-2015-putting-the-open-back-into-closed-software.pdf`
- `osdc-2015-the-engineering-behind-the-reverse-engineering.pdf`
- `zeronights-2015-cross-platform-reversing-with-frida.pdf`

This makes them available offline alongside the list itself. All other slides and recordings link out to external services (YouTube, slides.com, UbiCast, GitHub).

Sources: [README.md:68](), [README.md:71](), [README.md:79]()

---

# Page: Videos and Blog Posts

# Videos and Blog Posts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page catalogs the video demonstrations and written blog post resources listed in the `awesome-frida` repository. These materials cover practical Frida usage: reverse engineering walkthroughs, instrumentation tutorials, platform-specific guides, and anti-instrumentation detection research.

For conference talks and academic papers, see the [Talks and Papers](#2.4) page. For the community platforms where scripts and guides are shared interactively, see [Community](#2.6).

---

## Videos

The videos listed in [README.md:113-121]() are short demonstrations that show Frida applied to real applications and platforms. Most are tutorial-style screen recordings.

| Title | Focus Area | Platform |
|---|---|---|
| Frida vs Spotify | Reverse engineering a commercial app | Desktop |
| CryptoShark Demo | Self-optimizing code tracer (`frida/cryptoshark`) | Cross-platform |
| Frida Memory Hacking — Angry Birds | Live memory manipulation via Frida | iOS |
| Frida Memory Hacking — Windows Live Messenger | Live memory manipulation via Frida | Windows |
| Frida Intro @ NowSecure | General Frida introduction (by `oleavr`) | General |
| ~~Lobotomy — Frida Demo~~ | *(Deprecated — link no longer valid)* | Android |
| Install SSL CA via ManagedConfiguration Tracing | SSL certificate management using tracing | Mobile |

> The Lobotomy demo entry is struck through in the source. The `Lobotomy` project itself has been superseded; see [README.md:91]() for the current fork reference.

---

**Diagram: Videos Mapped to Tools and Frida Features**

```mermaid
graph LR
    subgraph "Videos (README.md lines 113-121)"
        V1["Frida vs Spotify"]
        V2["CryptoShark Demo"]
        V3["Memory Hacking - Angry Birds"]
        V4["Memory Hacking - Win Live Messenger"]
        V5["Frida Intro @ NowSecure"]
        V6["SSL CA via ManagedConfiguration"]
    end

    subgraph "Frida Features / Tools Demonstrated"
        F1["JavaScript injection\ninto native processes"]
        F2["frida/cryptoshark\n(dynamic recompilation tracer)"]
        F3["Memory read/write API\n(iOS process)"]
        F4["Memory read/write API\n(Windows process)"]
        F5["frida-server\nfrida-compile / agent setup"]
        F6["API tracing\nManagedConfiguration hooks"]
    end

    V1 --> F1
    V2 --> F2
    V3 --> F3
    V4 --> F4
    V5 --> F5
    V6 --> F6
```

Sources: [README.md:111-121]()

---

## Blog Posts

The blog posts listed in [README.md:124-135]() span a range of topics from beginner instrumentation guides to advanced security research. They can be grouped into four broad categories.

### Instrumentation Basics and Tutorials

| Title | Author / Source | Key Topic |
|---|---|---|
| Build a debugger in 5 minutes | `oleavr` (Medium) | Building a minimal debugger using Frida APIs |
| Reverse Engineering with Javascript | NowSecure | General Frida scripting introduction |
| iOS 9 Reverse Engineering with Javascript | NowSecure | iOS-specific instrumentation walkthrough |
| iOS Instrumentation without Jailbreak | NowSecure | Injecting into iOS apps on non-jailbroken devices |
| Introduction to Fridump | Pentestcorner | Using `Fridump` (`Nightbringer21/fridump`) for memory dumps |

### Android Walkthroughs

| Title | Author / Source | Key Topic |
|---|---|---|
| Hacking Android Apps with Frida (Parts 1–3) | codemetrix.net | Multi-part Android hooking series, includes crackme challenge |
| OWASP iOS Crackme Tutorial: Solved with Frida | NowSecure | Solving an OWASP challenge using Frida scripting |

### Anti-Instrumentation Detection

| Title | Author | Key Topic |
|---|---|---|
| Anti-instrumentation Techniques — I Know You're There, Frida | `poxyran` | Detecting Frida from the app side |
| The Jiu-Jitsu of Detecting Frida | Bernhard Mueller (vantagepoint.sg) | Runtime detection and evasion of Frida injection |

### Advanced Security Research

| Title | Author / Source | Venue / Date | Key Topic |
|---|---|---|---|
| Reversing the Root: Identifying Exploited Vulnerabilities in 0-days | Maddie Stone (Google Project Zero) | Black Hat USA 2020 | Using dynamic binary instrumentation for 0-day root cause analysis |
| Zooming in on Zero-click Exploits | Natalie Silvanovich (Google Project Zero) | January 2022 | Zero-click exploit analysis using instrumentation techniques |
| Malware Analysis with Dynamic Binary Instrumentation Frameworks | BlackBerry | April 2021 | Applying Frida and DBI tooling to malware analysis workflows |

---

**Diagram: Blog Post Categories and Related Code Entities**

```mermaid
graph TD
    subgraph "Blog Posts (README.md lines 124-135)"
        B1["Build a debugger in 5 minutes\noleavr"]
        B2["Reverse Engineering\nwith Javascript - NowSecure"]
        B3["iOS 9 Reverse Engineering\nwith Javascript - NowSecure"]
        B4["iOS Instrumentation\nwithout Jailbreak - NowSecure"]
        B5["Introduction to Fridump\npentestcorner"]
        B6["Hacking Android Apps\nwith Frida parts 1-3"]
        B7["OWASP iOS Crackme\nSolved with Frida"]
        B8["Detecting Frida\npoxyran + Mueller"]
        B9["Reversing the Root\nMaddie Stone - BH2020"]
        B10["Zero-click Exploits\nNatalie Silvanovich - GPZ 2022"]
        B11["Malware Analysis with DBI\nBlackBerry 2021"]
    end

    subgraph "Relevant Tools and Repos"
        T1["Frida Debugger APIs\n(Interceptor, DebugSymbol)"]
        T2["frida-compile\nfrida-trace"]
        T3["ios-inject-custom\nfrida-screenshot"]
        T4["Nightbringer21/fridump"]
        T5["frida-android-hooks\nFridaAndroidTracer"]
        T6["Anti-detection techniques\n(process scanning, port checks)"]
        T7["DBI frameworks\n(frida-server on target)"]
    end

    B1 --> T1
    B2 --> T2
    B3 --> T3
    B4 --> T3
    B5 --> T4
    B6 --> T5
    B7 --> T3
    B8 --> T6
    B9 --> T7
    B10 --> T7
    B11 --> T7
```

Sources: [README.md:122-135]()

---

## Coverage Summary

The combined video and blog post catalog covers the following platform and topic areas:

| Category | Platforms Covered | Representative Resources |
|---|---|---|
| Memory manipulation demos | iOS, Windows | Angry Birds video, Windows Live Messenger video |
| iOS instrumentation | iOS | NowSecure blog series, OWASP crackme post |
| Android instrumentation | Android | Hacking Android Apps parts 1–3, `frida-android-hooks` guides |
| Tool introductions | Cross-platform | Fridump intro, CryptoShark demo, NowSecure intro video |
| Anti-detection / evasion | Mobile (general) | `poxyran` and Bernhard Mueller detection posts |
| Advanced security research | Cross-platform | Google Project Zero posts, BlackBerry malware analysis post |

Sources: [README.md:111-135]()

---

# Page: Community

# Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page documents the community platforms listed in the `awesome-frida` repository where Frida users can ask questions, share instrumentation scripts, and follow project news. These are external venues — not part of the repository itself. For information on contributing to the repository, see [Contributing](#3).

---

## Overview

The community resources are listed under the `#community` anchor in [README.md:138-145](). Five platforms are catalogued, each serving a distinct purpose in the Frida user ecosystem.

| Platform | Handle / Tag | Primary Use |
|---|---|---|
| Stack Overflow | tag: `frida` | Q&A, troubleshooting |
| Twitter | `@fridadotre` | Official project news and updates |
| Twitter | `@oleavr` | Updates from Frida's primary author |
| Reddit | `r/frida` | Discussion, news, community posts |
| Frida CodeShare | `codeshare.frida.re` | Sharing reusable Frida scripts and recipes |

---

## Platform Details

### Stack Overflow

Questions tagged `frida` on Stack Overflow cover topics such as script injection errors, API usage, platform-specific hooking behaviour, and integration with tools like `objection` and `r2frida`. This is the primary channel for structured technical Q&A.

Referenced in [README.md:141]().

---

### Twitter

Two Twitter accounts are listed:

- **`@fridadotre`** — the official Frida project account; follows announcements, releases, and ecosystem news.
- **`@oleavr`** — the personal account of Ole André Vadla Ravnås, the primary author of Frida; posts implementation details, new features, and research directions.

Referenced in [README.md:142-143]().

---

### Reddit — `r/frida`

The `r/frida` subreddit serves as a general discussion forum for the Frida community. Topics include tooling, scripting techniques, mobile reverse engineering, and links to blog posts and talks. It complements Stack Overflow by allowing broader, less structured discussion.

Referenced in [README.md:144]().

---

### Frida CodeShare

Frida CodeShare (`codeshare.frida.re`) is a dedicated snippet-sharing platform for Frida scripts. Users publish reusable instrumentation code — hooks, tracers, helpers — that can be invoked directly with the `frida` CLI using a `codeshare:` URI scheme.

For example, a script published on CodeShare can be run without downloading it manually. This makes CodeShare the primary discovery surface for reusable script recipes, complementing the script repositories listed under [Projects and Scripts](#2.2).

Referenced in [README.md:145]().

---

## Community Platform Map

The following diagram maps each community platform to the specific handle or tag identifier that appears in [README.md:138-145]().

**Diagram: Community Platforms and Their Identifiers**

```mermaid
graph TD
    README["README.md\n#community section"]

    README --> SO["StackOverflow\ntag: frida"]
    README --> TW1["Twitter\n@fridadotre"]
    README --> TW2["Twitter\n@oleavr"]
    README --> RD["Reddit\nr/frida"]
    README --> CS["Frida CodeShare\ncodeshare.frida.re"]

    SO -->|"Q&A and troubleshooting"| USECASE_QA["Structured Q&A"]
    TW1 -->|"release announcements"| USECASE_NEWS["Project news"]
    TW2 -->|"author updates"| USECASE_NEWS
    RD -->|"open discussion"| USECASE_DISC["Community discussion"]
    CS -->|"script discovery and sharing"| USECASE_SCRIPTS["Reusable script recipes"]
```

Sources: [README.md:138-145]()

---

## Relationship to Other Resource Categories

CodeShare occupies a unique position: it bridges the Community section and the Projects/Scripts section. Scripts shared on CodeShare are community-authored instrumentation code, conceptually similar to the repositories listed in [Projects and Scripts](#2.2), but hosted on a centralised platform rather than GitHub.

**Diagram: CodeShare's Position in the Resource Taxonomy**

```mermaid
graph LR
    subgraph "README.md Sections"
        SEC_PROJ["#projects\nScript repositories\n(GitHub-hosted)"]
        SEC_COMM["#community\ncodeshare.frida.re"]
        SEC_LIB["#libraries\nReusable modules"]
    end

    SEC_PROJ -->|"community-authored scripts\nhosted externally"| SEC_COMM
    SEC_LIB -->|"scripts may consume\nlibrary helpers"| SEC_COMM

    SEC_COMM --> CODESHARE["codeshare.frida.re\nfridacodeshare URI scheme"]
    CODESHARE -->|"consumed by"| FRIDA_CLI["frida CLI\ncodeshare: URI"]
```

Sources: [README.md:45-61](), [README.md:138-145]()

---

## Summary

| Platform | Identifier in README | Nature |
|---|---|---|
| Stack Overflow | `stackoverflow.com/questions/tagged/frida` | Structured Q&A |
| Twitter (project) | `@fridadotre` | Official announcements |
| Twitter (author) | `@oleavr` | Author-level updates |
| Reddit | `r/frida` | Open forum |
| Frida CodeShare | `codeshare.frida.re` | Script sharing platform |

Sources: [README.md:138-145]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page covers the process for submitting additions and improvements to the `awesome-frida` repository. It explains the pull request workflow, formatting rules, placement conventions, and deprecation criteria sourced from [CONTRIBUTING.md]() and the `Contributions` section of [README.md](). For information about the content structure of the list itself, see the [Resource Catalog](#2). For license terms governing contributions, see [License](#4).

---

## Overview

The `awesome-frida` list is maintained via GitHub pull requests. Contributions are reviewed against a defined set of formatting and quality guidelines before merging. The primary file being edited in any contribution is `README.md`.

**Contribution Diagram: Files and Workflow**

```mermaid
flowchart TD
    CONTRIB["Contributor"]
    GH["GitHub Account\n(required)"]
    PR["Pull Request\nagainst README.md"]
    REVIEW["Maintainer Review"]
    MERGE["Merged into README.md"]
    AMEND["Amend / Update PR"]

    CONTRIB --> GH
    GH --> PR
    PR --> REVIEW
    REVIEW -->|"approved"| MERGE
    REVIEW -->|"changes requested"| AMEND
    AMEND --> REVIEW
```

Sources: [CONTRIBUTING.md:36-51]()

---

## Submitting a Pull Request

The step-by-step process for adding an entry, as described in `CONTRIBUTING.md`:

| Step | Action |
|------|--------|
| 1 | Go to the repository on GitHub |
| 2 | Open `README.md` |
| 3 | Click the edit (pencil) icon to open the in-browser editor |
| 4 | Make your changes following the formatting guidelines below |
| 5 | Click **"Propose file change"** with a clear description of the reason |
| 6 | Submit the pull request |

Alternatively, contact the maintainer directly at `@insitusec` on Twitter.

> **One pull request per suggestion.** Do not bundle multiple unrelated additions into a single PR.

Sources: [CONTRIBUTING.md:36-46](), [README.md:153]()

---

## Formatting Requirements

All entries added to `README.md` must conform to the following rules defined in `CONTRIBUTING.md`:

| Requirement | Detail |
|-------------|--------|
| **Link format** | `[List Name](link)` — name in Title Case, followed by ` - ` and a short description |
| **Title casing** | Use [AP-style title casing](http://titlecapitalization.com) |
| **Placement** | Append to the bottom of the relevant existing category section |
| **Description** | Must be succinct and accurate |
| **No duplicates** | Search existing entries before submitting |
| **Spelling/grammar** | Proofread before submitting |
| **Trailing whitespace** | Editor must strip trailing whitespace |
| **Commit message** | Must include a link to the repository being added |
| **PR title** | Must be descriptive |

**Example of a correctly formatted entry** (as used throughout `README.md`):

```
* [frida-push](https://github.com/AndroidTamer/frida-push) - Automatically `adb push` the correct frida-server matching your current frida installation.
```

Sources: [CONTRIBUTING.md:14-27](), [README.md:42]()

---

## Placement Rules

New entries go at the **bottom of the relevant category** in `README.md`. The category anchors defined in `README.md` are:

```mermaid
graph LR
    README["README.md"]

    README --> A1["&lt;a name=libraries /&gt;\n## Libraries"]
    README --> A2["&lt;a name=projects /&gt;\n## Projects"]
    README --> A3["&lt;a name=talks-and-papers /&gt;\n## Talks &amp; Papers"]
    README --> A4["&lt;a name=frida-powered-by /&gt;\n## Powered by Frida"]
    README --> A5["&lt;a name=videos /&gt;\n## Videos"]
    README --> A6["&lt;a name=blogs /&gt;\n## Blog posts"]
    README --> A7["&lt;a name=community /&gt;\n## Community"]
    README --> A8["&lt;a name=contributions /&gt;\n## Contributions"]
```

New categories are acceptable if the existing taxonomy does not fit. If proposing a new category, include it in the PR description with a justification.

Sources: [README.md:16-24](), [README.md:26-161](), [CONTRIBUTING.md:22]()

---

## Deprecation Criteria

The `Contributions` section of `README.md` defines when an existing entry should be flagged for deprecation or removal:

| Criterion | Description |
|-----------|-------------|
| **Explicit abandonment** | Repository owner has stated the project is no longer maintained |
| **Inactivity** | No commits for 2–3 years |

Deprecated entries in the current list are struck through using `~~` Markdown syntax rather than removed outright. For example:

```
* ~~[Lobotomy](https://github.com/LifeForm-Labs/lobotomy)~~[Lobotomy Fork](...) - Android Reverse Engineering Framework
```

Sources: [README.md:155-160](), [README.md:91](), [README.md:119]()

---

## Updating a Pull Request

If a maintainer requests changes to a submitted PR (e.g., for formatting or guideline violations), the contributor must amend the existing PR rather than open a new one. The `CONTRIBUTING.md` links to an external guide on amending commits for this purpose.

**Common reasons a PR may be sent back:**

- Spelling or grammar errors
- Incorrect link format (missing ` - ` separator, wrong casing)
- Entry placed in the wrong category
- Entry is a duplicate of an existing listing
- Commit message does not contain a link to the added repository

Sources: [CONTRIBUTING.md:47-51]()

---

## Contributor Code of Conduct

Participation in this project requires agreement to the Contributor Code of Conduct. The `CONTRIBUTING.md` file references a `code-of-conduct.md` file at the root of the repository.

> "Please note that this project is released with a Contributor Code of Conduct. By participating in this project you agree to abide by its terms."

Sources: [CONTRIBUTING.md:1-3]()

---

## Contribution Flow Summary

```mermaid
flowchart TD
    START["Have a resource to add?"]
    SEARCH["Search README.md\nfor duplicates"]
    DUPLICATE{"Duplicate\nfound?"}
    STOP["Do not submit"]
    FORMAT["Format entry:\n[Name](link) - description\nTitle Case, AP style"]
    CATEGORY{"Existing\ncategory fits?"}
    NEWCAT["Propose new category\nin PR description"]
    PLACE["Append to bottom\nof category in README.md"]
    COMMIT["Write commit message\nincluding repo link"]
    PR["Open Pull Request\nwith descriptive title"]
    REVIEW["Maintainer reviews\nagainst CONTRIBUTING.md"]
    OK{"Approved?"}
    AMEND["Amend PR\nper feedback"]
    MERGE["Merged into README.md"]

    START --> SEARCH
    SEARCH --> DUPLICATE
    DUPLICATE -->|"yes"| STOP
    DUPLICATE -->|"no"| FORMAT
    FORMAT --> CATEGORY
    CATEGORY -->|"yes"| PLACE
    CATEGORY -->|"no"| NEWCAT
    NEWCAT --> PLACE
    PLACE --> COMMIT
    COMMIT --> PR
    PR --> REVIEW
    REVIEW --> OK
    OK -->|"yes"| MERGE
    OK -->|"no"| AMEND
    AMEND --> PR
```

Sources: [CONTRIBUTING.md:14-51](), [README.md:150-160]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page describes the license that governs the `dweinstein/awesome-frida` repository — specifically, what rights users and contributors have with respect to the repository's contents. For information about contributing content to the repository, see [Contributing](#3). For an overview of what the repository contains, see [Overview](#1).

---

## License Applied

The repository is dedicated to the **public domain** under the **CC0 1.0 Universal** license.

| Property | Value |
|---|---|
| License name | CC0 1.0 Universal |
| SPDX identifier | `CC0-1.0` |
| License file | `LICENSE` |
| Effect | No rights reserved |
| Commercial use | Permitted |
| Attribution required | No |
| Modification permitted | Yes |
| Redistribution permitted | Yes |

The full text of the license is located at [LICENSE:1-117]().

---

## What CC0 Means

CC0 is a public domain dedication tool created by Creative Commons. By applying CC0, the repository author (the "Affirmer") waives all copyright and related rights in the work, to the maximum extent permitted by law, in all territories worldwide, for any purpose.

**Diagram: CC0 Rights Structure**

```mermaid
graph TD
    AFFIRMER["Affirmer\n(repository author)"]
    WAIVER["Waiver\n(Section 2 of LICENSE)"]
    FALLBACK["Public License Fallback\n(Section 3 of LICENSE)"]
    PUBLIC["Any Member of the Public"]

    AFFIRMER -->|"applies CC0 via"| WAIVER
    WAIVER -->|"grants unrestricted use to"| PUBLIC
    WAIVER -->|"if legally invalid, replaced by"| FALLBACK
    FALLBACK -->|"grants royalty-free license to"| PUBLIC
```

Sources: [LICENSE:56-70](), [LICENSE:72-91]()

---

## Sections of the LICENSE File

The `LICENSE` file is structured into four numbered sections plus a statement of purpose.

| Section | Lines | Summary |
|---|---|---|
| Statement of Purpose | [LICENSE:3-19]() | Explains the motivation for dedicating the work to the commons |
| 1. Copyright and Related Rights | [LICENSE:29-54]() | Defines what rights are covered (reproduction, adaptation, distribution, moral rights, database rights, etc.) |
| 2. Waiver | [LICENSE:56-70]() | The affirmer permanently waives all covered rights, worldwide, for any duration, for any purpose |
| 3. Public License Fallback | [LICENSE:72-91]() | If any part of the waiver is legally invalid, a royalty-free, irrevocable license is granted in its place |
| 4. Limitations and Disclaimers | [LICENSE:93-113]() | Trademark and patent rights are **not** waived; work is provided as-is with no warranties |

---

## Diagram: LICENSE File Structure

**Diagram: Sections and Key Constructs in `LICENSE`**

```mermaid
graph LR
    LF["LICENSE file"]

    SOP["Statement of Purpose\nlines 3-19"]
    S1["Section 1: Copyright and Related Rights\nlines 29-54"]
    S2["Section 2: Waiver\nlines 56-70"]
    S3["Section 3: Public License Fallback\nlines 72-91"]
    S4["Section 4: Limitations and Disclaimers\nlines 93-113"]

    LF --> SOP
    LF --> S1
    LF --> S2
    LF --> S3
    LF --> S4

    S2 -->|"covers"| R1["Reproduction rights"]
    S2 -->|"covers"| R2["Adaptation rights"]
    S2 -->|"covers"| R3["Distribution rights"]
    S2 -->|"covers"| R4["Commercial use"]
    S2 -->|"covers"| R5["Database rights"]

    S4 -->|"explicitly excludes"| E1["Trademark rights"]
    S4 -->|"explicitly excludes"| E2["Patent rights"]
    S4 -->|"includes"| D1["As-is disclaimer\n(no warranties)"]
```

Sources: [LICENSE:1-117]()

---

## Practical Implications

### For Users

- The curated list (`README.md`) and all repository metadata may be used, copied, modified, or redistributed freely.
- No attribution to the original author is legally required.
- Commercial use is explicitly permitted [LICENSE:14-15]().

### For Contributors

- By submitting a pull request, contributors implicitly allow their additions to be covered under the same CC0 terms.
- No contributor retains special rights over content merged into the repository.
- See [Contributing](#3) for the mechanics of the pull request process.

### Limitations

Two categories of rights are **not** affected by CC0:

1. **Trademark and patent rights** held by the Affirmer — explicitly excluded at [LICENSE:95-96]().
2. **Third-party rights** — the Affirmer makes no guarantee that the work is free of third-party claims [LICENSE:105-109]().

> The work is offered as-is with no warranties of any kind, including fitness for a particular purpose or absence of errors. [LICENSE:98-103]()

---

## Reference

The canonical specification for CC0 1.0 Universal is maintained by Creative Commons. The full license text as applied to this repository is at [LICENSE:1-117]().