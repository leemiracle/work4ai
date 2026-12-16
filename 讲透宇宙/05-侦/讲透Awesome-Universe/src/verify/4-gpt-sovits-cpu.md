# verify/4 — GPT-SoVITS CPU 推理（RATING #4，shortdrama ★）

> 2026-11-13 深夜（跨两次死机+九层依赖链）· 状态：**PASS——★升格「已验证」**（终果见文末：wav 396,844B RIFF）

## 问题（RATING #4 假设）
GPT-SoVITS 在节点 13（沐曦 C500 宿主机 python，CPU 模式 is_half=false）推理 1 句中文→产出 wav→TTS 层钉版。

## 九层依赖链全钉版（每层一错，按修复顺序）
| # | 症状 | 根因 | 修法 |
|---|---|---|---|
| 1 | modelscope `RVC-Boss/GPT-SoVITS` 404 | 模型仓 id 想当然 | 真源=lj1995/GPT-SoVITS（HF）+ XXXXRT/GPT-SoVITS-Pretrained（魔搭镜像，**仓库残缺**：GET 散文件判空） |
| 2 | hf-mirror 下载 stall | **hf-mirror 302 指回 huggingface 本尊**（只代理元数据）；n13 对 hf 000/SSL reset | 本机（clash）拉→**scp 内网推送**（1.1GB=90s vs 外网 1h） |
| 3 | `huggingface-hub==2.4.0` ImportError | v4 脚本 `-U huggingface_hub` 破坏 transformers（要 <1.0） | `pip install "huggingface-hub<1.0"`（0.36.2） |
| 4 | roberta vocab 15B | **lj1995 仓根本没这俩文件**，15B="Entry not found" 错误页被当文件写入 | 从 hfl 原仓补 vocab.txt(109KB)+tokenizer_config.json |
| 5 | hubert feature extractor OSError | 漏 preprocessor_config.json(212B) | 补拉就位 |
| 6 | 同 5 修完仍 OSError「Can't load feature extractor」 | **transformers 联网检查在无外网机器伪装成文件缺失**（手动 local_files_only=True 可过=决定性证据） | **`HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`——API 起载 10s** |
| 7 | TorchCodec required | torch 2.14 音频加载切 torchcodec 后端 | `pip install torchcodec` |
| 8 | No module resampy | requirements 首轮 timeout 漏装 | 补 resampy+pydub+einops |
| 9 | Connection reset by peer（合成期） | **G2PWModel 缺失触发 g2pw/onnx_api.py:74 自动下载**（README 安装第 2 步漏） | G2PWModel.zip（魔搭 XXXXRT，本机拉→scp；n13 对魔搭 CDN zip 同样 SSL reset=钉版三证） |

## 运行配方（可复现）
```bash
# n13：/root/mxenv/sovits-env（torch 2.14.1 CPU + torchcodec + resampy + hf-hub<1.0）
# 模型：/root/mxenv/GPT-SoVITS/GPT_SoVITS/pretrained_models/{gsv-v2final-pretrained, chinese-hubert-base(含 preprocessor), chinese-roberta-wwm-ext-large(含 hfl 补件), fast_langdetect(lid.176.bin 131MB)}
export is_half=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
python api_v2.py -a 0.0.0.0 -p 9880 -c GPT_SoVITS/configs/tts_infer.yaml  # ~10s 起
curl -X POST :9880/tts -d '{"text":"...","text_lang":"zh","ref_audio_path":"...","prompt_text":"啊","prompt_lang":"zh",...}'
```

## 元坑钉版（跨项目复用）
- **Content-Length 对账法**：curl rc≠0 ≠ 未完成——对 HEAD 的 Content-Length 校验可抓「其实已完整」（roberta 651MB 非 1.3GB 勘误同法）
- **pkill -f 自匹配第三形态**：同命令行内既有 bracket 防匹配串又有裸调用串时 bracket 失效——杀进程与启动**分两条 ssh**
- **双时钟差**：n13 与本机差 ~22min，mtime 判活要先 date 对时
- 脚本工具链：tools/n13_{sovits,go,final,g2pw}.sh + n13_fix_v*.sh（演进史）+ sovits_par_dl.sh（本机 4 流并行断点续传）

## 终果（2026-11-13 21:5x G2PW 就位后一次通过）
- API_UP **10s**（OFFLINE 环境变量生效）；POST /tts → **wav 396,844 B（RIFF magic 验证过），ELAPSED≈10s 级**（合成「数字镜像记忆体，弹药库验证成功。」，CPU 单句，G2PW onnx 635MB 加载含在首调内）
- **VERIFY4_RESULT: PASS**——TTS 层钉版；shortdrama 线 TTS（#4）→Wav2Lip（#8）两环全通，dcat2 数字人管线在国产卡宿主机 CPU 即可跑
- 产出：/root/mxenv/tts_out.bin（n13）；G2PW 真实 zip=589MB（非传说的 1GB+）
