> TEST ONLY - NOT FOR HUMAN USE. Bench only, water only.

# Cart A board (6 layers, DEV variant) - PCBWay order files (2026-11-29, not ordered)
- `openpatch-cart-a6-dev-gerbers.zip`: same gerbers as `../jlc-a6-dev/` (KiCad 10, layer order F_Cu, In1, In2, In3, In4, B_Cu).
- `BOM-pcbway.csv`: 38 lines / 65 parts, manufacturer + MPN + LCSC number, side; notes for the HJ-840 (LCSC) and the STM32C011.
- `CENTROID-pcbway.csv`: KiCad position export of `../variants_cart_a6/cart_a6_dev.kicad_pcb` (KiCad coordinates and rotations, bottom
  side seen from the top), the 7 bare test pads removed. Not the JLC CPL (that one carries JLC's rotation corrections).
PCBWay needs filled + capped vias in pads for this board, which costs 570.57 USD for 5 PCBs there (2026-11-29): JLC is the cheaper
house for this design (`../COST.md`).
