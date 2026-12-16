<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/icestorm · page 5 Examples · fetched 2026-11-16 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/hx8kboard/.gitignore](examples/hx8kboard/.gitignore)
- [examples/hx8kboard/Makefile](examples/hx8kboard/Makefile)
- [examples/iceblink/.gitignore](examples/iceblink/.gitignore)
- [examples/iceblink/Makefile](examples/iceblink/Makefile)
- [examples/icebreaker/.gitignore](examples/icebreaker/.gitignore)
- [examples/icebreaker/Makefile](examples/icebreaker/Makefile)
- [examples/icemulti/.gitignore](examples/icemulti/.gitignore)
- [examples/icemulti/Makefile](examples/icemulti/Makefile)
- [examples/icestick/.gitignore](examples/icestick/.gitignore)
- [examples/icestick/Makefile](examples/icestick/Makefile)
- [examples/icestick/rs232demo.v](examples/icestick/rs232demo.v)
- [examples/icestick/rs232demo_tb.v](examples/icestick/rs232demo_tb.v)

</details>



This page introduces the example designs included in the IceStorm repository under the `examples/` directory. It covers the supported development boards, the common `Makefile` structure shared across all examples, and the intermediate build artifacts produced. For detailed information about specific board examples, see [iCEstick and iCEZUM Examples](#5.1), [HX8K Board, iCEblink, and Multi-boot Examples](#5.2), and [UltraPlus (up5k) RGB LED Example](#5.3).

---

## Supported Boards

Each subdirectory under `examples/` targets a specific iCE40 development board and device/package combination.

| Directory | Board | Device | Package | Programmer |
|---|---|---|---|---|
| `examples/icestick/` | iCEstick | `hx1k` | `tq144` | `iceprog` |
| `examples/hx8kboard/` | HX8K Board | `hx8k` | `ct256` | `iceprog` |
| `examples/iceblink/` | iCEblink40 | `hx1k` | `vq100` | `iCEburn.py` |
| `examples/icemulti/` | iCEstick (multi-boot) | `hx1k` | `tq144` | `iceprog` |
| `examples/icebreaker/` | iCEbreaker | `up5k` | `sg48` | `iceprog` |

Sources: [examples/icestick/Makefile:5-8](), [examples/hx8kboard/Makefile:2-5](), [examples/iceblink/Makefile:2-5](), [examples/icemulti/Makefile:1-17](), [examples/icebreaker/Makefile:3-6]()

---

## Common Makefile Structure

All examples share the same Makefile build pattern. The three top-level variables configure the board target:

- `PROJ` — base name of the top-level Verilog source file and all derived artifacts
- `PIN_DEF` — path to the `.pcf` pin constraints file
- `DEVICE` and `PACKAGE` — passed directly to `nextpnr-ice40` and `icetime`

### Build Targets

| Target | Produces | Command(s) |
|---|---|---|
| `all` | `$(PROJ).rpt`, `$(PROJ).bin` | depends on the chain below |
| `%.json` | Yosys JSON netlist | `yosys -p 'synth_ice40 ...'` |
| `%.asc` | ASCII bitstream | `nextpnr-ice40 --$(DEVICE) ...` |
| `%.bin` | Binary bitstream | `icepack` |
| `%.rpt` | Timing report | `icetime -d $(DEVICE) -mtr ...` |
| `sim` | `$(PROJ)_tb.vcd` | `iverilog` + `vvp` (functional sim) |
| `postsim` | `$(PROJ)_syntb.vcd` | `iverilog` + `vvp` (post-synthesis sim) |
| `prog` | — | `iceprog $(PROJ).bin` |
| `clean` | — | removes `.json`, `.asc`, `.rpt`, `.bin` |

The `sim` and `postsim` targets are only present in examples that include testbench files (currently `examples/icestick/` and `examples/icebreaker/`).

Sources: [examples/icestick/Makefile:1-53](), [examples/hx8kboard/Makefile:1-31](), [examples/iceblink/Makefile:1-31](), [examples/icebreaker/Makefile:1-48]()

---

## Build Flow Diagram

**Standard example build pipeline**

```mermaid
graph TD
    V[".v Verilog source\n(e.g. example.v)"]
    PCF[".pcf pin constraints\n(e.g. icestick.pcf)"]
    JSON["%.json\n(Yosys netlist)"]
    ASC["%.asc\n(ASCII bitstream)"]
    BIN["%.bin\n(binary bitstream)"]
    RPT["%.rpt\n(timing report)"]
    FPGA["iCE40 FPGA\n(via iceprog or iCEburn.py)"]

    V -->|"yosys synth_ice40"| JSON
    JSON -->|"nextpnr-ice40 --DEVICE --package PACKAGE"| ASC
    PCF -->|"--pcf"| ASC
    ASC -->|"icepack"| BIN
    ASC -->|"icetime -d DEVICE -mtr"| RPT
    BIN -->|"iceprog or iCEburn.py"| FPGA
```

Sources: [examples/icestick/Makefile:11-22](), [examples/hx8kboard/Makefile:8-21]()

---

## Simulation Flow Diagram

**icestick simulation targets (functional and post-synthesis)**

```mermaid
graph TD
    VTB["%_tb.v testbench"]
    VSRC["%.v source"]
    JSON["%.json\n(Yosys netlist)"]
    SYN["%.syn.v\n(written by yosys write_verilog)"]
    SIM["%_tb\n(iverilog functional sim binary)"]
    SYNSIM["%_syntb\n(iverilog post-syn sim binary)"]
    VCD["%_tb.vcd\n(sim: vvp -N)"]
    SYNVCD["%_syntb.vcd\n(postsim: vvp -N)"]
    CELLS["cells_sim.v\n(yosys-config --datdir)"]

    VTB --> SIM
    VSRC --> SIM
    SIM -->|"vvp -N +vcd"| VCD

    VTB --> SYNSIM
    SYN --> SYNSIM
    CELLS --> SYNSIM
    SYNSIM -->|"vvp -N +vcd"| SYNVCD
    JSON -->|"yosys write_verilog"| SYN
```

Sources: [examples/icestick/Makefile:23-40](), [examples/icebreaker/Makefile:21-36]()

---

## File Layout Per Example

Each example directory is kept minimal. Intermediate build artifacts (`.json`, `.asc`, `.bin`, `.rpt`, `.vcd`) are excluded via `.gitignore`; only source and constraint files are committed.

**icestick example tracked files:**

| File | Role |
|---|---|
| `example.v` | Default LED counter design |
| `rs232demo.v` | RS232 receive/send demo |
| `rs232demo_tb.v` | Testbench for RS232 demo |
| `checker.v` | Checker design |
| `checker_tb.v` | Testbench for checker |
| `icestick.pcf` | Pin constraints |
| `Makefile` | Build rules |

The `PROJ` variable in [examples/icestick/Makefile:1-3]() selects which design is built; it is set to `example` by default, with `rs232demo` and `checker` available as commented alternatives.

Sources: [examples/icestick/.gitignore:1-10](), [examples/icestick/Makefile:1-3]()

---

## Multi-boot Special Case

The `examples/icemulti/` example differs from the standard pattern. It builds four independent application bitstreams (`app0.bin` through `app3.bin`) and combines them with `icemulti` into a single `config.bin`.

```mermaid
graph TD
    app0v["app0.v"]
    app1v["app1.v"]
    app2v["app2.v"]
    app3v["app3.v"]
    pcf["icestick.pcf"]
    app0bin["app0.bin"]
    app1bin["app1.bin"]
    app2bin["app2.bin"]
    app3bin["app3.bin"]
    configbin["config.bin\n(multi-boot image)"]
    FPGA["iCE40 FPGA\n(iceprog)"]

    app0v -->|"yosys + nextpnr + icepack"| app0bin
    app1v -->|"yosys + nextpnr + icepack"| app1bin
    app2v -->|"yosys + nextpnr + icepack"| app2bin
    app3v -->|"yosys + nextpnr + icepack"| app3bin
    pcf --> app0bin
    pcf --> app1bin
    pcf --> app2bin
    pcf --> app3bin
    app0bin --> configbin
    app1bin --> configbin
    app2bin --> configbin
    app3bin --> configbin
    configbin -->|"iceprog"| FPGA
```

The `icemulti` invocation uses `-v -A16 -p0`, selecting cold boot image 0 and 16-byte address alignment. See [icemulti Multi-boot Image Tool](#2.5) for details on these flags.

Sources: [examples/icemulti/Makefile:1-22]()

---

For detailed documentation of each example's hardware design, PCF pin assignments, and simulation flows, see:

- [iCEstick and iCEZUM Examples](#5.1)
- [HX8K Board, iCEblink, and Multi-boot Examples](#5.2)
- [UltraPlus (up5k) RGB LED Example](#5.3)

---

