![](../../workflows/gds/badge.svg) ![](../../workflows/docs/badge.svg)

# tt-rt5w-midna: MIDNA-CRYO (IHP SG13CMOS5L, TTIHP27a candidate)

- [Project documentation](docs/info.md)
- [SG13CMOS5L data inventory](docs/cmos5l_pdk_inventory.md) and [sizing / simulation re-run](docs/cmos5l_sizing_and_sim.md) and [VDPWR = 1.2 V update](docs/vdd_1p2V_update.md)

Pre-silicon layout and verification artefacts for a weak-inversion charge-integrator tile
(1x2 analog tile, ua[0]-ua[5]). No silicon exists; all circuit numbers are simulation results.

**PDK.** Tiny Tapeout staff confirmed that TTIHP27a is an SG13CMOS5L shuttle: SG13G2 layouts are not accepted.
An earlier version of this repository held an SG13G2 layout (git commit `0610b2a`); it is superseded by the layout here,
which uses Metal1-Metal4 only (no Metal5, TopMetal, MIM or nBuLay).
IHP labels the open SG13CMOS5L PDK "preview" (not intended for production use).

**Supply.** VDPWR = 1.2 V (Tiny Tapeout staff). Sizing, simulation, STL and layout were redone at 1.2 V on 14 Dec 2026; the 1.8 V values used before were outside the sg13_lv rating (VDS 1.5 V). See `docs/vdd_1p2V_update.md`.

## Layout (Tiny Tapeout custom-GDS template structure)
- `info.yaml`, `src/project.v` (port stub), `docs/info.md`
- `gds/tt_um_midna_cryo_ihp.gds` - unfilled GDS submitted to the flow; `lef/tt_um_midna_cryo_ihp.lef`
- `.github/workflows/{gds,docs}.yaml` - from TinyTapeout/ttihp-analog-template (commit 82b5123), `pdk: ihp-sg13cmos5l`
- `verification/` - DRC/LVS/Magic/precheck scripts and results; `verification/reference/` holds a filled GDS (fails the TT layer check; not for submission). Scripts contain absolute paths of the original workspace.
- `generator/` - Python layout generator (CMOS5L PyCells, Metal1-4 router); `sizing/` - gm/ID tables, sizer and Cf measurement scripts; `simulation/` and `stl/` - 1.2 V ngspice chain, results and RTAMT/Psy-TaLiRo run
- `floorplanner/floorplanner.html` - drag-and-drop floorplanner with the rule checklist.

Enable Settings -> Pages -> Source: GitHub Actions, then push; the gds and docs workflows run on each commit.

## Changes forced by SG13CMOS5L
- Feedback capacitor: MIM does not exist. Cf is now a `cap_cmomi` (10x10 um, Metal1-Metal4), 100.153 fF per the PDK PyCell and model. IHP states the model is not validated on CMOS5L silicon and has no corner or mismatch spread.
- Router: Metal3 horizontals and Metal4 verticals (Via3). Power stripes (VDPWR x=1 um, VGND x=6 um, 2.4 um wide) and the 3.0 x 1.0 um ua pads are Metal4, as in TT's ihp-sg13cmos5l template files. TopMetal1 is reserved for the chip grid.
- MOS and resistor models: the CMOS5L tree links the SG13G2 PSP103 model files, so gm/ID tables, sizing and all simulation results reproduce exactly (Monte-Carlo draws aside).
- The cap_cmomi PyCell emits HeatTrans 51/0 and NoMetFiller 160/0, which are not in TT's valid-layer list. 51/0 is dropped; 160/0 is converted to Metal1-4 `.nofill` (8/23, 10/23, 30/23, 50/23) over the capacitor (`verification/scripts/nofill.py`). TT's fill (`tinytapeout-ihp-27a/fill/Makefile`, PDK `filler.py` -> `sg13cmos5l_filler_{ActGatP,Metal}.lym`) excludes `Metal<n>_nofill` exactly like 160/0, and the precheck accepts them.

## Results (14 Dec 2026, 1.2 V layout, official IHP SG13CMOS5L decks)
| Check | Result |
|---|---|
| KLayout DRC (maximal rule set), unfilled submitted GDS | 0 geometric errors; 7 global density items open (AFil.g, GFil.g, M1.j-M4.j, TM1.c; TM1.c is not applicable to a tile that must not use TopMetal1) |
| KLayout DRC, filled reference GDS (TT's fill steps, `verification/fill/run_tt_fill.sh`, on this tile with a temporary edge-seal ring) | 2 items open: M3.j (31.6 %) and M4.j (33.1 %) global density < 35 % |
| Magic drc(full), flattened tile | 0 errors |
| Magic drc(full), per transistor PyCell | 25 rule hits (LU.a, LU.b, M1.d, Gat.e) in 22 cells, checked in isolation |
| Magic drc(full), block/top (router) cells and cap_cmomi, rhigh | 0 own hits |
| KLayout LVS (cap_cmomi, 65 MOS, 7 rhigh) | PASS |
| Tiny Tapeout precheck (tech ihp-sg13cmos5l, run locally) | passed |

Not checked: antenna rules, coupling/extraction of the cap_cmomi, any deck other than the official IHP and TT ones. VDPWR = 1.2 V comes from Tiny Tapeout staff (not found in the files read); digital-pin logic levels and pad limits were not checked.
