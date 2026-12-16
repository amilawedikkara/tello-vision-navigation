import unittest
from tello_portfolio.navigation import route_plan, correction_rc, choose_guidance, line_error


class HistoricalNavigationTest(unittest.TestCase):
    def test_supported_route(self):
        plan = route_plan(25,3)
        self.assertEqual(plan[0],("RIGHT",35,25))
        self.assertEqual(plan[-1],("LEFT",35,23))

    def test_unsupported_route(self):
        with self.assertRaises(ValueError):
            route_plan(22,3)

    def test_correction(self):
        self.assertEqual([correction_rc(x) for x in (0,7,10,-16,30)],[0,0,12,-16,20])

    def test_wrong_axis(self):
        geometry = dict(status="AXIS_CANDIDATE", axis_angle_deg=90, x_error_px=0, y_error_px=0)
        self.assertIsNone(line_error(geometry,"FORWARD"))

    def test_path_loss_stops_guidance(self):
        with self.assertRaisesRegex(RuntimeError,"NO_USABLE"):
            choose_guidance({}, {"status":"NO_PATH"}, "FORWARD",25,23)

    def test_centered_forward_line(self):
        geometry=dict(status="AXIS_CANDIDATE",axis_angle_deg=0,x_error_px=0,y_error_px=0)
        self.assertEqual(choose_guidance({},geometry,"FORWARD",25,23),(0,12,"BLACK_LINE"))
