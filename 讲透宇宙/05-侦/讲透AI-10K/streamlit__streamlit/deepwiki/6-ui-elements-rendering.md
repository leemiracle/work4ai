<!-- source: DeepWiki mcp.deepwiki.com · repo streamlit/streamlit · page 6 UI Elements & Rendering · fetched 2026-11-19 -->

# UI Elements & Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png](e2e_playwright/__snapshots__/linux/st_markdown_test/st_markdown-unsafe_allow_html_with_help[webkit].png)
- [frontend/lib/src/components/core/Block/ElementContainer.test.tsx](frontend/lib/src/components/core/Block/ElementContainer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementContainer.tsx](frontend/lib/src/components/core/Block/ElementContainer.tsx)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.test.ts)
- [frontend/lib/src/components/core/Block/ElementContainerConfig.ts](frontend/lib/src/components/core/Block/ElementContainerConfig.ts)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.test.tsx)
- [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx](frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx)
- [frontend/lib/src/components/elements/Help/Help.test.tsx](frontend/lib/src/components/elements/Help/Help.test.tsx)
- [frontend/lib/src/components/elements/Help/Help.tsx](frontend/lib/src/components/elements/Help/Help.tsx)
- [frontend/lib/src/components/elements/Help/styled-components.ts](frontend/lib/src/components/elements/Help/styled-components.ts)
- [frontend/lib/src/components/elements/Markdown/Markdown.test.tsx](frontend/lib/src/components/elements/Markdown/Markdown.test.tsx)
- [frontend/lib/src/components/elements/Markdown/Markdown.tsx](frontend/lib/src/components/elements/Markdown/Markdown.tsx)
- [frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx](frontend/lib/src/components/shared/TooltipIcon/TooltipIcon.tsx)
- [frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx](frontend/lib/src/components/widgets/BaseWidget/WidgetLabelHelpIcon.tsx)
- [lib/streamlit/__init__.py](lib/streamlit/__init__.py)
- [lib/streamlit/cursor.py](lib/streamlit/cursor.py)
- [lib/streamlit/delta_generator.py](lib/streamlit/delta_generator.py)
- [lib/streamlit/elements/alert.py](lib/streamlit/elements/alert.py)
- [lib/streamlit/elements/heading.py](lib/streamlit/elements/heading.py)
- [lib/streamlit/elements/json.py](lib/streamlit/elements/json.py)
- [lib/streamlit/elements/markdown.py](lib/streamlit/elements/markdown.py)
- [lib/streamlit/elements/progress.py](lib/streamlit/elements/progress.py)
- [lib/streamlit/elements/spinner.py](lib/streamlit/elements/spinner.py)
- [lib/streamlit/elements/text.py](lib/streamlit/elements/text.py)
- [lib/streamlit/elements/write.py](lib/streamlit/elements/write.py)
- [lib/streamlit/logger.py](lib/streamlit/logger.py)
- [lib/streamlit/string_util.py](lib/streamlit/string_util.py)
- [lib/streamlit/type_util.py](lib/streamlit/type_util.py)
- [lib/tests/streamlit/cursor_test.py](lib/tests/streamlit/cursor_test.py)
- [lib/tests/streamlit/delta_generator_test.py](lib/tests/streamlit/delta_generator_test.py)
- [lib/tests/streamlit/elements/alert_test.py](lib/tests/streamlit/elements/alert_test.py)
- [lib/tests/streamlit/elements/heading_test.py](lib/tests/streamlit/elements/heading_test.py)
- [lib/tests/streamlit/elements/markdown_test.py](lib/tests/streamlit/elements/markdown_test.py)
- [lib/tests/streamlit/elements/progress_test.py](lib/tests/streamlit/elements/progress_test.py)
- [lib/tests/streamlit/logger_test.py](lib/tests/streamlit/logger_test.py)
- [lib/tests/streamlit/spinner_test.py](lib/tests/streamlit/spinner_test.py)
- [lib/tests/streamlit/streamlit_test.py](lib/tests/streamlit/streamlit_test.py)
- [lib/tests/streamlit/string_util_test.py](lib/tests/streamlit/string_util_test.py)
- [lib/tests/streamlit/type_util_test.py](lib/tests/streamlit/type_util_test.py)
- [lib/tests/streamlit/write_test.py](lib/tests/streamlit/write_test.py)
- [proto/streamlit/proto/ArrowData.proto](proto/streamlit/proto/ArrowData.proto)
- [proto/streamlit/proto/AuthRedirect.proto](proto/streamlit/proto/AuthRedirect.proto)
- [proto/streamlit/proto/BidiComponent.proto](proto/streamlit/proto/BidiComponent.proto)
- [proto/streamlit/proto/Common.proto](proto/streamlit/proto/Common.proto)
- [proto/streamlit/proto/Element.proto](proto/streamlit/proto/Element.proto)
- [proto/streamlit/proto/Progress.proto](proto/streamlit/proto/Progress.proto)
- [proto/streamlit/proto/WidgetStates.proto](proto/streamlit/proto/WidgetStates.proto)

</details>



This page documents the complete high-level pipeline for creating, transmitting, and rendering UI elements in Streamlit. Elements flow from Python API calls through type detection, protobuf marshalling, WebSocket transmission, and frontend rendering via `ElementNodeRenderer.tsx` [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:17-73]().

As a PARENT page, this section provides an architectural overview of Streamlit's UI element subsystems. For deep technical details, refer to the child pages linked below.

**Child Pages:**
- [Element System & st.write](#6.1) — `st.write` type dispatch, type utility modules, text/markdown/alert/code/json/html elements, and the element creation pipeline.
- [Chart Components](#6.2) — Vega-Lite/Altair, Plotly, PyDeck, GraphViz, Matplotlib charts, metrics, and chart interactivity.
- [Layout System](#6.3) — Columns, containers, tabs, expanders, popovers, block rendering, layout styles, and status containers.
- [Media, Images & Tables](#6.4) — `st.image`, `st.pyplot`, audio/video handling, `st.table`, and iframe/HTML embedding.

---

## Element Creation and Transmission Pipeline

UI elements originate from calls to `DeltaGenerator` methods or top-level `st.*` functions [lib/streamlit/__init__.py:75-116](). These methods compose protobuf messages and enqueue them onto the backend's message queue for transmission to the frontend WebSocket client.

Title: "UI Element Creation and Transmission Pipeline"
```mermaid
graph TD
    "UserScript" ["User Script: st.write(data)"] --> "DGMethod" ["DeltaGenerator Method: self.dg.write()"]
    "DGMethod" --> "TypeDispatch" ["Type Detection: type_util.is_type()"]
    "TypeDispatch" --> "MixinMethod" ["Mixin Method: WriteMixin.write()"]
    
    "MixinMethod" --> "Markdown" ["MarkdownMixin.markdown()"]
    "MixinMethod" --> "Dataframe" ["ArrowMixin.dataframe()"]
    "MixinMethod" --> "Chart" ["VegaChartsMixin.altair_chart()"]
    
    "Markdown" --> "MarshallMD" ["marshall_markdown()"]
    "Dataframe" --> "MarshallArrow" ["marshall_arrow()"]
    "Chart" --> "MarshallVega" ["_marshall_chart_data()"]
    
    "MarshallMD" --> "Proto1" ["MarkdownProto"]
    "MarshallArrow" --> "Proto2" ["ArrowProto"]
    "MarshallVega" --> "Proto3" ["ArrowVegaLiteChartProto"]
    
    "Proto1" --> "Enqueue" ["DeltaGenerator._enqueue()"]
    "Proto2" --> "Enqueue"
    "Proto3" --> "Enqueue"
    
    "Enqueue" --> "ForwardMsg" ["ForwardMsg wrapper"]
    "ForwardMsg" --> "Queue" ["ForwardMsgQueue"]
    "Queue" --> "WebSocket" ["WebSocket send"]
    "WebSocket" --> "Frontend" ["Frontend ElementNodeRenderer.tsx"]
```

Sources: [lib/streamlit/delta_generator.py:48-110](), [lib/streamlit/elements/write.py:69-182](), [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:17-73]()

---

## 6.1 Element System & `st.write`

The core element system relies on `DeltaGenerator` mixin classes defined in `lib/streamlit/delta_generator.py` [lib/streamlit/delta_generator.py:48-110]() and specialized element modules like `write.py`, `markdown.py`, and `json.py`. The `st.write()` function acts as a polymorphic dispatcher, inspecting input types via `type_util` [lib/streamlit/type_util.py:99-122]() and routing objects to the appropriate rendering mixin.

For comprehensive details on type dispatching, string cleaning, text/alert/code/json elements, and the underlying element creation pipeline, see [Element System & st.write](#6.1).

Sources: [lib/streamlit/delta_generator.py:48-110](), [lib/streamlit/elements/write.py:69-182](), [lib/streamlit/type_util.py:99-122]()

---

## 6.2 Chart Components

Streamlit supports a wide array of visualization libraries by converting Python chart objects (such as Altair charts, Plotly figures, PyDeck decks, GraphViz diagrams, and Matplotlib plots) into specialized protobuf messages (`ArrowVegaLiteChart`, `PlotlyChart`, `DeckGlJsonChart`, `GraphVizChart`) [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:35-69](). Data is serialized and transmitted to corresponding React components on the frontend.

For details on data conversion, chart interactivity, and specific chart components, see [Chart Components](#6.2).

Sources: [lib/streamlit/type_util.py:181-200](), [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:35-69]()

---

## 6.3 Layout System

Structural elements allow app authors to organize the visual hierarchy of the page. Containers, columns (`st.columns`), tabs (`st.tabs`), expanders (`st.expander`), popovers (`st.popover`), and status containers (`st.status`) are managed via `DeltaGenerator` block contexts. These structures determine how child elements are nested in the frontend render tree.

For details on block rendering, layout configuration, width/height settings, and status/toast containers, see [Layout System](#6.3).

Sources: [lib/streamlit/__init__.py:79-103](), [lib/streamlit/delta_generator.py:48-110]()

---

## 6.4 Media, Images & Tables

Media handling encompasses static images (`st.image`), matplotlib figure rendering (`st.pyplot`), audio and video streams (`st.audio`, `st.video`), static tabular displays (`st.table`), and raw HTML/iframe embedding (`st.html`, `st.iframe`). These elements marshall binary or markup payloads into transportable protobuf structures for frontend rendering.

For details on media streams, image processing, table serialization, and embedding rules, see [Media, Images & Tables](#6.4).

Sources: [frontend/lib/src/components/core/Block/ElementNodeRenderer.tsx:17-147]()

---

