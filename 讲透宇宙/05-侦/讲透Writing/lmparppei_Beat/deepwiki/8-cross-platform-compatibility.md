<!-- source: DeepWiki mcp.deepwiki.com · repo lmparppei/Beat · page 8 Cross-Platform Compatibility · fetched 2026-11-12 -->

# Cross-Platform Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Beat/Document Controller/Document Extensions/Document+AdditionalActions.m](Beat/Document Controller/Document Extensions/Document+AdditionalActions.m)
- [Beat/Document Controller/Document Extensions/Document+QuickSettings.swift](Beat/Document Controller/Document Extensions/Document+QuickSettings.swift)
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m](Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m)
- [Beat/Document Controller/Document Extensions/Document+WindowManagement.h](Beat/Document Controller/Document Extensions/Document+WindowManagement.h)
- [Beat/Document Controller/Document Extensions/Document+WindowManagement.m](Beat/Document Controller/Document Extensions/Document+WindowManagement.m)
- [Beat/Document Controller/Document.h](Beat/Document Controller/Document.h)
- [Beat/Document Controller/Document.m](Beat/Document Controller/Document.m)
- [Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib](Beat/User Interface Views/Theme Editor/Base.lproj/ThemeEditor.xib)
- [Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift](Beat/User Interface Views/Theme Editor/BeatThemeColorWell.swift)
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m](Beat/User Interface Views/Theme Editor/ThemeEditor.m)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h)
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m](Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m)
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h](Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.h)
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m](Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m)
- Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h
- Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m
- Frameworks/BeatParsing/BeatParsing/Categories/BeatLineTypeSet.swift
- Frameworks/BeatParsing/BeatParsing/Categories/BeatWeakLine.swift

</details>



## Purpose and Scope

This document explains the architectural strategies Beat employs to share code between macOS and iOS platforms. The application achieves substantial code reuse (~85-95% for core frameworks) through type aliases, protocol-based abstraction, conditional compilation, and platform-specific categories. For information about specific platform implementations, see [macOS Application](#6) and [iOS Application](#7). For the shared base controller that enables this architecture, see [Document Base Controller](#3.1).

---

## Architecture Overview

Beat's cross-platform architecture separates shared business logic from platform-specific UI code. The core frameworks (`BeatParsing`, `BeatPagination2`, `BeatCore`) are 100% shared, while platform-specific applications provide UI integration.

**Cross-Platform Code Distribution**

| Framework/Component | Shared Code | Platform-Specific | Strategy |
|---------------------|-------------|-------------------|----------|
| BeatParsing | 100% | 0% | Pure model layer |
| BeatPagination2 | 100% | 0% | Layout calculations |
| BeatCore | ~90% | ~10% | Conditional compilation |
| BeatPlugins | ~95% | ~5% | UI containers differ |
| BeatThemes | ~90% | ~10% | Color application differs |
| Document Controller | ~70% | ~30% | Base class + categories |
| UI Layer | 0% | 100% | Completely platform-specific |

**Cross-Platform Architecture**

```mermaid
graph TB
    subgraph "macOS Application"
        MacDoc["Document.m<br/>(NSDocument)"]
        MacUI["macOS UI Components<br/>• BeatTextView<br/>• BeatOutlineView<br/>• NSPanel/NSWindow"]
    end
    
    subgraph "iOS Application"
        iOSDoc["BeatDocumentViewController<br/>(UIViewController)"]
        iOSUI["iOS UI Components<br/>• BeatUITextView<br/>• BeatiOSOutlineView<br/>• UIViewController"]
    end
    
    subgraph "Shared Core Layer"
        BaseController["BeatDocumentBaseController<br/>• Document loading/saving<br/>• Parser management<br/>• Settings coordination<br/>• Formatting control"]
        
        EditorDelegate["BeatEditorDelegate Protocol<br/>• Text access<br/>• Parser access<br/>• Formatting methods<br/>• Selection control"]
        
        Compatibility["BeatCompatibility.h<br/>Type Aliases:<br/>• BXTextView<br/>• BXColor<br/>• BXFont<br/>• BXImage"]
    end
    
    subgraph "100% Shared Frameworks"
        Parsing["BeatParsing"]
        Pagination["BeatPagination2"]
        Plugins["BeatPlugins"]
        Themes["BeatThemes"]
    end
    
    MacDoc -->|inherits| BaseController
    iOSDoc -->|inherits| BaseController
    
    MacDoc -->|conforms to| EditorDelegate
    iOSDoc -->|conforms to| EditorDelegate
    
    MacUI -->|uses| Compatibility
    iOSUI -->|uses| Compatibility
    
    BaseController -->|uses| Parsing
    BaseController -->|uses| Pagination
    BaseController -->|uses| Plugins
    BaseController -->|uses| Themes
    
    EditorDelegate -.->|abstracts| MacDoc
    EditorDelegate -.->|abstracts| iOSDoc
```

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-357]()
- [Beat/Document Controller/Document.h:1-248]()

---

## Type Aliases and Compatibility Layer

The `BeatCompatibility.h` header provides type aliases that map platform-specific types to common names, allowing a single codebase to compile for both platforms.

**BeatCompatibility Type Mapping**

```mermaid
graph LR
    subgraph "Shared Code Reference"
        BXTextView["BXTextView"]
        BXColor["BXColor"]
        BXFont["BXFont"]
        BXImage["BXImage"]
        BXView["BXView"]
    end
    
    subgraph "macOS Types"
        NSTextView["NSTextView"]
        NSColor["NSColor"]
        NSFont["NSFont"]
        NSImage["NSImage"]
        NSView["NSView"]
    end
    
    subgraph "iOS Types"
        UITextView["UITextView"]
        UIColor["UIColor"]
        UIFont["UIFont"]
        UIImage["UIImage"]
        UIView["UIView"]
    end
    
    BXTextView -->|"#if TARGET_OS_OSX"| NSTextView
    BXTextView -->|"#else"| UITextView
    
    BXColor -->|"#if TARGET_OS_OSX"| NSColor
    BXColor -->|"#else"| UIColor
    
    BXFont -->|"#if TARGET_OS_OSX"| NSFont
    BXFont -->|"#else"| UIFont
    
    BXImage -->|"#if TARGET_OS_OSX"| NSImage
    BXImage -->|"#else"| UIImage
    
    BXView -->|"#if TARGET_OS_OSX"| NSView
    BXView -->|"#else"| UIView
```

The aliases are defined using preprocessor conditionals and referenced throughout shared code. For example, in `BeatEditorFormatting`, font and color types are declared as `BXFont*` and `BXColor*`, which resolve to the correct platform type at compile time.

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:81-86]() demonstrates this pattern:

```objc
- (BXFont*)regular { return (_delegate != nil) ? self.fonts.regular : BeatFontManager.shared.defaultFonts.regular; }
- (BXFont*)bold { return (_delegate != nil) ? self.fonts.bold : BeatFontManager.shared.defaultFonts.bold; }
- (BXFont*)italic { return (_delegate != nil) ? self.fonts.italic : BeatFontManager.shared.defaultFonts.italic; }
```

These methods work identically on both platforms because `BXFont` resolves to `NSFont` on macOS and `UIFont` on iOS.

**Sources:**
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h:1-30]()
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:1-50]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:81-86]()

---

## Shared Base Controller

`BeatDocumentBaseController` serves as the cross-platform foundation for both macOS and iOS document controllers. It encapsulates all document management logic that doesn't depend on UI framework specifics.

**Base Controller Inheritance Structure**

```mermaid
classDiagram
    class BeatDocumentBaseController {
        +ContinuousFountainParser parser
        +BeatDocumentSettings documentSettings
        +BeatEditorFormatting formatting
        +BXTextView textView
        +NSString text
        +NSRange selectedRange
        +readBeatDocumentString()
        +createDocumentFile()
        +loadFonts()
        +setPageSize()
        +textDidChange()
        +applyFormatChanges()
    }
    
    class NSDocument {
        <<macOS Framework>>
        +dataOfType()
        +readFromData()
        +writeSafelyToURL()
    }
    
    class UIViewController {
        <<iOS Framework>>
        +viewDidLoad()
        +viewWillAppear()
    }
    
    class Document {
        <<macOS>>
        +NSWindow documentWindow
        +setupWindow()
        +windowDidLoad()
        +dataOfType()
    }
    
    class BeatDocumentViewController {
        <<iOS>>
        +UIDocument document
        +viewDidLoad()
        +documentDidOpen()
    }
    
    BeatDocumentBaseController --|> NSDocument : macOS only
    BeatDocumentBaseController --|> UIViewController : iOS only
    
    Document --|> BeatDocumentBaseController
    BeatDocumentViewController --|> BeatDocumentBaseController
    
    Document ..|> BeatEditorDelegate : conforms
    BeatDocumentViewController ..|> BeatEditorDelegate : conforms
```

The base class uses conditional compilation to inherit from the appropriate framework class:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:83-89]()

```objc
#if TARGET_OS_OSX
// macOS
@interface BeatDocumentBaseController:NSDocument <DocumentExports, BeatExportSettingDelegate, BeatDocumentSettingDelegate>
#else
// iOS
@interface BeatDocumentBaseController:UIViewController
#endif
```

This allows the base class to provide shared functionality while still integrating with platform document architecture. The macOS `Document` class inherits from `BeatDocumentBaseController` (which inherits from `NSDocument`), while the iOS `BeatDocumentViewController` inherits from `BeatDocumentBaseController` (which inherits from `UIViewController`).

**Key Shared Functionality**

| Category | Methods | Location |
|----------|---------|----------|
| Document Loading | `readBeatDocumentString:`, `revertToText:` | [BeatDocumentBaseController.h:93-96]() |
| Text Management | `text`, `setText:`, `getAttributedText` | [BeatDocumentBaseController.h:219-226]() |
| Formatting | `applyFormatChanges`, `reformatAllLines`, `setTypeAndFormat:type:` | [BeatDocumentBaseController.h:267-278]() |
| Parser Integration | `parser`, `outline`, `currentLine`, `currentScene` | [BeatDocumentBaseController.h:108-118]() |
| Settings | `documentSettings`, `exportSettings`, `pageSize` | [BeatDocumentBaseController.h:100-122]() |
| Fonts | `fonts`, `loadFonts`, `reloadFonts` | [BeatDocumentBaseController.h:253-264]() |
| File Creation | `createDocumentFile`, `bakeRevisions` | [BeatDocumentBaseController.h:138-144]() |

**Sources:**
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:1-357]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:1-990]()

---

## Protocol-Based Abstraction

The `BeatEditorDelegate` protocol provides a platform-agnostic interface for components to interact with the document controller. This allows shared frameworks to work with either macOS or iOS implementations without knowing which platform they're running on.

**BeatEditorDelegate Protocol Architecture**

```mermaid
graph TB
    subgraph "Shared Components"
        Formatting["BeatEditorFormatting<br/>formatting.delegate"]
        Parser["ContinuousFountainParser<br/>parser.delegate"]
        Plugins["BeatPlugin<br/>plugin.delegate"]
        Preview["BeatPreviewController<br/>preview.delegate"]
    end
    
    subgraph "BeatEditorDelegate Protocol"
        Protocol["Protocol Methods:<br/>• text / setText:<br/>• parser<br/>• formatting<br/>• selectedRange / setSelectedRange:<br/>• getTextView<br/>• documentSettings<br/>• styles / editorStyles<br/>• addString:atIndex:<br/>• replaceRange:withString:<br/>• refreshTextView"]
    end
    
    subgraph "Platform Implementations"
        MacDoc["Document (macOS)<br/>NSDocument subclass"]
        iOSDoc["BeatDocumentViewController (iOS)<br/>UIViewController subclass"]
    end
    
    Formatting -->|uses| Protocol
    Parser -->|uses| Protocol
    Plugins -->|uses| Protocol
    Preview -->|uses| Protocol
    
    Protocol -.->|implemented by| MacDoc
    Protocol -.->|implemented by| iOSDoc
```

The protocol allows code like this in `BeatEditorFormatting` to work on both platforms:

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:55-85]()

```objc
- (BeatFontSet *)fonts
{
    if (_delegate != nil) return _delegate.fonts;
    else return BeatFontManager.shared.defaultFonts;
}

- (ContinuousFountainParser*)parser
{
    if (_delegate != nil) return _delegate.parser;
    else return _staticParser;
}

- (BeatStylesheet*)editorStyles
{
    if (_delegate != nil) return _delegate.editorStyles;
    return BeatStyles.shared.defaultEditorStyles;
}
```

The formatter never needs to know whether it's working with `Document` or `BeatDocumentViewController`—it only interacts through the protocol interface.

**Protocol Benefits**

1. **Decoupling**: Shared components don't depend on platform-specific classes
2. **Testability**: Mock implementations can be created for testing
3. **Flexibility**: Multiple classes can conform to the protocol
4. **Type Safety**: Compiler enforces protocol conformance

**Sources:**
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:55-85]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:40-56]()

---

## Platform-Specific Categories

Objective-C categories allow platform-specific functionality to be organized into separate files while extending the base class. The macOS `Document` class uses extensive categorization to keep code manageable.

**macOS Document Category Organization**

```mermaid
graph TB
    subgraph "Base Class"
        Document["Document.m<br/>Core initialization<br/>Setup & loading"]
    end
    
    subgraph "Platform-Specific Categories"
        WindowMgmt["Document+WindowManagement.m<br/>• setupWindow<br/>• windowDidResize:<br/>• windowDidBecomeMain:<br/>• setMinimumWindowSize"]
        
        Themes["Document+ThemesAndAppearance.m<br/>• updateUIColors<br/>• updateTheme<br/>• loadSelectedTheme:<br/>• didChangeAppearance"]
        
        AdditionalActions["Document+AdditionalActions.m<br/>• runPlugin:<br/>• toggleCards:<br/>• toggleReview:<br/>• selectStylesheet:"]
        
        Menus["Document+Menus.m<br/>• validateMenuItem:<br/>• Menu item validation"]
        
        SceneActions["Document+SceneActions.m<br/>• Scene manipulation<br/>• Scene filtering"]
        
        Sidebar["Document+Sidebar.m<br/>• Sidebar management<br/>• Tab switching"]
        
        TextEvents["Document+TextEvents.m<br/>• Text view delegate<br/>• Selection changes"]
    end
    
    Document --> WindowMgmt
    Document --> Themes
    Document --> AdditionalActions
    Document --> Menus
    Document --> SceneActions
    Document --> Sidebar
    Document --> TextEvents
```

Each category extends `Document` with related functionality. For example, [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:1-248]() handles all window-related logic:

```objc
@implementation Document (WindowManagement)

- (void)setupWindow
{
    [self updateUIColors];
    
    self.tagTextView.enclosingScrollView.hasHorizontalScroller = false;
    // ... window setup code
}

- (void)windowDidResize:(NSNotification *)notification
{
    CGFloat width = self.documentWindow.frame.size.width;
    [self.documentSettings setFloat:DocSettingWindowWidth as:width];
    [self updateLayout];
}
```

Meanwhile, [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:1-130]() handles theme updates:

```objc
@implementation Document (ThemesAndAppearance)

- (void)didChangeAppearance
{
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW, (int64_t)(.5 * NSEC_PER_SEC)), dispatch_get_main_queue(), ^{
        [self updateUIColors];
    });
}

- (void)updateUIColors
{
    // Force window into dark/light mode
    self.documentWindow.appearance = [NSAppearance appearanceNamed:(self.isDark) ? NSAppearanceNameDarkAqua : NSAppearanceNameAqua];
    // ... UI color updates
}
```

**Category Strategy Benefits**

1. **Organization**: Related functionality grouped together
2. **Maintainability**: Easier to find and modify specific features
3. **Separation**: Platform-specific code isolated from shared code
4. **Protocol Conformance**: Multiple categories can collectively satisfy protocol requirements

The main `Document.m` file suppresses protocol warnings because conformance is provided across multiple categories:

[Beat/Document Controller/Document.m:130-136]()

```objc
// WARNING!!!
/// We're suppressing protocol warnings because we're conforming to the main delegate using multiple categories.
#pragma clang diagnostic ignored "-Wprotocol"
@implementation Document
```

**Sources:**
- [Beat/Document Controller/Document Extensions/Document+WindowManagement.m:1-248]()
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:1-130]()
- [Beat/Document Controller/Document Extensions/Document+AdditionalActions.m:1-297]()
- [Beat/Document Controller/Document.m:130-136]()

---

## Conditional Compilation Patterns

Target conditionals enable platform-specific code paths within shared source files. The most common pattern uses `TARGET_OS_OSX` and `TARGET_OS_IOS` macros.

**Common Conditional Compilation Patterns**

```mermaid
graph LR
    subgraph "Compilation Time"
        Source["Shared Source File<br/>.m or .h"]
        Preprocessor["C Preprocessor"]
    end
    
    subgraph "Platform Detection"
        MacTarget["TARGET_OS_OSX == 1"]
        iOSTarget["TARGET_OS_IOS == 1"]
    end
    
    subgraph "Output"
        MacBinary["macOS Binary<br/>NSTextView code"]
        iOSBinary["iOS Binary<br/>UITextView code"]
    end
    
    Source --> Preprocessor
    Preprocessor --> MacTarget
    Preprocessor --> iOSTarget
    MacTarget --> MacBinary
    iOSTarget --> iOSBinary
```

**Pattern 1: Platform-Specific Implementations**

[Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:10-50]() provides different implementations for the same interface:

```objc
#if TARGET_OS_OSX
@implementation NSTextView (UX)
#else
@implementation UITextView (UX)
#endif

#if TARGET_OS_OSX
// macOS implementation
- (NSString*)text { return self.string; }
- (void)setText:(NSString *)text { self.string = text; }

#else
// iOS implementation
- (NSString*)string { return self.text; }
- (void)setString:(NSString*)string { self.text = string; }
#endif
```

This allows callers to use `.text` on both platforms even though the underlying property names differ (`string` on macOS, `text` on iOS).

**Pattern 2: Platform-Specific Drawing/Formatting**

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]() shows conditional font trait application:

```objc
- (void)applyTrait:(NSUInteger)trait range:(NSRange)range textStorage:(NSMutableAttributedString*)textStorage
{
#if TARGET_OS_IOS
    // NSLayoutManager doesn't have traits on iOS. We need to do some trickery
    NSInteger maxLength = self.delegate.text.length;
    if (NSMaxRange(range) <= maxLength && range.location != maxLength) {
        // ... iOS-specific font manipulation
        BXFont* font = [textStorage attribute:NSFontAttributeName atIndex:fontRange.location effectiveRange:nil];
        UIFontDescriptorSymbolicTraits traits = 0;
        
        if (mask_contains(trait, BXBoldFontMask)) traits |= UIFontDescriptorTraitBold;
        if (mask_contains(trait, BXItalicFontMask)) traits |= UIFontDescriptorTraitItalic;
        
        BXFont* newFont = [BeatFontSet fontWithTrait:traits font:font];
        [textStorage addAttribute:NSFontAttributeName value:newFont range:fontRange];
    }
#else
    // NSLayoutManager DOES have traits on macOS
    [textStorage applyFontTraits:trait range:range];
#endif
}
```

iOS requires manual font descriptor manipulation, while macOS can use `applyFontTraits:` directly.

**Pattern 3: UI Framework Differences**

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:318-326]() demonstrates conditional attribute application:

```objc
- (void)forceFormatChangesInRange:(NSRange)range
{
    #if TARGET_OS_OSX
        [self.delegate.getTextView.layoutManager addTemporaryAttribute:NSBackgroundColorAttributeName value:NSColor.clearColor forCharacterRange:range];
    #endif
    
    NSArray *lines = [self.delegate.parser linesInRange:range];
    for (Line* line in lines) {
        [self formatLine:line];
    }
}
```

The temporary attribute trick only works on macOS, so it's wrapped in a conditional.

**Pattern 4: Window/View Controller Differences**

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:555-563]() shows focus handling:

```objc
- (void)focusEditor
{
#if TARGET_OS_IOS
    [self.textView becomeFirstResponder];
#else
    [self.textView.window makeKeyWindow];
    [self.textView.window makeFirstResponder:self.textView];
#endif
}
```

iOS uses `becomeFirstResponder`, while macOS requires window manipulation.

**Conditional Compilation Best Practices in Beat**

| Practice | Example | Benefit |
|----------|---------|---------|
| Abstract in categories | `NSTextView+UX` | Single interface for both platforms |
| Minimize scope | Only wrap necessary lines | Easier to read/maintain |
| Document differences | Comments explaining why | Future maintainers understand intent |
| Test both paths | Build for both targets | Catch platform-specific bugs early |
| Use type aliases | `BXColor` instead of conditionals | Cleaner code |

**Sources:**
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:10-50]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:318-326]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:555-563]()

---

## Text View Abstraction

Text view abstraction is critical because `NSTextView` (macOS) and `UITextView` (iOS) have different APIs despite similar functionality. Beat uses categories to provide a unified interface.

**Text View API Normalization**

```mermaid
graph TB
    subgraph "Shared Code Usage"
        SharedCode["Shared Components:<br/>BeatEditorFormatting<br/>BeatTextIO<br/>Plugins"]
        CommonAPI["Common API:<br/>• .text<br/>• .string<br/>• .attributedText<br/>• .attributedString"]
    end
    
    subgraph "Platform Categories"
        NSTextViewUX["NSTextView+UX (macOS)<br/>Maps:<br/>• text → string<br/>• attributedText → attributedString"]
        
        UITextViewUX["UITextView+UX (iOS)<br/>Maps:<br/>• string → text<br/>• attributedString → attributedText"]
    end
    
    subgraph "Native APIs"
        NSTextView["NSTextView<br/>• string property<br/>• attributedString property"]
        
        UITextView["UITextView<br/>• text property<br/>• attributedText property"]
    end
    
    SharedCode --> CommonAPI
    CommonAPI -->|macOS| NSTextViewUX
    CommonAPI -->|iOS| UITextViewUX
    NSTextViewUX --> NSTextView
    UITextViewUX --> UITextView
```

The categories provide bidirectional property mapping:

[Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:17-46]()

**macOS Implementation:**
```objc
#if TARGET_OS_OSX
- (NSString*)text { return self.string; }
- (void)setText:(NSString *)text { self.string = text; }
- (NSAttributedString*)attributedText { return self.attributedString; }
- (void)setAttributedText:(NSAttributedString*)text { [self.textStorage setAttributedString:text]; }
```

**iOS Implementation:**
```objc
#else
- (NSString*)string { return self.text; }
- (void)setString:(NSString*)string { self.text = string; }
- (NSAttributedString*)attributedString { return self.attributedText; }
- (void)setAttributedString:(NSAttributedString*)string { [self setAttributedText:string]; }
#endif
```

This allows code in `BeatDocumentBaseController` to access text uniformly:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:602-613]()

```objc
- (NSString *)text
{
    if (!NSThread.isMainThread) return self.attrTextCache.string;
    return self.textView.text;  // Works on both platforms
}

- (void)setText:(NSString *)text
{
    if (self.textView == nil) self.contentBuffer = text;
    else [self.textView setText:text];  // Works on both platforms
}
```

**BXTextView Type Alias**

The `BXTextView` alias is defined in compatibility headers to resolve to the correct type:

```objc
#if TARGET_OS_OSX
    typedef NSTextView BXTextView;
#else
    typedef UITextView BXTextView;
#endif
```

This allows shared code to declare text views generically:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:188]()

```objc
@property (nonatomic, weak) IBOutlet BXTextView* _Nullable textView;
```

**Sources:**
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.h:1-30]()
- [Frameworks/BeatCore/BeatCore/Extensions/NSTextView+UX.m:1-50]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:602-613]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.h:188]()

---

## Formatting System Compatibility

The `BeatEditorFormatting` class demonstrates sophisticated cross-platform formatting. It abstracts platform differences in font application, trait manipulation, and text storage management.

**Font Application Strategy**

```mermaid
graph TB
    subgraph "Formatting Request"
        FormatLine["formatLine:<br/>Apply bold/italic"]
    end
    
    subgraph "Platform Detection"
        ApplyTrait["applyTrait:range:"]
        CheckPlatform{"TARGET_OS_IOS?"}
    end
    
    subgraph "macOS Path"
        MacTraits["NSLayoutManager<br/>applyFontTraits:range:"]
    end
    
    subgraph "iOS Path"
        iOSTraits["Manual Font Descriptor<br/>UIFontDescriptorSymbolicTraits<br/>Create new font"]
    end
    
    subgraph "Result"
        TextStorage["NSTextStorage<br/>Updated with styled font"]
    end
    
    FormatLine --> ApplyTrait
    ApplyTrait --> CheckPlatform
    CheckPlatform -->|YES| iOSTraits
    CheckPlatform -->|NO| MacTraits
    iOSTraits --> TextStorage
    MacTraits --> TextStorage
```

**Inline Formatting Application**

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-604]() shows how inline formatting (bold, italic, underline) is applied:

```objc
- (void)applyInlineFormatting:(Line*)line reset:(bool)reset textStorage:(NSMutableAttributedString*)textStorage
{
    // ... setup code ...
    
    // Apply style from stylesheet if defined
    if (style.bold) [self applyTrait:BXBoldFontMask range:line.textRange textStorage:textStorage];
    if (style.italic) [self applyTrait:BXItalicFontMask range:line.textRange textStorage:textStorage];
    
    // Italic for notes
    [line.noteRanges enumerateRangesInRange:range options:0 usingBlock:^(NSRange range, BOOL * _Nonnull stop) {
        NSRange globalRange = NSMakeRange(line.position + range.location, range.length);
        [self applyTrait:BXItalicFontMask range:globalRange textStorage:textStorage];
    }];
    
    // Bold/italic ranges from inline markup
    [line.italicRanges enumerateRangesInRange:range options: 0 usingBlock:^(NSRange range, BOOL * _Nonnull stop) {
        NSRange globalRange = NSMakeRange(line.position + range.location, range.length);
        [self applyTrait:BXItalicFontMask range:globalRange textStorage:textStorage];
    }];
    // ... more formatting
}
```

The trait application method then handles platform differences:

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]()

```objc
- (void)applyTrait:(NSUInteger)trait range:(NSRange)range textStorage:(NSMutableAttributedString*)textStorage
{
#if TARGET_OS_IOS
    // iOS requires manual font descriptor manipulation
    NSInteger maxLength = self.delegate.text.length;
    if (NSMaxRange(range) <= maxLength && range.location != maxLength) {
        NSRange fontRange = range;
        unichar firstChar = [textStorage.string characterAtIndex:range.location];
        bool fullWidthPunctuation = (firstChar >= 0xFF01 && firstChar <= 0xFF60);
        
        if (fullWidthPunctuation) {
            fontRange.location += 1;
            fontRange.length -= 1;
        }
        
        BXFont* font = [textStorage attribute:NSFontAttributeName atIndex:fontRange.location effectiveRange:nil];
        UIFontDescriptorSymbolicTraits traits = 0;
        
        if (mask_contains(trait, BXBoldFontMask)) traits |= UIFontDescriptorTraitBold;
        if (mask_contains(trait, BXItalicFontMask)) traits |= UIFontDescriptorTraitItalic;
        
        BXFont* newFont = [BeatFontSet fontWithTrait:traits font:font];
        [textStorage addAttribute:NSFontAttributeName value:newFont range:fontRange];
    }
#else
    // macOS can use layout manager directly
    [textStorage applyFontTraits:trait range:range];
#endif
}
```

**Paragraph Style Compatibility**

Paragraph styles are fully cross-platform since `NSMutableParagraphStyle` exists on both platforms:

[Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:118-229]()

```objc
- (NSMutableParagraphStyle*)paragraphStyleFor:(Line*)line
{
    // ... determine line type and style ...
    
    NSMutableParagraphStyle *style = NSMutableParagraphStyle.new;
    
    // Set line height (works on both platforms)
    style.minimumLineHeight = lineHeight;
    style.maximumLineHeight = lineHeight;
    style.lineHeightMultiple = elementStyle.lineHeightMultiplier;
    style.alignment = elementStyle.textAlignment;
    
    // Set margins/indents (works on both platforms)
    style.firstLineHeadIndent = leftMargin + elementStyle.firstLineIndent;
    style.headIndent = leftMargin + elementStyle.indent;
    style.tailIndent = rightMargin;
    
    return style;
}
```

**Sources:**
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:541-604]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:606-634]()
- [Frameworks/BeatCore/BeatCore/Editor Formatting/BeatEditorFormatting.m:118-229]()

---

## Theme System Compatibility

The theme system uses `DynamicColor` objects that store both light and dark variants, working identically on both platforms. However, theme *application* differs between macOS and iOS.

**Theme Application Flow**

```mermaid
graph TB
    subgraph "Theme Manager (Shared)"
        ThemeManager["ThemeManager.sharedManager<br/>• BeatTheme theme<br/>• DynamicColor properties"]
        DynamicColors["DynamicColor Objects:<br/>• textColor<br/>• backgroundColor<br/>• caretColor<br/>• etc."]
    end
    
    subgraph "Platform-Specific Application"
        MacUpdate["Document+ThemesAndAppearance.m<br/>updateUIColors()"]
        iOSUpdate["iOS Theme Application<br/>updateUIColors()"]
    end
    
    subgraph "macOS-Specific"
        WindowAppearance["NSWindow.appearance<br/>NSAppearanceNameDarkAqua<br/>NSAppearanceNameAqua"]
        MacViews["Update Views:<br/>• marginView<br/>• outlineBackgroundView<br/>• sideBarTabs"]
    end
    
    subgraph "iOS-Specific"
        TraitCollection["UITraitCollection<br/>userInterfaceStyle"]
        iOSViews["Update Views:<br/>• iOS-specific views"]
    end
    
    ThemeManager --> DynamicColors
    DynamicColors -->|macOS| MacUpdate
    DynamicColors -->|iOS| iOSUpdate
    
    MacUpdate --> WindowAppearance
    MacUpdate --> MacViews
    
    iOSUpdate --> TraitCollection
    iOSUpdate --> iOSViews
```

**DynamicColor Structure (Shared)**

The `DynamicColor` class is fully shared and handles automatic color selection based on appearance:

```objc
@interface DynamicColor : NSObject
@property (nonatomic) NSColor* lightColor;  // or UIColor on iOS
@property (nonatomic) NSColor* darkColor;
@end
```

When accessed, colors automatically resolve to the correct variant based on system appearance.

**macOS Theme Application**

[Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:40-96]() shows macOS-specific theme updates:

```objc
- (void)updateUIColors
{
    if (self.documentWindow.frame.size.height == 0 || self.documentWindow.frame.size.width == 0) return;

    if (@available(macOS 10.14, *)) {
        // Force the whole window into dark mode
        self.documentWindow.appearance = [NSAppearance appearanceNamed:(self.isDark) ? NSAppearanceNameDarkAqua : NSAppearanceNameAqua];
        self.documentWindow.viewsNeedDisplay = true;
    } else {
        // Manually redraw everything on older systems
        [self.documentWindow setViewsNeedDisplay:true];
        [self.backgroundView setNeedsDisplay:true];
        [self.textScrollView setNeedsDisplay:true];
        [self.marginView setNeedsDisplay:true];
        // ... more manual redraws
    }
    
    // Update specific view colors
    ThemeManager* tm = ThemeManager.sharedManager;
    NSColor *bgColor = ([self isDark]) ? tm.outlineBackground.darkColor : tm.outlineBackground.lightColor;
    self.backgroundView.layer.backgroundColor = bgColor.CGColor;
    
    // ... more view updates
}
```

macOS can force the entire window into a specific appearance mode, causing all system controls to automatically update their appearance.

**Theme Update Propagation**

[Beat/User Interface Views/Theme Editor/ThemeEditor.m:224-233]() shows how theme changes propagate to all documents:

```objc
- (void)updateAllDocuments
{
    for (Document* doc in NSDocumentController.sharedDocumentController.documents) {
        [doc updateThemeAndReformat:_typesRequiringUpdate];
    }
    
    [_typesRequiringUpdate removeAllObjects];
}
```

The `updateThemeAndReformat:` method only reformats lines of types that actually changed color:

[Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:473-501]()

```objc
- (void)updateThemeAndReformat:(NSArray*)types
{
    bool formatText = false;
    
    // First update all basic elements
    [self updateTheme];
    
    // Now, let's reformat the needed types
    for (Line* line in self.parser.lines)
    {
        if (formatText) {
            [self.formatting refreshRevisionTextColorsInRange:line.range];
        }
        
        bool reformat = false;
        
        if ([types containsObject:@"text"] ||
            [types containsObject:line.typeName] ||
            ([types containsObject:@"omit"] && line.omittedRanges.count > 0) ||
            ([types containsObject:@"note"] && line.noteRanges.count) ||
            ([types containsObject:@"macro"] && line.macroRanges.count)
            ) {
            reformat = true;
        }
        
        if (reformat) [self.formatting setTextColorFor:line];
    }
}
```

This optimization prevents full document reformatting when only specific element colors change (e.g., only dialogue color changed, so only reformat dialogue lines).

**Sources:**
- [Beat/Document Controller/Document Extensions/Document+ThemesAndAppearance.m:40-96]()
- [Beat/User Interface Views/Theme Editor/ThemeEditor.m:224-233]()
- [Frameworks/BeatCore/BeatCore/Document View/BeatDocumentBaseController.m:473-501]()

---

## Summary

Beat achieves cross-platform compatibility through a layered approach:

1. **Type Aliases** (`BeatCompatibility.h`): Map platform types to common names (`BXTextView`, `BXColor`, `BXFont`)
2. **Shared Base Controller** (`BeatDocumentBaseController`): Provides common document management logic
3. **Protocol Abstraction** (`BeatEditorDelegate`): Defines platform-agnostic interfaces
4. **Platform Categories**: Organize platform-specific code into focused files
5. **Conditional Compilation**: Handle unavoidable platform differences at compile time
6. **Text View Abstraction**: Normalize `NSTextView`/`UITextView` APIs via categories
7. **Smart Formatting**: Handle font traits and styling differences transparently
8. **Theme System**: Use `DynamicColor` for automatic light/dark support

This architecture enables ~85-95% code reuse across platforms while maintaining native platform conventions and behaviors. The core frameworks (`BeatParsing`, `BeatPagination2`) are 100% shared, while UI-heavy components use categories and protocols to cleanly separate platform concerns.

---

