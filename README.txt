千问办公 语音工具包 (voicekit)
================================

包含:
- F2dictate.ahk  : AutoHotkey 脚本。轻点两下 F2 = 千问语音开始/停止并自动发送。
- say_edge.py    : 用 Edge 晓晓(zh-CN-XiaoxiaoNeural, rate -5%)把文字念出来(内存合成->wav->播放)。
- say.ps1        : 念 D:\tools\voicekit\reply.txt 的内容。
- setup.ps1      : 一键(重)装/修复。

在新电脑或修复时, 用管理员 PowerShell 跑:
    powershell -NoProfile -ExecutionPolicy Bypass -File D:\tools\voicekit\setup.ps1
setup.ps1 会: 缺 AutoHotkey 就从 GitHub 下载并解压; 写开机自启(F2Dictate); 启动脚本; 检查 python314/ffmpeg/edge_tts。

依赖(需本机存在, setup.ps1 只检查不自动装):
- Python 3.14: C:\Users\PC\AppData\Local\Programs\Python\Python314\python.exe (需 pip install edge-tts)
- ffmpeg: D:\tools\ffmpeg\bin\ffmpeg.exe
- 千问办公: 语音输入开启, 快捷键设为 F2

说明: 语音合成是 Edge 在线(微软云)完成的; AutoHotkey/Python/ffmpeg 属本地程序, 换机需重装。
