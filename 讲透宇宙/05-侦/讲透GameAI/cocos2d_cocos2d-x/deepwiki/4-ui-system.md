<!-- source: DeepWiki mcp.deepwiki.com · repo cocos2d/cocos2d-x · page 4 UI System · fetched 2026-11-12 -->

# UI System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cocos/2d/CCTextFieldTTF.cpp
- cocos/2d/CCTextFieldTTF.h
- cocos/ui/CocosGUI.h
- cocos/ui/UIButton.cpp
- cocos/ui/UIButton.h
- cocos/ui/UICheckBox.cpp
- cocos/ui/UICheckBox.h
- cocos/ui/UIImageView.cpp
- cocos/ui/UIImageView.h
- cocos/ui/UILayout.cpp
- cocos/ui/UILayout.h
- cocos/ui/UILayoutParameter.cpp
- cocos/ui/UILayoutParameter.h
- cocos/ui/UIListView.cpp
- cocos/ui/UIListView.h
- cocos/ui/UILoadingBar.cpp
- cocos/ui/UILoadingBar.h
- cocos/ui/UIPageView.cpp
- cocos/ui/UIPageView.h
- cocos/ui/UIPageViewIndicator.cpp
- cocos/ui/UIPageViewIndicator.h
- cocos/ui/UIScale9Sprite.cpp
- cocos/ui/UIScale9Sprite.h
- cocos/ui/UIScrollView.cpp
- cocos/ui/UIScrollView.h
- cocos/ui/UIScrollViewBar.cpp
- cocos/ui/UIScrollViewBar.h
- cocos/ui/UISlider.cpp
- cocos/ui/UISlider.h
- cocos/ui/UIText.cpp
- cocos/ui/UIText.h
- cocos/ui/UITextAtlas.cpp
- cocos/ui/UITextAtlas.h
- cocos/ui/UITextBMFont.cpp
- cocos/ui/UITextBMFont.h
- cocos/ui/UITextField.cpp
- cocos/ui/UITextField.h
- cocos/ui/UIWidget.cpp
- cocos/ui/UIWidget.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/CocosGUIScene.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIButtonTest/UIButtonTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIButtonTest/UIButtonTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UICheckBoxTest/UICheckBoxTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UICheckBoxTest/UICheckBoxTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIFocusTest/UIFocusTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIFocusTest/UIFocusTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIImageViewTest/UIImageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIImageViewTest/UIImageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIListViewTest/UIListViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UILoadingBarTest/UILoadingBarTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UILoadingBarTest/UILoadingBarTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIPageViewTest/UIPageViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScale9SpriteTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScale9SpriteTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISceneManager.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISceneManager.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIScrollViewTest/UIScrollViewTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISliderTest/UISliderTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UISliderTest/UISliderTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UITextFieldTest/UITextFieldTest.cpp
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UITextFieldTest/UITextFieldTest.h
- tests/cpp-tests/Classes/UITest/CocoStudioGUITest/UIWidgetAddNodeTest/UIWidgetAddNodeTest.cpp
- tests/cpp-tests/Resources/Images/blocks9cr.png
- tests/cpp-tests/Resources/Images/blocks9ss.plist
- tests/cpp-tests/Resources/hd/Images/blocks9c.png
- tests/cpp-tests/Resources/hd/Images/blocks9cr.png
- tests/cpp-tests/Resources/hd/Images/blocks9r.png
- tests/cpp-tests/Resources/hd/Images/blocks9ss.plist

</details>



The Cocos2d-x UI System provides a comprehensive framework for creating interactive user interfaces in games and applications. This document covers the core UI components, their hierarchy, and how to use them to build dynamic interfaces.

For information about the rendering system that powers the UI visuals, see the [Rendering System](#3).

## Core Architecture

The UI system in Cocos2d-x follows a hierarchical design with a common base class that provides shared functionality across all UI components.

```mermaid
classDiagram
    ProtectedNode <|-- Widget
    Widget <|-- Layout
    Layout <|-- ScrollView
    ScrollView <|-- ListView
    ListView <|-- PageView
    Widget <|-- Button
    Widget <|-- Text
    Widget <|-- TextField
    Widget <|-- ImageView
    Widget <|-- Slider
    Widget <|-- LoadingBar
    Widget <|-- CheckBox
    
    class Widget {
        +setEnabled()
        +setTouchEnabled()
        +setBright()
        +setPosition()
        +setContentSize()
        +addTouchEventListener()
        #_touchEnabled
        #_bright
        #_highlight
    }
    
    class Layout {
        +setClippingEnabled()
        +setBackGroundImage()
        +setBackGroundColor()
        +setLayoutType()
        #_layoutType
        #_clippingEnabled
    }
    
    class ScrollView {
        +setDirection()
        +setInnerContainerSize()
        +scrollToTop()
        +scrollToBottom()
        +setBounceEnabled()
        #_direction
        #_innerContainer
    }
    
    class ListView {
        +pushBackDefaultItem()
        +pushBackCustomItem()
        +insertDefaultItem()
        +setItemModel()
        +setGravity()
        #_items
    }
    
    class PageView {
        +addPage()
        +scrollToPage()
        +setIndicatorEnabled()
        +getCurrentPageIndex()
        #_indicator
    }
```

Sources: [cocos/ui/UIWidget.h](), [cocos/ui/UILayout.h](), [cocos/ui/UIScrollView.h](), [cocos/ui/UIListView.h](), [cocos/ui/UIPageView.h]()

## Widget Base Class

The `Widget` class serves as the foundation for all UI components in Cocos2d-x. It inherits from `ProtectedNode` and provides common functionality for handling touch events, visual states, and positioning.

### Key Properties

| Property | Description |
|----------|-------------|
| Touch Enabled | Controls whether the widget responds to touch events |
| Focus Enabled | Controls whether the widget can receive focus for keyboard navigation |
| Position Type | Can be ABSOLUTE or PERCENT, affecting how position is calculated |
| Size Type | Can be ABSOLUTE or PERCENT, affecting how size is calculated |
| Bright Style | Controls the visual state (NORMAL, HIGHLIGHT) |

### Touch Events

Widgets can receive and handle touch events through a callback mechanism:

```mermaid
sequenceDiagram
    participant User
    participant Widget
    participant Callback

    User->>Widget: Touch on widget
    Widget->>Widget: onTouchBegan()
    Widget->>Widget: setHighlighted(true)
    
    User->>Widget: Move finger
    Widget->>Widget: onTouchMoved()
    
    User->>Widget: Lift finger
    Widget->>Widget: onTouchEnded()
    Widget->>Widget: setHighlighted(false)
    Widget->>Callback: Invoke touch callback
```

To register a touch event listener:

```cpp
button->addTouchEventListener([&](Ref* sender, Widget::TouchEventType type) {
    // Handle different touch events here
    switch (type) {
        case Widget::TouchEventType::BEGAN:
            // Touch began
            break;
        case Widget::TouchEventType::ENDED:
            // Touch ended
            break;
        // More cases...
    }
});
```

Sources: [cocos/ui/UIWidget.cpp:761-844](), [cocos/ui/UIWidget.h:121-125]()

## Container Widgets

### Layout

The `Layout` class is a container widget that provides various ways to arrange its children. It extends `Widget` and adds support for background customization, clipping, and different layout types.

#### Layout Types

```mermaid
graph TD
    subgraph "Layout Types"
        A["ABSOLUTE<br>(Free positioning)"]
        B["VERTICAL<br>(Stack vertically)"]
        C["HORIZONTAL<br>(Stack horizontally)"]
        D["RELATIVE<br>(Position relative to others)"]
    end
    
    Layout-->A
    Layout-->B
    Layout-->C
    Layout-->D
```

#### Usage Example

```cpp
auto layout = Layout::create();
layout->setLayoutType(Layout::Type::VERTICAL);
layout->setContentSize(Size(300, 200));
layout->setBackGroundColorType(Layout::BackGroundColorType::SOLID);
layout->setBackGroundColor(Color3B(50, 50, 50));
layout->setClippingEnabled(true);
```

Sources: [cocos/ui/UILayout.h:110-125](), [cocos/ui/UILayout.cpp:891-953]()

### ScrollView

The `ScrollView` class extends `Layout` to provide scrolling functionality. It creates an inner container that can be larger than the visible area and allows the user to scroll through the content.

#### Key Features

- Directional scrolling (VERTICAL, HORIZONTAL, or BOTH)
- Inertial scrolling with momentum
- Bounce effect at boundaries
- Customizable scrollbars
- Programmatic scrolling methods

```mermaid
graph TD
    subgraph "ScrollView"
        Visible["Visible Area<br>(ScrollView size)"]
        Inner["Inner Container<br>(Can be larger)"]
        
        Visible-->Inner
        
        subgraph "Inner Container"
            C1["Child 1"]
            C2["Child 2"]
            C3["..."]
            CN["Child N"]
        end
    end
```

Sources: [cocos/ui/UIScrollView.h:46-116](), [cocos/ui/UIScrollView.cpp:53-102]()

### ListView

The `ListView` class extends `ScrollView` to provide a scrollable list of items. It supports both vertical and horizontal orientations, item models for repeated items, and various gravity options.

#### Key Features

- Item selection and events
- Item model for creating repeated items
- Gravity options for alignment
- Magnetic scrolling to align items

```cpp
auto listView = ListView::create();
listView->setDirection(ScrollView::Direction::VERTICAL);
listView->setGravity(ListView::Gravity::CENTER_HORIZONTAL);
listView->setItemsMargin(10);

// Using an item model
auto model = Button::create("normal.png");
listView->setItemModel(model);
listView->pushBackDefaultItem(); // Adds a clone of the model
```

Sources: [cocos/ui/UIListView.h:47-92](), [cocos/ui/UIListView.cpp:36-83]()

### PageView

The `PageView` class extends `ListView` to provide a paging interface. It organizes content into discrete pages and allows the user to flip between them.

#### Key Features

- Page indicators
- Page turning events
- Methods for adding, removing, and navigating pages

```cpp
auto pageView = PageView::create();
pageView->setDirection(PageView::Direction::HORIZONTAL);
pageView->setIndicatorEnabled(true);

// Add pages
auto page1 = Layout::create();
page1->setContentSize(Size(200, 200));
pageView->addPage(page1);

// Navigate programmatically
pageView->scrollToPage(1); // Scroll to page with index 1
```

Sources: [cocos/ui/UIPageView.h:46-69](), [cocos/ui/UIPageView.cpp:36-102]()

## Interactive Widgets

### Button

The `Button` class provides a standard button implementation with normal, pressed, and disabled states.

```mermaid
graph TD
    subgraph "Button"
        N["Normal Renderer"]
        C["Clicked Renderer"]
        D["Disabled Renderer"]
        T["Title Renderer<br>(Label)"]
    end
    
    Click["User Click"]-->C
    Disable["Disabled State"]-->D
    Normal["Normal State"]-->N
    
    N-->T
    C-->T
    D-->T
```

#### Key Features

- Support for normal, pressed, and disabled textures
- Text labels
- Scale9 support for resizable buttons
- Zoom effect on press

```cpp
auto button = Button::create("normal.png", "pressed.png", "disabled.png");
button->setTitleText("Button");
button->setTitleColor(Color3B::WHITE);
button->setScale9Enabled(true);
button->setContentSize(Size(200, 80));
button->addTouchEventListener([](Ref* sender, Widget::TouchEventType type) {
    if (type == Widget::TouchEventType::ENDED) {
        // Handle button press
    }
});
```

Sources: [cocos/ui/UIButton.h:49-84](), [cocos/ui/UIButton.cpp:48-134]()

### Slider

The `Slider` class provides a way to select a value from a range using a sliding ball.

#### Key Features

- Ball thumb for sliding
- Progress bar display
- Value range control (0-100 by default)
- Event callback for value changes

```cpp
auto slider = Slider::create("bar.png", "thumb.png");
slider->setPercent(50); // Set to middle position
slider->addEventListener([](Ref* sender, Slider::EventType type) {
    if (type == Slider::EventType::ON_PERCENTAGE_CHANGED) {
        auto slider = dynamic_cast<Slider*>(sender);
        int percent = slider->getPercent();
        // Use the percentage value
    }
});
```

Sources: [cocos/ui/UISlider.cpp:48-134]()

### TextField

The `TextField` class provides text input functionality.

#### Key Features

- Text input handling
- Password mode
- Maximum length constraint
- Placeholder text
- Event callbacks for text changes

```cpp
auto textField = TextField::create("Placeholder", "fonts/arial.ttf", 30);
textField->setMaxLength(10);
textField->setPasswordEnabled(true); // For password input
textField->addEventListener([](Ref* sender, TextField::EventType type) {
    if (type == TextField::EventType::INSERT_TEXT) {
        // Text was inserted
    } else if (type == TextField::EventType::DELETE_BACKWARD) {
        // Text was deleted
    }
});
```

Sources: [cocos/ui/UITextField.cpp:46-163]()

## Display Widgets

### Text

The `Text` class provides static text display with various formatting options.

#### Key Features

- System and TTF font support
- Text alignment options
- Rich text support
- Shadow and outline effects

```cpp
auto text = Text::create("Hello World", "fonts/arial.ttf", 30);
text->setTextColor(Color4B::WHITE);
text->setTextHorizontalAlignment(TextHAlignment::CENTER);
text->enableShadow(Color4B::BLACK, Size(2, -2));
```

Sources: [cocos/ui/UIText.cpp:38-70]()

### ImageView

The `ImageView` class displays images with various options.

#### Key Features

- Support for local files and sprite frames
- Scale9 support for resizable images
- Touch events for interactive images

```cpp
auto imageView = ImageView::create("image.png");
imageView->setScale9Enabled(true);
imageView->setContentSize(Size(200, 100));
```

Sources: [cocos/ui/UIImageView.cpp:1-30]()

### LoadingBar

The `LoadingBar` class provides a progress indicator.

#### Key Features

- Left-to-right or right-to-left progress
- Percentage-based progress control

```cpp
auto loadingBar = LoadingBar::create("progress_bar.png");
loadingBar->setDirection(LoadingBar::Direction::LEFT);
loadingBar->setPercent(75); // 75% complete
```

Sources: [cocos/ui/UILoadingBar.cpp:45-59]()

## Advanced Features

### Scale9Sprite

The `Scale9Sprite` class provides a way to create resizable sprites without distortion using 9-slice scaling.

```mermaid
graph TD
    subgraph "Scale9Sprite Slicing"
        TL["Top Left"]
        TC["Top Center"]
        TR["Top Right"]
        ML["Middle Left"]
        MC["Middle Center"]
        MR["Middle Right"]
        BL["Bottom Left"]
        BC["Bottom Center"]
        BR["Bottom Right"]
    end
    
    TL --- TC --- TR
    |      |      |
    ML --- MC --- MR
    |      |      |
    BL --- BC --- BR
    
    MC-->Stretch["Stretches in<br>both directions"]
    TC-->StretchH["Stretches<br>horizontally"]
    ML-->StretchV["Stretches<br>vertically"]
    TL-->Fixed["Fixed size"]
```

The corners remain fixed in size, while the edges and center stretch to fit the desired dimensions.

```cpp
auto sprite = Scale9Sprite::create("button.png", Rect(0, 0, 100, 100), Rect(20, 20, 60, 60));
sprite->setContentSize(Size(200, 80));
```

Sources: [cocos/ui/UIScale9Sprite.h:26-35](), [cocos/ui/UIScale9Sprite.cpp:131-236]()

### Focus Navigation

The UI system supports keyboard and gamepad navigation through a focus system.

```mermaid
graph LR
    subgraph "Focus Navigation"
        Up["Up"]
        Down["Down"]
        Left["Left"]
        Right["Right"]
        
        Widget1["Widget 1<br>(Focused)"]
        Widget2["Widget 2"]
        Widget3["Widget 3"]
        Widget4["Widget 4"]
        
        Widget1 -- "Right" --> Widget2
        Widget1 -- "Down" --> Widget3
        Widget3 -- "Right" --> Widget4
    end
```

To enable focus:

```cpp
widget->setFocusEnabled(true);
```

Sources: [cocos/ui/UIWidget.cpp:44-138]()

## Layout Examples

### Creating a Basic UI Layout

```cpp
// Create a root layout
auto rootLayout = Layout::create();
rootLayout->setContentSize(Director::getInstance()->getVisibleSize());
rootLayout->setLayoutType(Layout::Type::VERTICAL);
rootLayout->setGravity(LinearLayoutParameter::LinearGravity::CENTER_HORIZONTAL);

// Add a title
auto titleText = Text::create("Game Title", "fonts/arial.ttf", 40);
rootLayout->addChild(titleText);

// Add buttons
auto startButton = Button::create("button_normal.png", "button_pressed.png");
startButton->setTitleText("Start Game");
startButton->addTouchEventListener([](Ref* sender, Widget::TouchEventType type) {
    if (type == Widget::TouchEventType::ENDED) {
        // Start game
    }
});
rootLayout->addChild(startButton);

// Add to scene
scene->addChild(rootLayout);
```

### Creating a Scrollable List

```cpp
// Create a ListView
auto listView = ListView::create();
listView->setDirection(ScrollView::Direction::VERTICAL);
listView->setContentSize(Size(300, 400));
listView->setBounceEnabled(true);

// Add items
for (int i = 0; i < 20; i++) {
    auto item = Layout::create();
    item->setContentSize(Size(300, 60));
    
    auto text = Text::create("Item " + std::to_string(i), "fonts/arial.ttf", 30);
    text->setPosition(Vec2(150, 30));
    item->addChild(text);
    
    listView->pushBackCustomItem(item);
}

// Add to scene
scene->addChild(listView);
```

Sources: [cocos/ui/UIListView.cpp:244-296]()

## Best Practices

1. **Widget Hierarchy**: Organize your UI elements using Layouts for proper organization and responsiveness
2. **Touch Event Handling**: Use callbacks rather than subclassing for handling touch events
3. **Memory Management**: Set textures using resource paths when possible instead of creating new sprites
4. **Responsive Design**: Use percentage positioning and sizing for adaptable interfaces
5. **Focus Navigation**: Enable focus on interactive elements for keyboard/gamepad support

By understanding and utilizing these UI components, you can create complex, interactive interfaces for your Cocos2d-x applications.

---

