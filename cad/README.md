# Gardna CAD and production notes

Working files for the pod mould and the corner node. The website lives in `gardna-site-v2/`
and is not touched by anything here.

## `pod_mould_v3.1/`: the tank pod and its press mould

The current mould, with the sleeve and push-through front plate.

- **`README.txt`**: what each part is, what changed in each version, the bill of materials,
  and the two-stage pressing steps.
- **`NEXT_PRINT_NOTES.txt`**: changes to make on the next print, and a log of each pressing:
  mix amounts and what to check.
- **`print_*.step` / `print_*.stl`**: the parts to print: sleeve, front plate, back, plunger,
  pins (×3), press block and strike bar.
- **`pod_v3.step` / `.stl`**: the pressed pod, about 2.2 L solid.
- **`stage1_closed.step`, `stage2_closed_with_pod.step`**: whole assemblies, for checking fit.
- **`numbers.json`**: part sizes, resin volumes and clash checks.
- **Scripts**: `slim_pod_mould_v31.py` builds everything. It imports `slim_pod_mould.py`,
  `pod_mould.py`, `moulded_pod.py` and `bracket.py` from the same folder. Needs Python with
  `build123d`.

## `corner_node_v4/`: the oak corner node

A Y-profile oak body with a turned oak cap, held on by a 10 × 3 mm magnet.

- **`node_body`, `node_cap`** (`.step` / `.stl`): the two parts.
- **`gardna_node_v4_quote_drawing.pdf`**: the drawing to send to woodturners for quotes.
  `node4_drawing.svg` is the same drawing.
- **`node4_rfq.html`**: the request-for-quote sheet.
- **`node4_numbers.json`**: the key dimensions.
- **Scripts**:
  - `nodes4.py` builds the parts.
  - `node4_drawing.py` draws the quote drawing.
  - `web3d_node4.py` updates the node in the website's 3D viewer.

  Run them from inside this folder.

## `../docs/`: planning pages

Single-file pages; open them in a browser.

- `oak-node-process.html`: animation of the node process.
- `node-suppliers.html`: local woodturners to ask for quotes.
- `unit-economics.html`: profit per kit.
- `launch-plan.html`: the Batch 01 launch plan.
- `first-30-posts.html`: the first 30 social posts.
- `pod-template-A3.pdf`: 1:1 pod template for marking the wall.
