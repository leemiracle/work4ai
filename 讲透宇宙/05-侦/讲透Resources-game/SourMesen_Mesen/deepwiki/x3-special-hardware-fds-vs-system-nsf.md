<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · extra page Special Hardware: FDS, VS System, NSF · fetched 2026-11-16 -->

# Special Hardware: FDS, VS System, NSF

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/ControlManager.cpp](Core/ControlManager.cpp)
- [Core/ControlManager.h](Core/ControlManager.h)
- [Core/FDS.cpp](Core/FDS.cpp)
- [Core/FDS.h](Core/FDS.h)
- [Core/FdsSystemActionManager.h](Core/FdsSystemActionManager.h)
- [Core/NsfMapper.cpp](Core/NsfMapper.cpp)
- [Core/NsfMapper.h](Core/NsfMapper.h)
- [Core/SystemActionManager.h](Core/SystemActionManager.h)
- [Core/VsControlManager.cpp](Core/VsControlManager.cpp)
- [Core/VsControlManager.h](Core/VsControlManager.h)
- [Core/VsSystem.h](Core/VsSystem.h)
- [Core/VsSystemActionManager.h](Core/VsSystemActionManager.h)
- [GUI.NET/Config/GameDipswitchDefinition.cs](GUI.NET/Config/GameDipswitchDefinition.cs)
- [GUI.NET/Controls/ctrlNsfPlayer.Designer.cs](GUI.NET/Controls/ctrlNsfPlayer.Designer.cs)
- [GUI.NET/Controls/ctrlNsfPlayer.cs](GUI.NET/Controls/ctrlNsfPlayer.cs)
- [GUI.NET/Controls/ctrlNsfPlayer.resx](GUI.NET/Controls/ctrlNsfPlayer.resx)
- [GUI.NET/Dependencies/DipswitchDefinitions.xml](GUI.NET/Dependencies/DipswitchDefinitions.xml)
- [GUI.NET/Forms/Config/frmGameConfig.cs](GUI.NET/Forms/Config/frmGameConfig.cs)
- [Libretro/LibretroMessageManager.h](Libretro/LibretroMessageManager.h)

</details>



## Purpose and Scope
This document details the internal architecture and implementation of special hardware emulation subsystems within Mesen, specifically covering the Famicom Disk System (FDS), the Nintendo VS System arcade architecture (mappers and control managers), and the NSF (NES Sound Format) music player mapper alongside its C# frontend controller.

---

## 1. Famicom Disk System (FDS) Implementation
The Famicom Disk System is implemented via the `FDS` class [Core/FDS.h:12-126] inheriting from `BaseMapper`. It simulates the FDS BIOS ROM, Work RAM, disk drive mechanics, and custom disk-side storage formatting.

### Memory Mapping and Initialization
Upon initialization (`FDS::InitMapper`) [Core/FDS.cpp:11-23], the mapper configures the memory layout:
- **BIOS ROM**: Mapped to `0xE000-0xFFFF` (`PrgMemoryType::PrgRom`) [Core/FDS.cpp:16].
- **Work RAM**: Mapped to `0x6000-0xDFFF` (`PrgMemoryType::WorkRam`, read-write) [Core/FDS.cpp:19].
- **CHR RAM**: 8KB of CHR RAM is allocated (`SelectCHRPage(0, 0)`) [Core/FDS.cpp:21-22].

### Disk Loading, IPS Patching, and Battery Save
Disk images are loaded via `FdsLoader` (`Core/FdsLoader.h`) and managed inside `FDS::InitMapper(RomData &romData)` [Core/FDS.cpp:25-39]. Save data (modified disk sectors) is serialized as an IPS patch through `FDS::CreateIpsPatch()` [Core/FDS.cpp:55-61] and persisted via `BatteryManager` (`Core/FDS.cpp:63-70`).

```mermaid
graph TD
    A["RomData"] -->|"_fdsRawData"| B[FdsLoader]
    B -->|LoadDiskData| C["_fdsDiskSides / _fdsDiskHeaders"]
    D["BatteryManager"] -->|LoadBattery .ips| E[IpsPatcher::PatchBuffer]
    E -->|Patched Data| B
    F["FDS::SaveBattery"] -->|CreateIpsPatch| G[IpsPatcher::CreatePatch]
    G -->|IPS Buffer| D
```
*Sources: [Core/FDS.cpp:11-70]*, [Core/FDS.h:12-126]*

### Auto-Insert and System Action Management
The FDS subsystem includes automated disk-side detection at specific BIOS entry points (`FDS::ReadRAM` intercepting `0xE445`) [Core/FDS.cpp:125-178] and frame-based fast-forwarding during disk loading (`FDS::ProcessAutoDiskInsert`) [Core/FDS.cpp:183-213]. 

User actions such as disk ejection, side insertion, and side switching are orchestrated by `FdsSystemActionManager` [Core/FdsSystemActionManager.h:7-145], which extends `SystemActionManager` [Core/FdsSystemActionManager.h:3-34].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      FDS_Mapper["FDS (Core/FDS.cpp)"]
      ActionMgr["FdsSystemActionManager (Core/FdsSystemActionManager.h)"]
      DiskLoader["FdsLoader"]
      Battery["BatteryManager"]
    end
    ActionMgr -->|"InsertDisk(diskNumber)"| FDS_Mapper
    FDS_Mapper -->|"LoadDiskData"| DiskLoader
    FDS_Mapper -->|"SaveBattery"| Battery
```
*Sources: [Core/FDS.cpp:125-213]*, [Core/FdsSystemActionManager.h:7-145]*

---

## 2. Nintendo VS System Control Manager and Mapper
The Nintendo VS System runs arcade hardware variants that feature dual CPUs, custom protection chips, coin insertion counters, and configurable DIP switches.

### VsSystem Mapper Architecture
The `VsSystem` class [Core/VsSystem.h:6-113] manages mapper 99 and dual-system memory routing. It differentiates between Master and Slave CPUs, dynamically assigning PRG and CHR banks (`VsSystem::InitMapper`) [Core/VsSystem.h:16-63]. 

For dual-system configurations (`VsSystem::UpdateMemoryAccess`), shared RAM regions at `0x6000-0x7FFF` are toggled between read-write and no-access based on the `slaveMasterBit` state [Core/VsSystem.h:95-112].

### VsControlManager and Protection Handling
`VsControlManager` [Core/VsControlManager.h:14-70] extends `ControlManager` to handle arcade-specific inputs, coin inputs, and hardware protection algorithms [Core/VsControlManager.cpp:109-156]:
- **DIP Switches**: Read through `0x4016` and `0x4017` bit fields depending on the console master/slave state [Core/VsControlManager.cpp:110-137].
- **Protection Chips**: Implements lookup tables and auto-incrementing protection counters for games such as *TKO Boxing*, *RBI Baseball*, and *Super Xevious* (`VsControlManager::ReadRAM`) [Core/VsControlManager.h:24-44, Core/VsControlManager.cpp:139-155].
- **Controller Remapping**: Swaps controllers or A/B buttons according to `GameInputType` definitions (`VsControlManager::RemapControllerButtons`) [Core/VsControlManager.cpp:55-90].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      VS_Mapper["VsSystem (Core/VsSystem.h)"]
      VS_Ctrl["VsControlManager (Core/VsControlManager.cpp)"]
      Base_Ctrl["ControlManager (Core/ControlManager.h)"]
    end
    VS_Ctrl -->|"Inherits"| Base_Ctrl
    VS_Mapper -->|"Updates Memory Access"| VS_Ctrl
    VS_Ctrl -->|"Reads DIP Switches & Protection Data"| VS_Mapper
```
*Sources: [Core/VsSystem.h:6-113]*, [Core/VsControlManager.h:14-70]*, [Core/VsControlManager.cpp:109-196]*

---

## 3. NSF (NES Sound Format) Player and Mapper
The NSF subsystem allows Mesen to function as an NSF music player, combining a specialized execution mapper with a dedicated WinForms user interface frontend.

### NsfMapper Implementation
`NsfMapper` [Core/NsfMapper.h:18-128] inherits from `BaseMapper` and embeds a custom Quietust NSF BIOS (`_nsfBios`) mapped at `0x3F00` [Core/NsfMapper.h:70-87, Core/NsfMapper.cpp:31-33]. 
- **Sound Expansion Chips**: Dynamically instantiates and routes expansion audio modules based on the NSF header (`NsfSoundChips`), including `MMC5Audio`, `Vrc6Audio`, `Vrc7Audio`, `FdsAudio`, `Namco163Audio`, and `Sunsoft5bAudio` [Core/NsfMapper.cpp:24-29, 81-110].
- **IRQ & Play Timers**: Clocks frame counters and triggers initialization or play routines using `NsfIrqType` states (`NsfMapper::TriggerIrq`, `NsfMapper::ClockLengthAndFadeCounters`) [Core/NsfMapper.cpp:155-203].
- **Silence Detection & Fade**: Automatically detects track completion after a configurable silence delay and manages fade-out transitions (`SoundMixer::SetFadeRatio`) [Core/NsfMapper.cpp:180-203].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      NSF_Map["NsfMapper (Core/NsfMapper.cpp)"]
      Sound_Mixer["SoundMixer"]
      Chips["Expansion Audio: MMC5Audio, Vrc6Audio, Vrc7Audio, etc."]
    end
    NSF_Map -->|"Routes Audio"| Chips
    Chips -->|"Mixes Output"| Sound_Mixer
    NSF_Map -->|"Silence Detection & Fade Ratio"| Sound_Mixer
```
*Sources: [Core/NsfMapper.h:18-128]*, [Core/NsfMapper.cpp:18-110, 172-203]*

### ctrlNsfPlayer Frontend Controller
The C# graphical interface `ctrlNsfPlayer` [GUI.NET/Controls/ctrlNsfPlayer.cs:15-50] communicates with the emulation core via `InteropEmu` and `NotificationListener` [GUI.NET/Controls/ctrlNsfPlayer.cs:33-50]. 
- Listens to `PpuFrameDone` notifications to update elapsed time, track lengths, active sound chips, and playback states (`ctrlNsfPlayer::UpdateTimeDisplay`) [GUI.NET/Controls/ctrlNsfPlayer.cs:40-47, 154-196].
- Manages user controls for track selection, shuffle/repeat preferences, and volume adjustments [GUI.NET/Controls/ctrlNsfPlayer.cs:108-140, 149-196].

```mermaid
graph TD
    subgraph "Natural Language Space to Code Entity Space"
      GUI_Player["ctrlNsfPlayer (GUI.NET/Controls/ctrlNsfPlayer.cs)"]
      Notif["InteropEmu::NotificationListener"]
      Interop["InteropEmu DLL Bridge"]
      Core_NSF["NsfMapper (Core/NsfMapper.cpp)"]
    end
    GUI_Player -->|"Listens To"| Notif
    Notif -->|"PpuFrameDone Events"| Interop
    Interop -->|"NsfGetFrameCount / NsfGetHeader"| Core_NSF
```
*Sources: [GUI.NET/Controls/ctrlNsfPlayer.cs:15-50, 154-196]*

---

