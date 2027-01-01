"""Every enclosure dimension, in millimetres.

Coordinates: looking down into the open case, x runs left to right from the microSD
edge to the USB edge, and y runs from the power edge to the GPIO edge. z=0 is the
inside floor.

MEASURE marks an estimate. Replace it with a caliper reading before a full print.
"""

# Case
WALL = 2.4
FLOOR = 2.4
CORNER_RADIUS = 3.0

# Raspberry Pi 3 Model B, from the published board drawing
PI_X, PI_Y = 85.0, 56.0
PI_T = 1.4  # MEASURE
PI_CORNER_RADIUS = 3.0
PI_HOLE_INSET = 3.5
PI_HOLE_SPACING_X, PI_HOLE_SPACING_Y = 58.0, 49.0

# Gaps from the board to the walls. On the two connector sides the gap is wider than the
# connectors' overhang, so the board can be lowered straight in.
PI_SD_GAP = 0.5
PI_POWER_GAP = 2.6
PI_USB_GAP = 2.6
WIRE_GUTTER = 20.0  # GPIO side: terminal wires, trigger board and jack

# Connector centres along each edge, and how far they stick out past the board
POWER_X, POWER_OUT = 10.6, 1.1
HDMI_X, HDMI_OUT = 32.0, 1.3
AUDIO_X, AUDIO_OUT = 53.5, 2.3
ETHERNET_Y, USB_Y = 10.25, (29.0, 47.0)
USB_OUT = 2.1  # Ethernet sticks out the same amount
ETHERNET_WIDTH, ETHERNET_Z = 15.9, 13.5
USB_WIDTH, USB_Z = 15.0, 16.0  # width over the flared lip
CONNECTOR_DEPTH = 17.5  # USB, from the outer face inward
ETHERNET_DEPTH = 21.5
POWER_SHELL = (8.0, 5.6, 3.0)  # connector body: x, y, z
HDMI_SHELL = (15.0, 11.9, 6.5)
AUDIO_SHELL = (7.0, 14.6, 6.0)

# Wall openings. Power and HDMI are sized for the plug body, not the connector.
POWER_PLUG_X, POWER_PLUG_Z = 13.0, 8.5  # MEASURE plug
POWER_CENTER_Z = 1.5  # above the board
HDMI_PLUG_X, HDMI_PLUG_Z = 22.5, 12.0  # MEASURE plug
HDMI_CENTER_Z = 3.25
PORT_FIT = 0.6  # clearance on each side of the USB and Ethernet connectors

# microSD card, under the board
SD_Y = 28.5  # MEASURE card centre, from the power edge
SD_Z = 1.0  # MEASURE card centre below the underside of the board
SD_OUT = 2.5  # MEASURE overhang past the board
SD_SLOT_Y, SD_SLOT_Z = 15.0, 3.0
SD_SCOOP_D, SD_SCOOP_DEPTH, SD_SCOOP_Z = 20.0, 1.4, 6.0

# Mounting. M2x8 screws go up through the floor and the Pi into printed standoffs, and
# more go down through the HAT. To use the HAT's own M2.5 standoffs instead, set 2.9
# clearance and a 5.6 head hole.
STANDOFF_Z = 5.0
STANDOFF_D = 6.0  # contact area marked on the Pi
STANDOFF_BASE_D, STANDOFF_BASE_Z = 9.0, 3.0  # wider below, around the screw head
SCREW_CLEARANCE_D = 2.4
SCREW_HEAD_D = 4.8
SCREW_SEAT_Z = 3.0  # plastic between the screw head and the Pi
SCREW_MEMBRANE_Z = 0.2  # closes the hole so the seat prints cleanly; the screw breaks through
SCREW_LENGTH = 8.0
HAT_THREAD_MAX = 5.0  # thread available from below
SPACER_D = 6.0  # printed standoff; the Pi keeps this area clear
SPACER_PILOT_D = 1.8  # M2 screws cut their own thread
SPACER_LEAD = 0.4  # wider mouth that guides the screw
SPACER_COUNT = 6  # two spares
GPIO_X, GPIO_Y, GPIO_Z = 50.8, 5.1, 8.5  # header on the Pi, centred between its holes

# Freenove FNK0080 breakout HAT, from its published drawing unless marked
HAT_X, HAT_Y = 62.9, 55.4
HAT_T = 1.6  # MEASURE
HAT_GAP = 12.0  # length of the standoffs
HAT_INSET_X, HAT_INSET_Y = 2.45, 2.55  # board corner to the hole nearest the power edge
TERMINAL_X, TERMINAL_WIDTH = 5.6, 51.7  # from the HAT edge
TERMINAL_Y = ((5.2, 11.9), (42.2, 49.0))  # from the HAT edge nearest the power edge
TERMINAL_Z = 10.0  # MEASURE above the HAT
LID_CLEARANCE = 8.5  # above the terminals, for wires; also fits the upright trigger board

# Trigger board: ElectroCookie mini, upright on its long edge, dropped in from the top
PCB_X, PCB_Z = 50.8, 38.1
PCB_T = 1.6
PCB_START_X = 10.0
PCB_BACK = 3.0  # room for solder joints between the board and the wall
PCB_PARTS = 5.0  # MEASURE tallest part, on the side facing the Pi
PCB_EDGE = 2.0  # board edge held inside each rail
PCB_FIT = 0.3
RAIL_WALL, RAIL_Z = 1.6, 30.0

# 3.5 mm trigger jack and sensor pod cable, both through the GPIO-side wall
JACK_X, JACK_Z = 72.0, 14.0
JACK_HOLE_D = 6.4  # for a 6 mm thread, 5 mm long, with a 1.6 mm nut
JACK_RECESS_D, JACK_RECESS_Z = 12.0, 1.0  # MEASURE nut width; thins the wall so the nut grips fully
JACK_BODY_D, JACK_DEPTH = 10.0, 19.0  # MEASURE body, including solder lugs
CABLE_WIDTH = 5.0  # MEASURE cable

# Vents, in the sides only so something can sit on top
VENT_WIDTH, VENT_PITCH = 2.4, 6.0

# Lid. Hooks slide under the power-side wall; two M2.5x8 screws hold the other side.
LID = 2.4
LID_FIT = 0.2
LID_POST_D, LID_PILOT_D, LID_PILOT_DEPTH = 7.0, 2.1, 8.0
LID_PAD_Z = 2.0  # thickens the lid so the screw heads sit below its surface
LID_CLEARANCE_D, LID_HEAD_D, LID_HEAD_Z = 2.9, 5.6, 2.2
HOOK_X = (18.0, 70.0)
HOOK_WIDTH, HOOK_OUT, HOOK_Z = 8.0, 1.2, 1.6
HOOK_DROP = 2.0  # wall left above the hook
HOOK_STEM = 1.8

# Test prints
FIT_Z = 25.0  # above the USB opening, so no thin pillars are left standing
FIT_BACK_Y = 12.0  # depth of the trigger-side test piece
