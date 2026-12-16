<!-- source: DeepWiki mcp.deepwiki.com · repo luohoa97/cordial · page 8 Build, Packaging and Release Engineering · fetched 2026-11-16 -->

# Build, Packaging and Release Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [docs/releases/v0.14.0.md](docs/releases/v0.14.0.md)
- [docs/releases/v0.31.0.md](docs/releases/v0.31.0.md)
- [docs/releases/v0.32.0.md](docs/releases/v0.32.0.md)
- [docs/releases/v0.33.0.md](docs/releases/v0.33.0.md)
- [docs/releases/v0.34.0.md](docs/releases/v0.34.0.md)
- [packaging/appimage/build-appimage.sh](packaging/appimage/build-appimage.sh)
- [packaging/aur/cordial-git/.SRCINFO](packaging/aur/cordial-git/.SRCINFO)
- [packaging/aur/cordial-git/PKGBUILD](packaging/aur/cordial-git/PKGBUILD)
- [packaging/aur/cordial/.SRCINFO](packaging/aur/cordial/.SRCINFO)
- [packaging/aur/cordial/PKGBUILD](packaging/aur/cordial/PKGBUILD)
- [packaging/deb/build-deb.sh](packaging/deb/build-deb.sh)
- [packaging/io.github.luohoa97.Cordial.metainfo.xml](packaging/io.github.luohoa97.Cordial.metainfo.xml)
- [packaging/io.github.luohoa97.Cordial.yml](packaging/io.github.luohoa97.Cordial.yml)
- [packaging/rpm/cordial.spec](packaging/rpm/cordial.spec)
- [packaging/rpm/make-srpm.sh](packaging/rpm/make-srpm.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of how Cordial—comprising a multi-crate Rust workspace [Cargo.toml:1-11]() and a native C++ build system—is compiled, packaged across diverse Linux distribution formats, and published through automated release engineering pipelines. Cordial requires precise coordination between native compilation flags, Clang requirements for Android Bionic headers [packaging/io.github.luohoa97.Cordial.yml:61-64](), third-party git submodules [packaging/aur/cordial/.SRCINFO:47-57](), and host graphics/audio dependencies [packaging/aur/cordial/PKGBUILD:41-90]().

As a parent page, this document outlines the macro structure of Cordial's build and release architecture. For granular implementation details, refer to the following child pages:
- **Native Build System and Patches** (#8.1) — covers `native/CMakeLists.txt`, `crates/cordial-linker-sys/build.rs`, third_party submodules (`libjnivm`, `libbadcpu`, `openxr`), and patches applied to vendored code.
- **Package Formats** (#8.2) — covers the Flatpak manifest, AppImage build script, `.deb`, `.rpm`, AUR (`cordial`, `cordial-git`, `cordial-bin`), Nix, PartyDeck handlers, icons, and AppStream metainfo.
- **CI/CD Workflows and Repositories** (#8.3) — covers GitHub Actions (flatpak, release, cosign signing), test execution, apt/yum/pacman repository publishing, and release notes / changelog processes.

Sources: [Cargo.toml:1-11](), [packaging/aur/cordial/.SRCINFO:47-57](), [packaging/aur/cordial/PKGBUILD:41-90](), [packaging/io.github.luohoa97.Cordial.yml:61-64]()

---

## 8.1 Native Build System and Patches Overview

The native compilation pipeline bridges Rust and C++ through the Cargo workspace [Cargo.toml:1-11]() and native build scripts. Because the runtime hosts Roblox's official Android build via the AOSP Bionic linker, the build system must compile specialized native shims and link against vendor subtrees. 

Key architectural components include `native/CMakeLists.txt` for handling native C++ bindings, `crates/cordial-linker-sys/build.rs` for configuring FFI bindings, and vendored submodules such as `libjnivm`, `mcpelauncher-linker`, and `dynarmic` [packaging/aur/cordial/.SRCINFO:47-57](). Clang is strictly required as the compiler because GCC rejects C11 `_Atomic` constructs embedded inside Android Bionic headers [packaging/aur/cordial/PKGBUILD:95-99]().

```mermaid
graph TD
    subgraph CargoWorkspace["Cargo Workspace Cargo.toml"]
        LinkerSys["crates/cordial-linker-sys"]
        Runtime["crates/cordial-runtime"]
        Shell["crates/cordial-shell"]
    end

    subgraph NativeSystem["Native Build Engine"]
        CMakeList["native/CMakeLists.txt"]
        BuildRs["crates/cordial-linker-sys/build.rs"]
    end

    subgraph Submodules["Third Party Submodules"]
        Bionic["android_bionic"]
        Linker["mcpelauncher-linker"]
        JniVm["libjnivm"]
    end

    BuildRs --> CMakeList
    CMakeList --> Bionic
    CMakeList --> Linker
    CMakeList --> JniVm
    LinkerSys --> BuildRs
    Runtime --> LinkerSys
```
*Figure 1: Native build dependency graph linking Cargo workspace crates to CMake and AOSP submodules.*

For detailed information on CMake configurations, build script hooks, and vendored patches, see [Native Build System and Patches](#8.1).

Sources: [Cargo.toml:1-11](), [packaging/aur/cordial/.SRCINFO:47-57](), [packaging/aur/cordial/PKGBUILD:95-99](), [packaging/io.github.luohoa97.Cordial.yml:61-64]()

---

## 8.2 Package Formats Overview

Cordial targets a wide array of Linux packaging ecosystems to ensure broad availability while respecting security and sandboxing boundaries [packaging/io.github.luohoa97.Cordial.yml:10-24](). Packaging formats include a primary Flatpak manifest (`packaging/io.github.luohoa97.Cordial.yml`), an AppImage generator (`packaging/appimage/build-appimage.sh`), native Debian (`packaging/deb/build-deb.sh`) and RPM (`packaging/rpm/cordial.spec`) scripts, and Arch Linux AUR PKGBUILDs (`packaging/aur/cordial/PKGBUILD`) [packaging/aur/cordial-git/PKGBUILD]().

Each packaging format handles dynamic loading (`dlopen`) of system components like Vulkan loaders, PipeWire, Wayland, and X11 libraries differently, requiring explicit runtime dependencies or soname requirements [packaging/aur/cordial/PKGBUILD:65-78](), [packaging/rpm/cordial.spec:120-136](). Metadata files such as `packaging/io.github.luohoa97.Cordial.metainfo.xml` provide AppStream integration for software centers [packaging/io.github.luohoa97.Cordial.metainfo.xml:1-14]().

```mermaid
graph TD
    subgraph DistributionPackages["Package Formats"]
        FlatpakManifest["packaging/io.github.luohoa97.Cordial.yml"]
        RPMOverride["packaging/rpm/cordial.spec"]
        DebScript["packaging/deb/build-deb.sh"]
        AURPackage["packaging/aur/cordial/PKGBUILD"]
        AppImageScript["packaging/appimage/build-appimage.sh"]
    end

    subgraph MetadataAssets["Metadata & Icons"]
        AppStream["packaging/io.github.luohoa97.Cordial.metainfo.xml"]
        Desktop["packaging/io.github.luohoa97.Cordial.desktop"]
        Icons["packaging/icons/hicolor/"]
    end

    AppStream --> FlatpakManifest
    Desktop --> DebScript
    Icons --> DebScript
    AURPackage --> AURSrcInfo["packaging/aur/cordial/.SRCINFO"]
```
*Figure 2: Distribution packaging targets and associated metadata deployment pipelines.*

For comprehensive instructions and specifications on building Flatpaks, AppImages, deb/rpm packages, and AUR submissions, see [Package Formats](#8.2).

Sources: [packaging/aur/cordial-git/PKGBUILD](), [packaging/aur/cordial/PKGBUILD:41-90](), [packaging/deb/build-deb.sh:1-134](), [packaging/io.github.luohoa97.Cordial.metainfo.xml:1-14](), [packaging/io.github.luohoa97.Cordial.yml:10-24](), [packaging/rpm/cordial.spec:120-136]()

---

## 8.3 CI/CD Workflows and Repositories Overview

Release engineering for Cordial is heavily automated via GitHub Actions workflows. These pipelines execute rigorous test suites, compile containerized Flatpak bundles, construct AppImages, generate source RPMs, and publish packages to target distribution repositories. 

Critical steps in the release process include cryptographic artifact signing via `cosign`, tagging and changelog synchronization (`CHANGELOG.md`), and maintaining parity between git release tags and package metadata structures like `.SRCINFO` [packaging/aur/cordial/.SRCINFO:1-58]() and `PKGBUILD` [packaging/aur/cordial/PKGBUILD:34-40]().

```mermaid
graph TD
    subgraph GitHubWorkflows["CI/CD Pipelines"]
        ReleaseWorkflow[".github/workflows/release.yml"]
        FlatpakWorkflow[".github/workflows/flatpak.yml"]
        TestWorkflow[".github/workflows/test.yml"]
    end

    subgraph ArtifactPublishing["Publishing & Signing"]
        CosignSign["Cosign Signature"]
        RepoPublish["APT / YUM / Pacman Repositories"]
        ReleaseNotes["CHANGELOG.md & Release Notes"]
    end

    TestWorkflow --> ReleaseWorkflow
    FlatpakWorkflow --> ReleaseWorkflow
    ReleaseWorkflow --> CosignSign
    ReleaseWorkflow --> RepoPublish
    ReleaseWorkflow --> ReleaseNotes
```
*Figure 3: CI/CD automation flow from continuous testing to artifact signing and repository publication.*

For details on GitHub Actions jobs, repository publication protocols, and changelog maintenance, see [CI/CD Workflows and Repositories](#8.3).

Sources: [packaging/aur/cordial/.SRCINFO:1-58](), [packaging/aur/cordial/PKGBUILD:34-40]()

---

