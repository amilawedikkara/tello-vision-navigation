import unittest
import numpy as np
from tello_portfolio.control import (PD_HOME_MATRIX, PD_HOME_REF, HOME_MATRIX,
                                     HOME_REF, visual_home_pd_rc, visual_home_rc,
                                     visual_home_velocity)


def pd_position(error):
    return ("DIRECT", *(np.asarray(PD_HOME_REF) + PD_HOME_MATRIX @ np.asarray(error)))


class ControlTest(unittest.TestCase):
    def test_center(self):
        self.assertEqual(visual_home_pd_rc(pd_position([0,0]), [0,0]), (0,0))

    def test_position_correction(self):
        self.assertEqual(visual_home_pd_rc(pd_position([10,0]), [0,0]), (-8,0))

    def test_braking(self):
        self.assertEqual(visual_home_pd_rc(pd_position([10,0]), [-3,0]), (-5,0))

    def test_moving_away(self):
        self.assertEqual(visual_home_pd_rc(pd_position([10,0]), [3,0]), (-11,0))

    def test_saturation(self):
        self.assertEqual(visual_home_pd_rc(pd_position([100,-100]), [0,0]), (-12,12))

    def test_deadbands(self):
        self.assertEqual(visual_home_pd_rc(pd_position([1,1]), [.8,-.8]), (0,0))

    def test_tracking_loss(self):
        self.assertEqual(visual_home_pd_rc(None, [0,0]), (0,0))

    def test_nonfinite_velocity(self):
        self.assertEqual(visual_home_pd_rc(pd_position([10,0]), [float('nan'),0]), (0,0))

    def test_velocity_estimation(self):
        velocity = np.array([4.,-2.])
        samples = [(t,pd_position(velocity*t)) for t in (0,.2,.4)]
        np.testing.assert_allclose(visual_home_velocity(samples), velocity)

    def test_gap_rejected(self):
        self.assertIsNone(visual_home_velocity([(0,pd_position([0,0])),(.2,pd_position([1,1])),(.8,pd_position([2,2]))]))

    def test_duplicate_timestamp_rejected(self):
        self.assertIsNone(visual_home_velocity([(0,pd_position([0,0])),(.2,pd_position([1,1])),(.2,pd_position([2,2]))]))

    def test_fallback_rejected_by_final_velocity_estimator(self):
        self.assertIsNone(visual_home_velocity([(0,pd_position([0,0])),(.2,("M25_FALLBACK",1,1)),(.4,pd_position([2,2]))]))

    def test_legacy_p(self):
        position = ("DIRECT",*(np.asarray(HOME_REF) + HOME_MATRIX @ np.array([3,-4])))
        self.assertEqual(visual_home_rc(position), (-6,8))

    def test_calibration_inverse(self):
        np.testing.assert_allclose(np.linalg.solve(PD_HOME_MATRIX,[-53,25]),[16.4102564103,8.7179487179],rtol=1e-8)
