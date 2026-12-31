# Enclosure

> **Draft.** Nothing has been printed yet. Only the base is modelled. The lid, vents, cable exits and sensor mounts are still to come, so print the test piece and not a full case.

A printed case for a Raspberry Pi 3 Model B with a [Freenove FNK0080](https://github.com/Freenove/Freenove_Breakout_Board_for_Raspberry_Pi) screw-terminal HAT. A bay for the audio interface board is planned, but not modelled yet.

Looking down with the power edge nearest you:

- **Near wall:** openings for the power and HDMI plugs. The headphone jack is covered.
- **Right wall:** Ethernet, and one opening for all four USB ports.
- **Left wall:** microSD slot with a finger scoop.
- **Far side:** a gutter for wires from the terminals.

## Build

```sh
cd enclosure
uv run python enclosure.py
```

This writes `fit-pi.stl`, `fit-pi.step` and `assembly.step` to `build/`. It exports nothing if a placeholder part collides with the case or with another part.

All dimensions are in [`params.py`](params.py). The board outlines, mounting holes and connector positions come from the published Raspberry Pi and Freenove drawings. Values marked `MEASURE` are estimates, so check them with calipers.

## Print the test piece

Print `fit-pi.stl` floor down. It is cut from the real base, so a fix in `params.py` carries into the full case. You need four M2.5x8 pan-head screws.

1. Screw the HAT's 12 mm standoffs to the HAT from above with the kit's 4 mm screws, and plug it onto the Pi. Leave out the kit's screws under the Pi.
2. Remove the microSD card and lower the stack into the case.
3. From underneath, drive a screw through each corner into its standoff. The first time, the screw breaks through a thin printed layer.

Then check that:

- the Pi goes in without bending or catching on a wall
- the card goes in and comes out
- the power, HDMI, Ethernet and USB plugs seat fully
- the HAT clears the walls, and its terminal screws can be reached

## Planned layout

- **Audio bay:** a bare Behringer UCA222 or UCA202 board beside the Pi, past the GPIO edge, behind a divider. Its RCA inputs, RCA outputs and optical output reach through the wall. The USB cable leaves through a notch and loops back into a Pi port.
- **Trigger input:** a panel-mounted 3.5 mm jack on the Pi side. Next to it, a 15 x 20 mm perfboard slides into a slot. It holds a PC817 optocoupler and a 2.2 kΩ resistor, sized for a 12 V trigger.
- **Outside the case:** an external DAC, connected by optical cable.
- **Vents:** in the sides, so that something can sit on top.
- **Sensors:** in a separate pod on the preamp, described below.

## Sensor pod

> **Draft.** Not printed yet. The panel positions are scaled from the maker's photo, so check them first.

A small pod for the front of an Aiyima T20 preamp, about 37 x 37 x 17 mm. It holds a TCS34725 board that reads the red or blue input LED, an IR LED aimed at the preamp's infrared window, and a VS1838B receiver facing the room. The preamp's window stays open, so its own remote still works.

```sh
cd enclosure
uv run python sensor_pod.py
```

This writes `pod-body.stl`, `pod-cover.stl` and `pod-assembly.step` to `build/`. It exports nothing if parts collide or a light path is blocked. Dimensions are in [`pod_params.py`](pod_params.py). Both STL files are already turned for printing.

Before gluing anything, hold the empty body against the preamp. The input LED should show through the small slot and the whole infrared window should be visible through the notch.

1. Solder wires to the back of the TCS34725 board without the pin header. Join its `LED` pin to `GND` to keep the white light off.
2. Push the IR LED into its angled sleeve from the front, until its rim stops against the sleeve. Turn it so its legs sit side by side, then bend them down. The cover keeps it in place. Put a 220 ohm resistor in series.
3. Tilt the board in, right edge first, parts facing the preamp, and lower it onto the pin.
4. Check the receiver's pin order, then press it into the cover until both clips snap behind it, with its dome in the hole. If a clip breaks or the fit is loose, a dab of hot glue also works.
5. Put foam tape on the cover's two ribs and lead the cable out of the bottom slot. Close the pod with two M2.5x8 screws.
6. Fix the pod to the panel with thin removable tape.

Some black plastics let infrared through. If the receiver picks up the pod's own LED, line the cover's frame with foil tape, kept clear of the contacts. The colour readings will differ from an open mount, so check the thresholds again.
