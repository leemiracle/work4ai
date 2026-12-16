<!-- source: DeepWiki mcp.deepwiki.com · repo Bouni/max-cube-protocol · page 6 Device Lifecycle Management · fetched 2026-11-16 -->

# Device Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [N-Message.md](N-Message.md)
- [T-Command.md](T-Command.md)

</details>



The device lifecycle management subsystem handles how MAX! devices are added to, removed from, or reset within the eQ3/ELV MAX! heating network managed by the Cube. This includes initiating and canceling pairing mode, decoding newly discovered hardware profiles, and executing device deletions via network commands.

For deep technical details, see the respective child pages:
- [Pairing New Devices (n / N / x)](#6.1)
- [Deleting and Resetting Devices (t / r / a / A)](#6.2)

---

## 6.1 Pairing New Devices (`n` / `N` / `x`)

Pairing allows new physical radiator thermostats, wall thermostats, or window shutters to join the Cube's radio frequency (RF) network. The client application triggers inclusion mode by transmitting the `n:` command to the Cube [N-Message.md:3-6](). 

Pairing can run indefinitely until explicitly terminated, or with a specific timeout encoded in hexadecimal seconds [N-Message.md:6-13](). To abort pairing prematurely, clients transmit the `x:` command [N-Message.md:16](). Once a device pairs successfully, the Cube emits an `N:` message containing a base64-encoded payload detailing the device type, RF address, and serial number [N-Message.md:23-37]().

```mermaid
graph TD
  Client["Client Application"] -->|Sends command n: or n:003c| CubeGateway["Cube Gateway"]
  Client -->|Cancels via x:| CubeGateway
  CubeGateway -->|Emits base64 N: message| NParser["N Message Decoder"]
  NParser -->|Extracts DeviceType, RF Address, Serial| DeviceRegistry["Device Registry"]

  classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 1: Pairing lifecycle flow from client invocation (`n:`, `x:`) to `N:` message decoding.*

**Sources:**
- `N-Message.md:1-37`

---

## 6.2 Deleting and Resetting Devices (`t` / `r` / `a` / `A`)

When hardware must be decommissioned or purged from the network topology, management commands clean up references on the Cube. The `t:` command removes one or multiple devices by passing the target count, a force-deletion flag, and a base64-encoded list of room or device RF addresses [T-Command.md:3-19](). 

The Cube acknowledges successful execution of deletion requests by responding with an `A:` message [T-Command.md:4-9](). Additional error recovery and reset-error routines (`r:`) restore operational states after communication failures or fault conditions.

```mermaid
graph TD
  Client["Client Application"] -->|Sends t: command with RF addresses| CubeGateway["Cube Gateway"]
  CubeGateway -->|Processes deletion| Ack["A: Acknowledgement Message"]
  Ack --> Client

  classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 2: Device removal workflow using the `t:` command and `A:` acknowledgement.*

**Sources:**
- `T-Command.md:1-20`

---

