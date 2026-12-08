# CBPi4 IP Address Plugin

Shows the IP address of the Raspberry Pi as text on the CraftBeerPi 4 dashboard.

The plugin adds a sensor type **IPAddressSensor**. It reports a text value
instead of a number, so the dashboard shows e.g. `192.168.1.42`.

## Requirements
- CraftBeerPi 4 server with UI version 0.3.10 or newer (needed for text sensors)

## Installation

```bash
pip install https://github.com/Luitdesign/cbpi4-IPAddress/archive/main.zip
```

(add `--break-system-packages` or use your cbpi venv, depending on how CBPi is installed)

Then restart CraftBeerPi: `sudo systemctl restart craftbeerpi`

## Setup
1. Go to **Hardware → Sensors → Add**, choose type **IPAddressSensor**.
2. Parameters:
   - **Mode**
     - `Auto` – the address the Pi uses for the network (default)
     - `Interface` – the address of one interface (set below)
     - `All` – every IPv4 address, comma separated (e.g. LAN + WiFi)
   - **Interface** – only for Mode `Interface`, e.g. `wlan0` or `eth0`
   - **Interval** – seconds between checks (default 30, minimum 5)
   - **Prefix** – optional text in front of the address, e.g. `IP: `
3. On the dashboard, add a **Sensor** widget and select this sensor.
4. Optional: enable actions on the widget to get a **Refresh** action.

If no address is found the sensor shows `no IP`.

## Changelog
- 08.12.26: (0.1.1) Address shows right after a CraftBeerPi restart or page reload (was `---` for up to 30 s); retries every 5 s while the network is still starting
- 07.12.26: (0.1.0) Initial version
