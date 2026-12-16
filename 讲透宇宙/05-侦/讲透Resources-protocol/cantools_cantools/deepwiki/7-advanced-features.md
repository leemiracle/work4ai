<!-- source: DeepWiki mcp.deepwiki.com · repo cantools/cantools · page 7 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pythonpackage.yml](.github/workflows/pythonpackage.yml)
- [src/cantools/database/__init__.py](src/cantools/database/__init__.py)
- [tests/test_autosar.py](tests/test_autosar.py)
- [tests/test_logreader.py](tests/test_logreader.py)
- [tox.ini](tox.ini)

</details>



This page documents advanced features in the CANtools library that extend the core functionality for working with CAN databases and messages. The features described here are designed for users who need specialized capabilities beyond basic CAN message encoding and decoding.

For basic database handling, see [Database Handling](#2) and for message encoding and decoding basics, refer to [Message Encoding & Decoding](#3).

## Security Features

CANtools provides support for automotive security mechanisms defined by AUTOSAR standards, including End-to-End (E2E) protection and Secure OnBoard Communication (SecOC).

### End-to-End (E2E) Protection

E2E protection ensures data integrity between sender and receiver applications. CANtools supports two E2E profiles:

- **Profile 2**: A simple protection scheme using a CRC-8 that is suitable for small messages
- **Profile 5**: An enhanced protection scheme using CRC-16 that provides stronger integrity protection

```mermaid
sequenceDiagram
    participant "Sender" as S
    participant "E2E Protection" as E2E
    participant "CAN Bus" as C
    participant "E2E Verification" as E2EV
    participant "Receiver" as R
    
    S->>E2E: "Signal values"
    E2E->>E2E: "compute_profile2_crc()"
    E2E->>E2E: "apply_profile2_crc()"
    E2E->>C: "Protected message"
    C->>E2EV: "Protected message"
    E2EV->>E2EV: "check_profile2_crc()"
    E2EV->>R: "Verified signal values"
```

Example usage for E2E Profile 2:

```python
import cantools.autosar

# Load a database with E2E-protected messages
db = cantools.database.load_file('my_autosar_db.arxml')
message = db.get_message_by_name('ProtectedMessage')

# Check if message uses E2E protection (Profile 2)
if (message.autosar and message.autosar.e2e and 
    message.autosar.e2e.category in ['p2', 'Profile2']):
    
    # Apply protection to message data
    data = b'\x00\x51\x22'
    protected_data = cantools.autosar.apply_profile2_crc(data, message)
    
    # Verify protected message
    is_valid = cantools.autosar.check_profile2_crc(protected_data, message)
```

Similarly, for Profile 5:

```python
# Apply Profile 5 protection
if (message.autosar and message.autosar.e2e and 
    message.autosar.e2e.category == 'Profile5'):
    
    # Apply protection to message data
    data = b'\xff\xee\x22\x33'
    protected_data = cantools.autosar.apply_profile5_crc(data, message)
    
    # Verify protected message
    is_valid = cantools.autosar.check_profile5_crc(protected_data, message)
```

### Secure OnBoard Communication (SecOC)

SecOC is an AUTOSAR standard for secure communication that provides authentication and freshness protection. It adds authentication information to messages to ensure they come from a trusted source and haven't been tampered with.

```mermaid
graph TD
    subgraph "SecOC Structure"
        PDU["PDU (Protocol Data Unit)"]
        PDU --> Payload["Secured Payload"]
        PDU --> FV["Freshness Value<br/>(Truncated)"]
        PDU --> Auth["Authenticator<br/>(Truncated)"]
        
        subgraph "Authentication Process"
            FVGFull["Full Freshness Value"]
            Payload --> MAC["Authentication Algorithm"]
            FVGFull --> MAC
            MAC --> FullAuth["Full Authenticator"]
            FullAuth --> Auth
        end
        
        subgraph "Freshness"
            FVG["Freshness Algorithm"] --> FVGFull
            FVGFull --> FV
        end
    end
```

Example usage for SecOC:

```python
import cantools.autosar
from cantools.autosar.snakeauth import SnakeOilAuthenticator

# Load a database with SecOC-protected messages
db = cantools.database.load_file('my_autosar_db.arxml')
message = db.get_message_by_name('SecuredMessage')

# Check if message uses SecOC
if message.autosar and message.autosar.is_secured:
    # Create an authenticator
    auth = SnakeOilAuthenticator(secret="my_secret_key")
    
    # Get a freshness value (counter, timestamp, etc.)
    freshness_value = 0xCCCC
    
    # Raw message data
    raw_data = bytes([0x00] * message.length)
    
    # Apply authentication
    secured_data = cantools.autosar.apply_authenticator(
        raw_data, message, auth, freshness_value)
    
    # Verify the secured message
    is_authentic = cantools.autosar.verify_authenticator(
        secured_data, message, auth, freshness_value)
```

Sources: [tests/test_autosar.py:10-177]()

## Log Reading

CANtools provides a flexible log parsing system that supports various CAN log formats, enabling the analysis of CAN bus logs from different tools.

### Supported Log Formats

The logreader module can parse the following formats:

1. **candump Format**:
   - Standard candump output
   - Timestamped candump output
   - candump log file format

2. **PCAN Trace Format**:
   - Version 1.0, 1.1, 1.2, 1.3
   - Version 2.0, 2.1

```mermaid
graph TD
    subgraph "CANtools Log Reader"
        Parser["Parser"]
        Parser --> CandumpParser["Candump Format Parser"]
        Parser --> PCANParser["PCAN Format Parser"]
        
        CandumpParser --> Standard["Standard Candump"]
        CandumpParser --> Timestamped["Timestamped Candump"]
        CandumpParser --> LogFile["candump Log File"]
        
        PCANParser --> V10["PCAN Trace V1.0"]
        PCANParser --> V11["PCAN Trace V1.1"]
        PCANParser --> V12["PCAN Trace V1.2"]
        PCANParser --> V13["PCAN Trace V1.3"] 
        PCANParser --> V20["PCAN Trace V2.0"]
        PCANParser --> V21["PCAN Trace V2.1"]
    end
    
    Parser --> |"Returns"| CANFrame["CAN Frame Object"]
    
    CANFrame --> Channel["Channel"]
    CANFrame --> FrameID["Frame ID"]
    CANFrame --> Data["Data Bytes"]
    CANFrame --> Timestamp["Timestamp"]
```

### Timestamp Handling

The logreader supports three timestamp formats:

| Format | Description | Example |
|--------|-------------|---------|
| `MISSING` | No timestamp in the log | `vcan0 0C8 [8] F0 00 00 00 00 00 00 00` |
| `RELATIVE` | Seconds since start | `(012.831664) vcan0 1F4 [4] 01 02 03 04` |
| `ABSOLUTE` | Complete date and time | `(2020-12-19 12:04:45.485261) vcan0 0C8 [8] F0 00 00 00 00 00 00 00` |

### Using the Log Reader

```python
import cantools
import io

# From a file object
with open('can_log.txt', 'r') as logfile:
    parser = cantools.logreader.Parser(logfile)
    for frame in parser:
        print(f"ID: {frame.frame_id:X}, Data: {frame.data.hex()}")

# From a string
log_line = "(000.000000) vcan0 0C8 [8] F0 00 00 00 00 00 00 00"
parser = cantools.logreader.Parser()
frame = parser.parse(log_line)
if frame:
    print(f"Channel: {frame.channel}")
    print(f"Frame ID: 0x{frame.frame_id:X}")
    print(f"Data: {frame.data.hex()}")
    if frame.timestamp:
        print(f"Timestamp: {frame.timestamp}")
```

### Integration with Database Decoding

You can combine log reading with database decoding to interpret the CAN messages:

```python
import cantools

# Load the database
db = cantools.database.load_file('my_can_db.dbc')

# Parse a log file
with open('can_log.txt', 'r') as logfile:
    parser = cantools.logreader.Parser(logfile)
    
    for frame in parser:
        try:
            # Try to decode the message
            message = db.get_message_by_frame_id(frame.frame_id)
            decoded = message.decode(frame.data)
            print(f"Message: {message.name}, Data: {decoded}")
        except KeyError:
            # Unknown message ID
            print(f"Unknown message ID: 0x{frame.frame_id:X}")
        except Exception as e:
            # Other decoding errors
            print(f"Decoding error: {e}")
```

Sources: [tests/test_logreader.py:1-559]()

## Database Caching

CANtools supports database caching to improve performance when repeatedly loading the same database files. This is particularly useful for large databases or in applications that frequently reload databases.

```mermaid
flowchart TD
    Start["load_file() called"] --> CacheEnabled{"Is cache<br/>enabled?"}
    
    CacheEnabled -->|"Yes"| ComputeKey["Compute cache key"]
    ComputeKey --> CheckCache{"Is database<br/>in cache?"}
    
    CheckCache -->|"Yes"| ReturnCached["Return cached database"]
    CheckCache -->|"No"| LoadFile["Load database from file"]
    
    CacheEnabled -->|"No"| LoadFile
    
    LoadFile --> Parse["Parse database"]
    Parse --> StoreCache{"Is cache<br/>enabled?"}
    
    StoreCache -->|"Yes"| CacheDB["Store database in cache"]
    CacheDB --> ReturnNew["Return new database"]
    
    StoreCache -->|"No"| ReturnNew
```

### Enabling Caching

Database caching is disabled by default but can be enabled in two ways:

1. **Through the `cache_dir` parameter**:
   ```python
   import cantools
   
   # Enable caching to a specific directory
   db = cantools.database.load_file('my_large_database.dbc', 
                                    cache_dir='/path/to/cache')
   ```

2. **Through the `CANTOOLS_CACHE_DIR` environment variable**:
   ```bash
   # On Linux/macOS
   export CANTOOLS_CACHE_DIR=/path/to/cache
   
   # On Windows
   set CANTOOLS_CACHE_DIR=C:\path\to\cache
   ```

### Cache Key Generation

The cache key is generated based on:
- Database format (dbc, kcd, etc.)
- Encoding
- Frame ID mask
- Prune choices flag
- Strict flag
- Sort signals function/setting
- Filename
- File modification time

This ensures that if any of these parameters change, the cache will not be used and the database will be reloaded from the file.

### Cache Storage and Management

The cache is implemented using the `diskcache` library and stored in the specified directory. To clear the cache, simply delete the cache directory.

```python
import os
import shutil

# Clear the cache
cache_dir = os.environ.get('CANTOOLS_CACHE_DIR')
if cache_dir and os.path.exists(cache_dir):
    shutil.rmtree(cache_dir)
```

### Performance Considerations

Database caching provides significant performance improvements when:
- Loading large databases (with many messages and signals)
- Loading databases repeatedly in the same application
- Working with applications that need to reload databases frequently

Sources: [src/cantools/database/__init__.py:152-194]()

## Integration Between Advanced Features

These advanced features can be used in combination to create powerful CAN bus analysis and processing tools.

```mermaid
graph TD
    subgraph "CAN Database Workflow"
        LoadDB["Load Database<br/>(with Caching)"]
        LoadDB --> |"Get messages"| Msg["CAN Messages"]
        
        Msg --> SecMsg["Secured Messages"]
        Msg --> RegMsg["Regular Messages"]
        
        SecMsg --> E2E["Apply/Check E2E Protection"]
        SecMsg --> SecOC["Apply/Verify SecOC"]
        
        LogReader["Log Reader"]
        LogReader --> |"Parse"| Frames["CAN Frames"]
        
        Frames --> |"Decode using"| DB["Database"]
        
        RegMsg --> |"Used for decoding"| DB
        E2E --> |"Used for decoding"| DB
        SecOC --> |"Used for decoding"| DB
    end
```

### Example Workflow: Secured Message Analysis

```python
import cantools
import os

# Enable caching
os.environ['CANTOOLS_CACHE_DIR'] = '/tmp/cantools_cache'

# Load database with secured messages
db = cantools.database.load_file('secured_database.arxml')

# Set up authenticator
from cantools.autosar.snakeauth import SnakeOilAuthenticator
auth = SnakeOilAuthenticator(secret="my_secret_key")

# Parse log file
with open('can_log.txt', 'r') as logfile:
    parser = cantools.logreader.Parser(logfile)
    
    for frame in parser:
        try:
            # Get the message definition
            message = db.get_message_by_frame_id(frame.frame_id)
            
            # Check if it's a secured message
            if message.autosar and message.autosar.is_secured:
                # Verify authenticity (using current counter for simplicity)
                freshness_value = 0x1234  # In real use, this would be synchronized
                if cantools.autosar.verify_authenticator(frame.data, message, auth, freshness_value):
                    print(f"Authentic message: {message.name}")
                    # Decode the message
                    decoded = message.decode(frame.data)
                    print(f"Data: {decoded}")
                else:
                    print(f"WARNING: Failed authentication for {message.name}")
            else:
                # Regular message
                decoded = message.decode(frame.data)
                print(f"Message: {message.name}, Data: {decoded}")
                
                # Check E2E if applicable
                if message.autosar and message.autosar.e2e:
                    if message.autosar.e2e.category in ['p2', 'Profile2']:
                        if cantools.autosar.check_profile2_crc(frame.data, message):
                            print("E2E check passed")
                        else:
                            print("WARNING: E2E check failed")
                    
        except KeyError:
            print(f"Unknown message ID: 0x{frame.frame_id:X}")
        except Exception as e:
            print(f"Error processing frame: {e}")
```

Sources: 
- [src/cantools/database/__init__.py:152-194]()
- [tests/test_autosar.py:10-177]()
- [tests/test_logreader.py:1-559]()

---

