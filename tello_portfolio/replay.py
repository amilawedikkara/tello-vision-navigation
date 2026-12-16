"""Reproduce the arithmetic on recorded measurements, never physical flight."""
from __future__ import annotations

import csv
import json
import math
from collections import Counter
from pathlib import Path
import numpy as np

from .control import PD_HOME_MATRIX, PD_HOME_REF, visual_home_velocity, visual_home_pd_rc, visual_home_rc

ROOT = Path(__file__).resolve().parents[1]
LOGS = ROOT / "evidence" / "logs"
PREFIX = "mission_pad_flight_"
RUNS = ("20261209_103810", "20261209_105602", "20261209_142702",
        "20261209_142738", "20261209_142820", "20261209_151748")


def read_csv(path: Path) -> list:
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def direct_position(row):
    """Treat loss and fallback as unavailable for final direct-only PD replay."""
    if row["source"] != "DIRECT":
        return None
    try:
        cx, cy = float(row["cx"]), float(row["cy"])
    except (TypeError, ValueError):
        return None
    return ("DIRECT", cx, cy) if math.isfinite(cx) and math.isfinite(cy) else None


def pixel_error(pos):
    return float(np.linalg.norm(np.asarray(pos[1:]) - PD_HOME_REF))


def replay_run(run: str, logs: Path = LOGS):
    """Reconstruct PD requests from logged centers (not an exact command replay).

    Visual-event timestamps are host processing-start clocks. Original tracker
    history can contain unlogged warm-up positions, hence this recalculation
    may differ from actual logged SDK RC requests.
    """
    filename = PREFIX + run + ".csv"
    visual = read_csv(logs / ("visual_events_" + filename))
    telemetry = read_csv(logs / ("raw_telemetry_" + filename))
    observed = read_csv(logs / filename)
    commands = read_csv(logs / ("rc_events_" + filename))
    phases = Counter(row["phase"] for row in (observed or telemetry))
    kind = ("flight_record" if "TAKEOFF" in phases and "LANDING" in phases else
            "ground_log" if "GROUND_LOG" in phases else "empty_or_other")
    history = []
    recomputed = []
    errors = []
    # Restrict to the final home-hover phase. This deliberately does not infer
    # a phase- or height-gated history from unlogged frames.
    hover_rows = [r for r in visual if r["phase"] == "HOME_HOVER"]
    t0 = float(hover_rows[0]["frame_time"]) if hover_rows else 0
    for row in hover_rows:
        stamp = float(row["frame_time"])
        pos = direct_position(row)
        e = v = None
        if pos is None:
            history.clear()
        else:
            if history and not 0 < stamp - history[-1][0] <= .4:
                history.clear()
            history.append((stamp, pos))
            history[:] = history[-3:]
            v = visual_home_velocity(history)
            e = np.linalg.solve(PD_HOME_MATRIX, np.asarray(pos[1:]) - PD_HOME_REF)
            errors.append(pixel_error(pos))
        rc = visual_home_pd_rc(pos, v)
        recomputed.append({
            "run": run, "relative_time_s": round(stamp-t0, 6), "source": row["source"],
            "cx": row["cx"], "cy": row["cy"],
            "pixel_error": None if pos is None else round(pixel_error(pos), 6),
            "lr_error_cm_est": None if e is None else round(float(e[0]), 6),
            "fb_error_cm_est": None if e is None else round(float(e[1]), 6),
            "lr_velocity_cm_s_est": None if v is None else round(float(v[0]), 6),
            "fb_velocity_cm_s_est": None if v is None else round(float(v[1]), 6),
            "velocity_ready": v is not None, "recomputed_lr_rc": rc[0], "recomputed_fb_rc": rc[1],
        })
    summary = {
        "run": run, "kind": kind, "phases": dict(phases),
        "raw_telemetry_rows": len(telemetry), "visual_rows": len(visual),
        "recorded_rc_rows": len(commands), "home_hover_direct_rows": len(errors),
        "first_error_px": round(errors[0], 2) if errors else None,
        "minimum_error_px": round(min(errors), 2) if errors else None,
        "final_error_px": round(errors[-1], 2) if errors else None,
        "recomputed_ready_rows": sum(row["velocity_ready"] for row in recomputed),
    }
    return summary, recomputed


def run_ids(logs: Path = LOGS):
    prefix = "raw_telemetry_" + PREFIX
    return sorted(p.stem[len(prefix):] for p in logs.glob(prefix + "*.csv"))


def replay_all(logs: Path = LOGS):
    quantities = [replay_run(run, logs) for run in run_ids(logs)]
    return [s for s, _ in quantities], [row for _, rows in quantities for row in rows]


def write_report(destination: Path, logs: Path = LOGS):
    summaries, rows = replay_all(logs)
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "flight_summary.json").write_text(json.dumps(summaries, indent=2) + "\n", encoding="utf-8")
    if rows:
        with (destination / "recomputed_pd.csv").open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    print("RECORDED DATA REPLAY — no hardware interaction")
    print("Run      Direct  First     Minimum   Final     [pixel error]")
    for s in summaries:
        if s["kind"] == "flight_record":
            print(f"{s['run'][-6:]}   {s['home_hover_direct_rows']:>3}   "
                  f"{s['first_error_px']:>7.2f}   {s['minimum_error_px']:>7.2f}   {s['final_error_px']:>7.2f}")
    print("Recorded run categories:", dict(Counter(s["kind"] for s in summaries)))
    print("Output:", destination)
    print("Replay is not a dynamics simulation or validation of a successful autonomous flight.")
    return summaries
