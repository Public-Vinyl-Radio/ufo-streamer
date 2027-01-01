#!/usr/bin/env python3
"""Build the sensor pod for the preamp's front panel, check it and export it."""

from itertools import combinations

import pod_params as p
from build123d import (
    Axis,
    Box,
    Compound,
    Cylinder,
    Plane,
    Polyline,
    Pos,
    Rot,
    export_step,
    export_stl,
    extrude,
    fillet,
    make_face,
)

from enclosure import BUILD, ON_BASE, overlap, post, span

COVER_Z = p.DEPTH - p.WALL  # inside face of the cover
IN_X0, IN_X1 = p.X0 + p.WALL, p.X1 - p.WALL
IN_Y0, IN_Y1 = p.Y0 + p.WALL, p.Y1 - p.WALL
SENSOR = (p.BOARD_X + p.SENSOR[0], p.BOARD_Y + p.SENSOR[1])
BOARD_BACK = p.BOARD_Z + p.BOARD_T
PINS = [(p.BOARD_X + x, p.BOARD_Y + y) for x, y in p.BOARD_HOLES]


def outer(z0, z1):
    block = span(p.X0, p.X1, p.Y0, p.Y1, z0, z1)
    return fillet(block.edges().filter_by(Axis.Z), p.CORNER_RADIUS)


def inside(z0=p.WALL, z1=COVER_Z):
    return span(IN_X0, IN_X1, IN_Y0, IN_Y1, z0, z1)


def slot(diameter, z0, z1):
    """Rounded slot that spans the input LED and the sensor."""
    (x0, y), (x1, _) = SENSOR, p.PANEL_LED
    half = diameter / 2
    middle = span(x0, x1, y - half, y + half, z0, z1)
    return post(x0, y, z0, z1, diameter) + post(x1, y, z0, z1, diameter) + middle


def along_ir(start, end, diameter):
    """Cylinder on the IR LED's axis, by distance from the window."""
    x, y = p.PANEL_WINDOW
    tilt = Pos(x, y, 0) * Rot(45, 0, 0)
    return tilt * Pos(0, 0, start) * Cylinder(diameter / 2, end - start, align=ON_BASE)


def notch(wall=0.0):
    """Open space around the preamp's infrared window, grown by a wall thickness."""
    far = 60
    x, y = p.NOTCH_X - wall, p.NOTCH_Y - wall
    space = span(x, far, y, far, 0, far)
    for plane, edge, start, slope in (
        (Plane.XZ.offset(-y), x, p.NOTCH_LEFT_Z, p.NOTCH_LEFT_SLOPE),
        (Plane.YZ.offset(x), y, p.NOTCH_BOTTOM_Z, p.NOTCH_BOTTOM_SLOPE),
    ):
        # Keep the wall equally thick where it slopes.
        start -= wall * ((1 + slope**2) ** 0.5 - 1) / slope
        front = edge - slope * (p.DEPTH + 1 - start)
        outline = Polyline(
            (edge, start), (front, p.DEPTH + 1), (far, p.DEPTH + 1), (far, start), close=True
        )
        space += extrude(plane * make_face(outline), far if plane.z_dir.X > 0 else -far)
    return space


def make_body():
    body = outer(0, COVER_Z) - inside()
    body += slot(p.TUBE_INNER_D + 2 * p.TUBE_WALL, 0, p.TUBE_Z)

    for x, y in PINS:
        body += post(x, y, 0, p.BOARD_Z, p.PIN_SHOULDER_D)
    body += post(*PINS[0], 0, BOARD_BACK, p.PIN_D)
    right = p.BOARD_X + p.BOARD
    for x0, x1 in ((IN_X0, p.BOARD_X + p.SUPPORT), (right - p.SUPPORT, right)):
        body += span(x0, x1, p.BOARD_Y + 2.6, p.BOARD_Y + 3.9, 0, p.BOARD_Z)

    # IR LED sleeve, with a web below it for printing
    body += notch(p.NOTCH_WALL) & outer(0, COVER_Z)
    flange = p.IR_LED_TIP + p.IR_LED_LENGTH - p.IR_LED_FLANGE_Z
    sleeve = along_ir(p.IR_LED_TIP, flange, p.IR_LED_SLEEVE_D)
    box = sleeve.bounding_box()
    x = p.PANEL_WINDOW[0]
    web = span(x - 1, x + 1, box.min.Y, p.NOTCH_Y, 0, box.max.Z)
    web -= along_ir(0, 60, p.IR_LED_BORE_D)
    web -= Pos(x, p.PANEL_WINDOW[1], 0) * Rot(45, 0, 0) * Pos(0, 25, 0) * Box(9, 50, 120)
    web -= along_ir(flange, 60, 12)
    body += (sleeve + web) & inside(0)
    for x, y in p.SCREWS:
        body += post(x, y, 0, COVER_Z, p.SCREW_POST_D) & outer(0, COVER_Z)
        body -= post(x, y, COVER_Z - p.SCREW_HOLE_DEPTH, COVER_Z, p.SCREW_HOLE_D)

    body -= notch()
    body -= along_ir(p.IR_LED_TIP - 4, flange, p.IR_LED_BORE_D) & span(0, 60, 0, 25, p.WALL, 60)
    body -= slot(p.TUBE_INNER_D, 0, p.TUBE_Z)
    half = p.CABLE_WIDTH / 2
    body -= span(p.CABLE_X - half, p.CABLE_X + half, p.Y0, IN_Y0, COVER_Z - p.CABLE_Z, COVER_Z)
    return body


def make_cover():
    cover = outer(COVER_Z, p.DEPTH)
    # A lip along the top edge and one on the left locate the cover.
    z0, f, t = COVER_Z - p.LIP_Z, p.FIT, p.LIP_T
    cover += span(IN_X0 + f, 21, IN_Y1 - f - t, IN_Y1 - f, z0, COVER_Z)
    cover += span(IN_X0 + f, IN_X0 + f + t, p.BOARD_Y, IN_Y1 - f, z0, COVER_Z)
    # Press on the back of the board either side of the receiver's legs, with foam tape between.
    for x in p.PRESS_X:
        cover += span(x - 0.8, x + 0.8, SENSOR[1] - 5, SENSOR[1], BOARD_BACK + p.PRESS_GAP, COVER_Z)

    x, y = p.RECEIVER_AT
    half_x, half_y = p.RECEIVER_X / 2 + p.FIT, p.RECEIVER_Y / 2 + p.FIT
    rim = p.RECEIVER_RIM
    # Three-sided frame, open at the bottom for the legs
    frame = span(x - half_x - rim, x + half_x + rim, y - half_y, y + half_y + rim, 0, COVER_Z)
    frame -= span(x - half_x, x + half_x, y - half_y, y + half_y, 0, COVER_Z)
    cover += frame & span(0, 60, 0, 60, COVER_Z - p.RECEIVER_RIM_Z, COVER_Z)
    dome_y = y + p.RECEIVER_DOME_UP
    cover -= post(x, dome_y, COVER_Z, p.DEPTH, p.RECEIVER_HOLE_D)
    # Snap arms that hook behind the receiver
    back = COVER_Z - p.RECEIVER_Z - 0.1
    root = COVER_Z + p.CLIP_ROOT_Z
    y0, y1 = y - p.CLIP_WIDTH / 2, y + p.CLIP_WIDTH / 2
    for side in (-1, 1):
        near, far, tip, pocket_in, pocket_out = (
            x + side * d
            for d in (
                half_x,
                half_x + p.CLIP_T,
                half_x - p.FIT - p.CLIP_HOOK,
                half_x - p.CLIP_GAP_IN,
                half_x + max(rim, p.CLIP_T + p.CLIP_GAP),
            )
        )
        cover -= span(
            min(pocket_in, pocket_out),
            max(pocket_in, pocket_out),
            y0 - p.CLIP_GAP,
            y1 + p.CLIP_GAP,
            0,
            root,
        )
        cover += span(min(near, far), max(near, far), y0, y1, back - p.CLIP_HOOK_Z, root)
        hook = Polyline((near, back), (tip, back), (near, back - p.CLIP_HOOK_Z), close=True)
        cover += extrude(Plane.XZ.offset(-y0) * make_face(hook), -p.CLIP_WIDTH)

    # Stop against the upper part of the IR LED's base, clear of its legs
    reach = (p.IR_LED_TIP + p.IR_LED_LENGTH) * 0.5**0.5
    x, half = p.PANEL_WINDOW[0], p.IR_LED_STOP[0] / 2
    top = p.PANEL_WINDOW[1] - reach + p.IR_LED_STOP_UP
    bottom_z = reach + p.IR_LED_STOP_UP + p.IR_LED_STOP_GAP
    cover += span(x - half, x + half, top - p.IR_LED_STOP[1], top, bottom_z, COVER_Z)

    cover -= notch()
    for x, y in p.SCREWS:
        cover -= post(x, y, COVER_Z, p.DEPTH, p.SCREW_CLEARANCE_D)
    return cover


def make_parts():
    board = span(0, p.BOARD, 0, p.BOARD, 0, p.BOARD_T)
    board = fillet(board.edges().filter_by(Axis.Z), 2.54)
    for x, y in p.BOARD_HOLES:
        board -= post(x, y, 0, p.BOARD_T, p.BOARD_HOLE_D)
    # Parts fill the middle of the board; solder joints stick out along the bottom.
    board += span(1.4, p.BOARD - 1.4, 4.2, 15.4, -p.BOARD_PARTS_Z, 0)
    board += span(1.6, p.BOARD - 1.6, 0.6, 2.5, -1.5, p.BOARD_T + 2)

    end = p.IR_LED_TIP + p.IR_LED_LENGTH
    led = along_ir(p.IR_LED_TIP, end, p.IR_LED_D)
    led += along_ir(end - p.IR_LED_FLANGE_Z, end, p.IR_LED_FLANGE_D)

    x, y = p.RECEIVER_AT
    receiver = Pos(x, y, COVER_Z - p.RECEIVER_Z) * Box(
        p.RECEIVER_X, p.RECEIVER_Y, p.RECEIVER_Z, align=ON_BASE
    )
    dome_y = y + p.RECEIVER_DOME_UP
    receiver += post(x, dome_y, COVER_Z, COVER_Z + p.RECEIVER_DOME_Z, p.RECEIVER_DOME_D)
    bottom = y - p.RECEIVER_Y / 2
    legs = span(x - 3, x + 3, bottom - 8, bottom, COVER_Z - 2.6, COVER_Z - 1.6)
    return {
        "rgb_board": Pos(p.BOARD_X, p.BOARD_Y, p.BOARD_Z) * board,
        "ir_led": led,
        "receiver": receiver + legs,
    }


def remote(side, angle):
    """3 mm beam into the middle of the preamp's window, tilted to one side."""
    tilt = {"left": (0, -angle), "right": (0, angle), "above": (-angle, 0), "below": (angle, 0)}
    beam = Pos(0, 0, 1) * Cylinder(1.5, 60, align=ON_BASE)
    return Pos(*p.PANEL_WINDOW, 0) * Rot(*tilt[side], 0) * beam


def check(body, cover, parts):
    problems = []
    for name, shape in (("body", body), ("cover", cover)):
        if len(shape.solids()) != 1 or not shape.is_valid:
            problems.append(f"{name} is not one valid solid ({len(shape.solids())})")
    everything = {"body": body, "cover": cover, **parts}
    for (a, first), (b, second) in combinations(everything.items(), 2):
        volume = overlap(first, second)
        if volume > 0.01:
            problems.append(f"{a} overlaps {b} by {volume:.1f} mm3")

    # Light paths must be clear.
    (x, y), (lx, ly) = p.PANEL_WINDOW, p.PANEL_LED
    sx, sy = SENSOR
    rx, ry = p.RECEIVER_AT
    paths = {
        "IR LED to the window": along_ir(0, p.IR_LED_TIP, 2),
        "remote to the window": post(x, y, 0, 60, 4),
        **{
            f"remote from {side} to the window": remote(side, angle)
            for side, angle in p.REMOTE_ANGLES.items()
        },
        "remote to the receiver": post(rx, ry + p.RECEIVER_DOME_UP, COVER_Z, 60, 5),
        "input LED to the light tube": post(lx, ly, 0, p.TUBE_Z, 2),
        "sensor to the light tube": post(sx, sy, 0, p.BOARD_Z - p.BOARD_PARTS_Z, 2),
    }
    for name, path in paths.items():
        blocked = overlap(path, body) + overlap(path, cover)
        if blocked > 0.01:
            problems.append(f"{name} is blocked by {blocked:.1f} mm3")
    return problems


def main():
    body, cover, parts = make_body(), make_cover(), make_parts()
    problems = check(body, cover, parts)
    if problems:
        raise SystemExit("Not exported:\n- " + "\n- ".join(problems))
    BUILD.mkdir(exist_ok=True)
    for name, shape in {"pod-body": body, "pod-cover": Rot(180, 0, 0) * cover}.items():
        export_stl(shape, str(BUILD / f"{name}.stl"))
        export_step(shape, str(BUILD / f"{name}.step"))
    export_step(Compound([body, cover, *parts.values()]), str(BUILD / "pod-assembly.step"))
    size = Compound([body, cover]).bounding_box().size
    print(f"Pod {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm. Exported to {BUILD}")


if __name__ == "__main__":
    main()
