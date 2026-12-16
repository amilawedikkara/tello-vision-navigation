"""Original legacy raw-image crop and orientation. Captured portfolio frames are already oriented."""

def orient(rgb):
    import cv2
    import numpy as np
    if not isinstance(rgb,np.ndarray) or rgb.shape!=(720,320,3):
        raise RuntimeError(f'bad frame shape {getattr(rgb,"shape",None)}')
    return cv2.rotate(cv2.cvtColor(rgb[:240,:320].copy(),cv2.COLOR_RGB2BGR),cv2.ROTATE_180)


def flight_orient(rgb):
    """Preserve the historical additional 90-degree counterclockwise rotation."""
    import cv2
    return cv2.rotate(orient(rgb), cv2.ROTATE_90_COUNTERCLOCKWISE)
