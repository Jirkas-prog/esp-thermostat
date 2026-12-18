# Wiring guide — revision 1, 29 October 2026

[Open the wiring overview](ZAPOJENI.svg). The drawing shows the low-voltage signals
and the operating principle of the power circuits. It does not specify the exact
5 V relay, pump ratings, circuit protection or stove manufacturer's requirements.
An electrician must check the final mains wiring and component ratings before
assembly. During development, use a test load at a safe low voltage.

## 1. Two independent control channels

Each channel has its own 5 V supply, ESP32 board, probe and relay driver.
**Keep the outputs of the two 5 V supplies separate.** Each channel has its own GND
and 3.3 V rail. Never power a coil from a GPIO pin or the board's 3.3 V regulator.
Use USB and external 5 V power together only after verifying that the circuit
prevents current from feeding back into USB.

Isolate the UART with a dual-channel digital isolator that has one channel in each
direction. One example is the **TI ISO7721 with a HIGH default output**. Avoid the
F variant, which defaults to LOW. Power each side from its own 3.3 V rail and use
a package and module with a documented pinout. Keep GND_A and GND_B separate at
the isolator. A HIGH default preserves the idle UART level. The timeout and echo
frame checks still detect a fault or loss of communication.

Use the following connections for a short link within a single enclosure.

| Side A | Direction through the isolator | Side B |
|---|---|---|
| GPIO21 TX | A → B | GPIO17 RX (XIAO D7) |
| GPIO22 RX | A ← B | GPIO16 TX (XIAO D6) |
| 3V3_A / GND_A | Left-side supply | No direct connection to GND_B |
| No direct connection to 3V3_B | Right-side supply | 3V3_B / GND_B |

Place a 100 nF decoupling capacitor at the supply pins on each side. For a longer
cable outside the enclosure, use a suitable **galvanically isolated full-duplex
UART-to-RS-422 converter** with the correct termination. The firmware does not
provide DE control for half-duplex RS-485. A direct UART link with a shared ground
is possible for testing, but reduces isolation between supply faults.

## 2. GPIO assignments

All numbers refer to **chip GPIOs**, independent of the order of the connector pins.
Use the original T-Display. The T-Display-S3 has a different pinout. Check the
markings on your board before assembly.

| Function | T-Display A | XIAO C6 B | C3-DevKitM-1 A (alternative) |
|---|---:|---:|---:|
| DS18B20 DATA | 27 | 0 / D0 | 3 |
| Relay IN / H-bridge IN1 | 25 | 1 / D1 | 4 |
| H-bridge IN2 | 26 | 2 / D2 | 5 |
| H-bridge nSLEEP / pulse EN | 17 | 21 / D3 | 6 |
| UART TX to the other board | 21 | 16 / D6 | 20 |
| UART RX from the other board | 22 | 17 / D7 | 21 |
| External watchdog WDI | 13 | 18 / D10 | 7 |
| TTP224 Q1 lock | 32 | — | — |
| TTP224 Q2 − | 33 | — | — |
| TTP224 Q3 + | 36 | — | — |
| TTP224 Q4 save | 39 | — | — |

The T-Display LCD is already wired to MOSI19, CLK18, CS5, DC16, RESET23 and BL4.
GPIO34 measures the board supply. GPIO35/0 serve the built-in buttons and are
unavailable for the TTP224. On the XIAO C6, the firmware controls the RF switch
on GPIO3 and GPIO14. On the C3, the console runs over native USB Serial/JTAG,
leaving GPIO20/21 dedicated to the other board.

## 3. DS18B20 probes

Connect each probe to just one board.

- Connect red VCC to **that board's 3.3 V rail** and black GND to its ground.
- Connect yellow DATA to the DATA GPIO in the table. Check the actual wire colors.
- Pull DATA up to the same 3.3 V rail through about 4.7 kΩ. Check whether the
  adapter already has a pull-up before fitting another one. Never pull up to 5 V.
- Use all three wires. The firmware does not support parasitic power.
- Keep DQ short and away from switched power cables. Fit 100 nF between VCC and
  GND at the adapter.
- The firmware allows exactly one sensor per bus, checks the CRC, binds the
  sensor's ROM ID and requires three valid readings after a fault. It rejects the
  85 °C reset value unless a conversion has finished and the TH/TL registers
  contain a valid operating marker.

The chip is rated for −55 to +125 °C. A “waterproof” label **does not establish**
the temperature, pressure or long-term durability limits of the cable, seal and
probe in your heat exchanger. Use a suitable thermowell and check the documented
limits of the complete probe. A water probe is unsuitable for flames, flue gases
or stove surfaces that reach hundreds of degrees.

## 4. Preferred 5 V monostable relay

Use a separate circuit on each board. The diagram shows a bare relay and can also
be implemented with an electrically equivalent driver.

```text
+5V_i ---- coil K_i ----- drain Q_i (logic-level N-MOSFET)
  |                       source ---- GND_i
  +----|<|-----------------+
       D_i: cathode at +5 V, anode at drain

GPIO RELAY1 ---- 100 ohm ---- gate Q_i
                              |
                             10k
                              |
                             GND_i
```

Choose Q with a documented low RDS(on) at 2.5–3.3 V, a suitable VDS rating and
enough margin for coil current. Select the flyback diode for the relay's coil
current and stored energy. For faster release, the designer may use a diode with
a Zener clamp in place of a simple diode. Add local filtering on the 5 V rail,
such as 100 nF plus bulk capacitance chosen according to the supply and measured
behavior. The coil flyback diode and motor contact suppression serve different
purposes.

In the default `relay_mode=0`, HIGH energizes the coil, opens the NC contact and
cuts power to the pump through that branch. LOW or an inactive GPIO releases the
coil and closes the NC contact. The two NC contacts are **in parallel**. The pump
stops only when both boards deliberately energize their coils. Mode `1` uses the
NO contact. A power failure then leaves that branch unable to start the pump, so
this mode is unsuitable for the installation described here.

Many off-the-shelf “5 V Arduino relay modules” are active LOW. An optocoupler
alone does not guarantee galvanic isolation. **Verify the module before using it
in place of this driver.** The 5 V rating applies to the coil. ESP32 logic still
requires 3.3 V.

## 5. Mains circuit principle

All branches share the same protected circuit.

```text
L from UPS -- protection --+-- COM K_A / NC --+-- Pump L
                          +-- COM K_B / NC --+
                          +-- emergency T ---+   T closes at high temperature
                          +-- manual ON -----+   AUTO / always ON, no remote OFF
N from the same circuit ------------------------- Pump N
PE ---------------------------------------------- Pump PE (uninterrupted)
```

Parallel contacts **do not increase the guaranteed current rating**. Each relay
must carry the full motor current, including startup, on its own. A 5/10 A
resistive load rating does not establish suitability for a motor or an electronic
circulation pump with high inrush current. Both COM terminals must use the same
protected circuit and phase. Never mix sources or phases. Never connect 230 V to
GND. Rate the emergency contact and manual bypass for the motor load too. A single
contactor downstream of both relays creates another common point of failure that
the design must address.

If WDI stops toggling, the external watchdog must cut power to the NC relay coil
in hardware. One option is a `CMD AND WD_OK` gate ahead of the MOSFET. WDI changes
state every 100 ms only after a control step. Set a timeout of about one second
and check startup, brownout, a short on WDI and a signal stuck HIGH or LOW. The
firmware cannot emulate this independent hardware. A reset watchdog cannot
replace an independent thermostat or a means of dissipating heat.

## 6. Alternative PE014F12 latching relay

**The PE014F12 has one polarized 12 V coil. A 5 V supply is unsuitable.** The
manufacturer specifies 650 Ω, 222 mW, a minimum 20 ms pulse and a duty cycle below
10%. The firmware defaults to 50 ms, accepts 20–200 ms and enforces at least 2.1 s
between pulses. It sends SET/ON at startup because it cannot determine the contact
position without an auxiliary contact. It cannot confirm that the contact moved.
A reset or power loss during a pulse leaves the result unknown.

The DRV8833 used in the lights project operates at **2.7–10.8 V**. Never connect
it to 12 V. Running the PE014F12 at reduced voltage cannot guarantee operation
across the full temperature range. One option for the PE014F12 is a **DRV8871**
on a verified module with a 12 V supply. Its operating range is 6.5–45 V and its
IN1/IN2 inputs accept 3.3 V logic. Select ILIM, decoupling and protection
components according to the data sheet.

| Signal | DRV8833 with a suitable low-voltage relay | DRV8871 with PE014F12 |
|---|---|---|
| RELAY1 | AIN1 | IN1 |
| RELAY2 | AIN2 | IN2 |
| RELAY_ENABLE | nSLEEP | External hardware pulse gate. The DRV8871 has no nSLEEP pin. |
| Outputs | AOUT1/AOUT2 across the coil | OUT1/OUT2 to coil terminals A1/A2 |
| Supply | Match the coil, 10.8 V maximum | 12 V, separate 5 V converter for the board |

IN1=1 and IN2=0 select ON. Reverse the polarity for OFF. Setting both to zero
disables the drive. On the F variant of the PE014F12, positive A1 and negative A2
select SET. Reverse them for RESET. Use COM–NO for the ON branch. Verify pin
orientation and numbering against the **bottom view** in the data sheet before
connecting a module.

Fit 10 kΩ pull-downs on the inputs. Connect the coil **between the two outputs**
and keep it isolated from GND. **Never place a conventional unidirectional
flyback diode across a bidirectionally driven coil.** Use the H-bridge protection
recommended by the manufacturer. A hardware one-shot must limit the drive time
independently because a software timer cannot cover a CPU or clock failure.
A latching branch needs an independent thermostat. Losing 12 V while the relay is
OFF cannot switch it back ON.

## 7. TTP224 and printed enclosure

Power the TTP224 from 3.3 V and connect Q1–Q4 as shown in the GPIO table. Add a
10 kΩ pull-down from each input to GND_A. GPIO36/39 have no internal pull-downs.
Select **momentary, active-HIGH outputs** and disable toggle mode. The controls
require this configuration. The module manufacturer specifies a response time of
60–200 ms. The firmware adds a 60 ms filter.

Mark the front panel with lock, −, + and save symbols. Test the thickness of the
nonconductive wall over the pads using the actual material and expected humidity
before printing a thick front panel. Keep conductive filament away from the
electrodes. Secure the board and cables and protect them against condensation.
The touch module cannot serve as a mains isolation barrier. A 3D print alone
provides no certified electrical or fire protection. Put mains terminals and
circuit protection in a separate, appropriately rated enclosure.
