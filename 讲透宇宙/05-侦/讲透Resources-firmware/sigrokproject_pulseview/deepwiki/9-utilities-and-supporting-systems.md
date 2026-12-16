<!-- source: DeepWiki mcp.deepwiki.com · repo sigrokproject/pulseview · page 9 Utilities and Supporting Systems · fetched 2026-11-16 -->

# Utilities and Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README](README)
- [icons/edit-paste.svg](icons/edit-paste.svg)
- [icons/information.svg](icons/information.svg)
- [pulseview.qrc](pulseview.qrc)
- [pv/util.cpp](pv/util.cpp)
- [pv/util.hpp](pv/util.hpp)
- [pv/widgets/timestampspinbox.cpp](pv/widgets/timestampspinbox.cpp)
- [test/util.cpp](test/util.cpp)
- [test/view/ruler.cpp](test/view/ruler.cpp)

</details>



This document covers the utility functions, data types, and supporting infrastructure that underpin PulseView's functionality. This includes the high-precision timestamp system, formatting utilities, and the Qt resource system for embedded assets. For application-level configuration, see [Settings System](#4.3). For data storage structures, see [Data Storage and Segments](#5.2).

## High-Precision Timestamp System

### The Timestamp Type

PulseView uses a specialized high-precision timestamp type defined in [pv/util.hpp:64-67]():

```cpp
typedef boost::multiprecision::number<
    boost::multiprecision::cpp_dec_float<24>,
    boost::multiprecision::et_off> Timestamp;
```

This `Timestamp` type provides **yoctosecond resolution** (10^-24 seconds), which is necessary for:
- Logic analyzers sampling at GHz+ rates
- Accurate protocol decoder timing analysis
- Zooming to nanosecond and sub-nanosecond scales
- Precise cursor measurements and time calculations

The type is registered as a Qt metatype [pv/util.hpp:162]() to enable its use in signal/slot connections throughout the application.

Sources: [pv/util.hpp:64-67](), [pv/util.hpp:162]()

### SI Prefix System

#### Prefix Enumeration

The `SIPrefix` enum [pv/util.hpp:50-59]() represents metric prefixes from yocto (10^-24) to yotta (10^24):

| Enum Value | Symbol | Exponent | Use Case |
|------------|--------|----------|----------|
| `yocto` | y | -24 | Theoretical minimum |
| `zepto` | z | -21 | |
| `atto` | a | -18 | |
| `femto` | f | -15 | Ultra-fast signals |
| `pico` | p | -12 | Picosecond timing |
| `nano` | n | -9 | Nanosecond timing |
| `micro` | μ | -6 | Microsecond timing |
| `milli` | m | -3 | Millisecond timing |
| `none` | (no prefix) | 0 | Base seconds |
| `kilo` | k | 3 | Kiloseconds |
| `mega` | M | 6 | Megaseconds |
| `giga` | G | 9 | Gigaseconds |
| `tera` | T | 12 | Teraseconds |
| `peta` | P | 15 | |
| `exa` | E | 18 | |
| `zetta` | Z | 21 | |
| `yotta` | Y | 24 | Theoretical maximum |
| `unspecified` | | -1 | Automatic selection |

The `exponent()` function [pv/util.cpp:68-71]() converts a prefix to its power-of-10 exponent:
```
exponent(SIPrefix::none) = 0
exponent(SIPrefix::milli) = -3
exponent(SIPrefix::kilo) = 3
```

Sources: [pv/util.hpp:50-59](), [pv/util.cpp:68-71]()

#### Automatic Prefix Selection

```mermaid
graph TD
    Input["Input Value<br/>(Timestamp or double)"]
    CheckZero{"Value == 0?"}
    ReturnNone["Return SIPrefix::none"]
    InitPrefix["Start at SIPrefix::yocto<br/>exponent = -24"]
    ScaleValue["scaled = abs(v) × 10^exp"]
    CheckRange{"scaled > 999<br/>AND<br/>prefix < yotta?"}
    NextPrefix["prefix++<br/>exponent -= 3"]
    ReturnPrefix["Return prefix"]
    
    Input --> CheckZero
    CheckZero -->|Yes| ReturnNone
    CheckZero -->|No| InitPrefix
    InitPrefix --> ScaleValue
    ScaleValue --> CheckRange
    CheckRange -->|Yes| NextPrefix
    NextPrefix --> ScaleValue
    CheckRange -->|No| ReturnPrefix
```

The `determine_value_prefix()` function [pv/util.cpp:113-130]() automatically selects the most appropriate SI prefix such that the displayed value is between 1 and 999. For example:
- 0.000234 → `nano` prefix → displays as "234 n"
- 1234000 → `mega` prefix → displays as "1 M"

Sources: [pv/util.cpp:113-130]()

### Time Formatting Functions

PulseView provides multiple formatting functions for different display contexts:

#### format_time_si()

Primary formatting function [pv/util.cpp:132-151]() with signature:
```cpp
QString format_time_si(const Timestamp& v,
    SIPrefix prefix = SIPrefix::unspecified,
    unsigned int precision = 0,
    QString unit = "s",
    bool sign = true);
```

**Parameters:**
- `v` - Value to format
- `prefix` - SI prefix to use, or `unspecified` for automatic selection
- `precision` - Number of decimal places
- `unit` - Unit string (default "s" for seconds)
- `sign` - Whether to show "+" for positive values

**Example outputs:**
```
format_time_si(Timestamp("0.001234")) → "+1 ms"
format_time_si(Timestamp("0.001234"), milli, 3) → "+1.234 ms"
format_time_si(Timestamp("1.5"), none, 2) → "+1.50 s"
format_time_si(Timestamp("-0.000005"), micro) → "-5 μs"
```

**Implementation details:**
1. Calls `determine_value_prefix()` if prefix is `unspecified`
2. Multiplies value by 10^(-exponent) to scale to the prefix
3. Uses `QTextStream` for formatting with special handling for the Boost multiprecision bug where precision=0 prints all digits [pv/util.cpp:79-111]()
4. Outputs the micro symbol as Unicode character 0x03BC (μ)

Sources: [pv/util.cpp:132-151](), [pv/util.cpp:79-111]()

#### format_time_si_adjusted()

Wrapper around `format_time_si()` [pv/util.cpp:180-192]() that adjusts precision based on the prefix. The `precision` parameter represents decimal places as if no prefix were used, and the function adjusts accordingly.

**Example:**
```cpp
// precision=6 means 6 decimals in base seconds
format_time_si_adjusted(Timestamp("1.5"), milli, 6)
// → "+1500.000 ms" (adjusted to 3 decimals for milli)
```

Sources: [pv/util.cpp:180-192]()

#### format_time_minutes()

Formats timestamps in human-readable `DD:HH:MM:SS.fraction` format [pv/util.cpp:200-258]():

```mermaid
graph LR
    Input["Timestamp t"]
    
    ExtractDays["days = floor(abs(t) / 86400)"]
    ExtractHours["hours = fmod(abs(t) / 3600, 24)"]
    ExtractMins["minutes = fmod(abs(t) / 60, 60)"]
    ExtractSecs["seconds = fmod(abs(t), 60)"]
    ExtractFrac["fraction = abs(t) - floor(abs(t))"]
    
    FormatDays["Format: days:"]
    FormatHours["Format: HH:"]
    FormatMins["Format: MM:"]
    FormatSecs["Format: SS"]
    FormatFrac["Format: .fff fff fff"]
    
    Concat["Concatenate<br/>with padding"]
    Output["Output string"]
    
    Input --> ExtractDays
    Input --> ExtractHours
    Input --> ExtractMins
    Input --> ExtractSecs
    Input --> ExtractFrac
    
    ExtractDays --> FormatDays
    ExtractHours --> FormatHours
    ExtractMins --> FormatMins
    ExtractSecs --> FormatSecs
    ExtractFrac --> FormatFrac
    
    FormatDays --> Concat
    FormatHours --> Concat
    FormatMins --> Concat
    FormatSecs --> Concat
    FormatFrac --> Concat
    Concat --> Output
```

**Example outputs:**
```
format_time_minutes(Timestamp("59")) → "+0:59"
format_time_minutes(Timestamp("3661")) → "+1:01:01"
format_time_minutes(Timestamp("10641906.007008009"), 9)
    → "+123:04:05:06.007 008 009"
```

**Features:**
- Omits days/hours if zero (but if days are shown, hours are too)
- Pads with zeros for consistent alignment
- Inserts spaces every 3 fractional digits for readability
- Supports configurable precision for fractional seconds

Sources: [pv/util.cpp:200-258]()

#### format_value_si()

Similar to `format_time_si()` but for non-time values [pv/util.cpp:153-178]():

```cpp
QString format_value_si(double v,
    SIPrefix prefix = SIPrefix::unspecified,
    unsigned precision = 0,
    QString unit = "",
    bool sign = true);
```

Used for voltage, current, or other measurements.

Sources: [pv/util.cpp:153-178]()

### Supporting Utilities

#### split_string()

Simple tokenization utility [pv/util.cpp:268-280]():

```cpp
vector<string> split_string(string text, string separator);
```

Splits a string at all occurrences of the separator and returns a vector of tokens.

#### text_width()

Qt version compatibility wrapper [pv/util.cpp:290-297]():

```cpp
std::streamsize text_width(const QFontMetrics &metric, const QString &string);
```

Returns pixel width of text in a given font. Uses:
- `QFontMetrics::horizontalAdvance()` on Qt 5.11+
- `QFontMetrics::width()` on older versions

Used throughout PulseView for calculating layout dimensions in custom-painted widgets.

Sources: [pv/util.cpp:268-297]()

### TimestampSpinBox Widget

The `TimestampSpinBox` class [pv/widgets/timestampspinbox.cpp]() provides a specialized spin box for editing `Timestamp` values:

```mermaid
graph TB
    Widget["TimestampSpinBox"]
    
    ValueMember["value_<br/>(Timestamp)"]
    PrecMember["precision_<br/>(unsigned)"]
    StepMember["stepsize_<br/>(Timestamp)"]
    
    UserInput["User types in text"]
    RegexParse["Parse with regex:<br/>[-+]?[0-9]+.?[0-9]*"]
    ValidInput{"Valid format?"}
    ConvertStr["Convert string to Timestamp"]
    UpdateValue["Update value_"]
    EmitSignal["Emit valueChanged()"]
    RevertDisplay["Revert to previous value"]
    UpdateDisplay["updateEdit():<br/>format_time_si(value_)"]
    
    StepButton["Step buttons clicked"]
    AddStep["value_ += stepsize_"]
    
    Widget --> ValueMember
    Widget --> PrecMember
    Widget --> StepMember
    
    UserInput --> RegexParse
    RegexParse --> ValidInput
    ValidInput -->|Yes| ConvertStr
    ValidInput -->|No| RevertDisplay
    ConvertStr --> UpdateValue
    UpdateValue --> EmitSignal
    EmitSignal --> UpdateDisplay
    RevertDisplay --> UpdateDisplay
    
    StepButton --> AddStep
    AddStep --> EmitSignal
```

**Key methods:**
- `setValue(const Timestamp& val)` - Sets the current value [pv/widgets/timestampspinbox.cpp:88-96]()
- `on_editingFinished()` - Parses user input using regex [pv/widgets/timestampspinbox.cpp:98-127]()
- `updateEdit()` - Formats value for display using `format_time_si()` [pv/widgets/timestampspinbox.cpp:129-138]()
- `stepBy(int steps)` - Implements increment/decrement [pv/widgets/timestampspinbox.cpp:43-46]()

**Regex validation pattern** [pv/widgets/timestampspinbox.cpp:100]():
```regex
\s*([-+]?)\s*([0-9]+\.?[0-9]*).*
```

This accepts formats like: `"1.234"`, `"+5.67"`, `"-0.89"`, `"42"`

Sources: [pv/widgets/timestampspinbox.cpp]()

## Qt Resource System

PulseView embeds all UI assets (icons, themes) directly into the executable using Qt's resource system, eliminating the need for separate file distribution.

### Resource File Organization

The main resource file [pulseview.qrc]() organizes resources into logical groups:

```mermaid
graph TD
    QRC["pulseview.qrc<br/>(Compiled into executable)"]
    
    IconsGroup["Icons Group<br/>prefix: /"]
    ThemesGroup["Themes Group<br/>prefix: /"]
    
    ActionIcons["Action Icons"]
    AppExit["application-exit.png"]
    DocNew["document-new.png"]
    DocOpen["document-open.png"]
    DocSave["document-save-as.png"]
    EditPaste["edit-paste.svg"]
    
    MediaIcons["Media Control Icons"]
    PlayStart["media-playback-start.png"]
    PlayPause["media-playback-pause.png"]
    
    CustomIcons["Custom Icons"]
    AddDecoder["add-decoder.svg"]
    AddMath["add-math-signal.svg"]
    Channels["channels.svg"]
    DecoderDel["decoder-delete.svg"]
    DecoderShow["decoder-shown.svg"]
    DecoderHide["decoder-hidden.svg"]
    
    StatusIcons["Status Icons"]
    StatusGreen["status-green.svg"]
    StatusRed["status-red.svg"]
    StatusGrey["status-grey.svg"]
    
    TriggerIcons["Trigger Icons"]
    TrigRise["trigger-rising.svg"]
    TrigFall["trigger-falling.svg"]
    TrigChange["trigger-change.svg"]
    TrigHigh["trigger-high.svg"]
    TrigLow["trigger-low.svg"]
    TrigNone["trigger-none.svg"]
    
    ViewIcons["View Icons"]
    ZoomIn["zoom-in.png"]
    ZoomOut["zoom-out.png"]
    ZoomFit["zoom-fit-best.png"]
    ShowCursors["show-cursors.svg"]
    DisplayMode["view-displaymode-*.svg"]
    
    QDarkTheme["QDarkStyleSheet"]
    QDarkQSS["themes/qdarkstyle/style.qss"]
    QDarkResources["rc/ (45+ images)"]
    
    DarkTheme["DarkStyle"]
    DarkQSS["themes/darkstyle/darkstyle.qss"]
    DarkResources["icon_* (20+ images)"]
    
    QRC --> IconsGroup
    QRC --> ThemesGroup
    
    IconsGroup --> ActionIcons
    IconsGroup --> MediaIcons
    IconsGroup --> CustomIcons
    IconsGroup --> StatusIcons
    IconsGroup --> TriggerIcons
    IconsGroup --> ViewIcons
    
    ActionIcons --> AppExit
    ActionIcons --> DocNew
    ActionIcons --> DocOpen
    ActionIcons --> DocSave
    ActionIcons --> EditPaste
    
    MediaIcons --> PlayStart
    MediaIcons --> PlayPause
    
    CustomIcons --> AddDecoder
    CustomIcons --> AddMath
    CustomIcons --> Channels
    CustomIcons --> DecoderDel
    CustomIcons --> DecoderShow
    CustomIcons --> DecoderHide
    
    StatusIcons --> StatusGreen
    StatusIcons --> StatusRed
    StatusIcons --> StatusGrey
    
    TriggerIcons --> TrigRise
    TriggerIcons --> TrigFall
    TriggerIcons --> TrigChange
    TriggerIcons --> TrigHigh
    TriggerIcons --> TrigLow
    TriggerIcons --> TrigNone
    
    ViewIcons --> ZoomIn
    ViewIcons --> ZoomOut
    ViewIcons --> ZoomFit
    ViewIcons --> ShowCursors
    ViewIcons --> DisplayMode
    
    ThemesGroup --> QDarkTheme
    ThemesGroup --> DarkTheme
    
    QDarkTheme --> QDarkQSS
    QDarkTheme --> QDarkResources
    
    DarkTheme --> DarkQSS
    DarkTheme --> DarkResources
```

Sources: [pulseview.qrc:1-121]()

### Icon Categories

#### Action Icons (Tango Library)

Icons from the Tango Desktop Project [README:50-66](), all in the Public Domain:

| Icon File | Purpose |
|-----------|---------|
| `application-exit.png` | Exit/Quit action |
| `document-new.png` | New session |
| `document-open.png` | Open file |
| `document-save-as.png` | Save as... |
| `edit-paste.svg` | Paste action |
| `help-browser.png` | Help documentation |
| `preferences-system.png` | Settings/Preferences |
| `window-new.png` | New window |
| `zoom-in.png`, `zoom-out.png`, `zoom-fit-best.png` | Zoom controls |

Sources: [pulseview.qrc:3-47](), [README:50-66]()

#### Custom Application Icons

PulseView-specific SVG icons [pulseview.qrc:3-47]():

| Icon | Purpose |
|------|---------|
| `add-decoder.svg` | Add protocol decoder button |
| `add-math-signal.svg` | Add math signal button |
| `channels.svg` | Channel configuration popup |
| `decoder-delete.svg` | Remove decoder |
| `decoder-shown.svg` | Decoder visible indicator |
| `decoder-hidden.svg` | Decoder hidden indicator |
| `math.svg` | Math signal indicator |
| `menu.svg` | Menu button |
| `search.svg` | Search/find function |
| `show-cursors.svg` | Toggle cursor display |

#### Status Indicators

Simple colored SVG indicators [pulseview.qrc:26-28]():

```mermaid
graph LR
    Status["Device/Acquisition Status"]
    Green["status-green.svg<br/>Connected/Running"]
    Red["status-red.svg<br/>Error/Disconnected"]
    Grey["status-grey.svg<br/>Inactive/Idle"]
    
    Status --> Green
    Status --> Red
    Status --> Grey
```

Sources: [pulseview.qrc:26-28]()

#### Trigger Icons

Visual indicators for trigger conditions [pulseview.qrc:30-40]():

| Icon | Trigger Type |
|------|--------------|
| `trigger-rising.svg` | Rising edge trigger |
| `trigger-falling.svg` | Falling edge trigger |
| `trigger-change.svg` | Any edge trigger |
| `trigger-high.svg` | Logic high level |
| `trigger-low.svg` | Logic low level |
| `trigger-none.svg` | No trigger |

Plus marker variants (`trigger-marker-*.svg`) for displaying trigger points on traces.

Sources: [pulseview.qrc:30-40]()

#### View Mode Icons

Display mode selectors [pulseview.qrc:41-43]():

- `view-displaymode-single_segment.svg` - Display single segment only
- `view-displaymode-last_segment.svg` - Display last captured segment
- `view-displaymode-last_complete_segment.svg` - Display last complete segment

Sources: [pulseview.qrc:41-43]()

### Theme System

PulseView includes two complete dark themes as embedded resources:

#### QDarkStyleSheet

Comprehensive dark theme by Colin Duquesnoy [README:79-83]():

```mermaid
graph TB
    QDSS["QDarkStyleSheet"]
    
    MainQSS["themes/qdarkstyle/style.qss<br/>(Main stylesheet)"]
    
    Resources["Resource Directory: rc/"]
    Arrows["Arrow icons<br/>up/down/left/right<br/>enabled/disabled variants"]
    Checkboxes["Checkbox icons<br/>checked/unchecked/indeterminate<br/>normal/focus/disabled"]
    Radios["Radio button icons<br/>checked/unchecked<br/>normal/focus/disabled"]
    Toolbars["Toolbar elements<br/>Hmovetoolbar.png<br/>Vmovetoolbar.png<br/>Hsepartoolbar.png<br/>Vsepartoolbar.png"]
    Tree["Tree view elements<br/>branch_open/closed<br/>stylesheet-branch-*"]
    Window["Window controls<br/>close.png<br/>close-hover.png<br/>close-pressed.png<br/>undock.png"]
    Misc["Miscellaneous<br/>sizegrip.png<br/>transparent.png"]
    
    QDSS --> MainQSS
    QDSS --> Resources
    Resources --> Arrows
    Resources --> Checkboxes
    Resources --> Radios
    Resources --> Toolbars
    Resources --> Tree
    Resources --> Window
    Resources --> Misc
```

**License:** CC-BY 4.0

**Resource count:** 45+ image files [pulseview.qrc:50-92]()

**QSS usage example:**
```css
QCheckBox::indicator:checked {
    image: url(:/themes/qdarkstyle/rc/checkbox_checked.png);
}
```

Sources: [pulseview.qrc:50-92](), [README:79-83]()

#### DarkStyle

Alternative dark theme by Juergen Skrotzky [README:85-89]():

```mermaid
graph TB
    DS["DarkStyle"]
    
    MainQSS["themes/darkstyle/darkstyle.qss"]
    
    Resources["Icon Resources"]
    Window["Window controls<br/>icon_close.png<br/>icon_restore.png<br/>icon_undock.png"]
    Tree["Tree elements<br/>icon_branch_closed/open/end/more<br/>icon_vline.png"]
    Checkbox["Checkbox states<br/>icon_checkbox_*<br/>normal/pressed/disabled"]
    Radio["Radio button states<br/>icon_radiobutton_*<br/>normal/pressed/disabled"]
    
    DS --> MainQSS
    DS --> Resources
    Resources --> Window
    Resources --> Tree
    Resources --> Checkbox
    Resources --> Radio
```

**License:** MIT

**Resource count:** 20+ icon files [pulseview.qrc:94-120]()

Sources: [pulseview.qrc:94-120](), [README:85-89]()

### Resource Access in Code

Resources are accessed using the `:` prefix in Qt code:

```cpp
// Load an icon
QIcon decoderIcon(":/icons/add-decoder.svg");

// Load a pixmap
QPixmap logo(":/icons/pulseview.png");

// Apply a theme stylesheet
QFile styleFile(":/themes/qdarkstyle/style.qss");
styleFile.open(QFile::ReadOnly);
QString styleSheet = QLatin1String(styleFile.readAll());
qApp->setStyleSheet(styleSheet);
```

The Qt resource system:
1. **Compiles resources into binary** - No separate files needed
2. **Platform-independent** - Same code works on all platforms
3. **Read-only access** - Resources are immutable
4. **Instant availability** - No file I/O or path resolution at runtime

Sources: [pulseview.qrc]()

## Resource Licensing and Attribution

PulseView's resources come from multiple open-source projects [README:47-101]():

| Component | Author/Source | License | Notes |
|-----------|---------------|---------|-------|
| Tango icons | Tango Desktop Project | Public Domain | Standard desktop icons |
| information.svg | Bobarino (Wikipedia) | GFDL 1.2+ / CC-BY-SA 3.0 | Info icon |
| add-math-channel.svg | Inductiveload (Wikipedia) | Public Domain | Math icon |
| QDarkStyleSheet | Colin Duquesnoy | CC-BY 4.0 | Full dark theme |
| DarkStyle | Juergen Skrotzky | MIT | Alternative dark theme |
| QHexView | Victor Anjin | MIT | Hex viewer widget |
| ExprTk | Arash Partow | MIT | Math expression library |

**Important:** While PulseView as a whole is licensed under GPLv3+, individual resource files may have more permissive licenses (Public Domain, MIT, CC-BY) allowing reuse in other projects.

Sources: [README:47-101]()

## Test Coverage

The utility functions have comprehensive test coverage using Boost.Test framework:

### Utility Function Tests

Test suite in [test/util.cpp]():

```mermaid
graph TD
    TestSuite["test/util.cpp<br/>BOOST_AUTO_TEST_SUITE(UtilTest)"]
    
    ExponentTest["exponent_test<br/>Verify SI prefix exponents<br/>yocto(-24) to yotta(24)"]
    
    FormatSITest["format_time_si_test<br/>• Automatic prefix selection<br/>• Manual prefix specification<br/>• Precision & rounding<br/>• Sign display (+/-)"]
    
    FormatAdjTest["format_time_si_adjusted_test<br/>• Precision adjustment by prefix<br/>• Decimal place calculations"]
    
    FormatMinTest["format_time_minutes_test<br/>• DD:HH:MM:SS format<br/>• Fractional seconds<br/>• Padding and alignment"]
    
    TestSuite --> ExponentTest
    TestSuite --> FormatSITest
    TestSuite --> FormatAdjTest
    TestSuite --> FormatMinTest
```

**Example test cases:**

**Prefix calculation** [test/util.cpp:68-126]():
```cpp
BOOST_CHECK_EQUAL(format_time_si(ts("1e-9")), "+1 ns");
BOOST_CHECK_EQUAL(format_time_si(ts("1e-6")), QString("+1 ") + mu + "s");
BOOST_CHECK_EQUAL(format_time_si(ts("1e3")), "+1 ks");
```

**Precision handling** [test/util.cpp:155-164]():
```cpp
BOOST_CHECK_EQUAL(format_time_si(ts("1.2345678"), unspecified, 2), "+1.23 s");
BOOST_CHECK_EQUAL(format_time_si(ts("1.2345678"), unspecified, 3), "+1.235 s");
BOOST_CHECK_EQUAL(format_time_si(ts("1.2345678"), milli, 3), "+1234.568 ms");
```

**Minutes format** [test/util.cpp:225-234]():
```cpp
BOOST_CHECK_EQUAL(fmt(ts("10641906.007008009"), 9),
    "+123:04:05:06.007 008 009");
```

Sources: [test/util.cpp:1-242]()

### Ruler Tests

Test suite in [test/view/ruler.cpp]() verifies tick position calculations that use the formatting utilities:

```mermaid
graph TD
    RulerTests["test/view/ruler.cpp<br/>BOOST_AUTO_TEST_SUITE(RulerTest)"]
    
    Test0["tick_position_test_0<br/>Basic tick calculation<br/>scale=0.001, width=500"]
    
    Test1["tick_position_test_1<br/>Negative offset<br/>offset=-0.463"]
    
    Test2["tick_position_test_2<br/>Large scale<br/>period=20, scale=0.129746"]
    
    RulerTests --> Test0
    RulerTests --> Test1
    RulerTests --> Test2
```

**Purpose:** Verify that ruler tick positions are calculated correctly and that timestamp formatting produces expected string labels for major ticks.

**Example assertions** [test/view/ruler.cpp:64-69]():
```cpp
BOOST_CHECK_EQUAL(ts.major[0].second, "0.000000 s");
BOOST_CHECK_EQUAL(ts.major[1].second, "+0.100000 s");
BOOST_CHECK_EQUAL(ts.major[2].second, "+0.200000 s");
```

Sources: [test/view/ruler.cpp:1-180]()

## Usage Throughout PulseView

The utility functions and resources are used extensively across the codebase:

### Timestamp Usage Contexts

| Component | Usage |
|-----------|-------|
| `SignalBase` | Stores conversion timestamps |
| `Segment` | Stores sample timestamps and sample rates |
| `Annotation` | Stores annotation start/end times |
| `Cursor` | Cursor position with yoctosecond precision |
| `Ruler` | Time axis calculation and display |
| `DecodeSignal` | Protocol timing information |
| `MathSignal` | Sample time calculations |

### Formatting Usage Contexts

| Location | Function Used | Purpose |
|----------|---------------|---------|
| `Ruler::calculate_tick_positions()` | `format_time_si()` | Time axis labels |
| `Cursor` display | `format_time_si()` | Cursor position text |
| `TimeDivision` display | `format_time_si()` | Time/division setting |
| `SampleRate` display | `format_value_si()` | Sample rate in Hz |
| Protocol export | `format_time_si()` | CSV/JSON timestamps |
| `TimestampSpinBox` | `format_time_si()` | User input/output |

### Icon Usage Contexts

| Icon | Primary Usage Location |
|------|------------------------|
| `add-decoder.svg` | Decoder selection dialog, toolbar |
| `status-*.svg` | MainBar device status indicator |
| `trigger-*.svg` | Channel configuration, trace overlays |
| `zoom-*.png` | Zoom toolbar buttons |
| `channels.svg` | MainBar channels button |
| Theme resources | Applied globally via QSS |

Sources: [pv/util.hpp](), [pv/util.cpp](), [pulseview.qrc]()

---

