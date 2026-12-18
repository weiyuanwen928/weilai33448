#Requires AutoHotkey v2.0
#SingleInstance Force
#Warn , Off
global rec := 0
global held := false
~F2:: {
    global rec, held
    if held
        return
    held := true
    if (rec = 0) {
        rec := 1
    } else {
        rec := 0
        SetTimer(AutoSend, -1200)
    }
}
~F2 up:: {
    global held
    held := false
}
AutoSend() {
    global rec
    rec := 0
    WinActivate "ahk_exe QwenWorkCN.exe"
    Sleep 150
    Send "{Enter}"
}
