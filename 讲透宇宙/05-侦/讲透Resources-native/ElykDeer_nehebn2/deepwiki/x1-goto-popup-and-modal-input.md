<!-- source: DeepWiki mcp.deepwiki.com · repo ElykDeer/nehebn2 · extra page Goto Popup and Modal Input · fetched 2026-11-16 -->

# Goto Popup and Modal Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/BinaryNinjaContext.py](components/BinaryNinjaContext.py)
- [settings.json](settings.json)

</details>



### Purpose and Scope
This page details the implementation and data flow of the modal Goto popup mechanism within `BinaryNinjaContext` [components/BinaryNinjaContext.py:20-172](). It covers keyboard event interception, the 12-character input buffer management, safe expression evaluation via `eval()`, view-specific offset resets, and curses pad rendering.

---

### Activation and State Transition
When the user presses the goto shortcut (defined as `g` in [settings.json:25]()) while no other popup is active (`self.popup == BinaryNinjaContext.Popup.NONE`), `BinaryNinjaContext.parseInput()` intercepts the key event [components/BinaryNinjaContext.py:125-129](). 

Upon triggering, the application transitions its internal popup state to `BinaryNinjaContext.Popup.GOTO`, allocates a 12-character array initialized with underscores (`['_'] * 12`), and sets the text cursor to index `0`.

```mermaid
graph TD
    A["User Key Event: 'g'"] --> B["BinaryNinjaContext.parseInput()"]
    B --> C{"self.popup == NONE?"}
    C -- Yes --> D["Set self.popup = Popup.GOTO"]
    D --> E["Initialize self.gotoInput = ['_'] * 12"]
    D --> F["Initialize self.gotoCursor = 0"]
    C -- No --> G["Route to active view"]

    sub-graph Code Entities
    B --- B_CODE["components/BinaryNinjaContext.py:103-137"]
    D --- D_CODE["components/BinaryNinjaContext.py:126"]
    E --- E_CODE["components/BinaryNinjaContext.py:127"]
    F --- F_CODE["components/BinaryNinjaContext.py:128"]
    end
```
*Figure 1: Goto Popup Activation Flow and Code Mappings*

Sources: `components/BinaryNinjaContext.py:103-137`, `settings.json:25`

---

### Input Processing and Cursor Management
Once `self.popup` is set to `Popup.GOTO`, all subsequent key events are routed directly to `BinaryNinjaContext.parseInput_popup_goto(key)` [components/BinaryNinjaContext.py:55-102](). 

The buffer handles several key command types:
1. **Backspace (`KEY_BACKSPACE`)**: Decrements `self.gotoCursor`, replaces the character at the new cursor position with `_`. If the cursor is already at `0`, it dismisses the popup entirely and deletes temporary input attributes [components/BinaryNinjaContext.py:56-63]().
2. **Horizontal Arrows (`KEY_LEFT` / `KEY_RIGHT`)**: Adjusts `self.gotoCursor` within the bounds of the input buffer [components/BinaryNinjaContext.py:88-94]().
3. **Character Typing**: Inserts the typed character into `self.gotoInput[self.gotoCursor]`, increments `self.gotoCursor`, and pads trailing positions with `_` [components/BinaryNinjaContext.py:95-102]().

Sources: `components/BinaryNinjaContext.py:55-102`

---

### Address Evaluation and View Reset
Confirming input (via `confirm`, mapped to `\n` in [settings.json:26]()) triggers expression evaluation in `parseInput_popup_goto()` [components/BinaryNinjaContext.py:65-87](). 

The active portion of `self.gotoInput` is joined and evaluated using Python's built-in `eval()` function [components/BinaryNinjaContext.py:67](). If the result evaluates to an integer, `BinaryNinjaContext` updates its global position pointer `self.pos` and resets view-specific offsets depending on the active `BinaryView` mode:

* **Linear View**: Updates `self.pos`, resets `self.currentView.cursorOffset = 0`, and reloads linear disassembly via `self.currentView.loadLinearDisassembly()` [components/BinaryNinjaContext.py:70-73]().
* **Hex View**: Updates `self.pos`, resets `self.currentView.hexOffset = 0`, updates `self.currentView.hexCursor = self.pos`, and reloads hex lines via `self.currentView.loadHexLines()` [components/BinaryNinjaContext.py:74-78]().
* **CFG View**: Updates `self.pos` [components/BinaryNinjaContext.py:79-81]().

```mermaid
graph TD
    A["User presses Enter: confirm"] --> B["parseInput_popup_goto()"]
    B --> C["eval(''.join(self.gotoInput))"]
    C --> D{"Isinstance int?"}
    D -- Yes --> E["Update self.pos = gotoInput"]
    E --> F{"Active View Type?"}
    F -- LINEAR --> G["cursorOffset=0 & loadLinearDisassembly()"]
    F -- HEX --> H["hexOffset=0, hexCursor=pos & loadHexLines()"]
    F -- CFG --> I["Update pos only"]
    G --> J["Close Popup & Delete Buffer"]
    H --> J
    I --> J
    D -- No --> K["Catch Exception & Pass"]

    sub-graph Code Entities
    B --- B_CODE["components/BinaryNinjaContext.py:65"]
    C --- C_CODE["components/BinaryNinjaContext.py:67"]
    E --- E_CODE["components/BinaryNinjaContext.py:71"]
    G --- G_CODE["components/BinaryNinjaContext.py:72-73"]
    H --- H_CODE["components/BinaryNinjaContext.py:76-78"]
    J --- J_CODE["components/BinaryNinjaContext.py:82-84"]
    end
```
*Figure 2: Address Evaluation and View Synchronization Flow*

Sources: `components/BinaryNinjaContext.py:55-87`, `settings.json:26`

---

### Rendering the Goto Popup
The goto dialog is rendered by `BinaryNinjaContext.render_popups()` [components/BinaryNinjaContext.py:157-168]() using a dedicated curses pad `self.popupGotoScreen`, which is initialized with dimensions `3x16` [components/BinaryNinjaContext.py:41]().

During the render cycle:
1. If `self.popup` is `BinaryNinjaContext.Popup.NONE`, rendering is bypassed [components/BinaryNinjaContext.py:157-159]().
2. If active, `self.popupGotoScreen` is erased and a border is drawn [components/BinaryNinjaContext.py:162-163]().
3. The title string `"Goto"` and the current contents of `self.gotoInput` are drawn via utility helpers (`drawMultiLineText`) [components/BinaryNinjaContext.py:165-166]().
4. The pad is flushed to the screen using `noutrefresh()` centered horizontally and vertically on the terminal window [components/BinaryNinjaContext.py:167]().

Sources: `components/BinaryNinjaContext.py:37-42`, `components/BinaryNinjaContext.py:157-168`

---

