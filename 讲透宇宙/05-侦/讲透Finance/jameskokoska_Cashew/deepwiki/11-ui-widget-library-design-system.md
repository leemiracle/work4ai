<!-- source: DeepWiki mcp.deepwiki.com · repo jameskokoska/Cashew · page 11 UI Widget Library & Design System · fetched 2026-11-12 -->

# UI Widget Library & Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [budget/lib/widgets/button.dart](budget/lib/widgets/button.dart)
- [budget/lib/widgets/textWidgets.dart](budget/lib/widgets/textWidgets.dart)

</details>



The UI Widget Library & Design System forms the reusable component layer of Cashew, located primarily under `lib/widgets` alongside vendored packages. It standardizes typography, custom interactive components, layout frameworks, popup containers, and animations to ensure a cohesive user experience across mobile and desktop platforms.

For details on navigation structures and specific widgets, explore the child sections below:
- [Page & Popup Frameworks](#11.1)
- [Input & Selection Widgets](#11.2)
- [Feedback, Animation & Scrolling Utilities](#11.3)

---

## 11.1 Page & Popup Frameworks

Cashew establishes a consistent layout and presentation layer for views through specialized frame wrappers such as `PageFramework` and `PopupFramework`. These wrappers handle standard padding, app bars, back navigation, and responsive constraints across platforms. Bottom sheets and popup dialogs are invoked via helper functions like `openPopup` or custom route builders, integrating smoothly with container navigation patterns and modified sliding sheet packages.

For comprehensive details on page routing, sliding sheets, and popup mechanisms, see [Page & Popup Frameworks](#11.1).

Sources: `budget/lib/widgets/button.dart`, `budget/lib/widgets/textWidgets.dart`

---

## 11.2 Input & Selection Widgets

The input and selection component layer provides customized controls tailored to budgeting workflows. This includes standard text inputs via `TextFont` [budget/lib/widgets/textWidgets.dart:14-52]() supporting localized font fallbacks and contrast adjustments [budget/lib/widgets/textWidgets.dart:57-63](), interactive buttons such as `Button` [budget/lib/widgets/button.dart:11-57]() and `TappableOpacityButton` [budget/lib/widgets/button.dart:195-201]() with animated scale feedback [budget/lib/widgets/button.dart:98-104](), specialized dropdowns, chips, radio items, color pickers, icon pickers, and date/time pickers.

For detailed documentation on form controls and data pickers, see [Input & Selection Widgets](#11.2).

### Widget Component Architecture

```mermaid
graph TD
  UI[""UI Layer""] -->|Uses| TF[""TextFont (textWidgets.dart)""]
  UI -->|Uses| BT[""Button (button.dart)""]
  UI -->|Uses| TP[""Tappable (tappable.dart)""]
  BT -->|Wraps| TP
  TF -->|Applies Settings| ST[""appStateSettings (settings.dart)""]
```
Sources: `budget/lib/widgets/button.dart`, `budget/lib/widgets/textWidgets.dart`

---

## 11.3 Feedback, Animation & Scrolling Utilities

To maintain a responsive and polished interface, Cashew implements various feedback and animation helpers under the widget library. These utilities include custom snackbars, global loading indicators, fade-in transition wrappers, touch-feedback components (`Tappable`), floating action buttons (FAB), custom scrollbars, month selectors, and infinite scrolling mechanisms.

For details on animation curves, feedback snackbars, and scroll helpers, see [Feedback, Animation & Scrolling Utilities](#11.3).

### Design System Component Map

```mermaid
graph TD
  DS[""Design System Layer""] -->|Typography| TF[""TextFont""]
  DS -->|Actions| BT[""Button""]
  DS -->|Feedback| SB[""Snackbars & Loading""]
  DS -->|Animation| AN[""AnimatedScale & Fade""]
  TF -->|CodeEntity| TW[""textWidgets.dart""]
  BT -->|CodeEntity| BW[""button.dart""]
```
Sources: `budget/lib/widgets/button.dart`, `budget/lib/widgets/textWidgets.dart`

---

