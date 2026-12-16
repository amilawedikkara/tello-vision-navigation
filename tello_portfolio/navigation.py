"""Historical marker-MVP route and tape guidance decisions. Not the final PD mission. Outputs are arithmetic only."""
import math

HOME = 23

CENTER_X, CENTER_Y = 120, 160

DEADBAND_PX = 7

RC_PERIOD = 0.14

LINE_ANGLE_TOLERANCE = 30

MIN_TAPE_WIDTH_PX = 10

def route_plan(branch, pad):
    """Define the right-side mission; distances are nominal waypoint spacing."""
    if branch not in (24, 25) or pad not in (1, 3):
        raise ValueError('Specify branch 24/25 and pad 1/3')
    return [('RIGHT', 35, branch), ('FORWARD', 45, pad),
            ('ROTATE', 180, None), ('FORWARD', 45, branch),
            ('ROTATE', 180, None), ('LEFT', 35, HOME)]

def correction_rc(error):
    """Large cross-track error gives stronger RC; no 30-pixel abort."""
    if not math.isfinite(error):
        raise RuntimeError('INVALID_VISUAL_ERROR')
    magnitude = abs(error)
    power = 0 if magnitude <= 7 else 12 if magnitude <= 15 else 16 if magnitude <= 25 else 20
    return power if error >= 0 else -power

def marker_errors(point, direction):
    """Portrait image: +X is right, -Y is forward; hand-carried verified."""
    lr_error = point[0] - CENTER_X
    fb_error = CENTER_Y - point[1]
    if direction == 'FORWARD':
        return lr_error, fb_error
    return fb_error, lr_error if direction == 'RIGHT' else -lr_error

def line_error(geometry, direction):
    """Reuse existing PCA line geometry; reject unusable or wrong-axis lines."""
    if geometry.get('status') != 'AXIS_CANDIDATE':
        return None
    try:
        angle = math.radians(float(geometry['axis_angle_deg']))
        error = (float(geometry['x_error_px']) if direction == 'FORWARD'
                 else -float(geometry['y_error_px']))
    except (KeyError, TypeError, ValueError):
        return None
    if not all(math.isfinite(v) for v in (angle, error)):
        return None
    width = geometry.get('tape_width_px')
    if width is not None and width < MIN_TAPE_WIDTH_PX:
        return None
    alignment = abs(math.cos(angle) if direction == 'FORWARD' else math.sin(angle))
    # SAFETY: do not follow a perpendicular/ambiguous path as the current leg.
    return error if alignment >= math.cos(math.radians(LINE_ANGLE_TOLERANCE)) else None

def travel_rc(direction, cross, along=None):
    """Travel along one axis; correct drift along the perpendicular axis."""
    correction = correction_rc(cross)
    speed = 12 if correction == 0 else 8
    if along is not None:
        # A visible destination permits slowing and correcting overshoot.
        if abs(along) <= DEADBAND_PX:
            speed = 0
        elif abs(along) <= 18:
            speed = min(speed, 8)
        if along < -DEADBAND_PX:
            speed = -speed
    if direction == 'FORWARD':
        return correction, speed
    return (speed if direction == 'RIGHT' else -speed), correction

def choose_guidance(markers, geometry, direction, target, origin):
    """Black line only; markers identify landmarks and never guide."""
    cross = line_error(geometry, direction)
    if cross is not None:
        return (*travel_rc(direction, cross), 'BLACK_LINE')
    # SAFETY: no blind movement or automatic searching if both references fail.
    raise RuntimeError('NO_USABLE_MARKER_OR_BLACK_LINE')
