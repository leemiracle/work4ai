<!-- source: DeepWiki mcp.deepwiki.com · repo patois/RETracker · page 3 Host-Side Runtime Interface · fetched 2026-11-16 -->

# Host-Side Runtime Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retracker.py](retracker.py)
- [tracker/tracker.py](tracker/tracker.py)

</details>



The Host-Side Runtime Interface acts as the primary control plane for interacting with a Polyend Tracker running patched firmware. It bridges local developer tooling with the embedded device via USB RAWHID communication. The interface is split between the command-line utility `retracker.py` [retracker.py:122-182]() and the low-level USB transport module `tracker.tracker` [tracker/tracker.py:5-161](). Together, they coordinate memory inspection, direct binary patching, remote debugging operations (`brk`/`cont`), file transfers, and the dynamic execution of compiled assembly modules known as polyps.

Sources: [retracker.py:1-182](), [tracker/tracker.py:5-161]()

---

### Diagram: Host-Side Control Flow to Code Entities
```mermaid
graph TD
    CLI["User Command Line"] --> Main["retracker.py:main()"]
    Main --> ArgParse["argparse.ArgumentParser"]
    
    ArgParse -->|"-r / --readmem"| ReadMem["retracker.py:readmem()"]
    ArgParse -->|"-w / --writemem"| WriteMem["retracker.py:writemem()"]
    ArgParse -->|"-a / --assemble"| Assemble["retracker.py:assemble()"]
    ArgParse -->|"-e / --exec"| Exec["retracker.py:exec()"]
    ArgParse -->|"-b / -c"| BrkCont["retracker.py:brk() / cont()"]
    
    ReadMem --> TrackerRead["tracker.tracker.Tracker.read_mem()"]
    WriteMem --> TrackerWrite["tracker.tracker.Tracker.write_mem()"]
    Exec --> TrackerExec["tracker.tracker.Tracker.exec()"]
    BrkCont --> TrackerBrk["tracker.tracker.Tracker.brk() / cont()"]
    
    Assemble --> AsmTool["tools.asm.Assembler"]
    Assemble --> TrackerWrite
```
*Figure 1: Mapping of high-level user operations in the CLI to underlying functions in `retracker.py` and `tracker/tracker.py`.*

Sources: [retracker.py:10-120](), [tracker/tracker.py:46-152]()

---

## 3.1 retracker.py CLI and Command Routing

The script `retracker.py` serves as the user-facing command-line interface. It defines a mutually exclusive argument group via `argparse` [retracker.py:133-175]() to handle distinct operations such as hex dumping, memory reads/writes, file transfers, and polyp execution. Upon invocation, it instantiates a `Tracker` object [tracker/tracker.py:5]() and checks for device connectivity [retracker.py:177-181]() before routing arguments to specific handler functions like `readmem()` [tracker.py:46](), `writemem()` [tracker.py:63](), `disassemble()` [tracker.py:31](), and `assemble()` [tracker.py:89]().

For deep details on argument parsing, version gating, and command handlers, see [retracker.py CLI and Command Routing](#3.1).

Sources: [retracker.py:1-182]()

---

## 3.2 USB Transport: the Tracker Class

Communication with the hardware target is encapsulated within the `Tracker` class defined in `tracker/tracker.py` [tracker/tracker.py:5-44](). It locates the device using specific USB vendor and product IDs (`idVendor=0x16d0`, `idProduct=0x0e9f`), claims interface 3 [tracker/tracker.py:17](), and configures input and output endpoints (`ep_in`, `ep_out`) [tracker/tracker.py:28-42](). The class implements packet framing rules, chunking strategies for memory reads and writes [tracker/tracker.py:46-96](), and structured command-response loops for opcodes ranging from memory access to debugging control (`brk`/`cont`) [tracker/tracker.py:141-152]().

For deep details on endpoint configuration, packet formats, and command request/response cycles, see [USB Transport: the Tracker Class](#3.2).

Sources: [tracker/tracker.py:1-161]()

---

### Diagram: USB Packet Framing and Endpoint Architecture
```mermaid
graph LR
    Host["Host Python Script"] -->|struct.pack('<HHII52s', opcode, ...)| OutEP["usb.core.Endpoint (ep_out)"]
    OutEP -->|USB RAWHID Packet (64 bytes)| Target["Polyend Tracker Hardware"]
    Target -->|Response Data (64 bytes)| InEP["usb.core.Endpoint (ep_in)"]
    InEP -->|buf.tobytes()| Host
```
*Figure 2: Structure of USB packet transmission through `Tracker` endpoints.*

Sources: [tracker/tracker.py:46-161]()

---

## 3.3 Assembler and Disassembler Tools

The host-side interface integrates low-level assembly and disassembly utilities (via `tools.asm`) to support dynamic code injection. When assembling polyps or debugging, the `assemble()` command handler [retracker.py:89-120]() delegates compilation tasks to an `Assembler` instance equipped with symbol resolution and target address validation. Conversely, memory inspection handlers utilize the `Disassembler` wrapper to decode raw byte streams into ARM or Thumb assembly instructions based on address boundary flags.

For deep details on the Keystone/Capstone wrapper implementations and symbol resolution, see [Assembler and Disassembler Tools](#3.3).

Sources: [retracker.py:31-44](), [retracker.py:89-120]()

---

