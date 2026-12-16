<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Steel Contact Compliance and Capacity Management · fetched 2026-11-12 -->

# Steel Contact Compliance and Capacity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-4d1f7c62.added.5.md
- changelog/+steel-colored-contact-compliance-3f8a62c1.added.md
- changelog/+steel-constraint-status-snapshot-2a7c9e41.added.md
- changelog/+steel-mfgs-dense-row-latency-9c4d1e72.changed.md
- changelog/+steel-mfgs-row-phase-0827dad1.changed.md
- changelog/+steel-propagation-constraint-max-6b1e2d47.added.md
- changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md
- changelog/5063.fixed.md
- newton/_src/solvers/steel/contact_compliance.py
- newton/_src/solvers/steel/contact_torsion.py
- newton/tests/steel/test_capacity.py
- newton/tests/steel/test_compliance.py
- newton/tests/steel/test_contact_reduction.py
- newton/tests/steel/test_contacts.py

</details>



This page documents the implicit compliant contact mechanics, restitution rules, constraint row capacity management, watermarks, error and overflow latches, and contact reduction workflows within Newton's reduced-coordinate articulated rigid-body solver, `SolverSteel`.

---

## 1. Implicit Compliant Contacts and Material Coefficients

`SolverSteel` supports implicit unilateral compliant contacts, transforming rigid complementarity conditions into softened material interactions using constraint force mixing (CFM) parameters. For signed separation $\phi$, separating velocity $u$, and impulse $\lambda$, the contact force law is expressed as:

$$F = \max(0, -k \phi_{\text{next}} - c u_{\text{next}})$$

The compliance compliance scalar $\gamma$ (inverse effective stiffness/mass term) and velocity bias are defined as:

$$\gamma = \frac{1}{h(h k + c)}, \quad \text{bias} = \frac{k\phi}{h k + c}$$

where $h$ is the time step (`dt`), $k$ is the contact stiffness $[N/m]$, and $c$ is the damping coefficient $[N \cdot s/m]$. During Gauss-Seidel sweeps, the term $\gamma \lambda$ is added directly to the compliant normal residuals, enabling fully graph-capturable execution.

Hydroelastic contact stiffness values are area- and pressure-weighted $[N/m]$ rather than bulk stiffness values $[N/m^3]$. Friction weighting is applied once to the existing pair coefficient, bounding the friction cone by the compliant normal impulse.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["newton.solvers.SolverSteel"] --> B["newton._src.solvers.steel.contact_compliance.start_step"]
        B --> C["newton._src.solvers.steel.contact_compliance.ComplianceBuffers"]
        C --> D["newton._src.solvers.steel.kernels.prepare_world_contact_rows"]
    end
    subnl["Natural Language Space"]
        E["Host Input Validation"] --> F["Compute gamma and bias"]
        F --> G["Kernel Sweep with residual += gamma * lambda"]
    end
    A -.-> E
    C -.-> F
    D -.-> G
```

Sources:
- `newton/_src/solvers/steel/contact_compliance.py:4-18`
- `newton/_src/solvers/steel/contact_compliance.py:68-93`
- `newton/tests/steel/test_compliance.py:71-114`

---

## 2. Restitution Handling and Constraints

When contact compliance is enabled (`contact_compliance=True`), strict verification configurations require shape restitution to be zero. Non-zero restitution introduces explicit bounce velocities that conflict with the implicit dashpot/spring formulation unless explicitly managed. 

If restitution is non-zero under strict compliance configurations, `contact_compliance` routines raise a `ValueError` with error code `_RESTITUTION`.

```mermaid
graph TD
    subcode["Code Entity Space"]
        H["newton._src.solvers.steel.contact_compliance.validate_configuration"] --> I["newton._src.solvers.steel.contact_compliance._RESTITUTION"]
    end
    subnl["Natural Language Space"]
        J["Check Shape Restitution"] --> K["Reject Non-Zero Restitution for Compliant Rows"]
    end
    H -.-> J
    I -.-> K
```

Sources:
- `newton/_src/solvers/steel/contact_compliance.py:48-65`
- `newton/_src/solvers/steel/contact_compliance.py:95-111`

---

## 3. Constraint Row Capacities and Allocation Limits

`SolverSteel` bounds the maximum number of constraint rows across different families to pre-allocate device buffers and ensure safe kernel execution without dynamic memory allocation during stepping. 

The primary capacity limits configured via constructor arguments include:
- `articulation_constraint_max`: Bounds internal joint and articulated contact rows.
- `free_body_constraint_max`: Bounds unarticulated free-body and floating contact rows.
- `propagation_constraint_max`: Sizes the propagation row family independently when using `"propagation"` or `"propagation_colored"` contact responses.

If an allocation exceeds these boundaries during collision processing, the solver flags a constraint row overflow.

```mermaid
graph TD
    subcode["Code Entity Space"]
        L["newton.solvers.SolverSteel.__init__"] --> M["newton._src.solvers.steel.kernels.allocate_world_contact_slots"]
        M --> N["newton.tests.steel.test_capacity.test_capacity_failure_is_observable"]
    end
    subnl["Natural Language Space"]
        O["Configure Row Maximums"] --> P["Allocate Contact Slots per World"]
        P --> Q["Detect Overflow and Flag World-Local Errors"]
    end
    L -.-> O
    M -.-> P
    N -.-> Q
```

Sources:
- `newton/tests/steel/test_capacity.py:32-76`
- `newton/tests/steel/test_capacity.py:82-120`
- `changelog/+steel-propagation-constraint-max-6b1e2d47.added.md`

---

## 4. Watermarks and Capacity Monitoring

The solver monitors peak constraint row consumption via watermark inspection utilities. The method `SolverSteel.constraint_row_watermarks()` retrieves historical peak usage for each constraint family.

**CUDA Graph Capture Restriction:** Calling `constraint_row_watermarks()` or inspecting properties like `SolverSteel.compliance_contact_count` and `SolverSteel.compliance_skipped_contact_count` during CUDA graph capture with `row_watermark=True` or `contact_compliance=True` raises a `RuntimeError`. These functions perform synchronous device-to-host reads, which invalidate active CUDA graph captures.

Sources:
- `changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md`
- `changelog/5063.fixed.md`

---

## 5. Overflow Latches and Error Reporting

`SolverSteel` utilizes device-side status codes to record validation and capacity errors asynchronously during Warp kernel execution. 

### Status Codes and Error Mapping
Status codes are tracked via an integer array where code values correspond to specific failure modes:
- `_INPUT_OVERFLOW`: Contact input exceeds maximum limits.
- `_ROW_OVERFLOW`: Solver row allocations exceeded.
- `_RESTITUTION`: Restitution violation under compliance mode.
- `_INVALID_STIFFNESS`: Non-finite or negative contact stiffness.
- `_UNMAPPED` / `_BEYOWN_ROWS`: Routing failures for compliant contacts.

### Verification APIs
- `SolverSteel.check_constraint_capacity()`: Inspects latched device errors on the host and raises appropriate exceptions (`RuntimeError` or `ValueError`).
- `SolverSteel.snapshot_constraint_status()`: Snapshots the current constraint status enqueued at a specific point in execution, allowing deferred checks without waiting for subsequent steps.
- `SolverSteel.reset(state)`: Clears latched error flags and re-initializes solver states.

```mermaid
graph TD
    subcode["Code Entity Space"]
        R["newton.solvers.SolverSteel.step"] --> S["newton._src.solvers.steel.contact_compliance._STATUS_CODES"]
        S --> T["newton.solvers.SolverSteel.check_constraint_capacity"]
        T --> U["newton.solvers.SolverSteel.snapshot_constraint_status"]
    end
    subnl["Natural Language Space"]
        V["Execute Warp Kernels"] --> W["Latch Status Codes on Device Buffer"]
        W --> X["Host Check and Exception Raising"]
        X --> Y["Snapshot Status & Reset Handling"]
    end
    R -.-> V
    S -.-> W
    T -.-> X
    U -.-> Y
```

Sources:
- `newton/_src/solvers/steel/contact_compliance.py:30-65`
- `newton/tests/steel/test_capacity.py:121-144`
- `changelog/+steel-constraint-status-snapshot-2a7c9e41.added.md`

---

## 6. Contact Reduction and Hydroelastic Integration

Contact generation relies on integration with the `CollisionPipeline` and hydroelastic configuration structures (`HydroelasticSDF.Config`). 

When `reduce_contacts=True`, contact reduction algorithms (such as moment matching and anchor contact generation) reduce redundant contact witnesses while preserving contact wrenches. `SolverSteel` consumes these reduced contacts, mapping stiffness, damping, and friction arrays directly into compliant constraint rows.

Sources:
- `newton/tests/steel/test_compliance.py:71-93`
- `newton/tests/steel/test_contact_reduction.py`

---

