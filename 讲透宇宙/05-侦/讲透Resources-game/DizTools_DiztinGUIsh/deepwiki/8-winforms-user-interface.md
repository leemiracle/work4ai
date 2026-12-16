<!-- source: DeepWiki mcp.deepwiki.com · repo DizTools/DiztinGUIsh · page 8 WinForms User Interface · fetched 2026-11-16 -->

# WinForms User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dotnet.yml](.github/workflows/dotnet.yml)
- [.gitignore](.gitignore)
- [Diz.App.Winforms/AppVersionInfo.cs](Diz.App.Winforms/AppVersionInfo.cs)
- [Diz.App.Winforms/build/TidyPublishDir.targets](Diz.App.Winforms/build/TidyPublishDir.targets)
- [Diz.App.Winforms/dist/docs/HELP.md](Diz.App.Winforms/dist/docs/HELP.md)
- [Diz.App.Winforms/dist/docs/hardware_registers.csv](Diz.App.Winforms/dist/docs/hardware_registers.csv)
- [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs](Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs)
- [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs](Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs)
- [Diz.Core.Interfaces/OtherInterfaces.cs](Diz.Core.Interfaces/OtherInterfaces.cs)
- [Diz.Core/Diz.Core.csproj](Diz.Core/Diz.Core.csproj)
- [Diz.Core/model/snes/Data.cs](Diz.Core/model/snes/Data.cs)
- [Diz.Cpu.65816/src/ServiceRegistration.cs](Diz.Cpu.65816/src/ServiceRegistration.cs)
- [Diz.Test/Diz.Test.csproj](Diz.Test/Diz.Test.csproj)
- [README.md](README.md)

</details>



This page documents the `Diz.App.Winforms` application from a user and developer perspective: the main window's column layout, menus, modal dialogs, keyboard shortcuts, and the supporting UI infrastructure (interfaces and view factory). It covers end-to-end workflows such as creating a new project, stepping through code, marking data, and exporting a disassembly.

For the controller layer that backs these views, see [Application Controllers](#7). For the assembly export format options surfaced through the Export Disassembly dialog, see [Assembly Export](#7.2). For ROM import settings, see [ROM Import](#7.1). For project file handling, see [Project Files](#6).

---

## Application Entry Point

The entry point project is `Diz.App.Winforms`. Version metadata is assembled by `AppVersionInfo` ([Diz.App.Winforms/AppVersionInfo.cs:8-40]()), which reads Git tag, branch, commit, and repo URL via `ThisAssembly.Git.*` at startup, and exposes both a short version string and a multi-line build description through the `IAppVersionInfo` interface.

On publish, the `TidyPublishDir` MSBuild target ([Diz.App.Winforms/build/TidyPublishDir.targets:10-78]()) reorganises the output directory: the main executable is renamed to `DIZ.exe`, Markdown docs are placed in `docs\`, and empty directories are removed.

---

## UI Architecture Overview

The WinForms layer is structured around a factory interface (`IViewFactory`) and corresponding controller factory (`IControllerFactory`). Every dialog or panel is accessed through a typed factory method, keeping the controller layer decoupled from concrete WinForms types.

**Diagram: View Factory and View Interface Hierarchy**

```mermaid
graph TD
    IViewFactory["IViewFactory"]
    IControllerFactory["IControllerFactory"]

    IViewFactory -->|"GetMainGridWindowView()"| IMainGridWindowView["IMainGridWindowView"]
    IViewFactory -->|"GetImportRomView()"| IImportRomDialogView["IImportRomDialogView"]
    IViewFactory -->|"GetProgressBarView()"| IProgressView["IProgressView"]
    IViewFactory -->|"GetExportDisassemblyView()"| ILogCreatorSettingsEditorView["ILogCreatorSettingsEditorView"]
    IViewFactory -->|"GetLabelEditorView()"| ILabelEditorView["ILabelEditorView"]
    IViewFactory -->|"GetAboutView()"| IFormViewer["IFormViewer"]
    IViewFactory -->|"GetRegionEditorView()"| IRegionListView["IRegionListView"]

    IControllerFactory -->|"GetAssemblyExporterSettingsController()"| ILogCreatorSettingsEditorController["ILogCreatorSettingsEditorController"]
    IControllerFactory -->|"GetImportRomDialogController()"| IImportRomDialogController["IImportRomDialogController"]
    IControllerFactory -->|"GetLargeFileReaderProgressController()"| ILargeFilesReaderController["ILargeFilesReaderController"]

    IProgressView --> IFormViewer
    IProgressView --> IModalDialog["IModalDialog"]
    ILabelEditorView --> IFormViewer
    IRegionListView --> IFormViewer
    ILogCreatorSettingsEditorView --> IFormViewer
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs:62-79](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:1-138]()

---

## Main Grid Window

The main window contains a single large scrollable table where **one row equals one ROM byte**. Instructions span multiple rows (opcode row plus one row per operand byte). All annotation work is done directly in this grid.

### Column Layout

| Column | Header | Description |
|--------|--------|-------------|
| 1 | **Label** | User-editable label for this SNES address. Exported as an assembler label. |
| 2 | **PC** | SNES address (program counter) of this byte, in hex. |
| 3 | **@** | ASCII character representation of the raw byte value. |
| 4 | **#** | Raw byte value. Display base (hex/dec/bin) is configurable via Tools → Constants. |
| 5 | **\<\*\>** | `InOutPoint` flags: `>` = in-point, `<` = out-point, `X` = end-point, `*` = read-point. |
| 6 | **Instruction** | Decoded instruction mnemonic for the byte if treated as an opcode. Highlighted yellow if DiztinGUIsh considers the instruction risky. |
| 7 | **IA** | Intermediate address calculated from the instruction and current register state. For pointer types, shows the pointer value directly. |
| 8 | **Flag** | `FlagType` assigned to this byte (Unreached, Opcode, Operand, Data8/16/24/32, Pointer16/24/32, Text, Graphics, Empty, etc.). |
| 9 | **B** | `DataBank` register value assumed at this byte. Yellow = byte stores B (PHB); red = byte writes B (PLB/MVP/MVN). |
| 10 | **D** | `DirectPage` register value. Yellow = byte stores D (PHD/TDC); red = byte writes D (PLD/TCD). |
| 11 | **M** | `MFlag` state. Yellow = byte stores P (PHP); red = byte writes P (PLP/REP/SEP). |
| 12 | **X** | `XFlag` state. Same highlighting rules as M. |
| 13 | **Comment** | User-editable comment text. Output in disassembly only on bytes that start a line. |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:72-188]()

### Cell Highlighting

- **Green** — cell is currently editable (Label or Comment column selected).
- **Pink** — cells whose SNES address matches the intermediate address of the currently selected instruction, and vice versa.
- **Yellow** — instruction is flagged as risky (rare opcode suggesting potential desync).

### Status Bar

Displays the count of bytes reached and the currently selected marking `FlagType`.

---

## Flag Types

The Flag column directly corresponds to the `FlagType` (also called `TypeFlag`) enum in the core data model (see [ROM Byte Flags and Metadata](#3.2) for the full enum definition).

| Flag | Meaning |
|------|---------|
| `Unreached` | Default. Byte not yet classified. |
| `Opcode` | Start of a 65816 instruction. |
| `Operand` | Continuation byte of the preceding opcode. |
| `Data8` | Generic 8-bit data. |
| `Graphics` | 8-bit data interpreted as tile graphics. |
| `Music` | 8-bit data interpreted as audio. |
| `Empty` | 8-bit filler/padding. |
| `Data16` | Generic 16-bit (2-byte) data. |
| `Pointer16` | Lower 16 bits of a pointer; bank from `DataBank`. |
| `Data24` | Generic 24-bit (3-byte) data. |
| `Pointer24` | Full 24-bit pointer. |
| `Data32` | Generic 32-bit (4-byte) data. |
| `Pointer32` | 24-bit pointer followed by a filler byte. |
| `Text` | 8-bit ASCII text data. |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:128-147]()

---

## Menus

### File Menu

| Item | Action |
|------|--------|
| New Project | Opens ROM selection dialog → Import ROM dialog |
| Open Project | Opens an existing `.diz` or `.dizraw` project file |
| Save / Save As | Saves the current project |
| Export Disassembly | Opens `ILogCreatorSettingsEditorView` |
| Exit | Closes the application |

### Tools Menu

| Item | Action |
|------|--------|
| Visual Map | Opens the Visual Map view |
| Constants | Changes the display base for the raw byte column (hex / decimal / binary) |
| Options → Move With Step | Toggle: when enabled, the selection advances to the byte after the last modified byte after auto-step or mark-many |

### Edit Menu

Accessible options include selecting the active `FlagType` marker via **Edit → Select Marker**, and the misalignment/in-out-point utilities described below.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:26-36]()

---

## New Project Workflow

```mermaid
sequenceDiagram
    participant User
    participant MainWindow["MainWindow"]
    participant ImportRomDialog["IImportRomDialogView"]
    participant IImportRomDialogController
    participant SnesRomImportSettingsBuilder["ISnesRomImportSettingsBuilder"]
    participant SnesProjectFactory["SnesProjectFactoryFromRomImportSettings"]

    User->>MainWindow: "File → New Project"
    MainWindow->>ImportRomDialog: "ShowAndWaitForUserToConfirmSettings()"
    ImportRomDialog->>IImportRomDialogController: "PromptUserForImportOptions()"
    IImportRomDialogController->>SnesRomImportSettingsBuilder: "auto-detect RomMapMode"
    SnesRomImportSettingsBuilder-->>ImportRomDialog: "populate ROM name, mode, vectors"
    User->>ImportRomDialog: "select map mode, check vector table entries"
    ImportRomDialog-->>IImportRomDialogController: "confirmed settings"
    IImportRomDialogController->>SnesProjectFactory: "Read(ImportRomSettings)"
    SnesProjectFactory-->>MainWindow: "new Project with RomBytes, labels, header flags"
```

Steps from the user's perspective:

1. **Select ROM file** — file picker dialog opens.
2. **Import ROM dialog** — shows ROM internal name, auto-detected mapping mode (LoROM, HiROM, ExHiROM, ExLoROM, SA-1, SuperFX), and a table of CPU vector table entries.
3. **Mapping mode** — user can override if auto-detection is wrong. The internal ROM name updates to confirm the correct mode.
4. **Vector table checkboxes** — checking a vector auto-generates a label at the vector's target address (e.g. `Native_NMI`).
5. **Header flags checkbox** — if checked, flags the entire SNES internal header region automatically.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:48-66](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:101-108]()

---

## Keyboard Shortcuts

### Stepping

| Key | Action |
|-----|--------|
| `S` | **Step** — mark current byte as opcode + operands, advance to next instruction |
| `I` | **Step In** — step and jump to the intermediate address of the current instruction |
| `A` | **Auto Step (Safe)** — step automatically, follow jumps/calls, stop on ambiguity |
| `Ctrl+A` | **Auto Step (Harsh)** — step linearly through bytes regardless of jumps, asks for a count |

**Auto Step (Safe)** (`AutoStepSafe` / `AutoStepper65816`) simulates execution: follows jumps, saves/restores the call stack and P register, stops at indirect jumps, infinite loops, risky opcodes, or already-marked bytes.

**Auto Step (Harsh)** (`AutoStepHarsh`) marks bytes linearly without regard to control flow. It updates M and X flags on REP/SEP, overwrites existing flags, and requires a user-specified byte count.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:204-250]()

### Navigation (Goto)

| Key | Action |
|-----|--------|
| `Ctrl+G` | Open Goto dialog (enter SNES address or ROM offset, hex or decimal) |
| `T` | Jump to the intermediate address of the selected instruction |
| `U` | Jump to the first unreached byte in the ROM |
| `H` | Jump to the nearest unreached block before the current address |
| `N` | Jump to the nearest unreached block after the current address |
| `F3` | Jump to the next **Unreached In Point** (useful after tracelog import) |
| `Alt+←` / `Alt+→` | Navigate backward/forward through address history |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:254-274]()

### Marking

| Key | Action |
|-----|--------|
| `K` | Mark current byte (and implied continuation bytes) with the selected `FlagType` |
| `Ctrl+K` | Open **Mark Many** window — mark a range by SNES address or ROM offset |
| `B` | Jump cursor to the Data Bank cell of the selected row |
| `D` | Jump cursor to the Direct Page cell |
| `M` | Jump cursor to the M flag cell |
| `X` | Jump cursor to the X flag cell |
| `Ctrl+B/D/M/X` | Open Mark Many with that register pre-selected |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:277-292]()

### Labels and Comments

| Key | Action |
|-----|--------|
| `L` | Move cursor focus to the Label cell of the selected row |
| `C` | Move cursor focus to the Comment cell |

Valid label characters are `a-z A-Z 0-9 _`. Invalid characters are converted to `_`. Sublabels (`.foo`) and relative labels (`+`/`-`) are not supported.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:296-314]()

### Maintenance Utilities

| Key | Action |
|-----|--------|
| `Ctrl+F` | Open **Fix Misaligned Flags** window — scans for or auto-fixes flag misalignments |
| `Ctrl+P` | Open **Rescan for In/Out Points** window — clears all `InOutPoint` flags and regenerates from current `FlagType` assignments |

Sources: [Diz.App.Winforms/dist/docs/HELP.md:318-358]()

---

## Secondary Windows

### Goto Window

Accepts a SNES address or ROM file offset in either hex or decimal. Navigates the main grid to that byte.

### Mark Many Window (`IMarkManyView`)

Opened via `Ctrl+K` or `Ctrl+B/D/M/X`. Configures a `MarkCommand.MarkManyProperty` and a target value, then applies it across a user-specified address range. Range endpoints can be given as start+end or start+length. The view interface is `IMarkManyView<TDataSource>` ([Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:43-52]()).

### Label List Window (`ILabelEditorView`)

Shows all labels in the project as a sortable two-column table (SNES address, label name). Supports:

- **Jump to** — navigates the main window to the label's address.
- **Import** — loads labels from a `.csv` file (format: `snes_address,label_name`) or from a BSNES symbol file.
- **Export** — writes all labels to a `.csv` file in the same format.
- **Inline editing** — double-click a row to edit; `Del` to remove; append a row to add new labels.
- **Duplicate detection** — rows with duplicate label names are highlighted in yellow.

The `ILabelEditorView` interface exposes `PromptForCsvFilename()`, `ShowLineItemError()`, `SetProjectController()`, `RepopulateFromData()`, `RebindProject()`, and several `FocusOrCreateLabel*` methods ([Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:79-93]()).

### Export Disassembly Window (`ILogCreatorSettingsEditorView`)

Configures `LogWriterSettings` and invokes the `LogCreator` pipeline. Key options:

- **Output format string** — percent-delimited column tokens (`%label%`, `%code%`, `%pc%`, `%bytes%`, `%ia%`, `%comment%`, `%b%`, `%d%`, `%m%`, `%x%`) with optional `:length` alignment suffixes.
- **Unlabeled instructions** — Create All / In Points Only / None.
- **Bank structure** — single file or one file per bank (generates `main.asm` + `labels.asm`).
- **Max data bytes per line** — controls line grouping of data directives.
- **Generate all labels** — outputs `labels.csv` and `all-labels.txt` for labels not referenced in code.

See [Assembly Export](#7.2) for the full format specification.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:473-530](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:119-131]()

### Visual Map Window

A graphical overview of the entire ROM showing which bytes are marked as which `FlagType`. Used to judge disassembly coverage at a glance and to observe real-time updates during live tracelog capture (see [Emulator Data Import](#9)).

### About Window

Displays the multi-line build description from `AppVersionInfo.GetVersionInfo(FullDescription)`, including git tag, branch, commit date, and save-format version ([Diz.App.Winforms/AppVersionInfo.cs:13-29]()).

### Region Editor Window (`IRegionListView`)

Lists the project's `IRegion` objects (SNES address ranges with names, export-to-separate-file flags, and priority). Bound to the `Data.Regions` observable collection ([Diz.Core/model/snes/Data.cs:71-76]()).

---

## hardware_registers.csv Label Import

The distribution package ships a pre-built label file at [Diz.App.Winforms/dist/docs/hardware_registers.csv](). Its format matches the Label List import format exactly:

```
snes_address,label_name
002100,SNES_INIDISP
002101,SNES_OBJSEL
...
```

Importing this file via the Label List window's **Import** button populates all standard SNES hardware register addresses ($2100–$437A) with their canonical names. This is an optional convenience step, not automatic.

Sources: [Diz.App.Winforms/dist/docs/hardware_registers.csv:1-192](), [Diz.App.Winforms/dist/docs/HELP.md:445-458]()

---

## Comment Special Directives

Comments support a `!!` prefix for special code-generation directives. These are parsed at export time by the `LogCreator` pipeline.

| Directive | Effect |
|-----------|--------|
| `!!n` | Suppress label generation for this line and its IA destination |
| `!!o [text]` | Override the instruction operand text in the output with `[text]` |
| `!!is` | Mark the start of an `incsrc` region (requires a label on the same line) |
| `!!ie` | Mark the end of an `incsrc` region |

These directives are experimental and have minimal validation.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:575-640]()

---

## Window Relationship Diagram

The diagram below maps user-visible window names to their controller and view interfaces in code.

```mermaid
graph LR
    MainGrid["Main Grid Window"]
    VisualMap["Visual Map"]
    LabelList["Label List Window"]
    GotoWin["Goto Window"]
    MarkMany["Mark Many Window"]
    ExportDis["Export Disassembly Window"]
    ImportRom["Import ROM Dialog"]
    RegionEdit["Region Editor"]
    About["About Window"]

    MainGrid --> IMainGridWindowView["IMainGridWindowView"]
    LabelList --> ILabelEditorView["ILabelEditorView"]
    ExportDis --> ILogCreatorSettingsEditorView["ILogCreatorSettingsEditorView"]
    ExportDis --> ILogCreatorSettingsEditorController["ILogCreatorSettingsEditorController"]
    ImportRom --> IImportRomDialogView["IImportRomDialogView"]
    ImportRom --> IImportRomDialogController["IImportRomDialogController"]
    MarkMany --> IMarkManyView["IMarkManyView"]
    RegionEdit --> IRegionListView["IRegionListView"]
    About --> IFormViewer["IFormViewer"]

    IViewFactory["IViewFactory"] --> IMainGridWindowView
    IViewFactory --> ILabelEditorView
    IViewFactory --> ILogCreatorSettingsEditorView
    IViewFactory --> IImportRomDialogView
    IViewFactory --> IRegionListView
    IViewFactory --> IFormViewer

    IControllerFactory["IControllerFactory"] --> ILogCreatorSettingsEditorController
    IControllerFactory --> IImportRomDialogController
    IControllerFactory --> ILargeFilesReaderController["ILargeFilesReaderController"]
```

Sources: [Diz.Controllers/Diz.Controllers/src/interfaces/Interfaces.cs:62-79](), [Diz.Controllers/Diz.Controllers/src/interfaces/IViewers.cs:79-131]()

---

## Project File Formats

The **File** menu save options produce two file extensions:

| Extension | Format |
|-----------|--------|
| `.diz` | Gzip-compressed XML (equivalent to `.xml.gz`) |
| `.dizraw` | Plain XML (human-readable, git-diff-friendly) |

Neither format embeds the ROM binary. The project file stores a link to the ROM; at load time the ROM is located and verified by checksum and cartridge title. See [Project Files](#6) for the full serialization pipeline.

Sources: [Diz.App.Winforms/dist/docs/HELP.md:551-565]()

---

