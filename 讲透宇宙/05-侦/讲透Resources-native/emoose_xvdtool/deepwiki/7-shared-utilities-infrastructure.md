<!-- source: DeepWiki mcp.deepwiki.com · repo emoose/xvdtool · page 7 Shared Utilities & Infrastructure · fetched 2026-11-16 -->

# Shared Utilities & Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibXboxOne/Shared.cs](LibXboxOne/Shared.cs)

</details>



## Purpose & Scope

The Shared Utilities & Infrastructure layer provides cross-cutting helper functions, native OS interop bindings, streaming I/O wrappers, the automated test suite, and continuous integration workflows for `xvdtool`. These components unify binary manipulation, cryptographic testing, and build automation across the `LibXboxOne` core library and command-line interfaces.

For deeper technical specifications, see the child pages below:
- **[Shared Helpers](#7.1)** — Byte-struct marshalling, binary stream helpers, hex utilities, and path management in `LibXboxOne/Shared.cs`.
- **[Test Suite](#7.2)** — xUnit project structure, `ResourcesProvider`, and verification tests for `XvdFile`, `XbfsFile`, `AesXts`, and `HashUtils`.
- **[CI/CD & Release](#7.3)** — GitHub Actions build pipelines, GitVersion integration, release publishing, and repository configuration files.

---

```mermaid
graph TD
    sub:Infrastructure["Infrastructure & Utilities Layer"]
    sub:Shared["Shared Helpers LibXboxOne/Shared.cs"]
    sub:Test["Test Suite xUnit Project"]
    sub:CI["CI/CD GitHub Actions build.yml"]

    sub:Infrastructure --> sub:Shared
    sub:Infrastructure --> sub:Test
    sub:Infrastructure --> sub:CI

    sub:Shared -->|"Provides Natives & IO"| Code1["LibXboxOne.Natives & LibXboxOne.IO"]
    sub:Test -->|"Verifies Engines"| Code2["LibXboxOne.Tests"]
    sub:CI -->|"Automates Build"| Code3["GitVersion & dotnet publish"]

    click sub:Shared href "#7.1"
    click sub:Test href "#7.2"
    click sub:CI href "#7.3"
```
*Sources: [LibXboxOne/Shared.cs:1-187]()*, *[LibXboxOne/Shared.cs:9-63]()*, *[LibXboxOne/Shared.cs:65-166]()*

---

## 7.1 Shared Helpers

The core library establishes common primitives for stream management, native dynamic library bindings, and utility functions in `LibXboxOne/Shared.cs`. The `Natives` class provides P/Invoke declarations for `xsapi.dll` volume-mounting operations such as `XvdMount` and `XvdOpenAdapter` [LibXboxOne/Shared.cs:9-63](). Concurrently, the `IO` helper class wraps `BinaryReader`, `BinaryWriter`, and `Stream` to simplify sequential and random-access binary parsing, including stream reallocation helpers like `AddBytes` and `DeleteBytes` [LibXboxOne/Shared.cs:65-166]().

For detailed information on byte-struct marshalling, structure conversion templates, hex formatters, and configuration directory resolution, refer to **Shared Helpers** (Child Page).

```mermaid
graph TD
    sub:SharedHelpers["Shared Helpers Architecture"]
    sub:Natives["Native Interop Natives Class"]
    sub:IOStream["Binary Stream Helper IO Class"]
    sub:Utils["File & Hex Utilities Shared Class"]

    sub:SharedHelpers --> sub:Natives
    sub:SharedHelpers --> sub:IOStream
    sub:SharedHelpers --> sub:Utils

    sub:Natives -->|"P/Invoke xsapi.dll"| CodeNatives["LibXboxOne.Natives"]
    sub:IOStream -->|"Wraps BinaryReader & BinaryWriter"| CodeIO["LibXboxOne.IO"]
    sub:Utils -->|"Resolves Paths"| CodeShared["LibXboxOne.Shared"]
```
*Sources: [LibXboxOne/Shared.cs:9-63](), [LibXboxOne/Shared.cs:65-166](), [LibXboxOne/Shared.cs:167-187]()*

---

## 7.2 Test Suite

The verification infrastructure utilizes xUnit to validate container parsing, hash tree validation, XBFS file tables, and AES-XTS cryptographic block transforms. Test resources (such as test RSA keys, encrypted data blobs, and sample headers) are managed through a centralized `ResourcesProvider` to ensure reproducible test runs across environments.

For detailed breakdown of unit tests, cryptographic vector verification, and asset loading mechanisms, refer to **Test Suite** (Child Page).

---

## 7.3 CI/CD & Release

Automation and release workflows are governed by GitHub Actions configurations (`build.yml`), which handle multi-platform builds, dependency restoration, test execution via `dotnet test`, versioning through GitVersion, and artifact bundling. Repository hygiene is maintained via standard `.gitignore` rules and licensing files.

For complete workflow steps, artifact publishing scripts, and project settings, refer to **CI/CD & Release** (Child Page).

---

