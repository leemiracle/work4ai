<!-- source: DeepWiki mcp.deepwiki.com · repo seedds/nxnative · page 6 Platform Frontends and Packaging · fetched 2026-11-16 -->

# Platform Frontends and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dm/games/01008CF01BAAC000/README.md](dm/games/01008CF01BAAC000/README.md)
- [dm/games/settings.py](dm/games/settings.py)
- [dm/games/settings.tsv](dm/games/settings.tsv)
- [dm/host/front.h](dm/host/front.h)
- [dm/ios/Sources/DmGamepad.m](dm/ios/Sources/DmGamepad.m)
- [dm/ios/Sources/Launcher.swift](dm/ios/Sources/Launcher.swift)
- [dm/ios/Sources/LauncherSettings.swift](dm/ios/Sources/LauncherSettings.swift)
- [dm/ios/Sources/front_ios.m](dm/ios/Sources/front_ios.m)
- [dm/ios/Sources/main.m](dm/ios/Sources/main.m)
- [dm/ios/project.yml](dm/ios/project.yml)
- [dm/ios/tests/launcher_storage_check.swift](dm/ios/tests/launcher_storage_check.swift)
- [dm/ios/tests/test_pack_ipa.py](dm/ios/tests/test_pack_ipa.py)
- [dm/ios/tests/test_profile_pack.py](dm/ios/tests/test_profile_pack.py)
- [dm/ios/tools/build_ipa.sh](dm/ios/tools/build_ipa.sh)
- [dm/ios/tools/pack_ipa.py](dm/ios/tools/pack_ipa.py)
- [dm/mac/launcher.c](dm/mac/launcher.c)
- [dm/mac/pack_app.py](dm/mac/pack_app.py)
- [dm/tools/tests/test_launcher_settings.py](dm/tools/tests/test_launcher_settings.py)
- [dm/tools/tests/test_nsp_mac_app.py](dm/tools/tests/test_nsp_mac_app.py)
- [dm/tools/tests/test_nsp_progress.py](dm/tools/tests/test_nsp_progress.py)
- [docs/frontends.md](docs/frontends.md)
- [docs/settings.md](docs/settings.md)

</details>



The platform frontends and packaging layer bridges the host runtime environment with Apple Silicon target platforms (macOS and iOS). It handles native window creation, UI event routing, Metal layer presentation, resource embedding, settings compilation, and automated packaging of Nintendo Switch titles into standalone executable bundles, Mac application apps, and unsigned iOS IPAs (`.ipa`). 

For complete technical details, see the respective child pages:
- [iOS App and Frontend](#6.1)
- [macOS Frontend and Host Entry](#6.2)
- [IPA Build Pipeline](#6.3)
- [Launchers and User Settings](#6.4)

```mermaid
graph TD
    NSP[""NSP Container / RomFS""] -->|"scripts/build_ipa_from_nsp.py"| Extr[""nx_extract & patch_nso.py""]
    Extr -->|"build_ipa.sh"| Pack[""Asset & Shader Assembly""]
    Pack -->|"project.yml"| XCG[""XcodeGen Configuration""]
    XCG --> IOSApp[""DmIOS.app Bundle""]
    IOSApp -->|"front_ios.m / DmGamepad.m"| iOSMetal[""iOS Metal 4 Pipeline""]
    MacEntry[""macOS Host Main Entry""] -->|"front_mac.m"| MacLayer[""CAMetalLayer Window & Input""]
    Settings[""settings.tsv""] -->|"settings.py"| LauncherJson[""launcher.json""]
    LauncherJson --> IOSApp
    LauncherJson --> MacApp[""pack_app.py / launcher.c""]
```
Sources: `dm/ios/tools/build_ipa.sh:1-77` [dm/ios/tools/build_ipa.sh](), `scripts/build_ipa_from_nsp.py:1-10`, `dm/ios/project.yml:1-69` [dm/ios/project.yml](), `dm/mac/pack_app.py:1-15` [dm/mac/pack_app.py](), `dm/games/settings.tsv:1-16` [dm/games/settings.tsv]().

---

## 6.1. iOS App and Frontend

The iOS frontend compiles the rewritten guest modules, host runtime, and game assets into a native application package (`DmIOS.app`). Entry point wiring (`main.m`), lifecycle management (`front_ios.m`), game controller input mapping (`DmGamepad.m`), and Metal rendering integration are managed under `dm/ios/Sources/` [dm/ios/Sources/front_ios.m:1-10](), [dm/ios/Sources/main.m:1-5](), [dm/ios/Sources/DmGamepad.m:1-16](). 

The build infrastructure relies on `project.yml` [dm/ios/project.yml:1-68]() processed via `xcodegen`, embedding rewriter output via `gen_embed.S` and compiling required host C sources linked through `gen_build.py`. On-device logging and file sharing are exposed via application property list configurations (`UIFileSharingEnabled`, `log.txt`) [dm/ios/project.yml:27-42]() to facilitate debugging on physical Apple Silicon devices.

For details, see [iOS App and Frontend](#6.1).
Sources: `dm/ios/project.yml:1-69` [dm/ios/project.yml](), `dm/ios/tools/build_ipa.sh:30-77` [dm/ios/tools/build_ipa.sh](), `dm/ios/Sources/front_ios.m:1-62` [dm/ios/Sources/front_ios.m](), `dm/ios/Sources/main.m:1-5` [dm/ios/Sources/main.m](), `dm/ios/Sources/DmGamepad.m:1-16` [dm/ios/Sources/DmGamepad.m]().

---

## 6.2. macOS Frontend and Host Entry

The macOS frontend provides an interactive desktop host environment. When invoked with windowing enabled (`DM_WINDOW=1`), `front_mac.m` instantiates an AppKit window hosting a `CAMetalLayer` and maps keyboard/mouse events to Nintendo Switch controller inputs (`dm_input_set`) [dm/host/front_mac.m:4-32](). 

The `front.h` abstraction layer defines standard callbacks for window dimensions, touch interaction, lifecycle focus changes (`dm_focus_set`), and audio/graphics suspension [dm/host/front.h:1-20](). The guest execution runs on a dedicated high-stack thread while the main application thread services AppKit loops [dm/host/front_mac.m:1-4, 100-102](). Memory usage and footprint reporting are coordinated during host startup.

For details, see [macOS Frontend and Host Entry](#6.2).
Sources: `dm/host/front_mac.m:1-102` [dm/host/front_mac.m](), `dm/host/front.h:1-20` [dm/host/front.h]().

---

## 6.3. IPA Build Pipeline

The packaging pipeline automates the transformation of raw Nintendo Switch NSP packages into deployable iOS IPAs. Orchestrated by `scripts/build_ipa_from_nsp.py` and finalized via `dm/ios/tools/build_ipa.sh`, the staged pipeline executes:
1. Extraction of NSP/NCA contents using `nx_extract` [scripts/build_ipa_from_nsp.py:84-92]().
2. Static survey generation and module code rewriting via `patch_nso.py` [scripts/build_ipa_from_nsp.py:2-3]().
3. Shader container parsing, cross-compilation to Metal Shading Language (MSL), and metallib archiving [dm/ios/tools/build_ipa.sh:26-27]().
4. Metadata extraction from `control.nacp` (using `nacp.py`) for display names and application categories, alongside automated asset catalog generation for app icons [dm/ios/tools/build_ipa.sh:21-54](), `nacp.py:1-29` [dm/tools/nacp.py]().
5. Inclusion of RomFS, optional add-on content (AOC), and optimized ZIP compression layout (`out.ipa`) [dm/ios/tools/build_ipa.sh:66-77]().

For details, see [IPA Build Pipeline](#6.3).
Sources: `dm/ios/tools/build_ipa.sh:1-77` [dm/ios/tools/build_ipa.sh](), `scripts/build_ipa_from_nsp.py:1-106` [scripts/build_ipa_from_nsp.py](), `dm/tools/nacp.py:1-29` [dm/tools/nacp.py]().

---

## 6.4. Launchers and User Settings

The launchers and user settings subsystem coordinates player configuration preferences and environment overrides before the guest runtime initializes. Driven by `dm/games/settings.tsv`, the schema compiler (`dm/games/settings.py`) translates game-specific configuration rules and tested defaults into `launcher.json`, which is bundled into iOS and macOS application packages (`dm/ios/tools/build_ipa.sh:14-16` [dm/ios/tools/build_ipa.sh](), `dm/mac/pack_app.py:2-7` [dm/mac/pack_app.py]()). 

SwiftUI-based components (`Launcher.swift`, `LauncherSettings.swift`) render the native user configuration screen, managing toggle states, performance sliders, language selection, and iCloud Drive cloud save synchronization (`CloudSavesSection`) [docs/settings.md:1-12](), [dm/games/settings.tsv:1-16](). Environment files (`env.txt`) and preference domains allow runtime overrides and persistence across app launches [docs/frontends.md:1-25]().

For details, see [Launchers and User Settings](#6.4).
Sources: `dm/games/settings.tsv:1-16` [dm/games/settings.tsv](), `docs/settings.md:1-12` [docs/settings.md](), `docs/frontends.md:1-25` [docs/frontends.md](), `dm/ios/tools/build_ipa.sh:14-16` [dm/ios/tools/build_ipa.sh](), `dm/mac/pack_app.py:2-7` [dm/mac/pack_app.py]().

---

