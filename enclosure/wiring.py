# /// script
# requires-python = ">=3.11"
# dependencies = ["matplotlib>=3.9"]
# ///
"""Draw the wiring diagram. Run `uv run wiring.py` to write wiring.pdf."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

RED, BLACK, BLUE, GREEN, ORANGE, PURPLE, YELLOW = (
    "#c62828",
    "#222222",
    "#1565c0",
    "#2e7d32",
    "#e07b00",
    "#7b1fa2",
    "#a68a00",
)


def page(title, subtitle):
    fig, ax = plt.subplots(figsize=(11, 8.5))
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set(xlim=(0, 11), ylim=(0, 8.5))
    ax.axis("off")
    ax.text(0.4, 8.08, title, size=17, weight="bold", va="center")
    ax.text(0.4, 7.75, subtitle, size=9.5, color="#555555", va="center")
    return fig, ax


def box(ax, x0, y0, x1, y1, title, fill="#f4f6f8", dashed=False):
    ax.add_patch(
        FancyBboxPatch(
            (x0, y0),
            x1 - x0,
            y1 - y0,
            boxstyle="round,pad=0,rounding_size=0.08",
            fc=fill,
            ec="#666666",
            lw=1.2,
            ls="--" if dashed else "-",
            zorder=1 if dashed else 3,
        )
    )
    ax.text(
        (x0 + x1) / 2, y1 - 0.17, title, size=9.5, weight="bold", ha="center", va="center", zorder=5
    )


def wire(ax, color, *points):
    xs, ys = zip(*points, strict=True)
    ax.plot(xs, ys, color=color, lw=2.2, solid_capstyle="round", zorder=2)


def joint(ax, color, x, y):
    ax.add_patch(Circle((x, y), 0.06, color=color, zorder=4))


def pin(ax, x, y, label, side):
    """Connection point on a box edge, labelled inside the box."""
    ax.add_patch(Circle((x, y), 0.05, fc="white", ec="#333333", zorder=6))
    inward = 0.12 if side == "left" else -0.12
    ax.text(x + inward, y, label, size=8.5, va="center", ha=side, zorder=6)


def resistor(ax, x, y, label):
    ax.add_patch(Rectangle((x - 0.25, y - 0.09), 0.5, 0.18, fc="#f1dfb8", ec="#555555", zorder=4))
    ax.text(x, y + 0.2, label, size=8.5, ha="center", va="center", zorder=5)


def overview():
    fig, ax = page(
        "Streamer wiring",
        "Connections only, not to scale. A dot marks a join; "
        "lines that cross without a dot do not touch.",
    )
    box(ax, 0.3, 1.45, 6.5, 7.45, "Main case", "#fbfbfb", dashed=True)
    box(ax, 7.1, 1.45, 10.75, 7.45, "Sensor pod on the preamp", "#fbfbfb", dashed=True)

    box(ax, 4.05, 1.75, 5.45, 7.05, "HAT terminals", "#e8f0fb")
    box(ax, 9.0, 4.7, 10.55, 7.05, "TCS34725", "#efe6f5")
    box(ax, 9.0, 2.95, 10.55, 4.45, "VS1838B", "#e9e9e9")
    box(ax, 9.0, 1.6, 10.55, 2.7, "IR LED", "#e6f1fb")
    box(ax, 2.35, 4.2, 3.35, 5.85, "PC817", "#e9e9e9")
    box(ax, 0.45, 4.2, 1.35, 5.85, "Jack", "#e9e9e9")

    wires = (
        (6.6, RED, "3.3V", "VIN"),
        (6.2, BLACK, "GND", "GND"),
        (5.4, BLUE, "SDA (IO2)", "SDA"),
        (5.0, GREEN, "SCL (IO3)", "SCL"),
        (4.05, YELLOW, "IO17", "OUT"),
        (2.3, ORANGE, "IO18", "Long leg (+)"),
    )
    for y, color, terminal, label in wires:
        wire(ax, color, (5.45, y), (9.0, y))
        pin(ax, 5.45, y, terminal, "right")
        pin(ax, 9.0, y, label, "left")
    resistor(ax, 5.95, 2.3, "220 Ω")

    # Supply and ground branch inside the pod.
    wire(ax, RED, (7.7, 6.6), (7.7, 3.25), (9.0, 3.25))
    joint(ax, RED, 7.7, 6.6)
    pin(ax, 9.0, 3.25, "VCC", "left")
    wire(ax, BLACK, (8.3, 6.2), (8.3, 1.9), (9.0, 1.9))
    joint(ax, BLACK, 8.3, 6.2)
    for y, label in ((5.8, "LED (light off)"), (3.65, "GND")):
        wire(ax, BLACK, (8.3, y), (9.0, y))
        joint(ax, BLACK, 8.3, y)
        pin(ax, 9.0, y, label, "left")
    pin(ax, 9.0, 1.9, "Short leg (−)", "left")
    ax.text(6.8, 6.95, "6-wire\ncable", size=8.5, ha="center", va="center")

    # Trigger
    for y, color, left, chip_left, chip_right, terminal in (
        (5.35, RED, "Tip", "1", "4", "IO23"),
        (4.55, BLACK, "Sleeve", "2", "3", "GND"),
    ):
        wire(ax, color, (1.35, y), (2.35, y))
        wire(ax, PURPLE if terminal == "IO23" else BLACK, (3.35, y), (4.05, y))
        pin(ax, 1.35, y, left, "right")
        pin(ax, 2.35, y, chip_left, "left")
        pin(ax, 3.35, y, chip_right, "right")
        pin(ax, 4.05, y, terminal, "left")
    resistor(ax, 1.85, 5.35, "2.2 kΩ")
    ax.plot([2.85, 2.85], [4.3, 5.55], color="#888888", lw=1, ls=":", zorder=5)
    ax.text(0.45, 6.1, "12 V trigger input, 3.5 mm mono", size=9.5, weight="bold", va="center")
    ax.text(
        0.45,
        3.95,
        "Keep the jack side and the Pi side separate:\n"
        "do not join the sleeve to the Pi's ground.\n\n"
        "Leave the jack's third (switch) pin unconnected.\n\n"
        "Any GND terminal on the HAT will do. Use\na 3.3V terminal for the pod, never 5V.",
        size=8.5,
        va="top",
        linespacing=1.35,
    )
    ax.text(
        0.4,
        1.2,
        "Before powering on\n"
        "•  Check the VS1838B's pin order against its seller's drawing. "
        "It varies, and reversed power can destroy it.\n"
        "•  Measure the trigger: about +12 V on the tip. "
        "If it reads negative, swap the two jack wires.\n"
        "•  GPIO17 must be free. If an older relay board is connected to it, "
        "remove that wire and stop its service first.",
        size=8.8,
        va="top",
        linespacing=1.5,
    )
    return fig


def details():
    fig, ax = page(
        "Trigger board and part pinouts",
        "ElectroCookie mini board, seen from the top (parts side). Solder on the bottom.",
    )
    pitch = 0.315
    left, top = 1.45, 6.75
    columns = {c: left + i * pitch for i, c in enumerate("ABCDE")}
    columns |= {c: left + (7 + i) * pitch for i, c in enumerate("FGHIJ")}

    def hole(name):
        return columns[name[0]], top - (int(name[1:]) - 1) * pitch

    ax.add_patch(
        FancyBboxPatch(
            (left - 0.5, hole("A17")[1] - 0.4),
            11 * pitch + 1.0,
            16 * pitch + 0.85,
            boxstyle="round,pad=0,rounding_size=0.15",
            fc="#dfe9f5",
            ec="#1f4e79",
            lw=1.4,
        )
    )
    for c, x in columns.items():
        ax.text(x, top + 0.27, c, size=8, ha="center", va="center", color="#1f4e79")
    row_style = {
        "ha": "center",
        "va": "center",
        "color": "#1f4e79",
        "zorder": 6,
        "bbox": {"fc": "#dfe9f5", "ec": "none", "pad": 1},
    }
    for row in range(1, 18):
        y = hole(f"A{row}")[1]
        for a, b in ("AE", "FJ"):
            ax.plot([columns[a], columns[b]], [y, y], color="#d9c98a", lw=5, zorder=1)
        ax.text(left - 0.3, y, row, size=7, **row_style)
        for x in columns.values():
            ax.add_patch(Circle((x, y), 0.055, fc="white", ec="#8a7a3a", lw=0.7, zorder=2))
    middle = (columns["E"] + columns["F"]) / 2
    for row in (1, 17):
        ax.add_patch(
            Circle((middle, hole(f"A{row}")[1]), 0.19, fc="white", ec="#b59a2e", lw=3, zorder=2)
        )

    # Parts
    (ex, y4), (fx, y5) = hole("E4"), hole("F5")
    ax.add_patch(
        Rectangle((ex + 0.1, y5 - 0.13), fx - ex - 0.2, y4 - y5 + 0.26, fc="#333333", zorder=4)
    )
    ax.text(
        middle, (y4 + y5) / 2, "PC817", size=8, color="white", ha="center", va="center", zorder=5
    )
    ax.add_patch(Circle((ex + 0.18, y4 + 0.04), 0.035, color="white", zorder=5))
    for name in ("E4", "E5", "F4", "F5"):
        ax.add_patch(Circle(hole(name), 0.075, color="#333333", zorder=4))
    (cx, c1), (_, c4) = hole("C1"), hole("C4")
    ax.plot([cx, cx], [c1, c4], color="#777777", lw=2, zorder=3)
    ax.add_patch(
        Rectangle(
            (cx - 0.09, (c1 + c4) / 2 - 0.27), 0.18, 0.54, fc="#f1dfb8", ec="#555555", zorder=4
        )
    )
    for name in ("C1", "C4"):
        ax.add_patch(Circle(hole(name), 0.075, color="#777777", zorder=4))
    for name, color, edge in (
        ("A1", RED, 0.85),
        ("A5", BLACK, 0.85),
        ("J4", PURPLE, 5.3),
        ("J5", BLACK, 5.3),
    ):
        x, y = hole(name)
        wire(ax, color, (x, y), (edge, y))
        ax.add_patch(Circle((x, y), 0.075, color=color, zorder=4))
    ax.text(5.37, hole("J4")[1], "to IO23", size=9, va="center", color=PURPLE)
    ax.text(5.37, hole("J5")[1], "to HAT GND", size=9, va="center")
    ax.text(0.79, hole("A1")[1], "tip", size=9, color=RED, va="center", ha="right")
    ax.text(0.79, hole("A5")[1], "sleeve", size=9, va="center", ha="right")

    # Table
    x0, y = 6.6, 7.1
    ax.text(x0, y, "Trigger board", size=11, weight="bold")
    rows = (
        ("PC817 pin 1 (dot)", "E4"),
        ("PC817 pin 2", "E5"),
        ("PC817 pin 3", "F5"),
        ("PC817 pin 4", "F4"),
        ("2.2 kΩ resistor", "C1 to C4"),
        ("Jack tip (+12 V)", "A1"),
        ("Jack sleeve", "A5"),
        ("Wire to IO23", "J4"),
        ("Wire to HAT GND", "J5"),
    )
    for i, (part, where) in enumerate(rows):
        row_y = y - 0.3 - i * 0.25
        ax.text(x0, row_y, part, size=9.2, va="center")
        ax.text(x0 + 2.3, row_y, where, size=9.2, va="center", weight="bold")
        ax.plot([x0, 10.5], [row_y - 0.125] * 2, color="#dddddd", lw=0.7)

    # Receiver, dome towards the reader
    ax.text(6.6, 4.25, "VS1838B, dome facing you", size=10, weight="bold")
    ax.add_patch(Rectangle((6.95, 3.05), 0.95, 0.95, fc="#333333", zorder=3))
    ax.add_patch(
        FancyBboxPatch(
            (7.18, 3.3),
            0.49,
            0.45,
            boxstyle="round,pad=0,rounding_size=0.2",
            fc="#555555",
            ec="#999999",
            zorder=4,
        )
    )
    for x, label, color in ((7.1, "OUT", YELLOW), (7.425, "GND", BLACK), (7.75, "VCC", RED)):
        ax.plot([x, x], [2.6, 3.05], color="#999999", lw=3)
        ax.text(x, 2.47, label, size=7.5, ha="center", va="center", color=color, weight="bold")
    ax.text(6.6, 2.25, "Usual order. Check yours.", size=8.5, va="center")

    # LED
    ax.text(9.1, 4.25, "IR LED", size=10, weight="bold")
    ax.add_patch(
        FancyBboxPatch(
            (9.3, 3.35),
            0.5,
            0.65,
            boxstyle="round,pad=0,rounding_size=0.22",
            fc="#cfe4f7",
            ec="#5b86ad",
        )
    )
    ax.add_patch(Rectangle((9.25, 3.25), 0.58, 0.15, fc="#cfe4f7", ec="#5b86ad"))
    ax.plot([9.43, 9.43], [2.6, 3.25], color="#999999", lw=3)
    ax.plot([9.67, 9.67], [2.8, 3.25], color="#999999", lw=3)
    ax.text(
        9.36,
        2.45,
        "long +\nto 220 Ω",
        size=7.5,
        ha="right",
        va="bottom",
        color=ORANGE,
        weight="bold",
    )
    ax.text(9.76, 2.65, "short −\nto GND", size=7.5, va="bottom", weight="bold")

    ax.text(
        6.6,
        1.9,
        "•  Flipped over, left and right swap. Go by the letters.\n"
        "•  Do not let solder bridge rows 4 and 5.\n"
        "•  Keep wires off the two large plated holes.\n"
        "•  Put the 220 Ω resistor in the IO18 wire, at the HAT end.\n"
        "•  Cover every bare joint in the pod with heat shrink.",
        size=8.8,
        va="top",
        linespacing=1.55,
    )
    return fig


if __name__ == "__main__":
    output = Path(__file__).parent / "wiring.pdf"
    with PdfPages(output, metadata={"Title": "Streamer wiring", "CreationDate": None}) as pdf:
        for figure in (overview(), details()):
            pdf.savefig(figure)
    print(f"Wrote {output}")
