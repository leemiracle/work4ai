<!-- source: DeepWiki mcp.deepwiki.com · repo Zfinix/eleven · page 8 Build, Release & Testing · fetched 2026-11-16 -->

# Build, Release & Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/install-windows.yml](.github/workflows/install-windows.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [app/script/Eleven.ico](app/script/Eleven.ico)
- [app/script/bundle-linux](app/script/bundle-linux)
- [app/script/bundle-macos](app/script/bundle-macos)
- [app/script/bundle-windows](app/script/bundle-windows)
- [app/script/macos-icon/Assets.car](app/script/macos-icon/Assets.car)
- [app/script/macos-icon/Eleven.icns](app/script/macos-icon/Eleven.icns)
- [app/src/App.tsx](app/src/App.tsx)
- [app/src/components/kit.tsx](app/src/components/kit.tsx)
- [app/src/i18n/index.ts](app/src/i18n/index.ts)
- [app/src/keys/useMenuBar.ts](app/src/keys/useMenuBar.ts)
- [app/src/window.tsx](app/src/window.tsx)

</details>



## Purpose and Scope

The **Build, Release & Testing** subsystem governs how Eleven transforms from TypeScript source code into a distributed, production-ready desktop application across macOS, Windows, and Linux. This infrastructure coordinates standalone binary compilation via Bun, native GPUI integration, external analysis engine packaging (REA and Rizin), automated continuous integration pipelines, and component-level test harnesses. 

This page serves as a high-level overview of the build pipelines, release automation, and testing architecture. For comprehensive implementation details, refer to the following child pages:
- [Platform Bundling & Packaging](#8.1) — covers platform-specific packaging scripts (`bundle-macos`, `bundle-windows`, `bundle-linux`), fast compilation paths (`script/fast`), GPUIX compilation, asset bundling, icons, and code signing/notarization.
- [CI, Installers & Updates](#8.2) — covers GitHub Actions workflows (`ci.yml`, `release.yml`, `install-windows.yml`), installation scripts (`install.sh`, `install.ps1`), update checking, and telemetry integration.
- [Test Suite & Harness](#8.3) — covers `bun test` execution layouts, testing harnesses (`harness.tsx`), mock fixtures (`fakeAgent`, `isolate`), milestone tests, and static linting.

---

## 8.1 Platform Bundling & Packaging

Eleven packages its GPUI React frontend and core TypeScript logic by compiling `src/bundled.ts` into a standalone executable using Bun's native compilation engine [app/script/bundle-linux:25, app/script/bundle-macos:11, app/script/bundle-windows:28]. Platform-specific wrapper scripts handle asset inclusion (`assets/`, `skills/`, `locales/`, `vendor/`), native bridge modules (`gpuix-native.node`), embedded Node.js distributions, and portable builds of the Rizin reverse-engineering framework [app/script/bundle-linux:26-30, app/script/bundle-macos:12-16, app/script/bundle-windows:32-36].

On macOS, packaging compiles an `.app` bundle structure with embedded `Info.plist` metadata and file association declarations [app/script/bundle-macos:6-100]. On Linux, scripts produce portable tarballs and AppImages [app/script/bundle-linux:18-19], while Windows builds package zip archives [app/script/bundle-windows:22] and apply Authenticode signatures using Windows SDK tools [app/script/bundle-windows:80-90].

For detailed information on packaging scripts, dependency pruning, and signing pipelines, see [Platform Bundling & Packaging](#8.1).

```mermaid
tocrt
Title: "Eleven Build and Packaging Pipeline"
graph TD
    subcode["Source Code"] --> bun["Bun Compiler (bundled.ts)"]
    bun --> bin["Platform Executable (Eleven / eleven)"]
    
    subres["Resources & Assets"] --> res["Resources Directory"]
    deps["Native Modules (gpuix-native.node)"] --> res
    rea["REA Engine & Node.js Runtime"] --> res
    rizin["Portable Rizin Framework"] --> res
    
    bin --> pkg["Platform Packer"]
    res --> pkg
    
    pkg --> mac["macOS (.app / .zip)"]
    pkg --> win["Windows (Eleven.exe / .zip)"]
    pkg --> lin["Linux (AppImage / .tar.gz)"]
```
Sources: [app/script/bundle-linux:25-30](), [app/script/bundle-macos:11-16](), [app/script/bundle-windows:28-36]()

---

## 8.2 CI, Installers & Updates

Automated continuous integration and release workflows are managed via GitHub Actions [.github/workflows/ci.yml:1, .github/workflows/release.yml:1]. The CI pipeline performs cross-platform typechecking (`tsc`) across Ubuntu and macOS runners to guarantee code safety before merge [.github/workflows/ci.yml:9-32]. The release workflow compiles platform-specific binaries, fetches tagged dependencies like REA and GPUIX, handles macOS code signing and notarization via `notarytool`, and publishes release artifacts [.github/workflows/release.yml:18-168].

Client installation and runtime maintenance are supported by terminal installation scripts (`install.sh`, `install.ps1`) [.|.github/workflows/install-windows.yml:28], automated application update checks, and lightweight telemetry subsystems [app/src/window.tsx:11-20].

For detailed configuration files, workflow steps, and installation logic, see [CI, Installers & Updates](#8.2).

```mermaid
tocrt
Title: "GitHub Actions CI and Release Workflow"
graph TD
    pr["Pull Request / Push"] --> ci["CI Workflow (ci.yml)"]
    ci --> tc["TypeScript Typecheck (tsc)"]
    
    tag["Git Tag (v*)"] --> rel["Release Workflow (release.yml)"]
    rel --> buildMac["macOS Runner (macos-15)"]
    rel --> buildWin["Windows Runner (windows-latest)"]
    rel --> buildLin["Linux Runner (ubuntu-22.04)"]
    
    buildMac --> sign["Code Signing & Notarization"]
    buildWin --> signWin["Authenticode Signing"]
    
    sign --> artifacts["GitHub Release Artifacts"]
    signWin --> artifacts
    buildLin --> artifacts
```
Sources: [.github/workflows/ci.yml:1-31](), [.github/workflows/release.yml:1-168]()

---

## 8.3 Test Suite & Harness

Eleven utilizes Bun's built-in test runner (`bun test`) alongside custom testing harnesses to validate complex UI interactions, state reducers, and agent communication channels. Testing relies on specialized React test renderers (`harness.tsx`) and mock fixtures such as `fakeAgent`, `isolate`, and `processOwner` to simulate external agent processes and analysis states without requiring full manual environment setup.

The test suite spans milestone functional checks, static lint-style verification tests, and performance benchmarks designed to maintain high stability across core engine bridges and workbench views.

For detailed information on writing tests, configuring harnesses, and utilizing test fixtures, see [Test Suite & Harness](#8.3).

```mermaid
tocrt
Title: "Testing and Harness Architecture"
graph TD
    runner["Bun Test Runner (bun test)"] --> harness["React Test Harness (harness.tsx)"]
    
    harness --> fixtures["Test Fixtures"]
    fixtures --> fakeAgent["fakeAgent Fixture"]
    fixtures --> isolate["isolate Fixture"]
    fixtures --> owner["processOwner Fixture"]
    
    runner --> suites["Test Suites"]
    suites --> milestone["Milestone Tests"]
    suites --> staticLint["Static Verification & Lint"]
    suites --> bench["Performance Benches"]
```
Sources: [app/src/App.tsx:96-103]()

---

