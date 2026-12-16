import importlib.util
import unittest

HAS_CV = importlib.util.find_spec("cv2") is not None


@unittest.skipUnless(HAS_CV,"Optional OpenCV dependency not installed")
class VisionTest(unittest.TestCase):
    def test_template_shape_and_self_match(self):
        from tello_portfolio.vision_replay import templates, read_image
        from tello_portfolio.vision import visual_pad1
        from tello_portfolio.replay import ROOT
        a,b = templates()
        self.assertEqual(a.shape,(69,70))
        self.assertEqual(b.shape,(59,60))
        image=read_image(ROOT/"evidence/reference/template_A_source.png")
        result=visual_pad1(image,(a,b))
        self.assertIsNotNone(result)
        self.assertGreaterEqual(result[0],.95)

    def test_recorded_path_shape(self):
        from tello_portfolio.vision_replay import read_image
        from tello_portfolio.geometry import analyze
        from tello_portfolio.replay import ROOT
        image=read_image(ROOT/"evidence/path/A_path_01.jpg")
        result,view=analyze(image)
        self.assertIn("status",result)
        self.assertEqual(view.shape,image.shape)
