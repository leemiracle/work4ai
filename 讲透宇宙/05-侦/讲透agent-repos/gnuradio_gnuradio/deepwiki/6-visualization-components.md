<!-- source: DeepWiki mcp.deepwiki.com · repo gnuradio/gnuradio · page 6 Visualization Components · fetched 2026-11-19 -->

# Visualization Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/FrequencyDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h](gr-qtgui/include/gnuradio/qtgui/SpectrumGUIClass.h)
- [gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h](gr-qtgui/include/gnuradio/qtgui/TimeDomainDisplayPlot.h)
- [gr-qtgui/include/gnuradio/qtgui/form_menus.h](gr-qtgui/include/gnuradio/qtgui/form_menus.h)
- [gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h](gr-qtgui/include/gnuradio/qtgui/freq_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h](gr-qtgui/include/gnuradio/qtgui/freqdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_c.h](gr-qtgui/include/gnuradio/qtgui/sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/sink_f.h](gr-qtgui/include/gnuradio/qtgui/sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h](gr-qtgui/include/gnuradio/qtgui/spectrumdisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_c.h](gr-qtgui/include/gnuradio/qtgui/time_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/time_sink_f.h](gr-qtgui/include/gnuradio/qtgui/time_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/timedisplayform.h](gr-qtgui/include/gnuradio/qtgui/timedisplayform.h)
- [gr-qtgui/include/gnuradio/qtgui/utils.h](gr-qtgui/include/gnuradio/qtgui/utils.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_c.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h](gr-qtgui/include/gnuradio/qtgui/waterfall_sink_f.h)
- [gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h](gr-qtgui/include/gnuradio/qtgui/waterfalldisplayform.h)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc](gr-qtgui/lib/ConstellationDisplayPlot.cc)
- [gr-qtgui/lib/FrequencyDisplayPlot.cc](gr-qtgui/lib/FrequencyDisplayPlot.cc)
- [gr-qtgui/lib/SpectrumGUIClass.cc](gr-qtgui/lib/SpectrumGUIClass.cc)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc](gr-qtgui/lib/TimeDomainDisplayPlot.cc)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc](gr-qtgui/lib/WaterfallDisplayPlot.cc)
- [gr-qtgui/lib/const_sink_c_impl.cc](gr-qtgui/lib/const_sink_c_impl.cc)
- [gr-qtgui/lib/constellationdisplayform.cc](gr-qtgui/lib/constellationdisplayform.cc)
- [gr-qtgui/lib/freq_sink_c_impl.cc](gr-qtgui/lib/freq_sink_c_impl.cc)
- [gr-qtgui/lib/freq_sink_c_impl.h](gr-qtgui/lib/freq_sink_c_impl.h)
- [gr-qtgui/lib/freq_sink_f_impl.cc](gr-qtgui/lib/freq_sink_f_impl.cc)
- [gr-qtgui/lib/freq_sink_f_impl.h](gr-qtgui/lib/freq_sink_f_impl.h)
- [gr-qtgui/lib/freqdisplayform.cc](gr-qtgui/lib/freqdisplayform.cc)
- [gr-qtgui/lib/histogram_sink_f_impl.cc](gr-qtgui/lib/histogram_sink_f_impl.cc)
- [gr-qtgui/lib/qtgui_util.cc](gr-qtgui/lib/qtgui_util.cc)
- [gr-qtgui/lib/sink_c_impl.cc](gr-qtgui/lib/sink_c_impl.cc)
- [gr-qtgui/lib/sink_c_impl.h](gr-qtgui/lib/sink_c_impl.h)
- [gr-qtgui/lib/sink_f_impl.cc](gr-qtgui/lib/sink_f_impl.cc)
- [gr-qtgui/lib/sink_f_impl.h](gr-qtgui/lib/sink_f_impl.h)
- [gr-qtgui/lib/spectrumUpdateEvents.cc](gr-qtgui/lib/spectrumUpdateEvents.cc)
- [gr-qtgui/lib/spectrumdisplayform.cc](gr-qtgui/lib/spectrumdisplayform.cc)
- [gr-qtgui/lib/time_raster_sink_b_impl.cc](gr-qtgui/lib/time_raster_sink_b_impl.cc)
- [gr-qtgui/lib/time_raster_sink_f_impl.cc](gr-qtgui/lib/time_raster_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.cc](gr-qtgui/lib/time_sink_c_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.h](gr-qtgui/lib/time_sink_c_impl.h)
- [gr-qtgui/lib/time_sink_f_impl.cc](gr-qtgui/lib/time_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_f_impl.h](gr-qtgui/lib/time_sink_f_impl.h)
- [gr-qtgui/lib/timedisplayform.cc](gr-qtgui/lib/timedisplayform.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc](gr-qtgui/lib/waterfall_sink_c_impl.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.h](gr-qtgui/lib/waterfall_sink_c_impl.h)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc](gr-qtgui/lib/waterfall_sink_f_impl.cc)
- [gr-qtgui/lib/waterfall_sink_f_impl.h](gr-qtgui/lib/waterfall_sink_f_impl.h)
- [gr-qtgui/lib/waterfalldisplayform.cc](gr-qtgui/lib/waterfalldisplayform.cc)
- [gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h](gr-qtgui/python/qtgui/bindings/docstrings/sink_c_pydoc_template.h)
- [gr-qtgui/python/qtgui/bindings/sink_c_python.cc](gr-qtgui/python/qtgui/bindings/sink_c_python.cc)

</details>



GNU Radio provides a suite of visualization components that allow real-time monitoring and analysis of signals. These components are built using the Qt GUI framework and provide interactive displays for different signal representations. This page documents the architecture, features, and implementation details of the visualization components available in GNU Radio.

## Overview

The GNU Radio visualization components consist of several types of displays that can be used to visualize signals in different domains:

1. **Frequency Domain** - Display spectral content of signals (FFT plots)
2. **Time Domain** - Display signal amplitude over time
3. **Waterfall** - Display spectral content over time using a color-mapped 2D plot
4. **Constellation** - Display complex signals as points in the complex plane

Each visualization type is implemented as a GNU Radio block (sink) that can be connected to a flowgraph. The visualization blocks are designed to be high-performance, with optimized FFT calculations and efficient display updates.

## Architecture

The visualization components follow a layered architecture to separate signal processing, data preparation, and display rendering.

```mermaid
graph TD
    subgraph "GNU Radio Blocks (Top Level)"
        FreqSinkC["freq_sink_c"]
        FreqSinkF["freq_sink_f"]
        TimeSinkC["time_sink_c"]
        TimeSinkF["time_sink_f"]
        WaterSinkC["waterfall_sink_c"]
        WaterSinkF["waterfall_sink_f"]
        ConstSinkC["const_sink_c"]
    end
    
    subgraph "Display Forms (Middle Layer)"
        FreqForm["FreqDisplayForm"]
        TimeForm["TimeDisplayForm"]
        WaterForm["WaterfallDisplayForm"]
        ConstForm["ConstellationDisplayForm"]
    end
    
    subgraph "Display Plots (Rendering Layer)"
        FreqPlot["FrequencyDisplayPlot"]
        TimePlot["TimeDomainDisplayPlot"]
        WaterPlot["WaterfallDisplayPlot"]
        ConstPlot["ConstellationDisplayPlot"]
    end
    
    FreqSinkC --> FreqForm
    FreqSinkF --> FreqForm
    TimeSinkC --> TimeForm
    TimeSinkF --> TimeForm
    WaterSinkC --> WaterForm
    WaterSinkF --> WaterForm
    ConstSinkC --> ConstForm
    
    FreqForm --> FreqPlot
    TimeForm --> TimePlot
    WaterForm --> WaterPlot
    ConstForm --> ConstPlot
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc)
- [gr-qtgui/lib/freq_sink_f_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_f_impl.cc)
- [gr-qtgui/lib/time_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc)
- [gr-qtgui/lib/time_sink_f_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_f_impl.cc)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_f_impl.cc)
- [gr-qtgui/lib/const_sink_c_impl.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc)

### Common Design Pattern

Each visualization component follows a common pattern:

1. **Sink Block**: A GNU Radio block that takes input samples, processes them, and sends them to the display. These are implemented as classes that inherit from `gr::sync_block`.

2. **Display Form**: A Qt widget that provides the UI frame, menus, and control panel for the display. It serves as a container for the display plot.

3. **Display Plot**: A Qt widget based on Qwt that renders the actual data visualization.

```mermaid
graph TD
    subgraph "Component Implementation Pattern"
        SinkBlock["Sink Block<br/>(gr::sync_block)"]
        DisplayForm["Display Form<br/>(QWidget)"]
        DisplayPlot["Display Plot<br/>(QwtPlot)"]
        Data["Input Data"]
        User["User Interaction"]
        
        Data -->|"Processed via FFT,<br/>averaging, etc."| SinkBlock
        SinkBlock -->|"Updates via<br/>Events"| DisplayForm
        DisplayForm -->|"Contains and<br/>configures"| DisplayPlot
        User -->|"Adjusts parameters<br/>via menus/controls"| DisplayForm
        DisplayForm -->|"Updates settings"| SinkBlock
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/FrequencyDisplayPlot.cc:61-191](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/FrequencyDisplayPlot.cc#L61-L191)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc:72-147](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/TimeDomainDisplayPlot.cc#L72-L147)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc:98-180](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/WaterfallDisplayPlot.cc#L98-L180)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc:43-96](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/ConstellationDisplayPlot.cc#L43-L96)

## Frequency Domain Display

The frequency domain display shows the power spectrum of a signal, allowing users to visualize the frequency components present in the signal.

### Features
- FFT-based spectrum analysis with configurable FFT size
- Adjustable averaging to smooth the display
- Multiple FFT window types (Hamming, Hann, Blackman, etc.)
- Max-hold and min-hold traces
- Configurable axis scales and units
- Trigger modes (free-running, level-based, tag-based)
- Support for PDU message input

### Implementation

The implementation is split between the sink block (`freq_sink_c`/`freq_sink_f`), the display form (`FreqDisplayForm`), and the display plot (`FrequencyDisplayPlot`).

The sink block performs the following operations:
1. Collect input samples
2. Apply a window function
3. Perform FFT using FFTW library
4. Calculate power spectral density
5. Apply averaging if enabled
6. Send data to the display form for visualization

```mermaid
graph TD
    subgraph "Frequency Display Data Flow"
        Input["Input Samples"]
        Window["Apply Window<br/>(buildwindow())"]
        FFT["Perform FFT<br/>(d_fft->execute())"]
        PSD["Calculate PSD<br/>(volk_32fc_s32f_x2_power_spectral_density_32f)"]
        Shift["FFT Shift<br/>(d_fft_shift.shift())"]
        Average["Apply Averaging<br/>(d_fftavg)"]
        Event["Create Update Event"]
        Display["Update Display Plot"]
        
        Input --> Window
        Window --> FFT
        FFT --> PSD
        PSD --> Shift
        Shift --> Average
        Average --> Event
        Event --> Display
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:335-349](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L335-L349)
- [gr-qtgui/lib/freq_sink_f_impl.cc:336-352](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_f_impl.cc#L336-L352)
- [gr-qtgui/lib/FrequencyDisplayPlot.cc:184-355](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/FrequencyDisplayPlot.cc#L184-L355)

## Time Domain Display

The time domain display shows signal amplitude over time, similar to an oscilloscope display.

### Features
- Configurable time axis span
- Multiple trace support for visualizing multiple signals
- Trigger modes (free-running, level-based, tag-based)
- Support for complex and real-valued signals
- Tag markers to visualize metadata tags
- Stem plot mode for discrete-time signals
- Semi-log plotting options

### Implementation

The time domain display consists of the sink block (`time_sink_c`/`time_sink_f`), the display form (`TimeDisplayForm`), and the display plot (`TimeDomainDisplayPlot`).

For complex signals, the plot shows both real and imaginary components. For real signals, it directly plots the signal amplitude.

```mermaid
graph TD
    subgraph "Time Display Implementation"
        CollectSamples["Collect Input Samples"]
        Trigger["Check Trigger Conditions"]
        PrepareData["Prepare Data for Display"]
        UpdateGUI["Update GUI<br/>(TimeUpdateEvent)"]
        HandleTags["Process & Display Tags"]
        
        CollectSamples --> Trigger
        Trigger -->|"Triggered"| PrepareData
        PrepareData --> UpdateGUI
        PrepareData --> HandleTags
        HandleTags --> UpdateGUI
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/time_sink_c_impl.cc:495-564](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L495-L564)
- [gr-qtgui/lib/time_sink_f_impl.cc:482-550](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_f_impl.cc#L482-L550)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc:158-220](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/TimeDomainDisplayPlot.cc#L158-L220)

## Waterfall Display

The waterfall display shows the frequency spectrum over time using a color-mapped 2D plot. The x-axis represents frequency, the y-axis represents time, and the color represents signal intensity.

### Features
- Adjustable color map types
- Configurable intensity range
- Customizable update rate
- Frequency and time axis scaling
- Multiple input support for comparing different signals
- FFT-based spectral analysis with configurable parameters

### Implementation

The waterfall display consists of the sink block (`waterfall_sink_c`/`waterfall_sink_f`), the display form (`WaterfallDisplayForm`), and the display plot (`WaterfallDisplayPlot`).

The implementation uses QwtPlotSpectrogram for efficient rendering of the waterfall display. New data is added to the top of the display, and older data scrolls down over time.

```mermaid
graph TD
    subgraph "Waterfall Display Implementation"
        FFTProcess["Process FFT<br/>(as in Frequency Display)"]
        AddNewRow["Add New Row to Waterfall Data"]
        ShiftRows["Shift Existing Rows Down"]
        UpdateColorMap["Apply Color Mapping"]
        RenderDisplay["Render Display"]
        
        FFTProcess --> AddNewRow
        AddNewRow --> ShiftRows
        ShiftRows --> UpdateColorMap
        UpdateColorMap --> RenderDisplay
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:248-262](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L248-L262)
- [gr-qtgui/lib/waterfall_sink_f_impl.cc:247-261](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_f_impl.cc#L247-L261)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc:226-312](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/WaterfallDisplayPlot.cc#L226-L312)

## Constellation Display

The constellation display shows complex-valued signals as points in the complex plane, with the real part on the x-axis and the imaginary part on the y-axis. This is particularly useful for visualizing digitally modulated signals.

### Features
- Real-time plotting of complex signal points
- Configurable axis scales
- Customizable markers and colors
- Trigger modes for synchronization
- Zooming and panning capabilities

### Implementation

The constellation display consists of the sink block (`const_sink_c`), the display form (`ConstellationDisplayForm`), and the display plot (`ConstellationDisplayPlot`).

```mermaid
graph TD
    subgraph "Constellation Display Implementation"
        CollectSamples["Collect Complex Samples"]
        SeparateComponents["Separate Real & Imaginary Parts"]
        ApplyTrigger["Apply Trigger (if enabled)"]
        PlotPoints["Plot Points on Complex Plane"]
        
        CollectSamples --> SeparateComponents
        SeparateComponents --> ApplyTrigger
        ApplyTrigger --> PlotPoints
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources:
- [gr-qtgui/lib/const_sink_c_impl.cc:66-91](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc#L66-L91)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc:43-96](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/ConstellationDisplayPlot.cc#L43-L96)

## Common Feature Set

All visualization components share a common set of features and interfaces:

### Common Properties

| Feature | Description | Implemented In |
|---------|-------------|----------------|
| Update Rate | Controls how often the display is updated | All components |
| Title | Custom title for the display | All components |
| Line Colors | Customizable colors for plot lines | All components |
| Line Styles | Customizable styles for plot lines | All components |
| Axis Labels | Customizable axis labels | All components |
| Grid | Toggleable grid display | All components |
| Control Panel | Optional panel for adjusting display parameters | All components |
| Menu System | Context menu for configuration | All components |
| Triggers | Various trigger modes (free, level, tag) | Frequency, Time, Constellation |
| PDU Handling | Support for processing PDU messages | All components |

### Common Methods

These methods are available in all visualization sink blocks:

```
set_update_time(double t)       - Set update rate in seconds
set_title(const std::string&)   - Set the plot title
set_line_label(unsigned int, const std::string&) - Set label for a specific line
set_line_color(unsigned int, const std::string&) - Set color for a specific line
set_line_width(unsigned int, int) - Set line width
set_line_style(unsigned int, int) - Set line style (solid, dashed, etc.)
set_size(int width, int height) - Set widget size
enable_menu(bool)               - Enable/disable context menu
enable_grid(bool)               - Enable/disable grid
enable_axis_labels(bool)        - Enable/disable axis labels
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:187-199](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L187-L199)
- [gr-qtgui/lib/time_sink_c_impl.cc:132-144](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L132-L144)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:172-184](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L172-L184)
- [gr-qtgui/lib/const_sink_c_impl.cc:113-125](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc#L113-L125)

## Data Flow and Event Handling

The Qt GUI visualization components use an event-based system to update the displays without blocking the signal processing flow.

```mermaid
sequenceDiagram
    participant Flowgraph as "GNU Radio Flowgraph"
    participant SinkBlock as "Sink Block"
    participant EventQueue as "Event Queue"
    participant QApp as "QApplication"
    participant DisplayForm as "Display Form"
    participant DisplayPlot as "Display Plot"
    
    Flowgraph->>SinkBlock: Process Samples
    SinkBlock->>SinkBlock: Process Data (FFT, etc.)
    SinkBlock->>EventQueue: Post Update Event
    QApp->>EventQueue: Poll for Events
    EventQueue->>DisplayForm: Deliver Update Event
    DisplayForm->>DisplayPlot: Update Plot Data
    DisplayPlot->>DisplayPlot: Render
    
    DisplayForm-->>SinkBlock: User Settings Changes
```

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:508-566](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L508-L566)
- [gr-qtgui/lib/freqdisplayform.cc:136-149](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freqdisplayform.cc#L136-L149)
- [gr-qtgui/lib/timedisplayform.cc:232-246](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/timedisplayform.cc#L232-L246)

## Optimization Techniques

The visualization components use several optimization techniques to maintain high performance while processing and displaying high-bandwidth signals:

1. **VOLK Library**: Uses optimized vector operations through the VOLK (Vector-Optimized Library of Kernels) library for efficient FFT and signal processing.

2. **Update Rate Control**: Displays are updated at a controlled rate, regardless of the sample rate, to avoid excessive GUI updates.

3. **Memory Management**: Pre-allocated buffers are used to avoid dynamic memory allocations during signal processing.

4. **Efficient FFT**: Uses FFTW library for high-performance FFT calculations.

5. **Thread Safety**: Uses mutex locks to ensure thread safety when updating from the worker thread to the GUI thread.

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:73-89](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L73-L89)
- [gr-qtgui/lib/time_sink_c_impl.cc:73-85](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L73-L85)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:62-72](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L62-L72)

## Using Visualization Components

To use a visualization component in a GNU Radio flowgraph, simply instantiate the appropriate sink block and connect it to your signal source. The sink blocks can be created using their `make` static methods, which return a shared pointer to the block.

The sink blocks are designed to be used in either a Python or C++ flowgraph. In GNU Radio Companion (GRC), these blocks are available in the Qt GUI category.

Example block parameters for the frequency sink:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| FFT Size | Number of points in the FFT | 1024 |
| Window Type | FFT window function | Blackman-Harris |
| Center Frequency | Center frequency in Hz | 0 |
| Bandwidth | Span of the x-axis in Hz | Samp Rate |
| Update Rate | Display update period in seconds | 0.1 |
| Number of Inputs | Number of input connections | 1 |

Sources:
- [gr-qtgui/lib/freq_sink_c_impl.cc:30-95](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/freq_sink_c_impl.cc#L30-L95)
- [gr-qtgui/lib/time_sink_c_impl.cc:30-86](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/time_sink_c_impl.cc#L30-L86)
- [gr-qtgui/lib/waterfall_sink_c_impl.cc:29-86](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/waterfall_sink_c_impl.cc#L29-L86)
- [gr-qtgui/lib/const_sink_c_impl.cc:27-64](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/const_sink_c_impl.cc#L27-L64)

## Extension and Customization

The visualization components are designed to be extensible and customizable. Developers can create new visualization types by following the existing pattern:

1. Create a new display plot class that inherits from `DisplayPlot`
2. Create a new display form class that inherits from `DisplayForm`
3. Create a new sink block class that inherits from `sync_block`
4. Implement the necessary signal processing and data handling logic

The separation of concerns between the sink block, display form, and display plot makes it easy to extend and modify the visualization capabilities.

Sources:
- [gr-qtgui/lib/FrequencyDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/FrequencyDisplayPlot.cc)
- [gr-qtgui/lib/TimeDomainDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/TimeDomainDisplayPlot.cc)
- [gr-qtgui/lib/WaterfallDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/WaterfallDisplayPlot.cc)
- [gr-qtgui/lib/ConstellationDisplayPlot.cc](https://github.com/gnuradio/gnuradio/blob/master/gr-qtgui/lib/ConstellationDisplayPlot.cc)

---

