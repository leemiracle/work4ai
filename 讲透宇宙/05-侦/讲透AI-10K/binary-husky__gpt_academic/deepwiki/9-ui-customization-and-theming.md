<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 9 UI Customization and Theming · fetched 2026-11-19 -->

# UI Customization and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [shared_utils/cookie_manager.py](shared_utils/cookie_manager.py)
- [themes/common.css](themes/common.css)
- [themes/common.js](themes/common.js)
- [themes/gui_floating_menu.py](themes/gui_floating_menu.py)
- [themes/gui_toolbar.py](themes/gui_toolbar.py)
- [themes/init.js](themes/init.js)
- [themes/theme.py](themes/theme.py)
- [themes/welcome.js](themes/welcome.js)
- [version](version)

</details>



## Purpose and Scope

This document describes the UI customization and theming system in GPT Academic, which allows users to personalize the application's appearance and layout. This includes selecting themes, configuring fonts, toggling dark mode, customizing button layouts, and persisting user preferences through cookies. 

For information about the overall system architecture and how the UI fits into the application, see [System Architecture](#2). For details about plugin configuration and button customization from a functional perspective, see [Plugin Development](#4).

---

## System Overview

The theming system consists of three layers:

1. **Backend Theme Engine** (`themes/theme.py`) - Loads theme definitions and manages cookie serialization
2. **Client-Side JavaScript** (`themes/init.js`, `themes/common.js`) - Applies user preferences and handles dynamic UI changes
3. **CSS Styling** (`themes/common.css`, theme-specific CSS files) - Defines visual appearance

```mermaid
graph TB
    subgraph "Backend Theme System"
        ThemePy["theme.py<br/>load_dynamic_theme()"]
        CookieManager["cookie_manager.py<br/>make_cookie_cache()"]
        ConfigPy["config.py<br/>THEME, FONT, DARK_MODE"]
    end
    
    subgraph "Available Themes"
        DefaultTheme["default.py<br/>adjust_theme<br/>advanced_css"]
        GreenTheme["green.py<br/>Chuanhu-Small-and-Beautiful"]
        ContrastTheme["contrast.py<br/>High-Contrast"]
        GradioTheme["gradios.py<br/>dynamic_set_theme()"]
    end
    
    subgraph "Client JavaScript"
        InitJS["init.js<br/>GptAcademicJavaScriptInit()"]
        CommonJS["common.js<br/>UI utilities"]
        WelcomeJS["welcome.js<br/>WelcomeMessage class"]
    end
    
    subgraph "Styling"
        CommonCSS["common.css<br/>Base styles"]
        ThemeCSS["Theme-specific CSS<br/>advanced_css"]
    end
    
    subgraph "UI Components"
        Toolbar["gui_toolbar.py<br/>define_gui_toolbar()"]
        FloatingMenu["gui_floating_menu.py<br/>define_gui_floating_menu()"]
        MainGradio["main.py<br/>Gradio interface"]
    end
    
    ConfigPy --> ThemePy
    ThemePy --> DefaultTheme
    ThemePy --> GreenTheme
    ThemePy --> ContrastTheme
    ThemePy --> GradioTheme
    
    ThemePy --> MainGradio
    CookieManager --> MainGradio
    
    MainGradio --> Toolbar
    MainGradio --> FloatingMenu
    
    InitJS --> CommonJS
    InitJS --> WelcomeJS
    
    ThemeCSS --> MainGradio
    CommonCSS --> MainGradio
    
    Toolbar --> InitJS
    FloatingMenu --> InitJS
```

**Sources:** [themes/theme.py:1-144](), [themes/init.js:1-409](), [themes/common.js:1-797](), [themes/gui_toolbar.py:1-44]()

---

## Theme Loading Architecture

### Backend Theme System

The `load_dynamic_theme()` function in `theme.py` selects and loads theme modules based on the `THEME` configuration:

| Theme Value | Module | Description |
|------------|--------|-------------|
| `"Chuanhu-Small-and-Beautiful"` | `themes/green.py` | Green-themed interface with small aesthetic |
| `"High-Contrast"` | `themes/contrast.py` | High contrast theme for accessibility |
| Path with `/` (e.g., `"user/theme"`) | `themes/gradios.py` | Dynamically loaded Gradio community theme |
| Default | `themes/default.py` | Standard theme |

**Theme Loading Flow:**

```mermaid
sequenceDiagram
    participant Config as config.py
    participant ThemePy as theme.py<br/>load_dynamic_theme()
    participant ThemeModule as Theme Module<br/>(green/contrast/default)
    participant MainPy as main.py
    participant GradioUI as Gradio Interface
    
    Config->>ThemePy: get_conf("THEME")
    
    alt Chuanhu-Small-and-Beautiful
        ThemePy->>ThemeModule: import themes.green
    else High-Contrast
        ThemePy->>ThemeModule: import themes.contrast
    else Community Theme
        ThemePy->>ThemeModule: import themes.gradios<br/>dynamic_set_theme()
    else Default
        ThemePy->>ThemeModule: import themes.default
    end
    
    ThemeModule-->>ThemePy: adjust_theme, advanced_css
    ThemePy-->>MainPy: Theme configuration
    MainPy->>GradioUI: Apply theme + CSS
    GradioUI-->>MainPy: Rendered interface
```

**Sources:** [themes/theme.py:17-43]()

### Theme Components

Each theme module provides two key exports:

1. **`adjust_theme`** - Gradio theme object or configuration
2. **`advanced_css`** - CSS string for custom styling beyond Gradio's built-in theming

**Sources:** [themes/theme.py:17-39]()

---

## Font Customization System

### Font Configuration

Fonts are configured through the toolbar (`gui_toolbar.py`) and persisted via cookies:

**Font Selection Interface:**

```mermaid
graph LR
    User["User"] -->|"Select font"| FontDropdown["fontfamily_dropdown<br/>gui_toolbar.py"]
    FontDropdown -->|"Trigger JS"| ProcessFont["processFontFamily()<br/>init.js:8-25"]
    ProcessFont -->|"Parse syntax"| CheckAvail["checkFontAvailability()<br/>init.js:28-44"]
    
    CheckAvail -->|"Font exists"| ApplyFont["Apply directly<br/>chatbot.style.fontFamily"]
    CheckAvail -->|"Font missing + URL"| LoadFont["loadFont()<br/>init.js:64-79"]
    LoadFont --> ApplyFont
    
    ApplyFont --> SaveCookie["setCookie()<br/>'js_fontfamily'"]
```

**Sources:** [themes/init.js:8-129](), [themes/gui_toolbar.py:26-27]()

### Font Specification Syntax

Font names support two formats:

1. **Simple name**: `"Arial"` - Uses system font if available
2. **With URL**: `"CustomFont (FontName @ https://fonts.googleapis.com/...)"` - Downloads font if not available

The `processFontFamily()` function parses this syntax:

**Example:**
```javascript
// Input: "MyFont (Roboto @ https://fonts.googleapis.com/css?family=Roboto)"
// Output: { fontName: "Roboto", fontUrl: "https://fonts.googleapis.com/css?family=Roboto" }
```

**Sources:** [themes/init.js:8-25]()

### Font Loading Mechanism

The font system implements a three-stage process:

1. **Parse font specification** - Extract font name and optional URL
2. **Check availability** - Use Canvas API to detect if font exists locally
3. **Load if needed** - Dynamically inject `<link>` tag for remote fonts

**Sources:** [themes/init.js:28-79](), [themes/init.js:80-129]()

### Font Size Adjustment

Font size is controlled via CSS custom property:

```css
:root {
    --gpt-academic-message-font-size: 15px;
}

.message {
    font-size: var(--gpt-academic-message-font-size) !important;
}
```

JavaScript updates this property dynamically:

```javascript
document.documentElement.style.setProperty(
    '--gpt-academic-message-font-size',
    `${fontsize}px`
);
```

**Sources:** [themes/common.css:1-7](), [themes/init.js:116-121]()

---

## Dark Mode System

### Toggle Mechanism

Dark mode is implemented by adding/removing the `.dark` class on the `<body>` element:

**Dark Mode State Machine:**

```mermaid
stateDiagram-v2
    [*] --> CheckCookie: Page Load
    CheckCookie --> LightMode: Cookie = "False"
    CheckCookie --> DarkMode: Cookie = "True"
    CheckCookie --> InitialState: No Cookie
    
    LightMode --> DarkMode: User clicks toggle<br/>Add .dark class<br/>setCookie("True")
    DarkMode --> LightMode: User clicks toggle<br/>Remove .dark class<br/>setCookie("False")
    
    InitialState --> LightMode: Default behavior
```

**Sources:** [themes/theme.py:78-87](), [themes/init.js:165-177]()

### Implementation Details

**JavaScript Toggle Function:**

The `js_code_for_toggle_darkmode` function toggles the dark mode state:

```javascript
() => {
    if (document.querySelectorAll('.dark').length) {
        setCookie("js_darkmode_cookie", "False", 365);
        document.querySelectorAll('.dark').forEach(el => el.classList.remove('dark'));
    } else {
        setCookie("js_darkmode_cookie", "True", 365);
        document.querySelector('body').classList.add('dark');
    }
}
```

**Sources:** [themes/theme.py:78-87]()

**Initialization on Page Load:**

```javascript
// Read cookie
if (getCookie("js_darkmode_cookie")) {
    dark = getCookie("js_darkmode_cookie")
}
dark = dark == "True";

// Apply state
if (dark) {
    document.querySelector('body').classList.add('dark');
}
```

**Sources:** [themes/init.js:165-177]()

---

## Cookie-Based State Management

### Architecture

User preferences are persisted using a dual-storage system:

1. **Browser Cookies** - Store serialized preference data
2. **LocalStorage** - Backup storage for certain preferences

**Cookie Management Flow:**

```mermaid
graph TB
    subgraph "Backend State"
        CookiesState["gr.State(cookies)<br/>Python dict"]
        CookieManager["cookie_manager.py<br/>make_cookie_cache()"]
    end
    
    subgraph "Frontend Storage"
        BrowserCookie["document.cookie<br/>js_*_cookie keys"]
        LocalStorage["localStorage<br/>web_cookie_cache"]
        HiddenTextbox["gr.Textbox<br/>elem_id='web_cookie_cache'<br/>visible=False"]
    end
    
    subgraph "Serialization"
        ToStr["to_cookie_str()<br/>JSON + Base64"]
        FromStr["from_cookie_str()<br/>Base64 + JSON"]
    end
    
    CookiesState -->|"Serialize"| ToStr
    ToStr --> HiddenTextbox
    HiddenTextbox -->|"JavaScript"| LocalStorage
    
    LocalStorage -->|"Read on load"| HiddenTextbox
    HiddenTextbox -->|"Deserialize"| FromStr
    FromStr --> CookiesState
    
    BrowserCookie -->|"getCookie()"| CookiesState
    CookiesState -->|"setCookie()"| BrowserCookie
```

**Sources:** [themes/theme.py:51-69](), [shared_utils/cookie_manager.py:64-73]()

### Cookie Key Naming Convention

| Cookie Key | Purpose | Values |
|-----------|---------|--------|
| `js_darkmode_cookie` | Dark mode state | `"True"` / `"False"` |
| `js_fontfamily` | Selected font | Font name string |
| `js_fontsize` | Font size | Number as string |
| `js_system_prompt_cookie` | System prompt text | Text content |
| `js_temperature_cookie` | LLM temperature | Float as string |
| `js_md_dropdown_cookie` | Selected model | Model identifier |
| `js_clearbtn_show_cookie` | Clear button visibility | `"True"` / `"False"` |
| `js_live2d_show_cookie` | Live2D visibility | `"True"` / `"False"` |
| `js_auto_read_cookie` | Auto TTS reading | `"True"` / `"False"` |
| `js_show_title` | Main title visibility | `"True"` / `"False"` |
| `js_show_subtitle` | Subtitle visibility | `"True"` / `"False"` |
| `js_show_footer` | Footer/logo visibility | `"True"` / `"False"` |
| `web_cookie_cache` | Custom button configs | Base64-encoded JSON |

**Sources:** [themes/init.js:165-363](), [themes/common.js:94-120]()

### Serialization Format

**Custom button configuration** is stored in `web_cookie_cache` using the following format:

```javascript
// JavaScript object
{
    "custom_bnt": {
        "自定义按钮1": {
            "Title": "My Custom Button",
            "Prefix": "Please translate: ",
            "Suffix": ""
        }
    }
}

// Serialized as: JSON.stringify() → base64.b64encode() → Cookie string
```

**Sources:** [themes/theme.py:57-68](), [shared_utils/cookie_manager.py:28-62]()

---

## Layout Configuration

### Panel Visibility Control

The UI consists of multiple collapsible panels controlled by checkboxes:

**Panel Toggle System:**

```mermaid
graph TB
    Checkbox["CheckboxGroup elem_id='cbs'<br/>gui_toolbar.py"]
    JSHandler["js_code_show_or_hide<br/>theme.py:97-142"]
    
    Checkbox -->|"onChange"| JSHandler
    
    JSHandler -->|"includes('基础功能区')"| BasicPanel["#basic-panel<br/>display: block/none"]
    JSHandler -->|"includes('函数插件区')"| PluginPanel["#plugin-panel<br/>display: block/none"]
    JSHandler -->|"includes('输入清除键')"| ClearBtn["#elem_clear, #elem_clear2<br/>display: block/none"]
    
    JSHandler --> SetCookie["setCookie('js_clearbtn_show_cookie')"]
```

**Sources:** [themes/theme.py:97-142](), [themes/gui_toolbar.py:28]()

### Available Panel Options

| Checkbox Label | Element ID | Default State |
|---------------|-----------|---------------|
| 基础功能区 (Basic Functions) | `#basic-panel` | Visible |
| 函数插件区 (Function Plugins) | `#plugin-panel` | Visible |
| 浮动输入区 (Floating Input) | `#f_area_input_secondary` | Hidden |
| 输入清除键 (Clear Button) | `#elem_clear`, `#elem_clear2` | Hidden |
| 插件参数区 (Plugin Args) | `#plugin_arg_panel` | Varies |

**Sources:** [themes/gui_toolbar.py:28](), [themes/theme.py:104-138]()

### Layout Modes

The system supports two layout modes (configured via `LAYOUT` in `config.py`):

1. **`"LEFT-RIGHT"`** - Chatbot on left, controls on right
2. **`"TOP-BOTTOM"`** - Chatbot on top, controls on bottom

The layout mode affects how the `chatbotAutoHeight()` function adjusts the chatbot panel height:

```javascript
if (layout === "LEFT-RIGHT") { 
    chatbotAutoHeight(); 
}
```

**Sources:** [themes/init.js:158](), [themes/common.js:505-534]()

---

## Client-Side JavaScript Architecture

### Initialization Flow

The `GptAcademicJavaScriptInit()` function orchestrates the entire client-side initialization:

**Initialization Sequence:**

```mermaid
sequenceDiagram
    participant PageLoad as Page Load
    participant InitJS as GptAcademicJavaScriptInit()
    participant Cookies as Cookie System
    participant UI as UI Components
    participant Welcome as WelcomeMessage
    
    PageLoad->>InitJS: Call with params<br/>(dark, prompt, live2d, layout, tts)
    
    InitJS->>InitJS: remove_legacy_cookie()
    InitJS->>InitJS: audio_fn_init()
    InitJS->>InitJS: minor_ui_adjustment()
    InitJS->>InitJS: ButtonWithDropdown_init()
    
    InitJS->>Welcome: new WelcomeMessage()
    Welcome->>Welcome: begin_render()
    
    InitJS->>Cookies: Load preferences
    
    alt Dark Mode Cookie Exists
        Cookies-->>InitJS: dark = "True"/"False"
        InitJS->>UI: Add/remove .dark class
    end
    
    alt Font Cookie Exists
        Cookies-->>InitJS: fontfamily, fontsize
        InitJS->>UI: Apply font settings
    end
    
    alt Model Cookie Exists
        Cookies-->>InitJS: selected_model
        InitJS->>UI: Update model dropdown
        InitJS->>UI: Update chatbot label
    end
    
    alt Layout is LEFT-RIGHT
        InitJS->>UI: chatbotAutoHeight()
        InitJS->>UI: limit_scroll_position()
    end
    
    InitJS->>UI: Setup MutationObserver<br/>for chatbot changes
```

**Sources:** [themes/init.js:139-365]()

### Key JavaScript Functions

| Function | Purpose | File |
|----------|---------|------|
| `GptAcademicJavaScriptInit()` | Main initialization entry point | [themes/init.js:139-365]() |
| `gpt_academic_change_chatbot_font()` | Apply font settings to chatbot | [themes/init.js:80-129]() |
| `apply_checkbox_change_for_group2()` | Handle appearance checkbox changes | [themes/init.js:369-409]() |
| `chatbotAutoHeight()` | Dynamic height adjustment | [themes/common.js:505-534]() |
| `chatbotContentChanged()` | Update UI when chatbot content changes | [themes/common.js:403-425]() |
| `addCopyButton()` | Add copy button to bot messages | [themes/common.js:283-373]() |
| `toast_push()` | Display toast notifications | [themes/common.js:124-143]() |

**Sources:** [themes/init.js:1-409](), [themes/common.js:1-797]()

### Gradio Component Interaction

JavaScript communicates with Gradio components via custom events:

**Update Component Value:**

```javascript
const myEvent = new CustomEvent('gpt_academic_update_gradio_component', {
    detail: {
        data: "new value",
        elem_id: "component_id"
    }
});
window.dispatchEvent(myEvent);
```

**Read Component Value:**

```javascript
async function get_data_from_gradio_component(elem_id) {
    let comp = await get_gradio_component(elem_id);
    return comp.props.value;
}
```

**Sources:** [themes/common.js:8-53]()

---

## CSS Customization

### Base CSS Structure

The `common.css` file provides base styling applicable to all themes:

**Key CSS Features:**

| CSS Class/ID | Purpose | File Location |
|--------------|---------|---------------|
| `.message` | Chatbot message styling | [themes/common.css:5-7]() |
| `.message-btn-row` | Copy/audio button container | [themes/common.css:46-71]() |
| `.welcome-card-container` | Welcome screen layout | [themes/common.css:148-168]() |
| `.welcome-card` | Individual welcome cards | [themes/common.css:169-184]() |
| `#gpt-submit-row` | Submit button row styling | [themes/common.css:218-276]() |
| `.reasoning_process` | LLM reasoning display | [themes/common.css:316-324]() |
| `.raw_text` | Hidden raw text content | [themes/common.css:336-338]() |

**Sources:** [themes/common.css:1-408]()

### Custom Scrollbar Styling

```css
::-webkit-scrollbar {
    height: 12px;
    width: 12px;
}

::-webkit-scrollbar-track {
    background: #f1f1f1;
    border-radius: 12px;
}

::-webkit-scrollbar-thumb {
    background: #888;
    border-radius: 12px;
}
```

**Sources:** [themes/common.css:73-94]()

### Floating Component Styling

Floating panels (input area, custom menu) have specialized CSS:

```css
.floating-component #input-panel2 {
    border-top-left-radius: 0px;
    border-top-right-radius: 0px;
    border: solid;
    border-width: thin;
    border-top-width: 0;
}
```

**Sources:** [themes/common.css:123-145]()

---

## Welcome Screen System

### Architecture

The `WelcomeMessage` class manages an animated welcome screen that appears when the chatbot is empty:

**Welcome Card Lifecycle:**

```mermaid
stateDiagram-v2
    [*] --> CheckDisplay: Page Load / Resize
    
    CheckDisplay --> CanDisplay: Chatbot empty<br/>Width > 1200px<br/>No overflow
    CheckDisplay --> CannotDisplay: Chatbot not empty<br/>OR Width < 1200px<br/>OR Overflow
    
    CanDisplay --> ShowWelcome: visible = false
    CannotDisplay --> RemoveWelcome: visible = true
    
    ShowWelcome --> Visible: Create cards<br/>Fade in animation
    Visible --> RefreshCards: Every 15 seconds
    RefreshCards --> Visible: Shuffle & animate
    
    RemoveWelcome --> Hidden: Fade out animation
    Hidden --> [*]
```

**Sources:** [themes/welcome.js:1-384]()

### Welcome Card Structure

Each welcome card contains:

1. **SVG Icon** - Located at `themes/svg/*.svg`
2. **Title** - Clickable link to documentation
3. **Description** - Brief feature explanation
4. **URL** - Links to relevant documentation or video

**Card Data Structure:**

```javascript
{
    title: "环境配置教程",
    content: "配置模型和插件，释放大语言模型的学术应用潜力。",
    svg: "file=themes/svg/conf.svg",
    url: "https://github.com/binary-husky/gpt_academic/wiki/..."
}
```

**Sources:** [themes/welcome.js:3-82]()

### Visibility Detection

The welcome screen only displays when:

1. Chatbot is empty: `(await this.isChatbotEmpty())`
2. Page width ≥ 1200px: `page_width >= width_to_hide_welcome`
3. No overflow: `welcome_card_top >= chatbot_top`

**Sources:** [themes/welcome.js:210-242]()

### Card Refresh Mechanism

Cards automatically refresh every 15 seconds with a shuffle animation:

```javascript
async reflesh_cards() {
    // Shuffle static_welcome_message
    this.static_welcome_message_temp = this.shuffle(this.static_welcome_message);
    
    // Prioritize not-shown-previously cards
    const not_shown_previously = this.static_welcome_message_temp.filter(...);
    
    // Fade out → Update content → Fade in
    for (let card of this.card_array) {
        card.classList.add('hide');
        setTimeout(() => {
            // Update title, content, svg
            card.classList.remove('hide');
            card.classList.add('show');
        }, 100);
    }
}
```

**Sources:** [themes/welcome.js:131-189]()

---

## Custom Button Configuration

### Custom Button System Architecture

Users can create custom buttons with custom prompts via the floating menu:

**Custom Button Configuration Flow:**

```mermaid
graph TB
    User["User Input"] -->|"1. Select button"| Dropdown["basic_btn_dropdown<br/>gui_floating_menu.py"]
    User -->|"2. Enter title"| TitleInput["basic_fn_title"]
    User -->|"3. Enter prefix"| PrefixInput["basic_fn_prefix"]
    User -->|"4. Enter suffix"| SuffixInput["basic_fn_suffix"]
    
    Dropdown --> ConfirmBtn["basic_fn_confirm<br/>Confirm button"]
    TitleInput --> ConfirmBtn
    PrefixInput --> ConfirmBtn
    SuffixInput --> ConfirmBtn
    
    ConfirmBtn --> AssignBtn["assign_btn()<br/>cookie_manager.py"]
    
    AssignBtn --> UpdateCookie["Update cookies dict"]
    UpdateCookie --> SerializeCookie["to_cookie_str()<br/>JSON + Base64"]
    SerializeCookie --> WebCache["web_cookie_cache<br/>gr.Textbox"]
    WebCache --> LocalStorage["localStorage.setItem()"]
    
    AssignBtn --> UpdateButton["gr.update(visible, value)"]
    UpdateButton --> UIButton["Custom Button<br/>UI Component"]
```

**Sources:** [themes/gui_floating_menu.py:1-43](), [shared_utils/cookie_manager.py:28-62]()

### Available Button Slots

The system provides slots for custom buttons:

```python
AVAIL_BTN = [btn for btn in customize_btns.keys()] + [k for k in functional]
```

This includes:
- **Predefined buttons** from `core_functional.py` (e.g., "英译中", "学术中英互译")
- **Custom button slots** (e.g., "自定义按钮1", "自定义按钮2", ...)

**Sources:** [themes/gui_floating_menu.py:24]()

### Button Configuration Storage

Custom button configurations are stored in the cookie as:

```javascript
{
    "custom_bnt": {
        "自定义按钮1": {
            "Title": "Button Label",
            "Prefix": "Text before user input",
            "Suffix": "Text after user input"
        }
    }
}
```

When a custom button is clicked, the system constructs the prompt as:
```
{Prefix} + {User Input} + {Suffix}
```

**Sources:** [shared_utils/cookie_manager.py:36-44]()

---

## Toolbar Configuration

### Toolbar Structure

The toolbar is defined in `gui_toolbar.py` and provides access to all customization options:

**Toolbar Component Hierarchy:**

```mermaid
graph TB
    FloatingPanel["gr.Floating<br/>elem_id='tooltip'"]
    
    FloatingPanel --> Tab1["Tab: 上传文件"]
    FloatingPanel --> Tab2["Tab: 更换模型"]
    FloatingPanel --> Tab3["Tab: 界面外观"]
    FloatingPanel --> Tab4["Tab: 帮助"]
    
    Tab1 --> FileUpload["file_upload_2<br/>gr.Files"]
    
    Tab2 --> ModelDropdown["md_dropdown<br/>elem_id='elem_model_sel'"]
    Tab2 --> TopP["top_p slider"]
    Tab2 --> Temperature["temperature slider"]
    Tab2 --> MaxLength["max_length_sl slider"]
    Tab2 --> SysPrompt["system_prompt textbox"]
    
    Tab3 --> ThemeDropdown["theme_dropdown"]
    Tab3 --> FontDropdown["fontfamily_dropdown<br/>elem_id='elem_fontfamily'"]
    Tab3 --> FontSize["fontsize_slider<br/>elem_id='elem_fontsize'"]
    Tab3 --> Checkboxes["checkboxes<br/>elem_id='cbs'"]
    Tab3 --> Checkboxes2["checkboxes_2<br/>elem_id='cbsc'"]
    Tab3 --> DarkModeBtn["dark_mode_btn"]
    
    Tab4 --> HelpText["gr.Markdown"]
```

**Sources:** [themes/gui_toolbar.py:4-44]()

### Appearance Tab Components

The **界面外观** (Appearance) tab contains:

| Component | Element ID | Purpose |
|-----------|-----------|---------|
| Theme Dropdown | N/A | Select UI theme |
| Font Family Dropdown | `elem_fontfamily` | Select font |
| Font Size Slider | `elem_fontsize` | Adjust font size (5-25px) |
| Panel Checkboxes | `cbs` | Toggle panel visibility |
| Display Checkboxes | `cbsc` | Toggle title/logo/Live2D |
| Dark Mode Button | N/A | Toggle dark/light mode |
| Open New Tab Button | N/A | Duplicate interface in new window |

**Sources:** [themes/gui_toolbar.py:24-36]()

### JavaScript Event Binding

Toolbar components are bound to JavaScript callbacks that save settings to cookies:

```javascript
// Font family change
fontfamily_dropdown.select(None, inputs=[fontfamily_dropdown], outputs=None,
    _js="""(fontfamily)=>{
        gpt_academic_gradio_saveload("save", "elem_fontfamily", "js_fontfamily", fontfamily); 
        gpt_academic_change_chatbot_font(fontfamily, null, null);
    }""")

// Font size change
fontsize_slider.change(None, inputs=[fontsize_slider], outputs=None,
    _js="""(fontsize)=>{
        gpt_academic_gradio_saveload("save", "elem_fontsize", "js_fontsize", fontsize); 
        gpt_academic_change_chatbot_font(null, fontsize, null);
    }""")
```

**Sources:** [themes/gui_toolbar.py:37-40]()

---

## Advanced Customization

### Dynamic CSS Injection

Themes can inject custom CSS through the `advanced_css` string:

```python
# In theme module (e.g., themes/green.py)
advanced_css = """
    .custom-class {
        background-color: #f0f0f0;
    }
    #specific-element {
        border-radius: 8px;
    }
"""
```

This CSS is injected into the Gradio interface during initialization.

**Sources:** [themes/theme.py:22-23](), [themes/theme.py:26-27]()

### CSS Variable Overrides

The system uses CSS custom properties for dynamic theming:

```css
:root {
    --gpt-academic-message-font-size: 15px;
}
```

JavaScript can modify these at runtime:

```javascript
document.documentElement.style.setProperty('--gpt-academic-message-font-size', '18px');
```

**Sources:** [themes/common.css:1-3](), [themes/init.js:117-120]()

### Live2D Integration

Optional Live2D character display can be enabled:

```javascript
if (live2d || getCookie("js_live2d_show_cookie") === "True") {
    loadLive2D();
}
```

The Live2D character is managed by external libraries loaded conditionally.

**Sources:** [themes/init.js:356-360]()

---

## Persistence and State Restoration

### State Restoration on Page Load

When the page loads, `GptAcademicJavaScriptInit()` restores all saved preferences:

**Restoration Priority:**

1. **Read cookie values** using `getCookie()`
2. **Apply to UI** using DOM manipulation
3. **Sync with Gradio components** using `push_data_to_gradio_component()`
4. **Update checkboxes** to reflect saved state

**Example - Dark Mode Restoration:**

```javascript
// Read cookie
if (getCookie("js_darkmode_cookie")) {
    dark = getCookie("js_darkmode_cookie")
}
dark = dark == "True";

// Apply to DOM
if (dark) {
    document.querySelector('body').classList.add('dark');
}
```

**Sources:** [themes/init.js:165-177]()

### Cross-Tab Synchronization

Changes to appearance settings trigger:

1. **Cookie update** via `setCookie()`
2. **LocalStorage update** via `localStorage.setItem("web_cookie_cache", ...)`
3. **Gradio state update** via hidden textbox synchronization

This ensures settings persist across browser tabs and page reloads.

**Sources:** [themes/gui_floating_menu.py:38-42](), [shared_utils/cookie_manager.py:64-73]()

---

## Summary

The UI customization and theming system provides comprehensive personalization through:

1. **Theme Selection** - Multiple built-in themes and support for Gradio community themes
2. **Font Customization** - Dynamic font loading with URL support and size adjustment
3. **Dark Mode** - Cookie-persisted dark/light mode toggle
4. **Layout Configuration** - Show/hide panels and adjust layout modes
5. **Custom Buttons** - User-defined function buttons with custom prompts
6. **State Persistence** - Cookie-based preference storage with localStorage backup
7. **Welcome Screen** - Animated, auto-refreshing welcome cards
8. **CSS Customization** - Theme-specific advanced CSS and CSS variable overrides

All customization options are accessible through the floating toolbar (`elem_id="tooltip"`) and persist across sessions via cookies.

**Sources:** [themes/theme.py:1-144](), [themes/init.js:1-409](), [themes/common.js:1-797](), [themes/gui_toolbar.py:1-44](), [shared_utils/cookie_manager.py:1-139]()

---

