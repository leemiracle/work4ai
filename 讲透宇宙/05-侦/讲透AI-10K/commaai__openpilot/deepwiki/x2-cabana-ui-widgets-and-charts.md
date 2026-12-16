<!-- source: DeepWiki mcp.deepwiki.com · repo commaai/openpilot · extra page Cabana UI Widgets and Charts · fetched 2026-11-19 -->

# Cabana UI Widgets and Charts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openpilot/tools/cabana/core/color.h](openpilot/tools/cabana/core/color.h)
- [openpilot/tools/cabana/core/settings.h](openpilot/tools/cabana/core/settings.h)
- [openpilot/tools/cabana/ui/app.cc](openpilot/tools/cabana/ui/app.cc)
- [openpilot/tools/cabana/ui/chart/chart.h](openpilot/tools/cabana/ui/chart/chart.h)
- [openpilot/tools/cabana/ui/chart/signalselector.cc](openpilot/tools/cabana/ui/chart/signalselector.cc)
- [openpilot/tools/cabana/ui/chart/sparkline.cc](openpilot/tools/cabana/ui/chart/sparkline.cc)
- [openpilot/tools/cabana/ui/chart/sparkline.h](openpilot/tools/cabana/ui/chart/sparkline.h)
- [openpilot/tools/cabana/ui/dialogs/filedialog.cc](openpilot/tools/cabana/ui/dialogs/filedialog.cc)
- [openpilot/tools/cabana/ui/dialogs/routesdialog.cc](openpilot/tools/cabana/ui/dialogs/routesdialog.cc)
- [openpilot/tools/cabana/ui/dialogs/streamselector.cc](openpilot/tools/cabana/ui/dialogs/streamselector.cc)
- [openpilot/tools/cabana/ui/dropdown.h](openpilot/tools/cabana/ui/dropdown.h)
- [openpilot/tools/cabana/ui/helpoverlay.cc](openpilot/tools/cabana/ui/helpoverlay.cc)
- [openpilot/tools/cabana/ui/helpoverlay.h](openpilot/tools/cabana/ui/helpoverlay.h)
- [openpilot/tools/cabana/ui/icons.h](openpilot/tools/cabana/ui/icons.h)
- [openpilot/tools/cabana/ui/theme.cc](openpilot/tools/cabana/ui/theme.cc)
- [openpilot/tools/cabana/ui/theme.h](openpilot/tools/cabana/ui/theme.h)
- [openpilot/tools/cabana/ui/tools/tooldialog.h](openpilot/tools/cabana/ui/tools/tooldialog.h)
- [openpilot/tools/cabana/ui/util.cc](openpilot/tools/cabana/ui/util.cc)
- [openpilot/tools/cabana/ui/util.h](openpilot/tools/cabana/ui/util.h)
- [openpilot/tools/cabana/ui/widgets/binaryview.cc](openpilot/tools/cabana/ui/widgets/binaryview.cc)
- [openpilot/tools/cabana/ui/widgets/cameraview.cc](openpilot/tools/cabana/ui/widgets/cameraview.cc)
- [openpilot/tools/cabana/ui/widgets/cameraview.h](openpilot/tools/cabana/ui/widgets/cameraview.h)
- [openpilot/tools/cabana/ui/widgets/detailwidget.cc](openpilot/tools/cabana/ui/widgets/detailwidget.cc)
- [openpilot/tools/cabana/ui/widgets/detailwidget.h](openpilot/tools/cabana/ui/widgets/detailwidget.h)
- [openpilot/tools/cabana/ui/widgets/messagebytes.cc](openpilot/tools/cabana/ui/widgets/messagebytes.cc)
- [openpilot/tools/cabana/ui/widgets/messagebytes.h](openpilot/tools/cabana/ui/widgets/messagebytes.h)
- [openpilot/tools/cabana/ui/widgets/scrollabletabbar.cc](openpilot/tools/cabana/ui/widgets/scrollabletabbar.cc)
- [openpilot/tools/cabana/ui/widgets/signalview.cc](openpilot/tools/cabana/ui/widgets/signalview.cc)
- [openpilot/tools/cabana/ui/widgets/signalview.h](openpilot/tools/cabana/ui/widgets/signalview.h)
- [openpilot/tools/cabana/ui/widgets/videowidget.h](openpilot/tools/cabana/ui/widgets/videowidget.h)

</details>



This page details the implementation, architecture, and data flow of Cabana's user interface layer, built using Dear ImGui and ImPlot. Cabana provides an interactive CAN analysis and DBC editing environment, featuring real-time signal inspection, bit-level binary views, sparklines, full charts, video playback synchronized with route segments, and custom styling systems.

---

## 1. Theming and Styling Engine

Cabana implements a dynamic theming engine capable of switching between dark and light palettes (`DARK_PALETTE` and `LIGHT_PALETTE`) at runtime [openpilot/tools/cabana/ui/theme.cc:14-40](). The color system manages UI hierarchy using semantic roles defined in the `Palette` structure [openpilot/tools/cabana/ui/theme.h:8-22]().

Fonts are loaded dynamically via FreeType through `loadFonts()`, combining proportional UI fonts (`Inter-Regular.ttf`, `Inter-SemiBold.ttf`), monospace fonts (`JetBrainsMono-Medium.ttf`), and embedded Bootstrap Icon glyph ranges [openpilot/tools/cabana/ui/theme.cc:48-68,104-115]().

```mermaid
graph TD
    A[loadFonts] --> B[Inter-Regular.ttf]
    A --> C[Inter-SemiBold.ttf]
    A --> D[JetBrainsMono-Medium.ttf]
    A --> E[Bootstrap Icons TTF]
    F[applyTheme] --> G[Palette Selection]
    G --> H[DARK_PALETTE]
    G --> I[LIGHT_PALETTE]
    H --> J[ImGuiStyle Configuration]
    I --> J
```
**Sources**: `openpilot/tools/cabana/ui/theme.cc:14-115` [openpilot/tools/cabana/ui/theme.cc:14-115](), `openpilot/tools/cabana/ui/theme.h:8-22` [openpilot/tools/cabana/ui/theme.h:8-22]()

---

## 2. Core UI Widgets

### DetailWidget
`DetailWidget` serves as the primary message inspection container [openpilot/tools/cabana/ui/widgets/detailwidget.cc:42-82](). It manages tab navigation for messages, integrates heatmaps for message activity across time ranges or live streams, and hosts both `BinaryView` and `SignalView`.

### SignalView and SignalModel
`SignalView` provides a hierarchical tree view representing individual CAN signals parsed via a DBC file. Backed by `SignalModel`, it handles signal addition, modification, removal, and properties such as endianness, signedness, scaling factors, offsets, and value descriptions [openpilot/tools/cabana/ui/widgets/signalview.cc:71-170]().

### BinaryView
`BinaryView` renders a byte-and-bit grid visualization for a selected CAN message [openpilot/tools/cabana/ui/widgets/binaryview.cc:58-87](). It tracks bit flips (`bit_flip_tracker_`) and displays heatmaps indicating frequency of change over the selected time range or in live streaming mode [openpilot/tools/cabana/ui/widgets/binaryview.cc:58-68](). It also binds keyboard shortcuts (`X`, `Backspace`, `Delete`, `E`, `S`, `C`, `P`, `G`) for quick signal manipulation [openpilot/tools/cabana/ui/widgets/binaryview.cc:89-122]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    DetailWidget["DetailWidget (detailwidget.cc)"] --> BinaryView["BinaryView (binaryview.cc)"]
    DetailWidget --> SignalView["SignalView (signalview.cc)"]
    SignalView --> SignalModel["SignalModel (signalview.cc)"]
    BinaryView --> UndoStack["UndoStack (commands.h)"]
    SignalModel --> DBC["DBC Manager (dbc.h)"]
```
**Sources**: `openpilot/tools/cabana/ui/widgets/detailwidget.cc:42-82` [openpilot/tools/cabana/ui/widgets/detailwidget.cc:42-82](), `openpilot/tools/cabana/ui/widgets/signalview.cc:71-170` [openpilot/tools/cabana/ui/widgets/signalview.cc:71-170](), `openpilot/tools/cabana/ui/widgets/binaryview.cc:58-122` [openpilot/tools/cabana/ui/widgets/binaryview.cc:58-122]()

---

## 3. Sparklines and Charts

### Sparkline Implementation
`Sparkline` renders lightweight time-series curves directly inside signal lists without incurring the performance overhead of full ImPlot chart instances [openpilot/tools/cabana/ui/chart/sparkline.cc:9-54](). 

Data points are filtered and scaled based on a rolling time window (`window_end - range`) [openpilot/tools/cabana/ui/chart/sparkline.cc:25-38]() and snapped to framebuffer pixel boundaries to prevent shimmering artifacts during smooth scrolling [openpilot/tools/cabana/ui/chart/sparkline.cc:119-130](). Sharp inflection points are automatically segmented to preserve peak fidelity [openpilot/tools/cabana/ui/chart/sparkline.cc:137-156]().

### SignalSelector and Charts
`SignalSelector` provides a modal dialog interface allowing engineers to query available signals across all received CAN messages and assign them to multi-signal chart views [openpilot/tools/cabana/ui/chart/signalselector.cc:13-104]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    Sparkline["Sparkline::update (sparkline.cc)"] --> PointExtraction["Filter & Scale Points"]
    PointExtraction --> RenderPath["Sparkline::render (sparkline.cc)"]
    RenderPath --> DrawPath["Sparkline::draw (sparkline.cc)"]
    SignalSelector["SignalSelector::draw (signalselector.cc)"] --> MsgCombo["Message ComboBox Filter"]
    MsgCombo --> AvailableList["Available Signals List"]
    AvailableList --> SelectedList["Selected Signals List"]
```
**Sources**: `openpilot/tools/cabana/ui/chart/sparkline.cc:9-164` [openpilot/tools/cabana/ui/chart/sparkline.cc:9-163](), `openpilot/tools/cabana/ui/chart/signalselector.cc:13-161` [openpilot/tools/cabana/ui/chart/signalselector.cc:13-160]()

---

## 4. Video Widget and Camera View

`VideoWidget`, `StreamCameraView`, and `Slider` coordinate route video playback with CAN telemetry data [openpilot/tools/cabana/ui/widgets/videowidget.h:22-121]().

- **`Slider`**: Manages timeline scrubbing, scaling timestamps into integer ranges, and reporting drag states and hover intervals [openpilot/tools/cabana/ui/widgets/videowidget.h:22-56]().
- **`StreamCameraView`**: Extends `CameraWidget` to render road or wide-angle camera streams alongside asynchronous qlog thumbnail decoding handled via background worker pools (`parseQLog`) [openpilot/tools/cabana/ui/widgets/videowidget.h:58-81]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    VideoWidget["VideoWidget (videowidget.h)"] --> Slider["Slider (videowidget.h)"]
    VideoWidget --> StreamCameraView["StreamCameraView (videowidget.h)"]
    StreamCameraView --> LogReader["LogReader (logreader.h)"]
    StreamCameraView --> ThreadPool["ThreadPool (threadpool.cc)"]
```
**Sources**: `openpilot/tools/cabana/ui/widgets/videowidget.h:22-121` [openpilot/tools/cabana/ui/widgets/videowidget.h:22-121]()

---

## 5. Dialogs and UI Utility Helpers

Cabana's utility layer (`util.cc` / `util.h`) provides common UI components tailored for Dear ImGui workflows:
- **Validated Inputs**: `validatedInput()` and `validatedText()` integrate real-time filter callbacks (`nameValidator`, `doubleValidator`, `ipValidator`) to restrict malformed input before committing changes to memory [openpilot/tools/cabana/ui/util.cc:33-161]().
- **Dialogs**: `dialogButtons()` standardizes cancel/accept layouts with built-in escape handling [openpilot/tools/cabana/ui/util.h:114-121]().
- **`RoutesDialog`**: Manages remote route fetching, cloud authentication (Google, Apple, GitHub via `PyDownloader`), and device dongle selection [openpilot/tools/cabana/ui/dialogs/routesdialog.cc:23-175]().

```mermaid
graph TD
    subCodeSpace["Code Entity Space"]
    RoutesDialog["RoutesDialog::open (routesdialog.cc)"] --> FetchDev["fetchDevices()"]
    FetchDev --> DeviceList["setDeviceList()"]
    DeviceList --> FetchRoutes["fetchRoutes()"]
    FetchRoutes --> RouteList["setRouteList()"]
    RouteList --> Auth["PyDownloader::authenticate (py_downloader.h)"]
```
**Sources**: `openpilot/tools/cabana/ui/util.cc:33-161` [openpilot/tools/cabana/ui/util.cc:33-161](), `openpilot/tools/cabana/ui/util.h:114-121` [openpilot/tools/cabana/ui/util.h:114-121](), `openpilot/tools/cabana/ui/dialogs/routesdialog.cc:23-175` [openpilot/tools/cabana/ui/dialogs/routesdialog.cc:23-175]()

---

