<!-- source: DeepWiki mcp.deepwiki.com · repo Sherin-SEF-AI/CanLab · page 4 Analysis & Reverse-Engineering Engines · fetched 2026-11-16 -->

# Analysis & Reverse-Engineering Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [canlab/core/checksum_guesser.py](canlab/core/checksum_guesser.py)
- [canlab/core/counter_checksum_detector.py](canlab/core/counter_checksum_detector.py)
- [canlab/tabs/auto_re_tab.py](canlab/tabs/auto_re_tab.py)
- [canlab/tabs/dbc_builder_tab.py](canlab/tabs/dbc_builder_tab.py)
- [canlab/tabs/injection_tab.py](canlab/tabs/injection_tab.py)
- [tests/test_heuristics.py](tests/test_heuristics.py)

</details>



## Purpose & Scope
This page provides a high-level overview of the offline heuristics, statistical engines, machine learning tools, and AI assistant integrations within CanLab that transform raw CAN frames into structural signal hypotheses, decodable databases, and anomaly alerts. 

The analysis framework operates across multiple abstraction layers, moving from byte-level pattern matching (counters and checksums) to cross-message correlation, embedding classification, and large-language-model-assisted reverse engineering. 

For deep technical details, implementations, and algorithmic specifics, refer to the respective child pages:
- Detector Heuristics: See [Detector Heuristics](#4.1)
- Signal Analysis, Correlation & Calibration: See [Signal Analysis, Correlation & Calibration](#4.2)
- ML Intelligence & Anomaly Detection: See [ML Intelligence & Anomaly Detection](#4.3)
- AI Assistant Engine: See [AI Assistant Engine](#4.4)

Sources: `canlab/tabs/auto_re_tab.py:1-45` [canlab/tabs/auto_re_tab.py:1-45]()

---

## 4.1 Detector Heuristics
The heuristic engine inspects raw message streams to automatically discover rolling counters, verification checksums, high-entropy bit boundaries, flag distributions, and multiplexed structures. The core logic is initiated via the `AutoRETab` widget (`canlab/tabs/auto_re_tab.py`), which delegates heavy computations to background threads using `ComputeWorker` [canlab/tabs/auto_re_tab.py:27-99]().

```mermaid
graph TD
    sub5["User Action"] --> node1["AutoRETab._run_counter_checksum"]
    node1 --> node2["ComputeWorker"]
    node2 --> node3["detect_counters_and_checksums"]
    node3 --> node4["_detect_counter_byte"]
    node3 --> node5["_detect_checksums_vectorized"]
    node5 --> node6["guess_checksum"]
```
Sources: `canlab/tabs/auto_re_tab.py:27-99` [canlab/tabs/auto_re_tab.py:27-99](), `canlab/core/counter_checksum_detector.py:32-76` [canlab/core/counter_checksum_detector.py:32-76](), `canlab/core/checksum_guesser.py:34-51` [canlab/core/checksum_guesser.py:34-51]()

For full details on checksum guessing, entropy boundaries, bit flags, value tables, multiplexer detection, and the diff engine, see [Detector Heuristics](#4.1).

---

## 4.2 Signal Analysis, Correlation & Calibration
Once basic byte roles are identified, CanLab evaluates temporal characteristics, value distributions, and inter-signal relationships. The signal analyzer (`canlab/core/signal_analyzer.py`) and correlation engine (`canlab/core/correlation_engine.py`) measure statistical dependencies across distinct message IDs and external reference logs (such as GPS trajectories).

```mermaid
graph TD
    sub6["Raw DataFrame"] --> node7["signal_analyzer.analyze_id"]
    node7 --> node8["correlation_engine.correlate_id_pair"]
    node8 --> node9["_align"]
    node7 --> node10["signal_classifier.classify_message_type"]
```
Sources: `canlab/core/counter_checksum_detector.py:1-12` [canlab/core/counter_checksum_detector.py:1-12](), `tests/test_heuristics.py:12-33` [tests/test_heuristics.py:12-33]()

For details on `signal_analyzer`, correlation routines, change detectors, reference series integration, and value reversing dialogs, see [Signal Analysis, Correlation & Calibration](#4.2).

---

## 4.3 ML Intelligence & Anomaly Detection
Machine learning components categorize message semantics, build vector embeddings of bus traffic, and run real-time anomaly detection. These engines operate safely with NaN handling to prevent propagation failures on sparse or missing frames during live monitoring or intelligence tab reviews.

For details on the signal classifier, embedding spaces, anomaly detectors, and live watch monitoring, see [ML Intelligence & Anomaly Detection](#4.3).

Sources: `tests/test_heuristics.py:12-17` [tests/test_heuristics.py:12-17]()

---

## 4.4 AI Assistant Engine
The AI Assistant engine integrates external LLM providers (Anthropic, OpenAI, Groq, and Ollama) via asynchronous worker streaming (`AIWorker`). It constructs comprehensive prompts incorporating statistical summaries, frame metrics, and ML pre-analysis outputs, allowing users to query bus structures directly within the AI Engine tab while maintaining local memory persistence.

For details on prompt assembly, model backends, streaming mechanics, and the AI Engine tab, see [AI Assistant Engine](#4.4).

---

