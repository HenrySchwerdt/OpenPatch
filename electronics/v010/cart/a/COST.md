> TEST ONLY - NOT FOR HUMAN USE (see ../../../../DISCLAIMER.md). Bench only, **water only**: never insulin or any other drug, never on a person.

# Cart A main board: live stock, prices and cost per pump (2026-11-27)

Sources: **V** = read live on 2026-11-27 (JLC parts API snapshot `jlc_stock_2026-11-27.json` by `live_stock_a.py`), **E** = estimate.
Regenerate with `python3 live_stock_a.py`, then `python3 cost_cart_a.py 4` / `python3 cost_cart_a.py 6` after the JLC export. EUR, USD x 0.92.
Both boards carry the same BOM (same netlist, `jlc/` and `jlc-a6/` differ only in copper): the PCB line is the difference.

**Out of stock at JLC (V, 2026-11-27): STM32C011F4U6TR (C5456188), stock 0** (35 on 2026-11-25 for B): the supervisor of the
interlock; it is not replaceable without a netlist change. Low: HJ-840 68, AVX 9175 IDC 94 (both enough for 5 to 20 boards).

## Live JLC stock and unit prices (`jlc/BOM-jlcpcb.csv`)

| LCSC | Part | qty / board | stock | type | unit USD (5 boards) |
|---|---|---|---|---|---|
| C5456188 | STM32C011F4U6TR | 1 | 0 | extended | 1.9683 |
| C50052094 | HJ-840 | 1 | 68 | extended | 7.9729 |
| C7434809 | 009175002702996 | 1 | 94 | extended | 1.0997 |
| C86667 | DRV8838DSGR | 2 | 1085 | extended | 0.7129 |
| C223907 | TYPE-C-31-M-14 | 1 | 2103 | extended | 0.3649 |
| C48995440 | 74AUP1G86GW-TP | 1 | 3001 | extended | 0.0617 |
| C3716049 | TMAG5273A1QDBVR | 1 | 3149 | extended | 3.5743 |
| C38066 | MCP73832T-2ACI/OT | 1 | 3895 | extended | 0.9604 |
| C370610 | WPN252012E1R0MT | 1 | 5737 | extended | 0.0497 |
| C507223 | SN74AUP1G08DCKR | 2 | 7318 | extended | 0.3136 |
| C160857 | SPVS410100 | 1 | 7711 | extended | 0.2069 |
| C3029071 | SZYY1615RGB-B 4pin | 1 | 8367 | extended | 0.0456 |
| C54929506 | EM74AUP1G11GM | 1 | 9000 | extended | 0.1100 |
| C391027 | FUET-4020 | 1 | 9939 | extended | 0.8162 |
| C919459 | TPS61023DRLR | 1 | 10729 | extended | 0.2334 |
| C232391 | 2N7002WT1G | 1 | 14188 | extended | 0.0376 |
| C696092 | 532610471 | 1 | 14390 | extended | 0.1390 |
| C138719 | TPS2553DRVR | 1 | 19767 | extended | 0.5835 |
| C127465 | SKSGACE010 | 1 | 21634 | extended | 0.1451 |
| C140267 | SN74AUP1G74DCUR | 1 | 26227 | extended | 0.4950 |
| C2827693 | USBLC6-2P6 | 1 | 56975 | extended | 0.1559 |
| C473912 | TPL5010DDCR | 1 | 144941 | extended | 0.3540 |
| C25767 | 0402WGF2203TCE | 1 | 320770 | extended | 0.0013 |
| C15127 | AO3401A | 1 | 863495 | basic | 0.0822 |
| C25917 | 0402WGF6801TCE | 1 | 916434 | extended | 0.0012 |
| C2128 | 1N4148WS | 1 | 2782357 | basic | 0.0097 |
| C19666 | CL10A475KO8NNNC | 1 | 2826344 | basic | 0.0169 |
| C45783 | CL21A226MAQNNNE | 2 | 4360667 | basic | 0.0915 |
| C25792 | 0402WGF4702TCE | 2 | 4708028 | basic | 0.0019 |
| C25776 | 0402WGF3002TCE | 1 | 5142707 | extended | 0.0012 |
| C25905 | 0402WGF5101TCE | 2 | 5184963 | basic | 0.0014 |
| C23345 | 0603WAF220JT5E | 1 | 5312229 | basic | 0.0014 |
| C19702 | CL10A106KP8NNNC | 3 | 10249470 | basic | 0.0111 |
| C25741 | 0402WGF1003TCE | 9 | 10939050 | basic | 0.0009 |
| C25900 | 0402WGF4701TCE | 2 | 11734296 | basic | 0.0016 |
| C11702 | 0402WGF1001TCE | 1 | 25156201 | basic | 0.0010 |
| C1525 | CL05B104KO5NNNC | 10 | 28212445 | basic | 0.0029 |
| C25744 | 0402WGF1002TCE | 3 | 31144121 | basic | 0.0009 |

## 4-layer board (`cart_a.kicad_pcb`, preferred)
38 BOM lines, 25 extended, 256 solder joints per board (approx.)

| Boards (= pumps) | PCB (E) | parts | PCBA fees (E) | shipping (V) | import VAT 19 % | **total** | **per board** |
|---|---|---|---|---|---|---|---|
| 5 | 56.09 | 100.32 | 129.88 | 21.42 | 58.46 | **366** | **73.2** |
| 10 | 61.86 | 183.91 | 131.88 | 21.42 | 75.82 | **475** | **47.5** |
| 20 | 73.84 | 364.69 | 135.89 | 21.42 | 113.21 | **709** | **35.5** |

4-layer board (BOM from jlc/).
PCB (E): 4 layers 56.09 / 61.86 / 73.84 EUR at 5 / 10 / 20 (B's 4-layer quote + 33.3 high-precision extras, POFV not priced); B's 6-layer board for comparison 77.85 / 91.91 / 111.47 EUR (V)

## 6-layer board (`cart_a6.kicad_pcb`, fallback)
38 BOM lines, 25 extended, 256 solder joints per board (approx.)

| Boards (= pumps) | PCB (E) | parts | PCBA fees (E) | shipping (V) | import VAT 19 % | **total** | **per board** |
|---|---|---|---|---|---|---|---|
| 5 | 77.85 | 100.32 | 129.88 | 21.42 | 62.60 | **392** | **78.4** |
| 10 | 91.91 | 183.91 | 131.88 | 21.42 | 81.53 | **511** | **51.1** |
| 20 | 111.47 | 364.69 | 135.89 | 21.42 | 120.36 | **754** | **37.7** |

6-layer board (BOM from jlc-a6/).
PCB (E): 4 layers 56.09 / 61.86 / 73.84 EUR at 5 / 10 / 20 (B's 4-layer quote + 33.3 high-precision extras, POFV not priced); B's 6-layer board for comparison 77.85 / 91.91 / 111.47 EUR (V)

Difference at 5 boards: 6 layers +21.76 EUR on the PCB (77.85 vs 56.09), +25.9 EUR with VAT, +5.2 EUR per board. The 4-layer figure
is B's live 4-layer quote plus the high-precision extras B's 6-layer quote listed (0.2 mm drill, 4-wire test, TG155): **re-quote it**;
the 4-layer board also needs filled + capped vias in pads (HJ-840, U30 pad 6, USB D-, J2, driver pads), free on 6 layers but an
extra option on 4 layers that is **not priced** here. PCBA fees are JLC's published standard model (E).

## Smallest order (owner question 2026-11-29: "only one board?")
JLC cannot assemble a single board: **PCBA minimum is 2 boards** (Economic 2-50, Standard 2-80,000; the PCB minimum is 5).
The A board carries parts on both sides, so it needs **Standard PCBA**. Fee tiers from JLC's help page "PCB Assembly Cost"
(read 2026-11-29): setup 51.12 USD double-sided, stencil 16.42 USD double-sided, 1.53 USD per unique part (38 lines = 58.14).
| Order | PCB 6 L (E) | parts | PCBA fees | shipping | import VAT 19 % | **total** |
|---|---|---|---|---|---|---|
| 5 PCBs, **2 assembled** | 77.85 | 40.79 | 115.63 | 21.42 | 48.58 | **about 304 EUR** |
| 5 PCBs, 5 assembled | 77.85 | 100.39 | 115.63 | 21.42 | 59.91 | **about 375 EUR** |
Fixed share (PCB + fees + shipping + VAT) about 256 EUR; each further assembled board adds only about 24 EUR (parts 20.4 + VAT),
so "one board" costs about the same as two (the 2nd board about 24 EUR).
**STM32C011F4U6TR (2026-11-29):** stock 0, but JLC lists it as a **pre-order part** (minimum 5, about 9.85 USD, estimated lead time
about 11 days): pre-order it into the owner's JLC parts library, then place the PCBA order; not a hard blocker. Why it ran out: on
2026-11-24 (owner rule "only parts in JLC stock") it had 35 pieces and was flagged low, but nothing was reserved; by 2026-11-27 it
was 0. The same die in TSSOP-20 (STM32C011F6P6, C5456198) has 6366 in stock but needs a different footprint (re-layout).
Other thin lines on 2026-11-29: HJ-840 (C50052094) 68, AVX 9175 IDC (C7434809) 94: buy them into the parts library with the pre-order.

## Other board house: PCBWay (quotes 2026-11-29 in the owner's PCBWay account, nothing ordered)
**Correction:** the first PCBWay figure (48.82 USD) was a 2-layer price (the 6-layer click had not registered). Real 6-layer quotes,
31.4 x 21.4, 0.8 mm, ENIG, 4 / 4 mil, 0.2 mm holes, 5 pcs:
| PCBWay option | PCB price (V) |
|---|---|
| tented vias (no fill) | 174.92 USD (5-6 days) |
| via-in-pad **or** all vias resin filled + capped (needed: HJ-840 ring, USB D-, J2, driver pads) | **570.57 USD** (10-11 days) |
Assembly 2 boards both sides 88 USD + parts; shipping 28.95 USD offset by the PCBA shipping discount.
**PCBWay total about 660 USD + parts + VAT (about 750 EUR) against JLC about 304 EUR** (POFV is free on 6 layers at JLC).
Verdict: order the board at JLC (STM32C011 as a pre-order part). The PCBWay package stays in `pcbway-a6-dev/` (BOM with MPN +
LCSC numbers, KiCad-convention centroid, DEV gerbers) in case it is needed later.

### PCBWay coupons (2026-11-29, for the A1 order; none tested, PCBWay checks them only at checkout in the owner's account)
- Creator codes from YouTube sponsor spots, each **10 USD off orders over 30 USD** (wethrift.com success rate this week):
  `PCBWAY-PETERSRIPOL-10` (74 %, worked yesterday), `PCBWAY-BPS.SPACE-10` (68 %), `PCBWAY-JAMESBRUTON-10` (62 %),
  `PCBWAY-THENEXTLAYER-10` (49 %). Usually one coupon per order.
- PCBWay itself: 5 USD new-member coupon; PCBA shipping up to 29 USD free (1-20 pcs, already in the quote above).
- Christmas sale: in 2025 it ran 28 Nov - 31 Dec with up to 60 % off and coupons of 5-200 USD (cnx-software, 2025-12-03); the 2026
  page is not live yet (404 on 2026-11-29). The A1 order will fall into that window: check the event page before ordering.

## Cheaper at JLC (2026-11-29)
JLC Black Friday 2026 (jlcpcb.com/events/black-friday-2026, runs to 2 Dec ET; coupons must be claimed in the owner's account,
limited quantities, check the expiry date under "My Coupons"):
| Coupon | Value | Fits this order |
|---|---|---|
| BF PCB 6-32L | 40 USD off | yes (6 layers) |
| BF PCBA | 15 USD off | yes |
| BF PCBA Parts | 15 USD off | yes |
| Flash: PCBA 30 USD off 100 (resets daily 10:00 ET) | 30 USD | yes, instead of BF PCBA if available |
| JLC3DP Black Friday (nylon) | up to 47 USD in coupons | nylon parts |
Other levers without a new layout: Global Standard Direct Line shipping instead of DHL (about 15 EUR less, slower, <= 1.5 kg);
fewer part types (1.53 USD per unique part: merging resistor values in A1 saves about 10 EUR).
With a new layout only: all parts on one side -> Economic PCBA (about 40 EUR less).
Estimate with coupons + cheaper shipping: **about 200-215 EUR** instead of 304 (5 PCBs, 2 assembled, incl. VAT).

## Live JLC quote in the owner's account (2026-11-29, DEV gerbers + jlc-a6-dev BOM / CPL, NOT saved to the cart)
JLC read the gerbers as a 6-layer 21.41 x 31.36 board. Options: 0.8 mm, FR4 TG155, ENIG 1U", epoxy filled + capped vias (free),
min via 0.2 / 0.35 (+ mandatory 4-wire Kelvin test), confirm production file, 5 PCBs; Standard PCBA both sides, 2 boards, JLC edge
rails, confirm parts placement.
| Line | EUR |
|---|---|
| PCB (special offer 29.23, ENIG 15.71, TG155 3.13, 0.2 mm via 15.68, Kelvin test 15.42, confirm file 0.96, ...) | 80.21 |
| PCBA setup / stencil | 47.05 / 15.11 |
| Components, 37 lines incl. attrition (STM32C011 excluded: stock 0) | 51.03 |
| Feeder loading (extended parts) | 50.97 |
| PCB assembly fixture | 15.11 |
| X-ray (HJ-840 LGA) / hand soldering (USB-C shell legs) / SMT / placement confirm / manual / packing | 3.01 / 3.30 / 2.12 / 0.41 / 0.16 / 0.46 |
| **Total without shipping and VAT** | **268.93** |
+ STM32C011 pre-order (5 pcs, about 9 EUR), shipping (DHL 21.20 or Global Standard Direct Line), import VAT 19 %:
**about 355 EUR** without coupons (the 304 EUR estimate missed the fixture, X-ray, hand soldering and parts attrition);
with the Black Friday coupons (PCB 6-32L 40 USD, PCBA 15-30 USD, parts 15 USD) and the cheaper shipping about 270-290 EUR.
JLC checks: BOM matched 37 / 38 (5 rows only flagged for mixed designator prefixes, correct parts; USB-C "difficult part, reviewed
after ordering"; AND3 C54929506 3D model made after payment, +1 day). 3D placement preview top + bottom: every part on its pads,
pin 1 / polarity consistent (U1, U3, U5, U6, U7A/B, U8, U10, U20, Q1, QBA, U32-U34), SW2 lever toward the lock pin, J2 opening toward
the plug side; J3 (AVX IDC) has no JLC 3D model (placeholder): checked in JLC's placement confirmation. No DFM error shown on upload.

### Cheaper without a redesign (checked 2026-11-29 against the live quote)
| Lever | Saving (EUR, before VAT) | Note |
|---|---|---|
| OSP instead of ENIG | 15.71 | JLC offers OSP on this 6-layer board (it was the default); flat finish, fine for the LGA / QFN parts; only the 3 spare bare PCBs age |
| FR4 TG135 instead of TG155 | 3.13 | JLC's standard material, fine for two reflow passes |
| Global Standard Direct Line instead of DHL Express | about 15 | slower; check the price at checkout |
| Black Friday coupons (to 2 Dec) | about 60-80 | PCB 6-32L 40 USD, PCBA 15 / flash 30 USD, parts 15 USD (maybe usable on the STM32 pre-order) |
| 0.25 mm via drills instead of 0.20 (would drop the 0.2 mm via fee 15.68 + 4-wire test 15.42) | **not possible without re-routing** | KiCad DRC on a scratch copy: 199 hole-clearance violations (hole edge < 0.2 mm to other copper) |
The STM32C011F4U6TR cannot be sourced inside the PCBA order (JLC part search: no idle stock, no other source in the dialog): JLC
pre-order (5 pcs) first, or a redesign to the in-stock TSSOP-20 STM32C011F6P6 (C5456198, 6316 pcs; larger footprint, re-place + re-route).
Estimate with OSP + TG135 + cheaper shipping + coupons + STM32 pre-order: **about 220-240 EUR incl. VAT** (instead of about 355).

## Board order checklist (prepared 2026-11-29 in the owner's JLC account; nothing paid)
1. **STM32C011F4U6TR pre-order:** 5 pcs in the JLC parts cart (8.67 EUR, price confirmed within 48 h after payment, about 11 days).
   The owner pays it; the parts then land in "My Parts Lib".
2. **Coupons claimed** (Payments > Coupon): BF PCB 6-32L 36.54 EUR (PCB over 73.08, valid to 2026-12-18); PCBA flash 27.41 EUR
   (over 91.35, to 2026-12-13); BF PCBA 13.70 and BF PCBA Parts 13.70 (over 91.35, to 2026-12-18); new-user PCB 5.48 / SMT 9.14 /
   shipping 9.14 (to 2026-12-28). Usually one coupon per order line: use PCB 6-32L + PCBA flash.
3. **Quote "openpatch-cart-a-gerbers"** (saved PCBA quote, DEV gerbers + jlc-a6-dev BOM / CPL): when the STM32 is in the parts lib,
   open it, in the BOM step pick U30 from "My Inventory", and set **ENIG** again: OSP is 15.78 EUR cheaper (64.43 vs 80.21) but puts
   the PCB under the 73.08 minimum of the 36.54 EUR coupon (ENIG with coupon 43.67). Keep: 6 layers, 0.8 mm, TG155 (forced by the
   0.2 mm vias), epoxy filled + capped vias, confirm production file, 2 boards both sides, confirm parts placement.
4. **Shipping EuroPacket 5.02 EUR** (4-7 days; Global Standard 1.37 is limited to 150 USD value; DHL Express 21.20).
Expected: PCB 43.67 + PCBA 161.32 (188.73 - 27.41) + U30 feeder about 1.4 + STM32 8.67 + shipping 5.02 = **about 220 EUR before
import VAT, about 262 EUR with 19 % VAT** (instead of about 355 EUR).
