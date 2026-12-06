# Final parts order (checked 2026-11-09)

One order, one shop, so postage is paid once. Everything below was seen on the shop's own pages on the day
(stock and prices change). Delivery cost was **not** checked: look at it at checkout. The shop is
Switch Electronics (UK, Hull); the MOSFET is the genuine Infineon part with 5-star reviews on its page.

**Update 2026-11-13: the power circuit was built and proved on the breadboard, and the parts arrived and are on the two stripboards.** (More solder was ordered 2026-11-13; the diode and the genuine microSD card are still not fitted or bought.) Original note: this is for the power circuit described in [power-research.md](power-research.md). Buy spares.

| Qty | Part | Why | Link |
|---|---|---|---|
| 4 | **IRLZ44NPBF** logic-level N-channel MOSFET, TO-220 (£1.64 each, 43 in stock) | 2 needed (master switch, DFPlayer switch), 2 spares | https://www.switchelectronics.co.uk/products/irlz44npbf-mosfet-n-channel-transistor-47a-55v-to-220 |
| 10 | 470 uF 25 V radial electrolytic capacitor (£0.17 each, 5,620 in stock). **Shop minimum is 10**; only 1 or 2 are needed | smooths dips so the Pico doesn't reset | https://www.switchelectronics.co.uk/products/470uf-25v-radial-aluminium-electrolytic-capacitor-20 |
| 1 | 64 x 95 mm stripboard, 2.54 mm (£1.61) | permanent copy of the circuit; buy both sizes until the fit check is done | https://www.switchelectronics.co.uk/products/64-x-95mm-stripboard-2-54mm-pitch |
| 1 | 25 x 64 mm stripboard, 2.54 mm (£0.80) | the small option | https://www.switchelectronics.co.uk/products/25-x-64mm-stripboard-2-54mm-pitch |
| 5 | 20-way single-row PCB socket, 2.54 mm (£0.52 each). **Shop minimum is 5**; 2 are needed for the Pico | the Pico plugs into these (removable) | https://www.switchelectronics.co.uk/products/20-way-single-row-pcb-socket-2-54mm |
| 1 | 40-way single-row PCB socket, 2.54 mm | cut into pieces for the DFPlayer and for the toy-wire plugs | https://www.switchelectronics.co.uk/products/40-way-single-row-pcb-socket-2-54mm |
| 2 | **1N5822 Schottky diode, 3 A 40 V** (about £0.10 each, 4,675 in stock), optional | in series with the battery's + wire into the Pico's VSYS pin, so USB can never push current back into the alkaline batteries (the Pico has no protection against that). Costs about 0.35 V of battery voltage | https://www.switchelectronics.co.uk/products/1n5822-schottky-diode-3a-40v |
| 0 | ~~160 pcs heat shrink assortment~~ (skip: it is £8.24 and only 2 were left; tape is fine) | | https://www.switchelectronics.co.uk/products/160pcs-heat-shrink-assortment-2-1 |

## Already owned: no need to buy

- **Resistors.** The AliExpress "1/4 W 1% resistor kit, 30 values x 20 = 600 pcs" has 10R, 22R, 47R, 100R, 150R, 200R, 220R, 270R,
  330R, 470R, 510R, 680R, 1K, 2K, 2K2, 3K3, 4K7, 5K1, 6K8, 10K, 20K, 47K, 51K, 68K, 100K, 220K, 300K, 470K, 680K, 1M. That covers the 100k and
  10k pull-downs and the LED resistors (220R, 330R, 470R). **Check the values you use with the multimeter first**
  (marketplace kits can be mislabelled), for example a "10K" should read about 10.0 K on the 200K setting.

## Not in this order

- **A genuine microSD card, 16 to 32 GB** (SanDisk or Samsung, sold and shipped by a big retailer, not a marketplace seller).
  The current card is fake.
- **Fresh alkaline AA batteries** for the gift. Alkaline only; never lithium.
- **Wire:** the leftover breadboard jumpers are enough for the stripboard links.
- **A spare DFPlayer Mini** (optional insurance; not researched).

## Cart check (the user's cart, 2026-11-09)

The cart showed one of everything (subtotal £8.51) and was **invalid**: minimum 10 of the capacitor and minimum 5 of
the 20-way socket. It was also **missing the 100k and 10k resistor packs**, and the MOSFET quantity was 1, not 4.
Corrected cart: 4 MOSFETs (£6.56), 220R pack, 470R pack, 100k pack, 10k pack, 10 capacitors (£1.70), both stripboards
(£2.41), 5 x 20-way sockets (£2.60), 1 x 40-way socket (£0.79): about **£20 before delivery** (the 100k and 10k packs
assumed to cost the same £1.49 as the 220R and 470R packs).

**Second cart check:** the cart then held 100k, 220R, 470R, 10 capacitors, both stripboards, 5 x 20-way and 1 x 40-way
sockets and **one** MOSFET (line £1.64, should be 4 for £6.56). The 10k pack was sold out, so it was replaced above.

**Final cart after finding the resistor kit:** 4 MOSFETs (£6.56), 10 capacitors (£1.68), both stripboards (£2.41),
5 x 20-way sockets (£2.58), 1 x 40-way socket (£0.79): about **£14 before delivery**. No resistor packs.

**Third cart check (2026-11-09):** valid, subtotal £14.04: 4 MOSFETs (£6.58), 10 capacitors, both stripboards, 5 x 20-way and 1 x 40-way sockets.

## The toy's lights (D1 and D2)

**Confirmed on 2026-11-08:** both D1 and D2 light from the meter's diode test (about 1 mA), so they are low-voltage LEDs.
Polarity is still to be noted (the old board's resistors are gone). A single
red or yellow LED (about 2 V) can run straight from a Pico pin through a 220 to 470 ohm resistor (a few mA). White,
blue or several in series need more than 3.3 V, so the 4.5 V battery would feed them through a spare MOSFET
(there are two spares in this order) switched by a Pico pin. See `STATUS.md` (optional lights).

## Caveats

- The IRLZ44N's datasheet gives its on-resistance at a 4 V gate and above; the DFPlayer switch will be driven
  at 3.3 V by the Pico. The current is small (a few hundred milliamps at most), so I expect it to be fine, but
  that is an estimate, not a test. That is why there are spares.
- The socket strips are listed as "single row PCB socket". Check they can be cut between pins (most can) when they arrive.
- Whether either stripboard fits inside the toy is unknown until the fit check.
