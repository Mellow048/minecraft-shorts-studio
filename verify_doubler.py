#!/usr/bin/env python3
"""QA gate for The Diamond Doubler: format, darkness, motion, loudness, true peak, sync, stems."""
import json, math, re, subprocess as sp
from pathlib import Path
import cv2, numpy as np
from scipy.signal import correlate

SR = 12000
PAYOFF_TAIL_S = 2.20
FPS = 60


def samples(p):
    return np.frombuffer(
        sp.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]),
        "<f4",
    )


def rms_dbfs(x):
    return round(20 * math.log10(float(np.mean(np.square(x))) ** 0.5 + 1e-12), 2)


def main():
    src = "result/TheDiamondDoubler.mp4"
    voice = samples("voice/b.mp3")
    out = samples(src)

    # Sync: locate three clean chunks of the hosted voice inside the finished mix.
    sync = []
    for j in (1, int(len(voice) / 24000), int(len(voice) / 12000) - 2):
        f = voice[SR * j:SR * j + 10200]
        sync.append(round(float(np.argmax(correlate(out, f, mode="valid")) / SR - j), 4))

    loud_err = sp.run(
        ["ffmpeg", "-hide_banner", "-i", src, "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    ).stderr
    m_i = re.findall(r"I:\s+([-\d.]+)\s+LUFS", loud_err)
    m_tp = re.findall(r"Peak:\s+([-\d.]+)\s+dBFS", loud_err)
    m_lra = re.findall(r"LRA:\s+([-\d.]+)\s+LU", loud_err)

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

    meta = json.loads(Path("voice/b.json").read_text())
    voice_end = (meta[-1]["offset"] + meta[-1]["duration"]) / 1e7
    expected_frames = math.ceil((voice_end + PAYOFF_TAIL_S) * FPS)

    report = {
        "video": src,
        "frames": count,
        "fps": fps,
        "size": [int(w), int(h)],
        "length_s": round(count / fps, 3),
        "voice_end_s": round(voice_end, 3),
        "expected_frames": expected_frames,
        "dark_frames": bad,
        "longest_static_s": round(longest / fps, 3),
        "voice_sync_offset_s": sync,
        "lufs": float(m_i[-1]) if m_i else None,
        "lra": float(m_lra[-1]) if m_lra else None,
        "true_peak_db": float(m_tp[-1]) if m_tp else None,
    }
    for key, start, length in [("speech", 0.0, 41.0), ("tail", 41.5, 1.9)]:
        seg = out[int(start * SR):int((start + length) * SR)]
        report[key + "_rms_dbfs"] = rms_dbfs(seg)

    mix = json.loads(Path("result/mix.json").read_text())
    foley = json.loads(Path("result/foley.json").read_text())
    report["sfx_hits"] = len(foley)
    report["missing_sfx"] = mix.get("missing", [])
    report["bgm_key"] = mix.get("bgm_key")
    report["bgm_speech_dbfs"] = mix.get("bgm_speech_dbfs")
    report["bgm_tail_dbfs"] = mix.get("bgm_tail_dbfs")
    report["stem_mix"] = mix

    checks = {
        "format_720x1280_60fps": (int(w), int(h)) == (720, 1280) and abs(fps - 60) < 0.01,
        "frame_count_exact": count == expected_frames,
        "no_dark_frames": len(bad) == 0,
        "longest_static_under_0.2s": longest / fps < 0.2,
        "sync_within_0.06s": max(abs(x) for x in sync) < 0.06,
        "lufs_-14.5_to_-13.5": bool(m_i) and -14.5 <= float(m_i[-1]) <= -13.5,
        "true_peak_below_-1.0": bool(m_tp) and float(m_tp[-1]) < -1.0,
        "zero_missing_sfx": len(mix.get("missing", [])) == 0 and len(foley) > 0,
        "bgm_stem_speech_-21_to_-19": mix.get("bgm_speech_dbfs") is not None and -21.0 <= float(mix["bgm_speech_dbfs"]) <= -19.0,
        "bgm_stem_tail_-19_to_-17": mix.get("bgm_tail_dbfs") is not None and -19.0 <= float(mix["bgm_tail_dbfs"]) <= -17.0,
    }
    report["checks"] = checks
    report["passes"] = all(checks.values())
    print(json.dumps({k: v for k, v in report.items() if k != "stem_mix"}, indent=2))
    Path("result/qa.json").write_text(json.dumps(report, indent=2))

    assert checks["format_720x1280_60fps"], (w, h, fps)
    assert checks["frame_count_exact"], (count, expected_frames)
    assert not bad, f"dark frames: {bad[:10]}"
    assert longest / fps < 0.2, f"longest_static_s={longest / fps:.3f}"
    assert max(abs(x) for x in sync) < 0.06, f"sync drift: {sync}"
    assert -14.5 <= float(m_i[-1]) <= -13.5, f"LUFS {m_i[-1]}"
    assert float(m_tp[-1]) < -1.0, f"true peak {m_tp[-1]}"
    assert checks["zero_missing_sfx"], foley
    print("QA PASSED", flush=True)


if __name__ == "__main__":
    main()
