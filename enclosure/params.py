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
WIRE_GUTTER = 14.0  # GPIO side: room for wires leaving the terminals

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
SD_Y = 28.0  # MEASURE card centre, from the power edge
SD_Z = 1.0  # MEASURE card centre below the underside of the board
SD_OUT = 2.5  # MEASURE overhang past the board
SD_SLOT_Y, SD_SLOT_Z = 13.0, 3.0
SD_SCOOP_D, SD_SCOOP_DEPTH, SD_SCOOP_Z = 18.0, 1.4, 6.0

# Mounting. M2.5x8 screws go up through the floor and the Pi into the HAT's own standoffs.
STANDOFF_Z = 5.0
STANDOFF_D = 6.0  # contact area marked on the Pi
STANDOFF_BASE_D, STANDOFF_BASE_Z = 9.0, 3.0  # wider below, around the screw head
SCREW_CLEARANCE_D = 2.9
SCREW_HEAD_D = 5.6
SCREW_SEAT_Z = 3.0  # plastic between the screw head and the Pi
SCREW_MEMBRANE_Z = 0.2  # closes the hole so the seat prints cleanly; the screw breaks through
SCREW_LENGTH = 8.0
HAT_THREAD_MAX = 5.0  # thread available from below, with the 4 mm kit screw above

# Freenove FNK0080 breakout HAT, from its published drawing unless marked
HAT_X, HAT_Y = 62.9, 55.4
HAT_T = 1.6  # MEASURE
HAT_GAP = 12.0  # length of the supplied standoffs
HAT_INSET_X, HAT_INSET_Y = 2.45, 2.55  # board corner to the hole nearest the power edge
TERMINAL_X, TERMINAL_WIDTH = 5.6, 51.7  # from the HAT edge
TERMINAL_Y = ((5.2, 11.9), (42.2, 49.0))  # from the HAT edge nearest the power edge
TERMINAL_Z = 10.0  # MEASURE above the HAT
LID_CLEARANCE = 6.0  # above the terminals, for wires

# Test print
FIT_Z = 25.0  # above the USB opening, so no thin pillars are left standing
