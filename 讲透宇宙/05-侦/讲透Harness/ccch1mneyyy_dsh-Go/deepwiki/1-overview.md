<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [app/android/gradle.properties](app/android/gradle.properties)
- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/assets/skills/dsh-go-guide/en-10-settings.md](app/assets/skills/dsh-go-guide/en-10-settings.md)
- [app/assets/skills/dsh-go-guide/zh-10-settings.md](app/assets/skills/dsh-go-guide/zh-10-settings.md)
- [app/pubspec.yaml](app/pubspec.yaml)
- [docs/architecture.md](docs/architecture.md)
- [docs/assets/qr-wechat-en-dark.webp](docs/assets/qr-wechat-en-dark.webp)
- [docs/assets/qr-wechat-en-light.webp](docs/assets/qr-wechat-en-light.webp)
- [docs/assets/qr-wechat-zh-dark.webp](docs/assets/qr-wechat-zh-dark.webp)
- [docs/assets/qr-wechat-zh-light.webp](docs/assets/qr-wechat-zh-light.webp)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [docs/guide/en/10-settings.md](docs/guide/en/10-settings.md)
- [docs/guide/zh/10-settings.md](docs/guide/zh/10-settings.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)
- [site/home/dist/site-config.js](site/home/dist/site-config.js)
- [tooling/release_assets.py](tooling/release_assets.py)
- [tooling/test_release_assets.py](tooling/test_release_assets.py)

</details>



DSH Go is an unofficial Android client and remote driver for DeepSeek Harness (DSH). It enables users to execute DeepSeek Harness locally on their Android devices via a self-contained proot Linux environment, or to remotely drive a DeepSeek Harness instance running on a computer over encrypted transports. 

Sources: `README.en.md:13-14()`, `README.md:13-14()`

## Repository Topology

The `dsh-go` repository is organized into distinct subdirectories that isolate the Flutter client application, native Android integrations, Linux runtime bundle, SDKs, services, and tooling.

| Directory | Code Entity / Role | Description |
| --- | --- | --- |
| `app/` | `dsh_app` (`app/pubspec.yaml:1-5()`) | The main Flutter application containing the UI, Riverpod state management, local l10n, and Android native Kotlin host code. |
| `packages/` | `dsh_client`, `dsh_remote` (`app/pubspec.yaml:56-59()`) | Reusable Dart libraries for RPC/mux engine communication and encrypted remote host connectivity. |
| `runtime/` | `runtime/build-runtime.sh()` | Build pipeline for the rootfs Linux runtime bundle, engine patches, and boot cache utilities. |
| `services/` | Cloudflare Worker (`services/`) | Backend infrastructure code for hosted encrypted conversation sharing, release feeds, and static assets. |
| `sdk/` | `sdk/plugin-kit` (`app/pubspec.yaml:148-151()`) | Plugin development toolkit providing schemas, UI primitives, and CLI builders for custom plugins. |
| `market/` | Plugin Market (`market/`) | Index definitions, validation scripts, and risk flags for the plugin ecosystem. |
| `site/` | Static Documentation (`site/`) | Documentation site publishing artifacts and configurations (`site/home/dist/site-config.js()`). |
| `tooling/` | `tooling/release_assets.py()`, `tooling/test_release_assets.py()` | Build orchestration,APK delta generation, toolchain setup, and release asset management. |

Sources: `app/pubspec.yaml:1-163()`, `tooling/release_assets.py:39-48()`

## System Integration and Architecture

The following diagram bridges natural language functional concepts to their concrete code entities within the repository topology.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["Flutter Client App"]
        Native["Android Native Bridge"]
        Runtime["Linux proot Runtime"]
        Remote["Remote Host Connectivity"]
    end

    subgraph "Code Entity Space"
        DApp["dsh_app (`app/`)"]
        Main["MainActivity (`app/android/...`)"]
        Proc["DshProcess (`runtime/`)"]
        RemotePkg["dsh_remote (`packages/dsh_remote`)"]
    end

    UI --> DApp
    Native --> Main
    Runtime --> Proc
    Remote --> RemotePkg
```
Sources: `app/pubspec.yaml:56-65()`, `tooling/release_assets.py:39-42()`

## Child Pages Overview

For further details on building, setting up, and exploring the architectural internals of DSH Go, consult the child pages:

- [Getting Started and Build Toolchain](#1.1) — Covers setting up JDK, Flutter, and the Android SDK via `tooling/setup-toolchain.sh`, building runtime bundles, compiling APKs, and repository contribution workflows.
- [Application Architecture](#1.2) — Covers the end-to-end execution flow spanning the Flutter/Riverpod UI layer (`app.dart`), Kotlin native plugins over MethodChannels, the proot Linux guest container, and entry points (`MainActivity`).

Sources: `app/pubspec.yaml:20-24()`, `tooling/release_assets.py:2-15()`

---

