# 便携版部署指南

这份指南说明如何把「流式语音回复·便携版」部署到新电脑、豆包电脑版或其他支持 Agent Skills 规范的平台。

## 一、依赖（各平台通用）

- **Python 3.x**：运行脚本的解释器。
- **edge-tts**：语音合成。安装命令：`python -m pip install edge-tts`
- **ffmpeg**：把合成音频转成内存 wav。
- **ffplay**（仅非 Windows）：播放音频。Windows 用系统自带的 `winsound`，不需要 ffplay。

## 二、ffmpeg 自动查找顺序

脚本按以下顺序找 ffmpeg，找到第一个可用的就用：

1. 环境变量 `FFMPEG_PATH` 或 `WB_FFMPEG` 指向的路径；
2. 系统 PATH 里的 `ffmpeg`；
3. 常见安装位置：
   - Windows：`D:\tools\ffmpeg\bin\ffmpeg.exe`、`C:\ffmpeg\bin\ffmpeg.exe`、scoop、winget 链接目录；
   - macOS：`/opt/homebrew/bin/ffmpeg`、`/usr/local/bin/ffmpeg`；
   - Linux：`/usr/bin/ffmpeg`、`/usr/local/bin/ffmpeg`。

ffplay 同理：环境变量 `FFPLAY_PATH` / `WB_FFPLAY` → PATH → ffmpeg 同目录。

## 三、自检

```bash
python "<技能目录>/scripts/wb_speak.py" --check
```

看到 `ffmpeg:` 后面是实际路径（不是 `NOT FOUND`）即成功。然后测试发声：

```bash
printf '%s' '朗读测试' | python "<技能目录>/scripts/wb_speak.py"
```

## 四、装到 WorkBuddy（新电脑）

把整个 `streaming-voice-reply-portable/` 目录放到用户技能目录：

- Windows：`C:\Users\<用户名>\.workbuddy\skills\`
- 放好后重启 WorkBuddy，在输入框 **+ → 选择技能** 里能看到「流式语音回复（便携版）」。

注意：原版 `streaming-voice-reply` 与本便携版是两个独立技能，可共存；若只想用一个，避免两个同时启用导致重复朗读。

## 五、装到豆包电脑版

豆包的技能规范与 WorkBuddy 同属 Agent Skills 体系，目录结构一致：

1. 确认豆包电脑版为支持「技能 / 工作任务」的版本。
2. 把 `streaming-voice-reply-portable/` 整个目录放进豆包的技能目录（常见为 `<用户目录>\Doubao\skills\`，以客户端实际路径为准），或在技能面板里选择导入本地目录 / 自定义技能。
3. SKILL.md 的 `metadata.display_name` 已填好，技能面板会显示「流式语音回复（便携版）」。
4. 关键限制：豆包需要能执行本地 Python 脚本。若当前版本只能对话、不能跑本地脚本，则此技能无法真正发声——这不是技能本身的问题，而是平台能力边界。可先在终端装好依赖并自检通过，再交给豆包调用。

## 六、常见问题

- **找不到 ffmpeg**：优先用环境变量 `FFMPEG_PATH` 指向 exe 的绝对路径，最稳。
- **报 `No module named 'edge_tts'`**：说明当前 `python` 不是装了 edge-tts 的那个解释器。Windows 上用 `py -3.14` 或装了依赖的解释器。
- **winsound 报 `Failed to play sound`**：wav 头长度字段错误，脚本已内置修正；若仍报错，检查 ffmpeg 版本。
- **非 Windows 无声**：确认 ffplay 可用，或设置 `FFPLAY_PATH`。
