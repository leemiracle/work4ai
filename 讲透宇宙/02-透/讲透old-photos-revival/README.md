# 讲透old-photos-revival（microsoft/Bringing-Old-Photos-Back-to-Life）

微软亚洲研究院 CVPR 2020《Bringing Old Photos Back to Life》官方实现：老照片修复三子线（Global 全图修复三域翻译 + 划痕检测 UNet + 人脸增强 SPADE/GPPFM）× 四阶段 subprocess 管线。

## 全链状态（2026-11-12 收官）

| 环节 | 状态 | 产物 |
|---|---|---|
| understand 图谱 | ✅ 237n/489e/12 层/16 步 tour，validator 0 issues 0 warnings，fingerprints 73 文件@33875ecc | 仓内 `.understand-anything/knowledge-graph.json` |
| ONBOARDING | ✅ 8 节 5418 字符，25 锚全源码核实 | `onboarding/ONBOARDING.md` |
| explain | ✅ 6 篇（六节结构，每篇 1981-2201 非空白字符），100 锚终验 0 坏 | `explain/` |

## explain 索引

1. `01-run-py-总控编排.md`——四阶段 subprocess 总控、无脸兜底、目录即协议
2. `02-mapping-model-三域翻译总装.md`——冻结双 VAE+mapping 三变体、潜空间 L2+GAN 损失栈
3. `03-online-degradation-域A制造车间.md`——在线退化族（噪声/模糊/低分辨率/JPEG/孔洞）、三数据集类
4. `04-align-warp-back-贴回融合.md`——直方图匹配+羽化贴回（含死代码勘误）
5. `05-generator-GPPFM生成器.md`——SPADEGenerator、injection_layer、no_parsing_map 主线真相
6. `06-Dockerfile-构建期供给.md`——构建期四件供给、断链清单、兄弟部署件

## 源码级勘误钉版（读 README/论文前先看）

1. **仓内没有 Colorization 管线**：README:249 只是外链 zhangmozhe/video-colorization；两线 util 的 `Colorize` 是标签可视化调色板类。
2. **贴回"三级融合路由"是死代码**：`align_warp_back_multiple_dlib(_HR).py` 的 `seamless_clone:270`/`Poisson_blending:239`/`Poisson_B:259`/`blur_blending:198` 全部零调用，生产路径唯一 `blur_blending_cv2:217`（`:428` 调用）。
3. **主线推理关闭语义注入**：`run.py:151/165` 显式 `--no_parsing_map` 且 label 目录传 `"./"` 占位——SPADE 的 parsing 注入只在实验路径开。
4. **"KKT 约束损失"实为 KLD**：`pix2pix_model.py:30` 是 KL 散度损失，且 KLDLoss 类定义不在仓内（use_vae 时 AttributeError）。
5. **训练路径断链三件套**：`Global/models/models.py:16` ui_model 不存在（默认参数不触发）；Face_Enhancement 的 discriminator.py 不在仓内；KLDLoss 缺定义。
6. **HR 档=复制改数字**：detect/align_warp 两对脚本逐行近同仅 256→512（如 `detect_all_dlib.py:83/176` vs HR 版同位置）。
7. **三入口复制式实现**：run.py / GUI.py:64-164 / predict.py:51-186 零共享，改管线须三处同步；GUI 无 HR 线。

## 复现

```bash
cd /usr-data/data2/repos/agent-repos/microsoft/Bringing-Old-Photos-Back-to-Life
node ~/ai/pipeline-bin/understand/ua-inline-validate.cjs \
  .understand-anything/knowledge-graph.json /tmp/kg-report.json
```
