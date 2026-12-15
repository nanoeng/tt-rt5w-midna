# Fill flow (Tiny Tapeout TTIHP27a) and what this tile does about it

Source: `TinyTapeout/tinytapeout-ihp-27a/fill/Makefile` and README (read 14-15 Dec 2026), PDK `filler.py`, `sg13cmos5l_filler_ActGatP.lym`, `sg13cmos5l_filler_Metal.lym`, TT staff reply.

- TT fills the **whole chip** (`tt_ihp_wrapper.gds`), not each tile: (1) `ihp_fill_simplify.py` simplifies digital cells, but **leaves a cell untouched if it carries a `ua[0]` label** (analog) - ours does;
  (2) `filler.py no_metal no_topmetal` -> Activ + GatPoly fill; (3) `filler.py no_activ no_topmetal` -> Metal1-4 fill on the real geometry; (4) `ihp_fill_m2_boost.lym`; (5) `ihp_fill_combine.py`; (6) `run_drc.py --density_only` on the wrapper.
- The Metal macro excludes `Metal<n>_nofill` (8/23, 10/23, 30/23, 50/23), `Metal<n>_slit` and **NoMetFiller 160/0**; the Activ/GatPoly macro excludes `Activ_nofill` 1/23 and `GatPoly_nofill` 5/23. Fill only goes into holes of EdgeSeal 39/0 (the chip seal ring).
- The TT precheck valid-layer list contains Metal1-4 `.nofill` but not 160/0 or HeatTrans 51/0 -> this repo writes the cap keep-out as Metal1-4 nofill and drops 51/0 (`verification/scripts/nofill.py`).
- `verification/fill/run_tt_fill.sh` mirrors steps 2-5 on this single tile. Differences: temporary 39/0 ring (removed afterwards); Ruby port `filler_tt.rb` of `filler.py` (the KLayout build used has no Python); `ihp_fill_m2_boost_local.lym` loops the same tiles in Ruby because `_tile` was nil in the TilingProcessor expression of this build.
- Result on the tile (proxy only, the real density window is the chip): Activ 38.5 %, GatPoly 23.4 %, M1 42.2 %, M2 42.8 %, M3 31.6 %, M4 33.1 %, TM1 47.3 %. M3.j / M4.j (min 35 %) remain below the limit on this tile. The Metal macro in this PDK version also contains a TopMetal1 fill pass, so the `no_topmetal` switch of `filler.py` is not honoured by the macro as shipped; TT's own wrapper-level result decides.
- No fill lands inside the cap bbox in this tile with or without the nofill shapes (its own metal leaves no hole); the nofill shapes guard it against a different surrounding.
