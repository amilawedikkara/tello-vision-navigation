# Experimental evidence and limitations

## Dataset

The source evidence archive contains 380 entries (39 CSVs and 341 images). The portfolio retains all 39 recorded CSVs, two reference images selected by the original template-loading rules, 15 consecutive HOME_HOVER frames from two contrasting runs, and the first ten saved JPEGs in the path dataset. These 27 images are deliberately a small demonstration subset, not a randomly selected benchmark. Files are copied byte-for-byte; see the [evidence manifest](../evidence/manifest.json) for original paths and SHA-256 digests.

The 39 CSV files cover nine mission/ground summary logs, ten raw telemetry logs, ten RC event logs and ten visual event logs. Run 134607 contains headers only for three logs; it is not counted as a flight. The six records containing TAKEOFF, HOME_HOVER and LANDING, three GROUND_LOG records, and one empty/other record are classified directly from logs.

There are 1,261 raw telemetry rows, 513 visual rows and 51 recorded RC-event rows in the retained dataset. 32 rows are direct home-hover positions across the six flight records. Recomputing final PD requests only from those home-hover positions produced 20 rows with adequate three-sample velocity history. Recorded and recomputed commands are different data sets.

## Two contrasting recorded runs

**142820:** 12 direct hover observations. Image-space error fell from 21.78 pixels to 2.24 pixels and ended at 7.21 pixels. The near-center observation is not sustained proof of hovering. ToF remained around 79–82 cm during this short home-hover sequence; image convergence does not prove correct altitude.

**151748:** three direct hover observations. Error increased from 61.27 to 65.76 pixels. The original log contains four nonzero RC requests followed by neutral. The raw telemetry records include repeated mission-pad coordinates and zero velocity readings during the short correction interval. SDK command logging is an application-side dispatch record, not an acknowledgment of actual motor response. These observations cannot establish a specific hardware or firmware fault.

## Measurement and experimental limits

- All six error curves use the final PD reference retrospectively. Earlier runs may use earlier settings; this is a common-reference descriptive comparison, not a controlled comparison of controller gains.
- Camera timestamps are host processing-start times; the original capture exposure time and sender-to-receiver latency are not known. Frame filenames are host save-time stamps. No claim is made of exact synchronization between a saved frame and a logged event.
- A PD replay over recorded inputs is not a simulation of how the aircraft would respond. The original tracker may have unlogged warm-up positions, and its stage/height gates can change history. The recomputed RC values need not equal recorded dispatches.
- A first/minimum/last image error does not establish true metric positioning or a sustained hover. No independent physical trajectory ground truth is included.
- Lab reports describe takeoff drift, inconsistent pose/velocity observations and ineffective corrections. The logs do not prove which hardware, firmware, calibration or environmental factor is causal.
- All six final flight records include landing phases; no record advances from home-hover to a complete mission. The final drone work was discontinued; the alternative use of table-identification switches was proposed to the team.

## Verification scope

Local checks are for controller arithmetic, velocity estimation, historical route decisions and evidence integrity. OpenCV image execution passed Windows validation on 16 December 2026. No live hardware, network, or motor command was used in portfolio validation.
