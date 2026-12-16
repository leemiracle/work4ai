<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Steel Sleeping and Wake Propagation · fetched 2026-11-12 -->

# Steel Sleeping and Wake Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-colored-sleeping-7c2e4a91.added.md
- changelog/+steel-colored-sleeping-mask-5b81e0c2.changed.md
- changelog/+steel-masked-reset-sleep-history-7e13dc03.fixed.md
- changelog/+steel-mesh-surface-velocity-3f1c9a2e.added.md
- newton/_src/solvers/steel/sleeping.py
- newton/tests/steel/test_sleeping.py

</details>



This page documents the experimental passive-island sleeping and wake propagation subsystem implemented in `SolverSteel` [newton/_src/solvers/steel/sleeping.py](). It covers passive island clustering using union-find, quiet time thresholds, vetoes, support detection, frozen body handling, and wake propagation APIs.

---

## Purpose and Scope

The `SolverSteel` sleeping subsystem allows static or quiescent collections of articulated rigid bodies and shapes to "sleep," bypassing expensive articulated dynamics, constraint solves, and integration steps. The system uses a passive-island approach where interacting bodies form clusters. When all bodies in an island remain below linear and angular velocity thresholds for a configured quiet time, the island freezes. Waking is driven by external forces, contacts, joint limits, or non-finite inputs, propagating through islands via collision and joint topology.

---

## Sleep State Management and Configuration

Sleeping is managed via the `_SleepState` class [newton/_src/solvers/steel/sleeping.py](). It is initialized when `enable_sleeping=True` is passed to `SolverSteel`.

### Configuration Requirements and Guards
The sleeping subsystem enforces strict requirements on the simulation model and solver configuration. Attempting to mix sleeping with incompatible options raises a `ValueError` [newton/_src/solvers/steel/sleeping.py:25-31]:
* Requires a rigid, non-differentiable model (`model.requires_grad == False` and `particle_count == 0`).
* Disallows warm-starting (`contact_warmstart == False`) and velocity-only iterations (`velocity_iterations == 0`).
* Requires at least one articulation (`articulation_count > 0`).

---

## Union-Find Island Clustering and Quiet Time

Islands are clustered dynamically based on articulation connectivity, joint structures, and active frictional/rigid contacts. 

```
+-----------------------------------------------------------------+
|                      Model & Contact Pipeline                   |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|             _SleepState (newton/_src/solvers/steel/sleeping.py) |
|  - Check velocity thresholds (linear_threshold, angular)        |
|  - Track quiet_age & step_asleep per articulation               |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Union-Find Clustering                       |
|  - Cluster articulated trees into islands                       |
|  - Evaluate root_ready, root_veto, and root_supported           |
+-----------------------------------------------------------------+
                                 |
         +-----------------------+-----------------------+
         | (All quiet & supported)                       | (Awake / Vetoed)
         v                                               v
+-----------------------------+         +-----------------------------+
|    Freeze Island (Sleep)    |         |     Run Full Dynamics       |
|  - Skip dynamics & solvers  |         |  - Propagate wakes          |
|  - Cache parent wrenches    |         |  - Update body_awake flags  |
+-----------------------------+         +-----------------------------+
```

Sources: `newton/_src/solvers/steel/sleeping.py`

### Quiet Time and Thresholds
Each articulation maintains a `quiet_age` timer [newton/_src/solvers/steel/sleeping.py:57]. If an articulation's velocities remain below `sleep_linear_threshold` and `sleep_angular_threshold`, its quiet age increments. Once `quiet_age >= sleep_quiet_time`, the articulation becomes a candidate for sleeping.

---

## Support Detection, Vetoes, and Frozen Bodies

An island cannot sleep freely in mid-air unless anchored or properly supported.
* **Support Detection**: `root_supported` tracks whether an island is grounded or anchored to the world, preventing floating objects from falsely falling asleep in free flight (`test_free_flight_cannot_sleep`) [newton/tests/steel/test_sleeping.py:122-128].
* **Vetoes**: External forces, non-finite inputs (like `NaN` forces tested in `test_nonfinite_force_wakes_and_propagates`) [newton/tests/steel/test_sleeping.py:95-106], or sudden constraint violations issue a veto (`root_veto`), forcing the island to wake up immediately.
* **Frozen Bodies**: When an articulation or island sleeps, its transforms and wrenches are frozen. `SolverSteel` maintains parent wrench histories (`parent_wrenches`, `last_parent_wrenches`) to feed consistent reaction forces back into resting contacts without recomputing full articulated dynamics.

---

## Wake APIs and Observables

The sleeping state exposes observables to monitor and query body/island wake states.

### Observable Kinds
* `SolverSteel.ObservableKind.BODY_AWAKE`: Returns a boolean Warp/NumPy array of shape `(body_count,)` indicating whether each rigid body is currently awake (`test_separated_boxes_sleep_and_force_wakes_one`) [newton/tests/steel/test_sleeping.py:70-93].

### Wake Propagation Triggers
Bodies or islands can be forced awake through several mechanisms:
1. **External Force Application**: Assigning non-zero external forces (`body_f`) to a sleeping body immediately marks its island awake on the subsequent step.
2. **Solver Reset**: Calling `solver.reset(state)` resets all asleep counters and awakens all islands (`test_reset_and_gravity_change_wake`) [newton/tests/steel/test_sleeping.py:108-120].
3. **Gravity or Model Changes**: Modifying model properties via `notify_model_changed(ModelFlags.MODEL_PROPERTIES)` triggers a global wake propagation.

---

## Summary of Test Coverage

The sleeping behavior is validated under `newton/tests/steel/test_sleeping.py`, covering:
* Disabling sleeping and verifying absence of sleep allocations (`test_disabled_allocates_no_state`) [newton/tests/steel/test_sleeping.py:61-68].
* Independent box sleeping and targeted waking (`test_separated_boxes_sleep_and_force_wakes_one`) [newton/tests/steel/test_sleeping.py:70-93].
* Handling non-finite forces (`test_nonfinite_force_wakes_and_propagates`) [newton/tests/steel/test_sleeping.py:95-106].
* Gravity changes and resets (`test_reset_and_gravity_change_wake`) [newton/tests/steel/test_sleeping.py:108-120].
* Free flight restrictions (`test_free_flight_cannot_sleep`) [newton/tests/steel/test_sleeping.py:122-128].
* Configuration error guards (`test_invalid_options`) [newton/tests/steel/test_sleeping.py:130-148].

Sources: `newton/tests/steel/test_sleeping.py`, `newton/_src/solvers/steel/sleeping.py`

---

