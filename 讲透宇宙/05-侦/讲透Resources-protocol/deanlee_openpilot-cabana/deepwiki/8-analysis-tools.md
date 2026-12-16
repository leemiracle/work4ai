<!-- source: DeepWiki mcp.deepwiki.com · repo deanlee/openpilot-cabana · page 8 Analysis Tools · fetched 2026-11-16 -->

# Analysis Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tools/findsignal.cc](src/tools/findsignal.cc)
- [src/tools/findsignal.h](src/tools/findsignal.h)
- [src/tools/findsimilarbits.h](src/tools/findsimilarbits.h)

</details>



The Analysis Tools in Cabana provide specialized interfaces for discovering and reverse-engineering signals within the CAN bus traffic. While the **Message Inspector** allows for deep dives into specific known or suspected messages, these tools allow users to scan across the entire bus (or specific subsets) to find patterns, correlations, and values that match real-world vehicle behaviors.

These tools are primarily implemented as standalone dialogs accessible via the main application menu:
*   `FindSignalDlg`: Used for iterative filtering of potential signals based on value changes.
*   `FindSimilarBitsDlg`: Used for identifying bit-level correlations between different CAN messages.

### Discovery Workflow

The discovery process typically involves observing a physical change in the vehicle (e.g., pressing a button, changing a temperature setting) and using these tools to isolate which bits in which messages represent that physical state.

#### Analysis Tools Relationship
The following diagram illustrates how the analysis tools interface with the core data streams and the UI.

```mermaid
graph TD
    subgraph "UI Layer"
        FS["FindSignalDlg [src/tools/findsignal.h]"]
        FSB["FindSimilarBitsDlg [src/tools/findsimilarbits.h]"]
    end

    subgraph "Data & Logic"
        FSM["FindSignalModel [src/tools/findsignal.cc]"]
        SM["StreamManager [src/modules/system/stream_manager.h]"]
        AS["AbstractStream [src/modules/system/abstract_stream.h]"]
    end

    FS --> FSM
    FSM -- "queries" --> SM
    SM -- "manages" --> AS
    FSB -- "iterates events" --> AS
    
    FS -- "openMessage()" --> MW["MainWindow"]
    FSB -- "openMessage()" --> MW
```
**Sources:** [src/tools/findsignal.h:46-71](), [src/tools/findsimilarbits.h:11-34](), [src/tools/findsignal.cc:56-94]()

---

## Find Signal Tool

The **Find Signal** tool is an iterative scanner designed to find a needle in a haystack. It works by generating a massive list of hypothetical signals (based on user-defined size and endianness) and then "whittling down" the candidates through successive scans.

For example, a user might:
1.  **First Scan:** Look for all 8-bit signals that currently have a value of `1`.
2.  **Physical Action:** Press a button on the vehicle.
3.  **Next Scan:** Filter the previous results for signals that have now changed to `0`.

### Key Components
*   **`FindSignalModel`**: Manages the state of the search, including the `histories` list which allows for undoing a scan step if a filter was too aggressive [src/tools/findsignal.h:20-44]().
*   **`SearchSignal`**: A temporary structure representing a candidate signal, its current value, and its previous value for delta calculation [src/tools/findsignal.h:22-28]().
*   **Comparison Engine**: Supports absolute comparisons (Equal, Greater Than, Between) and relative comparisons (Increased, Decreased, Changed) [src/tools/findsignal.cc:174-188]().

For details, see [Find Signal Tool](#8.1).

**Sources:** [src/tools/findsignal.cc:16-51](), [src/tools/findsignal.h:20-44]()

---

## Find Similar Bits Tool

The **Find Similar Bits** tool is used to find correlations between a known bit and other bits across the entire CAN bus. This is particularly useful for discovering "echo" messages or signals that are logically linked but reside in different CAN IDs.

### Technical Logic
The tool operates on a mismatch percentage basis. Given a "source" bit (Bus, Address, Byte, and Bit index), it compares the state of that bit against every other bit in every other message at the same points in time [src/tools/findsimilarbits.h:25-26]().

| Feature | Description |
| :--- | :--- |
| **Source Selection** | Define the reference bit to compare against. |
| **Comparison Mode** | Search for bits that are either `Equal` or `Not Equal` (inverted logic). |
| **Mismatch %** | Calculates how often the target bit fails to match the source bit. |
| **Min Message Count** | Filters out infrequent messages to reduce noise. |

For details, see [Find Similar Bits Tool](#8.2).

**Sources:** [src/tools/findsimilarbits.h:11-35]()

---

## Tool Integration

Both tools are integrated into the Cabana ecosystem via signals. When a promising signal or message is found in either dialog, the `openMessage(const MessageId& id)` signal is emitted [src/tools/findsignal.h:52](), [src/tools/findsimilarbits.h:18](). This causes the `MainWindow` to navigate to the selected message in the **Message Inspector**, allowing the user to immediately begin formalizing the discovery into a DBC signal definition.

### Signal/Code Entity Mapping

| System Name | Code Entity | File Path |
| :--- | :--- | :--- |
| Signal Discovery Model | `FindSignalModel` | [src/tools/findsignal.h:20]() |
| Signal Discovery Dialog | `FindSignalDlg` | [src/tools/findsignal.h:46]() |
| Bit Correlation Dialog | `FindSimilarBitsDlg` | [src/tools/findsimilarbits.h:11]() |
| Correlation Result | `mismatched_struct` | [src/tools/findsimilarbits.h:21]() |

**Sources:** [src/tools/findsignal.h:1-72](), [src/tools/findsimilarbits.h:1-35]()

---

