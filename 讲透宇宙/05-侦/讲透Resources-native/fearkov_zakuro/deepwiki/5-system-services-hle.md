<!-- source: DeepWiki mcp.deepwiki.com · repo fearkov/zakuro · page 5 System Services (HLE) · fetched 2026-11-16 -->

# System Services (HLE)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/zakuro-core/src/services/apt.rs](crates/zakuro-core/src/services/apt.rs)
- [crates/zakuro-core/src/services/mod.rs](crates/zakuro-core/src/services/mod.rs)
- [crates/zakuro-core/src/services/nfc.rs](crates/zakuro-core/src/services/nfc.rs)
- [crates/zakuro-core/src/services/srv.rs](crates/zakuro-core/src/services/srv.rs)

</details>



The `services/` module in `zakuro-core` implements High-Level Emulation (HLE) for Nintendo 3DS operating system services (modules). Guest software interacts with these services via IPC (Inter-Process Communication) synchronous requests (`svcSendSyncRequest`), requesting port connections and passing serialized command buffers through Thread Local Storage (TLS) [crates/zakuro-core/src/services/mod.rs:35-92]().

---

## Service Registry and Dispatcher

The entry point for all service requests is `handle_request`, which inspects the active thread's TLS command buffer via `CommandBuffer` and dispatches requests based on the target port or service name [crates/zakuro-core/src/services/mod.rs:88-124](). The `srv:` service (`srv::handle`) acts as the central service directory, allowing titles to register clients, enable notification semaphores, and resolve named service handles via `GetServiceHandle` [crates/zakuro-core/src/services/srv.rs:16-91]().

```mermaid
graph TD
    A["GuestThread"] -->|svcSendSyncRequest| B["handle_request (crates/zakuro-core/src/services/mod.rs:88)"]
    B -->|srv:, srv:pm| C["srv::handle (crates/zakuro-core/src/services/srv.rs:16)"]
    B -->|APT:U, APT:A, APT:S| D["apt::handle (crates/zakuro-core/src/services/apt.rs:143)"]
    B -->|gsp::Gpu| E["gsp::handle"]
    B -->|fs:USER| F["fs::handle"]
    B -->|nfc:u| G["nfc::handle (crates/zakuro-core/src/services/nfc.rs:24)"]
```
*Sources: [crates/zakuro-core/src/services/mod.rs:33-133](), [crates/zakuro-core/src/services/srv.rs:16-91](), [crates/zakuro-core/src/services/apt.rs:143-171](), [crates/zakuro-core/src/services/nfc.rs:24-72]()*

---

## State Persistence and Fallback Handling

State that outlives individual IPC requests is aggregated inside the `ServiceState` struct, maintaining independent subsystems such as `srv`, `apt`, `gsp`, `hid`, `fs`, `dsp`, and others [crates/zakuro-core/src/services/mod.rs:64-85](). 

If an incoming command does not match any implemented handler, `handle_request` splits behavior: network-oriented services (such as wireless communication or friend services) receive explicit offline error codes (`NOT_CONNECTED` or `UDS_WIRELESS_OFF`), while other unrecognized service commands default to `unimplemented`, logging warnings and returning a success header with zeroed payload words [crates/zakuro-core/src/services/mod.rs:126-201]().

```mermaid
graph TD
    A["CommandBuffer"] --> B{"Handled by module?"}
    B -->|Yes| C["Execute Service Handler"]
    B -->|No| D{"is_network_service?"}
    D -->|Yes| E["offline() -> Return Error Code"]
    D -->|No| F["unimplemented() -> Return Success & Zeroes"]
```
*Sources: [crates/zakuro-core/src/services/mod.rs:126-201]()*

---

## Child Pages & Detailed Subsystems

For granular technical details regarding individual service categories, refer to the child pages:

- **Graphics & Applet Services (GSP, APT, Y2R)** — See [Graphics & Applet Services (GSP, APT, Y2R)](#5.1) for details on `gsp.rs` shared memory and thread interrupts, `apt.rs` applet lifecycle management, and `y2r.rs` hardware colour conversion.
- **Audio Services (DSP)** — See [Audio Services (DSP)](#5.2) for details on `dsp.rs` pipes, voice mixing, AAC decoding (`dsp_aac.rs`), and host audio output integration.
- **Input Services (HID, IR, Camera, Mii, Keyboard)** — See [Input Services (HID, IR, Camera, Mii, Keyboard)](#5.3) for details on `hid.rs` pad/touch shared memory, infrared routines (`ir.rs`, `ir_rst.rs`), `cam.rs` host camera mapping, mii selector, and software keyboard applet (`keyboard.rs`).
- **Filesystem & Archive Services** — See [Filesystem & Archive Services](#5.4) for details on `fs.rs` archives, save data management, system archives, host archives, shared font generation (`shared_font.rs`), and configuration (`cfg.rs`).
- **Networking & Multiplayer Services** — See [Networking & Multiplayer Services](#5.5) for details on `uds.rs` local wireless, Download Play (`dlp.rs`), room server connections, friend module (`frd.rs`), SpotPass/Boss (`boss.rs`), CECD, and NFC (`nfc.rs`).

---

