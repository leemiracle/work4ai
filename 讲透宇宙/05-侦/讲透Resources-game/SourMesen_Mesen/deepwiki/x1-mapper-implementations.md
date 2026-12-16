<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · extra page Mapper Implementations · fetched 2026-11-16 -->

# Mapper Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/A12Watcher.h](Core/A12Watcher.h)
- [Core/AXROM.h](Core/AXROM.h)
- [Core/BF9096.h](Core/BF9096.h)
- [Core/BF909x.h](Core/BF909x.h)
- [Core/BaseFdsChannel.h](Core/BaseFdsChannel.h)
- [Core/ColorDreams.h](Core/ColorDreams.h)
- [Core/FdsAudio.h](Core/FdsAudio.h)
- [Core/IremG101.h](Core/IremG101.h)
- [Core/JalecoSs88006.h](Core/JalecoSs88006.h)
- [Core/MMC2.h](Core/MMC2.h)
- [Core/MMC3.h](Core/MMC3.h)
- [Core/MMC5.h](Core/MMC5.h)
- [Core/MMC5Audio.h](Core/MMC5Audio.h)
- [Core/Mapper117.h](Core/Mapper117.h)
- [Core/Mapper218.h](Core/Mapper218.h)
- [Core/Mapper222.h](Core/Mapper222.h)
- [Core/Mapper35.h](Core/Mapper35.h)
- [Core/ModChannel.h](Core/ModChannel.h)
- [Core/Namco108_95.h](Core/Namco108_95.h)
- [Core/Namco163.h](Core/Namco163.h)
- [Core/Namco163Audio.h](Core/Namco163Audio.h)
- [Core/Rambo1.h](Core/Rambo1.h)
- [Core/Rambo1_158.h](Core/Rambo1_158.h)
- [Core/Snapshotable.cpp](Core/Snapshotable.cpp)
- [Core/Snapshotable.h](Core/Snapshotable.h)
- [Core/TaitoX1005.h](Core/TaitoX1005.h)
- [Core/TaitoX1017.h](Core/TaitoX1017.h)
- [Core/TxSRom.h](Core/TxSRom.h)
- [Core/UNROM.h](Core/UNROM.h)
- [Core/VRC2_4.h](Core/VRC2_4.h)
- [Core/VRC6.h](Core/VRC6.h)
- [Core/VRC7.h](Core/VRC7.h)
- [Core/Vrc6Pulse.h](Core/Vrc6Pulse.h)
- [Core/Vrc6Saw.h](Core/Vrc6Saw.h)
- [Core/Vrc7Audio.h](Core/Vrc7Audio.h)
- [Core/VrcIrq.h](Core/VrcIrq.h)

</details>



## Purpose and Scope

The `Core` component of Mesen implements concrete cartridge mappers by extending base banking and memory routing architectures. Mappers handle custom address translation for PRG ROM/RAM and CHR ROM/RAM, control screen mirroring configurations, process bus conflicts, and manage specialized hardware features such as scanline IRQ counters and expansion audio chips. All concrete mapper instances inherit serialization capabilities through `Snapshotable` (`[Core/Snapshotable.h:38-237]()`) to support rewind and save states.

```mermaid
graph TD
    BaseMapper["BaseMapper"] --> MMC3["MMC3 (Core/MMC3.h)"]
    BaseMapper --> MMC5["MMC5 (Core/MMC5.h)"]
    BaseMapper --> VRC2_4["VRC2_4 (Core/VRC2_4.h)"]
    BaseMapper --> Namco163["Namco163 (Core/Namco163.h)"]
    BaseMapper --> AXROM["AXROM (Core/AXROM.h)"]
    BaseMapper --> ColorDreams["ColorDreams (Core/ColorDreams.h)"]
    MMC3 --> A12Watcher["A12Watcher (Core/A12Watcher.h)"]
    MMC5 --> MMC5Audio["MMC5Audio (Core/MMC5.h)"]
    Namco163 --> NamcoAudio["Namco163Audio (Core/Namco163.h)"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Concrete Mapper Class Hierarchy and Code Entity Map.*

Sources: `[Core/Snapshotable.h:38-237]`, `[Core/MMC3.h:9-228]`, `[Core/MMC5.h:8-209]`, `[Core/VRC2_4.h:21-316]`, `[Core/Namco163.h:16-277]`, `[Core/AXROM.h:5-24]`, `[Core/ColorDreams.h:5-28]`, `[Core/A12Watcher.h:14-54]()`

---

## Advanced Memory Mappers: MMC3 and MMC5

The Nintendo Memory Management Controller 3 (`MMC3`) and Controller 5 (`MMC5`) represent complex, highly configurable cartridge architectures used by many licensed titles.

### MMC3 Implementation

`MMC3` (defined in `[Core/MMC3.h:9-228]()`) handles bank switching via register selections controlled by `_currentRegister` (`[Core/MMC3.h:24-24]()`). It manages PRG banking modes (`_prgMode`, `[Core/MMC3.h:44-44]`) and CHR banking modes (`_chrMode`, `[Core/MMC3.h:45-45]()`), supporting both 8KB PRG chunks and 1KB/2KB CHR segments. 
* **WRAM Management**: Evaluates work RAM protection bits and status flags through `CanWorkRamWrite()` (`[Core/MMC3.h:141-144]()`) and `UpdateState()` (`[Core/MMC3.h:146-184]()`).
* **IRQ Counter**: Employs an internal scanline counter driven by PPU address line 12 transitions via `A12Watcher` (`[Core/MMC3.h:29-29]()`).

### MMC5 Implementation

`MMC5` (`[Core/MMC5.h:8-209]`) is a multi-purpose architecture providing extended RAM (`ExRamSize`, `[Core/MMC3.h:11-11]()`), split-screen video rendering (`_verticalSplitEnabled`, `[Core/MMC5.h:25-25]()`), and an integrated expansion audio core (`MMC5Audio`, `[Core/MMC5.h:16-16]()`). 
* **PRG Bank Resolution**: `GetCpuBankInfo()` (`[Core/MMC5.h:75-127]()`) and `UpdatePrgBanks()` (`[Core/MMC5.h:129-175]()`) map up to 5 independent PRG segments across memory windows based on `_prgMode` (`[Core/MMC5.h:47-47]()`).
* **CHR Bank Selection**: Handles complex 8x8 and 8x16 sprite fetches by evaluating `UpdateChrBanks()` (`[Core/MMC5.h:187-209]()`) depending on whether the PPU is inside an active frame.

Sources: `[Core/MMC3.h:9-228]`, `[Core/MMC5.h:8-209]()`

---

## Konami VRC Family (VRC2 and VRC4)

Konami's VRC (Virtual Rom Controller) chips are handled via the unified `VRC2_4` class (`[Core/VRC2_4.h:21-316]()`). 

### Variant Detection and Translation

`DetectVariant()` (`[Core/VRC2_4.h:37-78]`) inspects the mapper ID and submapper ID to configure behavior for variants including `VRC2a`, `VRC2b`, `VRC2c`, `VRC4a`, `VRC4b`, `VRC4c`, `VRC4d`, `VRC4e`, and `VRC4_27` (`[Core/VRC2_4.h:6-19]()`).
* **Address Translation**: `TranslateAddress()` (`[Core/VRC2_4.h:201-236]()`) resolves complex bus line routing variations where different hardware board revisions scramble address lines A0 through A3 (or higher).
* **IRQ Integration**: VRC4 variants instantiate a `VrcIrq` controller (`[Core/VRC2_4.h:24-24]`, `[Core/VRC2_4.h:87-87]()`) that clocks per CPU cycle (`[Core/VRC2_4.h:110-116]()`).

Sources: `[Core/VRC2_4.h:21-316]()`

---

## Namco Expansion Mappers

Namco mappers, primarily Namco 163 (`NamcoVariant::Namco163`), Namco 175, and Namco 340 (`[Core/Namco163.h:8-14]()`), are implemented in `Namco163` (`[Core/Namco163.h:16-277]()`).

### Namco 163 Architecture

* **Variant Auto-Detection**: `SetVariant()` (`[Core/Namco163.h:29-36]`) dynamically switches chip logic if board heuristics or database overrides (`[Core/Namco163.h:67-76]()`) confirm hardware types.
* **Save RAM and Audio RAM Mapping**: `UpdateSaveRamAccess()` (`[Core/Namco163.h:38-52]`) configures battery-backed RAM permissions alongside internal audio wavetable RAM (`Namco163Audio::AudioRamSize`).
* **Audio Processing**: `ProcessCpuClock()` (`[Core/Namco163.h:136-148]`) ticks both the internal 15-bit external IRQ counter (`[Core/Namco163.h:138-143]()`) and the multi-channel wavetable sound generator (`_audio->Clock()`, `[Core/Namco163.h:146-146]()`).

Sources: `[Core/Namco163.h:16-277]()`

---

## Discrete and Simple Mappers

Simpler discrete logic boards such as `AXROM` (`[Core/AXROM.h:5-24]()`) and `ColorDreams` (`[Core/ColorDreams.h:5-28]()`) manage fixed bank configurations.

* **AXROM (`Mapper 7`)**: Manages 32KB PRG bank switching via `WriteRegister()` (`[Core/AXROM.h:19-24]`) alongside single-screen mirroring selection (`MirroringType::ScreenAOnly` or `ScreenBOnly`), and respects bus conflicts when submapper 2 is specified (`[Core/AXROM.h:17-17]()`).
* **ColorDreams (`Mapper 11` / `144`)**: Maps 32KB PRG blocks and 8KB CHR blocks using bits 0–3 and 4–7 respectively (`[Core/ColorDreams.h:26-27]()`), implementing bus conflict resolution where low-order ROM bits take precedence (`[Core/ColorDreams.h:20-23]()`).

Sources: `[Core/AXROM.h:5-24]`, `[Core/ColorDreams.h:5-28]()`

---

## Interrupt Watchers and Synchronization (`A12Watcher`)

Advanced mappers like `MMC3` and `Rambo1` rely on PPU address line monitoring to trigger scanline-based IRQs reliably without software polling overhead.

```mermaid
sequenceDiagram
    participant PPU as PPU Rendering Loop
    participant Mapper as Rambo1 / MMC3 Mapper
    participant A12 as A12Watcher
    participant CPU as CPU & IRQ Line

    PPU->>Mapper: NotifyVRAMAddressChange(addr)
    Mapper->>A12: UpdateVramAddress<30>(addr, frameCycle)
    alt A12 Rising Edge detected after delay
        A12-->>Mapper: A12StateChange::Rise
        Mapper->>Mapper: ClockIrqCounter()
        alt Counter reaches zero & IRQ enabled
            Mapper->>CPU: SetIrqSource(IRQSource::External)
        end
    end
```
*Figure 2: A12 Watcher IRQ Generation Data Flow.*

### A12Watcher Implementation

`A12Watcher` (`[Core/A12Watcher.h:14-54]()`) tracks transitions on PPU address bit 12 (`addr & 0x1000`) to detect CHR ROM/RAM fetches corresponding to background and sprite tile line rendering. 
* `UpdateVramAddress()` (`[Core/A12Watcher.h:27-54]`) filters out rapid toggles using configurable delay thresholds (`minDelay`) to prevent spurious clock triggers.
* Mappers such as `Rambo1` (`[Core/Rambo1.h:7-164]()`) consume these state changes (`[Core/Rambo1.h:157-164]()`) to decrement their internal counters (`ClockIrqCounter()`, `[Core/Rambo1.h:62-81]()`) and assert external interrupts (`[Core/Rambo1.h:49-50]()`).

Sources: `[Core/A12Watcher.h:14-54]`, `[Core/Rambo1.h:7-164]()`

---

