"""Optional OpenCV demonstration on the actual recorded frames, offline only."""
from pathlib import Path
import csv
import cv2
import numpy as np

from .geometry import analyze
from .vision import visual_pad1, PAD1_MIN_SCORE
from .control import PD_HOME_REF
from .replay import ROOT


def read_image(path, flags=cv2.IMREAD_COLOR):
    im = cv2.imread(str(path), flags)
    if im is None:
        raise ValueError(f"Image unreadable: {path}")
    return im


def templates():
    # Exact crops from the original final script.
    a = read_image(ROOT / "evidence/reference/template_A_source.png", cv2.IMREAD_GRAYSCALE)[114:183, 44:114]
    b = read_image(ROOT / "evidence/reference/template_B_source.png", cv2.IMREAD_GRAYSCALE)[127:186, 91:151]
    if a.shape != (69,70) or b.shape != (59,60):
        raise ValueError("Unexpected original template crop shape")
    return a, b


def demo(destination: Path):
    destination.mkdir(parents=True, exist_ok=True)
    a, b = templates()
    detector = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50))
    pad_rows, path_rows = [], []
    for path in sorted((ROOT / "evidence/frames").glob("*/*.png")):
        image = read_image(path)
        view = image.copy()
        match = visual_pad1(image, (a, b))
        corners, ids, _ = detector.detectMarkers(image)
        found = [] if ids is None else ids.flatten().tolist()
        if corners:
            cv2.aruco.drawDetectedMarkers(view, corners, ids)
        ref = tuple(np.rint(PD_HOME_REF).astype(int))
        cv2.drawMarker(view, ref, (0,255,255), cv2.MARKER_CROSS, 13, 1)
        if match is not None:
            score, cx, cy, x, y, w, h = match
            center = (int(round(cx)), int(round(cy)))
            cv2.rectangle(view, (x,y), (x+w,y+h), (0,255,0), 2)
            cv2.line(view, ref, center, (0,255,255), 1)
            label = f"DIRECT score {score:.3f}"
        else:
            score = cx = cy = None
            label = "NO MATCH"
        cv2.putText(view, label, (3,15), cv2.FONT_HERSHEY_SIMPLEX, .4, (255,255,255), 1)
        target = destination / path.parent.name
        target.mkdir(exist_ok=True)
        if not cv2.imwrite(str(target / path.name), view):
            raise OSError("Unable to write overlay")
        pad_rows.append(dict(run=path.parent.name, frame=path.name, match_score=score,
                             cx=cx,cy=cy,aruco_ids=" ".join(map(str,found)),
                             status="DIRECT" if match is not None else "LOST"))
    for path in sorted((ROOT / "evidence/path").glob("*.jpg")):
        image = read_image(path)
        data, view = analyze(image)
        if not cv2.imwrite(str(destination / ("path_" + path.name)), view):
            raise OSError("Unable to write path overlay")
        path_rows.append({"frame": path.name, **data})
    for name, rows in (("pad_detection.csv",pad_rows),("path_geometry.csv",path_rows)):
        if rows:
            with (destination/name).open("w",newline="",encoding="utf-8") as f:
                w=csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print(f"Pad frames: {len(pad_rows)}; valid matches: {sum(r['status']=='DIRECT' for r in pad_rows)}; threshold: {PAD1_MIN_SCORE}")
    print(f"Path frames: {len(path_rows)}")
    print("Output:",destination)
    print("Image-only replay; a detection is not proof of correct localization or flight.")
