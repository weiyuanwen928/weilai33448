# -*- coding: utf-8 -*-
"""把文字合成语音并从内存播放，全程不落盘。

便携版：ffmpeg 自动查找，播放层跨平台；参数与原版一致。
"""
import asyncio
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import edge_tts

# ---- 语音参数（2026-12-19 定版，勿改）----
VOICE = "zh-CN-YunxiaNeural"
RATE = "-10%"
VOL_LEVEL = 3
VOL_GAIN = {1: 1.3, 2: 1.7, 3: 2.2}


def find_ffmpeg() -> str:
    """查找 ffmpeg：环境变量 > PATH > 常见安装位置。找不到返回空串。"""
    for key in ("FFMPEG_PATH", "WB_FFMPEG"):
        val = os.environ.get(key, "").strip().strip('"')
        if val and Path(val).is_file():
            return val
    found = shutil.which("ffmpeg")
    if found:
        return found
    exe = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"
    home = Path.home()
    candidates = [
        r"D:\tools\ffmpeg\bin\ffmpeg.exe",
        r"C:\ffmpeg\bin\ffmpeg.exe",
        r"C:\tools\ffmpeg\bin\ffmpeg.exe",
        str(home / "scoop" / "apps" / "ffmpeg" / "current" / "bin" / exe),
        str(home / "AppData" / "Local" / "Microsoft" / "WinGet" / "Links" / exe),
        "/usr/local/bin/ffmpeg",
        "/usr/bin/ffmpeg",
        "/opt/homebrew/bin/ffmpeg",
    ]
    for c in candidates:
        if c and Path(c).is_file():
            return c
    return ""


def find_ffplay(ffmpeg_path: str) -> str:
    """查找 ffplay：环境变量 > PATH > ffmpeg 同目录。"""
    for key in ("FFPLAY_PATH", "WB_FFPLAY"):
        val = os.environ.get(key, "").strip().strip('"')
        if val and Path(val).is_file():
            return val
    found = shutil.which("ffplay")
    if found:
        return found
    if ffmpeg_path:
        name = "ffplay.exe" if sys.platform == "win32" else "ffplay"
        sibling = Path(ffmpeg_path).with_name(name)
        if sibling.is_file():
            return str(sibling)
    return ""


FFMPEG = find_ffmpeg()


async def synth(text: str) -> bytes:
    comm = edge_tts.Communicate(text, voice=VOICE, rate=RATE)
    buf = bytearray()
    async for chunk in comm.stream():
        if chunk["type"] == "audio":
            buf.extend(chunk["data"])
    return bytes(buf)


def mp3_to_wav(mp3: bytes) -> bytes:
    if not FFMPEG:
        raise RuntimeError(
            "找不到 ffmpeg。请把它加入 PATH，或设置环境变量 FFMPEG_PATH 指向 ffmpeg 可执行文件。"
        )
    gain = VOL_GAIN.get(VOL_LEVEL, VOL_GAIN[2])
    afilter = f"volume={gain},alimiter=limit=0.95:level=false"
    p = subprocess.run(
        [FFMPEG, "-hide_banner", "-loglevel", "error",
         "-f", "mp3", "-i", "pipe:0",
         "-af", afilter,
         "-f", "wav", "-acodec", "pcm_s16le", "-ar", "22050", "-ac", "1", "pipe:1"],
        input=mp3, capture_output=True,
    )
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "ignore"))
    wav = bytearray(p.stdout)
    # ffmpeg 管道输出的 wav 头把长度写成 0xFFFFFFFF，winsound 不认，这里改成真实长度
    struct.pack_into("<I", wav, 4, len(wav) - 8)
    di = wav.find(b"data")
    if di >= 0:
        struct.pack_into("<I", wav, di + 4, len(wav) - di - 8)
    return bytes(wav)


def play_wav(wav: bytes) -> str:
    """从内存播放 wav，返回使用的播放器标识。"""
    if sys.platform == "win32":
        import winsound
        winsound.PlaySound(wav, winsound.SND_MEMORY)
        return "winsound"
    ffplay = find_ffplay(FFMPEG)
    if not ffplay:
        raise RuntimeError(
            "非 Windows 平台需要 ffplay（通常与 ffmpeg 同目录），未找到。"
            "可设置环境变量 FFPLAY_PATH 指向它。"
        )
    # ffplay 从 stdin 读 wav，不落盘
    subprocess.run(
        [ffplay, "-hide_banner", "-loglevel", "error", "-nodisp", "-autoexit",
         "-f", "wav", "-i", "pipe:0"],
        input=wav, capture_output=True,
    )
    return "ffplay"


def main():
    text = sys.stdin.read().strip()
    if not text:
        print("EMPTY_TEXT")
        return
    mp3 = asyncio.run(synth(text))
    wav = mp3_to_wav(mp3)
    player = play_wav(wav)
    print("PLAYED", len(mp3), "->", len(wav), "via", player)


if __name__ == "__main__":
    if "--check" in sys.argv:
        print("platform:", sys.platform)
        print("ffmpeg:", FFMPEG or "NOT FOUND")
        print("ffplay:", find_ffplay(FFMPEG) or "NOT FOUND")
        print("voice:", VOICE, "rate:", RATE)
        sys.exit(0 if FFMPEG else 1)
    main()
