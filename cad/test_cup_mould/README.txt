gardna test-cup mould
=====================

A small press for trying cork and latex recipes before committing to a full pod. It makes a
cup 70 mm across and 60 mm tall with a 30 mm hollow 40 mm deep, so its walls and base are
20 mm thick, the same as the pod's. Fill the hollow with water to test it.

The piston's flange stops on the tube's rim, so every cup is pressed to exactly the same size
(about 205 ml of solid mix). The only thing that changes the density is how much loose mix you
put in, so the compression ratio (loose volume / 205 ml) becomes a setting you control.
The tube holds up to about 460 ml of loose cork, a ratio of about 2.2.

PARTS (tough resin, all fit the Photon M7 Max)
  print_base.stl     about 120 ml   plate, spigot and the core that forms the hollow (1.5 degree draft)
  print_tube.stl     about 155 ml   the cup's outside wall, open both ends
  print_piston.stl   about 175 ml   presses the cup's base; flange lands on the tube rim
  print_pusher.stl   about 115 ml   long thin tube for pushing the cup out
  One set is about 565 ml of resin. Two sets let you press two cups a day; they can share one pusher
  (about 1 litre in all).
  Sliding fits have 0.3 mm clearance per side, as noted after the v3.1 pod mould.

HARDWARE (per set)
  2 x M6 threaded rod, 250 mm
  4 x M6 nuts and 4 x M6 washers
  Release wax (the same beeswax polish as the pod mould)

PRESSING
  1. Wax the tube bore, the spigot, the core and the piston face. Buff.
  2. Push the rods up through the base, with a washer and nut under each. Stand the tube on the
     spigot.
  3. Mix the cup's recipe in a small bowl for 2 minutes.
  4. Spoon it in around the core, tamping lightly with a spoon so it reaches the bottom.
     All of it should fit below the rim.
  5. Drop the piston in, rods through the flange. Add washers and nuts and tighten them evenly,
     a turn each side at a time, until the flange sits down on the rim. Write the cup's number
     on the tube with a marker.
  6. Leave 24 hours.

DEMOULDING
  7. Remove the nuts and pull the piston out. Lift the tube off the base; the cup usually comes
     with it and slides off the core. If it stays on the core, twist it gently off.
  8. Stand the tube on the pusher, mouth end up, and press the tube down: the cup comes out of
     the top.
  9. Write the number on the cup's base in pencil. Cure for 48 hours in the airing cupboard.

Files: STEP and STL for each part, cup.step/.stl (the pressed sample), numbers.json (sizes,
resin, capacity and clash checks), and test_cup_mould.py, which builds everything
(Python with build123d).
