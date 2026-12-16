<!-- source: DeepWiki mcp.deepwiki.com · repo gnuradio/gnuradio · page 5 Hardware Integration · fetched 2026-11-19 -->

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gnuradio-runtime/python/gnuradio/CMakeLists.txt](gnuradio-runtime/python/gnuradio/CMakeLists.txt)
- [gr-digital/docs/packet_comms.dox](gr-digital/docs/packet_comms.dox)
- [gr-fec/docs/fec.dox](gr-fec/docs/fec.dox)
- [gr-filter/docs/filter.dox](gr-filter/docs/filter.dox)
- [gr-trellis/docs/test_viterbi_equalization1.py.xml](gr-trellis/docs/test_viterbi_equalization1.py.xml)
- [gr-uhd/apps/CMakeLists.txt](gr-uhd/apps/CMakeLists.txt)
- [gr-uhd/apps/msgq_runner.py](gr-uhd/apps/msgq_runner.py)
- [gr-uhd/apps/uhd_app.py](gr-uhd/apps/uhd_app.py)
- [gr-uhd/apps/uhd_fft](gr-uhd/apps/uhd_fft)
- [gr-uhd/apps/uhd_rx_cfile](gr-uhd/apps/uhd_rx_cfile)
- [gr-uhd/apps/uhd_rx_nogui](gr-uhd/apps/uhd_rx_nogui)
- [gr-uhd/apps/uhd_siggen](gr-uhd/apps/uhd_siggen)
- [gr-uhd/apps/uhd_siggen_base.py](gr-uhd/apps/uhd_siggen_base.py)
- [gr-uhd/apps/uhd_siggen_gui](gr-uhd/apps/uhd_siggen_gui)
- [gr-uhd/docs/uhd.dox](gr-uhd/docs/uhd.dox)
- [gr-uhd/examples/python/CMakeLists.txt](gr-uhd/examples/python/CMakeLists.txt)
- [gr-uhd/examples/python/freq_hopping.py](gr-uhd/examples/python/freq_hopping.py)
- [gr-uhd/gnuradio-uhd.pc.in](gr-uhd/gnuradio-uhd.pc.in)
- [gr-uhd/grc/gen_uhd_usrp_blocks.py](gr-uhd/grc/gen_uhd_usrp_blocks.py)
- [gr-uhd/include/gnuradio/uhd/usrp_block.h](gr-uhd/include/gnuradio/uhd/usrp_block.h)
- [gr-uhd/include/gnuradio/uhd/usrp_sink.h](gr-uhd/include/gnuradio/uhd/usrp_sink.h)
- [gr-uhd/include/gnuradio/uhd/usrp_source.h](gr-uhd/include/gnuradio/uhd/usrp_source.h)
- [gr-uhd/lib/usrp_block_impl.cc](gr-uhd/lib/usrp_block_impl.cc)
- [gr-uhd/lib/usrp_block_impl.h](gr-uhd/lib/usrp_block_impl.h)
- [gr-uhd/lib/usrp_sink_impl.cc](gr-uhd/lib/usrp_sink_impl.cc)
- [gr-uhd/lib/usrp_sink_impl.h](gr-uhd/lib/usrp_sink_impl.h)
- [gr-uhd/lib/usrp_source_impl.cc](gr-uhd/lib/usrp_source_impl.cc)
- [gr-uhd/lib/usrp_source_impl.h](gr-uhd/lib/usrp_source_impl.h)

</details>



This page provides a comprehensive overview of how GNU Radio interfaces with external radio hardware devices. The primary focus is on the Universal Hardware Driver (UHD) and USRP (Universal Software Radio Peripheral) integration, but the concepts apply to other hardware interfaces as well. For information about specific signal processing blocks, see [Signal Processing Blocks](#4).

## Architecture Overview

GNU Radio's hardware integration architecture provides a clean, consistent interface to various radio hardware devices while allowing for hardware-specific customization. This architecture enables flowgraphs to interact with RF hardware in a standardized way, regardless of the specific hardware being used.

### Hardware Integration Architecture

```mermaid
graph TD
    subgraph "GNU Radio Application"
        GRCFlowgraph["Flowgraph (GRC or Python)"]
        GRCFlowgraph -->|"configures"| USRPSource["usrp_source Block"]
        GRCFlowgraph -->|"configures"| USRPSink["usrp_sink Block"]
    end

    subgraph "GNU Radio Hardware Interface"
        USRPSource -->|"inherits from"| USRPBlock["usrp_block Base Class"]
        USRPSink -->|"inherits from"| USRPBlock
        USRPSource -->|"implemented by"| USRPSourceImpl["usrp_source_impl"]
        USRPSink -->|"implemented by"| USRPSinkImpl["usrp_sink_impl"]
        USRPBlock -->|"implemented by"| USRPBlockImpl["usrp_block_impl"]
        USRPSourceImpl -->|"inherits from"| USRPBlockImpl
        USRPSinkImpl -->|"inherits from"| USRPBlockImpl
    end

    subgraph "Hardware Driver"
        USRPSourceImpl -->|"uses"| UHD["UHD (USRP Hardware Driver)"]
        USRPSinkImpl -->|"uses"| UHD
        UHD -->|"communicates with"| Hardware["USRP Hardware"]
    end

    %% Command flow
    GRCFlowgraph -->|"sends commands"| USRPSource
    GRCFlowgraph -->|"sends commands"| USRPSink
    
    %% Data flow
    Hardware -->|"RF data"| UHD
    UHD -->|"digital samples"| USRPSourceImpl
    USRPSourceImpl -->|"signal data"| GRCFlowgraph
    GRCFlowgraph -->|"signal data"| USRPSinkImpl
    USRPSinkImpl -->|"digital samples"| UHD
    UHD -->|"RF data"| Hardware
```

Sources: [gr-uhd/include/gnuradio/uhd/usrp_block.h](), [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/lib/usrp_block_impl.h](), [gr-uhd/lib/usrp_source_impl.h](), [gr-uhd/lib/usrp_sink_impl.h]()

### Class Hierarchy

GNU Radio's hardware interface is built around a well-defined class hierarchy that separates interface from implementation:

```mermaid
classDiagram
    class sync_block {
        +work()
        +forecast()
    }
    
    class usrp_block {
        +set_subdev_spec()
        +get_subdev_spec()
        +set_samp_rate()
        +get_samp_rate()
        +set_center_freq()
        +get_center_freq()
        +set_gain()
        +get_gain()
        +set_antenna()
        +get_antenna()
        +set_bandwidth()
        +get_bandwidth()
    }
    
    class usrp_source {
        +make()
        +set_start_time()
        +issue_stream_cmd()
        +set_recv_timeout()
    }
    
    class usrp_sink {
        +make()
        +set_start_time()
    }
    
    class usrp_block_impl {
        -_dev: uhd::usrp::multi_usrp::sptr
        -_stream_args: uhd::stream_args_t
        -_nchan: size_t
        +msg_handler_command()
        #_update_stream_args()
        #_set_center_freq_from_internals()
    }
    
    class usrp_source_impl {
        -_rx_stream: uhd::rx_streamer::sptr
        +work()
        +try_work()
        +start()
        +stop()
    }
    
    class usrp_sink_impl {
        -_tx_stream: uhd::tx_streamer::sptr
        +work()
        +tag_work()
        +start()
        +stop()
    }
    
    sync_block <|-- usrp_block
    usrp_block <|-- usrp_source
    usrp_block <|-- usrp_sink
    usrp_block_impl ..|> usrp_block : implements
    usrp_source_impl ..|> usrp_source : implements
    usrp_sink_impl ..|> usrp_sink : implements
    usrp_block_impl <|-- usrp_source_impl
    usrp_block_impl <|-- usrp_sink_impl
```

Sources: [gr-uhd/include/gnuradio/uhd/usrp_block.h](), [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/lib/usrp_block_impl.h](), [gr-uhd/lib/usrp_source_impl.h](), [gr-uhd/lib/usrp_sink_impl.h]()

## UHD Integration

The UHD (USRP Hardware Driver) integration is the primary method for interfacing with USRP hardware devices in GNU Radio through the gr-uhd module.

### Data Flow

This diagram illustrates the signal path from RF to GNU Radio and back:

```mermaid
graph LR
    subgraph "RX Path"
        Antenna1["RF Antenna"] -->|"RF signal"| USRPRF1["USRP RF Frontend"]
        USRPRF1 -->|"Analog (I/Q)"| USRPADC["USRP ADC"]
        USRPADC -->|"Digital Samples"| USRPFPGA1["USRP FPGA"]
        USRPFPGA1 -->|"Samples"| UHDDriver1["UHD Driver"]
        UHDDriver1 -->|"rx_stream->recv()"| USRPSourceImpl1["usrp_source_impl"]
        USRPSourceImpl1 -->|"work()"| GNURadioRX["GNU Radio Flowgraph"]
    end
    
    subgraph "TX Path"
        GNURadioTX["GNU Radio Flowgraph"] -->|"work()"| USRPSinkImpl1["usrp_sink_impl"]
        USRPSinkImpl1 -->|"tx_stream->send()"| UHDDriver2["UHD Driver"]
        UHDDriver2 -->|"Samples"| USRPFPGA2["USRP FPGA"]
        USRPFPGA2 -->|"Digital Samples"| USRPDAC["USRP DAC"]
        USRPDAC -->|"Analog (I/Q)"| USRPRF2["USRP RF Frontend"]
        USRPRF2 -->|"RF signal"| Antenna2["RF Antenna"]
    end
```

Sources: [gr-uhd/lib/usrp_source_impl.cc](), [gr-uhd/lib/usrp_sink_impl.cc]()

## USRP Source and Sink Blocks

The USRP Source and Sink blocks are the primary interfaces between GNU Radio flowgraphs and USRP hardware.

### Common Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| device_addr | Address of the USRP device | "addr=192.168.10.2" |
| stream_args | Arguments for the stream format | "cpu_format=fc32, otw_format=sc16" |
| subdev_spec | Subdevice specification | "A:0" |
| clock_source | Clock source for the device | "internal", "external", "gpsdo" |
| time_source | Time source for the device | "internal", "external", "gpsdo" |
| samp_rate | Sample rate in samples per second | 2e6 |
| center_freq | Center frequency in Hz | 915e6 |
| gain | Gain in dB | 20.0 |
| antenna | Antenna selection | "TX/RX", "RX2" |
| bandwidth | Analog frontend bandwidth in Hz | 20e6 |

Sources: [gr-uhd/grc/gen_uhd_usrp_blocks.py](), [gr-uhd/include/gnuradio/uhd/usrp_block.h]()

### USRP Source Block

The USRP Source block (`usrp_source`) receives data from USRP hardware. Key features include:

- Setting receive parameters (frequency, gain, bandwidth, etc.)
- Managing receive streams and buffers
- Handling hardware timing and synchronization
- Processing tags and metadata
- Handling overflow conditions

Key methods:

- `set_start_time(const ::uhd::time_spec_t& time)`: Sets the time for when the USRP should start streaming
- `issue_stream_cmd(const ::uhd::stream_cmd_t& cmd)`: Issues a stream command to control streaming behavior
- `set_recv_timeout(double timeout, bool one_packet)`: Sets the timeout value for receiving samples

Sources: [gr-uhd/include/gnuradio/uhd/usrp_source.h](), [gr-uhd/lib/usrp_source_impl.cc](), [gr-uhd/lib/usrp_source_impl.h]()

### USRP Sink Block

The USRP Sink block (`usrp_sink`) transmits data to USRP hardware. Key features include:

- Setting transmit parameters (frequency, gain, bandwidth, etc.)
- Managing transmit streams and buffers
- Handling hardware timing and synchronization
- Processing tags for timed commands
- Supporting burst transmissions

Key methods:

- `set_start_time(const ::uhd::time_spec_t& time)`: Sets the time for when the USRP should start transmitting
- `tag_work(int& ninput_items)`: Processes stream tags for controlling transmission

Sources: [gr-uhd/include/gnuradio/uhd/usrp_sink.h](), [gr-uhd/lib/usrp_sink_impl.cc](), [gr-uhd/lib/usrp_sink_impl.h]()

## Command Interface

Both USRP Source and Sink blocks provide a command interface through PMT (Polymorphic Type) messages that allows runtime reconfiguration of the hardware. Commands can be sent to the 'command' input port of the blocks.

### Command Message Format

Commands can be sent as PMT dictionaries with the following structure:

```
{
  "key1": value1,
  "key2": value2,
  ...
}
```

### Common Commands

| Command | Description | Example |
|---------|-------------|---------|
| freq | Set center frequency | {"freq": 915e6} |
| gain | Set gain | {"gain": 20.0} |
| antenna | Set antenna | {"antenna": "RX2"} |
| bandwidth | Set bandwidth | {"bandwidth": 20e6} |
| rate | Set sample rate | {"rate": 2e6} |
| time | Set command time | {"time": [seconds, frac_seconds]} |
| chan | Specify channel | {"chan": 0} |
| lo_offset | Set LO offset | {"lo_offset": 1e6} |
| tune | Set tune request | {"tune": [freq, lo_offset]} |

Sources: [gr-uhd/lib/usrp_block_impl.cc:437-527]()

## Configuration and Usage

### Creating USRP Blocks

USRP blocks can be created in Python as follows:

```python
from gnuradio import uhd
import uhd

# Create a USRP Source block
usrp_source = uhd.usrp_source(
    device_addr="addr=192.168.10.2",
    stream_args=uhd.stream_args(
        cpu_format="fc32",
        otw_format="sc16",
        channels=[0],
    )
)

# Create a USRP Sink block
usrp_sink = uhd.usrp_sink(
    device_addr="addr=192.168.10.2",
    stream_args=uhd.stream_args(
        cpu_format="fc32",
        otw_format="sc16",
        channels=[0],
    )
)
```

### Setting Hardware Parameters

Hardware parameters can be set after creation:

```python
# Configure the USRP Source
usrp_source.set_samp_rate(2e6)
usrp_source.set_center_freq(915e6)
usrp_source.set_gain(20.0)
usrp_source.set_antenna("RX2")
usrp_source.set_bandwidth(20e6)

# Configure the USRP Sink
usrp_sink.set_samp_rate(2e6)
usrp_sink.set_center_freq(915e6)
usrp_sink.set_gain(20.0)
usrp_sink.set_antenna("TX/RX")
usrp_sink.set_bandwidth(20e6)
```

### Runtime Control with Message Commands

USRP blocks can be controlled at runtime by sending command messages:

```python
import pmt

# Create a command dictionary
cmd = pmt.make_dict()
cmd = pmt.dict_add(cmd, pmt.mp("freq"), pmt.mp(920e6))
cmd = pmt.dict_add(cmd, pmt.mp("gain"), pmt.mp(25.0))

# Send the command to the USRP block
message_port = some_pmt_source.message_port("out")
message_port.post(cmd)
```

Sources: [gr-uhd/lib/usrp_block_impl.cc:437-527]()

## Extending GNU Radio with New Hardware Support

GNU Radio can be extended to support new hardware devices by creating a new hardware interface module similar to gr-uhd. The key steps are:

1. Create a new hardware interface module with a structure similar to gr-uhd
2. Define the block hierarchy (base block, source, and sink classes)
3. Implement the hardware interface that communicates with the hardware driver
4. Provide GNU Radio Companion integration with GRC block definitions

### Architecture for New Hardware Module

```mermaid
graph TD
    subgraph "New Hardware Module (gr-newhw)"
        NewHWBlock["newhw_block Base Class"]
        NewHWSource["newhw_source Block"]
        NewHWSink["newhw_sink Block"]
        NewHWBlockImpl["newhw_block_impl"]
        NewHWSourceImpl["newhw_source_impl"]
        NewHWSinkImpl["newhw_sink_impl"]
        
        NewHWSource -->|"inherits from"| NewHWBlock
        NewHWSink -->|"inherits from"| NewHWBlock
        NewHWSource -->|"implemented by"| NewHWSourceImpl
        NewHWSink -->|"implemented by"| NewHWSinkImpl
        NewHWBlock -->|"implemented by"| NewHWBlockImpl
        NewHWSourceImpl -->|"inherits from"| NewHWBlockImpl
        NewHWSinkImpl -->|"inherits from"| NewHWBlockImpl
    end
    
    subgraph "Hardware Driver"
        NewHWSourceImpl -->|"uses"| NewHWDriver["New Hardware Driver"]
        NewHWSinkImpl -->|"uses"| NewHWDriver
        NewHWDriver -->|"communicates with"| NewHardware["New Hardware Device"]
    end
```

A template for creating a new out-of-tree module can be found in the GNU Radio codebase and leveraged using the `gr_modtool` utility to create a proper skeleton.

Sources: [gr-utils/modtool/templates/gr-newmod/CMakeLists.txt](), [gr-utils/modtool/templates/gr-newmod/lib/CMakeLists.txt](), [gr-utils/modtool/templates/gr-newmod/include/gnuradio/howto/CMakeLists.txt]()

## Build System Integration for Hardware Support

Hardware support modules in GNU Radio leverage the CMake build system for proper integration. Key aspects include:

1. **CMake Configuration**: Each hardware module is configured through CMake
2. **Library Dependencies**: Hardware-specific libraries are detected and linked
3. **Python Bindings**: Python interfaces are generated for hardware blocks
4. **Installation Rules**: Proper installation paths are defined for components

The main CMakeLists.txt file for GNU Radio contains the hardware module subdirectory includes:

```cmake
add_subdirectory(gr-audio)  # Audio hardware support
add_subdirectory(gr-uhd)    # UHD hardware support
add_subdirectory(gr-soapy)  # SoapySDR hardware support
# Other hardware-related modules
add_subdirectory(gr-video-sdl)
add_subdirectory(gr-iio)
```

Sources: [CMakeLists.txt:439-459](), [gnuradio-runtime/CMakeLists.txt](), [gnuradio-runtime/lib/CMakeLists.txt]()

## Hardware-Specific Runtime Configuration

GNU Radio provides hardware-specific runtime configuration through several mechanisms:

1. **Configuration Files**: Located in `/etc/gnuradio/conf.d/` for system-wide settings
2. **Environment Variables**: Can override default settings
3. **Programmatic Configuration**: API calls to set hardware parameters

UHD-specific configurations include:

```
# Example UHD configuration settings
clock_source=internal
time_source=gpsdo
samp_rate=2000000
recv_frame_size=8192
recv_buff_size=32768
```

Sources: [gnuradio-runtime/gnuradio-runtime.pc.in](), [config.h.in]()

---

