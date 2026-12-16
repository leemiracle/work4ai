<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 7 Widget System · fetched 2026-11-19 -->

# Widget System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[webkit].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-dynamic_updated[webkit].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[dark_theme-firefox].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-chromium].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-chromium].png)
- [e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-firefox].png](e2e_playwright/__snapshots__/linux/st_select_slider_test/st_select_slider-markdown_in_options[light_theme-firefox].png)
- [e2e_playwright/bidi_components/basics_test.py](e2e_playwright/bidi_components/basics_test.py)
- [e2e_playwright/shared/input_utils.py](e2e_playwright/shared/input_utils.py)
- [e2e_playwright/st_select_slider.py](e2e_playwright/st_select_slider.py)
- [e2e_playwright/st_select_slider_test.py](e2e_playwright/st_select_slider_test.py)
- [e2e_playwright/st_slider.py](e2e_playwright/st_slider.py)
- [e2e_playwright/st_slider_test.py](e2e_playwright/st_slider_test.py)
- [frontend/lib/src/WidgetStateManager.test.ts](frontend/lib/src/WidgetStateManager.test.ts)
- [frontend/lib/src/WidgetStateManager.ts](frontend/lib/src/WidgetStateManager.ts)
- [frontend/lib/src/components/elements/PlotlyChart/utils.test.ts](frontend/lib/src/components/elements/PlotlyChart/utils.test.ts)
- [frontend/lib/src/components/widgets/Slider/Slider.test.tsx](frontend/lib/src/components/widgets/Slider/Slider.test.tsx)
- [frontend/lib/src/components/widgets/Slider/Slider.tsx](frontend/lib/src/components/widgets/Slider/Slider.tsx)
- [frontend/lib/src/hooks/useBasicWidgetState.test.ts](frontend/lib/src/hooks/useBasicWidgetState.test.ts)
- [frontend/lib/src/hooks/useBasicWidgetState.ts](frontend/lib/src/hooks/useBasicWidgetState.ts)
- [frontend/lib/src/hooks/useQueryParamBinding.test.ts](frontend/lib/src/hooks/useQueryParamBinding.test.ts)
- [frontend/lib/src/hooks/useQueryParamBinding.ts](frontend/lib/src/hooks/useQueryParamBinding.ts)
- [lib/streamlit/commands/execution_control.py](lib/streamlit/commands/execution_control.py)
- [lib/streamlit/elements/widgets/button.py](lib/streamlit/elements/widgets/button.py)
- [lib/streamlit/elements/widgets/camera_input.py](lib/streamlit/elements/widgets/camera_input.py)
- [lib/streamlit/elements/widgets/checkbox.py](lib/streamlit/elements/widgets/checkbox.py)
- [lib/streamlit/elements/widgets/color_picker.py](lib/streamlit/elements/widgets/color_picker.py)
- [lib/streamlit/elements/widgets/file_uploader.py](lib/streamlit/elements/widgets/file_uploader.py)
- [lib/streamlit/elements/widgets/multiselect.py](lib/streamlit/elements/widgets/multiselect.py)
- [lib/streamlit/elements/widgets/number_input.py](lib/streamlit/elements/widgets/number_input.py)
- [lib/streamlit/elements/widgets/radio.py](lib/streamlit/elements/widgets/radio.py)
- [lib/streamlit/elements/widgets/select_slider.py](lib/streamlit/elements/widgets/select_slider.py)
- [lib/streamlit/elements/widgets/selectbox.py](lib/streamlit/elements/widgets/selectbox.py)
- [lib/streamlit/elements/widgets/slider.py](lib/streamlit/elements/widgets/slider.py)
- [lib/streamlit/elements/widgets/text_widgets.py](lib/streamlit/elements/widgets/text_widgets.py)
- [lib/streamlit/elements/widgets/time_widgets.py](lib/streamlit/elements/widgets/time_widgets.py)
- [lib/tests/streamlit/commands/execution_control_test.py](lib/tests/streamlit/commands/execution_control_test.py)
- [lib/tests/streamlit/elements/date_input_test.py](lib/tests/streamlit/elements/date_input_test.py)
- [lib/tests/streamlit/elements/radio_test.py](lib/tests/streamlit/elements/radio_test.py)
- [lib/tests/streamlit/elements/select_slider_test.py](lib/tests/streamlit/elements/select_slider_test.py)
- [lib/tests/streamlit/elements/selectbox_test.py](lib/tests/streamlit/elements/selectbox_test.py)
- [lib/tests/streamlit/elements/slider_test.py](lib/tests/streamlit/elements/slider_test.py)
- [lib/tests/streamlit/elements/time_input_test.py](lib/tests/streamlit/elements/time_input_test.py)
- [lib/tests/streamlit/typing/select_slider_types.py](lib/tests/streamlit/typing/select_slider_types.py)
- [lib/tests/streamlit/typing/slider_types.py](lib/tests/streamlit/typing/slider_types.py)
- [proto/streamlit/proto/Slider.proto](proto/streamlit/proto/Slider.proto)

</details>



## Purpose and Scope

The Widget System provides interactive UI components that allow users to input data and trigger actions in Streamlit applications. This document covers widget ID generation, state management, and the complete widget lifecycle from backend Python APIs to frontend React components.

This page provides a high-level overview of the widget system. For detailed implementation and registration policies, see [Widget Architecture & Registration](#7.1). For frontend React component implementations and protobuf definitions, see [Frontend Widget Components](#7.2). For specialized data-editing widgets, see [DataFrames & Data Editor](#7.3).

## Architecture Overview

The widget system uses a client-server architecture where Python backend components communicate with React frontend components via Protocol Buffers. Widget state is synchronized bidirectionally through `WidgetStateManager` on both ends (`[frontend/lib/src/WidgetStateManager.ts:47-69]()`).

Title: High-Level Widget Architecture
```mermaid
graph TB
    subgraph "Python Backend"
        API["st.button()<br/>st.number_input()<br/>st.slider()"]
        MIXINS["ButtonMixin<br/>NumberInputMixin<br/>SliderMixin"]
        SERDE["ButtonSerde<br/>NumberInputSerde<br/>SliderSerde"]
        REG["register_widget()"]
        WSM_BE["WidgetStateManager"]
        PROTO_BE["Button_pb2.py<br/>NumberInput_pb2.py<br/>Slider_pb2.py"]
    end
    
    subgraph "Frontend React"
        COMP["Button.tsx<br/>NumberInput.tsx<br/>Slider.tsx"]
        WSM_FE["WidgetStateManager.ts"]
        PROTO_FE["Protobuf Parsing"]
        RENDER["DOM Rendering"]
    end
    
    subgraph "Communication"
        WS["WebSocket"]
        FM["ForwardMsg"]
        BM["BackMsg"]
    end
    
    API --> MIXINS
    MIXINS --> SERDE
    SERDE --> REG
    REG --> WSM_BE
    WSM_BE --> PROTO_BE
    PROTO_BE --> FM
    FM --> WS
    
    WS --> PROTO_FE
    PROTO_FE --> COMP
    COMP --> WSM_FE
    WSM_FE --> RENDER
    
    RENDER --> BM
    BM --> WS
    WS --> WSM_BE
```
Sources: [lib/streamlit/elements/widgets/button.py:133-151](), [lib/streamlit/elements/widgets/number_input.py:69-101](), [frontend/lib/src/WidgetStateManager.ts:47-69]()

## Widget ID Generation and Deduplication

Widget identity is critical for state management. Each widget receives a unique ID through `compute_and_register_element_id()`, which ensures no duplicate IDs exist in the same script run.

Title: Widget ID Generation Flow
```mermaid
graph TB
    API["st.button(\"Click me\")"]
    COMPUTE["compute_and_register_element_id()"]
    HASH["Hash widget parameters"]
    CHECK["Check for duplicate ID"]
    REGISTER["register_widget()"]
    ERROR["Raise StreamlitDuplicateElementId"]
    SUCCESS["Return widget ID"]
    
    API --> COMPUTE
    COMPUTE --> HASH
    HASH --> CHECK
    CHECK -->|"Duplicate found"| ERROR
    CHECK -->|"Unique ID"| REGISTER
    REGISTER --> SUCCESS
```
Sources: [lib/streamlit/elements/lib/utils.py:40-44](), [lib/streamlit/elements/widgets/button.py:135-182]()

For details on ID collision policies and deduplication registries, see [Widget Architecture & Registration](#7.1).

## Backend Widget Implementation

Backend widgets are implemented as mixin classes extending `DeltaGenerator`. Each widget category defines parameter validators, serialization logic, and state handlers.

Title: DeltaGenerator Widget Mixins
```mermaid
graph TB
    DG["DeltaGenerator"]
    
    subgraph "Input Widgets"
        BUTTON["ButtonMixin"]
        NUMBER["NumberInputMixin"]
        TEXT["TextWidgetsMixin"]
        TIME["TimeWidgetsMixin"]
        CHECKBOX["CheckboxMixin"]
        COLOR["ColorPickerMixin"]
    end
    
    subgraph "Selection Widgets"
        SELECT["SelectboxMixin"]
        MULTI["MultiSelectMixin"]
        RADIO["RadioMixin"]
        SLIDER["SliderMixin"]
    end
    
    DG --> BUTTON
    DG --> NUMBER
    DG --> TEXT
    DG --> TIME
    DG --> CHECKBOX
    DG --> COLOR
    DG --> SELECT
    DG --> MULTI
    DG --> RADIO
    DG --> SLIDER
```
Sources: [lib/streamlit/elements/widgets/button.py:133-152](), [lib/streamlit/elements/widgets/number_input.py:103-133](), [lib/streamlit/elements/widgets/slider.py:96-116]()

Each widget type implements a `Serde` (Serializer/Deserializer) class that handles conversion between Python values and wire format data types.

| Widget Type | Serde Class | File Location | Data Type |
|-------------|-------------|---------------|-----------|
| Button | `ButtonSerde` | `lib/streamlit/elements/widgets/button.py` | `bool` |
| NumberInput | `NumberInputSerde` | `lib/streamlit/elements/widgets/number_input.py` | `int` / `float` |
| Slider | `SliderSerde` | `lib/streamlit/elements/widgets/slider.py` | scalar / sequence |
| MultiSelect | `MultiSelectSerde` | `lib/streamlit/elements/widgets/multiselect.py` | `list[str]` |
| Selectbox | `SelectboxSerde` | `lib/streamlit/elements/widgets/selectbox.py` | `str` |
| Radio | `RadioSerde` | `lib/streamlit/elements/widgets/radio.py` | `str` |
| FileUploader | `FileUploaderSerde` | `lib/streamlit/elements/widgets/file_uploader.py` | `FileUploaderState` |

Sources: [lib/streamlit/elements/widgets/button.py:124-131](), [lib/streamlit/elements/widgets/number_input.py:72-101](), [lib/streamlit/elements/widgets/multiselect.py:92-171](), [lib/streamlit/elements/widgets/file_uploader.py:107-152]()

## Widget Lifecycle and State Management

A widget's lifecycle spans script execution, client-side interaction, message transmission via WebSockets, and state updates through `WidgetStateManager`.

Title: Widget Creation Sequence
```mermaid
sequenceDiagram
    participant USER as "st.button('Click')"
    participant MIXIN as "ButtonMixin.button()"
    participant POLICY as "check_widget_policies()"
    participant ID_GEN as "compute_and_register_element_id()"
    participant REG as "register_widget()"
    participant SERDE as "ButtonSerde"
    participant WSM as "WidgetStateManager"
    
    USER->>MIXIN: button(label, key, on_click)
    MIXIN->>POLICY: check_widget_policies()
    POLICY-->>MIXIN: Validation passed
    MIXIN->>ID_GEN: compute_and_register_element_id()
    ID_GEN-->>MIXIN: widget_id
    MIXIN->>REG: register_widget(widget_id, ...)
    REG->>SERDE: Create/Use serde
    REG->>WSM: Register widget state
    WSM-->>REG: Current value
    REG-->>MIXIN: widget_value
```
Sources: [lib/streamlit/elements/widgets/button.py:133-152](), [lib/streamlit/runtime/state/__init__.py:53]()

For complete details on state synchronization, see [Widget Architecture & Registration](#7.1). For frontend event handling hooks, see [Frontend Widget Components](#7.2).

## Child Pages

- [Widget Architecture & Registration](#7.1) — Widget ID generation, deduplication, registry, policies, and integration with forms and fragments.
- [Frontend Widget Components](#7.2) — React implementations of widgets and their protobuf definitions.
- [DataFrames & Data Editor](#7.3) — `st.dataframe` and `st.data_editor`, Arrow serialization, configuration, and editing systems.

---

