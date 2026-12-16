<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 9 Extending RTL_433 · fetched 2026-11-16 -->

# Extending RTL_433

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/decoder_util.h](include/decoder_util.h)
- [maintainer_update.py](maintainer_update.py)
- [src/decoder_util.c](src/decoder_util.c)
- [src/devices/acurite.c](src/devices/acurite.c)
- [src/devices/alecto.c](src/devices/alecto.c)
- [src/devices/ambient_weather.c](src/devices/ambient_weather.c)
- [src/devices/bresser_st1005h.c](src/devices/bresser_st1005h.c)
- [src/devices/digitech_xc0324.c](src/devices/digitech_xc0324.c)
- [src/devices/fineoffset.c](src/devices/fineoffset.c)
- [src/devices/fineoffset_wh1050.c](src/devices/fineoffset_wh1050.c)
- [src/devices/fineoffset_wh1080.c](src/devices/fineoffset_wh1080.c)
- [src/devices/flex.c](src/devices/flex.c)
- [src/devices/ge_coloreffects.c](src/devices/ge_coloreffects.c)
- [src/devices/generic_motion.c](src/devices/generic_motion.c)
- [src/devices/govee.c](src/devices/govee.c)
- [src/devices/oregon_scientific.c](src/devices/oregon_scientific.c)
- [src/devices/rubicson_pool_48942.c](src/devices/rubicson_pool_48942.c)
- [src/devices/schou_72543_rain.c](src/devices/schou_72543_rain.c)
- [src/devices/ttx201.c](src/devices/ttx201.c)

</details>



This document is a guide for developers who want to extend rtl_433 by adding new device decoders or enhancing the system with other capabilities. It covers the decoder architecture, implementation patterns, and best practices for contributing to the project.

For information about using rtl_433 with existing decoders, see the [Overview](#1) and [Building and Installation](#3) pages. For details on integrating rtl_433 with other systems, see the [Integration Examples](#8) page.

## Decoder Architecture Overview

The rtl_433 system uses a plugin-like architecture for device decoders, making it relatively straightforward to add support for new RF devices. Each device decoder is implemented as an `r_device` structure that contains:

1. Device metadata (name, modulation parameters)
2. Decoding callback function
3. List of output fields

```mermaid
classDiagram
    class r_device {
        +char *name
        +enum modulation_t modulation
        +int short_width
        +int long_width
        +int reset_limit
        +int(*decode_fn)(r_device *decoder, bitbuffer_t *bitbuffer)
        +char const *const *fields
    }
    
    class bitbuffer_t {
        +uint8_t bb[BITBUF_ROWS][BITBUF_COLS]
        +uint16_t bits_per_row[BITBUF_ROWS]
        +uint16_t num_rows
    }
    
    class data_t {
        +struct data_s *next
        +char *key
        +char *pretty_key
        +enum data_type type
        +union data_value value
    }
    
    r_device --> "1" decode_fn: "calls with"
    decode_fn --> bitbuffer_t: "processes"
    decode_fn --> data_t: "creates"
```

Sources: [src/devices/acurite.c:1-34](), [include/decoder_util.h:31-39]()

## Creating a New Device Decoder

### Step 1: Analyze the RF Signal

Before writing a decoder, you need to understand the protocol:

1. Capture and analyze the RF signal using rtl_433 with debug options:
   ```
   rtl_433 -A -f <frequency> -g 40
   ```
2. Identify the modulation type (OOK, FSK, etc.)
3. Determine bit encoding (Manchester, PWM, PPM, etc.)  
4. Map out the data structure (IDs, values, checksum)

### Step 2: Create a Basic Decoder Structure

Start with this template:

```mermaid
graph TD
    A["1. Create header comment"] --> B["2. Include decoder.h"]
    B --> C["3. Define protocol constants"]
    C --> D["4. Implement decode function"]
    D --> E["5. Define output fields"]
    E --> F["6. Create r_device structure"]
```

Sources: [src/devices/digitech_xc0324.c:1-195](), [src/devices/ambient_weather.c:1-174]()

### Step 3: Implement the Main Decode Function

The decode function is the heart of your decoder:

```mermaid
flowchart TD
    A["decode_fn(decoder, bitbuffer)"] --> B{"Check message length\nand structure"}
    B -->|"Invalid"| C["Return DECODE_ABORT_LENGTH\nor DECODE_FAIL_SANITY"]
    B -->|"Valid"| D["Extract data fields"]
    D --> E["Validate checksum"]
    E -->|"Invalid"| F["Return DECODE_FAIL_MIC"]
    E -->|"Valid"| G["Create data_t structure\nwith decoded values"]
    G --> H["Call decoder_output_data()"]
    H --> I["Return 1 for success"]
```

Sources: [src/devices/alecto.c:99-209](), [src/devices/digitech_xc0324.c:33-131]()

## Bitbuffer Manipulation

The `bitbuffer_t` structure holds the received bits. Common operations include:

- `bitbuffer_extract_bytes()`: Extract bits to a byte array
- `bitbuffer_parse()`: Parse a string representation into a bitbuffer
- `bitbuffer_search()`: Find a pattern in the bitbuffer
- `bitbuffer_manchester_decode()`: Decode Manchester-encoded data
- `bitbuffer_invert()`: Invert all bits in a buffer

```mermaid
graph LR
    A["Raw RF Signal"] --> B["Pulse Detector"]
    B --> C["bitbuffer_t\n(Raw Bits)"]
    C --> D1["Extract\nRelevant Bits"]
    C --> D2["Pattern\nMatching"]
    C --> D3["Bit\nDecoding"]
    D1 --> E["Field\nExtraction"]
    D2 --> E
    D3 --> E
    E --> F["Data\nValidation"]
    F --> G["data_t\nstructure"]
```

Sources: [src/devices/ttx201.c:105-310](), [src/devices/flex.c:17-59]()

## Data Structure Creation and Output

After successful decoding, create a `data_t` structure with the decoded values:

```mermaid
graph TD
    A["Extract values from\nbit buffer"] --> B["data_make(...)\nto create data structure"]
    B --> C["Add values with data_int(),\ndata_double(), data_string()"]
    C --> D["decoder_output_data(decoder, data)"]
```

Example:

```
data_t *data = data_make(
    "model",         "",             DATA_STRING, "MyDeviceName",
    "id",            "ID",           DATA_INT,    device_id,
    "temperature_C", "Temperature",  DATA_FORMAT, "%.1f C", DATA_DOUBLE, temperature,
    "humidity",      "Humidity",     DATA_FORMAT, "%u %%", DATA_INT, humidity,
    "mic",           "Integrity",    DATA_STRING, "CRC",
    NULL);
decoder_output_data(decoder, data);
```

Sources: [src/devices/ambient_weather.c:99-111](), [src/devices/fineoffset.c:134-149]()

## Common Decoding Patterns

### Pulse Modulation Handling

Different devices use different modulation schemes:

- **OOK (On-Off Keying)**: Simple on/off pulses
- **FSK (Frequency Shift Keying)**: Frequency changes represent bits
- **PWM (Pulse Width Modulation)**: Varying pulse widths encode bits
- **PPM (Pulse Position Modulation)**: Bit value determined by pulse position
- **Manchester**: State transitions encode bits

```mermaid
graph TD
    subgraph "Modulation Types"
        A1["OOK_PULSE_PCM\n(Pulse Code)"] 
        A2["OOK_PULSE_PPM\n(Pulse Position)"]
        A3["OOK_PULSE_PWM\n(Pulse Width)"]
        A4["OOK_PULSE_MANCHESTER_ZEROBIT"]
        A5["FSK_PULSE_PCM"]
    end
    
    subgraph "Signal Processing"
        B1["Detect Preamble"]
        B2["Decode Bits"]
        B3["Check Message Integrity"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    A4 --> B1
    A5 --> B1
    
    B1 --> B2
    B2 --> B3
```

Sources: [src/devices/flex.c:467-499](), [src/devices/ge_coloreffects.c:28-59]()

### Error Handling and Validation

Always validate your decoded data:

1. Check for valid message length
2. Verify checksums/CRC
3. Perform sanity checks on values
4. Return appropriate decode status codes:
   - `DECODE_ABORT_LENGTH`: Message too short
   - `DECODE_ABORT_EARLY`: Message doesn't match expected format
   - `DECODE_FAIL_MIC`: Message checksum failed
   - `DECODE_FAIL_SANITY`: Message fails logical checks

Sources: [src/devices/ambient_weather.c:86-95](), [src/devices/alecto.c:208]()

## Registration and Integration

To integrate your decoder with rtl_433:

1. Add your source file to `src/devices/`
2. Declare your device in `src/devices/device_entry.c`:
   ```c
   DECL(my_device);
   ```
3. Add the constructor to the table of devices in the same file:
   ```c
   { &my_device, "My device name" },
   ```

Sources: [src/devices/fineoffset.c:16-33]()

## Flexible Decoders

The `flex` decoder provides a way to define decoders without writing C code, using command-line parameters:

```mermaid
graph TD
    A["flex decoder"] --> B["Parse specifications"]
    B --> C["Set up modulation parameters"]
    C --> D["Define field extractors"]
    D --> E["Process incoming signals"]
```

Example:
```
-X "n=doorbell,m=OOK_PWM,s=400,l=800,r=7000,g=1000,match={24}0xa9878c,repeats>=3"
```

Sources: [src/devices/flex.c:138-336](), [src/devices/flex.c:357-416]()

## Best Practices for Device Decoders

1. **Documentation**: Always include detailed comments explaining the protocol
2. **Robustness**: Handle edge cases and invalid data gracefully 
3. **Readability**: Use meaningful variable names and clear structure
4. **Efficiency**: Minimize memory allocations and complex operations
5. **Compatibility**: Ensure your decoder works with all output formats

### Example Decoder Structure

Here's how most device decoders are structured:

```mermaid
graph TD
    A["Header Documentation"] --> B["Include Statements"]
    B --> C["Constants and Helpers"]
    C --> D["Static Decoder Functions"]
    D --> E["Main Callback Function"]
    E --> F["Output Fields Definition"]
    F --> G["r_device Structure Definition"]
```

Sources: [src/devices/acurite.c:1-916](), [src/devices/oregon_scientific.c:1-575]()

## Example Implementation Walkthrough

Let's examine how the Digitech XC0324 temperature sensor decoder works as a learning example:

1. **Documentation**: Explains the protocol, signal structure, and debugging levels
2. **Constants**: Defines message sizes and bit positions
3. **Message Decoder**: Extracts and validates the individual messages
4. **Main Callback**: Searches for preamble and handles multiple messages
5. **Output**: Defines fields and creates data structure

This decoder is designed to be educational and includes detailed comments about the decoding process.

Sources: [src/devices/digitech_xc0324.c:1-195]()

## Testing Your Decoder

1. Use `-M time:raw:level` to capture raw signals for testing
2. Test with `-r` to replay captured signals
3. Use `-A` to analyze unknown signals
4. Test with different output formats (`-F json`, `-F csv`, etc.)
5. Check for memory leaks with tools like Valgrind

Sources: [src/devices/schou_72543_rain.c:15-32]()

## Contributing Your Decoder

When submitting a decoder:

1. Follow the existing code style
2. Include comprehensive documentation
3. Add example signal captures if possible
4. Ensure error handling is robust
5. Submit a pull request to the rtl_433 repository

For more details, see the project's contributing guidelines on GitHub.

Sources: [src/devices/bresser_st1005h.c:1-60]()

## Conclusion

Creating a new device decoder for rtl_433 involves understanding the RF protocol, implementing a decoder function, and integrating it with the system. By following the patterns established in existing decoders and leveraging the utility functions provided by the framework, you can efficiently add support for new devices.

The flexible architecture of rtl_433 makes it an excellent platform for RF signal decoding, and contributions from the community help expand its capabilities to support a wide range of wireless devices.