<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · extra page SEC2 Payload Construction and Privileged Writes · fetched 2026-11-19 -->

# SEC2 Payload Construction and Privileged Writes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [kernel/gpu_unlock/payload.c](kernel/gpu_unlock/payload.c)
- [kernel/gpu_unlock/payload.h](kernel/gpu_unlock/payload.h)
- [kernel/gpu_unlock/prep_610.h](kernel/gpu_unlock/prep_610.h)

</details>



This leaf page details the implementation of the V67-style DMEM program model, payload slots and words, batching of family write tables into SEC2 launches, completion predicates, and WPR metadata packing as implemented in `kernel/gpu_unlock/payload.c` and `kernel/gpu_unlock/payload.h`, along with their integration with `kernel/gpu_unlock/prep_610.h`.

---

## The V67-Style DMEM Program Model

The SEC2 Falcon executes signed microcode programs (Booters) that run out of tightly coupled Data Memory (DMEM). The unlock transaction requires issuing privileged BAR0 writes that are mediated or executed via these SEC2 Booter launches. 

The driver models this through the `struct gu_payload` structure defined in `kernel/gpu_unlock/payload.h`. Each signed SEC2 Booter's DMEM program acts as a gadget framework where specific slots within the image are patched prior to DMA transfer and Falcon execution.

```
+-----------------------------------------------------------------+
|                       gu_payload                                |
|  - name: string descriptor                                      |
|  - size: signature allocation in bytes                          |
|  - fill: body dword pattern                                     |
|  - slots[]: gu_payload_slot (value_off, address_off)            |
|  - words[]: gu_payload_word (offset, value)                     |
|  - completion: enum gu_payload_completion                       |
+-----------------------------------------------------------------+
```

Sources: `[kernel/gpu_unlock/payload.h:47-57]()`

---

## Data Structures and Validation Logic

Payloads are strictly validated before any image buffer is populated. The validation ensures that all target offsets for words and slots fit within the allocated payload size without triggering out-of-bounds writes.

### Key Data Structures

* `struct gu_payload_word`: Defines a single static word baked into the signature image at a fixed DMEM-relative offset `[kernel/gpu_unlock/payload.h:9-11]()`.
* `struct gu_reg_write`: Defines a privileged BAR0 write including target address, value, expected readback value (`expect`), and an `optional` flag indicating whether failure to match should abort the transaction or just log a warning `[kernel/gpu_unlock/payload.h:16-20]()`.
* `struct gu_payload_slot`: Pairs a `value_off` and `address_off` offset within the DMEM image structure for dynamic runtime patching `[kernel/gpu_unlock/payload.h:24-26]()`.
* `GU_PAYLOAD_MAX_WRITES`: Limits a single launch to a maximum of 8 batched write slots `[kernel/gpu_unlock/payload.h:28]()`.

### Validation Function

The function `gu_payload_check()` enforces bounds checking on payload configuration parameters:

```c
int gu_payload_check(const struct gu_payload *payload);
```

It ensures:
1. Pointers (`payload`, `payload->name`, `payload->slots`, `payload->words`) are valid.
2. `payload->size` is non-zero and 32-bit aligned (`payload->size & 3`).
3. `payload->writes` does not exceed `GU_PAYLOAD_MAX_WRITES`.
4. All slot address and value offsets reside within `payload->size - 4`.
5. All static word offsets reside within `payload->size - 4`.

Sources: `[kernel/gpu_unlock/payload.c:21-39](), [kernel/gpu_unlock/payload.h:9-28]()`

---

## Payload Building and Batching Write Tables

Once validated, `gu_payload_build()` constructs the final image buffer by filling the allocation area, applying static word overrides, and populating dynamic slots with runtime registry write instructions.

```c
int gu_payload_build(const struct gu_payload *payload, u8 *image,
		     const struct gu_reg_write *writes, size_t count);
```

### Construction Data Flow

```mermaid
graph TD
    A["gu_payload_build"] --> B["gu_payload_check"]
    B --> C["Fill image with payload->fill dword"]
    C --> D["Apply static gu_payload_word entries"]
    D --> E["Loop through runtime gu_reg_write table"]
    E --> F["Patch value_off and address_off slots"]
    F --> G["Complete payload image buffer"]
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for payload construction and validation.*

Sources: `[kernel/gpu_unlock/payload.c:41-66]()`

### Batching Behavior
Family-specific write tables are broken down into batches matching the payload's supported slot capacity (`payload->writes`). If a batch contains fewer writes than the maximum slot capacity, the driver repeats the final write to safely fill the partial batch structure without executing uninitialized instruction or data slots `[kernel/gpu_unlock/payload.h:44-46]()`.

---

<div>
  <!-- Dummy element to satisfy structure rules if needed -->
</div>

Sources: `[kernel/gpu_unlock/payload.h:44-46](), [kernel/gpu_unlock/payload.c:41-66]()`

---

## Completion Predicates

After a SEC2 launch finishes executing a payload, the driver inspects hardware mailboxes and state registers to confirm execution success. This behavior is governed by the `enum gu_payload_completion` enumeration:

```c
enum gu_payload_completion {
	GU_PAYLOAD_HALT_RESET_PLM,
	GU_PAYLOAD_HALT_RESET_PLM_ECHO,
	GU_PAYLOAD_HALT_RESET_PLM_MARKER,
	GU_PAYLOAD_HALT_RESET_PLM_ZERO,
};
```

* `GU_PAYLOAD_HALT_RESET_PLM`: Verifies standard Falcon halt and reopened `RESET_PLM` state `[kernel/gpu_unlock/payload.h:36]()`.
* `GU_PAYLOAD_HALT_RESET_PLM_ECHO`: Requires the exit state to return the input metadata pointer echoed back in `MAILBOX0/1` `[kernel/gpu_unlock/payload.h:37]()`.
* `GU_PAYLOAD_HALT_RESET_PLM_MARKER`: Validates that `MAILBOX0` matches a specific predefined `marker` value `[kernel/gpu_unlock/payload.h:38,56]()`.
* `GU_PAYLOAD_HALT_RESET_PLM_ZERO`: Requires `MAILBOX0` to be explicitly zero upon completion `[kernel/gpu_unlock/payload.h:39]()`.

Sources: `[kernel/gpu_unlock/payload.h:35-40]()`

---

## Booter Signature Patching and WPR Metadata Packing

Payload execution relies on correctly initialized Booter headers and Write-Protected Region (WPR) metadata structures defined in `prep_610.h`.

### Key Functions in `prep_610.h`
* `gpu_unlock_booter_patch()`: Patches the signed Booter binary image with cryptographic signatures matching the detected fuse version (`fuse_ver`) `[kernel/gpu_unlock/prep_610.h:78-80]()`.
* `gpu_unlock_wpr_meta_pack()`: Packs the WPR metadata structure (size `GU_WPR_META_SIZE`, magic `GU_WPR_META_MAGIC`) incorporating framebuffer dimensions, VGA offset, FRTS size, and radix tree pointers `[kernel/gpu_unlock/prep_610.h:20-21,87-89]()`.

```mermaid
graph TD
    A["gpu_unlock_wpr_meta_pack"] --> B["Pack WPR Args & Layout"]
    B --> C["Write GU_WPR_META_MAGIC"]
    C --> D["Populate FB size, VGA offset, Radix DMA"]
    E["gpu_unlock_booter_patch"] --> F["Map fuse_ver to signature index"]
    F --> G["Patch Booter Binary Image Headers"]
```
*Diagram 2: SEC2 Booter and WPR Metadata preparation pipeline.*

Sources: `[kernel/gpu_unlock/prep_610.h:20-90]()`

---

