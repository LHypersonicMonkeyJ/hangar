# Pixhawk 6C Mini

A small flight controller by Holybro: an STM32H7 main processor (the **FMU**,
flight management unit), a separate IO co-processor that drives the MAIN
outputs, IMUs and a barometer on board. It runs PX4 using the `px4_fmu-v6c`
firmware target.

Sources (check these for diagrams and the pin-1 location):

- Holybro's Pixhawk 6C Mini documentation, "Ports" page: <https://docs.holybro.com/>
- PX4 user guide: <https://docs.px4.io/main/en/flight_controller/pixhawk6c_mini.html>
- PX4 board code: `boards/px4/fmu-v6c/` in a PX4-Autopilot checkout

The tables below are our own summary of those sources.

## Key facts

| Item | Value |
|---|---|
| PWM outputs | 14: 8 MAIN (from the IO co-processor) + 6 AUX (from the FMU) |
| DShot outputs | AUX 1–6 only. See "Outputs" in [`docs/px4_notes.md`](../../docs/px4_notes.md). |
| Signal level | 3.3 V on all signal pins (outputs can be 5 V with a hardware mod) |
| Board power | 5 V into the **Power1** port from a power module ("brick") |
| Servo rail | `VDD_SERVO` is an **input**, 0–36 V on the pinout. The board does not power servos; add a BEC. |
| Connectors | JST GH 1.25 mm pitch, except where noted below |
| Mass | 39.2 g (PX4 user guide, "Specifications") |

## Ports

Each port lists its pins in order, starting at pin 1 (the red wire). "VCC" is the
5 V supply the board puts out on that port. Signals ending in `_TX` are outputs
from the board and `_RX` are inputs.

### Power and serial

| Port | Pins 1 → last | Notes |
|---|---|---|
| **Power1** (6 pins) | 5V in, 5V in, current sense, voltage sense, GND, GND | Battery current and voltage come in as 3.3 V analog signals from the power module |
| **TELEM1** (6 pins) | VCC, UART7_TX, UART7_RX, UART7_CTS, UART7_RTS, GND | Telemetry radio or companion computer |
| **TELEM2** (6 pins) | VCC, UART5_TX, UART5_RX, UART5_CTS, UART5_RTS, GND | Second telemetry link |
| **GPS1** (10 pins) | VCC, TX1, RX1, SCL1, SDA1, safety switch, safety switch LED, 3.3 V, buzzer−, GND | Standard Pixhawk GPS + safety switch + buzzer |
| **GPS2** (6 pins) | VCC, UART8_TX, UART8_RX, I2C2_SCL, I2C2_SDA, GND | Second GPS or another serial device |
| **I2C** (4 pins) | VCC, I2C2_SCL, I2C2_SDA, GND | Same I2C bus as GPS2 |
| **CAN1**, **CAN2** (4 pins each) | VCC, CAN_H, CAN_L, GND | DroneCAN devices |
| **FMU debug** (6 pins, JST SH 1 mm) | 3.3 V, USART3_TX, USART3_RX, SWD_IO, SWD_CK, GND | PX4 console (`USART3`) and SWD debugger |

### RC input

| Port | Pins | Notes |
|---|---|---|
| **DSM** (3 pins, JST ZH 1.5 mm) | 3.3 V, GND, DSM in | Spektrum/DSM receivers |
| **RC IN** (3-pin servo header) | Signal (SBUS/PPM in), 5 V, GND | Current boards |
| **PPM/SBUS** (5 pins, legacy boards) | 5 V, SBUS/PPM in, RSSI in, not connected, GND | Older board revision only |
| **RSSI** (3 pins) | 5 V, RSSI in, GND | Analog or PWM signal-strength input |

### Outputs

Both output rails are 3-pin servo headers: **S** (signal), **+** (`VDD_SERVO`),
**−** (GND).

| Port | Channels | Driven by | Protocols |
|---|---|---|---|
| **AUX OUT** (FMU PWM OUT) | 6 (`FMU_CH1`–`6`) | FMU | PWM, DShot |
| **MAIN OUT** (I/O PWM OUT) | 8 (`IO_CH1`–`8`) | IO co-processor | PWM only |
