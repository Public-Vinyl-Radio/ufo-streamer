#!/usr/bin/env python3
"""Build the enclosure base, check it against placeholder parts, and export a test print."""

from itertools import combinations
from pathlib import Path

import params as p
from build123d import (
    Align,
    Axis,
    Box,
    Compound,
    Cylinder,
    Pos,
    Rot,
    export_step,
    export_stl,
    fillet,
)

BUILD = Path(__file__).parent / "build"
CORNER = (Align.MIN, Align.MIN, Align.MIN)
ON_BASE = (Align.CENTER, Align.CENTER, Align.MIN)

# Origin of the Pi's microSD/power corner
X0, Y0 = p.PI_SD_GAP, p.PI_POWER_GAP
INNER_X = X0 + p.PI_X + p.PI_USB_GAP
INNER_Y = Y0 + p.PI_Y + p.WIRE_GUTTER
BOARD_Z = p.STANDOFF_Z + p.PI_T  # top face of the Pi
HAT_TOP = BOARD_Z + p.HAT_GAP + p.HAT_T
INNER_Z = HAT_TOP + p.TERMINAL_Z + p.LID_CLEARANCE
PI_HOLES = [
    (X0 + p.PI_HOLE_INSET + dx, Y0 + p.PI_HOLE_INSET + dy)
    for dx in (0, p.PI_HOLE_SPACING_X)
    for dy in (0, p.PI_HOLE_SPACING_Y)
]


def span(x0, x1, y0, y1, z0, z1):
    """Box between two opposite corners."""
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=CORNER)


def post(x, y, z0, z1, diameter):
    return Pos(x, y, z0) * Cylinder(diameter / 2, z1 - z0, align=ON_BASE)


def make_base():
    block = span(-p.WALL, INNER_X + p.WALL, -p.WALL, INNER_Y + p.WALL, -p.FLOOR, INNER_Z)
    base = fillet(block.edges().filter_by(Axis.Z), p.CORNER_RADIUS)
    base -= span(0, INNER_X, 0, INNER_Y, 0, INNER_Z)

    seat = p.STANDOFF_Z - p.SCREW_SEAT_Z
    for x, y in PI_HOLES:
        # The wide foot merges into the walls it touches.
        foot = post(x, y, 0, p.STANDOFF_BASE_Z, p.STANDOFF_BASE_D)
        base += foot & span(0, INNER_X, 0, INNER_Y, 0, INNER_Z)
        base += post(x, y, 0, p.STANDOFF_Z, p.STANDOFF_D)
        base -= post(x, y, -p.FLOOR, seat, p.SCREW_HEAD_D)
        base -= post(x, y, seat + p.SCREW_MEMBRANE_Z, p.STANDOFF_Z, p.SCREW_CLEARANCE_D)

    for x, width, center_z, height in (
        (p.POWER_X, p.POWER_PLUG_X, p.POWER_CENTER_Z, p.POWER_PLUG_Z),
        (p.HDMI_X, p.HDMI_PLUG_X, p.HDMI_CENTER_Z, p.HDMI_PLUG_Z),
    ):
        base -= Pos(X0 + x, -p.WALL / 2, BOARD_Z + center_z) * Box(width, p.WALL, height)

    # Both USB pairs share an opening: a rib between them would block wide plugs.
    ethernet = p.ETHERNET_WIDTH / 2 + p.PORT_FIT
    usb = p.USB_WIDTH / 2 + p.PORT_FIT
    for y0, y1, height in (
        (p.ETHERNET_Y - ethernet, p.ETHERNET_Y + ethernet, p.ETHERNET_Z),
        (p.USB_Y[0] - usb, p.USB_Y[1] + usb, p.USB_Z),
    ):
        base -= span(
            INNER_X,
            INNER_X + p.WALL,
            Y0 + y0,
            Y0 + y1,
            BOARD_Z - p.PORT_FIT,
            BOARD_Z + height + p.PORT_FIT,
        )

    sd_y, sd_z = Y0 + p.SD_Y, p.STANDOFF_Z - p.SD_Z
    base -= Pos(-p.WALL / 2, sd_y, sd_z) * Box(p.WALL, p.SD_SLOT_Y, p.SD_SLOT_Z)
    scoop = Rot(0, 90, 0) * Cylinder(p.SD_SCOOP_D / 2, p.SD_SCOOP_DEPTH)
    scoop &= Box(p.SD_SCOOP_DEPTH, p.SD_SCOOP_D, p.SD_SCOOP_Z)
    base -= Pos(-p.WALL + p.SD_SCOOP_DEPTH / 2, sd_y, sd_z) * scoop
    return base


def make_parts():
    """Simple stand-ins for the space each component needs."""
    pi = span(0, p.PI_X, 0, p.PI_Y, 0, p.PI_T)
    pi = fillet(pi.edges().filter_by(Axis.Z), p.PI_CORNER_RADIUS)
    for x, out, (width, depth, height) in (
        (p.POWER_X, p.POWER_OUT, p.POWER_SHELL),
        (p.HDMI_X, p.HDMI_OUT, p.HDMI_SHELL),
        (p.AUDIO_X, p.AUDIO_OUT, p.AUDIO_SHELL),
    ):
        pi += span(x - width / 2, x + width / 2, -out, depth - out, p.PI_T, p.PI_T + height)
    edge = p.PI_X + p.USB_OUT
    for y, width, depth, height in (
        (p.ETHERNET_Y, p.ETHERNET_WIDTH, p.ETHERNET_DEPTH, p.ETHERNET_Z),
        *((y, p.USB_WIDTH, p.CONNECTOR_DEPTH, p.USB_Z) for y in p.USB_Y),
    ):
        pi += span(edge - depth, edge, y - width / 2, y + width / 2, p.PI_T, p.PI_T + height)
    pi_place = Pos(X0, Y0, p.STANDOFF_Z)

    card = span(-p.SD_OUT, 12.5, p.SD_Y - 5.5, p.SD_Y + 5.5, -p.SD_Z - 0.5, -p.SD_Z + 0.5)

    hat = span(0, p.HAT_X, 0, p.HAT_Y, 0, p.HAT_T)
    hat = fillet(hat.edges().filter_by(Axis.Z), p.HAT_INSET_X)
    for y0, y1 in p.TERMINAL_Y:
        x1 = p.TERMINAL_X + p.TERMINAL_WIDTH
        hat += span(p.TERMINAL_X, x1, y0, y1, p.HAT_T, p.HAT_T + p.TERMINAL_Z)
    hat_place = Pos(
        X0 + p.PI_HOLE_INSET - p.HAT_INSET_X,
        Y0 + p.PI_HOLE_INSET - p.HAT_INSET_Y,
        BOARD_Z + p.HAT_GAP,
    )

    # Plug bodies run from outside the case up to the connectors.
    plugs = []
    for x, out, width, center_z, height in (
        (p.POWER_X, p.POWER_OUT, p.POWER_PLUG_X, p.POWER_CENTER_Z, p.POWER_PLUG_Z),
        (p.HDMI_X, p.HDMI_OUT, p.HDMI_PLUG_X, p.HDMI_CENTER_Z, p.HDMI_PLUG_Z),
    ):
        z = BOARD_Z + center_z
        plugs.append(
            span(
                X0 + x - width / 2,
                X0 + x + width / 2,
                -25,
                Y0 - out,
                z - height / 2,
                z + height / 2,
            )
        )
    return {
        "pi": pi_place * pi,
        "sd_card": pi_place * card,
        "hat": hat_place * hat,
        "power_plug": plugs[0],
        "hdmi_plug": plugs[1],
    }


def overlap(a, b):
    common = a & b
    if common is None:
        return 0.0
    if hasattr(common, "volume"):
        return common.volume
    return sum(shape.volume for shape in common)


def check(base, parts):
    problems = []
    if len(base.solids()) != 1 or not base.is_valid:
        problems.append("base is not one valid solid")
    for gap, out, side in (
        (p.PI_POWER_GAP, max(p.POWER_OUT, p.HDMI_OUT, p.AUDIO_OUT), "power"),
        (p.PI_USB_GAP, p.USB_OUT, "USB"),
    ):
        if gap <= out:
            problems.append(f"the Pi cannot be lowered past the {side} wall")
    thread = p.SCREW_LENGTH - p.SCREW_SEAT_Z - p.PI_T
    if not 2.5 <= thread <= p.HAT_THREAD_MAX:
        problems.append(f"screws reach {thread:.1f} mm into the HAT standoffs")
    everything = {"base": base, **parts}
    for (a, first), (b, second) in combinations(everything.items(), 2):
        volume = overlap(first, second)
        if volume > 0.01:
            problems.append(f"{a} overlaps {b} by {volume:.1f} mm3")
    return problems


def main():
    base, parts = make_base(), make_parts()
    problems = check(base, parts)
    if problems:
        raise SystemExit("Not exported:\n- " + "\n- ".join(problems))

    # Cut from the real base, so it proves the real dimensions.
    fit_pi = base & span(-p.WALL, INNER_X + p.WALL, -p.WALL, Y0 + p.PI_Y + 1.5, -p.FLOOR, p.FIT_Z)
    BUILD.mkdir(exist_ok=True)
    export_stl(fit_pi, str(BUILD / "fit-pi.stl"))
    export_step(fit_pi, str(BUILD / "fit-pi.step"))
    export_step(Compound([base, *parts.values()]), str(BUILD / "assembly.step"))

    size, fit = base.bounding_box().size, fit_pi.bounding_box().size
    print(f"Base {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm, without a lid")
    print(f"Test print {fit.X:.1f} x {fit.Y:.1f} x {fit.Z:.1f} mm, {len(fit_pi.solids())} solid")
    print(f"Exported to {BUILD}")


if __name__ == "__main__":
    main()
