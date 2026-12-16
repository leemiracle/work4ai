<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/filmcraft · page 8 Applications, Packaging & CI · fetched 2026-11-16 -->

# Applications, Packaging & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/packaging-lint.yml](.github/workflows/packaging-lint.yml)
- [apps/filmcraft/Cargo.toml](apps/filmcraft/Cargo.toml)
- [apps/filmcraft/src/main.rs](apps/filmcraft/src/main.rs)
- [crates/platform/src/lib.rs](crates/platform/src/lib.rs)
- [packaging/.shellcheckrc](packaging/.shellcheckrc)
- [packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in](packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in)
- [packaging/linux/ai.storyteller.filmcraft.mime.xml](packaging/linux/ai.storyteller.filmcraft.mime.xml)
- [packaging/linux/flatpak/ai.storyteller.filmcraft.yml](packaging/linux/flatpak/ai.storyteller.filmcraft.yml)
- [packaging/linux/nfpm.yaml](packaging/linux/nfpm.yaml)
- [packaging/linux/package.sh](packaging/linux/package.sh)
- [packaging/linux/postinst.sh](packaging/linux/postinst.sh)
- [packaging/web/package.sh](packaging/web/package.sh)
- [packaging/windows/filmcraft.wxs](packaging/windows/filmcraft.wxs)

</details>



This page provides a high-level overview of the application binaries, packaging pipelines, automated testing infrastructure, and release workflows that deliver FilmCraft across desktop and web environments. 

For deep technical details, see the child pages:
- [Desktop App Binary](#8.1)
- [Web Application (WASM)](#8.2)
- [Packaging & Release Pipelines](#8.3)
- [Testing & Quality Gates](#8.4)
- [Docs, Brand & Attribution](#8.5)

---

## 8.1. Desktop App Binary

The desktop entry point resides in `apps/filmcraft` and initializes the eframe window, parses command-line arguments, configures logging and crash recovery, and hooks platform-specific hardware acceleration [apps/filmcraft/src/main.rs:1-141](). The crate links against core workspace engines and UI crates while managing platform integration such as native menus and audio devices [apps/filmcraft/Cargo.toml:1-40](). Hardware decoding integration leverages platform-specific utilities like VideoToolbox on macOS [crates/platform/src/lib.rs:1-98]().

For details, see [Desktop App Binary](#8.1).

Sources:
- `apps/filmcraft/src/main.rs:1-141`
- `apps/filmcraft/Cargo.toml:1-41`
- `crates/platform/src/lib.rs:1-99`

---

## 8.2. Web Application (WASM)

FilmCraft compiles to the browser via `apps/filmcraft-web`, exposing WebAssembly bindings, a virtual filesystem abstraction, WebCodecs-backed media decoding, and asset packaging workflows implemented in xtask scripts [packaging/web/package.sh:1-38]().

For details, see [Web Application (WASM)](#8.2).

Sources:
- `packaging/web/package.sh:1-39`

---

## 8.3. Packaging & Release Pipelines

Distribution artifacts are assembled using automated configuration files for multiple platforms:
- **Windows:** WiX Toolset scripts (`packaging/windows/filmcraft.wxs`) produce standalone MSI installers embedding executables, icons, and file associations [packaging/windows/filmcraft.wxs:1-60]().
- **Linux:** Native package builders (`packaging/linux/nfpm.yaml`) target `.deb` and `.rpm` formats, while Flatpak manifests (`packaging/linux/flatpak/ai.storyteller.filmcraft.yml`) define sandboxed container builds [packaging/linux/nfpm.yaml:1-72](), [packaging/linux/flatpak/ai.storyteller.filmcraft.yml:1-57]().

```mermaid
graph TD
    sub5[""Code Entity Space: Packaging Scripts & Configs""]
    A[""packaging/windows/filmcraft.wxs""] --> B[""WiX MSI Installer""]
    C[""packaging/linux/nfpm.yaml""] --> D[""Debian & RPM Packages""]
    E[""packaging/linux/flatpak/ai.storyteller.filmcraft.yml""] --> F[""Flatpak Container""]
    G[""packaging/web/package.sh""] --> H[""dist/filmcraft-web.zip""]
```
Sources: [packaging/windows/filmcraft.wxs:1-60](), [packaging/linux/nfpm.yaml:1-72](), [packaging/linux/flatpak/ai.storyteller.filmcraft.yml:1-57](), [packaging/web/package.sh:1-38]()

For details, see [Packaging & Release Pipelines](#8.3).

---

## 8.4. Testing & Quality Gates

Quality assurance is enforced via unit tests, integration test suites, scripted UI harness checks (`egui_kittest`), conformance oracles, and CI workflow validation. Linting workflows perform static verification of packaging scripts, shell scripts, and desktop metadata [`.github/workflows/packaging-lint.yml:1-58`](). Shell scripts adhere to strict checks configured via local lint overrides [packaging/.shellcheckrc:1-3]().

```mermaid
graph TD
    sub6[""Code Entity Space: CI & Quality Gates""]
    CI[".github/workflows/packaging-lint.yml"] --> SC["shellcheck"]
    CI --> AL["actionlint"]
    CI --> XML["xmllint / appstreamcli"]
    SC --> RC["packaging/.shellcheckrc"]
```
Sources: [`.github/workflows/packaging-lint.yml:1-58`](), [packaging/.shellcheckrc:1-3]()

For details, see [Testing & Quality Gates](#8.4).

---

## 8.5. Docs, Brand & Attribution

Brand identifiers, icon definitions, window icons [apps/filmcraft/src/main.rs:44-50](), AppStream metainfo templates [packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in:1-61](), and project documentation are managed centrally under repository asset folders and the `docs/` tree.

Sources:
- `apps/filmcraft/src/main.rs:44-50`
- `packaging/linux/ai.storyteller.filmcraft.metainfo.xml.in:1-61`

For details, see [Docs, Brand & Attribution](#8.5).

---

