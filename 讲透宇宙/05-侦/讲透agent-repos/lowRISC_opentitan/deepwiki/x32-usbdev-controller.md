<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page USBDEV Controller · fetched 2026-11-19 -->

# USBDEV Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [hw/dv/sv/usb20_agent/usb20_agent_cfg.sv](hw/dv/sv/usb20_agent/usb20_agent_cfg.sv)
- [hw/dv/sv/usb20_agent/usb20_driver.sv](hw/dv/sv/usb20_agent/usb20_driver.sv)
- [hw/dv/sv/usb20_agent/usb20_item.sv](hw/dv/sv/usb20_agent/usb20_item.sv)
- [hw/dv/sv/usb20_agent/usb20_monitor.sv](hw/dv/sv/usb20_agent/usb20_monitor.sv)
- [hw/ip/uart/dv/env/uart_env.core](hw/ip/uart/dv/env/uart_env.core)
- [hw/ip/usbdev/README.md](hw/ip/usbdev/README.md)
- [hw/ip/usbdev/data/usbdev.hjson](hw/ip/usbdev/data/usbdev.hjson)
- [hw/ip/usbdev/data/usbdev_testplan.hjson](hw/ip/usbdev/data/usbdev_testplan.hjson)
- [hw/ip/usbdev/doc/interfaces.md](hw/ip/usbdev/doc/interfaces.md)
- [hw/ip/usbdev/doc/registers.md](hw/ip/usbdev/doc/registers.md)
- [hw/ip/usbdev/doc/theory_of_operation.md](hw/ip/usbdev/doc/theory_of_operation.md)
- [hw/ip/usbdev/dv/README.md](hw/ip/usbdev/dv/README.md)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_bad_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_bad_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_base_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_base_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_bitstuff_err_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_bitstuff_err_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_bus_rand_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_bus_rand_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_device_timeout_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_device_timeout_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_dpi_config_host_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_dpi_config_host_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_in_iso_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_in_iso_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_link_out_err_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_link_out_err_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_low_speed_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_low_speed_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_max_non_iso_usb_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_max_non_iso_usb_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_max_usb_traffic_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_max_usb_traffic_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_nak_trans_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_nak_trans_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_out_trans_nak_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_out_trans_nak_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_pending_in_trans_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_pending_in_trans_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_rxenable_out_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_rxenable_out_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_spray_packets_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_spray_packets_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_stall_trans_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_stall_trans_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_streaming_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_streaming_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_tx_rx_disruption_vseq.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_tx_rx_disruption_vseq.sv)
- [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv](hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv)
- [hw/ip/usbdev/dv/env/timed_reg.sv](hw/ip/usbdev/dv/env/timed_reg.sv)
- [hw/ip/usbdev/dv/env/usbdev_bfm.sv](hw/ip/usbdev/dv/env/usbdev_bfm.sv)
- [hw/ip/usbdev/dv/env/usbdev_env.core](hw/ip/usbdev/dv/env/usbdev_env.core)
- [hw/ip/usbdev/dv/env/usbdev_env_cfg.sv](hw/ip/usbdev/dv/env/usbdev_env_cfg.sv)
- [hw/ip/usbdev/dv/env/usbdev_scoreboard.sv](hw/ip/usbdev/dv/env/usbdev_scoreboard.sv)
- [hw/ip/usbdev/dv/env/usbdev_timed_regs.sv](hw/ip/usbdev/dv/env/usbdev_timed_regs.sv)
- [hw/ip/usbdev/dv/usbdev_sim_cfg.hjson](hw/ip/usbdev/dv/usbdev_sim_cfg.hjson)
- [hw/ip/usbdev/rtl/usbdev.sv](hw/ip/usbdev/rtl/usbdev.sv)

</details>



## Purpose and Scope

The USBDEV Controller is a hardware IP block that implements a USB 2.0 compliant full-speed device controller (12 Mbit/s) supporting up to 12 bidirectional endpoints and various transfer types including control, bulk, interrupt, and isochronous transfers. This document covers the controller's architecture, endpoint management, packet buffer organization, register interface, AON wake integration, and UVM verification environment (`usbdev_env`).

Sources: [hw/ip/usbdev/data/usbdev.hjson:5-14](), [hw/ip/usbdev/rtl/usbdev.sv:1-100](), [hw/ip/usbdev/dv/env/usbdev_env_core:1-35]()

---

## Hardware Architecture Overview

### Top-Level Block Diagram and Code Mapping

The `usbdev` top-level RTL module (`hw/ip/usbdev/rtl/usbdev.sv`) integrates the USB interface logic (`usbdev_usbif`), endpoint manager, packet buffer memory (SRAM), FIFO structures, and register block generated via `reggen`.

```mermaid
graph TB
    subgraph "USB Physical Interface"
        USB_P["usb_dp"]
        USB_N["usb_dn"]
        USB_VBUS["sense"]
        DIFF_RX["prim_usb_diff_rx"]
    end
    
    subgraph "usbdev Core [hw/ip/usbdev/rtl/usbdev.sv]"
        PHY_CFG["phy_config"]
        USB_CTRL["usbctrl"]
        EP_MGR["EndpointManager"]
        PKT_BUF["PacketBufferRAM<br/>[hw/ip/usbdev/rtl/usbdev.sv:97-104]"]
        FIFOS["BufferFIFOs<br/>[hw/ip/usbdev/rtl/usbdev.sv:106-116]"]
        INTR["InterruptController<br/>[hw/ip/usbdev/rtl/usbdev.sv:75-92]"]
        USBIF["usbdev_usbif"]
    end
    
    subgraph "TL-UL Interface"
        TL_H2D["tl_i"]
        TL_D2H["tl_o"]
    end
    
    subgraph "AON/Wake Module"
        AON_WAKE["usbdev_aon_wake"]
        AON_EVENTS["WakeEvents"]
    end
    
    USB_P --> DIFF_RX
    USB_N --> DIFF_RX
    DIFF_RX -->|usb_rx_d_i| USBIF
    USB_P --> USBIF
    USB_N --> USBIF
    USB_VBUS --> USBIF
    
    USBIF -->|cio_usb_dp_o| USB_P
    USBIF -->|cio_usb_dn_o| USB_N
    USBIF -->|usb_dp_pullup_o| USB_P
    
    TL_H2D --> USB_CTRL
    TL_H2D --> PHY_CFG
    TL_H2D --> EP_MGR
    TL_H2D --> PKT_BUF
    TL_H2D --> FIFOS
    TL_H2D --> INTR
    
    USB_CTRL --> TL_D2H
    PHY_CFG --> TL_D2H
    EP_MGR --> TL_D2H
    PKT_BUF --> TL_D2H
    FIFOS --> TL_D2H
    INTR --> TL_D2H
    
    USBIF --> EP_MGR
    EP_MGR --> PKT_BUF
    PKT_BUF --> FIFOS
    FIFOS --> INTR
    EP_MGR --> INTR
    
    USB_VBUS --> AON_WAKE
    USB_P --> AON_WAKE
    USB_N --> AON_WAKE
    AON_WAKE --> AON_EVENTS
    AON_EVENTS --> USBIF
    
    USBIF -.->|usb_ref_pulse_o| SOF_REF["SofReference"]
```

Sources: [hw/ip/usbdev/rtl/usbdev.sv:1-118](), [hw/ip/usbdev/data/usbdev.hjson:38-181]()

---

## Endpoint Management and Data Flow

### Endpoint Configuration and FIFOs

The USBDEV controller manages up to 12 endpoints (`NEndpoints = 12`). Software interacts with endpoints through available buffer FIFOs (`avoutbuffer`, `avsetupbuffer`), received packet FIFOs (`rxfifo`), and IN endpoint configuration registers (`configin[ep]`).

```mermaid
graph LR
    subgraph "Endpoint Registers [hw/ip/usbdev/data/usbdev.hjson]"
        EP_OUT_EN["ep_out_enable"]
        EP_IN_EN["ep_in_enable"]
        RXEN_SETUP["rxenable_setup"]
        RXEN_OUT["rxenable_out"]
        SET_NAK["set_nak_out"]
        OUT_STALL["out_stall"]
        IN_STALL["in_stall"]
    end
    
    subgraph "usbdev_bfm State [hw/ip/usbdev/dv/env/usbdev_bfm.sv]"
        CONFIGIN["configin_t configin[NEndpoints]"]
        AVOUT_FIFO["avout_fifo[$]"]
        AVSETUP_FIFO["avsetup_fifo[$]"]
        RX_FIFO["rx_fifo[$]"]
    end
    
    subgraph "Status Registers"
        IN_SENT["in_sent"]
        IN_TOGGLES["in_toggles"]
        OUT_TOGGLES["out_toggles"]
    end
    
    EP_OUT_EN --> RXEN_OUT
    EP_OUT_EN --> RXEN_SETUP
    RXEN_OUT --> AVOUT_FIFO
    RXEN_SETUP --> AVSETUP_FIFO
    
    AVOUT_FIFO -->|PacketReceived| RX_FIFO
    AVSETUP_FIFO -->|SetupReceived| RX_FIFO
    
    EP_IN_EN --> CONFIGIN
    CONFIGIN -->|InToken| IN_SENT
    
    OUT_STALL -.->|Override| AVOUT_FIFO
    IN_STALL -.->|Override| CONFIGIN
    SET_NAK -.->|AutoClear| RXEN_OUT
```

Sources: [hw/ip/usbdev/dv/env/usbdev_bfm.sv:29-100](), [hw/ip/usbdev/data/usbdev.hjson:190-195]()

### Transaction Flow Sequences

```mermaid
sequenceDiagram
    participant Host as USB Host
    participant USBIF as usbdev_usbif
    participant EPM as EndpointManager
    participant BUF as PacketBufferRAM
    participant SW as Software
    
    Note over Host,SW: OUT Transaction Flow
    SW->>EPM: Write avoutbuffer
    SW->>EPM: Set rxenable_out[ep] = 1
    Host->>USBIF: OUT Token
    Host->>USBIF: DATA0/DATA1 Packet
    USBIF->>BUF: Write buffer memory
    BUF->>EPM: Packet Complete
    EPM->>Host: ACK Handshake
    EPM->>SW: Push rxfifo entry
    EPM->>SW: Assert intr_pkt_received
    SW->>BUF: Read packet memory
    
    Note over Host,SW: IN Transaction Flow
    SW->>BUF: Write packet data
    SW->>EPM: configin[ep].buffer & size & rdy=1
    Host->>USBIF: IN Token
    EPM->>BUF: Read packet memory
    USBIF->>Host: DATA0/DATA1 Packet
    Host->>USBIF: ACK Handshake
    USBIF->>EPM: Clear configin[ep].rdy
    EPM->>SW: Set in_sent[ep] = 1
    EPM->>SW: Assert intr_pkt_sent
```

Sources: [hw/ip/usbdev/data/usbdev_testplan.hjson:15-45](), [hw/ip/usbdev/dv/env/seq_lib/usbdev_smoke_vseq.sv:1-72]()

---

## Packet Buffer Memory Organization

The packet buffer SRAM has 512 entries of 32 bits each (2 KiB total), partitioned into 32 packet buffers of 64 bytes (`MaxPktSizeByte = 64`) each.

```mermaid
graph TB
    subgraph "Packet Buffer Memory [hw/ip/usbdev/rtl/usbdev.sv:97-104]"
        BUF0["Buffer 0 (Bytes 0-63)"]
        BUF1["Buffer 1 (Bytes 64-127)"]
        BUFN["... Buffers 2-30 ..."]
        BUF31["Buffer 31 (Bytes 1984-2047)"]
    end
    
    subgraph "Buffers Management [hw/ip/usbdev/dv/env/usbdev_bfm.sv]"
        BFM_BUF["logic [31:0] buffer[NumBuffers * MaxPktSizeByte / 4]"]
        AVOUT["avout_fifo[$]"]
        AVSETUP["avsetup_fifo[$]"]
        RXF["rx_fifo[$]"]
    end
    
    BFM_BUF --> BUF0
    BFM_BUF --> BUF1
    BFM_BUF --> BUF31
    AVOUT --> BUF0
    AVSETUP --> BUF1
```

Sources: [hw/ip/usbdev/rtl/usbdev.sv:97-105](), [hw/ip/usbdev/dv/env/usbdev_bfm.sv:104-118]()

---

## Verification Environment Architecture

The UVM verification environment (`usbdev_env`) is defined in `hw/ip/usbdev/dv/env/usbdev_env.core` and instantiates the `usb20_agent`, `usbdev_bfm`, `usbdev_scoreboard`, and virtual sequences.

### Verification Environment Components

```mermaid
graph TB
    subgraph "Virtual Sequencer [usbdev_virtual_sequencer]"
        VSEQ["usbdev_base_vseq"]
    end
    
    subgraph "Agents"
        TL_AGENT["tl_agent (CSR Access)"]
        USB20_AGENT["usb20_agent [hw/dv/sv/usb20_agent/]"]
    end
    
    subgraph "usb20_agent Elements"
        DRV["usb20_driver"]
        MON["usb20_monitor [hw/dv/sv/usb20_monitor.sv]"]
        ITEM["usb20_item [hw/dv/sv/usb20_item.sv]"]
    end
    
    subgraph "Scoreboard & BFM [hw/ip/usbdev/dv/env/]"
        SCB["usbdev_scoreboard [usbdev_scoreboard.sv]"]
        BFM["usbdev_bfm [usbdev_bfm.sv]"]
        TIMED_REGS["usbdev_timed_regs"]
    end
    
    VSEQ --> TL_AGENT
    VSEQ --> USB20_AGENT
    USB20_AGENT --> DRV
    USB20_AGENT --> MON
    MON --> SCB
    SCB --> BFM
    SCB --> TIMED_REGS
```

- **`usb20_monitor`**: Decodes bus symbols, packets (`usb20_item`), and bus events (`hw/dv/sv/usb20_monitor.sv`) [hw/dv/sv/usb20_monitor.sv:5-134]().
- **`usbdev_bfm`**: Functional model mimicking device state, endpoint configuration, data toggles, and buffer memory (`hw/ip/usbdev/dv/env/usbdev_bfm.sv`) [hw/ip/usbdev/dv/env/usbdev_bfm.sv:6-180]().
- **`usbdev_scoreboard`**: Compares DUT behavior against `usbdev_bfm` and checks timed registers (`hw/ip/usbdev/dv/env/usbdev_scoreboard.sv`) [hw/ip/usbdev/dv/env/usbdev_scoreboard.sv:5-115]().

Sources: [hw/ip/usbdev/dv/env/usbdev_env.core:1-113](), [hw/dv/sv/usb20_agent/usb20_monitor.sv:1-134](), [hw/ip/usbdev/dv/env/usbdev_bfm.sv:1-180](), [hw/ip/usbdev/dv/env/usbdev_scoreboard.sv:1-115]()

---

## AON/Wake Module Integration

The `usbdev_aon_wake` module operates on `clk_aon_i` to monitor bus activity while the main 48 MHz clock domain is gated off or powered down.

```mermaid
graph TB
    subgraph "Physical Pins"
        DP["usb_dp"]
        DN["usb_dn"]
        VBUS["sense"]
    end
    
    subgraph "usbdev_aon_wake"
        DETECT["WakeDetectionLogic"]
    end
    
    subgraph "Inter-Signals [hw/ip/usbdev/data/usbdev.hjson:127-174]"
        SUS_REQ["usb_aon_suspend_req_o"]
        WAKE_ACK["usb_aon_wake_ack_o"]
        BUS_RESET["usb_aon_bus_reset_i"]
        SENSE_LOST["usb_aon_sense_lost_i"]
        NOT_IDLE["usb_aon_bus_not_idle_i"]
    end
    
    DP --> DETECT
    DN --> DETECT
    VBUS --> DETECT
    DETECT --> BUS_RESET
    DETECT --> SENSE_LOST
    DETECT --> NOT_IDLE
```

Sources: [hw/ip/usbdev/rtl/usbdev.sv:56-65](), [hw/ip/usbdev/data/usbdev.hjson:127-174]()

---

## Key Test Sequences

The USBDEV verification test suite contains specialized sequences configured in `hw/ip/usbdev/dv/usbdev_sim_cfg.hjson` and implemented in `hw/ip/usbdev/dv/env/seq_lib/`:

| Sequence Name | Purpose / Description | Cited Source File |
|---------------|-----------------------|-------------------|
| `usbdev_smoke_vseq` | Basic data transfer smoke test for setup, out, and in packets. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:8]() |
| `usbdev_in_trans_vseq` | Verifies IN transaction status flags and register clearing (`in_sent`). | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:27]() |
| `usbdev_av_buffer_vseq` | Tests available OUT and SETUP buffer FIFO operations. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:10]() |
| `usbdev_aon_wake_vseq` | Exercises AON wake for disconnect, reset, and resume signaling. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:77]() |
| `usbdev_fifo_levels_vseq` | Stresses FIFO fill levels and overflow handling. | [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:21]() |

Sources: [hw/ip/usbdev/dv/usbdev_sim_cfg.hjson:53-195](), [hw/ip/usbdev/dv/env/seq_lib/usbdev_vseq_list.sv:1-85]()

---

