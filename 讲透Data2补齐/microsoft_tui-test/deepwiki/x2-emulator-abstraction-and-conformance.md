<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/tui-test · extra page Emulator Abstraction and Conformance · fetched 2026-11-22 -->

# Emulator Abstraction and Conformance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/tui-test/src/terminal/alacritty.rs](crates/tui-test/src/terminal/alacritty.rs)
- [crates/tui-test/src/terminal/backend.rs](crates/tui-test/src/terminal/backend.rs)
- [crates/tui-test/src/terminal/conformance.rs](crates/tui-test/src/terminal/conformance.rs)
- [crates/tui-test/src/terminal/emu.rs](crates/tui-test/src/terminal/emu.rs)
- [crates/tui-test/src/terminal/mod.rs](crates/tui-test/src/terminal/mod.rs)
- [crates/tui-test/src/terminal/rio.rs](crates/tui-test/src/terminal/rio.rs)

</details>



This page documents the terminal emulator abstraction layer (`emu.rs`), the backend registry and construction trait (`backend.rs`), and the backend-agnostic conformance test harness (`conformance.rs`) located in the `crates/tui-test` core engine [crates/tui-test/src/terminal/mod.rs]().

---

## 1. The Emulator Seam and Backend Selection

The `tui-test` core engine drives a PTY byte stream and interprets the results through a neutral terminal emulator abstraction. [`Emulator`] is the core trait defining the contract between PTY execution and cell grid inspection [crates/tui-test/src/terminal/emu.rs:1-6]. By abstracting the emulator backend, alternative emulation engines (`Alacritty`, `Ghostty`, `Rio`, and `xterm.js`) can be swapped interchangeably without altering rendering, assertion engines, monitors, or IPC daemons.

Command, exit code, and current working directory (CWD) tracking are deliberately excluded from the `Emulator` trait. Instead, these are derived from raw PTY byte streams by [`crate::terminal::integration`] [crates/tui-test/src/terminal/emu.rs:7-11]. This decoupled design ensures that all backends exhibit identical shell-integration behavior by construction.

Terminal backends are enumerated by the [`Backend`] type, which handles configuration parsing and builder routing [crates/tui-test/src/terminal/backend.rs:18-70]:

```mermaid
graph TD
    sub1["CLIOrConfiguration"] -->|ParseStr| B["Backend"]
    B -->|Calls| BB["Backend::build"]
    BB -->|Alacritty| AA["AlacrittyEmu::new"]
    BB -->|Ghostty| GG["GhosttyEmu::new"]
    BB -->|Rio| RR["RioEmu::new"]
    BB -->|Xtermjs| XX["XtermJsEmu::new"]
    AA --> EM["Box<dyn Emulator>"]
    GG --> EM
    RR --> EM
    XX --> EM
```
*Sources: [crates/tui-test/src/terminal/emu.rs:1-12](), [crates/tui-test/src/terminal/backend.rs:18-70]()*

The `Backend` enum defines methods to select and construct emulator instances, supporting optional compilation features for `ghostty`, `rio`, and `xtermjs` [crates/tui-test/src/terminal/backend.rs:32-97].

Sources: [crates/tui-test/src/terminal/emu.rs:1-12](), [crates/tui-test/src/terminal/backend.rs:18-97]()

---

## 2. Grid and Neutral Cell Vocabulary

To unify different terminal implementations, `tui-test` translates backend-specific cell grids into a neutral vocabulary centered around [`EmuCell`] [crates/tui-test/src/terminal/alacritty.rs:1-5].

### Cursor Shapes and Terminal Modes
* **[`CursorShape`]**: Represents cursor rendering shapes (`Block`, `Underline`, `Bar`) set via `DECSCUSR` (`CSI Ps SP q`) [crates/tui-test/src/terminal/emu.rs:18-29].
* **[`TerminalMode`]**: A closed set of terminal modes (`ApplicationCursorKeys`, `ApplicationKeypad`, `Origin`, `Wraparound`, `Insert`, `FocusEvents`, `BracketedPaste`, `AlternateScreen`, `CursorVisible`) that every backend must report uniformly [crates/tui-test/src/terminal/emu.rs:64-105].

### Cell Normalization Data Flow
Each backend maps its native grid cells to [`EmuCell`] structures containing character sequences, foreground/background colors, attributes (`Attrs`), underline formatting (`UnderlineStyle`), and hyperlinks [crates/tui-test/src/terminal/alacritty.rs:108-154]:

```mermaid
graph TD
    PTY["PTYByteStream"] -->|FeedsBytes| PROC["Emulator::process"]
    PROC -->|AlacrittyInternalGrid| CFA["cell_from_alac"]
    PROC -->|RioInternalGrid| CFR["cell_from_rio"]
    CFA --> EC["EmuCell"]
    CFR --> EC
    EC --> VIEW["viewable_rows / full_rows"]
    EC --> RENDER["Raster / SVG / Asciicast Renderer"]
```
*Sources: [crates/tui-test/src/terminal/alacritty.rs:108-154](), [crates/tui-test/src/terminal/rio.rs:121-141]()*

For example, `cell_from_alac` handles wide character spacing (`WIDE_CHAR_SPACER` and `LEADING_WIDE_CHAR_SPACER`) and maps alacritty cell attributes to neutral bitflags [crates/tui-test/src/terminal/alacritty.rs:108-154]. Similarly, `cell_from_rio` maps `rio-vt` squares and styles into the same `EmuCell` representation [crates/tui-test/src/terminal/rio.rs:121-141].

Sources: [crates/tui-test/src/terminal/emu.rs:18-105](), [crates/tui-test/src/terminal/alacritty.rs:108-154](), [crates/tui-test/src/terminal/rio.rs:121-141]()

---

## 3. The Conformance Test Harness

Because multiple emulator implementations exist behind the [`Emulator`] trait, swapping emulators must not alter assertions or test outcomes. The backend-agnostic conformance suite defined in [`crate::terminal::conformance`] validates all backends against identical byte inputs and behavioral checks [crates/tui-test/src/terminal/conformance.rs:1-17].

### The Conformance Macro and Divergences
Backends opt into the test suite using the `emulator_conformance_tests!` macro, optionally declaring known architectural limitations via the [`Divergence`] enum [crates/tui-test/src/terminal/conformance.rs:18-85]:

* **[`Divergence::UnderlineColorNeedsAStyle`]**: The backend records underline colors only if an underline style is explicitly present.
* **[`Divergence::ClipboardUnsupported`]**: Clipboard OSC 52 read/write is unavailable.
* **[`Divergence::HyperlinkHasNoId`]**: The backend stores hyperlink URIs but drops the `id=` parameter.
* **[`Divergence::NoKittyKeyboard`]**: Kitty keyboard protocol is not implemented.
* **[`Divergence::RisDoesNotResetCursorVisibility`]**: `RIS` reset sequence does not restore `DECTCEM` cursor visibility.
* **[`Divergence::NoLegacyAlternateScreen`]**: Older alternate screen codes like `CSI ?47 h` are ignored in favor of `CSI ?1049 h`.

```mermaid
graph TD
    MACRO["emulator_conformance_tests!"] -->|ExpandsTests| TC1["conformance_viewport_scrolls_without_input"]
    MACRO -->|ExpandsTests| TC2["conformance_sgr_and_color_translation"]
    MACRO -->|ExpandsTests| TC3["conformance_cursor_and_mode_tracking"]
    TC1 --> ALAC["AlacrittyEmu"]
    TC2 --> GHOST["GhosttyEmu"]
    TC3 --> RIO["RioEmu"]
    TC3 --> XTERM["XtermJsEmu"]
    ALAC -->|AssertsIdenticalGrid| PASS["ConformancePassed"]
    GHOST -->|AssertsIdenticalGrid| PASS
    RIO -->|AssertsIdenticalGrid| PASS
    XTERM -->|AssertsIdenticalGrid| PASS
```
*Sources: [crates/tui-test/src/terminal/conformance.rs:1-85]()*

Sources: [crates/tui-test/src/terminal/conformance.rs:1-85]()

---

