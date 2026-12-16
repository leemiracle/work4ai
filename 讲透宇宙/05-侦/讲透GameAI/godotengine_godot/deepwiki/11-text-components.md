<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 11 Text Components · fetched 2026-11-12 -->

# Text Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- doc/classes/CodeEdit.xml
- doc/classes/Label.xml
- doc/classes/LabelSettings.xml
- doc/classes/LineEdit.xml
- doc/classes/RichTextLabel.xml
- doc/classes/TextEdit.xml
- editor/editor_log.cpp
- editor/editor_log.h
- scene/gui/code_edit.cpp
- scene/gui/code_edit.h
- scene/gui/label.cpp
- scene/gui/label.h
- scene/gui/line_edit.cpp
- scene/gui/line_edit.h
- scene/gui/rich_text_label.compat.inc
- scene/gui/rich_text_label.cpp
- scene/gui/rich_text_label.h
- scene/gui/text_edit.cpp
- scene/gui/text_edit.h
- scene/resources/label_settings.cpp
- scene/resources/label_settings.h

</details>



This page provides a high-level overview of the text rendering and editing components available in Godot's scene system, covering their class relationships, internal architecture, and how they connect to the underlying text shaping infrastructure.

**Scope:** This page covers the GUI control classes responsible for displaying and editing text: `TextEdit`, `CodeEdit`, `RichTextLabel`, `Label`, and `LineEdit`, as well as the `TextParagraph` and `TextLine` resources that provide the text shaping abstraction layer they share.

For deep technical details, see the child pages:
- For multiline editing and code editing features, see [TextEdit & CodeEdit](#11.1).
- For text shaping, bidirectional text, and the `TextServer` interface, see [Text Shaping System](#11.2).
- For formatted text, BBCode tags, and custom effects, see [RichTextLabel](#11.3).
- For plain text display and single-line input, see [Label & LineEdit](#11.4).

---

## Component Overview

All text controls extend `Control` from the scene/GUI system. They differ in whether they support editing, formatting, and how they delegate shaping to the text server.

| Class | File | Role |
|---|---|---|
| `TextEdit` | [scene/gui/text_edit.h:40-41]() | Multiline editable plain text |
| `CodeEdit` | [scene/gui/code_edit.h:31-32]() | Multiline code editor, extends `TextEdit` |
| `RichTextLabel` | [scene/gui/rich_text_label.h:50-51]() | Formatted read-only text with BBCode and effects |
| `Label` | [scene/gui/label.h:42-43]() | Non-editable plain text display, single or multiline |
| `LineEdit` | [scene/gui/line_edit.h:36-37]() | Single-line editable text input |
| `TextParagraph` | [scene/resources/text_paragraph.h:39-40]() | Shaped paragraph resource wrapping `TextServer` |
| `TextLine` | [scene/resources/text_line.h:38-39]() | Shaped single line resource wrapping `TextServer` |

Sources: [scene/gui/text_edit.h:40-41](), [scene/gui/code_edit.h:31-32](), [scene/gui/rich_text_label.h:50-51](), [scene/gui/label.h:42-43](), [scene/gui/line_edit.h:36-37]()

---

## Class Hierarchy

Diagram: Text Control Class Inheritance Hierarchy
```mermaid
classDiagram
    class Control["Control"]
    class TextEdit["TextEdit\n(scene/gui/text_edit.h)"]
    class CodeEdit["CodeEdit\n(scene/gui/code_edit.h)"]
    class RichTextLabel["RichTextLabel\n(scene/gui/rich_text_label.h)"]
    class Label["Label\n(scene/gui/label.h)"]
    class LineEdit["LineEdit\n(scene/gui/line_edit.h)"]

    Control <|-- TextEdit
    Control <|-- RichTextLabel
    Control <|-- Label
    Control <|-- LineEdit
    TextEdit <|-- CodeEdit
```

Sources: [scene/gui/text_edit.h:40-41](), [scene/gui/code_edit.h:31-32](), [scene/gui/rich_text_label.h:50-51](), [scene/gui/label.h:42-43](), [scene/gui/line_edit.h:36-37]()

---

## Text Shaping Infrastructure

All controls delegate glyph layout to the `TextServer` singleton. The `TextParagraph` and `TextLine` resource classes provide a higher-level API over the raw `TextServer` RID-based API. Both `TextParagraph` and `TextLine` hold a shaped text `RID` internally and expose operations like `add_string`, `add_object`, `set_width`, and `get_line_count`.

Diagram: Text Shaping System Code Mapping
```mermaid
flowchart TD
    TE["TextEdit\nLine::data_buf\n(Ref<TextParagraph>)"]
    RTL["RichTextLabel\nLine::text_buf\n(Ref<TextParagraph>)"]
    LBL["Label\nParagraph::text_rid\n(RID via TS)"]
    LE["LineEdit\ntext_rid (RID via TS)"]
    CEd["CodeEdit\n(inherits TextEdit)"]
    TP["TextParagraph\n(scene/resources/text_paragraph.h)"]
    TL["TextLine\n(scene/resources/text_line.h)"]
    TSrv["TextServer\n(TS singleton)"]

    TE -->|"uses"| TP
    CEd -->|"inherits"| TE
    RTL -->|"uses"| TP
    RTL -->|"also uses"| TL
    LBL -->|"calls TS directly"| TSrv
    LE -->|"calls TS directly"| TSrv
    TP -->|"delegates via RID"| TSrv
    TL -->|"delegates via RID"| TSrv
```

Sources: [scene/gui/text_edit.h:152-152](), [scene/gui/rich_text_label.h:171-172](), [scene/gui/label.cpp:181-182](), [scene/gui/line_edit.cpp:50-50](), [scene/resources/text_paragraph.h:39-40](), [scene/resources/text_line.h:38-39]()

---

## TextEdit & CodeEdit

`TextEdit` is a scrollable multiline editor that stores content as a `Vector<Line>` inside the private inner class `TextEdit::Text`. Each `Line` owns a `Ref<TextParagraph>` named `data_buf` that holds the shaped representation of the line's raw string [scene/gui/text_edit.h:136-168](). It supports features such as multiple carets [doc/classes/TextEdit.xml:12-12](), gutters [scene/gui/text_edit.h:125-134](), syntax highlighting via `SyntaxHighlighter` [scene/gui/text_edit.h:37-37](), and robust undo/redo operations.

`CodeEdit` extends `TextEdit` to provide specialized features for editing source code, including code folding [scene/gui/code_edit.cpp:77-77](), autocomplete popups [scene/gui/code_edit.cpp:99-105](), parameter hints [scene/gui/code_edit.cpp:111-125](), and symbol tooltip lookups [scene/gui/code_edit.cpp:49-49]().

For details, see [TextEdit & CodeEdit](#11.1).

Sources: [scene/gui/text_edit.h:37-200](), [scene/gui/code_edit.h:31-32](), [scene/gui/code_edit.cpp:48-151]()

---

## RichTextLabel

`RichTextLabel` stores content as a doubly linked list of `Item` objects forming an internal tag stack. Text is organized into paragraph lines stored inside `ItemFrame` container nodes [scene/gui/rich_text_label.h:77-108](). It supports BBCode formatting tags, inline images, custom effects (`RichTextEffect`), clickable meta links, tables, and lists.

For details, see [RichTextLabel](#11.3).

Sources: [scene/gui/rich_text_label.h:50-108](), [scene/gui/rich_text_label.cpp:119-203]()

---

## Label & LineEdit

`Label` displays non-editable plain text, supporting autowrap modes [scene/gui/label.cpp:41-56](), uppercase transformations [scene/gui/label.cpp:99-109](), and reusable styling via `LabelSettings` [scene/resources/label_settings.h:37-38](). 

`LineEdit` provides single-line text input with editing state management [scene/gui/line_edit.cpp:56-90](), IME integration [scene/gui/line_edit.cpp:166-184](), password masking, virtual keyboard control, and alt code special character insertion [doc/classes/LineEdit.xml:12-15]().

For details, see [Label & LineEdit](#11.4).

Sources: [scene/gui/label.h:42-43](), [scene/gui/label.cpp:41-109](), [scene/gui/line_edit.h:36-37](), [scene/gui/line_edit.cpp:56-184]()

---

## Text Shaping System

The underlying text formatting and shaping logic is powered by the `TextServer` interface. The `TextParagraph` and `TextLine` resource classes wrap the server's RID-based primitives to handle complex script layout, bidirectional (BiDi) text ordering, and font fallback chains.

For details, see [Text Shaping System](#11.2).

Sources: [scene/resources/text_paragraph.h:39-40](), [scene/resources/text_line.h:38-39]()

---

