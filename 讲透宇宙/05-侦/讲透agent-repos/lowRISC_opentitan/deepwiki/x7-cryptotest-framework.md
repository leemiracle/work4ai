<!-- source: DeepWiki mcp.deepwiki.com · repo lowRISC/opentitan · extra page Cryptotest Framework · fetched 2026-11-19 -->

# Cryptotest Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sw/device/tests/crypto/cryptotest/BUILD](sw/device/tests/crypto/cryptotest/BUILD)
- [sw/device/tests/crypto/cryptotest/cryptotest.bzl](sw/device/tests/crypto/cryptotest/cryptotest.bzl)
- [sw/device/tests/crypto/cryptotest/firmware/BUILD](sw/device/tests/crypto/cryptotest/firmware/BUILD)
- [sw/device/tests/crypto/cryptotest/firmware/ecdh.c](sw/device/tests/crypto/cryptotest/firmware/ecdh.c)
- [sw/device/tests/crypto/cryptotest/firmware/ecdsa.c](sw/device/tests/crypto/cryptotest/firmware/ecdsa.c)
- [sw/device/tests/crypto/cryptotest/firmware/firmware.c](sw/device/tests/crypto/cryptotest/firmware/firmware.c)
- [sw/device/tests/crypto/cryptotest/firmware/hash_otbn.c](sw/device/tests/crypto/cryptotest/firmware/hash_otbn.c)
- [sw/device/tests/crypto/cryptotest/firmware/rsa.c](sw/device/tests/crypto/cryptotest/firmware/rsa.c)
- [sw/device/tests/crypto/cryptotest/firmware/rsa.h](sw/device/tests/crypto/cryptotest/firmware/rsa.h)
- [sw/device/tests/crypto/cryptotest/json/BUILD](sw/device/tests/crypto/cryptotest/json/BUILD)
- [sw/device/tests/crypto/cryptotest/json/commands.h](sw/device/tests/crypto/cryptotest/json/commands.h)
- [sw/device/tests/crypto/cryptotest/json/ecdsa_commands.h](sw/device/tests/crypto/cryptotest/json/ecdsa_commands.h)
- [sw/device/tests/crypto/cryptotest/json/rsa_commands.c](sw/device/tests/crypto/cryptotest/json/rsa_commands.c)
- [sw/device/tests/crypto/cryptotest/json/rsa_commands.h](sw/device/tests/crypto/cryptotest/json/rsa_commands.h)
- [sw/device/tests/crypto/ecdh_p256_functest.c](sw/device/tests/crypto/ecdh_p256_functest.c)
- [sw/device/tests/crypto/ecdh_p256_sideload_functest.c](sw/device/tests/crypto/ecdh_p256_sideload_functest.c)
- [sw/device/tests/crypto/ecdh_p384_functest.c](sw/device/tests/crypto/ecdh_p384_functest.c)
- [sw/device/tests/crypto/ecdh_p384_sideload_functest.c](sw/device/tests/crypto/ecdh_p384_sideload_functest.c)
- [sw/device/tests/crypto/ecdsa_p256_functest.c](sw/device/tests/crypto/ecdsa_p256_functest.c)
- [sw/device/tests/crypto/ecdsa_p256_sideload_functest.c](sw/device/tests/crypto/ecdsa_p256_sideload_functest.c)
- [sw/device/tests/crypto/ecdsa_p384_functest.c](sw/device/tests/crypto/ecdsa_p384_functest.c)
- [sw/device/tests/crypto/ecdsa_p384_sideload_functest.c](sw/device/tests/crypto/ecdsa_p384_sideload_functest.c)
- [sw/device/tests/crypto/rsa_3072_signature_functest.c](sw/device/tests/crypto/rsa_3072_signature_functest.c)
- [sw/device/tests/crypto/rsa_4096_signature_functest.c](sw/device/tests/crypto/rsa_4096_signature_functest.c)
- [sw/device/tests/crypto/testvectors/BUILD](sw/device/tests/crypto/testvectors/BUILD)
- [sw/device/tests/crypto/testvectors/wycheproof/rsa_3072_verify_parse_testvectors.py](sw/device/tests/crypto/testvectors/wycheproof/rsa_3072_verify_parse_testvectors.py)
- [sw/host/cryptotest/testvectors/acvp/BUILD](sw/host/cryptotest/testvectors/acvp/BUILD)
- [sw/host/cryptotest/testvectors/acvp/aes_expected.hjson](sw/host/cryptotest/testvectors/acvp/aes_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/aes_vectors.hjson](sw/host/cryptotest/testvectors/acvp/aes_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/cshake_expected.json](sw/host/cryptotest/testvectors/acvp/cshake_expected.json)
- [sw/host/cryptotest/testvectors/acvp/cshake_vectors.json](sw/host/cryptotest/testvectors/acvp/cshake_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/ecdsa_expected.hjson](sw/host/cryptotest/testvectors/acvp/ecdsa_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/ecdsa_vectors.hjson](sw/host/cryptotest/testvectors/acvp/ecdsa_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/eddsa_expected.hjson](sw/host/cryptotest/testvectors/acvp/eddsa_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/eddsa_vectors.hjson](sw/host/cryptotest/testvectors/acvp/eddsa_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/hmac_sha256_expected.json](sw/host/cryptotest/testvectors/acvp/hmac_sha256_expected.json)
- [sw/host/cryptotest/testvectors/acvp/hmac_sha256_vectors.json](sw/host/cryptotest/testvectors/acvp/hmac_sha256_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/kmac_expected.hjson](sw/host/cryptotest/testvectors/acvp/kmac_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/kmac_vectors.hjson](sw/host/cryptotest/testvectors/acvp/kmac_vectors.hjson)
- [sw/host/cryptotest/testvectors/acvp/rsa_expected.json](sw/host/cryptotest/testvectors/acvp/rsa_expected.json)
- [sw/host/cryptotest/testvectors/acvp/rsa_keygen_vectors.json](sw/host/cryptotest/testvectors/acvp/rsa_keygen_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/rsa_vectors.json](sw/host/cryptotest/testvectors/acvp/rsa_vectors.json)
- [sw/host/cryptotest/testvectors/acvp/sha_expected.hjson](sw/host/cryptotest/testvectors/acvp/sha_expected.hjson)
- [sw/host/cryptotest/testvectors/acvp/sha_vectors.hjson](sw/host/cryptotest/testvectors/acvp/sha_vectors.hjson)
- [sw/host/cryptotest/testvectors/data/BUILD](sw/host/cryptotest/testvectors/data/BUILD)
- [sw/host/cryptotest/testvectors/data/schemas/BUILD](sw/host/cryptotest/testvectors/data/schemas/BUILD)
- [sw/host/cryptotest/testvectors/data/schemas/ed25519_schema.json](sw/host/cryptotest/testvectors/data/schemas/ed25519_schema.json)
- [sw/host/cryptotest/testvectors/parsers/BUILD](sw/host/cryptotest/testvectors/parsers/BUILD)
- [sw/host/cryptotest/testvectors/parsers/wycheproof_ed25519_parser.py](sw/host/cryptotest/testvectors/parsers/wycheproof_ed25519_parser.py)
- [sw/host/cryptotest/testvectors/parsers/wycheproof_rsa_parser.py](sw/host/cryptotest/testvectors/parsers/wycheproof_rsa_parser.py)
- [sw/host/cryptotest/ujson_lib/BUILD](sw/host/cryptotest/ujson_lib/BUILD)
- [sw/host/cryptotest/ujson_lib/src/lib.rs](sw/host/cryptotest/ujson_lib/src/lib.rs)
- [sw/host/tests/chip/spi_device_ujson_console_test/src/main.rs](sw/host/tests/chip/spi_device_ujson_console_test/src/main.rs)
- [sw/host/tests/crypto/acvp/BUILD](sw/host/tests/crypto/acvp/BUILD)
- [sw/host/tests/crypto/acvp/src/aes.rs](sw/host/tests/crypto/acvp/src/aes.rs)
- [sw/host/tests/crypto/acvp/src/cshake.rs](sw/host/tests/crypto/acvp/src/cshake.rs)
- [sw/host/tests/crypto/acvp/src/ecdsa.rs](sw/host/tests/crypto/acvp/src/ecdsa.rs)
- [sw/host/tests/crypto/acvp/src/eddsa.rs](sw/host/tests/crypto/acvp/src/eddsa.rs)
- [sw/host/tests/crypto/acvp/src/hmac.rs](sw/host/tests/crypto/acvp/src/hmac.rs)
- [sw/host/tests/crypto/acvp/src/kmac.rs](sw/host/tests/crypto/acvp/src/kmac.rs)
- [sw/host/tests/crypto/acvp/src/main.rs](sw/host/tests/crypto/acvp/src/main.rs)
- [sw/host/tests/crypto/acvp/src/rsa.rs](sw/host/tests/crypto/acvp/src/rsa.rs)
- [sw/host/tests/crypto/aes_gcm_nist_kat/src/main.rs](sw/host/tests/crypto/aes_gcm_nist_kat/src/main.rs)
- [sw/host/tests/crypto/aes_nist_kat/src/main.rs](sw/host/tests/crypto/aes_nist_kat/src/main.rs)
- [sw/host/tests/crypto/drbg_kat/src/main.rs](sw/host/tests/crypto/drbg_kat/src/main.rs)
- [sw/host/tests/crypto/ecdh_kat/src/main.rs](sw/host/tests/crypto/ecdh_kat/src/main.rs)
- [sw/host/tests/crypto/ecdsa_kat/src/main.rs](sw/host/tests/crypto/ecdsa_kat/src/main.rs)
- [sw/host/tests/crypto/hash_kat/src/main.rs](sw/host/tests/crypto/hash_kat/src/main.rs)
- [sw/host/tests/crypto/hmac_kat/src/main.rs](sw/host/tests/crypto/hmac_kat/src/main.rs)
- [sw/host/tests/crypto/kmac_kat/src/main.rs](sw/host/tests/crypto/kmac_kat/src/main.rs)
- [sw/host/tests/crypto/rsa_kat/src/main.rs](sw/host/tests/crypto/rsa_kat/src/main.rs)
- [sw/host/tests/crypto/sphincsplus_kat/src/main.rs](sw/host/tests/crypto/sphincsplus_kat/src/main.rs)
- [third_party/wycheproof/extensions.bzl](third_party/wycheproof/extensions.bzl)

</details>



## Purpose and Scope

This page covers the Cryptotest framework: the infrastructure used to validate OpenTitan's cryptographic library implementations against standard Known Answer Test (KAT) vectors. It describes the `cryptotest` Bazel macro defined in `sw/device/tests/crypto/cryptotest/cryptotest.bzl`, the device-side firmware in `sw/device/tests/crypto/cryptotest/firmware/firmware.c` that executes crypto operations, the ujson-based command serialization layer in `sw/device/tests/crypto/cryptotest/json/`, and the host-side Rust harnesses that drive test vectors.

For details on cryptographic drivers and library functions under test, see [Cryptographic Drivers and Symmetric Primitives](#4.2.1). For information on the device testing framework in general, see [Device Libraries and Testing Framework](#4.4).

Sources: [sw/device/tests/crypto/cryptotest/cryptotest.bzl:1-122](), [sw/device/tests/crypto/cryptotest/firmware/firmware.c:1-136]()

---

## Architecture Overview

The Cryptotest framework is a split-execution test system. The host loads JSON test vectors, serializes each test case over a SPI console to the device, and the device executes the cryptographic operation using the production cryptolib (`otcrypto_*`). The device responds with the result via ujson serialization, and the host verifies it against expected values.

```mermaid
flowchart TD
    TV["JsonTestVectors\n(NIST CAVP / Wycheproof)"]
    HR["HostRustHarness\n(sw/host/tests/crypto/rsa_kat/src/main.rs)"]
    CC["CryptotestCommands\n(sw/host/cryptotest/ujson_lib)"]
    SPI["SpiConsoleDevice\n(kOttfConsoleSpiDevice)"]
    FW["DeviceFirmware\n(firmware.c: process_cmd)"]
    DH["AlgorithmHandler\n(rsa.c: handle_rsa)"]
    CL["OpenTitanCryptolib\n(otcrypto_rsa_verify)"]
    RESP["UjsonResponse\n(RESP_OK / ujson_serialize)"]

    TV -->|"deserializes"| HR
    HR -->|"ConsoleSend::send"| CC
    CC -->|"serialized bytes"| SPI
    SPI -->|"ujson_deserialize_cryptotest_cmd_t"| FW
    FW -->|"switch cmd"| DH
    DH -->|"calls"| CL
    CL -->|"returns status"| DH
    DH -->|"ujson_serialize_*"| RESP
    RESP -->|"ConsoleRecv::recv"| HR
```

Sources: [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-127](), [sw/host/tests/crypto/rsa_kat/src/main.rs:168-237](), [sw/host/cryptotest/ujson_lib/src/lib.rs:1-14]()

---

## The `cryptotest` Bazel Macro

All Cryptotest targets are defined using the `cryptotest()` macro from [sw/device/tests/crypto/cryptotest/cryptotest.bzl:64-122](). It wraps `opentitan_test` and configures the shared firmware binary together with algorithm-specific test vectors and a host-side test harness.

**Macro parameters:**

| Parameter | Type | Description |
|---|---|---|
| `name` | string | Bazel target name |
| `test_vectors` | list | Bazel data targets for JSON vector files |
| `test_args` | string | Command-line flags passed to the harness (`rootpath` references to vector files) |
| `test_harness` | label | Host-side Rust binary target |
| `slow_test` | bool | If `True`, tagged as `slow_test` (runs in nightly CI only) |

The macro uses the single shared firmware binary from `//sw/device/tests/crypto/cryptotest/firmware:firmware.c` and supports execution environments defined in `CRYPTOTEST_EXEC_ENVS`:

| Execution Environment | Target Label |
|---|---|
| FPGA CW340 Test ROM | `//hw/top_earlgrey:fpga_cw340_test_rom` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:23]() |
| FPGA CW340 SiVal ROM_EXT | `//hw/top_earlgrey:fpga_cw340_sival_rom_ext` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:24]() |
| QEMU ROM with Fake Keys | `//hw/top_earlgrey:sim_qemu_rom_with_fake_keys` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:25]() |
| QEMU SiVal ROM_EXT | `//hw/top_earlgrey:sim_qemu_sival_rom_ext` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:26]() |
| Silicon Owner ROM_EXT | `EARLGREY_SILICON_OWNER_ROM_EXT_ENVS` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:27]() |

Sources: [sw/device/tests/crypto/cryptotest/cryptotest.bzl:16-122](), [sw/device/tests/crypto/cryptotest/BUILD:23-198]()

---

## Device-Side Firmware

### Entry Point and Command Dispatch

The firmware image is built from `sw/device/tests/crypto/cryptotest/firmware/firmware.c` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:85](). On startup, `test_main` initializes `otcrypto_init()`, clears CPU control bits for SPI stability, and enters `process_cmd()` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:129-136]().

`process_cmd` runs an infinite loop deserializing `cryptotest_cmd_t` via `ujson_deserialize_cryptotest_cmd_t` and dispatching to algorithm handlers [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-127]().

Sources: [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-136]()

### Per-Algorithm Handler Libraries

Each algorithm handler is implemented as a `cc_library` in `sw/device/tests/crypto/cryptotest/firmware/BUILD`. All handlers are aggregated into `FIRMWARE_DEPS` [sw/device/tests/crypto/cryptotest/cryptotest.bzl:29-57]().

| Library Target | Source File | Handler Function | Cryptolib API |
|---|---|---|---|
| `//sw/device/tests/crypto/cryptotest/firmware:aes` [sw/device/tests/crypto/cryptotest/firmware/BUILD:14]() | `aes.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:16]() | `handle_aes` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:65]() | `otcrypto_aes_*` |
| `//sw/device/tests/crypto/cryptotest/firmware:ecdsa` [sw/device/tests/crypto/cryptotest/firmware/BUILD:47]() | `ecdsa.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:48]() | `handle_ecdsa` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:73]() | `otcrypto_ecc_p256_*` [sw/device/tests/crypto/cryptotest/firmware/ecdsa.c:90]() |
| `//sw/device/tests/crypto/cryptotest/firmware:ecdh` [sw/device/tests/crypto/cryptotest/firmware/BUILD:79]() | `ecdh.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:80]() | `handle_ecdh` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:77]() | `otcrypto_ecc_p256_private_key_import` [sw/device/tests/crypto/cryptotest/firmware/ecdh.c:135]() |
| `//sw/device/tests/crypto/cryptotest/firmware:rsa` [sw/device/tests/crypto/cryptotest/firmware/BUILD:190]() | `rsa.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:192]() | `handle_rsa` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:108]() | `run_rsa.h` [sw/device/tests/crypto/cryptotest/firmware/rsa.c:10]() |
| `//sw/device/tests/crypto/cryptotest/firmware:hash` [sw/device/tests/crypto/cryptotest/firmware/BUILD:140]() | `hash.c` [sw/device/tests/crypto/cryptotest/firmware/BUILD:141]() | `handle_hash` [sw/device/tests/crypto/cryptotest/firmware/firmware.c:82]() | `otcrypto_sha2_*` / `otcrypto_sha3_*` |

Sources: [sw/device/tests/crypto/cryptotest/firmware/BUILD:14-218](), [sw/device/tests/crypto/cryptotest/firmware/firmware.c:59-127]()

---

## ujson Command Serialization Layer

### C Header Definitions

Each algorithm family defines command structs and subcommands using `UJSON_SERDE_STRUCT` and `UJSON_SERDE_ENUM` macros in `sw/device/tests/crypto/cryptotest/json/`. For example, `rsa_commands.h` defines `rsa_subcommand_t` and structs like `cryptotest_rsa_sign_t` and `cryptotest_rsa_verify_t` [sw/device/tests/crypto/cryptotest/json/rsa_commands.h:26-59]().

Sources: [sw/device/tests/crypto/cryptotest/json/rsa_commands.h:1-155]()

### Rust Binding Generation

The `ujson_rust()` macro in `sw/host/cryptotest/ujson_lib/BUILD` parses C headers to generate Rust structs and enums compile-time, packaged into the `cryptotest_commands` Rust crate [sw/host/cryptotest/ujson_lib/src/lib.rs:1-14]().

```mermaid
flowchart LR
    subgraph CHeaderSpace["C Header Files (sw/device/tests/crypto/cryptotest/json/)"]
        CH1["commands.h\nUJSON_SERDE_ENUM(CryptotestCommand)"]
        CH2["rsa_commands.h\nUJSON_SERDE_STRUCT(CryptotestRsaVerify)"]
        CH3["hash_commands.h\nUJSON_SERDE_STRUCT(CryptotestHashMessage)"]
    end

    subgraph BazelMacro["ujson_rust() Bazel Macro"]
        GEN["Generated .rs Bindings"]
    end

    subgraph RustCrate["cryptotest_commands Crate (sw/host/cryptotest/ujson_lib)"]
        LIB["rust_library :cryptotest_commands\nsrc/commands.rs\nsrc/rsa_commands.rs\nsrc/hash_commands.rs"]
    end

    CH1 -->|"ujson_rust"| GEN
    CH2 -->|"ujson_rust"| GEN
    CH3 -->|"ujson_rust"| GEN
    GEN -->|"include! macro"| LIB
```

Sources: [sw/host/cryptotest/ujson_lib/BUILD:1-63](), [sw/host/cryptotest/ujson_lib/src/lib.rs:1-14]()

---

## Host-Side Test Harnesses

Host test runners (such as `sw/host/tests/crypto/rsa_kat/src/main.rs` and `sw/host/tests/crypto/acvp/src/main.rs`) parse JSON test vector sets, send commands via `ConsoleSend::send` over `SpiConsoleDevice`, receive responses via `ConsoleRecv::recv`, and validate outputs against expected values [sw/host/tests/crypto/rsa_kat/src/main.rs:200-237](), [sw/host/tests/crypto/acvp/src/main.rs:1-35]().

Sources: [sw/host/tests/crypto/rsa_kat/src/main.rs:1-237](), [sw/host/tests/crypto/acvp/src/main.rs:1-112]()

---

## Test Vector Sources

Test vectors are integrated under `sw/host/cryptotest/testvectors/data/BUILD` using parser binaries and `run_binary` rules [sw/host/cryptotest/testvectors/data/BUILD:1-173]().

| Test Vector Source | Parser Tool | Target Algorithms |
|---|---|---|
| `@nist_cavp_drbg_sp_800_90a_root//` [sw/host/cryptotest/testvectors/data/BUILD:14]() | `nist_cavp_drbg_parser` [sw/host/cryptotest/testvectors/data/BUILD:42]() | CTR-DRBG [sw/host/cryptotest/testvectors/data/BUILD:28]() |
| `@nist_cavp_ecdsa_fips_186_4//` [sw/host/cryptotest/testvectors/data/BUILD:93]() | `nist_cavp_ecdsa_parser` [sw/host/cryptotest/testvectors/data/BUILD:106]() | ECDSA [sw/host/cryptotest/testvectors/data/BUILD:90]() |
| `@wycheproof//` [sw/host/cryptotest/testvectors/data/BUILD:135]() | `wycheproof_ecdsa_parser` [sw/host/cryptotest/testvectors/data/BUILD:147]() | Wycheproof ECDSA, RSA, Ed25519 [sw/host/cryptotest/testvectors/data/BUILD:149-173]() |

Sources: [sw/host/cryptotest/testvectors/data/BUILD:1-173]()

---

## Running Tests

Cryptotest targets are executed via Bazel test suites or manually via `bazel run`. For example, running ACVP HMAC tests:

```bash
./bazelisk.sh run \
    //sw/device/tests/crypto/cryptotest:hmac_sha256_acvp_fpga_cw340_sival_rom_ext
```

Test definitions and suites are located in `sw/device/tests/crypto/cryptotest/BUILD` [sw/device/tests/crypto/cryptotest/BUILD:30-198]().

Sources: [sw/device/tests/crypto/cryptotest/BUILD:1-198]()

---

