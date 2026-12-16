<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 8 GPU Simulation · fetched 2026-11-19 -->

# GPU Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/example/apu_se.py](configs/example/apu_se.py)
- [configs/example/hsaTopology.py](configs/example/hsaTopology.py)
- [src/dev/amdgpu/hwreg_defines.hh](src/dev/amdgpu/hwreg_defines.hh)
- [src/dev/hsa/HSADevice.py](src/dev/hsa/HSADevice.py)
- [src/dev/hsa/HSADriver.py](src/dev/hsa/HSADriver.py)
- [src/dev/hsa/SConscript](src/dev/hsa/SConscript)
- [src/dev/hsa/hsa_packet.hh](src/dev/hsa/hsa_packet.hh)
- [src/dev/hsa/hsa_packet_processor.cc](src/dev/hsa/hsa_packet_processor.cc)
- [src/dev/hsa/hsa_packet_processor.hh](src/dev/hsa/hsa_packet_processor.hh)
- [src/dev/hsa/hsa_queue.hh](src/dev/hsa/hsa_queue.hh)
- [src/dev/hsa/hsa_signal.hh](src/dev/hsa/hsa_signal.hh)
- [src/dev/hsa/hw_scheduler.cc](src/dev/hsa/hw_scheduler.cc)
- [src/dev/hsa/hw_scheduler.hh](src/dev/hsa/hw_scheduler.hh)
- [src/dev/hsa/kfd_ioctl.h](src/dev/hsa/kfd_ioctl.h)
- [src/gpu-compute/GPU.py](src/gpu-compute/GPU.py)
- [src/gpu-compute/compute_unit.cc](src/gpu-compute/compute_unit.cc)
- [src/gpu-compute/compute_unit.hh](src/gpu-compute/compute_unit.hh)
- [src/gpu-compute/dispatcher.cc](src/gpu-compute/dispatcher.cc)
- [src/gpu-compute/dispatcher.hh](src/gpu-compute/dispatcher.hh)
- [src/gpu-compute/fetch_unit.cc](src/gpu-compute/fetch_unit.cc)
- [src/gpu-compute/fetch_unit.hh](src/gpu-compute/fetch_unit.hh)
- [src/gpu-compute/gpu_command_processor.cc](src/gpu-compute/gpu_command_processor.cc)
- [src/gpu-compute/gpu_command_processor.hh](src/gpu-compute/gpu_command_processor.hh)
- [src/gpu-compute/gpu_compute_driver.cc](src/gpu-compute/gpu_compute_driver.cc)
- [src/gpu-compute/gpu_compute_driver.hh](src/gpu-compute/gpu_compute_driver.hh)
- [src/gpu-compute/hsa_queue_entry.hh](src/gpu-compute/hsa_queue_entry.hh)
- [src/gpu-compute/kernel_code.hh](src/gpu-compute/kernel_code.hh)
- [src/gpu-compute/shader.cc](src/gpu-compute/shader.cc)
- [src/gpu-compute/shader.hh](src/gpu-compute/shader.hh)
- [src/gpu-compute/wavefront.cc](src/gpu-compute/wavefront.cc)
- [src/gpu-compute/wavefront.hh](src/gpu-compute/wavefront.hh)

</details>



gem5 provides a detailed simulation infrastructure for Graphics Processing Units (GPUs), primarily focusing on the AMD GCN (Graphics Core Next) and CDNA (VEGA/MI-series) architectures. The model is designed to simulate data-parallel workloads by modeling Compute Units (CUs), wavefront scheduling, and a high-fidelity GPU memory hierarchy. It supports both Syscall Emulation (SE) mode for running standalone OpenCL/HIP kernels and Full System (FS) mode for simulating the entire software stack, including the AMDGPU Linux kernel driver and the ROCm runtime.

### System Overview and Code Mapping

The GPU simulation environment bridges the gap between high-level hardware abstractions and specific C++ implementations. The following diagram maps key architectural concepts to their primary code entities.

**GPU Architecture to Code Entity Map**

```mermaid
graph TD
    subgraph "Hardware Abstraction"
        GPU["AMD GPU Device"]
        CP["Command Processor"]
        CU["Compute Unit"]
        WF["Wavefront"]
        SDMA["SDMA Engine"]
    end

    subgraph "Code Entity Space (C++)"
        AMDGPUDevice["AMDGPUDevice [src/dev/amdgpu/amdgpu_device.cc]"]
        GPUCommandProcessor["GPUCommandProcessor [src/gpu-compute/gpu_command_processor.cc]"]
        ComputeUnit["ComputeUnit [src/gpu-compute/compute_unit.cc]"]
        Wavefront["Wavefront [src/gpu-compute/wavefront.cc]"]
        SDMAEngine["SDMAEngine [src/dev/amdgpu/sdma_engine.cc]"]
        PM4Processor["PM4PacketProcessor [src/dev/amdgpu/pm4_packet_processor.cc]"]
    end

    GPU --> AMDGPUDevice
    CP --> GPUCommandProcessor
    CU --> ComputeUnit
    WF --> Wavefront
    SDMA --> SDMAEngine
    GPU -.-> PM4Processor
```

**Sources:**
- [src/gpu-compute/compute_unit.cc:68-156]()
- [src/gpu-compute/wavefront.cc:50-104]()
- [src/gpu-compute/gpu_command_processor.cc:60-67]()

---

### GPU Compute Model

The core of the GPU simulation is the `ComputeUnit` [src/gpu-compute/compute_unit.hh:203](), which models the execution resources of a GPU shader core. Execution is organized into wavefronts—groups of threads (typically 64) that execute in SIMD fashion [src/gpu-compute/wavefront.hh:50]().

Key components of the compute model include:
*   **Instruction Pipeline**: Implements a multi-stage pipeline including Fetch, Scoreboard Check, Schedule, and Execute [src/gpu-compute/compute_unit.cc:78-81]().
*   **Register Files**: Models both Vector Register Files (VRF) and Scalar Register Files (SRF) [src/gpu-compute/compute_unit.cc:88-89]().
*   **ISA Support**: Uses a specialized decoder for the Vega/GCN instruction set [src/gpu-compute/fetch_unit.hh:53]() (via `decoder` member of `FetchUnit`) supporting various instruction formats like SOP2, VOP3, and SMEM.

For details, see [GPU Compute Model](#8.1).

**Sources:**
- [src/gpu-compute/compute_unit.hh:203-243]()
- [src/gpu-compute/compute_unit.cc:78-81]()
- [src/gpu-compute/fetch_unit.hh:53]()

---

### AMD GPU Device and Memory

The GPU is integrated into the gem5 system as a PCI device (`AMDGPUDevice`). This model handles the complexities of modern GPU hardware, including memory management and command dispatch.

Key device components include:
*   **Command Processing**: The `HSAPacketProcessor` [src/dev/hsa/hsa_packet_processor.cc:77]() and `GPUCommandProcessor` [src/gpu-compute/gpu_command_processor.hh:71]() process ring buffer packets sent by the driver to initiate compute kernels or memory copies. The `SDMAEngine` handles DMA operations.
*   **GPU Memory System (VIPER)**: A specialized Ruby-based memory hierarchy designed to handle the high-bandwidth requirements of GPU workloads, including coalescing and support for the AMD memory model.
*   **Address Translation**: Uses `VegaPagetableWalker` and specialized TLBs to manage the GPU's virtual memory space and its interaction with system memory.

For details, see [AMD GPU Device and Memory](#8.2).

**Sources:**
- [src/dev/hsa/hsa_packet_processor.cc:77-86]()
- [src/gpu-compute/gpu_command_processor.hh:71]()

---

### Execution Modes

The GPU model supports two distinct execution environments:

| Feature | Syscall Emulation (SE) | Full System (FS) |
| :--- | :--- | :--- |
| **Primary Script** | `configs/example/apu_se.py` | `configs/example/gpufs/runfs.py` |
| **Software Stack** | Emulated HSA/ROCm | Real Linux Kernel + AMDGPU Driver |
| **Complexity** | Lower; focuses on kernel performance | Higher; includes driver/OS overhead |
| **Configuration** | Uses `hsaTopology` [configs/example/apu_se.py:48]() | Uses `makeGpuFSSystem` [configs/example/gpufs/system/system.py:43]() |

**Sources:**
- [configs/example/apu_se.py:48-62]()

---

### GPU Simulation Pipeline

The following diagram illustrates the flow of a compute task from the host system to the GPU hardware units.

**Compute Task Dispatch Flow**

```mermaid
sequenceDiagram
    participant Host as "Host CPU / Driver"
    participant HSAPP as "HSAPacketProcessor [src/dev/hsa/hsa_packet_processor.cc]"
    participant CP as "GPUCommandProcessor [src/gpu-compute/gpu_command_processor.cc]"
    participant Disp as "GPUDispatcher [src/gpu-compute/dispatcher.cc]"
    participant Shader as "Shader [src/gpu-compute/shader.cc]"
    participant CU as "ComputeUnit [src/gpu-compute/compute_unit.cc]"

    Host->>HSAPP: write(Packet) (Doorbell) [src/dev/hsa/hsa_packet_processor.cc:140-167]()
    HSAPP->>CP: submitDispatchPkt() [src/gpu-compute/gpu_command_processor.cc:165-175]()
    CP->>Disp: dispatch() [src/gpu-compute/dispatcher.cc:115-132]()
    Disp->>Shader: dispatchWorkgroups() [src/gpu-compute/dispatcher.cc:196]()
    Shader->>CU: reserveResources()
    CU->>CU: exec() Tick Loop [src/gpu-compute/compute_unit.cc:85-86]()
```

**Sources:**
- [src/dev/hsa/hsa_packet_processor.cc:140-167]()
- [src/gpu-compute/gpu_command_processor.cc:165-175]()
- [src/gpu-compute/dispatcher.cc:115-132]()
- [src/gpu-compute/dispatcher.cc:196]()
- [src/gpu-compute/compute_unit.cc:85-86]()

---

