<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 7 Output Systems · fetched 2026-11-16 -->

# Output Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [conf/rtl_433.example.conf](conf/rtl_433.example.conf)
- [include/data.h](include/data.h)
- [include/r_api.h](include/r_api.h)
- [include/rtl_433_devices.h](include/rtl_433_devices.h)
- [man/man1/rtl_433.1](man/man1/rtl_433.1)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/data.c](src/data.c)
- [src/data_tag.c](src/data_tag.c)
- [src/http_server.c](src/http_server.c)
- [src/output_file.c](src/output_file.c)
- [src/output_influx.c](src/output_influx.c)
- [src/output_mqtt.c](src/output_mqtt.c)
- [src/output_rtltcp.c](src/output_rtltcp.c)
- [src/output_trigger.c](src/output_trigger.c)
- [src/output_udp.c](src/output_udp.c)
- [src/r_api.c](src/r_api.c)
- [tests/data-test.c](tests/data-test.c)

</details>



## Purpose and Overview

This document describes the output systems in rtl_433, which are responsible for formatting and transmitting decoded device data to various destinations. Output systems receive data from device decoders and convert it into specific formats such as JSON, CSV, MQTT, and others before sending it to destinations like files, network services, or other applications.

For information about device decoders that provide data to the output systems, see [Device Decoders](#4). For input sources that feed data to the decoders, see [Input Sources](#6).

## Data Structure Overview

Before discussing output formats, it's important to understand how rtl_433 structures its data internally. All decoder outputs are represented using a flexible hierarchical data structure defined in the data.h file.

### Core Data Structures

The key data structures that form the foundation of the output system are:

```
data_t           - Represents a linked list of key-value pairs
data_array_t     - Represents an array of values of the same type
data_output_t    - Abstract interface for all output formatters
```

The `data_t` structure is the primary container for device data. It consists of keys, values, and metadata about the formatting:

```
typedef struct data {
    struct data *next;       /* linked list pointer */
    char        *key;        /* field name */
    char        *pretty_key; /* display name */
    char        *format;     /* special formatting string */
    data_value_t value;      /* actual value */
    data_type_t type;        /* type of value */
    unsigned    retain;      /* reference counting */
} data_t;
```

The `data_output_t` structure defines the interface that all output formatters must implement:

```
typedef struct data_output {
    void (*print_data)(struct data_output *output, data_t *data, char const *format);
    void (*print_array)(struct data_output *output, data_array_t *data, char const *format);
    void (*print_string)(struct data_output *output, const char *data, char const *format);
    void (*print_double)(struct data_output *output, double data, char const *format);
    void (*print_int)(struct data_output *output, int data, char const *format);
    void (*output_start)(struct data_output *output, char const *const *fields, int num_fields);
    void (*output_print)(struct data_output *output, data_t *data);
    void (*output_free)(struct data_output *output);
    int log_level;
} data_output_t;
```

Sources: [include/data.h:56-170](). [src/data.c:33-78]()

## Data Flow Architecture

The following diagram illustrates how data flows through the rtl_433 system from signal acquisition to output:

```mermaid
flowchart LR
    subgraph "Signal Processing"
        RF["RF Signal"] --> SDR["SDR Device"]
        SDR --> DEC["Device Decoders"]
    end
    
    subgraph "Data Handling"
        DEC --> DATA["data_t Structure"]
        DATA --> FMT["Output Formatters"]
    end
    
    subgraph "Output System"
        FMT --> DEST["Output Destinations"]
        DEST --> STDOUT["stdout"]
        DEST --> FILES["Files"]
        DEST --> NETWORK["Network Services"]
    end
```

Sources: [src/r_api.c:346-446](), [src/data.c:395-406]()

### Output System Architecture

This diagram shows the architectural components of the output system:

```mermaid
classDiagram
    class data_output_t {
        +print_data()
        +print_array()
        +print_string()
        +print_double()
        +print_int()
        +output_start()
        +output_print()
        +output_free()
    }
    
    class data_output_json_t {
        +FILE* file
    }
    
    class data_output_csv_t {
        +FILE* file
        +char** fields
        +int num_fields
    }
    
    class data_output_kv_t {
        +FILE* file
    }
    
    class data_output_mqtt_t {
        +mqtt_client_t* mqc
        +char topic[256]
        +char* availability
        +char* devices
        +char* events
        +char* states
    }
    
    class data_output_influx_t {
        +influx_client_t* ctx
        +char measurement[64]
        +char timestamp_field[64]
    }
    
    class data_output_http_t {
        +http_server_t* server
    }
    
    class data_output_trigger_t {
        +FILE* file
    }
    
    class data_output_rtltcp_t {
        +rtltcp_server_t* server
    }
    
    data_output_t <|-- data_output_json_t
    data_output_t <|-- data_output_csv_t
    data_output_t <|-- data_output_kv_t
    data_output_t <|-- data_output_mqtt_t
    data_output_t <|-- data_output_influx_t
    data_output_t <|-- data_output_http_t
    data_output_t <|-- data_output_trigger_t
    data_output_t <|-- data_output_rtltcp_t
```

Sources: [src/output_file.c:26-131](), [src/output_mqtt.c:250-261](), [src/output_influx.c:29-45](), [src/output_trigger.c:23-27](), [src/http_server.c:95-135](), [src/output_rtltcp.c:103-119]()

## Output Format Types

rtl_433 supports multiple output formats to suit different applications and integration needs. Each format processes the received data in a specific way.

| Format    | Description                                                  | Common Use Cases                                        |
|-----------|--------------------------------------------------------------|--------------------------------------------------------|
| `log`     | Human-readable logs with device information                  | Interactive usage, debugging                           |
| `kv`      | Key-value pairs format                                       | Simple parsing, shell scripts                          |
| `json`    | JSON format with full hierarchical data                      | Application integration, data processing               |
| `csv`     | Comma-separated values format with headers                   | Spreadsheet analysis, tabular data storage             |
| `mqtt`    | Message Queuing Telemetry Transport network protocol        | IoT integration, Home Assistant, automation systems    |
| `influx`  | InfluxDB line protocol for time-series database             | Data visualization, time-series analysis (Grafana)     |
| `syslog`  | System logging format                                        | Central log management, server monitoring              |
| `trigger` | Simple trigger mechanism writing "1" on event detection      | Hardware GPIO triggering, simple event notifications    |
| `rtl_tcp` | RTL-TCP compatible server format                            | Networking RTL-SDR data to other applications          |
| `http`    | HTTP API and web interface                                  | Web-based monitoring, RESTful API integration          |
| `null`    | Discards output                                             | Suppressing default output when using other formats    |

### JSON Format

The JSON format produces structured data that preserves the hierarchical nature of decoded information. It's suitable for machine-to-machine communication and application integration.

Example of JSON output:
```json
{"time":"2023-10-19 12:34:56","model":"LaCrosse-TX","id":123,"temperature_C":23.7,"humidity":65,"battery_ok":1}
```

Sources: [src/output_file.c:32-125]()

### CSV Format

CSV format generates tabular data with a header row, suitable for import into spreadsheets and databases. Column ordering is determined by the fields specified, with a default set if none are provided.

Sources: [src/output_file.c:257-372]()

### MQTT Format

MQTT is a lightweight messaging protocol designed for IoT devices. The MQTT output publishes decoded device data to topics on an MQTT broker, allowing integration with systems like Home Assistant and other automation platforms.

```mermaid
flowchart TD
    subgraph "MQTT Output Formats"
        EVENTS["events"] --> TOPIC1["base/events"]
        STATES["states"] --> TOPIC2["base/states"]
        DEVICES["devices"] --> TOPIC3["base/devices/model/id"]
    end
    
    subgraph "External Systems"
        TOPIC1 --> AUTOMATION["Automation Systems"]
        TOPIC2 --> HASS["Home Assistant"]
        TOPIC3 --> DASHBOARD["Dashboards"]
    end
```

Sources: [src/output_mqtt.c:250-407]()

### InfluxDB Format

The InfluxDB output formats data according to the InfluxDB line protocol, enabling direct insertion into an InfluxDB time-series database. It's particularly useful for time-series analysis and visualization through tools like Grafana.

Sources: [src/output_influx.c:29-45](), [src/output_influx.c:323-462]()

### HTTP Server

The HTTP server output provides both an API and a web interface. It supports multiple endpoints:

- `/`: Main web interface
- `/jsonrpc`: JSON-RPC API
- `/cmd`: Simple JSON command API
- `/events`: HTTP streaming API for JSON events
- `/stream`: HTTP streaming API for plain events
- `/api`: RESTful API
- WebSockets: Real-time bidirectional communication

```mermaid
flowchart LR
    subgraph "HTTP Server"
        WEB["Web Interface"] --> UI["/"]
        API["APIs"] --> JSONRPC["/jsonrpc"]
        API --> CMD["/cmd"]
        API --> REST["/api"]
        STREAM["Streaming"] --> SSE["/events"]
        STREAM --> PLAIN["/stream"]
        STREAM --> WS["WebSockets"]
    end
    
    CLIENTS["Client Applications"] --> HTTP["HTTP Server"]
```

Sources: [src/http_server.c:11-94](), [src/http_server.c:131-140]()

## Command Line Configuration

Output formats and destinations are specified using the `-F` command line option. Multiple outputs can be configured simultaneously.

```
-F <format>[:<file>] - Specify output format and destination
```

Common output format specifications:

```
-F json               # JSON to stdout
-F csv:data.csv       # CSV to file data.csv
-F mqtt://localhost   # MQTT to localhost broker
-F influx://db:8086   # InfluxDB to server
-F http               # Start HTTP server
-F null               # Discard output
```

Additional metadata can be added to output using the `-M` option:

```
-M time       # Add timestamp
-M protocol   # Add protocol number
-M level      # Add signal metrics
-M stats      # Add statistics
```

Sources: [README.md:80-91](), [conf/rtl_433.example.conf:182-216]()

## Output Destinations

rtl_433 supports multiple destination types for output data:

### Standard Output and Files

The simplest destination is standard output (stdout), which is the default for most formats. Data can also be redirected to files by appending a colon and filename to the format specifier.

Example:
```
-F json:data.json     # Write JSON data to data.json
-F csv:measurements.csv  # Write CSV data to measurements.csv
```

Sources: [src/output_file.c:406-429]()

### MQTT Broker

The MQTT output connects to an MQTT broker and publishes data to topics. The topic structure is configurable, and the output supports various options including username/password authentication, TLS encryption, and QoS settings.

Example:
```
-F mqtt://localhost:1883,user=user1,pass=password,retain=1
```

Topic structure:
- `<base>/events`: JSON event data
- `<base>/states`: JSON state data
- `<base>/devices/[type]/[model]/[id]`: Nested topic hierarchy

Sources: [src/output_mqtt.c:146-234](), [README.md:454-473]()

### InfluxDB Server

The InfluxDB output connects to an InfluxDB server and writes data in the InfluxDB line protocol format. It supports both InfluxDB 1.x and 2.0 servers.

Examples:
```
# InfluxDB 1.x
-F "influx://localhost:8086/write?db=rtl_433&u=user&p=pass"

# InfluxDB 2.0
-F "influx://localhost:9999/api/v2/write?org=myorg&bucket=rtl_433,token=authtoken"
```

Sources: [src/output_influx.c:123-181](), [README.md:202-205]()

### Syslog Server

The syslog output sends data to a syslog server, useful for central log management.

Example:
```
-F syslog:192.168.1.10:514
```

Sources: [src/output_udp.c:87-120](), [README.md:206-208]()

### HTTP Server

The HTTP server output starts a local web server that provides both a web interface and various API endpoints.

Example:
```
-F http:0.0.0.0:8433
```

Sources: [src/http_server.c:229-250](), [README.md:211-214]()

### RTL-TCP Server

The RTL-TCP output starts a server that emulates an RTL-TCP server, allowing other applications to connect to rtl_433 as if it were an RTL-SDR device.

Example:
```
-F rtl_tcp:localhost:1234
```

Sources: [src/output_rtltcp.c:101-145](), [README.md:209-210]()

## Data Processing Architecture

The following diagram illustrates how data flows through the output system:

```mermaid
flowchart TB
    subgraph "Device Decoders"
        D1["Device Decoder 1"]
        D2["Device Decoder 2"]
        D3["Device Decoder N"]
    end
    
    subgraph "Data Processing"
        DATA["data_t Structure Creation"]
        META["Metadata Addition"]
        CONVERT["Unit Conversion"]
    end
    
    subgraph "Output Handling"
        DISPATCH["Output Dispatch"]
        FMT1["Formatter 1"]
        FMT2["Formatter 2"]
        FMT3["Formatter N"]
    end
    
    subgraph "Destinations"
        DEST1["stdout/files"]
        DEST2["Network Services"]
        DEST3["Databases"]
        DEST4["Web Interfaces"]
    end
    
    D1 --> DATA
    D2 --> DATA
    D3 --> DATA
    DATA --> META
    META --> CONVERT
    CONVERT --> DISPATCH
    DISPATCH --> FMT1
    DISPATCH --> FMT2
    DISPATCH --> FMT3
    FMT1 --> DEST1
    FMT2 --> DEST2
    FMT3 --> DEST3
    FMT3 --> DEST4
```

Sources: [src/r_api.c:58-69](), [src/data.c:395-447]() 

## Integration with External Systems

The output systems enable rtl_433 to integrate with various external systems:

### Home Automation Integration

MQTT output is particularly suited for integration with home automation systems:

```mermaid
flowchart LR
    RTL["rtl_433"] -->|MQTT| BROKER["MQTT Broker"]
    BROKER --> HASS["Home Assistant"]
    BROKER --> NODE["Node-RED"]
    BROKER --> CUSTOM["Custom Scripts"]
```

Sources: [README.md:558-559](), [src/output_mqtt.c:189-214]()

### Monitoring and Visualization

InfluxDB output integrates with time-series databases and visualization tools:

```mermaid
flowchart LR
    RTL["rtl_433"] -->|InfluxDB| DB["InfluxDB"]
    DB --> GRAFANA["Grafana"]
    DB --> CHRONOGRAF["Chronograf"]
    DB --> ALERTS["Alert Systems"]
```

Sources: [src/output_influx.c:323-380](), [README.md:205]()

## Extending the Output System

Creating a new output format requires implementing the `data_output_t` interface. The process typically involves:

1. Creating a new struct that embeds `data_output_t`
2. Implementing all required callback functions
3. Creating an initialization function
4. Adding the new format to the command-line options

For example, to create a new output format:

```c
typedef struct {
    struct data_output output;
    // Format-specific fields
} data_output_new_t;

// Implement required callbacks
static void print_new_data(data_output_t *output, data_t *data, char const *format);
static void print_new_array(data_output_t *output, data_array_t *array, char const *format);
// etc.

// Create constructor
struct data_output *data_output_new_create(/* params */)
{
    data_output_new_t *new = calloc(1, sizeof(data_output_new_t));
    // Initialize and return
}
```

Sources: [src/output_file.c:394-429](), [src/output_trigger.c:45-58]()

## Conclusion

The output systems in rtl_433 provide a flexible framework for formatting and transmitting decoded device data to a wide range of destinations. The modular architecture allows for easy extension and customization, making rtl_433 suitable for various applications from simple logging to complex IoT integration.

For more information on integrating rtl_433 with other systems, see [Integration Examples](#8).

---

