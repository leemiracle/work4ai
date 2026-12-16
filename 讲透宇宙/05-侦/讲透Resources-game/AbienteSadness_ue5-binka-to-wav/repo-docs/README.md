<img src="assets/icon.png" width="96" align="right" alt="">

# UE5 BINKA to WAV

Convert Unreal Engine 5 sound assets exported by [FModel](https://fmodel.app) into
playable WAV files.

If you exported game audio with FModel's **Export Raw Data** and ended up with a pile
of `.uasset` and `.ubulk` files that nothing will open — this is the tool for that.

- **Windowed app** — double-click the `.exe`, pick a file or folder, click Convert.
- **Command line** — for batch jobs and scripting.
- Converts a whole export tree at once, keeping the folder layout.
- Verifies every decode against the sample rate, channel count and sample count
  declared inside the asset, so a silently wrong conversion gets reported.

## Why the raw export will not play

UE5 splits cooked Bink Audio across **two files**, and neither one is playable alone:

```
Name.uasset   ...[ 'UEBA' header, 28 bytes ]...    <- sample rate, channels, length
Name.ubulk    [ SEEK chunk ][ SEEK chunk ]...      <- encoded audio, no header at all
```

The `.ubulk` holds the audio but has no header describing it. The `.uasset` holds the
header but almost no audio. Rejoining them produces a complete `.binka` file, which
is what this tool does before handing it to the decoder.

### A warning about ffmpeg

ffmpeg advertises `binka` support, and it will happily produce a WAV of exactly the
right duration from these files. **That WAV is noise.** ffmpeg's framing is correct
(the `SEEK` chunks contain ordinary `0x9999`-synced Bink packets), but its bitstream
decoder is an older Bink Audio revision. On UE5 content it emits full-scale garbage —
in testing, 99.9% of samples pinned to the rails.

If you tried ffmpeg and got static, that is why. It is not a settings problem.

## Requirements

### binkadec.exe (required, not bundled)

Decoding is done by `binkadec.exe`. **This repository does not ship it** — it is a
build of RAD Game Tools' proprietary Bink Audio decoder and is not mine to
redistribute.

You most likely already have it. **If you have FModel, it is here:**

```
<your FModel folder>\Output\.data\binkadec.exe
```

The app looks there automatically — it searches upward from whatever file or folder
you select, which is where FModel's copy lives relative to its own exports. If that
misses, click **Locate...** once and the path is remembered.

Otherwise, get it from
[BinkadecWithWavHeader](https://github.com/Keisawaakira/BinkadecWithWavHeader/releases)
(that build writes a proper WAV header, which is what this tool expects).

## Install

Download `UE5-BINKA-to-WAV.exe` from the
[Releases](../../releases) page, or build it yourself (see below). No installer, no
Python needed.

## Usage

### Windowed app

1. Run `UE5-BINKA-to-WAV.exe`.
2. **Input** — pick a *File* or a *Folder*:
   - a **folder** converts every `.ubulk` under it, mirroring the folder layout
   - a **`.ubulk`** — its `.uasset` must sit beside it, with the same name
   - a **`.uasset`** — the matching `.ubulk` is picked up automatically
   - a **`.binka`** — decoded directly
3. **Output folder** — where the WAVs go.
4. Click **Convert**.

Anything unusual is reported per file rather than failing silently.

### Command line

```
binka2wav <input> [-o OUTPUT] [--binkadec PATH] [-q]
```

```bash
# whole export tree
binka2wav "C:\FModel\Output\Exports\MyGame\Content\Sound" -o "C:\Converted"

# one asset
binka2wav "Sound\Music\Theme.uasset"

# explicit decoder path
binka2wav "Sound" -o "out" --binkadec "C:\FModel\Output\.data\binkadec.exe"
```

Exit code is `0` when everything converted, `1` if any file failed, `2` on a setup
problem (no decoder, nothing convertible found).

## Building from source

Needs Python 3.9+ on Windows.

```powershell
python -m pip install pyinstaller
.\build.ps1
```

Produces `dist\UE5-BINKA-to-WAV.exe` (windowed) and `dist\binka2wav.exe` (console).

The icon is generated rather than checked in as a binary blob you cannot edit:

```powershell
python -m pip install pillow
python assets\make_icon.py
```

To run without building:

```bash
python app.py                    # windowed
python binka2wav-cli.py --help   # command line
```

## How it works

1. Find the `UEBA` block inside the `.uasset` (stored as `ABEU` in file order) and
   validate it — version, channels, sample rate — so a coincidental tag match
   elsewhere in the package is skipped.
2. Write those 28 bytes, followed byte-for-byte by the entire `.ubulk`, to a
   temporary `.binka`.
3. Run `binkadec` on it to get a WAV.
4. Read the resulting WAV header back and compare its sample rate, channel count and
   duration against what the asset declared. Mismatches beyond 2% are flagged.

The `UEBA` header layout:

| Offset | Type | Field |
|-------:|------|-------|
| 0  | char[4] | `UEBA` tag |
| 4  | u8      | version |
| 5  | u8      | channels |
| 6  | u16     | reserved |
| 8  | u32le   | sample rate |
| 12 | u32le   | total sample count |
| 16 | u16le   | largest compressed frame size |
| 18 | u16le   | flags |
| 20 | u32le   | encoded stream size |
| 24 | u32le   | reserved |

And the `.ubulk`, for reference — a sequence of ~256 KB streaming chunks:

```
0..3    'SEEK'
4       u8    0
5..6    u16le samples per frame (1920)
7..10   u32le index of this chunk's first sample within the whole sound
11..14  u32le frame count for this chunk
15..    seek table: u16le x frameCount
        then that chunk's Bink packets: [u16be 0x9999][u16le size][size bytes]
```

The last packet in a file carries `0xFFFF` as its size, meaning "the rest of the
file". You do not need any of this to use the tool — `binkadec` consumes the `.ubulk`
whole — but it is written down because it took a while to work out.

## Limitations

- Windows only, because `binkadec.exe` is.
- BINKA assets only. UE5 can also cook audio as RADA, Opus, ADPCM or PCM; those are
  not handled here.
- Assets whose audio is stored inline in the `.uasset` with no `.ubulk` at all are
  not picked up.
- MetaSounds (`MSS_`/`MSP_`), SoundCues (`SC_`), SoundClasses and mixes (`SCM_`),
  Attenuations (`Att_`) and Concurrency (`Con_`) assets contain **no audio** — they
  are graphs and settings referencing the wave assets. They are skipped, correctly.

## Credits

- [binkadec / BinkadecWithWavHeader](https://github.com/Keisawaakira/BinkadecWithWavHeader)
  — the decoder that does the actual work.
- [FModel](https://github.com/4sval/FModel) — for extracting the assets in the first
  place, and for shipping `binkadec`.
- [ue2wav](https://github.com/timhok/ue2wav) — prior art for the rejoin trick.
- Bink Audio is a product of RAD Game Tools / Epic Games.

## License

MIT — see [LICENSE](LICENSE). This covers the code in this repository only, not
`binkadec.exe` or any game content you convert with it.
