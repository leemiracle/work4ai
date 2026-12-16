<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · page 6 CAN Bus Testing · fetched 2026-11-16 -->

# CAN Bus Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/motor_tester/system.kcd](examples/motor_tester/system.kcd)
- [tests/test_tester.py](tests/test_tester.py)

</details>



## Purpose and Scope

This document describes how to use cantools for testing Controller Area Network (CAN) bus systems. The testing functionality allows developers to simulate nodes in a CAN network, send and receive messages, and verify expected behavior. This page focuses on the `Tester` class in cantools, which provides a comprehensive API for CAN bus testing.

For related functionality like monitoring CAN bus traffic, see [Monitor Command](#4.2), or for visualizing CAN data, see [Plot Command](#4.3).

## Overview of CAN Bus Testing

The cantools package includes a testing framework that enables automated testing of CAN bus systems. The framework allows you to:

- Simulate a node in a CAN network
- Send predefined or custom CAN messages
- Verify received messages against expected values
- Manage periodic messages
- Process incoming messages with custom callbacks

This functionality is particularly useful for testing ECUs (Electronic Control Units) and other CAN-enabled devices in a controlled environment.

```mermaid
graph TD
    subgraph "Testing Framework"
        T["Tester"]
        DB["Database"]
        CB["CAN Bus Interface"]
    end
    
    subgraph "DUT (Device Under Test)"
        DUT["CAN Node"]
    end
    
    T -->|"1. sends messages"| CB
    CB -->|"2. transmits to"| DUT
    DUT -->|"3. responds with messages"| CB
    CB -->|"4. returns to"| T
    T -->|"5. verifies against"| DB
```

Sources: [tests/test_tester.py:54-61]()

## The Tester Class

The core of CAN bus testing in cantools is the `Tester` class. This class provides methods for interacting with a CAN bus and a device under test (DUT).

```mermaid
classDiagram
    class Tester {
        +__init__(dut_name, database, can_bus, bus_name, on_message, decode_choices, scaling, strict)
        +start()
        +stop()
        +send(message_name, signals)
        +expect(message_name, signals, timeout, discard_other_messages)
        +flush_input()
        +enable(message_name)
        +disable(message_name)
        -messages
    }
    
    Tester --> "1" Database: references
    Tester --> "1" CanBus: communicates through
    Database --> "*" Message: contains
    Message --> "*" Signal: contains
```

Sources: [tests/test_tester.py:55-61](), [tests/test_tester.py:223-243](), [tests/test_tester.py:139-196]()

### Initialization Parameters

When creating a `Tester` instance, you need to provide several parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `dut_name` | string | Name of the device under test (must exist in the database) |
| `database` | Database | CAN database containing message and signal definitions |
| `can_bus` | BusABC | CAN bus interface (from python-can) |
| `bus_name` | string | Name of the bus in the database to use |
| `on_message` | function | Optional callback function for received messages |
| `decode_choices` | bool | Whether to decode choices as strings |
| `scaling` | bool | Whether to apply signal scaling |
| `strict` | bool | Whether to enforce strict signal range validation |

Sources: [tests/test_tester.py:49-61](), [tests/test_tester.py:276-346]()

## Setting Up a Tester

To use the `Tester` class, you first need to:

1. Load a CAN database containing message and signal definitions
2. Create a CAN bus interface
3. Initialize the `Tester` with appropriate parameters
4. Start the tester

```python
# Load database
database = cantools.db.load_file('system.kcd')

# Create CAN bus interface
can_bus = can.interface.Bus('vcan0', bustype='socketcan')

# Initialize tester
tester = cantools.tester.Tester('Controller',  # DUT name
                               database,
                               can_bus,
                               'MainBus',      # Bus name
                               on_message=None,
                               decode_choices=False,
                               scaling=False)

# Start the tester
tester.start()
```

Sources: [tests/test_tester.py:49-61](), [tests/test_tester.py:74](), [tests/test_tester.py:223]()

## CAN Testing Workflow

The typical workflow for CAN bus testing involves:

```mermaid
flowchart TD
    A["1. Initialize Tester"] --> B["2. Start Tester"]
    B --> C["3. Configure Messages"]
    C --> D["4. Send Messages"]
    D --> E["5. Expect Responses"]
    E --> F{More Tests?}
    F -->|Yes| D
    F -->|No| G["6. Stop Tester"]
    
    subgraph "Message Handling" 
        D1["send()"] --> D
        E1["expect()"] --> E
        C1["enable()/disable()"] --> C
    end
```

Sources: [tests/test_tester.py:72-91](), [tests/test_tester.py:139-196](), [tests/test_tester.py:217-243]()

## Key Features

### Accessing and Modifying Messages

The `Tester` class provides access to message signals through a dictionary-like interface:

```python
# Get all signals in a message
message_signals = tester.messages['MessageName']

# Get a specific signal value
signal_value = tester.messages['MessageName']['SignalName']

# Set a signal value
tester.messages['MessageName']['SignalName'] = new_value

# Update multiple signals at once
tester.messages['MessageName'].update({'Signal1': value1, 'Signal2': value2})
```

The `messages` attribute contains all messages that the tester can send, with their current signal values.

Sources: [tests/test_tester.py:92-111]()

### Sending Messages

To send a CAN message, use the `send()` method:

```python
# Send a message with current signal values
tester.send('MessageName')

# Send a message with specific signal values
tester.send('MessageName', {'SignalName': value})
```

The `send()` method sends a single message on the CAN bus. If signal values are provided, they are used for the message. Otherwise, the current signal values are used.

Sources: [tests/test_tester.py:217-243]()

### Expecting Messages

To wait for and validate received messages, use the `expect()` method:

```python
# Wait for any instance of a message
message = tester.expect('MessageName')

# Wait for a message with specific signal values
message = tester.expect('MessageName', {'SignalName': expected_value})

# Wait for a message with timeout
message = tester.expect('MessageName', timeout=1.0)

# Wait for a message without discarding other messages
message = tester.expect('MessageName', discard_other_messages=False)
```

The `expect()` method waits for a message on the CAN bus and returns its decoded signals. It can optionally filter for specific signal values and timeout after a specified period.

Sources: [tests/test_tester.py:139-196]()

### Managing Periodic Messages

The `Tester` class can send messages periodically, which is useful for simulating real CAN bus traffic:

```python
# Enable periodic message
tester.enable('PeriodicMessageName')

# Disable periodic message
tester.disable('PeriodicMessageName')
```

Periodic messages are defined in the CAN database with an interval property. They are automatically sent at the specified interval when enabled.

Sources: [tests/test_tester.py:113-138](), [examples/motor_tester/system.kcd:12-26]()

### Processing Received Messages

You can process all received messages using a callback function:

```python
def on_message(decoded_message):
    print(f"Received {decoded_message.name} with signals {decoded_message.signals}")

tester = cantools.tester.Tester('NodeName', database, can_bus, 'BusName', 
                               on_message=on_message)
```

The callback function is called for each received message that belongs to a node other than the DUT.

Sources: [tests/test_tester.py:349-378]()

### Flushing Input

To clear the input queue of any pending messages:

```python
tester.flush_input()
```

This is useful when you want to ensure that you're only processing new messages.

Sources: [tests/test_tester.py:200-215]()

## Example Test Scenario

Here's an example of a complete test scenario for a motor controller:

```python
# Load database
database = cantools.db.load_file('system.kcd')
can_bus = can.interface.Bus('vcan0', bustype='socketcan')

# Initialize tester to simulate the Controller node
tester = cantools.tester.Tester('Controller', database, can_bus, 'MainBus')
tester.start()

# Set motor speed
tester.send('MotorControl', {'Speed': 1500})  # RPM

# Wait for status response
motor_status = tester.expect('MotorStatus', timeout=1.0)
if motor_status:
    print(f"Motor speed: {motor_status['Speed']} RPM")
    print(f"Motor load: {motor_status['Load']}%")

# Clean up
tester.stop()
```

This example shows a basic test case where a controller sends a speed command to a motor and then waits for a status response.

Sources: [examples/motor_tester/system.kcd:7-41]()

## Best Practices

1. **Clean termination**: Always call `stop()` at the end of your tests to properly clean up resources.
2. **Timeout handling**: Use appropriate timeouts with `expect()` to prevent your tests from hanging indefinitely.
3. **Error handling**: Check for `None` return values from `expect()` to detect timeout conditions.
4. **Message filtering**: Use signal filtering with `expect()` to ensure you're receiving the exact message you're looking for.
5. **Bus configuration**: Use a suitable CAN bus interface (like SocketCAN for Linux) that matches your testing environment.

Sources: [tests/test_tester.py:82-90](), [tests/test_tester.py:164-173]()

## Limitations

- The `Tester` class requires that the DUT and bus names exist in the provided database.
- Signal values are checked against their defined ranges when `strict` is set to `True` (default).
- The CAN bus interface must implement the `BusABC` interface from the python-can library.

Sources: [tests/test_tester.py:276-290](), [tests/test_tester.py:318-347]()

---

