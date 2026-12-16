# Technical design and evolution

## Project objective

The later mission aimed to take off at native mission Pad 1, move toward the junction landmark ArUco 25, continue to detected native Pad 3 or Pad 7, hover, return to Pad 1 and land. Earlier marker-MVP source used a different planned route with landmark 23 as home and 24/25 as branch IDs, and a 35/45 cm nominal waypoint spacing. Native pad IDs and ArUco IDs are separate namespaces. The historical route-planning function in this package is not the final mission state machine.

## Perception work

| Approach investigated | What it provides | Limitation |
|---|---|---|
| Black-tape segmentation | Dark-line candidates using blackhat and Otsu threshold | Other dark shapes can be mistaken for path |
| Local PCA geometry | Candidate dominant axis from skeleton pixels | An axis is not an oriented branch or a route decision |
| Direction-conditioned PCA | Cross-track estimates for a predetermined body axis; ArUco-region masking | Conflicting fragments are rejected; still no obstacle detection |
| ArUco detection | Identified printed landmarks | Angle, height, image quality and occlusion affect availability |
| Native mission pads | SDK mission-pad ID and relative coordinates | Pose updates may be intermittent or repeat |
| Hybrid route logic | Separation of line guidance and landmark identification | Earlier marker-MVP controller used line-only corrections and markers for landmark identity; full route unverified |
| Multi-scale template matching | Direct visual pad location | Score is image similarity, not a probability or verified independent ground truth |
| Indirect marker pose | Historical M25 homography fallback; investigated M24 fallback | Large cross-source biases; M24 disabled in final direct-only PD |

These are categories/variants, not eight independently developed mathematical algorithms.

The visual detector uses grayscale normalized cross correlation (OpenCV TM_CCOEFF_NORMED), scales 0.65–1.40 in 0.05 increments and threshold 0.85. It chooses the highest valid score across two templates, with original crops preserved. Saved images already use the normalized camera orientation; do not rotate them again.

## Camera calibration

The final PD calibration maps estimated body displacement (LR positive right, FB positive forward) into measured pixel changes:

~~~text
M = [[-3.15, -0.15],
     [-0.15,  3.15]] px/cm

e = solve(M, observed_center - [117.5, 137.0])
~~~

Calibration was established from stationary-camera pad displacement; reversing the measured pad-displacement signs represents equivalent drone displacement. The off-diagonal terms capture observed cross-axis effects, not a proven physical rotation angle. The metric position estimates are valid only near the calibration conditions. Height, attitude, scale, support alignment and template changes affect interpretation. The later PD target was 73 cm ToF, with a 4 cm deadband; a support's nominal 65 cm height is not interchangeable with sensor distance.

## Controller

The earlier P mode uses its own calibration/reference and gain 2.0. The final experimental PD mode uses Kp = 0.8, Kd = 1.0, per-axis position deadband 1.5 cm, per-axis velocity deadband 1 cm/s and horizontal RC clipping at ±12. For a +10 cm right-axis error and a −3 cm/s velocity (moving toward the reference), the requested control is −8 + 3 = −5. The derivative term opposes estimated motion, reducing correction when approaching the target. RC requests do not guarantee physical velocity.

Velocity is estimated by linear regression over three consecutive direct observations, transformed by the same matrix. Missing observations, nonpositive time intervals and intervals over 0.4 seconds invalidate velocity. The combined final tracker explicitly disables M24 fallback. The prior P detector retains an M25 fallback.

The original final controller also included:
- ToF height control, initial tracking gates and telemetry freshness checks.
- No horizontal command if visual tracking is unavailable.
- An effectiveness guard that checks for at least 2 pixels of improvement after 0.6 seconds.
- A centered condition requiring position, velocity and vertical correction to meet its criteria.

The portfolio intentionally extracts only offline functions. The original motor transport, threaded tracking, takeoff/landing and mission sequencing are not executed or exposed as runnable entry points here. No new flight implementation is claimed.

## Provenance and refactoring

The extracted definitions retain their original numerical parameters and function bodies. Imports are made local to the offline package. The additional orientation wrapper calls the legacy local crop/rotation function rather than importing a live experiment script. The replay CLI, manifest, analysis, unit tests and chart are new portfolio packaging, not retrospectively claimed original course deliverables. Exact source-file SHA-256s and line ranges for retained definitions are in [source_provenance.json](source_provenance.json).

The two original source files named tello_marker_mvp.py and tello_pad_marker_route.py were byte-identical in the supplied archive; no duplicate is needed here.
