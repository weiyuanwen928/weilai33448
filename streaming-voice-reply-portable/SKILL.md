---
name: streaming-voice-reply-portable
description: 把助手自己的回复文字用流式语音朗读出来，顺序是"先朗读、后显示文字"，全程不落盘、不生成任何音频文件。这是跨平台便携版：ffmpeg 自动查找、播放层适配 Windows 与非 Windows。需要在新电脑、豆包电脑版或其他支持 Agent Skills 规范的平台上部署不落盘语音朗读时使用。用户当次明确说"不用读"才跳过。
agent_created: true
metadata:
  display_name: 流式语音回复（便携版）
  display_description: 先朗读助手回复再显示文字，不落盘；ffmpeg 自动查找，支持跨平台部署。
---

# 流式语音回复 · 便携版（Streaming Voice Reply Portable）

## 用途

把助手自己的回复文字用流式 TTS 合成、从内存播放，全程不落盘——绝不生成 MP3、WAV 等任何音频文件。

本版是**跨平台便携版**，与原版 `streaming-voice-reply` 的区别：

- ffmpeg 不再写死路径，改为自动查找（环境变量 → PATH → 常见安装位置）。
- 播放层跨平台：Windows 用 `winsound` 内存播放；非 Windows 用 `ffplay` 从 stdin 播放，同样不落盘。
- 增加 `metadata` 标识，兼容豆包开放平台的技能规范。

语音参数与原版完全一致（云夏音色、语速 -10%、音量增益 3 档），不影响听感。

## 何时使用

- 在新电脑、豆包电脑版或其他支持 Agent Skills 规范的平台上部署不落盘语音朗读。
- 每次助手准备回复用户时，在显示文字回复之前，先执行本技能的朗读流程。
- 用户当次明确说"不用读 / 不用语音"时，该次对话跳过朗读。
- 不朗读用户说的话，只读助手自己的话。

## 朗读规则（必须遵守）

1. 顺序：先流式朗读助手原话，朗读完成后再显示文字回复。不要把朗读放到收尾。
2. 范围：只读助手说的话，不朗读用户说的话。
3. 内容：读的是助手即将显示的文字原话，照原样读——不改写、不概括、不重述、不总结、不加工成口播稿。
4. 英文与专业词：先照原样读一遍，再用中文把意思说明白；读得更慢、更清楚，必要时逐词读。
5. 语气：自然，不要像念稿子。
6. 不落盘：声音必须流式播放、全程留在内存里，不要生成或保存任何音频文件。

## 环境准备（换电脑时先做）

1. 安装 Python 3.x，并安装 TTS 依赖：`python -m pip install edge-tts`
2. 安装 ffmpeg（本机需能找到 `ffmpeg` 可执行文件）。查找顺序：
   - 环境变量 `FFMPEG_PATH`（或 `WB_FFMPEG`）显式指定路径；
   - 系统 PATH 中的 `ffmpeg`；
   - 常见安装位置（Windows 的 `D:\tools\ffmpeg\bin`、`C:\ffmpeg\bin`、scoop、winget；macOS 的 homebrew；Linux 的 `/usr/bin` 等）。
3. 非 Windows 平台还需要 `ffplay`（通常与 ffmpeg 同一安装包），或用环境变量 `FFPLAY_PATH` 指定。
4. 自检：运行 `python <技能目录>/scripts/wb_speak.py --check`，确认 ffmpeg 显示为实际路径而非 `NOT FOUND`。

详细部署步骤与豆包安装方式见 `references/deploy-guide.md`。

## 如何朗读

脚本位于本技能目录 `scripts/wb_speak.py`，从 stdin 读取待朗读文字。

```bash
printf '%s' '要读的文字' | python "<技能目录>/scripts/wb_speak.py"
```

- Windows 上若 `python` 指向的是未装 edge-tts 的版本，改用装了依赖的解释器（如 `py -3.14`）。
- 朗读是阻塞的：命令返回即表示朗读完成，随后再显示文字回复。
- 参数已写死在脚本内，无需传参：`VOICE = zh-CN-YunxiaNeural`、`RATE = -10%`、`VOL_LEVEL = 3`。

## 目录结构

```
streaming-voice-reply-portable/
├── SKILL.md
├── scripts/
│   └── wb_speak.py          # 流式 TTS 内存播放（自动查找 ffmpeg）
└── references/
    └── deploy-guide.md      # 换电脑 / 豆包 / 其他平台部署指南
```
