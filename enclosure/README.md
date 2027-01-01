# Enclosure

> **Draft.** Both test pieces have been printed and fit: the Pi's position, the trigger board rails and the jack. The full base and the lid have not been printed yet, and the Pi's mounting screws have not been tried.

A printed case for a Raspberry Pi 3 Model B with a [Freenove FNK0080](https://github.com/Freenove/Freenove_Breakout_Board_for_Raspberry_Pi) screw-terminal HAT and a 12 V trigger input, about 93 x 83 x 43 mm. The audio interface stays outside, connected by USB.

Looking down with the power edge nearest you:

- **Near wall:** openings for the power and HDMI plugs. The headphone jack is covered.
- **Right wall:** Ethernet, and one opening for all four USB ports.
- **Left wall:** microSD slot with a finger scoop.
- **Far wall:** 3.5 mm trigger jack, with a notch above it for the sensor pod cable. The trigger board stands upright in two rails beside the jack.
- **Vents:** in the sides only, so that something can sit on top.

## Build

```sh
cd enclosure
uv run python enclosure.py
```

This writes `base.stl`, `lid.stl`, `standoffs.stl`, two test pieces and `assembly.step` to `build/`. It exports nothing if a placeholder part collides with the case or with another part, or if the lid cannot be closed.

All dimensions are in [`params.py`](params.py). The board outlines, mounting holes and connector positions come from the published Raspberry Pi and Freenove drawings. Values marked `MEASURE` are estimates, so check them with calipers.

## Screws

- **Pi and HAT:** eight M2x8 pan-head screws, with four printed standoffs from `standoffs.stl` between the boards. The screws cut their own thread. To use the HAT's own M2.5 standoffs instead, get four M2.5x8 screws and change `SCREW_CLEARANCE_D` and `SCREW_HEAD_D` in `params.py`.
- **Lid:** two M2.5x8 pan-head screws. They cut their own thread in the plastic.

## Print the test pieces

- `fit-back.stl`: the far wall, with the trigger board rails, jack hole and cable notch. Check that the board drops in and the jack fits.
- `fit-pi.stl`: the Pi's side of the case. Check the plugs, the microSD card and the mounting screws.

Print the base and both test pieces floor down, and the lid with its outside face down. All are exported in that position.

## Trigger board

An ElectroCookie mini prototype board (50.8 x 38.1 mm), uncut. A PC817 optocoupler keeps the trigger source separate from the Pi.

| Part | Holes |
| --- | --- |
| PC817 pins 1, 2, 3, 4 | E4, E5, F5, F4 |
| 2.2 kΩ resistor | C1 to C4 |
| Jack tip (+12 V) and sleeve | A1 and A5 |
| Wires to GPIO23 and HAT GND | J4 and J5 |

[`wiring.pdf`](wiring.pdf) shows this board and the rest of the wiring. To change it, edit `wiring.py` and run `uv run wiring.py`.

Check the trigger's voltage and polarity before connecting it. Do not join the jack sleeve to the Pi's ground.

## Assemble

1. Remove the HAT's own standoffs and screws. Fix a printed standoff under each corner of the HAT with a screw from above, then plug the HAT onto the Pi.
2. Push a small screwdriver through the thin printed layer inside each of the four floor posts, and inside the lid's two screw holes.
3. Remove the microSD card and lower the stack into the case. From underneath, drive a screw through each post into its standoff.
4. Fit the jack from inside, with its nut in the recess outside. Slide the trigger board into its rails with the parts facing the Pi, and connect the wires.
5. Lay the pod cable in its notch, with a cable tie around it inside the case so it cannot be pulled out.
6. Set the lid down about 1.5 mm toward the jack side, slide it toward the power side so the hooks go under the wall, and fit the two screws.

## Sensor pod

> **Draft.** The body and cover have been printed and are usable, with the [known issues](#known-issues) below. The infrared and colour readings have not been tested in the pod. The panel positions are scaled from the maker's photo, so check them first.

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
5. Put soft foam tape, about 1 mm thick, on the ends of the cover's two ribs, or the RGB board will rattle. Lead the cable out of the bottom slot. Close the pod with two M2.5x8 screws.
6. Fix the pod to the panel with thin removable tape.

Some black plastics let infrared through. If the receiver picks up the pod's own LED, line the cover's frame with foil tape, kept clear of the contacts. The colour readings will differ from an open mount, so check the thresholds again.

### Known issues

To fix in the next revision of the cover:

- **Receiver hole:** the hole is round, but the bump on the front of the VS1838B is taller than it is wide. It catches on the edge of the hole, so the receiver does not sit flat and the clips are too low to hook behind it. It is held well enough to use. Change the hole to a rounded slot or a rectangle. Measure the bump's height, its distance from the top of the body and the shape of its ends first. Its width is 5 mm.
- **Receiver clips:** check their height again once the receiver sits flat. They are set for a 3.2 mm body, so they may need no change.
- **RGB board:** it rattles without foam tape on the cover's ribs. To do without tape, set `PRESS_GAP` to 0 in `pod_params.py`. That has not been printed, and a tight fit could bow the cover.
