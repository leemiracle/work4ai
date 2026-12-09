# PLAYBOOKS · 语音栈操作手册（给智能体：照着做，别凭记忆）

> 配套：结论与证据在 `README.md`；机读仓表 `REPOS.tsv`；学习路径 `LEARNING-PATH.md`；路由入口 skill `voice-stack`。
> 约定：文首两条 `export` 每个手册通用；所有命令的子命令与参数均已对源码（docstring / argparse）逐条核对（2026-12-09），**命令行变了以源码为准**。设备内网地址不写在这里（看对应脚本的文件头或 `docs/DEVICE.md`）。
> 红线（任何手册都适用）：LLM 只走智谱 coding plan；设备**禁止外放声音**；音频不离机；绝对路径；`pkill -f` 禁用；Bash cwd 每条命令后重置。

```bash
export SA=/usr-data/data2/aiplus/speech-asr            # 选型研究线（基准、报告、模型清单）
export RA=/usr-data/data2/aiplus/realtime-asr-agent    # 引擎线（C++17 + sherpa-onnx C API）
export PY=/home/lwz/miniforge3/bin/python3             # 宿主机已装 sherpa-onnx 2.0.3
export MODELS=~/ai/models/speech-asr-l0  # tar/ 压缩包、models/ 解压后（约 25 GB）
```

## PB-0 · 回答「选什么 / 能不能做」类问题（五步，出错最多的一类）

1. **先定约束，缺一不下结论**：设备与算力（是否 CPU-only、核数与大小核）· 语种 · 是否商用 · 延迟形态（离线 / 流式 / 首字目标）· 存储与内存预算 · 能否联网（LLM 只许 coding plan 网关；OpenAI Realtime 触红线）。
2. **选型结论**查 `README.md` §3.2（W3 v0.10）；要数字回唯一数字源 `$SA/bench/r5/R5-EVIDENCE.md`——**改数字只改 `$SA/bench/r5/` 重跑 `build`，不手改 W3**。
3. **仓与知识层**查 `REPOS.tsv`（见下方查询配方）；**许可**查 `README.md` §3.7 + `$SA/research/licenses.tsv`。
4. **报数带口径**：设备 / 线程 / 数据集 / 归一化口径（中文法定 = 去括注）/ 日期。清单和榜单里的数只作 ⚠️ 作者自测，不与自测并列。
5. **明说缺口**（`README.md` §7）与不立项项（§0.6）；**待用户裁决项不替用户决定**。

```bash
# REPOS.tsv 查询配方（22 列：slug family stack_layer local_path landed_by stars license pushed archived knowledge deepwiki_pages deepwiki_unit repo_docs graph docs research_verdict note vas_depth vas_family awesome_lists awesome_tier awesome_note）
T=~/ai/work4ai/讲透宇宙/05-侦/讲透Voice-Survey/REPOS.tsv
awk -F'\t' 'NR==1 || tolower($1) ~ /fish-speech/' "$T"          # 某仓：本地路径、知识层、判级
awk -F'\t' 'NR>1 && $3 ~ /VAD/ {print $1,$10,$16}' "$T"          # 某一层有哪些仓及其状态
awk -F'\t' 'NR>1 && $10=="仅克隆" {print $1}' "$T" | wc -l       # 只有克隆、零知识产物的仓数
awk -F'\t' 'NR>1 && $16 ~ /^出局/ {print $1}' "$T"               # 被研究线判出局的仓
```

判据：答案里每个数字都能回指到「文件 + 节 / 行」；答不了的约束写成「取决于 X」。

## PB-1 · 宿主机 RTF 预筛（新候选模型上手的第一步）

```bash
cd $SA/bench/l0
bash l0_fetch.sh <下载 URL> <输出路径> [期望字节数]   # 多通道降级 + 断点续传 + 非空/魔数/字节数校验；下载落 NVMe 不落 sda
ls $MODELS/models | grep <关键字>             # 确认已解压
$PY l0_rtf.py run --pkg <包名> --threads 4 --runs 3            # 单包，追加一行到 l0_results.jsonl
$PY l0_rtf.py sweep --tier A --kinds asr,vad,denoise,spk,diar,punct [--only 子串]   # 按清单逐包；断点=结果文件已有「包×线程数」
$PY l0_rtf.py report                          # → L0-RTF-REPORT.md
```

- 可选参数：`--lang zh|en`（whisper / canary）· `--family <工厂后缀>`（覆盖清单）· `--streaming 0|1` · `--vad silero`（ASR 第二口径：先 VAD 分段）· `--kind diar --seg <分段包> --emb <声纹 onnx>`。
- **前提**：包要先用 `l0_extract.sh` 解压到 `$MODELS/models/<包名>/` 并留 `.extracted` 标记，否则 `l0_rtf.py run` 会提示先解压（`l0_rtf.py` L60–69）。
- **判据**：RTF = 推理耗时 ÷ 音频时长（本项目法定；HF speech-to-speech 仓方向相反）；6 秒句与 57 秒整段都看（长音频内存会放大）；峰值 MB 一并记。
- **设备折算**：宿主与目标机同款 CPU 核，排名可迁移；实测真机/宿主 = 1.3–2.3×（预估口径离线 ×1.5–1.8、流式 ×1.9–3.1），以真机为准。
- **常见错**：①C++ 层初始化失败直接 abort（rc=255），`try/except` 接不住 → 先判包布局再选工厂；②NeMo 导出的 transducer / TDT 包要 `model_type='nemo_transducer'`（工具已内置该族）；③纯英文模型喂中文 = 空输出，不是崩；④LLM 型 ASR 整段送入有 `max_total_len` 上限（57 s 吐空、峰值 4 GB）→ 加 `--vad silero`；⑤pip 包的 CLI 入口叫 `sherpa-onnx-cli`（`~/.local/bin`）。
- 出处：`$SA/bench/l0/README.md`、`l0_rtf.py` 文件头 docstring、`README.md` §6。

## PB-2 · 真机 harness（目标机回线后）与替身机文件级测试

```bash
# 目标机 pd2508：adb shell 直跑 sherpa-onnx 官方 termux 预编译 CLI，不装 App、不出声
cd $SA/bench/l0 && python3 l0_device.py setup        # 推执行器 + 测试音频 + silero VAD
python3 l0_device.py run   --pkg <包名> [--threads 4] [--cpuset all|big|little] [--streaming 0|1] [--vad] [--wavs zh6,en6] [--runs 2]   # --wavs 缺省 = zh6,en6,en16,zh57 四条都跑
python3 l0_device.py sweep --top 12 [--threads 4] [--cpuset all] [--wavs …] [--runs 2] [--max-mb 1200] [--streaming both|0|1]   # 取宿主 sweep 前 N 名
python3 l0_device.py report                          # → L0-DEVICE-REPORT.md（rtf=CLI 自报解码耗时/时长；wall_s=真机侧墙钟）

# 引擎线真机日：严格按 $RA/AGENTS.md「设备日」1–6 步
cd $RA && python3 tools/device_probe.py && python3 tools/smoke_device.py
python3 tools/verify.py --stage S0                   # 状态只由 verify.py 写

# 替身机 vivo（只做文件级，D-037）：录音机「转文本」对比
python3 tools/vivo_recorder_asr.py prepare --set fleurs_zh --limit 30 --skip-existing
python3 tools/vivo_recorder_asr.py run --set fleurs_zh --limit 30
python3 bench/cer_vivo.py --results out/vivo_asr/results.jsonl --set fleurs_zh --ours out/<我们的结果>.jsonl
python3 tools/vivo_recorder_asr.py cleanup
```

- **运行事实**：必须配 termux 自带 `libc++_shared.so`（NDK 版缺 `__ndk1::__hash_memory`）；`LD_LIBRARY_PATH=<运行时目录>/lib`；`taskset 136/119/255` = big / little / all；线程 ≤ 核数 − 1；CLI 只认 `--x=y`；设备 mksh 整数是 32 位（纳秒相减会溢出，时间差交给 awk）；流式包自动带 VAD。
- **两线的设备地址变量名不同**：研究线 `l0_device.py` 读 `L1_SERIAL`，引擎线 `verify.py` 读 `ASR_SERIAL`（地址见各脚本文件头 / `docs/DEVICE.md`）。新包上真机不以宿主结果为硬前提（没有宿主结果行时按文件结构判工厂），但 `sweep --top N` 按宿主排名取。
- **手机操作纪律**：用户解锁 + 不碰手机 + 媒体音量置 0；**每次 tap 与前台校验写在同一条命令里**；系统 adb 跑 `install` 会崩 adb server → 安装用 SDK platform-tools（两版互杀，同一时段只用一版）；结束 `cleanup` 并还原（媒体音量 3、`stay_on_while_plugged_in 0`）。
- 出处：`l0_device.py` 文件头、`$RA/AGENTS.md`、`$RA/docs/DEVICE.md`。

## PB-3 · 精度评分（CER / WER）

```bash
cd $SA/bench/l05
python3 l05_run.py run --pkg <包名> --set fleurs_zh [--threads 4] [--max-utt N] [--vad auto] [--itn 0|1]   # 增量追加、可断点续跑
python3 l05_score.py --strip-paren-latin              # 中文法定口径 = 去括注；全表 L05-REPORT.md，去括注版另存 *_noparen
# 集合：fleurs_zh · md68 · fleurs_en · libri；slow 档每集只跑前 100 句（--common 100）；结论页 L05-ACCURACY.md

# 引擎侧
cd $RA && python3 bench/cer.py --set fleurs_zh --compare streaming offline      # meeting 二次解码两臂
python3 bench/cer.py --set hotwordset --hotwords none,general                    # 热词对照
```

- **规则**：中文一律去括注口径（FLEURS zh 46 句参考带英文括注，默认口径漏算约 2.5 分）；`[SPK]` / `[FIL]` 标签先剥；跨源读数带口径标签（default / noparen / nfkc_only / keep_punct / lower_en + 数据集名）；whisper 系中文含繁简口径误差（繁转简后 whisper-small 19.41% → 9.53%）；报 CER 同时报空输出条数。
- **切段口径 ≠ 整句口径**：引擎按 VAD 切段，句级 CER 被切点抬高（meeting 流式 12.08% vs 单 final 子集 10.81%，D-022）。
- 出处：`l05_run.py` / `l05_score.py` docstring、`L05-ACCURACY.md` L53–55、`README.md` §6。

## PB-4 · 延迟测量

```bash
cd $SA/bench/b1
python3 b1_latency.py build [--threads 4] [--runs 3] [--only 子串] && python3 b1_latency.py check   # 全量：实测 + 装配（13 流式候选 × 3 端点档）
python3 b1_waitwin.py  build [--no-measure] && python3 b1_waitwin.py  check     # 独立等待窗臂；--no-measure = 只重装配（字节可复现）
python3 b1_latency.py measure --pkg <包名>            # 单包补测

# 引擎侧宿主机门控（zh6 集合）
cd $RA && python3 bench/run_host.py --profile dictation --set zh6 --json out/x.jsonl \
      && python3 bench/check.py out/x.jsonl --max-first-partial 1200 --max-final-latency 1500 --max-rtf 0.5
```

- **读数规则（违反即读错）**：B1 的 `e2e_final_ms`（= `ttf_final_ms`）从**音频帧进入（起说）**起算、含首个语音段时长，不是从停嘴起算——停嘴锚的量只有独立等待窗臂的 `eou_<语种>_ms`；口径 = 1× 实时节流喂入（尽快喂入就量不到等待窗）；跨候选只比分臂列（zh6 / en6），汇总列不可跨候选比；fin@500 / fin@800 由素材停顿结构决定，区分候选看 fin@300 与 part；**RTF 只代表稳态吞吐，推不出首字**；提交延迟 = **max(等待窗, 静音窗 + 识别最终结果耗时)**；等待窗臂的 eou 有 100 ms 块量化；禁「人人通话延迟」裸数；引擎的句级 RTF 读 `session_end.rtf_overall`（`metric.audio_ms` 是段内时长）。
- 出处：`README.md` §3.4、`$SA/bench/b1/B1-LATENCY.md`、`B1-WAITWIN.md`。

## PB-5 · 许可判旗（引入任何模型 / 权重之前）

1. 先查 `$SA/research/licenses.tsv`（列：`pkg family upstream_model upstream_url license license_tier commercial_ok redistribute_ok key_clause source_url raw_file verdict notes`）是否已录。
2. 未录则按序取证：sherpa 转发卡 `cardData.license` → 上游模型卡 `license` → 包内 LICENSE 文件；原始件落 `$SA/research/_raw/`，`verdict` 标 ✅一手 / ⚠️二手 / ❌查无。
3. **Rule G 判旗**：(a) 许可明示非商用、或不含商用授予 → **red**；(b) 全链无任何授权声明 → **red**；(c) 有声明（宽松 / 附条件 / 推断）→ **ok**；(d) ❌查无 → **yellow**；(e) 训练数据含非商用集只记备注、不单独改旗。
4. 录入后重算证据表：`cd $SA/bench/r5 && python3 r5_evidence.py build && python3 r5_evidence.py check`（旗由 `commercial_ok` 列决定）。
5. 引擎侧闸门：`cd $RA && python3 tools/registry.py check-licenses`（输出 `license check: OK (red list 0)`；**只查 `models/registry.json` 里登记的模型**——清单外的新包没登记进引擎 registry 就不在范围内，所以第 1–4 步在 `$SA/research/licenses.tsv` 留痕才是对新包的真正结论）。

- **速查**：red 5 = streaming-zipformer 2025-06-30 三包 + reverb-diarization v1 / v2；附条件 = sense-voice 系（HF 与 ModelScope 口径互斥，待法务）、moonshine-base-zh（非商用）、nemotron / parakeet 系（NVIDIA Open Model License、CC-BY、OpenMDW）；**旗 ok ≠ 干净**（A / B1 / B2 三档）。
- **三层分记**：代码许可 ≠ 权重许可 ≠ 声音许可。「下载即受约」的件（LiveKit turn-detector `MODEL_LICENSE`）不为评测而下载。
- 出处：`README.md` §3.7、`$SA/bench/W3-SELECTION-REPORT.md` §6。

## PB-6 · 新仓入库与刷新仓清单

```bash
# 1) 克隆前先查总账，避免重复克隆
grep -i '<repo 名>' ~/ai/pipeline-bin/git/local-repos-inventory.tsv
# 2) 镜像直连、零代理（代理变量会劫持 git over https）
env -u https_proxy -u http_proxy -u HTTPS_PROXY -u HTTP_PROXY -u all_proxy -u ALL_PROXY \
    git -c http.proxy= -c https.proxy= clone <镜像 URL>
# 3) DeepWiki 批抓 + 全层级终判（10 并发约 3 分钟一批；--out 必须带 /deepwiki 后缀）
python3 ~/ai/pipeline-bin/deepwiki/dw_fetch_mcp.py --repo <owner/repo> --out <单元目录>/deepwiki
python3 ~/ai/pipeline-bin/deepwiki/dw_reconcile_dir.py <单元目录>/deepwiki --write
# 4) 重算 REPOS.tsv：按 PROGRESS.md「REPOS.tsv 配方」（四个来源 + 四级匹配 + 逐级消歧）
```

- **坑**：`dw_fetch_mcp.py` exit 1 多为三级页假阴性，以 reconcile 终判为准；收录决定权在 DeepWiki 后台，短窗重探无收益（2–4 周一轮）；未收录走 `repo_docs_harvest.sh` 兜底（判据 = `_filelist.txt` 非空）。
- **仓 × 知识产物匹配**：页数数落盘 `.md`（别数 INDEX 链接）；按「INDEX 头部 slug → 单元全名 → 裸名 → 改名后缀」逐级、前级命中即止；泛名（models / agents / speech / audio）不走裸名；slug 比较统一小写；**「未判级」备注不放判级列**；分类用显式清单不用关键字。
- 出处：`PROGRESS.md`「REPOS.tsv 配方」。

## PB-7 · 接手两条线（断点恢复）

```bash
# A 线 speech-asr（选型研究）
#   读 $SA/PROGRESS.md 末节 → 盘上核对 → 断点续跑；W3 已定稿不再改（改数走 bench/r5）
bash $SA/_tmux/ensure.sh && bash $SA/_tmux/resume-claude.sh     # 死机后不自动回来，手动恢复用

# B 线 realtime-asr-agent（引擎）
cd $RA && python3 tools/verify.py --stage S1                   # 先看门控现状
#   读序：PROGRESS.md 顶部节 → DECISIONS.md → FEATURES.md → docs/DEVICE.md；agent 入口 = AGENTS.md
```

- **「第四个读什么」三处说法不一（缺口测试发现，源线文档债）**：该线会话写的记忆卡 = 第四个读 `docs/DEVICE.md`；`AGENTS.md` = 最新 `docs/sdd/*/README.md`；`PROGRESS.md` 文首只列前三个。按任务选：真机相关读 `docs/DEVICE.md`，接某个计划的尾读它的 `docs/sdd/<计划>/README.md`。另：`AGENTS.md` 把决策号写到 D-033，实际已到 D-039——以 `DECISIONS.md` 为准。
- **纪律**：开工先报规模与档位（最省 / 精简 / 全量），默认最省档；本线子代理并发 ≤1；写码派 `fixer`（glm-5.3），主会话 5.4 只规划与审查；`FEATURES.md` 的 `passing` / `failed` / `blocked` 只由 `verify.py` 写（主会话只能写 `active` / `not_started` 作认领标记），自报不算数；待裁决项见 `README.md` §7。

## PB-8 · 引擎调优一轮（棘轮，M4）

一轮 = 写 `skills/asr-ops/knobs.json`（候选 + hypothesis）→ `prepare.py --dry-run` → `prepare.py`（追加 `results.tsv`）→ `run.py --dry-run`（决策）→ **控制器终审**（混淆 / 未测代价可否决）→ `run.py --promote`（补丁 + DECISIONS 行）→ 门控回归。纪律：固定口径、约束门先行、incumbent 只进不退、一次一个旋钮。手册 = `$RA/docs/OPS.md`（round 1 读数与 round 2 提议见其 §3–§5）。已知：W 轴已穷尽（dictation W=900 / meeting W=1000）；线程数是下一个最有价值的旋钮（D-038 待裁决）。
