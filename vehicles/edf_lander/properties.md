# EDF lander: properties

The parts on the lander and what each one weighs. This page is the working
sheet; [`vehicle.toml`](vehicle.toml) stays the single source of truth for the
numbers that code and PX4 read. When a total here changes, copy it there.

The core parts are chosen: one EDF, its ESC, an 8S battery and the flight
controller. The sizing study (`docs/plans/plan.md`, "EDF lander") works out the rest;
most other entries are TBD until then.

## Parts list

Every part on the vehicle, one row per kind of part. **Status** is one of:
*chosen* (decided), *candidate* (likely, not yet decided) or *TBD* (not yet
looked at). Link to a note in [`hardware/`](../../hardware/) where one exists.

| Qty | Part                            | Role                                                 | Note                                                                  | Status    |
| --- | ------------------------------- | ---------------------------------------------------- | --------------------------------------------------------------------- | --------- |
| 1   | Pixhawk 6C Mini                 | Flight controller, runs PX4                          | [hardware](../../hardware/flight_controllers/pixhawk_6c_mini.md)       | chosen    |
| 1   | Freewing 90 mm 12-blade EDF, 8S | Lift                                                 | [hardware](../../hardware/propulsion/freewing_90mm_8s.md)              | chosen    |
| 1   | Freewing 120 A ESC, 8S          | Drives the EDF, PWM throttle                         | [hardware](../../hardware/propulsion/freewing_120a_esc.md)             | chosen    |
| TBD | Vane servo                      | Moves one jet vane, PWM on MAIN                      |                                                                       | TBD       |
| TBD | Jet vane                        | Deflects fan exhaust to make torque                  |                                                                       | TBD       |
| 2   | LiPo battery, 4S, in series (8S) | Main power; capacity from sizing step 4             |                                                                       | chosen (8S) |
| 1   | BEC                             | Powers the servo rail                                |                                                                       | TBD       |
| 1   | Power module                    | Battery voltage and current to the flight controller |                                                                       | TBD       |
| 1   | Hardware kill switch            | Cuts motor power without the flight software         |                                                                       | TBD       |
| 1   | RC receiver                     | Pilot link                                           |                                                                       | TBD       |
| 1   | GPS / compass                   | Position and heading (free flight)                   |                                                                       | TBD       |
| 1   | Frame and landing legs          | Structure                                            |                                                                       | TBD       |
| —  | Wiring, connectors, fasteners   | Everything else                                      |                                                                       | TBD       |

## Mass budget

What each part weighs and the all-up total. The symbols are:

- **Unit mass** (g): mass of one part.
- **Total** (g): Qty × unit mass.
- **Source**: *measured* (weighed on a scale), *datasheet* or *estimate*.
  Replace estimates with measured values once the parts are on the bench.

| Group                | Item                          | Qty | Unit mass (g) | Total (g)     | Source                                                                                                                                                                                                                            |
| -------------------- | ----------------------------- | --- | ------------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Avionics             | Pixhawk 6C Mini               | 1   | 39.2          | 39.2          | [docs.px4.io/main/en/flight_controller/pixhawk6c_mini](https://docs.px4.io/main/en/flight_controller/pixhawk6c_mini)                                                                                                               |
| Avionics             | RC receiver                   | 1   | TBD           | TBD           |                                                                                                                                                                                                                                   |
| Avionics             | GPS / compass                 | 1   | TBD           | TBD           |                                                                                                                                                                                                                                   |
| Avionics             | Power module                  | 1   | TBD           | TBD           |                                                                                                                                                                                                                                   |
| **Avionics**   | **subtotal**            |     |               | **TBD** |                                                                                                                                                                                                                                   |
| Propulsion           | EDF                           | 1   | 552           | 552           | [www.porcupinerc.com/Freewing-90MM-12-BLADE-8S-POWER-SYSTEM-WITH-4075-KV1350-Inner-Runner-MOTOR-_p_3857.html](https://www.porcupinerc.com/Freewing-90MM-12-BLADE-8S-POWER-SYSTEM-WITH-4075-KV1350-Inner-Runner-MOTOR-_p_3857.html) |
| Propulsion           | ESC                           | 1   | TBD (weigh)   | TBD           | [manual](../../hardware/propulsion/freewing_120a_esc.md) gives no mass                                                                                                                                                                   |
| Propulsion           | Vane servo                    | TBD | TBD           | TBD           |                                                                                                                                                                                                                                   |
| Propulsion           | Jet vane                      | TBD | TBD           | TBD           |                                                                                                                                                                                                                                   |
| **Propulsion** | **subtotal**            |     |               | **TBD** |                                                                                                                                                                                                                                   |
| Power                | LiPo battery                  | 2   | TBD           | TBD           |                                                                                                                                                                                                                                   |
| Power                | BEC                           | 1   | TBD           | TBD           |                                                                                                                                                                                                                                   |
| Power                | Kill switch                   | 1   | TBD           | TBD           |                                                                                                                                                                                                                                   |
| **Power**      | **subtotal**            |     |               | **TBD** |                                                                                                                                                                                                                                   |
| Structure            | Frame and landing legs        | 1   | TBD           | TBD           |                                                                                                                                                                                                                                   |
| Structure            | Wiring, connectors, fasteners | —  | TBD           | TBD           |                                                                                                                                                                                                                                   |
| **Structure**  | **subtotal**            |     |               | **TBD** |                                                                                                                                                                                                                                   |
| **All-up**     | **total**               |     |               | **TBD** |                                                                                                                                                                                                                                   |

### From the table to `vehicle.toml`

The all-up total, including the battery, goes into `[mass] mass` in
`vehicle.toml`, in kilograms:

    mass (kg) = all-up total (g) / 1000

Worked example with made-up numbers (not the lander's): a row with Qty 4 and
unit mass 500 g has a total of 4 × 500 g = 2000 g. If the four subtotals are
300 g, 2600 g, 1300 g and 800 g, the all-up total is
300 + 2600 + 1300 + 800 = 5000 g, so `mass = 5.0`.
