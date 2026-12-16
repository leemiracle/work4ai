<!-- source: DeepWiki mcp.deepwiki.com · repo Bouni/max-cube-protocol · page 5 Controlling Devices · fetched 2026-11-16 -->

# Controlling Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [S-Message.md](S-Message.md)

</details>



## Purpose and Scope

This page provides a high-level architectural overview of outgoing command messages used to modify device settings, operational modes, and heating schedules within the MAX! ecosystem. The primary mechanism for altering device state is the outgoing `s` command, which is subsequently acknowledged by the Cube via the `S` response message `[S-Message.md:1-5]()`.

As a parent page, this document outlines base string construction, command code categorization, acknowledgment handshakes, and supplementary network operations. For deep technical specifications, bitfield encodings, and byte-level payload maps, refer to the respective child pages.

Sources: `[S-Message.md:1-5]()`

---

## 5.1 s Command Base String and Command Types

The outgoing `s` command transmits structured binary payloads (encoded in Base64) to target devices or groups via the Cube gateway `[S-Message.md:8-12]().` Every `s` command begins with a standardized 6-byte base string containing gateway routing parameters, RF flags, command identifiers, and room assignments `[S-Message.md:18-30]()`.

```mermaid
title "Command Construction and Routing"
graph TD
    ClientApp["ClientApplication"] -->|"Builds Base String"| BaseStr["S-Message.md:18-30"]
    BaseStr -->|"Appends Command Code"| CmdCode["S-Message.md:35-46"]
    CmdCode -->|"Transmits via TCP 62910"| CubeGateway["MAXCubeGateway"]
```
Sources: `[S-Message.md:18-46]()`

Depending on the operational intent, various command codes define the payload structure:
* **`40`**: Temperature and mode settings (auto, manual, vacation, boost) `[S-Message.md:37](), [S-Message.md:61-91]()`.
* **`10`**: Weekly program configuration schedules `[S-Message.md:38](), [S-Message.md:117-158]()`.
* **`11`**: Comfort, Eco, and Maximum temperature definitions `[S-Message.md:39](), [S-Message.md:182-202]()`.
* **`12`**: Valve configuration functions `[S-Message.md:40]()`.
* **`20` / `21`**: Add or remove link partners `[S-Message.md:41-42]()`.
* **`22` / `23`**: Set or remove group RF addresses `[S-Message.md:43-44]()`.
* **`82`**: Enable or disable the physical display of current temperatures `[S-Message.md:45]()`.

For detailed byte layouts, bitwise temperature encodings, and schedule definitions, see [s Command Base String and Command Types](#5.1).

Sources: `[S-Message.md:18-46]()`

---

## 5.2 S Message Acknowledgements and Error Recovery

Upon receiving an `s` command, the Cube processes the transmission and replies with an `S` acknowledgment message `[S-Message.md:3-5]()`. This response provides critical telemetry regarding the gateway's internal state, including the current duty cycle percentage, free memory slot counts for outbound RF commands, and execution result codes. 

When the Cube's command buffer or duty cycle reaches saturation, or when transmissions fail due to RF interference, client implementations must handle error states and initiate recovery routines—such as the reset-then-retry sequence (`r:`)—to ensure reliable command delivery.

```mermaid
title "Command Execution and Acknowledgement Pipeline"
graph TD
    OutCommand["sCommandTransmission"] -->|"Processed by Cube"| CubeState["MAXCubeGateway"]
    CubeState -->|"Returns S Message"| AckResponse["S-Message.md:3-5"]
    AckResponse -->|"Duty Cycle & Buffer Check"| ErrorRecovery["ResetAndRetryHandler"]
```
Sources: `[S-Message.md:3-5]()`

For full decoding structures of the acknowledgment response and error recovery strategies, see [S Message Acknowledgements and Error Recovery](#5.2).

Sources: `[S-Message.md:3-5]()`

---

## 5.3 Wakeup and Encryption Commands

Because many MAX! devices (such as wireless radiator thermostats and wall mounted thermostats) operate in a low-power sleep state to preserve battery life, immediate transmission of `s` commands can fail if the device's radio receiver is inactive. Supplementary control primitives—specifically the `Z/z` wakeup messages—force target devices to listen for pending RF traffic before configuration commands are sent `[S-Message.md:47-48]()`.

Additionally, secure or encrypted payloads rely on specialized protocol exchanges (`E/e` for encryption and `D/d` for decryption) to protect pairing keys and administrative settings over the 868MHz wireless medium.

For command syntax, timing considerations, and cryptographic wrapper specifications, see [Wakeup and Encryption Commands](#5.3).

Sources: `[S-Message.md:47-48]()`

---

