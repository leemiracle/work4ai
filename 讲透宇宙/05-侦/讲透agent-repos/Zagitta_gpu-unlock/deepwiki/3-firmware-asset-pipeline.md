<!-- source: DeepWiki mcp.deepwiki.com · repo Zagitta/gpu-unlock · page 3 Firmware Asset Pipeline · fetched 2026-11-19 -->

# Firmware Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [firmware/README.md](firmware/README.md)

</details>



This page describes the high-level design of the firmware asset pipeline, which fetches the pinned NVIDIA `610.43.03` inputs and extracts the GSP, Booter, loader, and descriptor blobs that the `gpu_unlock` kernel module loads at runtime. The pipeline ensures full reproducibility by pinning exact upstream versions and validating cryptographic checksums.

For implementation details, see the child pages:
- [Pinned Artifact Fetching](#3.1)
- [GSP and Boot Asset Extraction](#3.2)

```mermaid
graph TD
    A["Makefile"] -->| "make inputs" | B["fetch_artifacts.py"]
    B -->| "downloads" | C["CacheInputs"]
    C -->| "run installer" | D["extract_gsp.py"]
    C -->| "source tarball" | E["extract_boot_assets.py"]
    D -->| "extracts" | F["GspElfs"]
    E -->| "builds" | G["BooterAndLoaders"]
```
Sources: [Makefile:47-61](), [firmware/README.md:1-8]()

---

## Pinned Artifact Fetching

The first stage of the pipeline downloads the pinned upstream NVIDIA inputs—specifically the open kernel-module source tarball (`NVIDIA-kernel-module-source-610.43.03`) and the `.run` installer package (`NVIDIA-Linux-x86_64-610.43.03-no-compat32.run`) [Makefile:23-24](). The `fetch_artifacts.py` utility fetches these assets over HTTPS, verifies their SHA-256 integrity, and populates the local cache layout under `~/.cache/gpu-unlock/inputs` [Makefile:7-8, 47-48]().

For detailed information on the download logic, SHA-256 verification, offline validation, and CI cache layouts, see [Pinned Artifact Fetching](#3.1).
Sources: [Makefile:7-8, 47-48](), [firmware/README.md:3-6]()

---

## GSP and Boot Asset Extraction

Once inputs are cached, the `firmware` make target processes them into the final set of binary blobs under the assets directory [Makefile:50-58](). The `extract_gsp.py` script pulls the GSP ELFs (`gsp_ga10x.bin`, `gsp_tu10x.bin`) and the NVIDIA license agreement directly from the installer [Makefile:56](). Simultaneously, `extract_boot_assets.py` processes the extracted kernel module source tree to produce signed SEC2 Booter bundles, `falcon_loader.bin`, and per-family GSP boot and descriptor images [Makefile:55, 57]().

Both extraction stages perform strict input and output validation, including hash and size checks, before committing any generated files to disk [firmware/README.md:4-7]().

For full details regarding GSP extraction, SEC2 booter compilation, and output validation rules, see [GSP and Boot Asset Extraction](#3.2).
Sources: [Makefile:50-61](), [firmware/README.md:1-20]()

---

