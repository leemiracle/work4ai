<!-- source: DeepWiki mcp.deepwiki.com · repo Xeeynamo/psyz · page 6 CD-ROM Subsystem (libcd) · fetched 2026-11-16 -->

# CD-ROM Subsystem (libcd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp/include/libds.h](decomp/include/libds.h)
- [decomp/src/libcd/bios.c](decomp/src/libcd/bios.c)
- [decomp/src/libcd/iso9660.c](decomp/src/libcd/iso9660.c)
- [decomp/src/libcd/libcd_private.h](decomp/src/libcd/libcd_private.h)
- [decomp/src/libcd/sys.c](decomp/src/libcd/sys.c)
- [decomp/src/libcd/toc.c](decomp/src/libcd/toc.c)
- [decomp/src/libcomb/comb.c](decomp/src/libcomb/comb.c)
- [decomp/src/libgte/ratan.c](decomp/src/libgte/ratan.c)
- [decomp/src/libsnd/sssv.c](decomp/src/libsnd/sssv.c)
- [decomp/src/libsnd/vs_srv.c](decomp/src/libsnd/vs_srv.c)
- [decomp/src/libsnd/vs_vtc.c](decomp/src/libsnd/vs_vtc.c)
- [decomp/src/libspu/s_itc.c](decomp/src/libspu/s_itc.c)
- [psyz/include/libcd.h](psyz/include/libcd.h)
- [psyz/include/romio.h](psyz/include/romio.h)
- [psyz/psx.mk](psyz/psx.mk)
- [psyz/src/psyz/libcd.c](psyz/src/psyz/libcd.c)
- [psyz/tests/test_libcd.cpp](psyz/tests/test_libcd.cpp)

</details>



The CD-ROM subsystem in PSY-Z provides a high-fidelity emulation of the PlayStation's CD-ROM controller and drive. It abstracts physical disc access through virtual CUE/BIN images, implements the standard `libcd` API, and handles complex audio pipelines for CD-DA and XA-ADPCM playback.

## Virtual CD-ROM Drive & CUE Parsing

PSY-Z emulates the CD-ROM drive by parsing CUE sheets and mapping them to a virtual disc structure. The core of this logic resides in `libcd.c`.

### CUE/BIN Data Model
The system uses a global `TrackEntry` table to represent the disc layout. Each entry stores the file path, track type (Audio, Mode 1, or Mode 2), and absolute sector positions.

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `TrackEntry` | Structure defining a single track's metadata and file mapping. | [psyz/src/psyz/libcd.c:27-34]() |
| `g_tracks` | Global array storing up to 99 track entries. | [psyz/src/psyz/libcd.c:50]() |
| `parse_cue_file` | Parses `.cue` files to populate `g_tracks`. Handles absolute and relative paths. | [psyz/src/psyz/libcd.c:195-310]() |
| `TrackType` | Enum for track formats: `TRACK_AUDIO`, `TRACK_MODE1_2352`, `TRACK_MODE2_2352`. | [psyz/src/psyz/libcd.c:19-24]() |

### Addressing (BCD and MSF)
PlayStation hardware uses Binary Coded Decimal (BCD) for Minute:Second:Frame (MSF) addressing. PSY-Z provides conversion utilities to bridge the gap between BCD-based API calls and integer-based sector offsets.

*   **`CdIntToPos`**: Converts an integer LBA (Logical Block Address) to a BCD `CdlLOC` structure, including the mandatory 150-sector (+2 seconds) pregap offset [decomp/src/libcd/sys.c:153-159]().
*   **`CdPosToInt`**: Decodes a BCD `CdlLOC` back into a raw sector integer [decomp/src/libcd/sys.c:161-169]().

**Sources:** [psyz/src/psyz/libcd.c:19-52](), [decomp/src/libcd/sys.c:153-169]()

---

## Command Processor (CD_cw)

The CD-ROM controller is driven by a command-result architecture. The internal function `CD_cw` acts as the primary dispatcher for these commands.

### Command Execution Flow
When a game calls `CdControl`, it eventually triggers `CD_cw` to interact with the virtual drive state.

```mermaid
graph TD
    subgraph "libcd API Space"
        A["CdControl(com, param, result)"] --> B["cd_cw (internal)"]
    end

    subgraph "libcd Implementation"
        B --> C{"CD_cw (dispatcher)"}
        C --> D["CdlSetloc"]
        C --> E["CdlPlay"]
        C --> F["CdlReadN"]
        C --> G["CdlSetfilter"]
    end

    subgraph "Virtual Drive State"
        D --> H["CD_pos (BCD)"]
        E --> I["CD_status = CdlStatPlay"]
        F --> J["CD_status = CdlStatRead"]
    end
```

### Key Controller Commands
*   **`CdlSetloc`**: Sets the target seek position [psyz/include/libcd.h:34]().
*   **`CdlSetfilter`**: Configures the ADPCM filter for XA streaming, selecting specific file/channel IDs [psyz/include/libcd.h:50](), [psyz/include/libcd.h:198-202]().
*   **`CdlGetTN`**: Returns the first and last track numbers from the virtual TOC [psyz/include/libcd.h:83]().
*   **`CdlGetTD`**: Obtains the TOC entry (start time) for a specific track [psyz/include/libcd.h:94]().

**Sources:** [psyz/src/psyz/libcd.c:54-71](), [decomp/src/libcd/sys.c:100-124](), [psyz/include/libcd.h:32-102]()

---

## Audio Pipeline & Resampling

The CD subsystem provides audio data to the SPU via two main paths: CD-DA (Redbook Audio) and XA-ADPCM.

### Resampling and Interpolation
The PlayStation CD-ROM drive operates at 37,800Hz for ADPCM, while the system output is 44,100Hz. PSY-Z performs resampling to ensure pitch accuracy.

*   **Hermite Interpolation**: Used to upsample audio from 37.8kHz to 44.1kHz.
*   **Performance Optimization**: The `enable_passthrough` flag is set in `CHNGATV` if the CD volume is at its default (127/128), bypassing complex mixing logic for performance on weak targets [psyz/src/psyz/libcd.c:99-118]().

### Volume Control (CdlATV)
Volume is controlled via a 4x4 matrix mapping CD Left/Right channels to SPU Left/Right channels, allowing for mono mixing or channel swapping.
*   **`CdContext`**: Stores the volume matrix (`cd_src_l_dst_l`, etc.) and ADPCM status [psyz/src/psyz/libcd.c:37-47]().
*   **`ADPMUTE`**: Handles muting the ADPCM stream [psyz/src/psyz/libcd.c:93-96]().

**Sources:** [psyz/src/psyz/libcd.c:37-47](), [psyz/src/psyz/libcd.c:93-126](), [psyz/include/libcd.h:185-190]()

---

## ISO9660 Filesystem Layer

PSY-Z includes a decompiled implementation of the PS1's low-level ISO9660 parser, allowing the emulator to browse the virtual CD's directory structure.

### Data Structures
*   **`IsoPVD`**: Primary Volume Descriptor, located at LBA 0x10, containing the Path Table location [decomp/src/libcd/iso9660.c:17-23]().
*   **`CdlFILE`**: Structure returned by `CdSearchFile`, containing the file's LBA, size, and name [psyz/include/libcd.h:219-223]().

### File Search Lifecycle
1.  **`CD_newmedia`**: Triggered when a new disc is detected (`CD_nopen` change). It reads the PVD and caches the Path Table [decomp/src/libcd/iso9660.c:128-186]().
2.  **`CdSearchFile`**: Traverses the directory hierarchy using a recursive-style loop (limited by `CdlMAXLEVEL`) to find a file by its absolute path (e.g., `\\DATA\\STAGE1.BIN`) [decomp/src/libcd/iso9660.c:40-122]().
3.  **`CD_cachefile`**: Loads directory extents into a local cache (`file_`) to speed up subsequent searches within the same folder [decomp/src/libcd/iso9660.c:205-256]().

**Sources:** [decomp/src/libcd/iso9660.c:9-32](), [decomp/src/libcd/iso9660.c:40-122](), [decomp/src/libcd/iso9660.c:128-186]()

---

## Thread Safety and Integration

Because CD audio is processed in the audio callback thread while commands are issued from the main game thread, synchronization is critical.

*   **`Psyz_AudioLock`**: Used to wrap modifications to the `CdContext` and audio buffers, preventing race conditions between the `CD_cw` processor and the SPU mixer.
*   **`SpuIsTransferCompleted`**: A shim that allows the CD-ROM subsystem to check if DMA transfers to SPU RAM have finished [decomp/src/libspu/s_itc.c:4-10]().
*   **`CD_nopen`**: A global counter incremented whenever the "virtual tray" is opened or the disc is changed, used to invalidate ISO9660 caches [decomp/src/libcd/iso9660.c:48-53]().

```mermaid
graph LR
    subgraph "Main Thread"
        GT["Game Logic"] --> CC["CdControl"]
        CC --> CW["CD_cw"]
        CW --> AL["Psyz_AudioLock"]
    end

    subgraph "Audio Thread"
        AC["Audio Callback"] --> MX["Mixer"]
        MX --> CX["CdContext (Volume/XA)"]
        CX -.-> AL
    end

    subgraph "Data Storage"
        CW --> TR["g_tracks"]
        TR --> BIN[".bin file access"]
    end
```

**Sources:** [psyz/src/psyz/libcd.c:88](), [decomp/src/libspu/s_itc.c:4-32](), [decomp/src/libcd/iso9660.c:48-53]()

---

