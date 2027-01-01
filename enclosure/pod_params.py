"""Sensor pod dimensions, in millimetres.

Coordinates: facing the preamp, x runs right from the panel's left edge, y runs up from
the bottom of the panel, and z comes out towards you. z=0 is the panel surface.

MEASURE marks an estimate. Replace it with a caliper reading.
"""

# Aiyima T20 front panel. Positions are scaled from the maker's straight-on photo.
PANEL_LED = (21.7, 23.0)  # MEASURE input indicator
PANEL_WINDOW = (33.8, 23.0)  # MEASURE infrared window centre
PANEL_WINDOW_D = 10.4  # MEASURE

# Pod
X0, X1 = 5.7, 42.8
Y0, Y1 = 2.0, 39.0  # stays below the logo
DEPTH = 17.0  # including the cover
WALL = 1.6
CORNER_RADIUS = 2.5
FIT = 0.2  # clearance around mating printed parts

# TCS34725 board, from Adafruit's published board file. It faces the preamp, so left and
# right are swapped. The header row is at the bottom.
BOARD = 20.32
BOARD_T = 1.6
BOARD_X, BOARD_Y = 7.78, 13.0  # left and bottom edges
BOARD_Z = 4.8  # face with the parts, from the panel
BOARD_PARTS_Z = 2.0  # MEASURE tallest part
# Only the left hole gets a pin, so the board can tilt in under the sloped wall.
BOARD_HOLES = ((2.54, 17.78), (17.78, 17.78))
BOARD_HOLE_D = 2.5
SENSOR = (9.86, 10.0)  # already swapped
PIN_D, PIN_SHOULDER_D = 2.2, 4.0
SUPPORT = 1.2  # small posts under the two lower corners

# Light tube from the input LED to the sensor
TUBE_INNER_D, TUBE_WALL = 3.6, 1.2
TUBE_Z = 2.6

# Notch around the preamp's infrared window, open above and to the right. Its left and
# bottom edges slope away towards the front, so the original remote works at an angle.
NOTCH_X, NOTCH_Y = 29.4, 17.8  # left and bottom edges at the panel
NOTCH_WALL = 1.2
NOTCH_LEFT_Z, NOTCH_LEFT_SLOPE = 7.8, 0.8  # start of the slope, and mm across per mm out
NOTCH_BOTTOM_Z, NOTCH_BOTTOM_SLOPE = 11.6, 1.0
REMOTE_ANGLES = {"left": 20, "right": 60, "above": 60, "below": 15}  # must stay clear

# 5 mm IR LED, below the notch and tilted 45 degrees up at the window
IR_LED_D, IR_LED_LENGTH = 5.0, 8.6
IR_LED_FLANGE_D, IR_LED_FLANGE_Z = 5.9, 1.0
IR_LED_BORE_D = 5.3
IR_LED_TIP = 8.5  # from the window to the tip
IR_LED_SLEEVE_D = 7.8
IR_LED_STOP = (4.0, 0.8)  # block on the cover that keeps the LED in: width, thickness
IR_LED_STOP_UP = 1.2  # top of the block, above the centre of the LED's base
IR_LED_STOP_GAP = 0.15

# VS1838B receiver, upright against the cover and in front of the RGB board
RECEIVER_X, RECEIVER_Y, RECEIVER_Z = 6.0, 8.0, 3.2  # body, without the dome
RECEIVER_DOME_D, RECEIVER_DOME_Z = 5.0, 1.8
RECEIVER_DOME_UP = 0.5  # dome centre above the middle of the body
RECEIVER_AT = (15.0, 30.0)
RECEIVER_HOLE_D = 5.5
RECEIVER_RIM = 1.0
RECEIVER_RIM_Z = 2.5
# Snap arms either side of the receiver. They start in a pocket in the cover and stand clear
# of the frame, so that they are long enough to bend.
CLIP_WIDTH, CLIP_T, CLIP_HOOK, CLIP_HOOK_Z = 4.0, 0.8, 0.4, 1.0
CLIP_ROOT_Z = 0.8  # pocket depth
CLIP_GAP_IN, CLIP_GAP = 0.4, 0.6  # towards the receiver, and on the other sides

# Two M2.5x8 pan-head screws hold the cover and cut their own thread
SCREWS = ((9.9, 6.2), (40.0, 6.2))
SCREW_POST_D, SCREW_HOLE_D, SCREW_HOLE_DEPTH = 6.0, 2.1, 8.0
SCREW_CLEARANCE_D = 2.9
LIP_Z, LIP_T = 2.0, 1.2

# Cable exit in the bottom edge, so it can turn left or right
CABLE_X = 20.0
CABLE_WIDTH, CABLE_Z = 5.0, 5.0  # MEASURE cable

# Ribs on the cover that hold the RGB board down
PRESS_X = (9.4, 21.0)
PRESS_GAP = 0.5  # filled by about 1 mm of soft foam tape; without it the board rattles
