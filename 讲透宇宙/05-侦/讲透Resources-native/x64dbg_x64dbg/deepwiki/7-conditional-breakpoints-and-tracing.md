<!-- source: DeepWiki mcp.deepwiki.com · repo x64dbg/x64dbg · page 7 Conditional Breakpoints and Tracing · fetched 2026-11-16 -->

# Conditional Breakpoints and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dbg/breakpoint.cpp](src/dbg/breakpoint.cpp)
- [src/dbg/breakpoint.h](src/dbg/breakpoint.h)
- [src/dbg/commands/cmd-breakpoint-control.cpp](src/dbg/commands/cmd-breakpoint-control.cpp)
- [src/dbg/commands/cmd-tracing.h](src/dbg/commands/cmd-tracing.h)
- [src/dbg/debugger_tracing.h](src/dbg/debugger_tracing.h)
- [src/gui/Src/Gui/SimpleTraceDialog.cpp](src/gui/Src/Gui/SimpleTraceDialog.cpp)
- [src/gui/Src/Gui/SimpleTraceDialog.h](src/gui/Src/Gui/SimpleTraceDialog.h)
- [src/gui/Src/Gui/SimpleTraceDialog.ui](src/gui/Src/Gui/SimpleTraceDialog.ui)
- [src/tests/trace_cmd_condition/target.cpp](src/tests/trace_cmd_condition/target.cpp)
- [src/tests/trace_cmd_condition/test.txt](src/tests/trace_cmd_condition/test.txt)

</details>



This page provides a high-level overview of conditional breakpoints and conditional tracing within x64dbg. These subsystems allow the debugger engine to evaluate expressions, manage hit counters, log telemetry, execute script commands, and automate trace execution without manual user intervention.

For deep technical details, see the child pages:
*   [Conditional Breakpoint Semantics](#7.1) — How break/log/command conditions are evaluated in `cbGenericBreakpoint`, fast resume, hit counters, and the conditional-breakpoint-control commands.
*   [Conditional Tracing and Trace Recording](#7.2) — `TraceState`, trace into/over commands, trace conditions and limits, `SimpleTraceDialog`, and the `TraceRecord` coverage bitmap.

---

## Conditional Breakpoints Overview

Conditional breakpoints extend standard breakpoints (software `INT3`, hardware `DRx`, memory, DLL, and exception breakpoints) by associating them with rich expression evaluation logic. When a breakpoint is hit, the engine evaluates conditions before deciding whether to pause execution, log information, or execute a script command [src/dbg/breakpoint.h:26-47]().

The `BREAKPOINT` structure defines fields that govern conditional and logging behavior:
*   `breakCondition`: Evaluated when the breakpoint is hit; if non-zero, execution pauses [src/dbg/breakpoint.h:38]().
*   `logText`: Format string supporting `{?:expr}` syntax for logging [src/dbg/breakpoint.h:39]().
*   `logCondition`: Expression determining whether `logText` is emitted [src/dbg/breakpoint.h:40]().
*   `commandText`: Script command executed automatically upon hit [src/dbg/breakpoint.h:41]().
*   `commandCondition`: Expression determining whether `commandText` runs [src/dbg/breakpoint.h:42]().
*   `fastResume`: Optimization flag that resumes execution immediately when the break condition is false, bypassing GUI/script overhead [src/dbg/breakpoint.h:45]().
*   `hitcount`: A counter that tracks how many times the breakpoint has been hit [src/dbg/breakpoint.h:44]().

Title: "Breakpoint Evaluation and Logging Architecture"
```mermaid
graph TD
    UserBreakpoint["Breakpoint Hit Event"] --> BpInfoFromAddr["BREAKPOINT* BpInfoFromAddr(BP_TYPE Type, duint Address)" src/dbg/breakpoint.cpp:80-100]
    BpInfoFromAddr --> BreakpointsMap["std::map<BreakpointKey, BREAKPOINT> breakpoints" src/dbg/breakpoint.cpp:17]
    BreakpointsMap --> EvaluateCond["BREAKPOINT::breakCondition / logText" src/dbg/breakpoint.h:38-40]
    EvaluateCond --> LogFileWriter["struct BreakpointLogFile" src/dbg/breakpoint.cpp:19-29]
    LogFileWriter --> FlushCall["void BpLogFileFlush()" src/dbg/breakpoint.h:85]
```
Sources: [src/dbg/breakpoint.h:26-85](), [src/dbg/breakpoint.cpp:16-30](), [src/dbg/breakpoint.cpp:80-100]()

For details on expression evaluation pipelines, fast resume optimizations, and control commands, see [Conditional Breakpoint Semantics](#7.1).

---

## Conditional Tracing Overview

Conditional tracing combines automated stepping with expression evaluation, stopping or logging based on state rather than fixed instruction counts. The tracing subsystem is centralized around `TraceState` and its helper structures [src/dbg/debugger_tracing.h:46-218]().

The `TraceState` structure manages the conditions for tracing, including:
*   `traceCondition`: An `ExpressionParser` and step counter to determine when to break the trace [src/dbg/debugger_tracing.h:51]().
*   `logCondition`: An `ExpressionParser` and text to determine when and what to log [src/dbg/debugger_tracing.h:117]().
*   `cmdCondition`: An `ExpressionParser` and text to determine when and what command to execute [src/dbg/debugger_tracing.h:149]().
*   `logFile`: The path to a file where trace logs are written [src/dbg/debugger_tracing.h:213]().
*   `partyFilter`: Filters tracing based on whether code is in user or system modules [src/dbg/debugger_tracing.h:217]().

Title: "Trace Step Execution and Control Flow"
```mermaid
graph TD
    TraceCommand["bool cbDebugTraceIntoConditional(int argc, char* argv[])" src/dbg/commands/cmd-tracing.h:5] --> SetCondition["TraceState::InitTraceCondition(const String & expression, duint maxSteps)" src/dbg/debugger_tracing.h:49]
    SetCondition --> TraceStateObj["TraceState traceState" src/dbg/debugger_tracing.h:46]
    TraceStateObj --> BreakTraceMethod["char TraceCondition::BreakTrace()" src/dbg/debugger_tracing.h:16]
    BreakTraceMethod --> RunInternal["bool cbDebugRunInternal(...)" src/dbg/commands/cmd-debug-control.cpp]
    RunInternal --> TitanEngineLoop["TitanEngine Debug Loop"]
```
Sources: [src/dbg/debugger_tracing.h:16-46](), [src/dbg/debugger_tracing.h:49](), [src/dbg/debugger_tracing.h:117](), [src/dbg/debugger_tracing.h:149](), [src/dbg/debugger_tracing.h:213](), [src/dbg/debugger_tracing.h:217](), [src/dbg/commands/cmd-tracing.h:5]()

For details on trace state machines, step limits, party filters, and trace recording coverage bitmaps, see [Conditional Tracing and Trace Recording](#7.2).

---

## SimpleTraceDialog User Interface

The `SimpleTraceDialog` class (`src/gui/Src/Gui/SimpleTraceDialog.cpp`) provides a graphical user interface for configuring conditional trace sessions [src/gui/Src/Gui/SimpleTraceDialog.cpp:9-138](). It allows users to set break conditions, log text, log conditions, command texts, command conditions, maximum trace counts, and module filters (`User Only`, `System Only`, or `All Modules`).

The dialog's UI elements are defined in `SimpleTraceDialog.ui` [src/gui/Src/Gui/SimpleTraceDialog.ui:1-212]().
*   `editBreakCondition`: Input for the trace break condition [src/gui/Src/Gui/SimpleTraceDialog.ui:104]().
*   `editLogText`: Input for the log text [src/gui/Src/Gui/SimpleTraceDialog.ui:121]().
*   `editLogCondition`: Input for the log condition [src/gui/Src/Gui/SimpleTraceDialog.ui:107]().
*   `editCommandText`: Input for the command text [src/gui/Src/Gui/SimpleTraceDialog.ui:117]().
*   `editCommandCondition`: Input for the command condition [src/gui/Src/Gui/SimpleTraceDialog.ui:150]().
*   `spinMaxTraceCount`: Sets the maximum number of trace steps [src/gui/Src/Gui/SimpleTraceDialog.ui:153]().
*   `radioFilterNone`, `radioFilterUser`, `radioFilterSystem`: Radio buttons for module filtering [src/gui/Src/Gui/SimpleTraceDialog.ui:165-195]().
*   `chkRecordTrace`: Checkbox to enable trace recording [src/gui/Src/Gui/SimpleTraceDialog.ui:59]().
*   `btnLogFile`: Button to select a log file [src/gui/Src/Gui/SimpleTraceDialog.ui:66]().

When the user accepts the dialog via `SimpleTraceDialog::on_btnOk_clicked`, a sequence of debugger commands is executed directly via `DbgCmdExecDirect` to synchronize the engine state [src/gui/Src/Gui/SimpleTraceDialog.cpp:43-105](). This includes commands like `TraceSetLog`, `TraceSetCommand`, `TraceSetLogFile`, `TraceSetStepFilter`, and the main trace command (e.g., `TraceIntoConditional`) [src/gui/Src/Gui/SimpleTraceDialog.cpp:67-99]().

Title: "SimpleTraceDialog Interaction Flow"
```mermaid
graph TD
    User["User Interaction"] --> SimpleTraceDialogClass["SimpleTraceDialog" src/gui/Src/Gui/SimpleTraceDialog.h:10]
    SimpleTraceDialogClass --> on_btnOk_clicked["void SimpleTraceDialog::on_btnOk_clicked()" src/gui/Src/Gui/SimpleTraceDialog.cpp:43]
    on_btnOk_clicked --> DbgCmdExecDirect1["DbgCmdExecDirect('TraceSetLog ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:67]
    on_btnOk_clicked --> DbgCmdExecDirect2["DbgCmdExecDirect('TraceSetCommand ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:73]
    on_btnOk_clicked --> DbgCmdExecDirect3["DbgCmdExecDirect('TraceSetLogFile ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:79]
    on_btnOk_clicked --> DbgCmdExecDirect4["DbgCmdExecDirect('TraceSetStepFilter ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:92]
    on_btnOk_clicked --> DbgCmdExecDirect5["DbgCmdExecDirect('TraceIntoConditional ...')" src/gui/Src/Gui/SimpleTraceDialog.cpp:99]
    DbgCmdExecDirect5 --> TraceStateObj["TraceState" src/dbg/debugger_tracing.h:46]
```
Sources: [src/gui/Src/Gui/SimpleTraceDialog.cpp:9-138](), [src/gui/Src/Gui/SimpleTraceDialog.ui:1-212](), [src/gui/Src/Gui/SimpleTraceDialog.h:10](), [src/dbg/debugger_tracing.h:46]()

---

## Runtime Variables and Expression Support

During conditional expression evaluation, the expression engine exposes runtime variables and format tokens:

| Variable / Construct | Description | Source Reference |
| :--- | :--- | :--- |
| `$hitcount` | Number of times the current breakpoint has been hit. | [src/dbg/breakpoint.h:44]() |
| `$tracecounter` | Number of steps taken in the current trace session. | [src/tests/trace_cmd_condition/test.txt:11]() |
| `$breakpointcondition` | Evaluated result of the latest breakpoint condition. | [src/dbg/debugger_tracing.h:16-27]() |
| `{?:expr}` | String formatting syntax for embedding evaluated expressions in logs. | [src/gui/Src/Gui/SimpleTraceDialog.cpp:21]() |

Sources: [src/dbg/breakpoint.h:44](), [src/dbg/debugger_tracing.h:16-27](), [src/gui/Src/Gui/SimpleTraceDialog.cpp:21](), [src/tests/trace_cmd_condition/test.txt:11]()

---

