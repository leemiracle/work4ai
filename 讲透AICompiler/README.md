# 讲透AICompiler — 编译器/算子/计算图/AI编译器知识库（2026-11-17）

GitHub 官方 API 实时抓取的 171 仓精选清单（八类：AI编译器本体/框架图编译/推理引擎/算子库/通用编译器语言/自动微分/教学/归档补遗）。
产物三件套：本地仓（/usr-data/data2/repos/compiler-projects/，命中三根目录盘点→软链，缺失→三通道降级克隆）+ DeepWiki 全量 + 状态表。

**终态**：DeepWiki TRUE_100 = **149** ｜ 已有产物(他组指针) = **18** ｜ NOT_INDEXED = **4** ｜ 其他 = 0
本地：软链 43 ｜ 本地已有 0 ｜ 新克隆 128 ｜ 待/失败 0

> 新抓产物在本组 `讲透AICompiler/llvm_llvm-project/deepwiki/`；带「已有产物」指针的仓复用讲透宇宙既有单元。
> NOT_INDEXED 4 仓（MetaPython/neural-speed/Tencent/Forward/nunchaku）走 repo-docs 兜底（见 PROGRESS）。

| slug | 类别 | Star | 本地 | DeepWiki | 产物路径 |
|---|---|---|---|---|---|
| [tensorflow/tensorflow](https://github.com/tensorflow/tensorflow) | framework | 201607 | 克隆(direct) | TRUE_100 | 讲透AICompiler/tensorflow_tensorflow/deepwiki |
| [ollama/ollama](https://github.com/ollama/ollama) | runtime | 187277 | 软链→~/ai/ollama | TRUE_100 | 讲透AICompiler/ollama_ollama/deepwiki |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) | runtime | 135375 | 软链→~/ai/llama.cpp | TRUE_100 | 讲透AICompiler/ggml-org_llama.cpp/deepwiki |
| [rust-lang/rust](https://github.com/rust-lang/rust) | compiler-lang | 122082 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/rust-lang_rust/deepwiki |
| [pytorch/pytorch](https://github.com/pytorch/pytorch) | framework | 105588 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/pytorch | TRUE_100 | 讲透AICompiler/pytorch_pytorch/deepwiki |
| [vllm-project/vllm](https://github.com/vllm-project/vllm) | runtime | 97058 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/vllm | 已有产物(他组) | 讲透宇宙/02-透/讲透vLLM/deepwiki/INDEX.md |
| [keras-team/keras](https://github.com/keras-team/keras) | framework | 64425 | 克隆(direct) | TRUE_100 | 讲透AICompiler/keras-team_keras/deepwiki |
| [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) | runtime | 55253 | 克隆(direct) | TRUE_100 | 讲透AICompiler/ggml-org_whisper.cpp/deepwiki |
| [microsoft/DeepSpeed](https://github.com/microsoft/DeepSpeed) | kernel | 43330 | 软链→~/ai/DeepSpeed | 已有产物(他组) | 讲透宇宙/03-查/讲透DeepSpeed/deepwiki/INDEX.md |
| [ziglang/zig](https://github.com/ziglang/zig) | compiler-lang | 43264 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/ziglang_zig/deepwiki |
| [llvm/llvm-project](https://github.com/llvm/llvm-project) | compiler-ai | 41469 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/llvm_llvm-project/deepwiki |
| [sgl-project/sglang](https://github.com/sgl-project/sglang) | runtime | 38956 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/sglang | 已有产物(他组) | 讲透宇宙/02-透/讲透SGLang/deepwiki/INDEX.md |
| [jax-ml/jax](https://github.com/jax-ml/jax) | framework | 36634 | 克隆(direct) | TRUE_100 | 讲透AICompiler/jax-ml_jax/deepwiki |
| [tinygrad/tinygrad](https://github.com/tinygrad/tinygrad) | framework | 33932 | 克隆(direct) | TRUE_100 | 讲透AICompiler/tinygrad_tinygrad/deepwiki |
| [modular/modular](https://github.com/modular/modular) | framework | 30148 | 克隆(direct) | TRUE_100 | 讲透AICompiler/modular_modular/deepwiki |
| [taichi-dev/taichi](https://github.com/taichi-dev/taichi) | compiler-ai | 28458 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/taichi-dev_taichi/deepwiki |
| [v8/v8](https://github.com/v8/v8) | compiler-lang | 25333 | 软链→/usr-data/data1/browser/chromium/src/v8 | TRUE_100 | 讲透AICompiler/v8_v8/deepwiki |
| [Dao-AILab/flash-attention](https://github.com/Dao-AILab/flash-attention) | kernel | 25307 | 软链→~/ai/flash-attention | TRUE_100 | 讲透AICompiler/Dao-AILab_flash-attention/deepwiki |
| [PaddlePaddle/Paddle](https://github.com/PaddlePaddle/Paddle) | framework | 24147 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/PaddlePaddle_Paddle/deepwiki |
| [Tencent/ncnn](https://github.com/Tencent/ncnn) | runtime | 24055 | 克隆(direct) | TRUE_100 | 讲透AICompiler/Tencent_ncnn/deepwiki |
| [lukasmasuch/best-of-ml-python](https://github.com/lukasmasuch/best-of-ml-python) | edu | 23870 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/lukasmasuch_best-of-ml-python/deepwiki |
| [mlc-ai/mlc-llm](https://github.com/mlc-ai/mlc-llm) | compiler-ai | 23399 | 软链→~/ai/mlc-llm | 已有产物(他组) | 讲透宇宙/02-透/讲透MLC-LLM/deepwiki/INDEX.md |
| [RustPython/RustPython](https://github.com/RustPython/RustPython) | compiler-lang | 22488 | 克隆(direct) | TRUE_100 | 讲透AICompiler/RustPython_RustPython/deepwiki |
| [microsoft/onnxruntime](https://github.com/microsoft/onnxruntime) | runtime | 22328 | 软链→/usr-data/data2/repos/agent-repos/microsoft/onnxruntime | 已有产物(他组) | 讲透宇宙/03-查/讲透onnxruntime/deepwiki/INDEX.md |
| [micropython/micropython](https://github.com/micropython/micropython) | compiler-lang | 22205 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/micropython_micropython/deepwiki |
| [gleam-lang/gleam](https://github.com/gleam-lang/gleam) | compiler-lang | 22070 | 克隆(direct) | TRUE_100 | 讲透AICompiler/gleam-lang_gleam/deepwiki |
| [oracle/graal](https://github.com/oracle/graal) | compiler-lang | 21755 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/oracle_graal/deepwiki |
| [onnx/onnx](https://github.com/onnx/onnx) | runtime | 21696 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/onnx | 已有产物(他组) | 讲透宇宙/03-查/讲透onnx/deepwiki/INDEX.md |
| [apache/mxnet](https://github.com/apache/mxnet) | framework | 20791 | 克隆(direct) | TRUE_100 | 讲透AICompiler/apache_mxnet/deepwiki |
| [triton-lang/triton](https://github.com/triton-lang/triton) | compiler-ai | 20588 | 软链→/usr-data/data2/repos/triton | 已有产物(他组) | 讲透宇宙/02-透/讲透Triton/deepwiki/INDEX.md |
| [crystal-lang/crystal](https://github.com/crystal-lang/crystal) | compiler-lang | 20503 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/crystal-lang_crystal/deepwiki |
| [mlc-ai/web-llm](https://github.com/mlc-ai/web-llm) | runtime | 19383 | 软链→~/ai/web-llm | 已有产物(他组) | 讲透宇宙/02-透/讲透WebLLM/deepwiki/INDEX.md |
| [compiler-explorer/compiler-explorer](https://github.com/compiler-explorer/compiler-explorer) | edu | 19192 | 软链→/usr-data/data1/reverse/resources/refs/repos/compiler-explorer/compiler-explorer | TRUE_100 | 讲透AICompiler/compiler-explorer_compiler-explorer/deepwiki |
| [tensorflow/tfjs](https://github.com/tensorflow/tfjs) | runtime | 19160 | 克隆(direct) | TRUE_100 | 讲透AICompiler/tensorflow_tfjs/deepwiki |
| [bytecodealliance/wasmtime](https://github.com/bytecodealliance/wasmtime) | compiler-lang | 18864 | 克隆(direct) | TRUE_100 | 讲透AICompiler/bytecodealliance_wasmtime/deepwiki |
| [nim-lang/Nim](https://github.com/nim-lang/Nim) | compiler-lang | 18313 | 克隆(direct) | TRUE_100 | 讲透AICompiler/nim-lang_Nim/deepwiki |
| [AssemblyScript/assemblyscript](https://github.com/AssemblyScript/assemblyscript) | compiler-lang | 18045 | 克隆(direct) | TRUE_100 | 讲透AICompiler/AssemblyScript_assemblyscript/deepwiki |
| [tinygo-org/tinygo](https://github.com/tinygo-org/tinygo) | compiler-lang | 17919 | 克隆(direct) | TRUE_100 | 讲透AICompiler/tinygo-org_tinygo/deepwiki |
| [exaloop/codon](https://github.com/exaloop/codon) | compiler-lang | 16862 | 克隆(direct) | TRUE_100 | 讲透AICompiler/exaloop_codon/deepwiki |
| [alibaba/MNN](https://github.com/alibaba/MNN) | runtime | 16548 | 克隆(direct) | TRUE_100 | 讲透AICompiler/alibaba_MNN/deepwiki |
| [tracel-ai/burn](https://github.com/tracel-ai/burn) | framework | 16290 | 克隆(direct) | TRUE_100 | 讲透AICompiler/tracel-ai_burn/deepwiki |
| [Nuitka/Nuitka](https://github.com/Nuitka/Nuitka) | compiler-lang | 15242 | 克隆(direct) | TRUE_100 | 讲透AICompiler/Nuitka_Nuitka/deepwiki |
| [NVIDIA/TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM) | runtime | 15084 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/TensorRT-LLM | TRUE_100 | 讲透AICompiler/NVIDIA_TensorRT-LLM/deepwiki |
| [unifyai/ivy](https://github.com/unifyai/ivy) | autodiff | 14166 | 克隆(direct) | 已有产物(他组) | 讲透宇宙/03-查/讲透ivy/deepwiki/INDEX.md |
| [apache/tvm](https://github.com/apache/tvm) | compiler-ai | 13904 | 软链→~/ai/tvm | 已有产物(他组) | 讲透宇宙/03-查/讲透TVM/deepwiki/INDEX.md |
| [DoctorWkt/acwj](https://github.com/DoctorWkt/acwj) | edu | 13476 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/DoctorWkt_acwj/deepwiki |
| [NVIDIA/TensorRT](https://github.com/NVIDIA/TensorRT) | runtime | 13462 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/TensorRT | TRUE_100 | 讲透AICompiler/NVIDIA_TensorRT/deepwiki |
| [gopherjs/gopherjs](https://github.com/gopherjs/gopherjs) | compiler-lang | 13199 | 克隆(direct) | TRUE_100 | 讲透AICompiler/gopherjs_gopherjs/deepwiki |
| [srush/GPU-Puzzles](https://github.com/srush/GPU-Puzzles) | kernel | 12575 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/srush_GPU-Puzzles/deepwiki |
| [cupy/cupy](https://github.com/cupy/cupy) | kernel | 12409 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/cupy_cupy/deepwiki |
| [odin-lang/Odin](https://github.com/odin-lang/Odin) | compiler-lang | 12354 | 克隆(direct) | TRUE_100 | 讲透AICompiler/odin-lang_Odin/deepwiki |
| [xlite-dev/LeetCUDA](https://github.com/xlite-dev/LeetCUDA) | kernel | 12185 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/xlite-dev_LeetCUDA/deepwiki |
| [gcc-mirror/gcc](https://github.com/gcc-mirror/gcc) | compiler-lang | 11366 | 克隆(direct) | TRUE_100 | 讲透AICompiler/gcc-mirror_gcc/deepwiki |
| [numba/numba](https://github.com/numba/numba) | compiler-lang | 11214 | 克隆(direct) | TRUE_100 | 讲透AICompiler/numba_numba/deepwiki |
| [openvinotoolkit/openvino](https://github.com/openvinotoolkit/openvino) | runtime | 11174 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/openvinotoolkit_openvino/deepwiki |
| [munificent/craftinginterpreters](https://github.com/munificent/craftinginterpreters) | edu | 11162 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/munificent_craftinginterpreters/deepwiki |
| [NVIDIA/cutlass](https://github.com/NVIDIA/cutlass) | kernel | 10735 | 软链→~/ai/cutlass | TRUE_100 | 讲透AICompiler/NVIDIA_cutlass/deepwiki |
| [aalhour/awesome-compilers](https://github.com/aalhour/awesome-compilers) | edu | 9957 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/aalhour_awesome-compilers/deepwiki |
| [NVIDIA/cuda-samples](https://github.com/NVIDIA/cuda-samples) | kernel | 9773 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/cuda-samples | TRUE_100 | 讲透AICompiler/NVIDIA_cuda-samples/deepwiki |
| [Oneflow-Inc/oneflow](https://github.com/Oneflow-Inc/oneflow) | framework | 9434 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/Oneflow-Inc_oneflow/deepwiki |
| [deepseek-ai/DeepGEMM](https://github.com/deepseek-ai/DeepGEMM) | kernel | 9201 | 软链→~/ai/DeepGEMM | 已有产物(他组) | 讲透宇宙/02-透/讲透DeepGEMM/deepwiki/ |
| [NVIDIA/apex](https://github.com/NVIDIA/apex) | kernel | 9007 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/apex | TRUE_100 | 讲透AICompiler/NVIDIA_apex/deepwiki |
| [tile-ai/tilelang](https://github.com/tile-ai/tilelang) | compiler-ai | 8982 | 软链→~/ai/tilelang | TRUE_100 | 讲透AICompiler/tile-ai_tilelang/deepwiki |
| [WebAssembly/binaryen](https://github.com/WebAssembly/binaryen) | compiler-lang | 8681 | 克隆(direct) | TRUE_100 | 讲透AICompiler/WebAssembly_binaryen/deepwiki |
| [bitsandbytes-foundation/bitsandbytes](https://github.com/bitsandbytes-foundation/bitsandbytes) | kernel | 8543 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/bitsandbytes-foundation_bitsandbytes/deepwiki |
| [google/trax](https://github.com/google/trax) | framework | 8300 | 克隆(direct) | TRUE_100 | 讲透AICompiler/google_trax/deepwiki |
| [elm/compiler](https://github.com/elm/compiler) | compiler-lang | 7941 | 克隆(direct) | TRUE_100 | 讲透AICompiler/elm_compiler/deepwiki |
| [HIPS/autograd](https://github.com/HIPS/autograd) | autodiff | 7553 | 克隆(direct) | TRUE_100 | 讲透AICompiler/HIPS_autograd/deepwiki |
| [EmbarkStudios/rust-gpu](https://github.com/EmbarkStudios/rust-gpu) | compiler-lang | 7550 | 克隆(direct) | TRUE_100 | 讲透AICompiler/EmbarkStudios_rust-gpu/deepwiki |
| [rescript-lang/rescript](https://github.com/rescript-lang/rescript) | compiler-lang | 7485 | 克隆(direct) | TRUE_100 | 讲透AICompiler/rescript-lang_rescript/deepwiki |
| [google/flax](https://github.com/google/flax) | framework | 7367 | 克隆(direct) | TRUE_100 | 讲透AICompiler/google_flax/deepwiki |
| [NVIDIA/warp](https://github.com/NVIDIA/warp) | kernel | 7321 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/warp | TRUE_100 | 讲透AICompiler/NVIDIA_warp/deepwiki |
| [HaxeFoundation/haxe](https://github.com/HaxeFoundation/haxe) | compiler-lang | 6961 | 克隆(direct) | TRUE_100 | 讲透AICompiler/HaxeFoundation_haxe/deepwiki |
| [flashinfer-ai/flashinfer](https://github.com/flashinfer-ai/flashinfer) | kernel | 6941 | 软链→~/ai/flashinfer | TRUE_100 | 讲透AICompiler/flashinfer-ai_flashinfer/deepwiki |
| [linkedin/Liger-Kernel](https://github.com/linkedin/Liger-Kernel) | kernel | 6704 | 软链→~/ai/Liger-Kernel | TRUE_100 | 讲透AICompiler/linkedin_Liger-Kernel/deepwiki |
| [halide/Halide](https://github.com/halide/Halide) | compiler-ai | 6640 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/halide_Halide/deepwiki |
| [ocaml/ocaml](https://github.com/ocaml/ocaml) | compiler-lang | 6638 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/ocaml_ocaml/deepwiki |
| [wazero/wazero](https://github.com/wazero/wazero) | compiler-lang | 6469 | 克隆(direct) | TRUE_100 | 讲透AICompiler/wazero_wazero/deepwiki |
| [scala/scala3](https://github.com/scala/scala3) | compiler-lang | 6339 | 克隆(direct) | TRUE_100 | 讲透AICompiler/scala_scala3/deepwiki |
| [wasm-micro-runtime/wasm-micro-runtime](https://github.com/wasm-micro-runtime/wasm-micro-runtime) | compiler-lang | 6217 | 克隆(direct) | TRUE_100 | 讲透AICompiler/wasm-micro-runtime_wasm-micro-runtime/deepwiki |
| [google/highway](https://github.com/google/highway) | kernel | 5985 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/google_highway/deepwiki |
| [c3lang/c3c](https://github.com/c3lang/c3c) | compiler-lang | 5967 | 克隆(direct) | TRUE_100 | 讲透AICompiler/c3lang_c3c/deepwiki |
| [gorgonia/gorgonia](https://github.com/gorgonia/gorgonia) | autodiff | 5927 | 克隆(direct) | TRUE_100 | 讲透AICompiler/gorgonia_gorgonia/deepwiki |
| [chainer/chainer](https://github.com/chainer/chainer) | autodiff | 5916 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/chainer_chainer/deepwiki |
| [alangpierce/sucrase](https://github.com/alangpierce/sucrase) | compiler-lang | 5878 | 克隆(direct) | TRUE_100 | 讲透AICompiler/alangpierce_sucrase/deepwiki |
| [shader-slang/slang](https://github.com/shader-slang/slang) | compiler-lang | 5821 | 克隆(direct) | 已有产物(他组) | 讲透宇宙/03-查/讲透slang/deepwiki/INDEX.md |
| [chai2010/go-ast-book](https://github.com/chai2010/go-ast-book) | edu | 5507 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/chai2010_go-ast-book/deepwiki |
| [apache/groovy](https://github.com/apache/groovy) | compiler-lang | 5483 | 克隆(direct) | TRUE_100 | 讲透AICompiler/apache_groovy/deepwiki |
| [hylang/hy](https://github.com/hylang/hy) | compiler-lang | 5446 | 克隆(direct) | TRUE_100 | 讲透AICompiler/hylang_hy/deepwiki |
| [Rust-GPU/rust-cuda](https://github.com/Rust-GPU/rust-cuda) | compiler-lang | 5429 | 克隆(direct) | TRUE_100 | 讲透AICompiler/Rust-GPU_rust-cuda/deepwiki |
| [winglang/wing](https://github.com/winglang/wing) | compiler-lang | 5403 | 克隆(direct) | TRUE_100 | 讲透AICompiler/winglang_wing/deepwiki |
| [NVIDIA/cuml](https://github.com/NVIDIA/cuml) | kernel | 5321 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/cuml | TRUE_100 | 讲透AICompiler/NVIDIA_cuml/deepwiki |
| [NVIDIA/nccl](https://github.com/NVIDIA/nccl) | kernel | 5236 | 软链→~/ai/nccl | 已有产物(他组) | 讲透宇宙/02-透/讲透NCCL/deepwiki/INDEX.md |
| [pytorch/executorch](https://github.com/pytorch/executorch) | runtime | 5180 | 克隆(direct) | TRUE_100 | 讲透AICompiler/pytorch_executorch/deepwiki |
| [AutoGPTQ/AutoGPTQ](https://github.com/AutoGPTQ/AutoGPTQ) | kernel | 5068 | 克隆(direct) | TRUE_100 | 讲透AICompiler/AutoGPTQ_AutoGPTQ/deepwiki |
| [XiaoMi/mace](https://github.com/XiaoMi/mace) | runtime | 5055 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/XiaoMi_mace/deepwiki |
| [NVIDIA/thrust](https://github.com/NVIDIA/thrust) | kernel | 4994 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/NVIDIA_thrust/deepwiki |
| [arrayfire/arrayfire](https://github.com/arrayfire/arrayfire) | kernel | 4914 | 克隆(direct) | TRUE_100 | 讲透AICompiler/arrayfire_arrayfire/deepwiki |
| [MegEngine/MegEngine](https://github.com/MegEngine/MegEngine) | framework | 4807 | 克隆(direct) | TRUE_100 | 讲透AICompiler/MegEngine_MegEngine/deepwiki |
| [OpenNMT/CTranslate2](https://github.com/OpenNMT/CTranslate2) | runtime | 4753 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/OpenNMT_CTranslate2/deepwiki |
| [facebookincubator/AITemplate](https://github.com/facebookincubator/AITemplate) | compiler-ai | 4733 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/facebookincubator_AITemplate/deepwiki |
| [mindspore-ai/mindspore](https://github.com/mindspore-ai/mindspore) | framework | 4728 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/mindspore-ai_mindspore/deepwiki |
| [scala-js/scala-js](https://github.com/scala-js/scala-js) | compiler-lang | 4709 | 克隆(direct) | TRUE_100 | 讲透AICompiler/scala-js_scala-js/deepwiki |
| [scala-native/scala-native](https://github.com/scala-native/scala-native) | compiler-lang | 4706 | 克隆(direct) | TRUE_100 | 讲透AICompiler/scala-native_scala-native/deepwiki |
| [andreasfertig/cppinsights](https://github.com/andreasfertig/cppinsights) | edu | 4691 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/andreasfertig_cppinsights/deepwiki |
| [openxla/xla](https://github.com/openxla/xla) | compiler-ai | 4677 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/openxla_xla/deepwiki |
| [Tencent/TNN](https://github.com/Tencent/TNN) | runtime | 4664 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/Tencent_TNN/deepwiki |
| [asmjit/asmjit](https://github.com/asmjit/asmjit) | compiler-lang | 4641 | 克隆(direct) | TRUE_100 | 讲透AICompiler/asmjit_asmjit/deepwiki |
| [NVlabs/tiny-cuda-nn](https://github.com/NVlabs/tiny-cuda-nn) | kernel | 4548 | 克隆(direct) | TRUE_100 | 讲透AICompiler/NVlabs_tiny-cuda-nn/deepwiki |
| [OAID/Tengine](https://github.com/OAID/Tengine) | runtime | 4535 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/OAID_Tengine/deepwiki |
| [zyantific/zydis](https://github.com/zyantific/zydis) | compiler-lang | 4434 | 软链→/usr-data/data1/reverse/resources/native/repos/zyantific/zydis | TRUE_100 | 讲透AICompiler/zyantific_zydis/deepwiki |
| [ROCm/hip](https://github.com/ROCm/hip) | kernel | 4430 | 克隆(direct) | TRUE_100 | 讲透AICompiler/ROCm_hip/deepwiki |
| [onnxsim/onnxsim](https://github.com/onnxsim/onnxsim) | runtime | 4421 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/onnxsim_onnxsim/deepwiki |
| [dotnet/fsharp](https://github.com/dotnet/fsharp) | compiler-lang | 4353 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/dotnet_fsharp/deepwiki |
| [zml/zml](https://github.com/zml/zml) | compiler-ai | 4261 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/zml_zml/deepwiki |
| [parallel101/course](https://github.com/parallel101/course) | edu | 4231 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/parallel101_course/deepwiki |
| [root-project/cling](https://github.com/root-project/cling) | compiler-lang | 4212 | 克隆(direct) | TRUE_100 | 讲透AICompiler/root-project_cling/deepwiki |
| [uxlfoundation/oneDNN](https://github.com/uxlfoundation/oneDNN) | kernel | 4094 | 克隆(direct) | TRUE_100 | 讲透AICompiler/uxlfoundation_oneDNN/deepwiki |
| [NVIDIA/cuda-rust](https://github.com/NVIDIA/cuda-rust) | kernel | 4062 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/cuda-rust | TRUE_100 | 讲透AICompiler/NVIDIA_cuda-rust/deepwiki |
| [iree-org/iree](https://github.com/iree-org/iree) | compiler-ai | 4017 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/iree-org_iree/deepwiki |
| [thu-ml/SageAttention](https://github.com/thu-ml/SageAttention) | kernel | 4012 | 克隆(direct) | TRUE_100 | 讲透AICompiler/thu-ml_SageAttention/deepwiki |
| [vllm-project/llm-compressor](https://github.com/vllm-project/llm-compressor) | kernel | 3971 | 克隆(direct) | TRUE_100 | 讲透AICompiler/vllm-project_llm-compressor/deepwiki |
| [nunchux-ai/nunchaku](https://github.com/nunchux-ai/nunchaku) | kernel | 3968 | 克隆(direct) | NOT_INDEXED | 讲透AICompiler/nunchux-ai_nunchaku/deepwiki |
| [ballerina-platform/ballerina-lang](https://github.com/ballerina-platform/ballerina-lang) | compiler-lang | 3877 | 克隆(direct) | TRUE_100 | 讲透AICompiler/ballerina-platform_ballerina-lang/deepwiki |
| [facebookincubator/MetaPython](https://github.com/facebookincubator/MetaPython) | compiler-lang | 3793 | 克隆(gh-proxy) | NOT_INDEXED | 讲透AICompiler/facebookincubator_MetaPython/deepwiki |
| [KhronosGroup/glslang](https://github.com/KhronosGroup/glslang) | compiler-lang | 3618 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/KhronosGroup_glslang/deepwiki |
| [NVIDIA/TransformerEngine](https://github.com/NVIDIA/TransformerEngine) | kernel | 3605 | 软链→~/ai/TransformerEngine | TRUE_100 | 讲透AICompiler/NVIDIA_TransformerEngine/deepwiki |
| [eclipse-openj9/openj9](https://github.com/eclipse-openj9/openj9) | compiler-lang | 3548 | 克隆(direct) | TRUE_100 | 讲透AICompiler/eclipse-openj9_openj9/deepwiki |
| [huggingface/optimum](https://github.com/huggingface/optimum) | runtime | 3522 | 软链→/usr-data/data2/repos/agent-repos/huggingface/optimum | TRUE_100 | 讲透AICompiler/huggingface_optimum/deepwiki |
| [quickjs-zh/QuickJS](https://github.com/quickjs-zh/QuickJS) | compiler-lang | 3521 | 克隆(direct) | TRUE_100 | 讲透AICompiler/quickjs-zh_QuickJS/deepwiki |
| [sdiehl/write-you-a-haskell](https://github.com/sdiehl/write-you-a-haskell) | edu | 3493 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/sdiehl_write-you-a-haskell/deepwiki |
| [grain-lang/grain](https://github.com/grain-lang/grain) | compiler-lang | 3468 | 克隆(direct) | TRUE_100 | 讲透AICompiler/grain-lang_grain/deepwiki |
| [ForceInjection/AI-fundamentals](https://github.com/ForceInjection/AI-fundamentals) | edu | 3463 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/ForceInjection_AI-fundamentals/deepwiki |
| [gluon-lang/gluon](https://github.com/gluon-lang/gluon) | compiler-lang | 3461 | 克隆(direct) | TRUE_100 | 讲透AICompiler/gluon-lang_gluon/deepwiki |
| [pytorch/glow](https://github.com/pytorch/glow) | compiler-ai | 3319 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/pytorch_glow/deepwiki |
| [onnx/onnx-tensorrt](https://github.com/onnx/onnx-tensorrt) | runtime | 3246 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/onnx_onnx-tensorrt/deepwiki |
| [ARM-software/ComputeLibrary](https://github.com/ARM-software/ComputeLibrary) | kernel | 3209 | 软链→~/ai/ComputeLibrary | TRUE_100 | 讲透AICompiler/ARM-software_ComputeLibrary/deepwiki |
| [pytorch/ao](https://github.com/pytorch/ao) | framework | 3030 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/ao | 已有产物(他组) | 讲透宇宙/03-查/讲透ao/deepwiki/INDEX.md |
| [pytorch/TensorRT](https://github.com/pytorch/TensorRT) | runtime | 3020 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/TensorRT | 已有产物(他组) | 讲透宇宙/03-查/讲透TensorRT/deepwiki/INDEX.md |
| [pytorch/xla](https://github.com/pytorch/xla) | framework | 2808 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/xla | 已有产物(他组) | 讲透宇宙/03-查/讲透xla/deepwiki/INDEX.md |
| [intel/neural-compressor](https://github.com/intel/neural-compressor) | kernel | 2732 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/neural-compressor | 已有产物(他组) | 讲透宇宙/03-查/讲透neural-compressor/deepwiki/INDEX.md |
| [mirage-project/mirage](https://github.com/mirage-project/mirage) | compiler-ai | 2618 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/mirage-project_mirage/deepwiki |
| [NVIDIA/cccl](https://github.com/NVIDIA/cccl) | kernel | 2577 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/cccl | TRUE_100 | 讲透AICompiler/NVIDIA_cccl/deepwiki |
| [google/XNNPACK](https://github.com/google/XNNPACK) | kernel | 2498 | 克隆(direct) | TRUE_100 | 讲透AICompiler/google_XNNPACK/deepwiki |
| [intel/intel-extension-for-pytorch](https://github.com/intel/intel-extension-for-pytorch) | kernel | 2005 | 软链→/usr-data/data2/repos/pytorch-landscape/repos/intel-extension-for-pytorch | 已有产物(他组) | 讲透宇宙/03-查/讲透intel-extension-for-pytorch/deepwiki/INDEX.md |
| [llvm/torch-mlir](https://github.com/llvm/torch-mlir) | compiler-ai | 1943 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/llvm_torch-mlir/deepwiki |
| [google/gemmlowp](https://github.com/google/gemmlowp) | kernel | 1847 | 克隆(direct) | TRUE_100 | 讲透AICompiler/google_gemmlowp/deepwiki |
| [pypy/pypy](https://github.com/pypy/pypy) | compiler-lang | 1825 | 克隆(direct) | TRUE_100 | 讲透AICompiler/pypy_pypy/deepwiki |
| [NVIDIA/MatX](https://github.com/NVIDIA/MatX) | kernel | 1455 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/MatX | TRUE_100 | 讲透AICompiler/NVIDIA_MatX/deepwiki |
| [tensor-compiler/taco](https://github.com/tensor-compiler/taco) | compiler-ai | 1379 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/tensor-compiler_taco/deepwiki |
| [NervanaSystems/ngraph](https://github.com/NervanaSystems/ngraph) | compiler-ai | 1344 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/NervanaSystems_ngraph/deepwiki |
| [pytorch/torchdynamo](https://github.com/pytorch/torchdynamo) | compiler-ai | 1079 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/pytorch_torchdynamo/deepwiki |
| [onnx/onnx-mlir](https://github.com/onnx/onnx-mlir) | runtime | 1071 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/onnx_onnx-mlir/deepwiki |
| [microsoft/nnfusion](https://github.com/microsoft/nnfusion) | compiler-ai | 1003 | 软链→/usr-data/data2/repos/agent-repos/microsoft/nnfusion | TRUE_100 | 讲透AICompiler/microsoft_nnfusion/deepwiki |
| [NVIDIA/nvbench](https://github.com/NVIDIA/nvbench) | kernel | 945 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/nvbench | TRUE_100 | 讲透AICompiler/NVIDIA_nvbench/deepwiki |
| [alibaba/BladeDISC](https://github.com/alibaba/BladeDISC) | compiler-ai | 932 | 克隆(direct) | TRUE_100 | 讲透AICompiler/alibaba_BladeDISC/deepwiki |
| [hidet-org/hidet](https://github.com/hidet-org/hidet) | compiler-ai | 743 | 克隆(direct) | TRUE_100 | 讲透AICompiler/hidet-org_hidet/deepwiki |
| [openxla/stablehlo](https://github.com/openxla/stablehlo) | compiler-ai | 727 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/openxla_stablehlo/deepwiki |
| [ROCm/composable_kernel](https://github.com/ROCm/composable_kernel) | kernel | 551 | 克隆(direct) | TRUE_100 | 讲透AICompiler/ROCm_composable_kernel/deepwiki |
| [apache/tvm-ffi](https://github.com/apache/tvm-ffi) | compiler-ai | 479 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/apache_tvm-ffi/deepwiki |
| [bytedance/byteir](https://github.com/bytedance/byteir) | compiler-ai | 474 | 克隆(direct) | TRUE_100 | 讲透AICompiler/bytedance_byteir/deepwiki |
| [tensorflow/tflite-support](https://github.com/tensorflow/tflite-support) | runtime | 439 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/tensorflow_tflite-support/deepwiki |
| [ROCm/rocBLAS](https://github.com/ROCm/rocBLAS) | kernel | 402 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/ROCm_rocBLAS/deepwiki |
| [microsoft/triton-shared](https://github.com/microsoft/triton-shared) | compiler-ai | 347 | 克隆(direct) | TRUE_100 | 讲透AICompiler/microsoft_triton-shared/deepwiki |
| [SandAI-org/MagiCompiler](https://github.com/SandAI-org/MagiCompiler) | compiler-ai | 338 | 克隆(direct) | TRUE_100 | 讲透AICompiler/SandAI-org_MagiCompiler/deepwiki |
| [google/ruy](https://github.com/google/ruy) | kernel | 326 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/google_ruy/deepwiki |
| [NVIDIA/numba-cuda](https://github.com/NVIDIA/numba-cuda) | kernel | 301 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/numba-cuda | TRUE_100 | 讲透AICompiler/NVIDIA_numba-cuda/deepwiki |
| [NVIDIA/tensor-ir](https://github.com/NVIDIA/tensor-ir) | compiler-ai | 141 | 软链→/usr-data/data2/repos/agent-repos/NVIDIA/tensor-ir | TRUE_100 | 讲透AICompiler/NVIDIA_tensor-ir/deepwiki |
| [plaidml/plaidml](https://github.com/plaidml/plaidml) | archived-extra | 0 | 克隆(gh-proxy) | TRUE_100 | 讲透AICompiler/plaidml_plaidml/deepwiki |
| [intel/neural-speed](https://github.com/intel/neural-speed) | archived-extra | 0 | 克隆(gh-proxy) | NOT_INDEXED | 讲透AICompiler/intel_neural-speed/deepwiki |
| [Tencent/Forward](https://github.com/Tencent/Forward) | archived-extra | 0 | 克隆(gh-proxy) | NOT_INDEXED | 讲透AICompiler/Tencent_Forward/deepwiki |

## understand 全链进度（重点仓，2026-11-17 追加令；L2 互斥令下按仓分块推进，2026-11-23 对账）

| 仓 | 状态 | 图谱 | 产物 |
|---|---|---|---|
| [tinygrad/tinygrad](https://github.com/tinygrad/tinygrad) | ✅ 全链（2026-11-18） | 802n/1902e/13 层/15 步，validator 0/0，fingerprints 148 @8e4d972b | `tinygrad_tinygrad/{README.md, onboarding/ONBOARDING.md, explain/01-12}` |
| [openxla/stablehlo](https://github.com/openxla/stablehlo) | ⏳ 批分析 13/16 | — | 仓内 `.understand-anything/intermediate/batch-*.json`（b1-b13） |
| [tile-ai/tilelang](https://github.com/tile-ai/tilelang) | ⏳ 已 prepare 33 批/661f，0 批 | — | — |
| [taichi-dev/taichi](https://github.com/taichi-dev/taichi) | ⏳ 已 prepare 38 批/965f，0 批（>900f 仅夜间窗 20:30-13:30） | — | — |
| [halide/Halide](https://github.com/halide/Halide) | ⏳ 已 prepare 55 批/1039f，0 批（>900f 仅夜间窗） | — | — |
| [flashinfer-ai/flashinfer](https://github.com/flashinfer-ai/flashinfer) | ⏳ 已 prepare 69 批/1190f，0 批（二段裁剪：仅 Python 编排层；csrc/include CUDA 体积层待专项轮） | — | — |

排除说明：vLLM/SGLang/Triton/TVM/NCCL/DeepGEMM 等前轮已有图谱（讲透宇宙分区，见检索表）；llvm/tf/pytorch/iree 属裁剪地狱，专项轮再议。台账：`/usr-data/data2/repos/compiler-projects/PROGRESS.md`。
