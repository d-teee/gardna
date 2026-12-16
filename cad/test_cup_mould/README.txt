gardna test-cup mould, v2
=========================

A small press for trying cork and latex recipes before committing to a full pod. It makes a
cup 70 mm across and 60 mm tall with a 30 mm hollow 40 mm deep, so its walls and base are
20 mm thick, the same as the pod's. Fill the hollow with water to test it.

The piston's flange stops on the collar's rim, so every cup is pressed to exactly the same size
(about 205 ml of solid mix). The only thing that changes the density is how much loose mix you
put in, so the compression ratio (loose volume / 205 ml) becomes a setting you control.
The ring and collar hold up to about 460 ml of loose cork, a ratio of about 2.2.

PARTS (tough resin; laid out to print together on the Photon Mono M7 Max)
  Print time on a resin printer depends on the height of the job, not on how many parts are on
  the plate. So every part is 80 mm or under, they all fit on one 298 x 164 mm plate, and they
  print flat with no supports. The STL files are already in print orientation.

  plate_all_parts.stl  all four parts, laid out on the plate: load this one file
  print_base.stl       plate down      56 mm tall   about 116 ml   plate, spigot and the core (1.5 degree draft)
  print_ring.stl       plain end down  64 mm tall   about 73 ml    the cup's outside wall
  print_collar.stl     rim end down    66 mm tall   about 75 ml    holds the loose mix above the ring
  print_piston.stl     flange down     80 mm tall   about 223 ml   presses the cup's base
  One set is about 490 ml of resin, and the job is 80 mm tall.
  The piston prints flange-down, so its hollow has a 45 degree roof and four vent holes: no flat
  ceiling to sag and no suction cup. The bores have a 0.8 mm chamfer at each end to take up the
  slight spread of the first layers. Sliding fits have 0.3 mm clearance per side.
  If your resin profile allows 0.1 mm layers, use them: no fine detail here, and it halves the time.

HARDWARE (per set)
  2 x M6 threaded rod, 250 mm
  4 x M6 nuts and 4 x M6 washers
  Release wax (the same beeswax polish as the pod mould)

PRESSING
  1. Wax the bores, the spigot, the core and the piston face. Buff.
  2. Push the rods up through the base, with a washer and nut under each. Stand the ring on the
     spigot and the collar on the ring (the collar's recess drops over the ring's lip).
  3. Mix the cup's recipe in a small bowl for 2 minutes.
  4. Spoon it in around the core, tamping lightly so it reaches the bottom. Up to about 460 ml of
     loose cork fits below the collar rim.
  5. Drop the piston in, rods through the flange. Add washers and nuts and tighten them evenly,
     a turn each side at a time, until the flange sits down on the collar. Write the cup's
     number on the ring with a marker.
  6. Leave 24 hours.

DEMOULDING
  7. Remove the nuts. Lift off the piston and the collar.
  8. Lift the ring off the base; the cup comes with it and slides off the core.
  9. Stand the ring on a mug, mouth end down. Push the piston in from the top until its flange
     lands on the ring: 66 mm of travel, enough to push the cup out.
  10. Write the number on the cup's base in pencil. Cure for 48 hours in the airing cupboard.

Files: STEP for each part (in pressing position), STL for each part (in print position),
plate_all_parts.stl, cup.step/.stl (the pressed sample), numbers.json (sizes,
resin, capacity and clash checks), and test_cup_mould.py, which builds everything (Python with build123d).
web3d_testcup.py exports the meshes for the 3D viewer.
