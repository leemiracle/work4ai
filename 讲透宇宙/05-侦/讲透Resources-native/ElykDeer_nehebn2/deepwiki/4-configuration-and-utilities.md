<!-- source: DeepWiki mcp.deepwiki.com · repo ElykDeer/nehebn2 · page 4 Configuration and Utilities · fetched 2026-11-16 -->

# Configuration and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [components/utils.py](components/utils.py)
- [settings.json](settings.json)

</details>



# Purpose and Scope
This page covers section 4 of the Nehebn2 wiki, detailing the supporting infrastructure of the application, including the settings system, keybindings schema, curses rendering helpers, and static assets/repository housekeeping [settings.json:1-27, components/utils.py:1-28](). As a parent page, it provides a high-level overview of these subsystems and links to detailed child pages.

For full technical details, see the child pages:
- [Settings System and Keybindings](#4.1)
- [Curses Rendering Utilities](#4.2)
- [Assets and Repository Housekeeping](#4.3)

---

## 4.1. Settings System and Keybindings
The settings system manages user configuration via `settings.json`, controlling everything from global keybindings (`Key_Shutdown`, `popupWindowGoto`) and screen dimensions (`functionListScreenWidth`, `xrefsScreenHeight`) to rendering parameters like `hexLineLength` and `BinaryNinjaContextDualFocus` [settings.json:1-27](). 

For details, see [Settings System and Keybindings](#4.1).

Sources:
- `settings.json` [settings.json:1-27]()

---

## 4.2. Curses Rendering Utilities
The rendering utilities module (`components/utils.py`) provides foundational drawing helpers used across all views and contexts [components/utils.py:1-27](). Functions like `drawMultiLineText`, `drawMultiLineList`, and `drawList` handle string placement, line clipping, boundaries (`boarder` flag), and height/width constraints [components/utils.py:2-27]().

```mermaid
graph TD
    A["Main View / Context"] -->|Calls| B["components/utils.py"]
    B -->|drawMultiLineText| C["drawMultiLineText(y, x, string, screen)"]
    B -->|drawMultiLineList| D["drawMultiLineList(y, x, stringList, screen)"]
    B -->|drawList with clipping/borders| E["drawList(y, x, stringList, screen, maxWidth, maxHeight, boarder)"]
```
*Figure 4.1: Rendering utility function hierarchy and invocation flow.*

For details, see [Curses Rendering Utilities](#4.2).

Sources:
- `components/utils.py` [components/utils.py:1-27]()

---

## 4.3. Assets and Repository Housekeeping
Repository assets include ASCII art banners located under `Logos/`, documentation aids such as `demo.gif`, licensing details (`LICENSE`), version control exclusions (`.gitignore`), and project dependencies (`requirements.txt`). These assets support runtime branding, documentation, and environment setup.

For details, see [Assets and Repository Housekeeping](#4.3).

Sources:
- `settings.json` [settings.json:1-27]()
- `components/utils.py` [components/utils.py:1-27]()

---

