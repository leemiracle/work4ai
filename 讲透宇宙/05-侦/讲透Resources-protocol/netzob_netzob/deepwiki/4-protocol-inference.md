<!-- source: DeepWiki mcp.deepwiki.com · repo netzob/netzob · page 4 Protocol Inference · fetched 2026-11-16 -->

# Protocol Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.rst](README.rst)
- [doc/documentation/source/conf.py](doc/documentation/source/conf.py)
- [doc/documentation/source/favicon.ico](doc/documentation/source/favicon.ico)
- [doc/documentation/source/index.rst](doc/documentation/source/index.rst)
- [doc/documentation/source/installation/python.rst](doc/documentation/source/installation/python.rst)
- [doc/documentation/source/language_specification/fuzzing.rst](doc/documentation/source/language_specification/fuzzing.rst)
- [doc/documentation/source/language_specification/fuzzing_automata.rst](doc/documentation/source/language_specification/fuzzing_automata.rst)
- [requirements.txt](requirements.txt)
- [src/netzob/Inference/Grammar/GenericMAT.py](src/netzob/Inference/Grammar/GenericMAT.py)
- [src/netzob/Inference/Vocabulary/EntropyMeasurement.py](src/netzob/Inference/Vocabulary/EntropyMeasurement.py)
- [src/netzob/Inference/Vocabulary/Search/all.py](src/netzob/Inference/Vocabulary/Search/all.py)
- [src/netzob/Inference/Vocabulary/all.py](src/netzob/Inference/Vocabulary/all.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py)
- [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py](src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py)
- [test/src/test_netzob/suite_DocTests.py](test/src/test_netzob/suite_DocTests.py)

</details>



## Overview

Protocol Inference is a core capability of Netzob that enables the automated reverse engineering of communication protocols through analysis of captured network traffic. This system allows users to infer both the message format (vocabulary) and behavioral state machine (grammar) of unknown protocols, making it possible to understand, simulate, and fuzz proprietary or undocumented protocols.

For protocol modeling using an already-understood protocol, see [Protocol Modelization](#3.1). For using inferred protocols to generate traffic, see [Traffic Generation and Simulation](#5).

## Protocol Inference Architecture

Netzob's protocol inference system consists of two primary components:

```mermaid
graph TD
    A["Protocol Inference"] --> B["Vocabulary Inference"]
    A --> C["Grammar Inference"]
    
    B --> D["Format"]
    B --> E["DataAlignment"]
    B --> F["EntropyMeasurement"]
    B --> G["RelationFinder"]
    B --> H["CorrelationFinder"]
    
    D --> D1["Field Splitting"]
    D --> D2["Field Clustering"]
    
    D1 --> D1a["FieldSplitStatic"]
    D1 --> D1b["FieldSplitAligned"]
    D1 --> D1c["FieldSplitDelimiter"]
    
    D2 --> D2a["ClusterByAlignment"]
    D2 --> D2b["ClusterByKeyField"]
    D2 --> D2c["ClusterBySize"]
    D2 --> D2d["ClusterByApplicativeData"]
    
    E --> E1["NeedlemanWunsch Algorithm"]
    E --> E2["ParallelDataAlignment"]
    
    C --> I["GrammarInferer"]
    C --> J["Angluin L*"]
    C --> K["Equivalence Oracle"]
    
    I --> J
    I --> K
    
    J --> L["Membership Query"]
    J --> M["MQCache"]
    
    K --> N["WMethodNetworkEquivalenceOracle"]
```

Sources: [README.rst:40-47](), [src/netzob/Inference/Vocabulary/all.py:30-36]()

## Vocabulary Inference

Vocabulary inference is the process of analyzing message structures to identify fields and patterns in the protocol's messages. It helps reconstruct the format of messages exchanged in a communication.

### Key Components

| Component | Purpose |
|-----------|---------|
| Format | Main coordinator for format message inference operations |
| DataAlignment | Aligns messages to identify common patterns and field boundaries |
| EntropyMeasurement | Identifies encrypted or compressed fields through entropy analysis |
| RelationFinder | Discovers relationships between fields (e.g., size fields, checksums) |
| CorrelationFinder | Identifies correlations between different message fields |

Sources: [src/netzob/Inference/Vocabulary/all.py:33-36]()

### Field Operations

Field operations help transform raw messages into structured representations by:

1. **Field Splitting** - Separating messages into meaningful fields using various techniques:
   - Static splitting based on common patterns
   - Alignment-based splitting using sequence alignment algorithms
   - Delimiter-based splitting using known separators

2. **Field Clustering** - Grouping similar messages together based on different criteria:
   - Alignment-based clustering
   - Key field clustering (based on command fields)
   - Size-based clustering
   - Application data clustering

Sources: [test/src/test_netzob/suite_DocTests.py:47-63]()

### Entropy Measurement

The `EntropyMeasurement` class provides tools to identify encrypted or compressed data within messages by calculating Shannon entropy for different parts of messages.

```python
# Example usage of entropy measurement
from netzob.all import *

# Create some messages
messages = [RawMessage(data) for data in captured_data]

# Measure entropy across message positions
entropy_values = [value for value in EntropyMeasurement.measure_entropy(messages)]

# High entropy values (close to 8.0) often indicate encrypted or compressed data
```

Key methods:
- `measure_entropy(messages)` - Calculate entropy for each byte position across messages
- `measure_values_entropy(values)` - Calculate entropy on arbitrary values

Sources: [src/netzob/Inference/Vocabulary/EntropyMeasurement.py:43-165]()

### Data Alignment

Data alignment is crucial for identifying field boundaries in protocol messages. Netzob uses the Needleman-Wunsch sequence alignment algorithm (implemented in C for performance) to align messages and discover common patterns.

```mermaid
graph LR
    A["Raw Messages"] --> B["DataAlignment"]
    B --> C["Aligned Messages"]
    C --> D["Field Identification"]
    D --> E["Symbol Creation"]
    
    B --> F["NeedlemanWunsch<br>Algorithm"]
    B --> G["ParallelDataAlignment<br>(Multi-threaded)"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:39-40]()

### Message Format Discovery Workflow

The following diagram illustrates the typical workflow for vocabulary inference:

```mermaid
sequenceDiagram
    participant User
    participant Format
    participant DataAlignment
    participant FieldOperations
    participant Symbol
    
    User->>Format: Import messages
    Format->>DataAlignment: Align messages
    DataAlignment->>Format: Return alignments
    Format->>FieldOperations: Split fields
    FieldOperations->>Format: Return field structure
    Format->>FieldOperations: Cluster messages
    FieldOperations->>Format: Return symbols
    Format->>Symbol: Create protocol symbols
    Symbol->>User: Return inferred message formats
```

Sources: [test/src/test_netzob/suite_DocTests.py:47-63]()

## Grammar Inference

Grammar inference builds on vocabulary inference by discovering the protocol's state machine - the rules that govern valid message sequences. Netzob implements Angluin's L* algorithm for learning protocol state machines.

### Key Components

| Component | Purpose |
|-----------|---------|
| GrammarInferer | Coordinates the grammar inference process |
| Angluin | Implements Angluin's L* learning algorithm |
| GenericMAT | Generic Minimal Adequate Teacher for protocol learning |
| EquivalenceOracle | Verifies the correctness of the learned automaton |

Sources: [test/src/test_netzob/suite_DocTests.py:78-83](), [src/netzob/Inference/Grammar/GenericMAT.py:54-178]()

### Angluin's L* Algorithm

The L* algorithm learns a state machine by:
1. Making membership queries to determine if a sequence is valid
2. Building a hypothesis automaton
3. Using an equivalence oracle to check if the automaton is correct
4. Refining the automaton based on counterexamples

```mermaid
graph TD
    A["Initialize"] --> B["Build Observation Table"]
    B --> C["Make Table Closed and Consistent"]
    C --> D["Build Hypothesis Automaton"]
    D --> E["Equivalence Query"]
    E -->|"Counterexample"| F["Add Counterexample to Table"]
    F --> C
    E -->|"Equivalent"| G["Final Automaton"]
```

Sources: [test/src/test_netzob/suite_DocTests.py:79-82]()

### Generic Minimal Adequate Teacher (GenericMAT)

The `GenericMAT` class enables interaction with a target protocol implementation during the learning process. It:
- Sends sequences of symbols to the target
- Records responses
- Provides this information to the learning algorithm

```python
# Example of using GenericMAT
from netzob.all import *

# Create channels for communication
client_channel = TCPClient(remoteIP="127.0.0.1", remotePort=8888)
abstraction_layer = AbstractionLayer(client_channel, symbols)

# Create the MAT
mat = GenericMAT(abstraction_layer)

# Start the target and learning process
mat.start_target()
# Use the MAT for learning...
mat.stop_target()
```

Sources: [src/netzob/Inference/Grammar/GenericMAT.py:54-178]()

### Equivalence Oracles

Equivalence oracles determine whether a learned automaton correctly represents the target protocol. Netzob implements:

- `WMethodNetworkEquivalenceOracle` - Uses the W-method to generate test cases
- Network oracles that interact with real implementations

Sources: [test/src/test_netzob/suite_DocTests.py:82]()

### Grammar Learning Workflow

```mermaid
sequenceDiagram
    participant User
    participant GrammarInferer
    participant Angluin
    participant GenericMAT
    participant Target
    
    User->>GrammarInferer: Start inference with symbols
    GrammarInferer->>Angluin: Initialize learner
    GrammarInferer->>GenericMAT: Initialize teacher
    loop Learning Process
        Angluin->>GenericMAT: Membership query
        GenericMAT->>Target: Send query
        Target->>GenericMAT: Response
        GenericMAT->>Angluin: Query result
        Angluin->>Angluin: Update observation table
    end
    Angluin->>GrammarInferer: Hypothesis automaton
    GrammarInferer->>Target: Equivalence testing
    Target->>GrammarInferer: Counterexample or confirmation
    GrammarInferer->>User: Return inferred automaton
```

Sources: [test/src/test_netzob/suite_DocTests.py:78-83]()

## Advanced Features

### Encoding Functions

Netzob supports the detection and handling of encoded data through encoding functions:

- `Base64EncodingFunction` - Handles base64-encoded fields
- `ZLibEncodingFunction` - Handles zlib-compressed fields

These functions can be used to visualize the decoded content during analysis or to properly handle encoded data during inference.

Sources: [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/all.py:29-34](), [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/Base64EncodingFunction.py:54-134](), [src/netzob/Model/Vocabulary/Functions/EncodingFunctions/ZLibEncodingFunction.py:54-145]()

### Search Engine

The `SearchEngine` helps find specific patterns or fields within messages:

```python
# Example of using the search engine
from netzob.all import *
from netzob.Inference.Vocabulary.Search import SearchTask

# Create search tasks
search_task = SearchTask(pattern=b"HTTP")

# Execute search
search_results = SearchEngine.search([search_task], messages)
```

Sources: [src/netzob/Inference/Vocabulary/Search/all.py:32]()

## Integration with Other Netzob Features

Protocol inference results can be used with other Netzob components:

1. **Traffic Generation** - Use inferred symbols and automata to simulate client or server behavior
2. **Protocol Fuzzing** - Fuzz inferred fields or state transitions to discover vulnerabilities
3. **Export** - Export inferred protocols to formats like Wireshark dissectors

Sources: [README.rst:40-67]()

## Conclusion

The Protocol Inference system in Netzob provides powerful capabilities for reverse engineering unknown protocols by combining vocabulary and grammar inference. By leveraging techniques from bioinformatics (sequence alignment) and automata theory (L* algorithm), Netzob can reconstruct protocol specifications from observed traffic, enabling security analysis, interoperability testing, and documentation of proprietary protocols.

---

