<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/agent-desktop · page 4 Platform Adapters · fetched 2026-11-19 -->

# Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/core/src/adapter/observation.rs](crates/core/src/adapter/observation.rs)
- [skills/agent-desktop-ffi/SKILL.md](skills/agent-desktop-ffi/SKILL.md)
- [skills/agent-desktop-linux/SKILL.md](skills/agent-desktop-linux/SKILL.md)
- [skills/agent-desktop-macos/SKILL.md](skills/agent-desktop-macos/SKILL.md)
- [skills/agent-desktop-windows/SKILL.md](skills/agent-desktop-windows/SKILL.md)
- [skills/agent-desktop/SKILL.md](skills/agent-desktop/SKILL.md)

</details>



The `PlatformAdapter` abstraction provides the foundational interface through which `agent-desktop-core` interacts with underlying operating system accessibility layers. By defining unified traits for observation, interaction, and system control, the core engine remains platform-agnostic while delegating OS-specific API calls to specialized implementations for macOS AX, Windows UIA, and Linux AT-SPI. 

Sources: [crates/core/src/adapter/observation.rs:30-195]()

Title: "PlatformAdapter Abstraction Architecture"
```mermaid
graph TD
  Core[""AgentDesktopCoreEngine""] --> Adapter[""PlatformAdapterTrait""]
  Adapter --> ObsOps[""ObservationOps (crates/core/src/adapter/observation.rs)""]
  ObsOps --> Mac[""macOS AX Implementation""]
  ObsOps --> Win[""Windows UIA Implementation""]
  ObsOps --> Lin[""Linux AT-SPI Implementation""]
```
Sources: [crates/core/src/adapter/observation.rs:30-45]()

## 4.1. macOS Adapter

The macOS adapter interfaces with the macOS Accessibility (AX) framework. It handles AX tree reading, element role mapping, semantic and physical action dispatch, key sequence dispatch, and permission validation via TCC (Transparency, Consent, and Control). It also integrates native screen capture, clipboard helpers, and process state tracking.

Because this is a parent page, high-level boundaries are maintained here. For detailed exploration of AX tree structures, TCC flows, cursor overlays, and notification handling, refer to the following child sections:
- [macOS Adapter](#4.1)
- [macOS Cursor Overlay](#4.1.1)
- [macOS Notifications](#4.1.2)

Sources: [skills/agent-desktop-macos/SKILL.md:1-58]()

## 4.2. Windows Adapter

The Windows adapter leverages Microsoft UI Automation (UIA) to inspect window hierarchies, manage scroll ladders, synthesize keyboard and text inputs, and launch target processes. It manages restricted desktop boundaries, minimized window constraints, and UIPI (User Interface Privilege Isolation) execution limits.

For full implementation details on Windows shell surfaces, start menus, taskbars, and UIA constraints, see:
- [Windows Adapter](#4.2)
- [Windows Shell Surfaces and Cursor Overlay](#4.2.1)

Sources: [skills/agent-desktop-windows/SKILL.md:1-102]()

## 4.3. Linux Adapter

The Linux adapter communicates via D-Bus with the AT-SPI (Assistive Technology Service Provider Interface) registry. It traverses accessibility trees across X11 and Wayland display servers, performs process scanning, handles app launches, and interfaces with the system clipboard alongside GNOME Shell specific quirks.

For deep technical details regarding AT-SPI tree traversal and process scanning, see:
- [Linux Adapter](#4.3)

Sources: [skills/agent-desktop-linux/SKILL.md:1-79]()

Title: "Cross-Platform Command Dispatch Routing"
```mermaid
graph TD
  UserCmd[""User Command Execution Request""] --> CoreDispatch[""Core Dispatch Engine""]
  CoreDispatch --> Resolve[""resolve_element_strict (crates/core/src/adapter/observation.rs)""]
  Resolve --> MacAX[""macOS AX Implementation""]
  Resolve --> WinUIA[""Windows UIA Implementation""]
  Resolve --> LinATSPI[""Linux AT-SPI Implementation""]
```
Sources: [crates/core/src/adapter/observation.rs:130-136]()

---

