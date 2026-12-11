# PX4 notes

How hangar vehicles use PX4, and the open questions for the EDF lander.

## Why PX4

The flight controller is a **Pixhawk 6C Mini** (STM32H7 microcontroller with
IMUs, barometer, PWM outputs and RC input on board). PX4 runs on it and gives us:

- sensor drivers, RC input and motor/servo outputs;
- arming, failsafes and a kill switch input;
- flight logs (`.ulg` files) and the QGroundControl ground station;
- software-in-the-loop simulation (SITL), so the same firmware runs on a PC.

A Raspberry Pi on its own was considered and rejected for flight control: Linux
is not real-time, a hung Pi can leave the motors at their last command, and every
driver would have to be written from scratch. A Pi may join later as a
**companion computer** (slow tasks such as vision and mission logic), talking to
the Pixhawk over a serial link.

## Plan

1. **Stock PX4, tethered.** Fly the lander on PX4's own controllers to check the
   hardware: thrust, vane authority, vibration, sensor noise. This may need a
   custom actuator-allocation setup for the vanes.
2. **Our own module.** A PX4 module (C++) that links `algorithms/` through a thin
   adapter in `common/`, replacing PX4's attitude control and allocation for this
   vehicle. It will be a single out-of-tree module in `common/px4/`, shared by all
   vehicles, with the vehicle's config chosen at build time. Swap in one loop at a time (attitude, then altitude, then position)
   and compare against stock behaviour.
3. **Companion computer** once hover is solid.

## Outputs on the 6C Mini

The board has 14 outputs on two rails, and they are not all equal: only some
can speak DShot. Pinout: [`hardware/flight_controllers/pixhawk_6c_mini.md`](../hardware/flight_controllers/pixhawk_6c_mini.md).

| Port | Count | Driven by | DShot? | Timer groups |
|---|---|---|---|---|
| **AUX OUT** (FMU PWM OUT) | 6 | Main processor (STM32H7, the FMU) | Yes | AUX 1–4 (Timer1), AUX 5–6 (Timer4) |
| **MAIN OUT** (I/O PWM OUT) | 8 | IO co-processor (PX4IO) | No, PWM only | — |

Terms:

- **ESC** (electronic speed controller): drives one fan motor from a throttle
  command.
- **PWM**: the classic servo signal, a pulse of 1000–2000 µs repeated at a set
  rate (50 Hz for most servos, up to about 400 Hz for ESCs).
- **DShot**: a digital ESC protocol (DShot600 is 600 kbit/s). There is no pulse
  timing to calibrate, and with some ESCs it can report fan speed back. PX4 needs
  DMA (direct memory access) on the timer that drives the pins, and in
  `boards/px4/fmu-v6c/src/timer_config.cpp` only Timer1 and Timer4 have it. Those
  two timers drive FMU channels 1–6. The MAIN rail comes from the IO
  co-processor, which only does PWM.
- **Timer group**: outputs driven by one hardware timer share one protocol and
  one rate. AUX 1–4 must all be DShot or all be PWM; the same goes for AUX 5–6.

Worked example for a vehicle with 4 DShot ESCs: put them on AUX 1–4 (one
group, DShot600). That leaves AUX 5–6 and MAIN 1–8, 10 outputs in total, for
servos at 50 Hz PWM. Up to 6 ESCs can use DShot; any more would have to use
PWM on MAIN.

The EDF lander as chosen (one fan, four vanes): its
[Freewing 120 A ESC](../hardware/propulsion/freewing_120a_esc.md) takes PWM
only, not DShot. It goes on AUX 1 anyway, so a DShot ESC can replace it later
without rewiring. AUX 1–4 share a timer, so AUX 2–4 must then run PWM at the
ESC's rate; the four vane servos go on MAIN 1–4 at 50 Hz instead.

Check on the bench before wiring the ESCs:

1. **AUX mapping.** The `fmu-v6c` firmware defines 8 FMU channels, and the Mini
   brings out 6. We assume AUX 1–6 are FMU channels 1–6. Confirm it with
   QGroundControl's actuator test, using one servo and **no fans or ESCs
   connected**.
2. **Servo power.** `VDD_SERVO` is an input, so the board does not power servos.
   Fit a BEC (a 5–6 V regulator sized for all the vane servos together) to the
   servo rail.

## Open questions (EDF lander)

- **Allocation:** how can PX4's control allocator describe jet vanes? Vane force
  depends on the fan's exhaust speed, so it changes with throttle; check whether
  the allocator supports that or whether step 1 needs our own allocation.
- **Fan lag:** EDF thrust responds to a throttle change after roughly 0.1–0.3 s.
  Does stock PX4 hover tolerably with that lag, or are gains and filters needed
  from day one?

A local PX4 checkout is at `~/repo/PX4-Autopilot` for reading source.
