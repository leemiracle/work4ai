<!-- source: DeepWiki mcp.deepwiki.com · repo MatthewKuKanich/CAN_Commander · extra page Writing CAN Messages · fetched 2026-11-16 -->

# Writing CAN Messages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino](ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino)

</details>



This document explains how to use the CAN Commander to create and transmit custom CAN messages to a CAN bus. This functionality allows you to craft specific CAN frames with custom identifiers, data length codes, and payloads, then send them at configurable frequencies.

For information about interpreting received CAN messages, see [Reading CAN Traffic](#2.1.1).

## Selecting CAN Write Mode

The CAN Commander provides a dedicated mode for writing CAN messages. When the device starts up, it presents a mode selection menu:

```
Select mode:
1: CAN Read All Traffic
2: CAN Write
3: CAN Speedtest
4: CAN Read Filtered Traffic
5: Filter and Track CAN Values
6: Diagnostics and PID Manager
```

To access the CAN Write functionality, select option `2`.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:86-92](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:107-113]()

## Message Construction Process

After selecting the CAN Write mode, the system will guide you through preparing a custom CAN message through a series of prompts to define the message components.

CAN Message Construction Flowchart:
```mermaid
graph TD
    title["Message Construction Process"]
    start["MODE_WRITE Selected"] --> prepareFunction["prepareCanWrite() function"]
    prepareFunction --> enterID["Enter CAN ID (HEX)"]
    enterID --> enterDLC["Enter DLC (0-8)"]
    enterDLC --> dataLoop["For each byte i < DLC"]
    dataLoop --> enterByte["Enter data byte i (HEX)"]
    enterByte --> loopCheck{"More bytes?"}
    loopCheck -->|"Yes"| dataLoop
    loopCheck -->|"No"| ready["Message Ready"]
    ready --> sendMsg["Ready to send message"]
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:421-475]()

### CAN ID

The CAN ID (identifier) defines which devices on the bus should process the message. The prompt will ask:

```
Enter CAN ID in HEX:
```

Enter the ID in hexadecimal format (e.g., `7E0` for a standard OBD-II request). The CAN Commander supports both standard (11-bit) and extended (29-bit) CAN identifiers.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:435-443]()

### Data Length Code (DLC)

The DLC specifies how many data bytes the message contains (0-8). The prompt will ask:

```
Enter CAN DLC:
```

Enter the DLC as a decimal number.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:446-454]()

### Data Bytes

For each byte (up to the DLC value), you'll be prompted to enter the data in hexadecimal:

```
Enter DATA byte 0 in HEX:
Enter DATA byte 1 in HEX:
...
```

Once all data bytes are entered, the system will confirm that the custom message has been prepared.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:457-472]()

## CAN Message Structure

The CAN messages in the CAN Commander are represented using the `can_frame` structure:

```mermaid
classDiagram
    class "can_frame" {
        uint32_t can_id
        uint8_t can_dlc
        uint8_t data[8]
    }
```

- `can_id`: The CAN identifier (11-bit standard or 29-bit extended)
- `can_dlc`: Data Length Code (0-8 bytes)
- `data`: Array of data bytes (up to 8 bytes)

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:49]()

## Setting Message Frequency

After preparing the message, the CAN Commander will prompt you to set the transmission frequency:

```
Enter CAN Write Speed (messages/s):
```

Enter a decimal number for the desired frequency (e.g., `10` for 10 messages per second).

The system calculates the appropriate delay between messages using:
```
int messageDelay = 1000 / messageFrequency;
```

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:482-495]()

## Message Transmission Process

CAN Write Message Transmission Flowchart:
```mermaid
graph TD
    start["canWrite() function"] --> frequency["Enter message frequency"]
    frequency --> calculate["Calculate delay = 1000/frequency"]
    calculate --> loop["Enter continuous sending loop"]
    loop --> send["mcp2515.sendMessage(&canMsg)"]
    send --> delay["delay(messageDelay)"]
    delay --> checkSerial{"Serial.available()?"}
    checkSerial -->|"No"| loop
    checkSerial -->|"Yes"| readCommand["Read command"]
    readCommand --> checkStop{"command == 's'?"}
    checkStop -->|"No"| loop
    checkStop -->|"Yes"| reset["resetDevice()"]
```

Once the frequency is set, the system will continuously:
1. Send the CAN message
2. Wait for the calculated delay period
3. Check if the stop command has been received
4. Repeat if no stop command is detected

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:496-512]()

## Stopping Transmission

To stop the continuous transmission of messages, send the character `s` through the serial connection. This will trigger the `resetDevice()` function, which uses the watchdog timer to reset the Arduino and return to the mode selection menu.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:504-510](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:222-230]()

## CAN Write In System Context

CAN Writer System Integration:
```mermaid
graph TD
    user["User"] <--> serial["Serial Interface"]
    serial <--> arduino["Arduino Controller"]
    arduino <--> mcp2515["MCP2515 CAN Controller"]
    mcp2515 <--> canbus["CAN Bus"]
    canbus <--> vehicle["Vehicle/ECU"]
    
    arduino --> currentMode["currentMode (MODE_WRITE)"]
    currentMode --> writeFunction["canWrite() function"]
    writeFunction --> canMsg["struct can_frame canMsg"]
    writeFunction --> sendMessage["mcp2515.sendMessage()"]
    sendMessage --> mcp2515
```

The CAN Write functionality is one of six operational modes in the CAN Commander system, represented by `MODE_WRITE` in the code's `enum Mode`. When this mode is active, the `canWrite()` function is called from the main loop, which repeatedly sends the prepared CAN message at the specified frequency.

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:52-61](), [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:166-168]()

## Example Usage

Here's an example of writing a standard OBD-II diagnostic request for engine RPM (PID 0x0C):

1. Select mode `2` (CAN Write)
2. Enter CAN ID: `7DF` (standard OBD-II request ID)
3. Enter DLC: `8` (standard OBD-II request length)
4. Enter DATA bytes:
   - Byte 0: `02` (number of additional data bytes)
   - Byte 1: `01` (service 01 - current data)
   - Byte 2: `0C` (PID for engine RPM)
   - Bytes 3-7: `00` (padding bytes)
5. Enter message frequency: `5` (5 messages per second)

The system will then send this RPM request 5 times per second until you send the stop command `s`.

## Practical Applications

Common uses for the CAN Write functionality include:

| Application | Description | Example Message |
|-------------|-------------|----------------|
| ECU Testing | Send diagnostic queries to vehicle ECUs | ID: 7DF, Data: 02 01 0C 00 00 00 00 00 |
| Simulation | Simulate missing ECUs in a test environment | ID: 7E8, Data: 03 41 0C 0F A0 00 00 00 |
| Fuzzing | Test ECU resilience by sending various data patterns | ID: 7DF, Data: 02 01 FF 00 00 00 00 00 |
| Reverse Engineering | Replay captured messages to observe system response | ID: 620, Data: 10 A0 FF 00 00 00 00 00 |

Sources: [ArduinoEnvironment/code/CAN_Commander/CAN_Commander.ino:595-606]()

## Conclusion

The CAN Write feature provides a flexible way to construct and transmit custom CAN messages. This allows for both testing and interaction with CAN bus systems. By setting appropriate message frequencies, you can simulate normal bus traffic or perform rapid testing of device responses.

---

