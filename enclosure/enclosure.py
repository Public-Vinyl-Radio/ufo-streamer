#!/usr/bin/env python3
"""Build the enclosure, check it against placeholder parts, and export the prints."""

from itertools import combinations
from pathlib import Path

import params as p
from build123d import (
    Align,
    Axis,
    Box,
    Compound,
    Cone,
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
LID_POSTS = [
    (x, INNER_Y - p.LID_POST_D / 2) for x in (p.LID_POST_D / 2, INNER_X - p.LID_POST_D / 2)
]
PCB_Y = INNER_Y - p.PCB_BACK - p.PCB_T  # face with the parts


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

    base += make_rails()
    for x, y in LID_POSTS:
        top = INNER_Z - p.LID_PAD_Z
        base += post(x, y, 0, top, p.LID_POST_D)
        base -= post(x, y, top - p.LID_PILOT_DEPTH, top, p.LID_PILOT_D)
    hook_top = INNER_Z - p.HOOK_DROP
    for x in p.HOOK_X:
        half = p.HOOK_WIDTH / 2 + p.LID_FIT
        depth = p.HOOK_OUT + p.LID_FIT
        base -= span(x - half, x + half, -depth, 0, hook_top - p.HOOK_Z - 2 * p.LID_FIT, hook_top)

    jack = Rot(90, 0, 0) * Cylinder(p.JACK_HOLE_D / 2, p.WALL)
    base -= Pos(p.JACK_X, INNER_Y + p.WALL / 2, p.JACK_Z) * jack
    recess = Rot(90, 0, 0) * Cylinder(p.JACK_RECESS_D / 2, p.JACK_RECESS_Z)
    base -= Pos(p.JACK_X, INNER_Y + p.WALL - p.JACK_RECESS_Z / 2, p.JACK_Z) * recess
    half = p.CABLE_WIDTH / 2
    base -= span(
        p.JACK_X - half,
        p.JACK_X + half,
        INNER_Y,
        INNER_Y + p.WALL,
        INNER_Z - p.CABLE_WIDTH,
        INNER_Z,
    )
    return base - make_vents()


def make_rails():
    """Two grooves that hold the short edges of the trigger board."""
    y0 = PCB_Y - p.PCB_FIT / 2 - p.RAIL_WALL
    left, right = p.PCB_START_X, p.PCB_START_X + p.PCB_X
    rails = None
    for x0, x1 in (
        (left - p.PCB_FIT - p.RAIL_WALL, left + p.PCB_EDGE),
        (right - p.PCB_EDGE, right + p.PCB_FIT + p.RAIL_WALL),
    ):
        rail = span(x0, x1, y0, INNER_Y, 0, p.RAIL_Z)
        rails = rail if rails is None else rails + rail
    fit = p.PCB_FIT / 2
    return rails - span(
        left - p.PCB_FIT,
        right + p.PCB_FIT,
        PCB_Y - fit,
        PCB_Y + p.PCB_T + fit,
        0,
        p.RAIL_Z,
    )


def make_vents():
    half = p.VENT_WIDTH / 2
    vents = []
    for i in range(10):  # microSD side, above the card slot
        y = 10 + i * p.VENT_PITCH
        vents.append(span(-p.WALL, 0, y - half, y + half, 11, 31))
    for i in range(12):  # power side, above the plugs
        x = 10 + i * p.VENT_PITCH
        vents.append(span(x - half, x + half, -p.WALL, 0, 20, 31))
    for y in (62.5, 68.5):  # USB side, past the ports
        vents.append(span(INNER_X, INNER_X + p.WALL, y - half, y + half, 8, 31))
    return Compound(vents)


def make_lid():
    lid = span(-p.WALL, INNER_X + p.WALL, -p.WALL, INNER_Y + p.WALL, INNER_Z, INNER_Z + p.LID)
    lid = fillet(lid.edges().filter_by(Axis.Z), p.CORNER_RADIUS)
    top = INNER_Z + p.LID
    for x, y in LID_POSTS:
        # The gap to the wall lets the lid slide its hooks into place.
        half = p.LID_POST_D / 2
        gap = p.HOOK_OUT + 2 * p.LID_FIT
        side = p.LID_FIT
        x0, x1 = max(x - half, side), min(x + half, INNER_X - side)
        lid += span(x0, x1, y - half, INNER_Y - gap, INNER_Z - p.LID_PAD_Z, INNER_Z)
        seat = top - p.LID_HEAD_Z
        lid -= post(x, y, seat, top, p.LID_HEAD_D)
        lid -= post(x, y, INNER_Z - p.LID_PAD_Z, seat - p.SCREW_MEMBRANE_Z, p.LID_CLEARANCE_D)
    hook_top = INNER_Z - p.HOOK_DROP - p.LID_FIT
    for x in p.HOOK_X:
        x0, x1 = x - p.HOOK_WIDTH / 2, x + p.HOOK_WIDTH / 2
        lid += span(x0, x1, p.LID_FIT, p.LID_FIT + p.HOOK_STEM, hook_top - p.HOOK_Z, INNER_Z)
        lid += span(x0, x1, -p.HOOK_OUT, p.LID_FIT, hook_top - p.HOOK_Z, hook_top)
    return lid


def make_spacer():
    """Standoff between the Pi and the HAT, threaded by the screws at both ends."""
    spacer = post(0, 0, 0, p.HAT_GAP, p.SPACER_D)
    spacer -= post(0, 0, 0, p.HAT_GAP, p.SPACER_PILOT_D)
    small, wide = p.SPACER_PILOT_D / 2, p.SPACER_PILOT_D / 2 + p.SPACER_LEAD
    spacer -= Cone(wide, small, p.SPACER_LEAD, align=ON_BASE)
    return spacer - Pos(0, 0, p.HAT_GAP - p.SPACER_LEAD) * Cone(
        small, wide, p.SPACER_LEAD, align=ON_BASE
    )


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
    header_x = p.PI_HOLE_INSET + p.PI_HOLE_SPACING_X / 2
    header_y = p.PI_HOLE_INSET + p.PI_HOLE_SPACING_Y
    pi += Pos(header_x, header_y, p.PI_T) * Box(p.GPIO_X, p.GPIO_Y, p.GPIO_Z, align=ON_BASE)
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

    left = p.PCB_START_X
    pcb = span(left, left + p.PCB_X, PCB_Y, PCB_Y + p.PCB_T, 0, p.PCB_Z)
    # Parts and solder joints stay off the outer 3 mm at each end.
    pcb += span(left + 3, left + p.PCB_X - 3, PCB_Y - p.PCB_PARTS, PCB_Y, 3, p.PCB_Z - 3)
    jack = Rot(90, 0, 0) * Cylinder(p.JACK_BODY_D / 2, p.JACK_DEPTH)
    return {
        "standoffs": Compound([Pos(x, y, BOARD_Z) * make_spacer() for x, y in PI_HOLES]),
        "trigger_board": pcb,
        "jack": Pos(p.JACK_X, INNER_Y - p.JACK_DEPTH / 2, p.JACK_Z) * jack,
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


def check(base, lid, parts):
    problems = []
    if len(base.solids()) != 1 or not base.is_valid:
        problems.append("base is not one valid solid")
    if len(lid.solids()) != 1 or not lid.is_valid:
        problems.append("lid is not one valid solid")
    # The lid goes straight down, offset from the hooks, then slides under the wall.
    slide = p.HOOK_OUT + p.LID_FIT
    for dy, dz in ((slide, 6), (slide, 3), (slide, 0), (slide / 2, 0)):
        moved = Pos(0, dy, dz) * lid
        for name, part in {"base": base, **parts}.items():
            if (volume := overlap(moved, part)) > 0.01:
                problems.append(f"closing the lid ({dy:.1f}, {dz}) hits {name}: {volume:.1f} mm3")
    for gap, out, side in (
        (p.PI_POWER_GAP, max(p.POWER_OUT, p.HDMI_OUT, p.AUDIO_OUT), "power"),
        (p.PI_USB_GAP, p.USB_OUT, "USB"),
    ):
        if gap <= out:
            problems.append(f"the Pi cannot be lowered past the {side} wall")
    thread = p.SCREW_LENGTH - p.SCREW_SEAT_Z - p.PI_T
    if not 2.5 <= thread <= p.HAT_THREAD_MAX:
        problems.append(f"screws reach {thread:.1f} mm into the HAT standoffs")
    if thread + p.SCREW_LENGTH - p.HAT_T > p.HAT_GAP - 1:
        problems.append("the screws from above and below would meet in the standoffs")
    everything = {"base": base, "lid": lid, **parts}
    for (a, first), (b, second) in combinations(everything.items(), 2):
        volume = overlap(first, second)
        if volume > 0.01:
            problems.append(f"{a} overlaps {b} by {volume:.1f} mm3")
    return problems


def main():
    base, lid, parts = make_base(), make_lid(), make_parts()
    problems = check(base, lid, parts)
    if problems:
        raise SystemExit("Not exported:\n- " + "\n- ".join(problems))

    # Cut from the real base, so it proves the real dimensions.
    fit_pi = base & span(-p.WALL, INNER_X + p.WALL, -p.WALL, Y0 + p.PI_Y + 1.5, -p.FLOOR, p.FIT_Z)
    fit_back = base & span(
        -p.WALL,
        INNER_X + p.WALL,
        INNER_Y - p.FIT_BACK_Y,
        INNER_Y + p.WALL,
        -p.FLOOR,
        INNER_Z,
    )
    BUILD.mkdir(exist_ok=True)
    export_stl(base, str(BUILD / "base.stl"))
    export_stl(Rot(180, 0, 0) * lid, str(BUILD / "lid.stl"))
    export_stl(fit_back, str(BUILD / "fit-back.stl"))
    spacers = [Pos(12 * (i % 3), 12 * (i // 3), 0) * make_spacer() for i in range(p.SPACER_COUNT)]
    export_stl(Compound(spacers), str(BUILD / "standoffs.stl"))
    export_stl(fit_pi, str(BUILD / "fit-pi.stl"))
    export_step(fit_pi, str(BUILD / "fit-pi.step"))
    export_step(Compound([base, lid, *parts.values()]), str(BUILD / "assembly.step"))

    case = Compound([base, lid])
    for name, shape in (("Case", case), ("fit-pi", fit_pi), ("fit-back", fit_back)):
        size = shape.bounding_box().size
        print(f"{name}: {size.X:.1f} x {size.Y:.1f} x {size.Z:.1f} mm, {len(shape.solids())} solid")
    print(f"Exported to {BUILD}")


if __name__ == "__main__":
    main()
