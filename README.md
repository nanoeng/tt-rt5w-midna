![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg)

# tt-rt5w-midna: MIDNA-CRYO (IHP SG13G2, TTIHP27a candidate)

- [Project documentation](docs/info.md)

Pre-silicon layout and verification artefacts for a weak-inversion charge-integrator tile
(1x2 analog tile, ua[0]-ua[5]). No sky130 files are included.
No silicon exists; all circuit numbers elsewhere are simulation results.

## Layout (Tiny Tapeout custom-GDS template structure)
- `info.yaml`, `src/project.v` (port stub), `docs/info.md`
- `gds/tt_um_midna_cryo_ihp.gds` - unfilled GDS submitted to the flow; `lef/tt_um_midna_cryo_ihp.lef`
- `.github/workflows/{gds,docs}.yaml` - from TinyTapeout/ttihp-analog-template (commit 82b5123), with `pdk: ihp-sg13g2`
- `verification/` - DRC/LVS/Magic scripts and results; `verification/reference/` holds the filled GDS (fails the TT layer check; not for submission). Scripts contain absolute paths of the original workspace.
- `floorplanner/floorplanner.html` - drag-and-drop floorplanner with the rule checklist.

Enable Settings -> Pages -> Source: GitHub Actions, then push; the gds and docs workflows run on each commit.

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
