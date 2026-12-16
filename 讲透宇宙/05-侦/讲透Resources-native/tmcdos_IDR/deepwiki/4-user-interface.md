<!-- source: DeepWiki mcp.deepwiki.com · repo tmcdos/IDR · page 4 User Interface · fetched 2026-11-16 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Main.dfm](Main.dfm)
- [Main.pas](Main.pas)

</details>



The user interface (UI) of Interactive Delphi Reconstructor (IDR) is built upon Borland Delphi's Visual Component Library (VCL). At its center is the main workstation form, `TFMain`, which coordinates binary analysis displays, hierarchical viewers, interactive editing dialogs, and auxiliary analysis tools. 

This page serves as a high-level parent overview of the IDR front-end architecture. For detailed breakdowns of specific UI subsystems, refer to the respective child pages:
- Main Form Layout and Menus: [Main Form Layout and Menus](#4.1)
- Viewers (Code, Classes, Types, Strings, Forms): [Viewers: Code, Classes, Types, Strings, Forms](#4.2)
- Editing Dialogs: [Editing Dialogs](#4.3)
- Auxiliary Dialogs and Tools UI: [Auxiliary Dialogs and Tools UI](#4.4)

```mermaid
graph TD
    UI[""TFMain Workstation Form (Main.pas)""] --> InfoPanes[""Information Panes (pcInfo)""]
    UI --> WorkArea[""Work Area Viewers (pcWorkArea)""]
    UI --> Menus[""Main & Context Menus (TMainMenu, TPopupMenu)""]
    
    InfoPanes --> Units[""vtUnit (VirtualStringTree)""]
    InfoPanes --> RTTI[""vtRTTI (VirtualStringTree)""]
    InfoPanes --> Procs[""vtProc (VirtualStringTree)""]

    WorkArea --> CodeV[""CodeViewer (tsCodeView)""]
    WorkArea --> ClassV[""ClassViewer (tsClassView)""]
    WorkArea --> StringV[""StringViewer (tsString)""]
    WorkArea --> FormV[""FormViewer (tsForms)""]
    WorkArea --> MapV[""MapViewer (tsMap)""]
```
Sources: `[Main.pas:12-195]`, `[Main.dfm:1-242]`

---

## 4.1 Main Form Layout and Menus

The primary workstation window (`TFMain`) is structured using resizable splitter panels, tabbed notebook controls (`TPageControl`), and high-performance virtual tree views (`TVirtualStringTree`). The layout divides the screen into navigation panes (`pcInfo`) on the left and active analysis workspaces (`pcWorkArea`) on the right. 

Main menu strips (`TMainMenu`) and context menus (`TPopupMenu`) provide access to project loading, disassembly navigation, search facilities, and exporter tools. The main form also maintains a Most Recently Used (MRU) project and executable history list for fast session restoration.

For full technical details on layout panes, keyboard shortcuts, and menu hierarchies, see [Main Form Layout and Menus](#4.1).

Sources: `[Main.pas:20-56]`, `[Main.dfm:1-242]`

---

## 4.2 Viewers: Code, Classes, Types, Strings, Forms

IDR provides specialized viewers tailored to Delphi binary structures:
- **CodeViewer**: Disassembly and decompilation listings rendered in `lbCode` with cross-reference panels (`lbCXrefs`, `lbSXrefs`, `lbNXrefs`) `[Main.pas:26, 58, 107, 145]`.
- **ClassViewer**: Hierarchical VMT and class browser rendered via `tvClassesFull` and `tvClassesShort` `[Main.pas:38, 60]`.
- **Type/RTTI & Name Viewers**: Fast tabular and tree displays (`vtRTTI`, `vtName`, `vtString`) backed by VirtualStringTree components `[Main.pas:179-181]`.
- **FormViewer**: Component tree and property inspection for Delphi form resources (`lbForms`) `[Main.pas:54]`.

For implementation specifics of each viewer, rendering hooks, and navigation behaviors, see [Viewers: Code, Classes, Types, Strings, Forms](#4.2).

Sources: `[Main.pas:26-61]`, `[Main.dfm:48-242]`

---

## 4.3 Editing Dialogs

Interactive modification of disassembled and reconstructed metadata is handled through dedicated modal forms and popup editors. Users can redefine function signatures, adjust return types and calling conventions, rename local variables, and modify record or class field layouts. These edits update the in-memory symbol tables and propagate changes across the decompiler and code viewers.

For details on prototype editors, field editors, and input forms, see [Editing Dialogs](#4.3).

Sources: `[Main.pas:83]`, `[Main.pas:100]`, `[Main.pas:184]`

---

## 4.4 Auxiliary Dialogs and Tools UI

Supplemental tools extend the capabilities of the core analysis engine. These include auxiliary UI dialogs such as the About box, Legend dialog for disassembly flags, Hex-to-Double floating-point converter, active process dumper, and the plugin manager interface.

For a complete breakdown of auxiliary forms, helper utilities, and plugin integration UI, see [Auxiliary Dialogs and Tools UI](#4.4).

Sources: `[Main.pas:109]`, `[Main.pas:133]`, `[Main.pas:146]`, `[Main.pas:169]`

---

```mermaid
graph TD
    User[""User Action / Event""] --> Main[""TFMain (Main.pas)""]
    Main --> CodeView[""CodeViewer (lbCode)""]
    Main --> ClassView[""ClassViewer (tvClassesFull)""]
    Main --> Dialogs[""Editing & Auxiliary Dialogs""]
    
    CodeView --> Disasm[""Disassembler Engine (Disasm.pas)""]
    ClassView --> Infos[""Metadata Engine (Infos.pas)""]
    Dialogs --> KB[""Knowledge Base (KnowledgeBase.pas)""]
```
Sources: `[Main.pas:12-195]`, `[Main.dfm:1-242]`

---

