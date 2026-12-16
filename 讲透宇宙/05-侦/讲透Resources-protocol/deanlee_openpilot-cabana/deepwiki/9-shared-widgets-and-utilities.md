<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 9 Shared Widgets and Utilities · fetched 2026-11-16 -->

# Shared Widgets and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/modules/charts/components/charts_toolbar.cc](src/modules/charts/components/charts_toolbar.cc)
- [src/modules/charts/components/charts_toolbar.h](src/modules/charts/components/charts_toolbar.h)
- [src/utils/util.cc](src/utils/util.cc)
- [src/utils/util.h](src/utils/util.h)
- [src/widgets/common.cc](src/widgets/common.cc)
- [src/widgets/common.h](src/widgets/common.h)

</details>



The Cabana codebase relies on a foundational layer of reusable UI components and low-level utility classes to ensure visual consistency and high-performance data processing. These tools abstract common tasks such as theme management, SVG icon rendering, temporal data indexing, and specialized input handling.

### UI Widget Library

Cabana extends the standard Qt widget set with specialized components tailored for CAN data visualization. These range from simple layout helpers like `createVLine` [src/widgets/common.cc:67-74]() to complex interactive elements like the `LogSlider` [src/widgets/common.h:18-30](), which provides logarithmic scaling for time-range adjustments in the charts.

The UI library also includes:
*   **ToolButton**: A customized button used extensively in toolbars (e.g., `ChartsToolBar` [src/modules/charts/components/charts_toolbar.cc:37-52]()) to provide consistent styling and instant-popup menu behavior.
*   **TabBar**: A specialized `QTabBar` that integrates close buttons directly into tabs [src/widgets/common.cc:13-22]().
*   **ElidedLabel**: A `QLabel` subclass that automatically elides text to fit available width [src/widgets/common.cc:56-65]().

For details on the full toolkit including validators and painting utilities, see [UI Widget Library](#9.1).

### Utility Classes and Helpers

Beyond the UI, the `utils` namespace provides critical logic for data formatting and system integration. High-performance time formatting is handled by `utils::formatSeconds` [src/utils/util.cc:164-188](), which bypasses heavy `QTime` objects for relative timestamp calculations.

The utility layer is responsible for:
*   **Theme Management**: A global theme engine in `utils::setTheme` [src/utils/util.cc:79-162]() that implements a custom "Dark Theme" with specific palettes for code-heavy interfaces.
*   **Icon Pipeline**: An SVG-to-Pixmap rendering pipeline with caching and color injection [src/utils/util.cc:47-77]().
*   **Temporal Indexing**: Classes like `TimeIndex` (documented in child pages) enable $O(\log N)$ lookups across massive CAN log files.

For details on core utilities and performance-oriented data structures, see [Utility Classes](#9.2).

### Component Relationships

The following diagram illustrates how shared utilities and widgets bridge the gap between raw data/settings and the high-level UI panels.

**Utility and Widget Integration Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Interface"
        "Visual Styling"
        "Data Formatting"
    end

    subgraph "Code Entity Space"
        "User Interface" --> "ChartsToolBar"["ChartsToolBar [src/modules/charts/components/charts_toolbar.h]"]
        "ChartsToolBar" --> "ToolButton"["ToolButton [src/widgets/tool_button.h]"]
        "ChartsToolBar" --> "LogSlider"["LogSlider [src/widgets/common.h]"]
        
        "Visual Styling" --> "setTheme"["utils::setTheme() [src/utils/util.cc]"]
        "setTheme" --> "isDarkTheme"["utils::isDarkTheme() [src/utils/util.cc]"]
        "setTheme" --> "icon_pipe"["utils::icon() [src/utils/util.cc]"]
        
        "Data Formatting" --> "fmt_sec"["utils::formatSeconds() [src/utils/util.cc]"]
        "Data Formatting" --> "dbl_str"["utils::doubleToString() [src/utils/util.cc]"]
    end
```
Sources: [src/utils/util.h:11-27](), [src/widgets/common.h:7-38](), [src/modules/charts/components/charts_toolbar.h:16-57]()

### Shared Infrastructure Overview

The application utilizes a centralized initialization and styling approach to maintain a cohesive look across different operating systems.

| Category | Key Entities | Responsibility |
| :--- | :--- | :--- |
| **Theme** | `utils::setTheme` | Manages `QPalette` and global widget "polishing" [src/utils/util.cc:158-161](). |
| **Icons** | `utils::icon` | Loads SVGs from `:/assets/`, applies colors, and caches results [src/utils/util.cc:47-75](). |
| **Time** | `formatSeconds` | Converts double timestamps to `HH:mm:ss.zzz` or `yyyy-MM-dd` [src/utils/util.cc:164-168](). |
| **Input** | `LogSlider` | Maps linear slider movement to logarithmic value scales [src/widgets/common.cc:36-52](). |
| **Layout** | `createVLine` | Standardized vertical separator for toolbars [src/widgets/common.cc:67-74](). |

**Widget Hierarchy and Utility Usage**
```mermaid
graph LR
    subgraph "Widgets [src/widgets/]"
        "TabBar"["TabBar"]
        "LogSlider"["LogSlider"]
        "ElidedLabel"["ElidedLabel"]
    end

    subgraph "Utilities [src/utils/]"
        "ThemeEng"["setTheme"]
        "IconEng"["icon"]
        "StrUtils"["doubleToString"]
    end

    "LogSlider" -.-> "StrUtils"
    "TabBar" -.-> "IconEng"
    "ChartsToolBar"["ChartsToolBar [src/modules/charts/components/charts_toolbar.cc]"] --> "LogSlider"
    "ChartsToolBar" --> "IconEng"
    "ChartsToolBar" --> "ThemeEng"
```
Sources: [src/widgets/common.cc:1-74](), [src/utils/util.cc:22-190](), [src/modules/charts/components/charts_toolbar.cc:11-34]()

---

