<!-- source: DeepWiki mcp.deepwiki.com · repo YiiGuxing/TranslationPlugin · page 3 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FrameLayout.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/FrameLayout.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TransliterationLabel.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TransliterationLabel.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsUI.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt)
- [src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt](src/main/kotlin/cn/yiiguxing/plugin/translate/wordbook/WordBookItem.kt)

</details>



This document provides a comprehensive overview of the Translation Plugin's user interface system. It covers the main UI components, their organization, and how they interact to deliver translation functionality to users within IntelliJ-based IDEs.

## UI Components Overview

The Translation Plugin provides two primary user interfaces for translation:

1.  **Translation Dialog** - A comprehensive dialog window with all translation features.
2.  **Translation Balloon** - A lightweight popup that appears near selected text in the editor.

Both interfaces follow a Model-View-Presenter (MVP) pattern, sharing a common `Presenter` implementation (`TranslationPresenter`) and `View` contract.

```mermaid
graph TD
    subgraph "UI Architecture (MVP)"
        ContractView["View (Interface)"]
        ContractPresenter["Presenter (Interface)"]
        TDialog["TranslationDialog"]
        TBalloon["TranslationBalloon"]
        TPresenter["TranslationPresenter"]
        
        TDialog -- "implements" --> ContractView
        TBalloon -- "implements" --> ContractView
        TPresenter -- "implements" --> ContractPresenter
        
        TDialog -- "uses" --> TPresenter
        TBalloon -- "uses" --> TPresenter
    end

    subgraph "Natural Language Space to Code Entity Space"
        DialogUI["Translation Dialog Window"] --- TDialog
        PopupUI["Balloon Popup"] --- TBalloon
        LogicUI["UI Logic Coordinator"] --- TPresenter
    end
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/Contract.kt:12-94]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/TranslationPresenter.kt:13-153]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:58-68]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:37-43]()

## Translation Dialog

The **Translation Dialog** is the primary interface for manual translation input and history management. It is implemented as a non-modal `DialogWrapper` that can be pinned to stay open.

- **MVP Architecture**: It uses `TranslationPresenter` to handle translation requests and `TranslationDialogUiImpl` to manage the complex layout.
- **State Management**: It tracks user-set target languages via `hasUserSetTargetLang` and persists window states using `TranslationStates`.
- **Interactions**: Supports language swapping, history navigation, and direct integration with the WordBook.

For details, see [Translation Dialog](#3.1).

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:58-128]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationDialog.kt:167-185]()

## Translation Balloon

The **Translation Balloon** provides a lightweight, context-sensitive translation interface. It is typically triggered by selecting text in the editor.

- **Layout States**: Uses a `FixedSizeCardLayout` to switch between `CARD_PROCESSING`, `CARD_TRANSLATION`, and `CARD_ERROR` states.
- **Promotion**: Includes a pin button (`pinButton`) that promotes the current translation from a temporary balloon to the persistent `TranslationDialog`.
- **Automatic Translation**: Triggers translation immediately upon display using the text provided during construction.

For details, see [Translation Balloon](#3.2).

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:37-57]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:105-122]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/TranslationBalloon.kt:181-194]()

## Display Formatting and Utilities

The plugin utilizes a sophisticated set of UI utilities and custom components to ensure a consistent look and feel across different IDE themes.

- **Custom Components**: Includes `TTSButton` for audio playback, `ProcessComponent` for loading states, and specialized `ScrollPane` implementations with fading edges.
- **Styling**: The `UI` object provides centralized access to scaled fonts (`JBFont`), borders, and `MigLayout` configurations.
- **Extensions**: Kotlin extensions in `Extensions.kt` provide convenience properties like `JComboBox.selected` and color alpha transformations.

For details, see [Display Formatting](#3.3).

```mermaid
graph LR
    subgraph "UI Utilities"
        UI_Obj["UI.kt (Object)"]
        Ext["Extensions.kt"]
        SPane["ScrollPane.kt"]
    end

    subgraph "Formatting Entities"
        FontPair["UI.FontPair"]
        Viewport["ScrollPane.Viewport"]
        StyledViewer["StyledViewer.kt"]
    end

    UI_Obj --> FontPair
    SPane --> Viewport
    Ext --> UI_Obj
```

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/UI.kt:28-127]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/Extensions.kt:18-65]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ScrollPane.kt:14-68]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/ProcessComponent.kt:17-41]()

## WordBook User Interfaces

Specific dialogs exist to manage saved vocabulary:
- **WordDetailsDialog**: A modal dialog for editing `WordBookItem` properties, including phonetic strings, explanations, and tags. It uses a `TagsCompletionProvider` for tag management.
- **WordOfTheDayDialog**: A non-modal dialog that cycles through a list of words, supporting a "mask" mode where explanations are hidden until requested by the user.

Sources:
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordDetailsDialog.kt:36-62]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:27-54]()
- [src/main/kotlin/cn/yiiguxing/plugin/translate/ui/wordbook/WordOfTheDayDialog.kt:128-140]()

---

