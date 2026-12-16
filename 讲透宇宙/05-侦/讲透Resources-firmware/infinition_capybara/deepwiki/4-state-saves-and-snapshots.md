<!-- source: DeepWiki mcp.deepwiki.com · repo infinition/capybara · page 4 State, Saves and Snapshots · fetched 2026-11-16 -->

# State, Saves and Snapshots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/emulator/etat.rs](src/emulator/etat.rs)
- [src/emulator/mod.rs](src/emulator/mod.rs)
- [src/emulator/sauvegarde.rs](src/emulator/sauvegarde.rs)

</details>



## Purpose and Scope

This section covers the persistence layers of the Capybara emulator, separating debug-oriented execution state capture from user-facing persistent save slots. Debug snapshots and the history ring buffer allow developers to capture and rollback machine state during debugging. Conversely, game saves (`Sauvegarde`) persist virtual flash modifications and hardware real-time clock state to disk, allowing Tamagotchi sessions to survive across application restarts.

---

## 4.1 Snapshots & History (Instantane / Historique)

Snapshots (`Instantane`) provide a point-in-time capture of the `Machine` runtime, including CPU registers (`Registers`), NVIC state, internal SRAM (`sram`), peripheral memory (`pram`), and modified flash pages (`pages_flash`) [src/emulator/etat.rs:19-41]. To avoid serializing the entire 16 MB flash ROM on every state capture, snapshots only record pages tracked by the dirty page mechanism [src/emulator/etat.rs:3-8].

The `Historique` structure maintains a ring buffer of automatic snapshots taken at configurable instruction intervals (`ecart`) [src/emulator/etat.rs:144-167]. This serves as a rollback buffer to inspect errors or unexpected execution paths retroactively.

```mermaid
graph TD
    subcode["Code Entity Space"]
    Machine[("Machine")] -->|instantane()| Instantane["Instantane (src/emulator/etat.rs:19)"]
    Instantane --> CpuRegs["Registers (src/emulator/etat.rs:28)"]
    Instantane --> Nvic["Nvic (src/emulator/etat.rs:29)"]
    Instantane --> PramSram["pram & sram (src/emulator/etat.rs:24-25)"]
    Instantane --> FlashPages["pages_flash BTreeMap (src/emulator/etat.rs:27)"]
    Historique["Historique (src/emulator/etat.rs:144)"] -->|deque| Instantane
    Machine -->|restaurer()| Instantane
    
    subnl["Natural Language Space"]
    MachineText["Active Emulator Instance"] -.-> Machine
    SnapshotText["Execution State Snapshot"] -.-> Instantane
    RollbackText["Automatic Rollback Ring Buffer"] -.-> Historique
```
Sources: `src/emulator/etat.rs:19-41`, `src/emulator/etat.rs:144-167`, `src/emulator/etat.rs:43-124`

For details, see [Snapshots & History (Instantane / Historique)](#4.1).

---

## 4.2 Save Slots & Recovery Points

Persistent saves (`Sauvegarde`) mimic physical hardware persistence by storing modified flash sectors (`pages` in a `BTreeMap`) along with system time synchronization data (`compteur`, `alarme`, and `registres_systeme`) [src/emulator/sauvegarde.rs:40-55]. These files use the `.tamasave` extension and are indexed by firmware image fingerprints [src/emulator/sauvegarde.rs:16-32].

The `Machine` struct monitors write activity via `sauvegarde_a_ecrire()`, triggering disk serialization when flash pages change without requiring full ROM inspection [src/emulator/mod.rs:147-149]. Upon reloading a save slot via `ouvrir_sauvegarde()`, the emulator applies the saved flash pages and fast-forwards the hardware seconds counter (`snsys`) to account for elapsed real-world time [src/emulator/mod.rs:156-169], [src/emulator/sauvegarde.rs:136-151].

```mermaid
graph TD
    subcode["Code Entity Space"]
    Machine[("Machine (src/emulator/mod.rs:49)")] -->|sauvegarde_a_ecrire()| DirtyCheck["Flash Revision Check (src/emulator/mod.rs:147)"]
    DirtyCheck -->|ouvrir_sauvegarde()| SauvegardeReader["Sauvegarde::lire() (src/emulator/sauvegarde.rs:114)"]
    SauvegardeReader -->|appliquer()| FlashInject["Flash Pages & SysRegisters (src/emulator/sauvegarde.rs:121)"]
    FlashInject --> TimeSync["remettre_l_horloge() (src/emulator/sauvegarde.rs:136)"]

    subnl["Natural Language Space"]
    ActiveMachine["Runtime Emulator"] -.-> Machine
    SaveFile["Disk Save Slot (.tamasave)"] -.-> SauvegardeReader
    TimeRecovery["RTC Real-Time Compensation"] -.-> TimeSync
```
Sources: `src/emulator/mod.rs:147-177`, `src/emulator/sauvegarde.rs:40-55`, `src/emulator/sauvegarde.rs:114-151`

For details, see [Save Slots & Recovery Points](#4.2).

---

