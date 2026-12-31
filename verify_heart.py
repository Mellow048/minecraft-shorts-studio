#!/usr/bin/env python3
"""QA check for Last Heart: format, dark frames, static stretches, LUFS/TP, audio sync."""
import json, re, subprocess as sp
from pathlib import Path
import cv2, numpy as np
from scipy.signal import correlate


def samples(p):
    return np.frombuffer(sp.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", "12000", "-f", "f32le", "-"]), "<f4")


from clarify import when

def main():
    src = "result/LastHeart.mp4"
    v = samples("voice/b.mp3")
    out = samples(src)
    sync = []
    for j in (1, int(len(v) / 24000), int(len(v) / 12000) - 2):
        f = v[12000 * j:12000 * j + 10200]
        sync.append(round(float(np.argmax(correlate(out, f, mode="valid")) / 12000 - j), 4))

    loud_err = sp.run(["ffmpeg", "-i", src, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    m_i = re.findall(r"I:\s+([-\d.]+)\s+LUFS", loud_err)
    m_tp = re.findall(r"Peak:\s+([-\d.]+)\s+dBFS", loud_err)

    cap = cv2.VideoCapture(src)
    w, h, fps = [cap.get(i) for i in (3, 4, 5)]
    bad, count, still, longest, prev = [], 0, 0, 0, None
    while True:
        ok, pic = cap.read()
        if not ok:
            break
        view = cv2.resize(pic, (90, 160), interpolation=cv2.INTER_AREA)
        if view.mean() < 14:
            bad.append(count)
        if prev is not None and cv2.absdiff(view, prev).mean() < 0.085:
            still += 1
        else:
            still = 0
        longest = max(longest, still)
        prev = view
        count += 1
    cap.release()

    report = {
        "video": src,
        "frames": count,
        "fps": fps,
        "size": [int(w), int(h)],
        "length_s": round(count / fps, 3),
        "dark_frames": bad,
        "longest_static_s": round(longest / fps, 3),
        "voice_sync_offset_s": sync,
        "lufs": float(m_i[-1]) if m_i else None,
        "true_peak_db": float(m_tp[-1]) if m_tp else None,
    }
    for key, start, length in [('speech', 0, 43), ('tail',when(43.92),1.82)]:
        audio = out
        segment = audio[int(start * 12000):int((start+length) * 12000)]
        report[key+'_rms_dbfs'] = round(20*np.log10(float(np.mean(segment**2))**.5),2)
    print(json.dumps(report, indent=2))
    Path("result/qa.json").write_text(json.dumps(report, indent=2))
    assert (w, h, fps) == (720, 1280, 60)
    assert not bad, f"dark frames: {bad[:10]}"
    assert max(abs(x) for x in sync) < 0.06, f"sync drift: {sync}"


if __name__ == "__main__":
    main()
