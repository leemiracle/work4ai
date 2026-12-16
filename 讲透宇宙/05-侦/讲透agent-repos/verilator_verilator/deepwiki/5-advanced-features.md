<!-- source: DeepWiki mcp.deepwiki.com · repo verilator/verilator · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/verilated_random.cpp](include/verilated_random.cpp)
- [include/verilated_random.h](include/verilated_random.h)
- [include/verilated_timing.cpp](include/verilated_timing.cpp)
- [include/verilated_timing.h](include/verilated_timing.h)
- [src/V3Assert.cpp](src/V3Assert.cpp)
- [src/V3AssertNfa.cpp](src/V3AssertNfa.cpp)
- [src/V3AssertPre.cpp](src/V3AssertPre.cpp)
- [src/V3AstAttr.h](src/V3AstAttr.h)
- [src/V3Randomize.cpp](src/V3Randomize.cpp)
- [src/V3SchedTiming.cpp](src/V3SchedTiming.cpp)
- [src/V3SenExprBuilder.h](src/V3SenExprBuilder.h)
- [src/V3Timing.cpp](src/V3Timing.cpp)
- [test_regress/t/t_assert_always_unbounded.v](test_regress/t/t_assert_always_unbounded.v)
- [test_regress/t/t_assert_consec_rep.v](test_regress/t/t_assert_consec_rep.v)
- [test_regress/t/t_assert_consec_rep_large.py](test_regress/t/t_assert_consec_rep_large.py)
- [test_regress/t/t_assert_consec_rep_large.v](test_regress/t/t_assert_consec_rep_large.v)
- [test_regress/t/t_assert_disable_iff_async.py](test_regress/t/t_assert_disable_iff_async.py)
- [test_regress/t/t_assert_disable_iff_async.v](test_regress/t/t_assert_disable_iff_async.v)
- [test_regress/t/t_assert_goto_rep.v](test_regress/t/t_assert_goto_rep.v)
- [test_regress/t/t_class_member_sens.v](test_regress/t/t_class_member_sens.v)
- [test_regress/t/t_class_trigger_null.py](test_regress/t/t_class_trigger_null.py)
- [test_regress/t/t_class_trigger_null.v](test_regress/t/t_class_trigger_null.v)
- [test_regress/t/t_cover_sequence.v](test_regress/t/t_cover_sequence.v)
- [test_regress/t/t_event_assoc.py](test_regress/t/t_event_assoc.py)
- [test_regress/t/t_event_assoc.v](test_regress/t/t_event_assoc.v)
- [test_regress/t/t_finish_stops_nonfinal.py](test_regress/t/t_finish_stops_nonfinal.py)
- [test_regress/t/t_finish_stops_nonfinal.v](test_regress/t/t_finish_stops_nonfinal.v)
- [test_regress/t/t_process_kill_finished.py](test_regress/t/t_process_kill_finished.py)
- [test_regress/t/t_process_kill_finished.v](test_regress/t/t_process_kill_finished.v)
- [test_regress/t/t_prop_always.v](test_regress/t/t_prop_always.v)
- [test_regress/t/t_prop_always_wide.py](test_regress/t/t_prop_always_wide.py)
- [test_regress/t/t_prop_always_wide.v](test_regress/t/t_prop_always_wide.v)
- [test_regress/t/t_prop_followed_by.v](test_regress/t/t_prop_followed_by.v)
- [test_regress/t/t_prop_s_always_liveness.out](test_regress/t/t_prop_s_always_liveness.out)
- [test_regress/t/t_prop_s_always_liveness.v](test_regress/t/t_prop_s_always_liveness.v)
- [test_regress/t/t_property_if_else.py](test_regress/t/t_property_if_else.py)
- [test_regress/t/t_property_if_else.v](test_regress/t/t_property_if_else.v)
- [test_regress/t/t_property_nfa_counts.v](test_regress/t/t_property_nfa_counts.v)
- [test_regress/t/t_property_nfa_stop_error_limit_crossing.out](test_regress/t/t_property_nfa_stop_error_limit_crossing.out)
- [test_regress/t/t_property_pexpr_parse_unsup.out](test_regress/t/t_property_pexpr_parse_unsup.out)
- [test_regress/t/t_sched_noninlined_func_suspendable.py](test_regress/t/t_sched_noninlined_func_suspendable.py)
- [test_regress/t/t_sched_noninlined_func_suspendable.v](test_regress/t/t_sched_noninlined_func_suspendable.v)
- [test_regress/t/t_timing_class.v](test_regress/t/t_timing_class.v)
- [test_regress/t/t_timing_debug1.out](test_regress/t/t_timing_debug1.out)
- [test_regress/t/t_timing_debug2.out](test_regress/t/t_timing_debug2.out)

</details>



## Overview and Purpose

Verilator's advanced features implement complex SystemVerilog capabilities that require sophisticated compilation transformations and runtime support. Unlike basic synthesis features, these features handle event scheduling, time-based concurrency, constrained randomization, formal assertions, coverage instrumentation, and waveform tracing. 

These capabilities bridge standard synthesizable RTL and full simulation semantics, requiring deep Abstract Syntax Tree (AST) rewrites and dedicated runtime libraries.

**Sources:** [src/V3Sched.cpp:17-34](), [src/V3Timing.cpp:15-60](), [src/V3Randomize.cpp:16-30]()

---

## Compilation Pipeline Integration

Advanced features execute as distinct passes in Verilator's compilation pipeline, positioned between optimization and code generation.

```mermaid
graph LR
    subgraph "Compilation Pipeline"
        direction LR
        subgraph "Frontend & Opt"
            AST["AstNetlist"]
            GATE["V3Gate"]
        end
        subgraph "Advanced Passes"
            RANDOMIZE["V3Randomize"]
            TIMING["V3Timing"]
            SCHED["V3Sched"]
            ASSERT["V3AssertNfa"]
        end
        subgraph "Code Generation"
            EMITC["V3EmitC"]
        end
    end
    AST --> GATE
    GATE --> RANDOMIZE
    RANDOMIZE --> TIMING
    TIMING --> SCHED
    SCHED --> ASSERT
    ASSERT --> EMITC
```
*Figure: Position of advanced transformation passes within the compilation pipeline.*

**Sources:** [src/V3Randomize.cpp:16-30](), [src/V3Timing.cpp:15-60](), [src/V3Sched.cpp:17-34]()

---

## 5.1. Scheduling and Evaluation Regions

**V3Sched** implements Verilator's static scheduling algorithm, which converts event-driven SystemVerilog semantics into efficient C++ evaluation functions. This pass partitions logic into stratified evaluation regions (such as static, initial, settle, ico, pre, act, nba, obs, and react), manages trigger vectors, builds sensitivity expressions via `SenExprBuilder`, and coordinates the stratified event queue.

For details, see [Scheduling and Evaluation Regions](#5.1).

```mermaid
graph TB
    subgraph "Code Entity Space"
        SENS["SenExprBuilder"] --> SCHED["V3Sched"]
        SCHED --> RESUME["_timing_resume"]
        SCHED --> READY["_timing_ready"]
    end
    subgraph "Natural Language Space"
        EVAL_LOOP["Evaluation Loop & Stratified Event Queue"]
    end
    EVAL_LOOP -.-> SCHED
```
*Figure: Mapping between evaluation loop concepts and `V3Sched` / `SenExprBuilder` code entities.*

**Sources:** [src/V3Sched.cpp:17-577](), [src/V3SenExprBuilder.h:30-42](), [src/V3SchedTiming.cpp:40-122]()

---

## 5.2. Timing Controls and Coroutines

The **V3Timing** pass transforms intra-assignment delays, event controls (`@(event)`), and `wait` statements into C++ coroutines [src/V3Timing.cpp:37-53]. It works alongside `V3Fork` to handle parallel process execution [src/V3Timing.cpp:53-58], `V3SchedTiming` to integrate timing delays with static scheduling [src/V3SchedTiming.cpp:17-23], and runtime schedulers like `VlDelayScheduler` and `VlTriggerScheduler` defined in `verilated_timing.h` [include/verilated_timing.h:160-302].

For details, see [Timing Controls and Coroutines](#5.2).

```mermaid
graph TB
    subgraph "Code Entity Space"
        TIMING["V3Timing"] --> CORO["VlCoroutineHandle"]
        CORO --> DLY["VlDelayScheduler"]
        CORO --> TRIG["VlTriggerScheduler"]
    end
    subgraph "Natural Language Space"
        TIME_CTRL["Delay and Event Control Transformation"]
    end
    TIME_CTRL -.-> TIMING
```
*Figure: Mapping between timing control requirements and `V3Timing` / `VlCoroutineHandle` classes.*

**Sources:** [src/V3Timing.cpp:15-60](), [src/V3SchedTiming.cpp:17-23](), [include/verilated_timing.h:70-300]()

---

## 5.3. Constrained Randomization

**V3Randomize** processes `rand` and `randc` variables, parsing class constraints and lowering them into SMT-LIB 2.0 format [src/V3Randomize.cpp:16-29]. It manages external SAT/SMT solver integration via pipes (`VlRProcess`) [include/verilated_random.cpp:100-184] and drives runtime randomization through `VlRandomizer` and `VlRandomVar` classes [include/verilated_random.h:60-114].

For details, see [Constrained Randomization](#5.3).

**Sources:** [src/V3Randomize.cpp:16-30](), [include/verilated_random.h:59-114](), [include/verilated_random.cpp:100-184]()

---

## 5.4. Coverage Instrumentation

**V3Coverage** and **V3FsmDetect** inject line, toggle, branch, expression, and Finite State Machine (FSM) coverage points directly into the AST. These instrumentation points integrate with `VerilatedCovContext` at runtime to track execution counts and dump coverage databases.

For details, see [Coverage Instrumentation](#5.4).

**Sources:** [src/V3Assert.cpp:30-70]()

---

## 5.5. Tracing Instrumentation

**V3Trace** and **V3TraceDecl** perform activity analysis to select trace signals, eliminate duplicates, and emit optimized trace initialization and dumping functions. These generated hooks feed waveform backends like `VerilatedVcdC` and `VerilatedFstC`.

For details, see [Tracing Instrumentation](#5.5).

**Sources:** [src/V3Timing.cpp:15-60]()

---

## 5.6. Assertions and Properties

**V3AssertPre**, **V3Assert**, and **V3AssertNfa** handle immediate and concurrent assertions (SVA). They lower sequence and property expressions, construct Non-deterministic Finite Automata (NFAs) for temporal sequences (`SvaStateVertex`, `SvaTransEdge`), and manage cover sequences [src/V3Assert.cpp:94-137], [src/V3AssertPre.cpp:16-20], [src/V3AssertNfa.cpp:16-23].

For details, see [Assertions and Properties](#5.6).

**Sources:** [src/V3Assert.cpp:30-144](), [src/V3AssertPre.cpp:16-20](), [src/V3AssertNfa.cpp:16-27]()

---

## 5.7. Functional Coverage (Covergroups)

**V3Covergroup** transforms compile-time `covergroup` declarations, `coverpoint`s, bins, and crosses into runtime structures [src/V3Randomize.cpp:16-30]. The runtime infrastructure is supported by `VlCoverpoint` and `VlCoverCross` in `verilated_covergroup.*`, alongside the standard definitions in `verilated_std.sv`.

For details, see [Functional Coverage (Covergroups)](#5.7).

**Sources:** [src/V3Randomize.cpp:16-30]()

---

