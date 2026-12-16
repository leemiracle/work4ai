<!-- source: DeepWiki mcp.deepwiki.com · repo alesha-pro/llm.asm · page 6 Testing & Verification · fetched 2026-12-07 -->

# Testing & Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/test_math.py](scripts/test_math.py)
- [scripts/verify_ref.py](scripts/verify_ref.py)

</details>



The testing and verification framework in `llm.asm` ensures the mathematical, functional, and performance correctness of pure x86-64 NASM implementations across all three project phases. Because the codebase implements everything from low-level SIMD math and quantized matrix multiplication [scripts/test_math.py:2]() to a full Large Language Model inference engine [scripts/verify_ref.py:1](), bare-metal OS, and a from-scratch training engine, rigorous cross-validation against NumPy and PyTorch references is essential.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["MathKernelVerification"]
        B["InferenceAndOSParity"]
        C["GradientVerification"]
    end

    subgraph "CodeEntitySpace"
        D["scripts/test_math.py"]
        E["scripts/verify_ref.py"]
        F["scripts/verify_os.py"]
        G["scripts/verify_train_ref.py"]
    end

    A --> D
    B --> E
    B --> F
    C --> G
```
Sources: [scripts/test_math.py:1](), [scripts/verify_ref.py:1]()

## 6.1 Math Kernel Unit Tests

Mathematical primitives—including `fast_expf_avx2`, `fast_sincosf`, `rmsnorm_avx2`, `silu_mul_avx2`, and quantized Q8_0 matrix multiplication [scripts/test_math.py:2]()—are thoroughly tested by streaming binary test vectors through `test_math.asm` and comparing outputs against NumPy [scripts/test_math.py:8](). The verification script `scripts/test_math.py` passes float32 arrays covering extreme inputs, edge cases, and large ranges over standard input, reads back raw stdout buffers [scripts/test_math.py:62](), and enforces strict relative and absolute error thresholds (e.g., `< 1e-6` for exponential and normalization routines, `< 1e-12` for RoPE frequency initializations) [scripts/test_math.py:128-141]().

For details, see [Math Kernel Unit Tests](#6.1).

Sources: [scripts/test_math.py:1-143]()

## 6.2 Inference & OS Parity Checks

To verify that the Phase 1 inference binary (`asm-llm`) and Phase 2 bare-metal OS produce identical token outputs and logits compared to modern frameworks, the verification harness `scripts/verify_ref.py` implements an independent Python/NumPy reference model (`AsmBinModel`) that directly parses `.asmbin` model weight files [scripts/verify_ref.py:3](). It evaluates tokenization, BPE merge hash table lookups [scripts/verify_ref.py:145](), and forward-pass logits against PyTorch BF16/FP32 reference executions and assembly runtimes [scripts/verify_ref.py:5](). Additionally, automated QEMU harness scripts (`verify_os.py`) validate bare-metal console output and state transitions.

For details, see [Inference & OS Parity Checks](#6.2).

Sources: [scripts/verify_ref.py:1-177]()

## 6.3 Gradient Verification

Phase 3 introduces a from-scratch FP32 training engine (`asm-gpt-train`), which requires exacting verification of backpropagation, tensor gradients, and optimizer updates. The script `scripts/verify_train_ref.py` compares per-tensor gradients, activation derivatives, and AdamW weight updates directly against PyTorch CPU reference modules to ensure numerical alignment throughout training loops and parameter updates.

For details, see [Gradient Verification](#6.3).

Sources: [scripts/test_math.py:2](), [scripts/verify_ref.py:5]()

---

