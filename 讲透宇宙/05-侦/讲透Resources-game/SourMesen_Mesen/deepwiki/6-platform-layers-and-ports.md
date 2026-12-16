<!-- source: DeepWiki mcp.deepwiki.com · repo SourMesen/Mesen · page 6 Platform Layers and Ports · fetched 2026-11-16 -->

# Platform Layers and Ports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/BaseSoundManager.cpp](Core/BaseSoundManager.cpp)
- [Core/BaseSoundManager.h](Core/BaseSoundManager.h)
- [Core/KeyManager.cpp](Core/KeyManager.cpp)
- [Core/KeyManager.h](Core/KeyManager.h)
- [Core/MMC1.h](Core/MMC1.h)
- [Core/MMC1_105.h](Core/MMC1_105.h)
- [Core/Sunsoft4.h](Core/Sunsoft4.h)
- [Libretro/LibretroKeyManager.h](Libretro/LibretroKeyManager.h)
- [Libretro/LibretroRenderer.h](Libretro/LibretroRenderer.h)
- [Libretro/LibretroSoundManager.h](Libretro/LibretroSoundManager.h)
- [Libretro/libretro.cpp](Libretro/libretro.cpp)
- [Libretro/stdafx.cpp](Libretro/stdafx.cpp)
- [Libretro/stdafx.h](Libretro/stdafx.h)
- [Linux/LinuxKeyManager.cpp](Linux/LinuxKeyManager.cpp)
- [Linux/LinuxKeyManager.h](Linux/LinuxKeyManager.h)
- [Linux/SdlRenderer.cpp](Linux/SdlRenderer.cpp)
- [Linux/SdlRenderer.h](Linux/SdlRenderer.h)
- [Linux/SdlSoundManager.cpp](Linux/SdlSoundManager.cpp)
- [Linux/SdlSoundManager.h](Linux/SdlSoundManager.h)
- [Mesen.sln](Mesen.sln)
- [Windows/Renderer.cpp](Windows/Renderer.cpp)
- [Windows/Renderer.h](Windows/Renderer.h)

</details>



This page provides an overview of Mesen's platform abstraction layers and alternate frontends. Mesen separates its core emulation logic from platform-specific APIs, allowing it to target Windows natively, Linux via SDL2, and cross-platform generic environments via a Libretro core.

---

## 6.1 Windows Platform Layer

The Windows platform layer provides native integration with Windows APIs, utilizing Direct3D 11 for hardware-accelerated video rendering via the `Renderer` class [Windows/Renderer.h:21-25](), DirectSound for low-latency audio mixing, and DirectInput/XInput for keyboard, mouse, and gamepad management. It also integrates DirectXTK for rendering UI overlays and fonts [Windows/Renderer.cpp:3-4]().

For deep technical details, see [Windows Platform Layer](#6.1).

Sources: `Windows/Renderer.h`, `Windows/Renderer.cpp`

---

## 6.2 Linux/SDL Platform Layer

The Linux and cross-platform SDL layer relies on SDL2 to provide windowing, input, and audio services without depending on Windows-specific libraries. The `SdlRenderer` handles SDL texture updates and rendering [Linux/SdlRenderer.h:26-27](), `SdlSoundManager` manages audio callbacks [Linux/SdlSoundManager.cpp:7-14](), and `LinuxKeyManager` processes keyboard events alongside `libevdev` integration for gamepads [Linux/LinuxKeyManager.h:18-19]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    SDLApp[""SdlRenderer""] -->|Implements| IRend[""IRenderingDevice""]
    SDLSnd[""SdlSoundManager""] -->|Implements| IAud[""IAudioDevice""]
    LinuxKey[""LinuxKeyManager""] -->|Implements| IKey[""IKeyManager""]
    
    IRend --> CoreConsole[""Console""]
    IAud --> CoreConsole
    IKey --> CoreConsole
```
*Diagram: Linux/SDL platform subsystem interacting with the emulation core.*

For deep technical details, see [Linux/SDL Platform Layer](#6.2).

Sources: `Linux/SdlRenderer.h`, `Linux/SdlRenderer.cpp`, `Linux/SdlSoundManager.cpp`, `Linux/LinuxKeyManager.h`

---

## 6.3 Libretro Core

The Libretro port exposes Mesen as a dynamic library compliant with the Libretro API (`libretro.h`), allowing it to run inside frontends like RetroArch. The entry point is defined in `libretro.cpp`, which manages the core lifetime, configuration variables, and embedded game database (`MesenDB.inc`) [Libretro/libretro.cpp:9-54](). It coordinates specialized managers such as `LibretroRenderer`, `LibretroSoundManager`, and `LibretroKeyManager` to bridge Libretro callbacks with Mesen's core `Console` instance [Libretro/libretro.cpp:56-60]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    LibretroAPI[""libretro.cpp""] -->|Initializes| Cons[""std::shared_ptr<Console>""]
    LibretroAPI -->|Owns| Rend[""std::unique_ptr<LibretroRenderer>""]
    LibretroAPI -->|Owns| Snd[""std::unique_ptr<LibretroSoundManager>""]
    LibretroAPI -->|Owns| Key[""std::unique_ptr<LibretroKeyManager>""]
    
    Rend -->|Updates Frame| VidRend[""VideoRenderer""]
    Snd -->|Plays Buffer| SndMix[""SoundMixer""]
    Key -->|Polls Inputs| CtrlMan[""ControlManager""]
```
*Diagram: Libretro integration mapping Libretro entry points to core subsystems.*

For deep technical details, see [Libretro Core](#6.3).

Sources: `Libretro/libretro.cpp`, `Libretro/LibretroRenderer.h`, `Libretro/LibretroSoundManager.h`

---

