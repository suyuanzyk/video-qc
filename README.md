# video-qc

**AI 生成短视频的逐段质检门禁：机械检查先跑，人眼终审有据。**

English summary below · [Full English README](README.en.md)

AI 短视频的翻车很少是整片崩坏，更多是某一段里：角色悄悄变了样、
台词是 A 的嘴动的是 B 的、声音比口型慢半拍、画面里冒出假文字。
video-qc 把真实项目里逐段验收的经验做成一组小工具加一份清单：

- **接触表**：按生成段抽帧拼图带时间戳，一眼查角色一致性与口型归属
- **机械门禁**：音视频轨、时长差、黑帧段、静音占比，JSON 式结论
- **音画偏移估计**：音频包络与画面变化包络互相关，估全局偏移供复核
- **封面安全区**：叠加平台 UI 危险区，关键文字不被角标压住
- **QC 报告骨架**：逐段检查项 + 发布门禁，异常段不许通过

## 快速开始

```bash
pip install Pillow          # 还需要系统装有 ffmpeg
git clone <this-repo> && cd video-qc
python examples/make_demo.py demo-out   # 合成片段跑通全部工具
```

处理你自己的成片：

```bash
python -m video_qc.cli probe final.mp4                 # 机械门禁
python -m video_qc.cli contact final.mp4 sheet.jpg --start 2.5 --end 8.0
python -m video_qc.cli offset final.mp4                # 音画偏移估计
python -m video_qc.cli cover cover.jpg cover-zones.jpg # 封面安全区
python -m video_qc.cli report "ep01" --segments seg1:0-2.5,seg2:2.5-8 > qc.md
```

完整检查清单见 [docs/checklist.md](docs/checklist.md)。

## 设计取向

- 只做本地处理，不联网、不上传素材。
- 机械门禁负责「拦住明显错误」，不冒充审美判断；终审归人。
- 偏移估计是启发式标记，不是帧级测量；报出 lag 后请人工抽查。
- 清单来自真实翻车：每次新失败模式都补进清单，只增不减。

## English summary

video-qc is a small local toolkit for segment-by-segment QC of
AI-generated short videos: timestamped contact sheets per generated
segment (character identity, speaker/mouth attribution), mechanical
gates (streams, A/V duration mismatch, black segments, silence ratio),
a heuristic audio/video offset estimator via envelope cross-correlation,
cover safe-zone overlays, and a Markdown QC report skeleton with
publish gates. Requires ffmpeg and Pillow; everything runs locally.

## License

MIT
