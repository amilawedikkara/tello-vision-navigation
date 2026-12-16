# Tello vision navigation

**Robotics engineering research prototype • Python • OpenCV • NumPy**

An offline-first portfolio of my experimental autonomous indoor navigation work on the DJI/Ryze Tello EDU for the Product Design and Implementation course at Oulu University of Applied Sciences (Oamk), November–December 2026.

**Project status:** experimental research completed; stable autonomous hovering and the complete route were not demonstrated. This repository demonstrates implemented algorithms and their behavior on recorded data, not a flight-ready autopilot.

| Downward-camera path sample | Recorded home-hover frame |
| --- | --- |
| ![Original black-tape path](evidence/path/A_path_04.jpg) | ![Original home-hover frame containing native pad and ArUco markers](evidence/frames/20261209_142820/1079969350332900_HOME_HOVER_M25.png) |
| Black-tape geometry and junction candidates | Native Pad 1 and printed landmarks |

## Technical contribution

- **Perception:** black-tape segmentation, morphological skeletonization, local PCA line geometry, directional line analysis, ArUco landmarks, and multi-scale, dual-template pad detection.
- **Navigation:** historical route planning and cross-track correction; investigations of native mission pads and combined camera feedback.
- **Feedback control:** camera-to-body coordinate calibration, proportional control, and PD control with visually estimated velocity, separate position/velocity deadbands and bounded RC outputs.
- **Experimental validation:** synchronized host-clock telemetry, camera measurements and RC dispatch logs; offline replay, synthetic controller tests and SDK mocking during the original development.

## Architecture of the offline demonstration

~~~mermaid
flowchart TD
    A["Recorded downward-camera frames"] --> B["PCA tape geometry"]
    A --> C["ArUco / multi-scale pad detection"]
    C --> L["Detection report"]
    E["Recorded visual position and timestamps"] --> D["Pixel position → calibrated LR/FB error"]
    E --> F["Three-sample velocity estimation"]
    D --> G["P / PD arithmetic"]
    F --> G
    B --> H["Geometry report"]
    G --> I["Reports: bounded RC requests, no hardware"]
    J["Original telemetry + RC event CSVs"] --> K["Run analysis and evidence"]
~~~

The two replay paths are independent: the image demo evaluates recorded images with the original vision code; the telemetry demo uses already-recorded centers and timestamps. Neither sends commands or simulates aircraft dynamics.

## Recorded outcomes

On 9 December 2026, the supplied logs contain six takeoff/home-hover/landing runs, three ground logs and one header-only diagnostic. The six air-run logs do not establish a stable autonomous hover or mission completion.

![Measured pixel error for six home-hover logs](docs/figures/hover_error.png)

All errors are the Euclidean image-space distance from the final experimental reference (117.5, 137) pixels, calculated **retrospectively using the same reference for every run**. They are not independent physical position measurements.

| Run (HHMMSS) | Direct home-hover samples | First (px) | Min (px) | Last (px) |
| --- | ---: | ---: | ---: | ---: |
| 103810 | 6 | 73.50 | 73.50 | 86.40 |
| 105602 | 4 | 67.12 | 67.12 | 70.46 |
| 142702 | 4 | 52.39 | 52.39 | 53.45 |
| 142738 | 3 | 50.25 | 49.37 | 50.36 |
| 142820 | 12 | 21.78 | 2.24 | 7.21 |
| 151748 | 3 | 61.27 | 61.27 | 65.76 |

Run 142820 shows temporary convergence followed by a rise in error; run 151748 shows an increasing error despite recorded RC requests. Short time windows and sensor behavior prevent a definitive hardware diagnosis. Read [experimental findings](docs/experimental_findings.md) for the caveats and data provenance.

## Reproduce the offline demonstration

Python 3.12 was used to validate the extracted offline package. From the repository directory, on Windows PowerShell:

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tello_portfolio replay
~~~

On Linux/macOS, substitute .venv/bin/python for .\.venv\Scripts\python.exe.

The replay writes outputs/flight_summary.json and outputs/recomputed_pd.csv. The latter contains **recomputed** RC requests, not the original dispatched requests; compare with the separately preserved original RC event logs. No Tello SDK, Wi-Fi, or hardware is required.

### Optional image demonstration

Install OpenCV in the same isolated virtual environment and run:

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-vision.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m tello_portfolio vision --output outputs/vision
~~~

The image demo writes detection overlays for 15 hover frames, geometry overlays for 10 tape samples and corresponding CSV results. The two historical reference frames are used with the exact original template crops. **Windows validation passed:** 27/27 tests, 15/15 selected pad matches and 10 path images processed. The vision test cases are skipped when OpenCV is absent.

To regenerate the figure:

~~~powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-plot.txt
.\.venv\Scripts\python.exe tools/plot_results.py
~~~

## Validation

- Original supplied code: 24/24 source files passed Python compilation (static check, no imports or execution).
- Packaged unit tests: 27 passed on Windows; the original packaging run passed 25 with 2 skipped. See [test output](results/test_results.txt).
- 39 original CSVs, 27 selected original images, and their SHA-256 hashes are included. 1,261 raw telemetry rows, 513 visual-event rows and 51 RC-event rows were counted from these CSVs. These are row counts, not independent test counts.
- A GitHub Actions workflow is supplied for offline tests and replay; its remote execution has not yet been verified.

## Repository layout

~~~text
tello_portfolio/   Original algorithm functions extracted into offline modules
tests/             Controller, geometry-interface, navigation and evidence checks
evidence/          Original recorded logs, reference frames and selected images
results/           Validated local test output and replay results
docs/              Technical explanation, source provenance and figures
tools/             Reproducible plotting
~~~

See [technical design](docs/technical_design.md) and [source provenance](docs/source_provenance.json). Original live flight scripts and unrelated team/network code are not shipped in this runnable portfolio; the original course workspace remains separate.

## Acknowledgment and scope

Original student project: Amila Iresh, Oamk. This portfolio is a curated extraction of the drone-related investigation. Code and data must be published only after verifying the applicable course/team permissions; this candidate includes no new license grant. The follow-up table-identification switch solution is outside this drone repository's scope.
