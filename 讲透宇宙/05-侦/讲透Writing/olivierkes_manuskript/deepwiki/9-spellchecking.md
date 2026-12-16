<!-- source: DeepWiki mcp.deepwiki.com · repo olivierkes/manuskript · page 9 Spellchecking · fetched 2026-11-12 -->

# Spellchecking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- manuskript/functions/spellchecker.py
- manuskript/ui/exporters/manuskript/plainTextSettings.py
- manuskript/ui/exporters/manuskript/plainTextSettings_ui.py
- manuskript/ui/exporters/manuskript/plainTextSettings_ui.ui
- manuskript/ui/highlighters/MMDHighlighter.py
- manuskript/ui/highlighters/__init__.py
- manuskript/ui/highlighters/basicHighlighter.py
- manuskript/ui/highlighters/markdownEnums.py
- manuskript/ui/highlighters/markdownHighlighter.py
- manuskript/ui/highlighters/markdownTokenizer.py
- manuskript/ui/views/MDEditCompleter.py
- manuskript/ui/views/MDEditView.py
- manuskript/ui/views/textEditView.py

</details>



This page documents the spellchecking subsystem: the `Spellchecker` manager, the `BasicDictionary` abstract interface, all backend implementations, the supporting data types, and how spell checking is wired into the text editor and syntax highlighter. For information about how the text editor and highlighter work in general, see [Text Editing and Markdown Highlighting](#5.3).

---

## Overview

Spellchecking in Manuskript is built around a **pluggable backend** model. A single `Spellchecker` manager class acts as a registry and factory. Backend implementations — one per supported library — are registered at module load time. At runtime, `Spellchecker.getDictionary()` selects the appropriate backend, instantiates it, and caches it. The returned object is used directly by `textEditView` and `BasicHighlighter` to underline errors and present correction menus.

All implementation code lives in `manuskript/functions/spellchecker.py`. Integration with the editor is in `manuskript/ui/views/textEditView.py` and `manuskript/ui/highlighters/basicHighlighter.py`.

---

## Class Hierarchy

**Architecture: Class relationships in the spellchecking system**

```mermaid
classDiagram
    class Spellchecker {
        +dictionaries: dict
        +implementations: list
        +registerImplementation(impl)
        +isInstalled() bool
        +availableLibraries() list
        +availableDictionaries() OrderedDict
        +getDefaultDictionary() str
        +getDictionary(dictionary) BasicDictionary
        +normalizeDictName(lib, dictionary) str
    }

    class BasicDictionary {
        <<abstract>>
        +_lang: str
        +_customDict: set
        +checkText(text) list
        +isMisspelled(word) bool
        +getSuggestions(word) list
        +findSuggestions(text, start, end) list
        +isCustomWord(word) bool
        +addWord(word)
        +removeWord(word)
        +getCustomDictionaryPath() str
        +_saveCustomDict()
    }

    class EnchantDictionary {
        +_dict: enchant.DictWithPWL
        +isMisspelled(word) bool
        +getSuggestions(word) list
    }

    class PySpellcheckerDictionary {
        +_dict: SpellChecker
        +isMisspelled(word) bool
        +getSuggestions(word) list
    }

    class SymSpellDictionary {
        +CUSTOM_COUNT: int
        +DISTANCE: int
        +_dict: SymSpell
        +isMisspelled(word) bool
        +getSuggestions(word) list
        +getCachedDictionaryPath() str
    }

    class LanguageToolDictionary {
        +_tool: LanguageTool
        +_cache: dict
        +checkText(text) list
        +isMisspelled(word) bool
        +findSuggestions(text, start, end) list
    }

    class BasicMatch {
        +start: int
        +end: int
        +locqualityissuetype: str
        +replacements: list
        +msg: str
        +getWord(text) str
    }

    class LanguageToolCache {
        +_length: int
        +_matches: list
        +getMatches() list
        +update(tool, text)
    }

    BasicDictionary <|-- EnchantDictionary
    BasicDictionary <|-- PySpellcheckerDictionary
    BasicDictionary <|-- SymSpellDictionary
    BasicDictionary <|-- LanguageToolDictionary
    Spellchecker --> BasicDictionary : "getDictionary()"
    LanguageToolDictionary --> LanguageToolCache : "caches checks"
    BasicDictionary ..> BasicMatch : "checkText() returns"
    LanguageToolDictionary ..> BasicMatch : "checkText() returns"
```

Sources: [manuskript/functions/spellchecker.py:43-701]()

---

## The `Spellchecker` Manager

`Spellchecker` is a static-only class. It holds two class-level attributes:

| Attribute | Type | Purpose |
|---|---|---|
| `dictionaries` | `dict` | Cache of already-instantiated `BasicDictionary` objects, keyed by `"lib:name"` |
| `implementations` | `list` | Ordered list of registered `BasicDictionary` subclasses |

### Registration

Backends register themselves by calling `Spellchecker.registerImplementation(impl)` at module import time. The order of registration determines priority: the first installed library found wins when no library is explicitly specified.

[manuskript/functions/spellchecker.py:697-701]()

```
Spellchecker.registerImplementation(EnchantDictionary)         # priority 1
Spellchecker.registerImplementation(SymSpellDictionary)        # priority 2
Spellchecker.registerImplementation(PySpellcheckerDictionary)  # priority 3
Spellchecker.registerImplementation(LanguageToolDictionary)    # priority 4
```

### Dictionary Resolution

`getDictionary(dictionary)` accepts a string of the form `"LibraryName:locale"` (e.g., `"PyEnchant:en_US"`). If no library prefix is given, it assumes the first registered implementation. It returns a cached instance if one exists, otherwise instantiates the matching implementation and caches it.

[manuskript/functions/spellchecker.py:107-130]()

### Key Static Methods

| Method | Returns | Description |
|---|---|---|
| `isInstalled()` | `bool` | True if any registered implementation is available |
| `availableLibraries()` | `list[str]` | Names of all installed backends |
| `availableDictionaries()` | `OrderedDict` | Maps library name → list of available locale strings |
| `getDefaultDictionary()` | `str` | First available default, as `"lib:locale"` |
| `getLibraryURL(lib)` | `str` | URL for a given library name |
| `normalizeDictName(lib, name)` | `str` | Produces canonical `"lib:name"` cache key |

Sources: [manuskript/functions/spellchecker.py:43-130]()

---

## `BasicDictionary` — The Abstract Interface

All backends extend `BasicDictionary`. Subclasses must implement `getLibraryName()`, `isInstalled()`, `getDefaultDictionary()`, `availableDictionaries()`, `isMisspelled()`, and `getSuggestions()`.

### Custom Dictionary

`BasicDictionary.__init__` loads a per-language custom word list from a gzip-compressed JSON file at `getCustomDictionaryPath()`. This path resolves to `<writablePath>/resources/dictionaries/<LibraryName>/<lang>.json.gz`.

Words added via `addWord()` are stored in `self._customDict` (a `set`) and persisted via `_saveCustomDict()`. `isCustomWord(word)` checks `self._customDict` directly (case-insensitive).

[manuskript/functions/spellchecker.py:143-278]()

### `checkText(text)` — Core Spell Scan

`BasicDictionary.checkText` scans a block of text using the regex pattern `r'(?iu)((?:[^_\W]|\')+)[^A-Za-z0-9\']'` to extract word-like tokens. For each token, it calls `isMisspelled()`. False positives from leading apostrophes are filtered with a second pattern. Any misspelled, non-custom word produces a `BasicMatch` appended to the result list.

[manuskript/functions/spellchecker.py:188-230]()

### `findSuggestions(text, start, end)` — Position-Based Lookup

Used by the editor to check a specific text range (e.g., a word under the cursor). Returns a list of `BasicMatch` objects. The `LanguageToolDictionary` override additionally checks for overlapping LanguageTool matches across the whole text.

[manuskript/functions/spellchecker.py:238-248]()

---

## `BasicMatch` — Error Descriptor

Each error returned from `checkText` or `findSuggestions` is a `BasicMatch` instance.

| Field | Type | Description |
|---|---|---|
| `start` | `int` | Start index in the text string |
| `end` | `int` | End index in the text string |
| `locqualityissuetype` | `str` | Error category (e.g., `'misspelling'`, `'grammar'`, `'style'`) |
| `replacements` | `list[str]` | Suggested corrections |
| `msg` | `str` | Human-readable description (used for tooltips) |

The `locqualityissuetype` field mirrors the [ITS Issue Type](https://www.w3.org/TR/its20/#lqissue-typevalues) vocabulary used by LanguageTool. For the basic backends, this is always `'misspelling'`. LanguageTool matches map to a wider set of categories.

Sources: [manuskript/functions/spellchecker.py:132-141]()

---

## Backend Implementations

**Architecture: Backend selection and data flow**

```mermaid
flowchart TD
    caller["textEditView or BasicHighlighter"]
    manager["Spellchecker.getDictionary(dictionary)"]
    cache{"dictionaries cache hit?"}
    enchant["EnchantDictionary\n(pyenchant)"]
    symspell["SymSpellDictionary\n(symspellpy >= 6.3.8)"]
    pyspell["PySpellcheckerDictionary\n(pyspellchecker)"]
    lt["LanguageToolDictionary\n(language_tool_python + Java)"]
    result["BasicDictionary instance"]

    caller --> manager
    manager --> cache
    cache -- "yes" --> result
    cache -- "no" --> enchant
    cache -- "no" --> symspell
    cache -- "no" --> pyspell
    cache -- "no" --> lt
    enchant --> result
    symspell --> result
    pyspell --> result
    lt --> result
    result --> caller
```

Sources: [manuskript/functions/spellchecker.py:107-130]()

### `EnchantDictionary`

- **Library**: `pyenchant`
- **`isMisspelled`**: delegates to `enchant.DictWithPWL.check()`
- **`getSuggestions`**: delegates to `enchant.DictWithPWL.suggest()`
- **Custom dict**: uses Enchant's personal word list (PWL) mechanism; custom dict stored as a plain `.txt` file (not gzip), since Enchant manages the file itself
- **`isCustomWord`**: uses `self._dict.is_added()` rather than the in-memory set
- **`addWord` / `removeWord`**: calls `self._dict.add()` / `self._dict.remove()`

[manuskript/functions/spellchecker.py:281-340]()

### `PySpellcheckerDictionary`

- **Library**: `pyspellchecker`
- **Dictionaries**: reads bundled `*.json.gz` files from the `pyspellchecker` package's `resources/` folder; locale is the two-letter language code (e.g., `en`)
- **`isMisspelled`**: `len(self._dict.unknown([word])) > 0`
- **`getSuggestions`**: uses `self._dict.candidates(word)`, filtering out the input word itself
- **Custom words**: loaded via `self._dict.word_frequency.load_words()`

[manuskript/functions/spellchecker.py:342-401]()

### `SymSpellDictionary`

- **Library**: `symspellpy` (minimum version 6.3.8)
- **Algorithm**: Symmetric Delete spelling correction; `DISTANCE = 2`
- **Dictionary source**: builds from `pyspellchecker`'s JSON if available, serializes a cache to `<lang>.sym` via `save_pickle()` for fast subsequent loads
- **`isMisspelled`**: calls `self._dict.lookup(word, Verbosity.TOP)` and checks `distance == 0`; tries both lowercase and original case to handle proper nouns
- **`getSuggestions`**: uses `lookup_compound` and `lookup(Verbosity.CLOSEST)`, respects all-caps and initial-caps
- **`removeWord`**: uses `delete_dictionary_entry()` (added in symspellpy 6.3.8)

[manuskript/functions/spellchecker.py:402-502]()

### `LanguageToolDictionary`

- **Library**: `language_tool_python` (or the older `language_check`)
- **Requirement**: Java must be installed and on `PATH`; `isInstalled()` runs `os.system('java -version')` to verify
- **Capability**: full grammar and style checking, not just spelling. Returns matches with varied `locqualityissuetype` values
- **`checkText`**: caches results in `self._cache` keyed by `hash(text)`. Uses `LanguageToolCache`, which re-checks when text length changes. Filters custom words from misspelling matches
- **`findSuggestions`**: scans all cached matches for overlap with the requested `[start, end]` range
- **Shared tool**: `_tool` is a class-level `LanguageTool` instance shared across all `LanguageToolDictionary` instances

[manuskript/functions/spellchecker.py:504-694]()

### Backend Comparison

| Implementation | Library | Locale format | Grammar checking | Java required | Dictionary source |
|---|---|---|---|---|---|
| `EnchantDictionary` | `pyenchant` | `en_US` | No | No | System dictionaries |
| `SymSpellDictionary` | `symspellpy` | `en` | No | No | pyspellchecker JSON |
| `PySpellcheckerDictionary` | `pyspellchecker` | `en` | No | No | Bundled JSON.gz |
| `LanguageToolDictionary` | `language_tool_python` | `en-US` | Yes | Yes | LanguageTool server |

---

## Integration with `textEditView`

**Architecture: Spellcheck calls from textEditView**

```mermaid
sequenceDiagram
    participant TEV as "textEditView"
    participant SC as "Spellchecker"
    participant Dict as "BasicDictionary"
    participant BH as "BasicHighlighter"

    TEV->>SC: "getDictionary(currentDict)"
    SC-->>TEV: "self._dict (BasicDictionary)"

    Note over TEV: "On mouse move"
    TEV->>Dict: "findSuggestions(text, start, end)"
    Dict-->>TEV: "[BasicMatch, ...]"
    TEV->>TEV: "showTooltip(match.msg)"

    Note over TEV: "On right-click"
    TEV->>Dict: "findSuggestions(text, start, end)"
    Dict-->>TEV: "[BasicMatch, ...]"
    TEV->>TEV: "build SpellAction menu items"

    Note over TEV: "User picks suggestion"
    TEV->>TEV: "correctWord(word)"

    Note over TEV: "User adds word"
    TEV->>Dict: "addWord(word)"
    TEV->>BH: "highlighter.rehighlight()"

    Note over BH: "On each block"
    BH->>Dict: "checkText(text)"
    Dict-->>BH: "[BasicMatch, ...]"
    BH->>BH: "setFormat(WaveUnderline)"
```

Sources: [manuskript/ui/views/textEditView.py:80-86](), [manuskript/ui/views/textEditView.py:398-416](), [manuskript/ui/views/textEditView.py:440-467](), [manuskript/ui/views/textEditView.py:505-701]()

### Initialization

In `textEditView.__init__`, if `spellcheck` is `True` (falling back to `settings.spellcheck`), the constructor calls `Spellchecker.getDictionary(self.currentDict)` and stores the result in `self._dict`. If no dictionary is available, `self.spellcheck` is set to `False`.

[manuskript/ui/views/textEditView.py:46-88]()

### Dictionary Switching

`setDict(d)` updates `self.currentDict`, fetches a new dictionary from `Spellchecker`, and triggers `highlighter.rehighlight()` to reapply all underlines.

`toggleSpellcheck(v)` enables or disables spellchecking at runtime, similarly calling `getDictionary` if enabling and rehighlighting.

[manuskript/ui/views/textEditView.py:398-416]()

### Tooltip on Hover

`mouseMoveEvent` calls `self._dict.findSuggestions(text, cursor.selectionStart(), cursor.selectionEnd())`. If matches are found, the first match's `msg` field is word-wrapped to 48 characters and shown as a `QToolTip`.

[manuskript/ui/views/textEditView.py:440-467]()

### Right-Click Context Menu

`createStandardContextMenu` builds spell-check entries at the top of the standard Qt context menu:

- If `locqualityissuetype == 'misspelling'`: shows a "Spelling Suggestions" submenu with `SpellAction` items, plus an "Add to dictionary" action
- Otherwise (grammar/style issues from LanguageTool): shows the error `msg` as section headers and a "Correction Suggestions" submenu
- For words already in the custom dictionary: shows a "Remove from custom dictionary" action

`SpellAction` is an inner `QAction` subclass that emits a `correct` signal carrying the selected text string; this connects to `correctWord(word)`, which replaces the current cursor selection.

[manuskript/ui/views/textEditView.py:494-701]()

---

## Integration with `BasicHighlighter`

`BasicHighlighter.highlightBlockAfter` is called after all other highlighting for each text block. If `self.editor.spellcheck` is `True` and `self.editor._dict` is set, it calls `self.editor._dict.checkText(textedText)`.

A small hack adds a trailing space to any line where the cursor is not positioned — this prevents the spellchecker from underlining a word while the user is still typing it.

[manuskript/ui/highlighters/basicHighlighter.py:172-193]()

For each `BasicMatch` returned, the highlighter looks up the `locqualityissuetype` in `self._errorColors` and applies a `WaveUnderline` in the appropriate color:

| Issue type | Default color |
|---|---|
| `misspelling` | Red (`#FF0000`) |
| `grammar` | Blue (`#0000FF`) |
| `style` | Lime (`#00FF00`) |
| `typographical` | Yellow (`#FFFF00`) |
| `duplication` | Cyan (`#00FFFF`) |
| *(others)* | See `_errorColors` dict |

The `misspelling` color is user-configurable: `textEditView.loadFontSettings()` calls `self.highlighter.setMisspelledColor(QColor(opt["misspelled"]))`.

[manuskript/ui/highlighters/basicHighlighter.py:28-63](), [manuskript/ui/views/textEditView.py:248-252]()

`MarkdownHighlighter` exposes `setSpellCheckEnabled(enabled)` and a `spellCheckEnabled` flag. Its `doHighlightBlock` calls `self.spellCheck(text)` when enabled.

[manuskript/ui/highlighters/markdownHighlighter.py:619-621](), [manuskript/ui/highlighters/markdownHighlighter.py:233-234]()

---

## Custom Dictionary Storage

Each `BasicDictionary` subclass stores custom words at a path derived from `getResourcesPath()`:

```
<writablePath>/resources/dictionaries/<LibraryName>/<lang>.json.gz
```

For `EnchantDictionary`, the custom dict path is a plain text file (`.txt`) managed by Enchant's PWL system rather than the gzip JSON approach.

[manuskript/functions/spellchecker.py:265-278](), [manuskript/functions/spellchecker.py:339-340]()

---

## Settings Integration

Two keys in `settings` are relevant:

| Key | Purpose |
|---|---|
| `settings.spellcheck` | Global boolean; used as default in `textEditView.__init__` |
| `settings.dict` | Default dictionary string in `"lib:locale"` format |

These are read in `textEditView.__init__`:

[manuskript/ui/views/textEditView.py:46-50]()

---

