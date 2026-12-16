<!-- source: DeepWiki mcp.deepwiki.com · repo merbanan/rtl_433 · page 8 Integration Examples · fetched 2026-11-16 -->

# Integration Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mqtt_rtl_433_test_client.py](examples/mqtt_rtl_433_test_client.py)
- [examples/rtl_433_collectd_pipe.py](examples/rtl_433_collectd_pipe.py)
- [examples/rtl_433_graphite_relay.py](examples/rtl_433_graphite_relay.py)
- [examples/rtl_433_json_to_rtlwmbus.py](examples/rtl_433_json_to_rtlwmbus.py)
- [examples/rtl_433_mqtt_hass.py](examples/rtl_433_mqtt_hass.py)
- [examples/rtl_433_mqtt_relay.py](examples/rtl_433_mqtt_relay.py)
- [examples/rtl_433_statsd_pipe.py](examples/rtl_433_statsd_pipe.py)
- [examples/rtl_433_statsd_relay.py](examples/rtl_433_statsd_relay.py)
- [src/http_server.c](src/http_server.c)
- [src/output_file.c](src/output_file.c)
- [src/output_influx.c](src/output_influx.c)
- [src/output_mqtt.c](src/output_mqtt.c)
- [src/output_rtltcp.c](src/output_rtltcp.c)
- [src/output_trigger.c](src/output_trigger.c)
- [src/output_udp.c](src/output_udp.c)
- [tests/symbolizer.py](tests/symbolizer.py)

</details>



This page documents the various ways to integrate rtl_433 with other systems for data storage, visualization, automation, and analysis. rtl_433 provides both built-in output methods and example integration scripts for connecting with a wide range of external systems.

For specific details on integrating rtl_433 with Home Assistant, see [Home Assistant Integration](#8.1).

## Built-in Output Systems

rtl_433 includes several built-in output methods that can be activated using the `-F` command-line option. These allow data to be sent directly to various destinations without additional scripts.

### MQTT Output

The MQTT output publishes decoded data to an MQTT broker using a configurable topic structure. This is particularly useful for home automation systems and IoT applications.

**Example Commands:**
```
rtl_433 -F mqtt://localhost:1883
rtl_433 -F "mqtt://username:password@localhost:1883,retain=1,devices=rtl_433/[/model]/[channel:0]/[id]"
```

**Features:**
- Device-specific topics
- Event and state topics
- TLS encryption
- Username/password authentication
- Availability tracking via Last Will and Testament (LWT)

Sources: [src/output_mqtt.c:251-267](), [src/output_mqtt.c:536-556]()

### HTTP Server

rtl_433 can run an embedded HTTP server to expose data via various APIs and allow control of the application through REST-like endpoints.

**Example Command:**
```
rtl_433 -F http
```

**Endpoints:**
- `/events`: HTTP chunked streaming of JSON events
- `/stream`: HTTP plain streaming of JSON events
- `/jsonrpc`: JSON-RPC API
- `/cmd`: Simple JSON command API
- WebSocket API for bidirectional communication

Sources: [src/http_server.c:12-94](), [src/http_server.c:690-715]()

### InfluxDB Output

The InfluxDB output writes data directly to an InfluxDB database, which is ideal for time-series data storage and visualization with tools like Grafana.

**Example Command:**
```
rtl_433 -F "influx://localhost:8086/write?org=myorg&bucket=mybucket,token=mytoken"
```

**Features:**
- Direct write to InfluxDB HTTP API
- TLS encryption
- Authentication via token
- Automatic conversion of rtl_433 data to InfluxDB line protocol

Sources: [src/output_influx.c:123-182](), [src/output_influx.c:473-557]()

### UDP Output

rtl_433 can send data as UDP syslog messages, which can be received by syslog collectors or custom scripts.

**Example Command:**
```
rtl_433 -F syslog:127.0.0.1:1433
```

**Features:**
- Syslog format (RFC 5424)
- Custom UDP port
- Broadcast messages

Sources: [src/output_udp.c:87-155](), [src/output_udp.c:209-247]()

### File Outputs

rtl_433 can write data to files in various formats, including JSON and key-value pairs.

**Example Commands:**
```
rtl_433 -F json:data.json
rtl_433 -F kv:data.txt
```

**Formats:**
- JSON format
- Key-value format
- CSV format

Sources: [src/output_file.c:133-152](), [src/output_file.c:347-391]()

### RTL TCP Output

rtl_433 can act as an rtl_tcp server, allowing other applications to connect to it and receive raw IQ samples.

**Example Command:**
```
rtl_433 -F rtltcp:1234
```

**Features:**
- Acting as an rtl_tcp server
- Multiple client connections
- Client control of SDR parameters (optional)

Sources: [src/output_rtltcp.c:95-120](), [src/output_rtltcp.c:519-552]()

## Integration Scripts

rtl_433 includes several example scripts that demonstrate how to integrate with various systems. These scripts can be found in the `examples` directory of the project.

### MQTT Integration

#### Home Assistant MQTT Auto-Discovery

The `rtl_433_mqtt_hass.py` script facilitates integration with Home Assistant by publishing MQTT auto-discovery topics. For full details, see [Home Assistant Integration](#8.1).

#### General MQTT Relay

The `rtl_433_mqtt_relay.py` script demonstrates a general MQTT integration pattern. It listens for rtl_433 data on a UDP socket and republishes it to MQTT topics.

**Setup:**
1. Run rtl_433 with UDP output: `rtl_433 -F syslog:127.0.0.1:1433`
2. Run the relay script: `python rtl_433_mqtt_relay.py`

**Features:**
- Receiving rtl_433 data via UDP syslog
- Publishing to MQTT topics based on device model and ID/channel
- Deduplication of repeated messages
- Publishing individual data points to separate topics
- Publishing the raw JSON to a single topic

Sources: [examples/rtl_433_mqtt_relay.py:167-228]()

#### MQTT Test Client

The `mqtt_rtl_433_test_client.py` script demonstrates how to consume rtl_433 data from MQTT and display it in a console application.

**Features:**
- Subscribing to rtl_433 MQTT topics
- Parsing and displaying device data
- Tracking device state over time
- Marking new and stale data

Sources: [examples/mqtt_rtl_433_test_client.py:33-97]()

### Monitoring System Integration

Several scripts demonstrate how to integrate rtl_433 with monitoring and metrics systems:

#### StatsD Integration

**Pipe Method:**
The `rtl_433_statsd_pipe.py` script receives rtl_433 JSON data via stdin pipe and forwards metrics to StatsD.

**Setup:**
```
rtl_433 -F json | python rtl_433_statsd_pipe.py
```

Sources: [examples/rtl_433_statsd_pipe.py:15-56]()

**Relay Method:**
The `rtl_433_statsd_relay.py` script receives rtl_433 data via UDP syslog and forwards metrics to StatsD.

**Setup:**
1. Run rtl_433 with UDP output: `rtl_433 -F syslog:127.0.0.1:1433`
2. Run the relay script: `python rtl_433_statsd_relay.py`

Sources: [examples/rtl_433_statsd_relay.py:17-74]()

#### Graphite Integration

The `rtl_433_graphite_relay.py` script receives rtl_433 data via UDP syslog and forwards metrics to Graphite.

**Setup:**
1. Run rtl_433 with UDP output: `rtl_433 -F syslog:127.0.0.1:1433`
2. Run the relay script: `python rtl_433_graphite_relay.py`

Sources: [examples/rtl_433_graphite_relay.py:25-49](), [examples/rtl_433_graphite_relay.py:68-94]()

## Integration Architecture

### Output System Overview

The following diagram illustrates the various output systems and integration paths available with rtl_433:

```mermaid
graph TD
    rtl433["rtl_433"]
    
    subgraph "Built-in Output Methods"
        mqtt["MQTT Output\n(output_mqtt.c)"]
        http["HTTP Server\n(http_server.c)"]
        influx["InfluxDB Output\n(output_influx.c)"]
        udp["UDP Output\n(output_udp.c)"]
        file["File Output\n(output_file.c)"]
        rtltcp["RTL_TCP Server\n(output_rtltcp.c)"]
        trigger["Trigger Output\n(output_trigger.c)"]
    end
    
    subgraph "Integration Scripts"
        hass_mqtt["Home Assistant MQTT\n(rtl_433_mqtt_hass.py)"]
        mqtt_relay["MQTT Relay\n(rtl_433_mqtt_relay.py)"]
        statsd_pipe["StatsD Pipe\n(rtl_433_statsd_pipe.py)"]
        statsd_relay["StatsD Relay\n(rtl_433_statsd_relay.py)"]
        graphite_relay["Graphite Relay\n(rtl_433_graphite_relay.py)"]
        collectd_pipe["Collectd Pipe\n(rtl_433_collectd_pipe.py)"]
        rtlwmbus["rtlwmbus Converter\n(rtl_433_json_to_rtlwmbus.py)"]
    end
    
    subgraph "External Systems"
        mqtt_broker["MQTT Broker"]
        hass["Home Assistant"]
        grafana["Grafana"]
        db["Databases"]
        statsd["StatsD"]
        graphite["Graphite"]
        collectd["Collectd"]
        wmbus["Wireless M-Bus"]
    end
    
    rtl433 --> mqtt
    rtl433 --> http
    rtl433 --> influx
    rtl433 --> udp
    rtl433 --> file
    rtl433 --> rtltcp
    rtl433 --> trigger
    
    mqtt --> mqtt_broker
    mqtt_broker --> hass_mqtt
    hass_mqtt --> mqtt_broker
    mqtt_broker --> hass
    
    udp --> mqtt_relay
    mqtt_relay --> mqtt_broker
    
    udp --> statsd_relay
    statsd_relay --> statsd
    
    udp --> graphite_relay
    graphite_relay --> graphite
    
    file --> statsd_pipe
    statsd_pipe --> statsd
    
    file --> collectd_pipe
    collectd_pipe --> collectd
    
    file --> rtlwmbus
    rtlwmbus --> wmbus
    
    influx --> db
    db --> grafana
    statsd --> grafana
    graphite --> grafana
```

Sources: [src/output_mqtt.c](), [src/http_server.c](), [src/output_influx.c](), [src/output_udp.c](), [examples/rtl_433_mqtt_hass.py](), [examples/rtl_433_graphite_relay.py]()

### Data Flow Patterns

The following diagram shows the common data flow patterns when integrating rtl_433 with other systems:

```mermaid
flowchart LR
    rtl433["rtl_433"]
    
    subgraph "Direct Output"
        direct_mqtt["MQTT\nOutput"]
        direct_http["HTTP\nServer"]
        direct_influx["InfluxDB\nOutput"]
        direct_udp["UDP\nOutput"]
        direct_file["File\nOutput"]
    end
    
    subgraph "Script Processing"
        pipe["Pipe to\nScript"]
        relay["Network\nRelay Script"]
    end
    
    subgraph "Storage & Visualization"
        mqtt_broker["MQTT\nBroker"]
        influx_db["InfluxDB"]
        statsd["StatsD"]
        graphite["Graphite"]
        file_storage["File\nStorage"]
    end
    
    subgraph "Applications"
        automation["Home\nAutomation"]
        dashboards["Dashboards"]
        alerts["Alerts &\nNotifications"]
        analysis["Data\nAnalysis"]
    end
    
    rtl433 --> direct_mqtt
    rtl433 --> direct_http
    rtl433 --> direct_influx
    rtl433 --> direct_udp
    rtl433 --> direct_file
    
    rtl433 --"| (stdout)"--> pipe
    direct_udp --> relay
    
    direct_mqtt --> mqtt_broker
    direct_influx --> influx_db
    pipe --> statsd
    pipe --> graphite
    relay --> statsd
    relay --> graphite
    relay --> mqtt_broker
    direct_file --> file_storage
    
    mqtt_broker --> automation
    influx_db --> dashboards
    statsd --> dashboards
    graphite --> dashboards
    mqtt_broker --> alerts
    file_storage --> analysis
```

Sources: [examples/rtl_433_statsd_pipe.py](), [examples/rtl_433_graphite_relay.py](), [examples/rtl_433_mqtt_relay.py]()

### Home Assistant Integration Flow

The following sequence diagram illustrates the data flow when using the MQTT auto-discovery with Home Assistant:

```mermaid
sequenceDiagram
    participant rtl433 as "rtl_433"
    participant mqtt as "MQTT Broker"
    participant hass_script as "rtl_433_mqtt_hass.py"
    participant hass as "Home Assistant"
    
    rtl433->>mqtt: Publish device data to rtl_433/events
    mqtt->>hass_script: Forward device data
    
    Note over hass_script: Create auto-discovery config
    Note over hass_script: Map rtl_433 fields to HA entities
    
    hass_script->>mqtt: Publish discovery topics to homeassistant/...
    mqtt->>hass: Forward discovery topics
    
    Note over hass: Auto-configure entities
    
    hass->>mqtt: Subscribe to device data topics
    mqtt->>hass: Forward device data
    
    Note over hass: Update entity states
```

Sources: [examples/rtl_433_mqtt_hass.py:857-886](), [examples/rtl_433_mqtt_hass.py:970-1010]()

## Common Integration Techniques

### Piping Data to Scripts

One of the simplest integration methods is to pipe rtl_433's output to a script:

```
rtl_433 -F json | python my_script.py
```

This pattern is used by several of the example scripts, such as `rtl_433_statsd_pipe.py` and `rtl_433_collectd_pipe.py`. It's simple to set up but requires rtl_433 and the script to run on the same machine.

### Using Network Protocols

Another common pattern is to use network protocols (MQTT, UDP, HTTP) to send data from rtl_433 to other systems:

```
rtl_433 -F mqtt://localhost:1883
rtl_433 -F syslog:127.0.0.1:1433
rtl_433 -F http
```

This pattern allows rtl_433 to run on one machine and send data to another. It's more flexible but requires network configuration.

### Database Storage

For long-term data storage and analysis, rtl_433 can send data directly to a database or to a system that will store the data:

```
rtl_433 -F "influx://localhost:8086/write?org=myorg&bucket=mybucket,token=mytoken"
```

This pattern is useful for creating historical records and visualizations with tools like Grafana.

## Advanced Integration Techniques

### Combining Multiple Output Methods

rtl_433 supports using multiple output methods simultaneously. For example, you can send data to both MQTT and InfluxDB:

```
rtl_433 -F mqtt://localhost:1883 -F "influx://localhost:8086/write?org=myorg&bucket=mybucket,token=mytoken"
```

This allows for flexible integration with multiple systems without duplicating the RF signal processing.

### Custom Data Processing

For more complex integration needs, you can create custom scripts that process rtl_433 data before sending it to other systems. This allows for:

- Filtering unwanted devices
- Transforming data formats
- Enriching data with additional information
- Conditional routing to different systems

The integration scripts in the examples directory demonstrate various data processing techniques:

| Script | Processing Technique | Example |
|--------|---------------------|---------|
| rtl_433_mqtt_hass.py | Field mapping | Maps `temperature_C` to temperature sensors |
| rtl_433_mqtt_relay.py | Deduplication | Skips repeated messages within a time window |
| rtl_433_graphite_relay.py | Data sanitization | Converts spaces and special characters in metric names |

### Integration-Specific Field Mapping 

Different integration systems have different requirements for field names and data formats. The rtl_433 integration scripts provide field mappings to facilitate this conversion:

```python
# Example from rtl_433_mqtt_hass.py
mappings = {
    "temperature_C": {
        "device_type": "sensor",
        "object_suffix": "T",
        "config": {
            "device_class": "temperature",
            "name": "Temperature",
            "unit_of_measurement": "°C",
            "value_template": "{{ value|float|round(1) }}",
            "state_class": "measurement"
        }
    },
    # ... more mappings ...
}
```

Sources: [examples/rtl_433_mqtt_hass.py:118-173]()

## Summary

rtl_433 provides a wide range of integration options, from built-in output methods to example scripts for common systems. By understanding these options and the common integration patterns, you can effectively incorporate rtl_433 into your monitoring, automation, or analysis system.

For specific instructions on integrating with Home Assistant, see [Home Assistant Integration](#8.1).

---

