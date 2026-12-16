<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Fault Injection and SCA Firmware · fetched 2026-11-19 -->

# Fault Injection and SCA Firmware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/lib/dif/dif_alert_handler_unittest.cc](sw/device/lib/dif/dif_alert_handler_unittest.cc)
- [sw/device/lib/dif/dif_rv_plic_unittest.cc](sw/device/lib/dif/dif_rv_plic_unittest.cc)
- [sw/device/sca/lib/prng.c](sw/device/sca/lib/prng.c)
- [sw/device/sca/lib/prng.h](sw/device/sca/lib/prng.h)
- [sw/device/tests/penetrationtests/README.md](sw/device/tests/penetrationtests/README.md)
- [sw/device/tests/penetrationtests/firmware/fi/BUILD](sw/device/tests/penetrationtests/firmware/fi/BUILD)
- [sw/device/tests/penetrationtests/firmware/fi/alert_fi.c](sw/device/tests/penetrationtests/firmware/fi/alert_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/alert_fi.h](sw/device/tests/penetrationtests/firmware/fi/alert_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c](sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.h](sw/device/tests/penetrationtests/firmware/fi/crypto_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym.h)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c)
- [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.h](sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.h)
- [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c](sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.h](sw/device/tests/penetrationtests/firmware/fi/ibex_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/lc_ctrl_fi.c](sw/device/tests/penetrationtests/firmware/fi/lc_ctrl_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/BUILD](sw/device/tests/penetrationtests/firmware/fi/otbn/BUILD)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_bne.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_bne.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_dmem_write.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_char_dmem_write.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_pc.s](sw/device/tests/penetrationtests/firmware/fi/otbn/otbn_pc.s)
- [sw/device/tests/penetrationtests/firmware/fi/otbn_fi.c](sw/device/tests/penetrationtests/firmware/fi/otbn_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/otbn_fi.h](sw/device/tests/penetrationtests/firmware/fi/otbn_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/otp_fi.c](sw/device/tests/penetrationtests/firmware/fi/otp_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/rng_fi.c](sw/device/tests/penetrationtests/firmware/fi/rng_fi.c)
- [sw/device/tests/penetrationtests/firmware/fi/rng_fi.h](sw/device/tests/penetrationtests/firmware/fi/rng_fi.h)
- [sw/device/tests/penetrationtests/firmware/fi/rom_fi.c](sw/device/tests/penetrationtests/firmware/fi/rom_fi.c)
- [sw/device/tests/penetrationtests/firmware/lib/BUILD](sw/device/tests/penetrationtests/firmware/lib/BUILD)
- [sw/device/tests/penetrationtests/firmware/lib/cryptolib_asym.h](sw/device/tests/penetrationtests/firmware/lib/cryptolib_asym.h)
- [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c](sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c)
- [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h](sw/device/tests/penetrationtests/firmware/lib/pentest_lib.h)
- [sw/device/tests/penetrationtests/firmware/sca/BUILD](sw/device/tests/penetrationtests/firmware/sca/BUILD)
- [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c](sw/device/tests/penetrationtests/firmware/sca/aes_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/aes_sca.h](sw/device/tests/penetrationtests/firmware/sca/aes_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym.h)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.c](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.c)
- [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.h](sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.h)
- [sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.c](sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.h](sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/edn_sca.c](sw/device/tests/penetrationtests/firmware/sca/edn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.c](sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.h](sw/device/tests/penetrationtests/firmware/sca/hkdf_otbn_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/hmac_sca.c](sw/device/tests/penetrationtests/firmware/sca/hmac_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/ibex_sca.c](sw/device/tests/penetrationtests/firmware/sca/ibex_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/ibex_sca.h](sw/device/tests/penetrationtests/firmware/sca/ibex_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/kmac_sca.c](sw/device/tests/penetrationtests/firmware/sca/kmac_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/BUILD](sw/device/tests/penetrationtests/firmware/sca/otbn/BUILD)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_insn_combi_ops.s](sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_insn_combi_ops.s)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_key_sideload_sca.s](sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_key_sideload_sca.s)
- [sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_mai_sca.s](sw/device/tests/penetrationtests/firmware/sca/otbn/otbn_mai_sca.s)
- [sw/device/tests/penetrationtests/firmware/sca/otbn_sca.c](sw/device/tests/penetrationtests/firmware/sca/otbn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/otbn_sca.h](sw/device/tests/penetrationtests/firmware/sca/otbn_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.c](sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.c)
- [sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.h](sw/device/tests/penetrationtests/firmware/sca/sha2_otbn_sca.h)
- [sw/device/tests/penetrationtests/firmware/sca/sha3_sca.c](sw/device/tests/penetrationtests/firmware/sca/sha3_sca.c)
- [sw/device/tests/penetrationtests/json/aes_sca_commands.h](sw/device/tests/penetrationtests/json/aes_sca_commands.h)
- [sw/device/tests/penetrationtests/json/alert_fi_commands.c](sw/device/tests/penetrationtests/json/alert_fi_commands.c)
- [sw/device/tests/penetrationtests/json/alert_fi_commands.h](sw/device/tests/penetrationtests/json/alert_fi_commands.h)
- [sw/device/tests/penetrationtests/json/crypto_fi_commands.h](sw/device/tests/penetrationtests/json/crypto_fi_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_fi_asym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_fi_asym_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_fi_sym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_fi_sym_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_sca_asym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_sca_asym_commands.h)
- [sw/device/tests/penetrationtests/json/cryptolib_sca_sym_commands.h](sw/device/tests/penetrationtests/json/cryptolib_sca_sym_commands.h)
- [sw/device/tests/penetrationtests/json/ibex_fi_commands.h](sw/device/tests/penetrationtests/json/ibex_fi_commands.h)
- [sw/device/tests/penetrationtests/json/ibex_sca_commands.h](sw/device/tests/penetrationtests/json/ibex_sca_commands.h)
- [sw/device/tests/penetrationtests/json/otbn_fi_commands.h](sw/device/tests/penetrationtests/json/otbn_fi_commands.h)
- [sw/device/tests/penetrationtests/json/otbn_sca_commands.h](sw/device/tests/penetrationtests/json/otbn_sca_commands.h)
- [sw/device/tests/penetrationtests/json/pentest_lib_commands.h](sw/device/tests/penetrationtests/json/pentest_lib_commands.h)
- [sw/device/tests/penetrationtests/json/rng_fi_commands.c](sw/device/tests/penetrationtests/json/rng_fi_commands.c)
- [sw/device/tests/penetrationtests/json/rng_fi_commands.h](sw/device/tests/penetrationtests/json/rng_fi_commands.h)
- [sw/host/penetrationtests/python/fi/communication/fi_crypto_commands.py](sw/host/penetrationtests/python/fi/communication/fi_crypto_commands.py)
- [sw/host/penetrationtests/python/fi/host_scripts/fi_crypto_functions.py](sw/host/penetrationtests/python/fi/host_scripts/fi_crypto_functions.py)
- [sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py](sw/host/penetrationtests/python/fi/test_scripts/fi_crypto_python_test.py)
- [sw/host/penetrationtests/python/sca/communication/sca_otbn_commands.py](sw/host/penetrationtests/python/sca/communication/sca_otbn_commands.py)
- [sw/host/penetrationtests/python/sca/host_scripts/sca_otbn_functions.py](sw/host/penetrationtests/python/sca/host_scripts/sca_otbn_functions.py)
- [sw/host/penetrationtests/python/sca/test_scripts/sca_otbn_python_test.py](sw/host/penetrationtests/python/sca/test_scripts/sca_otbn_python_test.py)
- [sw/host/penetrationtests/python/util/common_library.py](sw/host/penetrationtests/python/util/common_library.py)
- [sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json](sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json)
- [sw/host/penetrationtests/testvectors/data/fi_crypto.json](sw/host/penetrationtests/testvectors/data/fi_crypto.json)
- [sw/host/penetrationtests/testvectors/data/fi_ibex.json](sw/host/penetrationtests/testvectors/data/fi_ibex.json)
- [sw/host/penetrationtests/testvectors/data/fi_lc_ctrl.json](sw/host/penetrationtests/testvectors/data/fi_lc_ctrl.json)
- [sw/host/penetrationtests/testvectors/data/fi_otbn.json](sw/host/penetrationtests/testvectors/data/fi_otbn.json)
- [sw/host/penetrationtests/testvectors/data/fi_otp.json](sw/host/penetrationtests/testvectors/data/fi_otp.json)
- [sw/host/penetrationtests/testvectors/data/fi_rng.json](sw/host/penetrationtests/testvectors/data/fi_rng.json)
- [sw/host/penetrationtests/testvectors/data/fi_rom.json](sw/host/penetrationtests/testvectors/data/fi_rom.json)
- [sw/host/penetrationtests/testvectors/data/fi_sym_cryptolib.json](sw/host/penetrationtests/testvectors/data/fi_sym_cryptolib.json)
- [sw/host/penetrationtests/testvectors/data/sca_asym_cryptolib.json](sw/host/penetrationtests/testvectors/data/sca_asym_cryptolib.json)
- [sw/host/penetrationtests/testvectors/data/sca_sym_cryptolib.json](sw/host/penetrationtests/testvectors/data/sca_sym_cryptolib.json)
- [sw/host/penetrationtests/ujson_lib/src/sca_ibex_commands.rs](sw/host/penetrationtests/ujson_lib/src/sca_ibex_commands.rs)
- [sw/host/tests/penetrationtests/sca_ibex/BUILD](sw/host/tests/penetrationtests/sca_ibex/BUILD)

</details>



## Purpose and Scope

This page documents the device-side firmware architecture for Fault Injection (FI) and Side-Channel Analysis (SCA) penetration testing within OpenTitan. The penetration testing framework (`sw/device/tests/penetrationtests/`) provides specialized firmware modules running on target devices (such as the ChipWhisperer CW310/CW340 boards or Verilator simulation) to evaluate hardware robustness against active fault injection and passive side-channel leakage. 

The scope covers device-side FI modules (`ibex_fi`, `crypto_fi`, `rng_fi`, `otp_fi`), SCA modules (`aes_sca`, `otbn_sca`, `kmac_sca`, `sha3_sca`, `hmac_sca`), core penetration utility functions (`pentest_lib`), hardware trigger and alert management, and `ujson`-based command dispatch structures.

---

## 1. Penetration Testing Firmware Organization

The penetration testing firmware is structured as a collection of modular C libraries (`cc_library` targets in Bazel) linked into test binaries that communicate with host-side orchestration scripts via UART using the `ujson` serialization library.

The firmware codebase is divided into two primary operational categories:
1. **Fault Injection (`fi/`)**: Exercises processor core hardening, peripheral error detection, memory protection, and cryptographic primitive failure domains under active glitching conditions.
2. **Side-Channel Analysis (`sca/`)**: Measures power or electromagnetic emissions during cryptographic operations (AES, OTBN, KMAC, SHA-3, HMAC) by using precise hardware triggers and noise-reduction routines (such as putting Ibex to sleep).

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/BUILD` [sw/device/tests/penetrationtests/firmware/fi/BUILD:1-181]()
- `sw/device/tests/penetrationtests/firmware/sca/BUILD` [sw/device/tests/penetrationtests/firmware/sca/BUILD:1-35]()

---

## 2. `pentest_lib` Utilities, Trigger, and Alert Handling

The `pentest_lib` library (`sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c`) provides shared utilities for configuring triggers, managing low-noise sleep states, clearing and monitoring alert handlers, and checking sensor controller outputs [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-41]().

### Trigger Management and Noise Reduction
To capture clean side-channel traces or inject faults at precise clock cycles, the firmware controls hardware trigger lines routed through the pinmux and chiplevel interconnect [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:68-74](). Functions such as `pentest_set_trigger_high()` and `pentest_set_trigger_low()` assert or deassert the trigger GPIO. Furthermore, `pentest_call_and_sleep()` puts the Ibex processor into a low-power wait state (`wfi` or clock gating) during cryptographic accelerator execution to minimize CPU-induced power noise.

### Alert and Sensor Monitoring
Penetration tests frequently trigger hardware countermeasures (e.g., integrity checks, voltage/glitch sensors). `pentest_lib` interfaces with the alert handler (`dif_alert_handler_t`) and sensor controller (`dif_sensor_ctrl_t`) to clear registered alerts, monitor local alerts, and capture recoverable or fatal AST (Analog Sensor Top) alerts before returning test execution summaries to the host [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:36-73]().

```mermaid
graph TD
    subg1 ["Natural Language Space"]
    NL1 ["Set Capture Trigger High"] --> NL2 ["Put Ibex Core to Sleep"] --> NL3 ["Execute Crypto Accelerator"] --> NL4 ["Set Trigger Low & Read Alerts"]

    subg2 ["Code Entity Space"]
    CE1 ["pentest_set_trigger_high()"] --> CE2 ["pentest_call_and_sleep()"] --> CE3 ["dif_aes_trigger() / otcrypto_aes()"] --> CE4 ["pentest_get_triggered_alerts()"]

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4

    style subg1 fill:none,stroke:none
    style subg2 fill:none,stroke:none
```
*Figure 1: Bridging Natural Language test steps to `pentest_lib` and DIF code entities [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-100]().*

Sources:
- `sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c` [sw/device/tests/penetrationtests/firmware/lib/pentest_lib.c:1-197]()

---

## 3. Device-Side Fault Injection Modules

Device-side FI firmware modules test specific hardware boundaries against voltage glitches, laser stimulation, or clock manipulation:

* **`ibex_fi`**: Tests Ibex CPU hardening features, register file integrity, branch prediction safety checks (`beq`, `bne`, `bge`), CSR read/write access controls, address translation, and memory load/store loops [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c:113-142](). It uses inline assembly blocks and specialized loop structures to expose single-cycle instruction skip vulnerabilities or register corruption.
* **`crypto_fi`**: Targets hardware cryptographic accelerators (`aes`, `hmac`, `kmac`) by injecting faults during data loading, processing, or status polling phases [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c:1-31]().
* **`otp_fi` and `rng_fi`**: Target the One-Time Programmable (OTP) memory controller access privileges and the entropy distribution network (EDN/CSRNG) pipeline stability.
* **`otbn_fi`**: Exercises the OpenTitan Big Number Accelerator under fault conditions, verifying secure wiping and status register locks.

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c` [sw/device/tests/penetrationtests/firmware/fi/ibex_fi.c:1-174]()
- `sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c` [sw/device/tests/penetrationtests/firmware/fi/crypto_fi.c:1-31]()
- `sw/device/tests/penetrationtests/json/ibex_fi_commands.h` [sw/device/tests/penetrationtests/json/ibex_fi_commands.h:20-72]()

---

## 4. Device-Side Side-Channel Analysis (SCA) Modules

SCA firmware modules perform repetitive cryptographic operations while synchronizing power or EM scope captures via hardware triggers:

* **`aes_sca`**: Configures the AES accelerator in manual or automatic trigger modes, handles key masking (including turning off masking via fixed seed injection for unmasked evaluation) [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c:99-107](), and executes batch encryptions [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c:48-57]().
* **`otbn_sca`**: Executes elliptic curve point multiplication and RSA/P-256 key generation routines on OTBN while capturing leakage traces [sw/device/tests/penetrationtests/firmware/sca/ecc256_keygen_sca.c:143-162]().
* **`kmac_sca`, `sha3_sca`, `hmac_sca`**: Stream data chunks through Keccak and SHA-2/HMAC hashing cores to evaluate message transition leakage.
* **`edn_sca`**: Analyzes entropy distribution network operations and DRBG reseed cycles.

Sources:
- `sw/device/tests/penetrationtests/firmware/sca/aes_sca.c` [sw/device/tests/penetrationtests/firmware/sca/aes_sca.c:1-185]()
- `sw/device/tests/penetrationtests/firmware/sca/BUILD` [sw/device/tests/penetrationtests/firmware/sca/BUILD:1-35]()

---

## 5. Cryptographic Library (Cryptolib) FI and SCA Wrappers

In addition to direct hardware IP wrappers, the penetration framework incorporates wrappers around the high-level cryptographic library (`otcrypto` / cryptolib) implemented in `sw/device/lib/crypto/` [sw/device/tests/penetrationtests/firmware/fi/BUILD:53-56]().

These modules test software-hardware co-design implementations:
* **`cryptolib_fi_sym.c` / `cryptolib_fi_sym_impl.c`**: Symmetric algorithm FI wrappers (AES modes, DRBG generate) [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c:34-184]().
* **`cryptolib_fi_asym.c` / `cryptolib_fi_asym_impl.c`**: Asymmetric algorithm FI wrappers (RSA encryption, signing, verification using `otcrypto_rsa_encrypt`, `otcrypto_rsa_decrypt`) [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c:42-176]().
* **`cryptolib_sca_sym.c` / `cryptolib_sca_asym.c`**: Corresponding side-channel wrappers that apply key blinding, share splitting (`hardened_memshred`, `hardened_xor`), and trigger placement around high-level cryptographic API calls [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_sym_impl.c:28-162]().

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym_impl.c:1-176]()
- `sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_sym_impl.c:1-184]()
- `sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c` [sw/device/tests/penetrationtests/firmware/sca/cryptolib_sca_asym_impl.c:1-181]()

---

## 6. ujson Command Dispatch and Host-Device Interaction

Host-side scripts (written in Python/Rust) communicate with the device firmware using `ujson` over UART. Commands, test inputs, and expected outputs are defined using declarative ujson header macros (e.g., `IBEXFI_SUBCOMMAND`, `IBEXFI_TEST_RESULT`) [sw/device/tests/penetrationtests/json/ibex_fi_commands.h:20-80]().

### Command Dispatch Flow
1. Host sends a JSON-serialized command packet over UART (e.g., specifying an RSA encryption test vector with `trigger: 1`) [sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json:20-21]().
2. Firmware deserializes the payload using `ujson_deserialize_*_in_t` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:27-29]().
3. Firmware clears alert registers, configures triggers, and executes the implementation function (`cryptolib_fi_rsa_enc_impl`) [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:36-52]().
4. Firmware collects post-execution metrics including `err_status`, alert handler logs, and sensor states [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:59-72]().
5. Firmware serializes the output struct using `RESP_OK(ujson_serialize_*_out_t, ...)` and transmits it back to the host [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:75-76]().

```mermaid
graph TD
    subg1 ["Natural Language Space"]
    NL1 ["Host Sends JSON Test Vector"] --> NL2 ["Device Deserializes Command"] --> NL3 ["Execute Target Operation"] --> NL4 ["Serialize Results & Send to Host"]

    subg2 ["Code Entity Space"]
    CE1 ["opentitantool / Host Python Framework"] --> CE2 ["ujson_deserialize_cryptolib_fi_asym_rsa_enc_in_t()"] --> CE3 ["cryptolib_fi_rsa_enc_impl()"] --> CE4 ["RESP_OK(ujson_serialize_cryptolib_fi_asym_rsa_enc_out_t, ...)"]

    NL1 -.-> CE1
    NL2 -.-> CE2
    NL3 -.-> CE3
    NL4 -.-> CE4

    style subg1 fill:none,stroke:none
    style subg2 fill:none,stroke:none
```
*Figure 2: ujson command dispatch and response serialization flow [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:27-76]().*

Sources:
- `sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c` [sw/device/tests/penetrationtests/firmware/fi/cryptolib_fi_asym.c:1-1629]()
- `sw/device/tests/penetrationtests/json/ibex_fi_commands.h` [sw/device/tests/penetrationtests/json/ibex_fi_commands.h:1-203]()
- `sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json` [sw/host/penetrationtests/testvectors/data/fi_asym_cryptolib.json:1-22]()

---

