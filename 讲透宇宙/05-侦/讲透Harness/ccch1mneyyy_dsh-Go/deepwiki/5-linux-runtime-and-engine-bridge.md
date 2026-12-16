<!-- source: DeepWiki mcp.deepwiki.com · repo ccch1mneyyy/dsh-Go · page 5 Linux Runtime and Engine Bridge · fetched 2026-11-13 -->

# Linux Runtime and Engine Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/assets/skills/dsh-go-guide/README.md](app/assets/skills/dsh-go-guide/README.md)
- [app/pubspec.yaml](app/pubspec.yaml)
- [docs/changelog.md](docs/changelog.md)
- [docs/guide/README.md](docs/guide/README.md)
- [runtime/build-runtime.sh](runtime/build-runtime.sh)

</details>



The `runtime/` directory houses the rootfs build infrastructure, engine patches, bridge plugins, cold start optimization scripts, and test harnesses [runtime/build-runtime.sh:1-24](). It packages Ubuntu Base, Node.js, CPython, and DeepSeek Harness (DSH) to run inside Termux `proot` on Android, bridging the host Android system with the backend engine.

For details on each sub-topic, refer to the respective child pages:
- [Runtime Build Pipeline](#5.1)
- [Engine Patches and Bridge Plugin](#5.2)
- [Cold Start and Direct Launch](#5.3)

---

## Architecture Overview

The Linux runtime operates as a self-contained containerized environment executed via `proot` binaries (`libproot.so`) packaged within native JNI libraries [runtime/build-runtime.sh:17-21](). The host application interacts with the engine via local HTTP endpoints and IPC bridges handled by `dsh-go-bridge` [runtime/build-runtime.sh:11-16]().

```mermaid
graph TD
    subgraph "Android Native Layer"
      RuntimeInstaller["RuntimeInstaller.kt"]
      DshProcess["DshProcess.kt"]
    end
    subgraph "Runtime RootFS"
      RootfsTar["rootfs-<abi>.tar.xz"]
      BridgePlugin["dsh-go-bridge"]
      DshEngine["DeepSeek Harness (dsh)"]
    end
    RuntimeInstaller -->|Extracts| RootfsTar
    DshProcess -->|Launches proot| RootfsTar
    BridgePlugin -->|Intercepts Routes| DshEngine
```
*Sources: [runtime/build-runtime.sh:1-24]*

---

## 5.1 Runtime Build Pipeline

The runtime build pipeline is orchestrated by `runtime/build-runtime.sh` and python helper scripts located in `runtime/lib/rtbuild.py` [runtime/build-runtime.sh:31-36](). It fetches pinned versions of Ubuntu Base, Node.js, CPython, and Termux `proot` binaries, applies ELF auditing, manages dependency locks, and packages everything into ABI-specific archives (`rootfs-<abi>.tar.xz`) consumed by Gradle during APK compilation [runtime/build-runtime.sh:17-58]().

For details, see [Runtime Build Pipeline](#5.1).

```mermaid
graph TD
    BuildScript["build-runtime.sh"] -->|Invokes| RtBuildPy["rtbuild.py"]
    RtBuildPy -->|Downloads Pinned| CacheDir[".cache/"]
    RtBuildPy -->|Applies Patches| PatchesDir["runtime/patches/"]
    RtBuildPy -->|Generates Manifest| ManifestJson["manifest.json"]
    ManifestJson -->|Consumed By| GradleBuild["app/android/app/build.gradle.kts"]
```
*Sources: [runtime/build-runtime.sh:1-58]*

---

## 5.2 Engine Patches and Bridge Plugin

To integrate DeepSeek Harness smoothly with mobile workflows, `runtime/patches/` applies critical diffs covering schedule authorization, session deletion mechanics, title caching, and file upload resolvers [runtime/build-runtime.sh:11-13](). Simultaneously, the native `dsh-go-bridge` plugin is installed into `/opt/dsh-go/dsh-go-bridge` to handle custom routing, native file pickers, and media processing extensions [runtime/build-runtime.sh:12-16]().

For details, see [Engine Patches and Bridge Plugin](#5.2).

---

## 5.3 Cold Start and Direct Launch

Startup performance is accelerated via boot caching logic implemented in `boot-cache.mjs` and related runtime cold-start routines [docs/changelog.md:30](). The architecture supports both traditional `proot` execution and direct (non-proot) launch configurations paired with dedicated DNS shims to minimize initialization overhead on supported devices.

For details, see [Cold Start and Direct Launch](#5.3).

---

