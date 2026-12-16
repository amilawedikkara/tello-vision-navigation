import unittest
import json
import hashlib
from collections import Counter
from tello_portfolio.replay import ROOT, replay_all, replay_run


class EvidenceTest(unittest.TestCase):
    def test_file_integrity(self):
        entries=json.loads((ROOT/"evidence/manifest.json").read_text())
        self.assertEqual(len(entries),66)
        for e in entries:
            with self.subTest(file=e["file"]):
                payload=(ROOT/e["file"]).read_bytes()
                self.assertEqual(len(payload),e["bytes"])
                self.assertEqual(hashlib.sha256(payload).hexdigest(),e["sha256"])

    def test_run_classification(self):
        summaries,_=replay_all()
        self.assertEqual(Counter(s["kind"] for s in summaries),{"flight_record":6,"ground_log":3,"empty_or_other":1})

    def test_partial_correction_with_overshoot(self):
        s,_=replay_run("20261209_142820")
        self.assertEqual(s["home_hover_direct_rows"],12)
        self.assertEqual((s["first_error_px"],s["minimum_error_px"],s["final_error_px"]),(21.78,2.24,7.21))

    def test_unresolved_final_run(self):
        s,_=replay_run("20261209_151748")
        self.assertEqual(s["home_hover_direct_rows"],3)
        self.assertEqual((s["first_error_px"],s["minimum_error_px"],s["final_error_px"]),(61.27,61.27,65.76))

    def test_rc_bounds(self):
        _,rows=replay_all()
        for row in rows:
            self.assertLessEqual(max(abs(row["recomputed_lr_rc"]),abs(row["recomputed_fb_rc"])),12)
