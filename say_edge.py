import sys, os, asyncio, subprocess, winsound
import edge_tts

FFMPEG = r"D:\tools\ffmpeg\bin\ffmpeg.exe"
VOICE = os.environ.get("SPEAK_VOICE", "zh-CN-XiaoxiaoNeural")
RATE = os.environ.get("SPEAK_RATE", "-5%")
OUT = r"D:\tools\voicekit\edge.wav"

text = open(sys.argv[1], "r", encoding="utf-8").read().strip()
if not text:
    sys.exit(0)

async def synth():
    buf = bytearray()
    async for ch in edge_tts.Communicate(text, VOICE, rate=RATE).stream():
        if ch["type"] == "audio":
            buf.extend(ch["data"])
    return bytes(buf)

mp3 = asyncio.run(synth())
if not mp3:
    print("no audio"); sys.exit(1)
subprocess.run(
    [FFMPEG, "-loglevel", "error", "-y", "-i", "pipe:0",
     "-af", "loudnorm=I=-9:TP=-1.5:LRA=11", "-ar", "22050", "-ac", "1", "-sample_fmt", "s16", OUT],
    input=mp3, check=True)
winsound.PlaySound(OUT, winsound.SND_FILENAME)
print("OK voice=" + VOICE + " rate=" + RATE)
