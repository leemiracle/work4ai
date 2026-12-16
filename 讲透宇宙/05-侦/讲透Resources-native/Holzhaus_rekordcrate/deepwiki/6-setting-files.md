<!-- source: DeepWiki mcp.deepwiki.com · repo Holzhaus/rekordcrate · page 6 Setting Files · fetched 2026-11-16 -->

# Setting Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/setting.rs](src/setting.rs)
- [tests/test_devsetting.rs](tests/test_devsetting.rs)

</details>



Setting files (`*SETTING.DAT`) are binary configuration files that store device and user preferences for Pioneer CDJ/XDJ players and DJM mixers. These files contain settings such as LCD brightness, language, tempo range, crossfader curves, and other hardware-specific configurations. The `setting` module provides parsers and serializers for reading and writing these files.

For information about track analysis data, see [ANLZ Analysis Format](#5). For database structures, see [PDB Database Format](#4).

## File Types and Locations

Setting files are found in two locations:
- **USB Device Exports**: In the `PIONEER` directory of USB drives prepared by Rekordbox
- **Local Rekordbox Installation**: In `%APPDATA%\Pioneer\rekordbox6` on Windows

There are four distinct setting file types, each with a different structure and purpose:

| File Name | Size | Purpose | Brand String |
|-----------|------|---------|--------------|
| `DEVSETTING.DAT` | 32 bytes data | Device display settings (waveform colors, key format) | `PIONEER DJ` |
| `MYSETTING.DAT` | 40 bytes data | Primary player DJ settings (language, LCD, quantize, tempo) | `PIONEER` |
| `MYSETTING2.DAT` | 40 bytes data | Extended player settings (vinyl speed, jog display, waveform) | `PIONEER` |
| `DJMMYSETTING.DAT` | 52 bytes data | Mixer settings (fader curves, headphones, MIDI, talk over) | `PioneerDJ` |

**Sources**: [src/setting.rs:9-18](), [src/setting.rs:40-47]()

## Binary Structure

All setting files share a common envelope structure with a type-specific data payload:

```mermaid
graph TB
    subgraph "Setting File Binary Layout"
        FILE["*SETTING.DAT File"]
        FILE --> HEADER["Header Section<br/>104 bytes"]
        FILE --> DATA["Data Section<br/>32-52 bytes<br/>(type-dependent)"]
        FILE --> CHECKSUM["CRC16 Checksum<br/>2 bytes"]
        FILE --> UNKNOWN["Unknown/Padding<br/>2 bytes (0x0000)"]
        
        HEADER --> LEN_STRING["len_stringdata: u32<br/>(always 0x60)"]
        HEADER --> BRAND["brand: NullString<br/>32 bytes<br/>PIONEER/PIONEER DJ/PioneerDJ"]
        HEADER --> SOFTWARE["software: NullString<br/>32 bytes<br/>'rekordbox'"]
        HEADER --> VERSION["version: NullString<br/>32 bytes<br/>'6.6.1'"]
        HEADER --> LEN_DATA["len_data: u32<br/>32/40/52 bytes"]
        
        DATA --> VARIANT["SettingData enum:<br/>DevSetting (32)<br/>MySetting (40)<br/>MySetting2 (40)<br/>DJMMySetting (52)"]
    end
```

**Sources**: [src/setting.rs:28-77](), [src/setting.rs:157-186]()

### CRC16 Checksum Validation

The checksum field uses the **CRC16 XMODEM** algorithm but with file-type-specific behavior:

- **`DJMMYSETTING.DAT`**: Checksum calculated over all preceding bytes including header (offset 0 to end of data)
- **All other files**: Checksum calculated only over the data section (offset 104 to end of data)

This is implemented in the `calculate_checksum` method:

**Sources**: [src/setting.rs:63-70](), [src/setting.rs:132-154]()

## Data Model and Type Hierarchy

```mermaid
graph TD
    subgraph "Rust Type Hierarchy"
        SETTING["Setting struct<br/>(src/setting.rs:33)"]
        SETTING --> METADATA["Metadata:<br/>brand, software, version"]
        SETTING --> SETTINGDATA["data: SettingData enum"]
        SETTING --> METHODS["Methods:<br/>default_devsetting()<br/>default_mysetting()<br/>default_mysetting2()<br/>default_djmmysetting()<br/>calculate_checksum()"]
        
        SETTINGDATA --> DEVSETTING["DevSetting(DevSetting)<br/>32 bytes"]
        SETTINGDATA --> MYSETTING["MySetting(MySetting)<br/>40 bytes"]
        SETTINGDATA --> MYSETTING2["MySetting2(MySetting2)<br/>40 bytes"]
        SETTINGDATA --> DJMMYSETTING["DJMMySetting(DJMMySetting)<br/>52 bytes"]
        
        DEVSETTING --> DS_FIELDS["Fields:<br/>overview_waveform_type<br/>waveform_color<br/>key_display_format<br/>waveform_current_position"]
        
        MYSETTING --> MS_FIELDS["Fields:<br/>on_air_display, lcd_brightness<br/>quantize, auto_cue_level<br/>language, jog_ring_brightness<br/>disc_slot_illumination<br/>eject_lock, sync, play_mode<br/>tempo_range, phase_meter"]
        
        MYSETTING2 --> MS2_FIELDS["Fields:<br/>vinyl_speed_adjust<br/>jog_display_mode<br/>pad_button_brightness<br/>jog_lcd_brightness<br/>waveform_divisions<br/>beat_jump_beat_value"]
        
        DJMMYSETTING --> DJM_FIELDS["Fields:<br/>channel_fader_curve<br/>crossfader_curve<br/>headphones_pre_eq<br/>headphones_mono_split<br/>beat_fx_quantize<br/>midi_channel, midi_button_type<br/>display_brightness"]
    end
```

**Sources**: [src/setting.rs:33-77](), [src/setting.rs:157-186](), [src/setting.rs:188-433]()

## DEVSETTING.DAT - Device Display Settings

The `DevSetting` struct contains 32 bytes of display-related settings that affect waveform rendering on CDJ players. These settings are found on the "General" page in Rekordbox preferences.

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `overview_waveform_type` | `OverviewWaveformType` | `HalfWaveform`, `FullWaveform` | `HalfWaveform` |
| `waveform_color` | `WaveformColor` | `Blue`, `Rgb`, `TriBand` | `Blue` |
| `key_display_format` | `KeyDisplayFormat` | `Classic`, `Alphanumeric` | `Classic` |
| `waveform_current_position` | `WaveformCurrentPosition` | `Left`, `Center` | `Center` |

**Sources**: [src/setting.rs:188-224](), [src/setting.rs:1228-1288]()

## MYSETTING.DAT - Primary Player Settings

The `MySetting` struct contains 40 bytes of player configuration, including DJ workflow settings, display options, and playback behavior. These correspond to the "DJ System > My Settings" page in Rekordbox.

### Player DJ Settings

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `on_air_display` | `OnAirDisplay` | Show ON AIR indicator | `On` |
| `quantize` | `Quantize` | Beat quantization | `On` |
| `auto_cue` | `AutoCue` | Automatic cue point | `On` |
| `auto_cue_level` | `AutoCueLevel` | Auto cue threshold (-78dB to -36dB, or Memory) | `Memory` |
| `sync` | `Sync` | Sync functionality | `Off` |
| `play_mode` | `PlayMode` | Continue/On or Single/Off | `Single` |
| `quantize_beat_value` | `QuantizeBeatValue` | 1/8, 1/4, 1/2, or 1 Beat | `FullBeat` |
| `hotcue_autoload` | `HotCueAutoLoad` | Off, rekordbox SETTING, or On | `On` |
| `hotcue_color` | `HotCueColor` | Display hot cue colors | `Off` |

### Player Display Settings

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `language` | `Language` | UI language (17 options) | `English` |
| `lcd_brightness` | `LCDBrightness` | Screen brightness (1-5) | `Three` |
| `jog_ring_brightness` | `JogRingBrightness` | Off, Dark, or Bright | `Bright` |
| `jog_ring_indicator` | `JogRingIndicator` | Jog ring LED indicator | `On` |
| `slip_flashing` | `SlipFlashing` | Slip mode indicator flashing | `On` |
| `disc_slot_illumination` | `DiscSlotIllumination` | Off, Dark, or Bright | `Bright` |

### Player Control Settings

| Field | Type | Description | Default |
|-------|------|-------------|---------|
| `eject_lock` | `EjectLock` | Lock or Unlock eject | `Unlock` |
| `needle_lock` | `NeedleLock` | Lock or Unlock needle search | `Lock` |
| `time_mode` | `TimeMode` | Elapsed or Remain | `Remain` |
| `jog_mode` | `JogMode` | Vinyl or CDJ | `Vinyl` |
| `master_tempo` | `MasterTempo` | Key lock | `Off` |
| `tempo_range` | `TempoRange` | ±6%, ±10%, ±16%, or Wide | `TenPercent` |
| `phase_meter` | `PhaseMeter` | Type 1 or Type 2 | `Type1` |

**Sources**: [src/setting.rs:288-387](), [src/setting.rs:435-812]()

## MYSETTING2.DAT - Extended Player Settings

The `MySetting2` struct contains 40 bytes of additional player settings, primarily related to jog wheels and waveform display.

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `vinyl_speed_adjust` | `VinylSpeedAdjust` | `TouchRelease`, `Touch`, `Release` | `Touch` |
| `jog_display_mode` | `JogDisplayMode` | `Auto`, `Info`, `Simple`, `Artwork` | `Auto` |
| `pad_button_brightness` | `PadButtonBrightness` | 1-4 | `Three` |
| `jog_lcd_brightness` | `JogLCDBrightness` | 1-5 | `Three` |
| `waveform_divisions` | `WaveformDivisions` | `TimeScale`, `Phrase` | `Phrase` |
| `waveform` | `Waveform` | `Waveform`, `PhaseMeter` | `Waveform` |
| `beat_jump_beat_value` | `BeatJumpBeatValue` | 1/2 to 64 beats | `SixteenBeat` |

**Sources**: [src/setting.rs:389-433](), [src/setting.rs:702-749]()

## DJMMYSETTING.DAT - Mixer Settings

The `DJMMySetting` struct contains 52 bytes of mixer-specific configuration for DJM mixers. These settings are found under "MIXER > DJ SETTING" in Rekordbox.

### Fader Curves

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `channel_fader_curve` | `ChannelFaderCurve` | `SteepTop`, `Linear`, `SteepBottom` | `Linear` |
| `crossfader_curve` | `CrossfaderCurve` | `ConstantPower`, `SlowCut`, `FastCut` | `FastCut` |
| `channel_fader_curve_long_fader` | `ChannelFaderCurveLongFader` | `Exponential`, `Smooth`, `Linear` | `Exponential` |

### Audio Routing

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `headphones_pre_eq` | `HeadphonesPreEQ` | `PostEQ`, `PreEQ` | `PostEQ` |
| `headphones_mono_split` | `HeadphonesMonoSplit` | `MonoSplit`, `Stereo` | `Stereo` |
| `beat_fx_quantize` | `BeatFXQuantize` | Off, On | `On` |

### Microphone Settings

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `mic_low_cut` | `MicLowCut` | Off, On(for MC) | `On` |
| `talk_over_mode` | `TalkOverMode` | `Advanced`, `Normal` | `Advanced` |
| `talk_over_level` | `TalkOverLevel` | -24dB, -18dB, -12dB, -6dB | `Minus18dB` |

### MIDI Settings

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `midi_channel` | `MidiChannel` | 1-16 | `One` |
| `midi_button_type` | `MidiButtonType` | `Toggle`, `Trigger` | `Toggle` |

### Display Brightness

| Field | Type | Values | Default |
|-------|------|--------|---------|
| `display_brightness` | `MixerDisplayBrightness` | White, 1-5 | `Five` |
| `indicator_brightness` | `MixerIndicatorBrightness` | 1-3 | `Three` |

**Sources**: [src/setting.rs:226-286](), [src/setting.rs:972-1226]()

## Parsing and Serialization

```mermaid
graph LR
    subgraph "Read Operation"
        FILE_IN["*.SETTING.DAT file"]
        FILE_IN --> BINREAD["BinRead::read()"]
        BINREAD --> SETTING_IN["Setting struct"]
        SETTING_IN --> VALIDATE["Validate CRC16<br/>Assert field values<br/>Match data length"]
        VALIDATE --> RESULT_IN["SettingData enum"]
    end
    
    subgraph "Write Operation"
        SETTING_OUT["Setting struct"]
        SETTING_OUT --> CALC_CRC["calculate_checksum()<br/>Serialize twice:<br/>1. With no_checksum=true<br/>2. Compute CRC16-XMODEM"]
        CALC_CRC --> BINWRITE["BinWrite::write()"]
        BINWRITE --> FILE_OUT["*.SETTING.DAT file"]
    end
    
    subgraph "Default Constructors"
        DEFAULT["default_devsetting()<br/>default_mysetting()<br/>default_mysetting2()<br/>default_djmmysetting()"]
        DEFAULT --> SETTING_NEW["Setting with<br/>correct brand string<br/>and default values"]
    end
```

The module uses the `binrw` crate for declarative binary parsing. All setting structures implement `BinRead` and `BinWrite` traits for bidirectional conversion.

### Reading Setting Files

```rust
use binrw::BinRead;
use rekordcrate::setting::Setting;
use std::fs::File;

let mut file = File::open("PIONEER/MYSETTING.DAT")?;
let setting = Setting::read(&mut file)?;

match setting.data {
    SettingData::MySetting(my_setting) => {
        println!("Language: {}", my_setting.language);
        println!("Tempo Range: {}", my_setting.tempo_range);
    },
    _ => println!("Not a MYSETTING.DAT file"),
}
```

### Writing Setting Files

```rust
use binrw::BinWrite;
use rekordcrate::setting::{Setting, MySetting, SettingData};

// Create with defaults
let mut setting = Setting::default_mysetting();

// Modify settings
if let SettingData::MySetting(ref mut data) = setting.data {
    data.tempo_range = TempoRange::Wide;
    data.language = Language::German;
}

// Write to file (checksum calculated automatically)
let mut file = File::create("MYSETTING.DAT")?;
setting.write(&mut file)?;
```

**Sources**: [src/setting.rs:79-126](), [src/setting.rs:128-155](), [tests/test_devsetting.rs:12-24]()

## Enum Representation and Display

All setting value enums use the `#[brw(repr = u8)]` attribute to specify their binary representation. Most enums also implement the `Display` trait via the `parse_display` crate for human-readable output:

```rust
#[binrw]
#[derive(Display, Debug, PartialEq, Eq, Default, Clone, Copy)]
#[brw(repr = u8)]
pub enum TempoRange {
    #[display("±6%")]
    SixPercent = 0x80,
    #[display("±10%")]
    #[default]
    TenPercent,
    #[display("±16%")]
    SixteenPercent,
    Wide,
}
```

The binary values are specified either explicitly (e.g., `= 0x80`) or implicitly (incrementing from the last explicit value). This allows direct mapping between the byte values in the binary file and Rust enum variants.

**Sources**: [src/setting.rs:602-618]()

## Validation and Assertions

The parser includes several validation checks using `binrw`'s assertion attributes:

1. **String Length Assertion**: The `len_stringdata` field must always be `0x60` (96 bytes)
2. **Brand String Size**: Brand strings must fit within 32 bytes (31 characters + null terminator)
3. **Unknown Fields**: Several unknown byte sequences are validated to match expected patterns
4. **Data Length**: The `len_data` field must match the expected size for each `SettingData` variant (32, 40, or 52 bytes)

These assertions ensure that only valid, well-formed setting files are parsed successfully.

**Sources**: [src/setting.rs:35-36](), [src/setting.rs:48-55](), [src/setting.rs:161-175]()

## Relationship to Rekordbox UI

```mermaid
graph TB
    subgraph "Rekordbox Preferences UI"
        GENERAL["General Page"]
        MYSETTINGS["DJ System > My Settings Page"]
        
        GENERAL --> GEN_SETTINGS["- Waveform Color<br/>- Overview Waveform Type<br/>- Key Display Format<br/>- Waveform Current Position"]
        
        MYSETTINGS --> PLAYER["PLAYER Section"]
        MYSETTINGS --> MIXER["MIXER Section"]
        
        PLAYER --> DJ_SETTING["DJ SETTING:<br/>- Play Mode, Eject Lock<br/>- Quantize, Auto Cue<br/>- Tempo Range, Sync<br/>- Hot Cue settings"]
        PLAYER --> DISPLAY_LCD["DISPLAY(LCD):<br/>- Language<br/>- LCD/Jog LCD Brightness<br/>- Jog Display Mode"]
        PLAYER --> DISPLAY_IND["DISPLAY(INDICATOR):<br/>- On Air Display<br/>- Jog Ring settings<br/>- Slip Flashing<br/>- Disc Slot Illumination"]
        
        MIXER --> MIX_DJ["DJ SETTING:<br/>- Fader Curves<br/>- Headphones settings<br/>- Talk Over, Mic Low Cut<br/>- MIDI settings"]
        MIXER --> MIX_BRIGHT["BRIGHTNESS:<br/>- Display<br/>- Indicator"]
    end
    
    subgraph "Setting File Mapping"
        GEN_SETTINGS --> DEVSETTING_FILE["DEVSETTING.DAT<br/>DevSetting struct"]
        DJ_SETTING --> MYSETTING_FILE["MYSETTING.DAT<br/>MySetting struct"]
        DISPLAY_LCD --> MYSETTING_FILE
        DISPLAY_IND --> MYSETTING_FILE
        DJ_SETTING --> MYSETTING2_FILE["MYSETTING2.DAT<br/>MySetting2 struct"]
        DISPLAY_LCD --> MYSETTING2_FILE
        MIX_DJ --> DJMMYSETTING_FILE["DJMMYSETTING.DAT<br/>DJMMySetting struct"]
        MIX_BRIGHT --> DJMMYSETTING_FILE
    end
```

Each field in the setting structs corresponds to a specific option in Rekordbox's preferences. The documentation comments in the source code include the exact path in the UI (e.g., "PLAYER > DJ SETTING > TEMPO RANGE") and the names as they appear in Rekordbox.

**Sources**: [src/setting.rs:435-812](), [src/setting.rs:972-1226]()

## Testing

The test suite uses a macro-based approach to read setting files from the `data/` directory and validate specific field values:

```mermaid
graph LR
    TEST_DATA["data/complete_export/<br/>data/devsetting/"]
    TEST_DATA --> MACRO["read_devsetting! macro"]
    MACRO --> PARSE["BinRead::read()"]
    PARSE --> EXTRACT["Extract DevSetting<br/>from SettingData"]
    EXTRACT --> ASSERT["Assert field values<br/>match expected"]
```

Test files are organized by setting variation (e.g., `waveformcolor-rgb/`, `waveformcurrentposition-left/`) to validate that each enum variant can be correctly parsed.

**Sources**: [tests/test_devsetting.rs:1-67]()

## Default Values

All setting structs implement the `Default` trait, providing the same default values used by Rekordbox 6.6.1. These defaults can be accessed through convenience constructors on the `Setting` struct:

- `Setting::default_devsetting()` - Creates `DEVSETTING.DAT` with defaults
- `Setting::default_mysetting()` - Creates `MYSETTING.DAT` with defaults
- `Setting::default_mysetting2()` - Creates `MYSETTING2.DAT` with defaults
- `Setting::default_djmmysetting()` - Creates `DJMMYSETTING.DAT` with defaults

Each constructor sets the appropriate `brand` string and instantiates the corresponding `SettingData` variant with default field values.

**Sources**: [src/setting.rs:20-23](), [src/setting.rs:79-126](), [src/setting.rs:212-224]()

---

