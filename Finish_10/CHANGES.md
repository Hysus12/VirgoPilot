# Finish_10 — regulator power ground

## Finding
F.Cu carried no GND copper. The autorouter had tied every switching
regulator's power ground, U20's exposed pad and the input/output capacitor
grounds to the In1/In4 planes through 0.15 mm traces, nearest via 1-6 mm away,
and U20's exposed pad had no thermal path. DRC cannot see this: no rule is
violated.

## Fix (additive)
- F.Cu GND pour around U20, U22 and U23 (PGND_U20 / PGND_U22 / PGND_U23),
  solid pad connection, priority 0, 0.20 mm clearance.
- The 6 overlapping power islands raised to priority 1 so they keep their
  shape: fill difference 0.000 mm2 for all 9 F.Cu islands.
- 14 stitching vias (0.6/0.3 mm, through), hole kept 0.15 mm off every SMD
  pad, outside the ESP32 antenna keep-out.

## Result
- 371 mm2 of F.Cu GND added. Every regulator PGND and power-capacitor ground
  now sits in the pour; nearest GND via <= 1 mm except C13 (reaches the pour)
  and C17 (1.2 mm).
- DRC: 0 unconnected, 0 parity, the same 2 reviewed courtyard errors, the same
  80 silkscreen warnings. ERC unchanged (no schematic edit).
- 0 components moved, 0 tracks changed, 0 pad nets changed; still exactly the
  four documented via-in-pad sites. PTH holes 659 -> 673, NPTH unchanged.
- JLC BOM/CPL v4 remain valid (0 differences). Bare-board Gerber changed, so
  the saved JLC draft is stale on the board files.

## Not done
No thermal vias inside U20's exposed pad (they would be new via-in-pad sites);
the pad now dumps heat into the F.Cu pour and two vias at its ends instead.

## Tooling errors caught on the way
- Stitching vias first landed inside power-island zones and KiCad re-netted
  them to 3V3 on save; placement now excludes every other-net zone outline.
- Hole-to-hole check first used the net-aware field; it is mechanical and now
  counts same-net holes.
- A user-made Fab_Release.rar (Finish09 snapshot) was being swept into the
  submission ZIPs (4 MB -> 19 MB); .rar/.7z are now excluded from ZIPs and the
  release manifest. The file itself was left in place.
