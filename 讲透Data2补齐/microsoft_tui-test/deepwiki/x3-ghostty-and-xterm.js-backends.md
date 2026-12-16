<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · extra page Ghostty and xterm.js Backends · fetched 2026-11-22 -->

# Ghostty and xterm.js Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/vendor-xtermjs.sh](.github/scripts/vendor-xtermjs.sh)
- [.github/workflows/xtermjs-update.yml](.github/workflows/xtermjs-update.yml)
- [crates/tui-test/assets/xtermjs/shim.js](crates/tui-test/assets/xtermjs/shim.js)
- [crates/tui-test/src/terminal/ghostty/core.rs](crates/tui-test/src/terminal/ghostty/core.rs)
- [crates/tui-test/src/terminal/ghostty/mod.rs](crates/tui-test/src/terminal/ghostty/mod.rs)
- [crates/tui-test/src/terminal/xtermjs.rs](crates/tui-test/src/terminal/xtermjs.rs)

</details>



## Purpose and Scope
This document covers the implementation details of two alternative terminal emulator backends supported by `tui-test`: the Rust-native `libghostty-vt` backend (`ghostty/mod.rs` and `core.rs`) and the embedded QuickJS-driven `@xterm/headless` backend (`xterm.js`) along with its host shim (`shim.js`) and automated vendoring pipeline. These backends conform to the shared `Emulator` trait abstraction to evaluate text streams into neutral terminal grid cells (`EmuCell`).

---

## 1. The `libghostty-vt` Backend (`ghostty/`)

The Ghostty backend wraps the `ghostty-vt` terminal emulator library. Because Ghostty handles are deliberately marked `!Send`, the native terminal instance lives inside a dedicated worker thread. Communication with the rest of the engine occurs via an `mpsc` channel using closure-based jobs (`Job`).

### Thread Confinement and Job Dispatch
`GhosttyEmu` spawns a dedicated worker thread named `tui-test-ghostty` [crates/tui-test/src/terminal/ghostty/mod.rs:163-174] which instantiates a `GhosttyCore` [crates/tui-test/src/terminal/ghostty/core.rs:187] holding the `Terminal` and `RenderState` instances. Synchronous operations block on a single-item synchronous channel (`response`), which receives the evaluated return value from the worker thread job closure [crates/tui-test/src/terminal/ghostty/mod.rs:191-205].

### Sequence Tracking and OSC/CSI Dispatches
A `SequenceTracker` utilizes an Alacritty VTE parser and a custom `SequenceState` structure implementing the `Perform` trait [crates/tui-test/src/terminal/ghostty/mod.rs:49-115]. This parser tracks:
* Window titles via OSC 0 and OSC 2 [crates/tui-test/src/terminal/ghostty/mod.rs:51-59].
* Clipboard read/write operations via OSC 52 [crates/tui-test/src/terminal/ghostty/mod.rs:60-85].
* Saved window title stacks via CSI window operations (`CSI 22 t` and `CSI 23 t`) [crates/tui-test/src/terminal/ghostty/mod.rs:90-114].

### Grid and Cell Translation
`GhosttyCore` transforms Ghostty grid cells into neutral `EmuCell` structures [crates/tui-test/src/terminal/ghostty/core.rs:95-143]. Hyperlinks are extracted via `grid_hyperlink`, deduplicating URIs into an `Arc<Hyperlink>` cache (`LinkCache`) [crates/tui-test/src/terminal/ghostty/core.rs:68-93].

```mermaid
graph TD
    subgraph "Natural Language Space: Thread Confinement"
        A["GhosttyEmu Handle"] -->|Sends Job| B["mpsc::Sender<Job>"]
        B -->|Worker Loop| C["tui-test-ghostty Thread"]
        C -->|Mutates| D["GhosttyCore"]
        D -->|Wraps| E["Terminal<'static, 'static>"]
    end

    Sources: crates/tui-test/src/terminal/ghostty/mod.rs:141-205, crates/tui-test/src/terminal/ghostty/core.rs:187-190
```

**Sources:** `crates/tui-test/src/terminal/ghostty/mod.rs:1-205`, `crates/tui-test/src/terminal/ghostty/core.rs:1-190`

---

## 2. The QuickJS-Driven xterm.js Backend (`xterm.js`)

The xterm.js backend embeds `@xterm/headless`, the Unicode 11 addon, and a custom JavaScript host shim directly into the binary [crates/tui-test/src/terminal/xtermjs.rs:34-36]. These assets are evaluated into a fresh QuickJS context per session, completely eliminating external Node.js runtime dependencies.

### Threading and QuickJS Runtime
`XtermJsEmu` holds an `rquickjs::Runtime` and a `Context` [crates/tui-test/src/terminal/xtermjs.rs:121-123]. By leveraging `rquickjs`'s `parallel` feature, the `Runtime` and `Context` implement `Send + Sync`, allowing `XtermJsEmu` to conform to `Send` without tying the interpreter to a dedicated OS thread [crates/tui-test/src/terminal/xtermjs.rs:15-23]. Access is externally synchronized via session mutexes.

### Grid Flattening and Performance Optimization
To avoid crossing the FFI boundary thousands of times per poll (inspecting individual cell properties for an entire grid), the JS shim flattens row spans into a single string and a packed integer array (`meta`) using a fixed stride (`STRIDE = 7`) [crates/tui-test/src/terminal/xtermjs.rs:9-45]. Rows are processed in batches (`PACK_BATCH_ROWS = 256`) to cap temporary memory usage [crates/tui-test/src/terminal/xtermjs.rs:55-57].

### Error Handling
JavaScript exceptions are captured via `describe()`, which retrieves stack traces and error messages from the active QuickJS context [crates/tui-test/src/terminal/xtermjs.rs:146-164].

```mermaid
graph TD
    subgraph "Code Entity Space: xterm.js Evaluation Pipeline"
        F["XtermJsEmu::new"] -->|Includes assets| G["XTERM_BUNDLE"]
        G -->|Evaluates| H["rquickjs::Context"]
        H -->|Boots via shim| I["__boot JS Function"]
        I -->|Packs grid rows| J["meta: i32[] and String"]
        J -->|Decodes in Rust| K["EmuCell Grid"]
    end

    Sources: crates/tui-test/src/terminal/xtermjs.rs:34-142
```

**Sources:** `crates/tui-test/src/terminal/xtermjs.rs:1-164`

---

## 3. The xterm.js Host Shim (`shim.js`)

The vendored shim asset (`crates/tui-test/assets/xtermjs/shim.js`) bridges `@xterm/headless` to the headless QuickJS environment:

1. **Global Stubs**: Defines mock objects for `process`, `performance`, `console`, and timers (`setTimeout`, `clearTimeout`, `queueMicrotask`) to prevent browser/Node environment checks from failing [crates/tui-test/assets/xtermjs/shim.js:24-37].
2. **Synchronous Writes**: Because `Terminal.write()` is inherently asynchronous (draining from a `setTimeout` callback), timers are collected into an internal queue (`__timers`) that `feed()` drains synchronously before returning control to Rust [crates/tui-test/assets/xtermjs/shim.js:11-17].
3. **Unicode 11 Addon**: Loads the UMD Unicode 11 addon to ensure correct column width calculation for emojis and astral characters, aligning with Alacritty's measurement [crates/tui-test/assets/xtermjs/shim.js:59-67].
4. **Underline Attribute Fixes**: Corrects SGR underline color resets so that explicit extended attribute colors are accurately distinguished from default states [crates/tui-test/assets/xtermjs/shim.js:76-87].

**Sources:** `crates/tui-test/assets/xtermjs/shim.js:1-115`

---

## 4. The xterm.js Vendoring and Update Pipeline

Since vendored bundles lack direct package manager locks or automated dependency updates in normal cargo workflows, `tui-test` utilizes a scheduled maintenance workflow and shell script to keep xterm.js current.

### Vendoring Script (`vendor-xtermjs.sh`)
The script `.github/scripts/vendor-xtermjs.sh` manages fetching packages from npm:
* Without arguments, it re-fetches the versions explicitly pinned in `pinned.json` [.github/scripts/vendor-xtermjs.sh:4-12].
* With `--latest`, it queries npm for the latest versions of `@xterm/headless` and `@xterm/addon-unicode11`, updates `pinned.json`, packs the tgz files, and extracts the headless bundles into the assets directory [.github/scripts/vendor-xtermjs.sh:14-33].

### Automated Update Workflow (`xtermjs-update.yml`)
The GitHub Actions workflow `.github/workflows/xtermjs-update.yml` runs weekly on a cron schedule (`0 6 * * 1`) or via manual dispatch [.github/workflows/xtermjs-update.yml:1-10]:
1. Checks for newer npm releases [.github/workflows/xtermjs-update.yml:16-45].
2. Runs the conformance test suite (`cargo test -p tui-test-rs --features xtermjs`) to verify that internal private API hooks in `shim.js` remain compatible with the new bundle release [.github/workflows/xtermjs-update.yml:66-76].
3. Automatically opens a pull request if updates are detected and tests pass [.github/workflows/xtermjs-update.yml:77-125].

| Asset File | Source Package | Role |
| :--- | :--- | :--- |
| `xterm-headless.js` | `@xterm/headless` | Headless terminal core execution engine |
| `addon-unicode11.js` | `@xterm/addon-unicode11` | Unicode 11 character width tables |
| `pinned.json` | N/A | Version pin metadata for npm packages |

**Sources:** `.github/workflows/xtermjs-update.yml:1-131`, `.github/scripts/vendor-xtermjs.sh:1-41`

---

