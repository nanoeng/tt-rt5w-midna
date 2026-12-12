# tt-rt5w-midna: MIDNA-CRYO (IHP SG13G2, TTIHP27a candidate)

Pre-silicon layout and verification artefacts for a weak-inversion charge-integrator tile
(1x2 analog tile, ua[0]-ua[5]). This is No sky130 files are included.
No silicon exists; all circuit numbers elsewhere are simulation results.

## Contents
- `layout/` - `info.yaml`, LEF, unfilled GDS (the file for the Tiny Tapeout precheck) and filled GDS
  (Qt KLayout filler + Magic fill; fails the TT layer check, so do not submit it).
- `verification/scripts/` - DRC/LVS/Magic/filler drivers. They contain absolute paths of the original
  workspace (`/home/claude/tt26/...`) and need adapting.
- `verification/results/` - outputs of the 11 Dec 2026 re-run.
- `floorplanner/floorplanner.html` - drag-and-drop floorplanner with the rule checklist (open in a browser).

## Results (11 Dec 2026, official IHP decks)
| Check | Result |
|---|---|
| KLayout DRC, unfilled GDS | 9 items, all global density rules |
| KLayout DRC, filled GDS | 1 item: AFil.g (Activ density < 35 %) - **open** |
| Magic drc(full), flattened tile | 0 errors |
| Magic drc(full), per transistor PyCell | 25 rule hits (LU.a, LU.b, M1.d, Gat.e) in 20 cells; the cells are checked in isolation |
| Magic drc(full), block/top (router) cells | 0 own hits |
| LVS | PASS |

Not checked: antenna rules, coupling, any deck other than the official IHP ones.
