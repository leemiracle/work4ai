<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/craft-launcher · page 2 Core Library (artcraft-launcher-core) · fetched 2026-11-16 -->

# Core Library (artcraft-launcher-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [crates/core/src/distro.rs](crates/core/src/distro.rs)
- [crates/core/src/lib.rs](crates/core/src/lib.rs)
- [crates/core/src/platform.rs](crates/core/src/platform.rs)
- [crates/core/src/protocol.rs](crates/core/src/protocol.rs)
- [crates/ui-egui/src/model.rs](crates/ui-egui/src/model.rs)
- [packaging/linux/package.sh](packaging/linux/package.sh)

</details>



The `artcraft-launcher-core` crate serves as the pure data and domain logic foundation for the ArtCraft Launcher ecosystem [crates/core/src/lib.rs:1-6](). Because it contains zero I/O operations, networking stacks, or OS-specific system calls, it compiles seamlessly to WebAssembly (`wasm32-unknown-unknown`) and is shared unchanged between the desktop client, the web application, and the test suites [crates/core/src/lib.rs:1-6](). 

The core library manages the application catalog, parses GitHub and feed release metadata, calculates platform-specific asset matches, and defines the message protocol used by the user interface to communicate with backends [crates/core/src/lib.rs:1-23]().

```mermaid
graph TD
    subg1 ["Domain Layer (artcraft-launcher-core)"]
    Protocol["protocol.rs (Command / Event)"] --> CoreLib["lib.rs (Pure Data & Logic)"]
    Catalog["catalog.rs & details.rs (App Suite)"] --> CoreLib
    Platform["platform.rs & distro.rs (Os / Arch / Kinds)"] --> CoreLib
    Release["release.rs & feed.rs (Metadata)"] --> CoreLib

    CoreLib --> UI["artcraft-launcher-ui-egui"]
    CoreLib --> Native["artcraft-launcher-native"]
    CoreLib --> Web["artcraft-launcher-web"]

    title "Core Library Domain Topology"
```
**Sources:** `crates/core/src/lib.rs:1-24()`, `crates/core/src/protocol.rs:1-54()`

---

## 2.1. Backend Protocol: Commands, Events, and Models

The core library defines the messaging contract that decouples the user interface from backend execution engines (such as the local desktop worker or the web-tier client). This protocol is structured around asynchronous command dispatch and event draining, ensuring that heavy operations never block the user interface render frame [crates/core/src/protocol.rs:1-5]().

For detailed information on `Command` and `Event` enumerations, the `Backend` trait contract, job phases, status models, and how the `artcraft-launcher-ui-egui` crate maps these structures via `AppEntry`, see [Backend Protocol: Commands, Events, Models](#2.1).

**Sources:** `crates/core/src/protocol.rs:1-203()`, `crates/ui-egui/src/model.rs:1-73()`

---

## 2.2. App Catalog & Release Metadata

ArtCraft Launcher manages a curated suite of applications (the Craft App Suite). The core crate holds definitions for these applications, their groupings, descriptive metadata, and release feeds [crates/core/src/lib.rs:9-18](). It parses raw release payloads from both GitHub repositories and the centralized ArtCraft API feed, applying robust version-parsing helpers and time utilities [crates/core/src/lib.rs:9-18]().

For detailed specifications on app suite definitions, release payload deserialization, and metadata parsing helpers, see [App Catalog & Release Metadata](#2.2).

**Sources:** `crates/core/src/lib.rs:9-18()`, `crates/core/src/catalog.rs:1-50()`

---

## 2.3. Platform & Asset Selection

Determining which installation asset matches a user's machine involves evaluating the target operating system, CPU architecture, preferred package formats, and distro-specific family identifiers [crates/core/src/platform.rs:1-101](). The core library provides robust parsing for release asset naming conventions (`<stem>-<version>-<os>-<arch>[-portable].<ext>`) and fallback token rules [crates/core/src/platform.rs:1-155]().

```mermaid
graph TD
    TargetPlatform["Platform::current()"] --> OSCheck["Os (Windows, MacOs, Linux, FreeBsd)"]
    TargetPlatform --> ArchCheck["Arch (X64, X86, Arm64, Riscv64)"]
    OSCheck --> DistroCheck["distro::native_package()"]
    DistroCheck --> PackageKind["PackageKind (Msi, AppImage, Deb, Rpm, TarGz)"]
    PackageKind --> AssetMatcher["platform::pick_asset()"]

    title "Platform and Asset Resolution Pipeline"
```
**Sources:** `crates/core/src/platform.rs:1-175()`, `crates/core/src/distro.rs:1-60()`

For detailed logic regarding architecture mapping, package format preferences, asset name parsing, and Linux `os-release` file evaluation, see [Platform & Asset Selection](#2.3).

---

