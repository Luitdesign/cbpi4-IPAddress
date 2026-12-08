# -*- coding: utf-8 -*-
"""
CraftBeerPi 4 plugin: shows the IP address of the Raspberry Pi as text
on the dashboard.

It registers a sensor type "IPAddressSensor". The sensor reports a string
(DataType.STRING), so the dashboard shows e.g. "192.168.1.42" instead of
a number.
"""
import asyncio
import fcntl
import logging
import socket
import struct
import subprocess

from cbpi.api import *
from cbpi.api.dataclasses import DataType

logger = logging.getLogger(__name__)

SIOCGIFADDR = 0x8915  # Linux ioctl: get the IPv4 address of an interface
NO_IP = "no IP"
UI_PUSH_SECONDS = 2   # how often the current value is sent to the dashboard
RETRY_NO_IP = 5       # re-check this often while no address is found


def ip_of_interface(interface):
    """IPv4 address of one interface (e.g. 'wlan0' or 'eth0'), or None."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            packed = struct.pack("256s", interface[:15].encode("utf-8"))
            return socket.inet_ntoa(fcntl.ioctl(s.fileno(), SIOCGIFADDR, packed)[20:24])
    except OSError:
        return None  # interface missing or has no address


def ip_of_default_route():
    """IPv4 address the Pi uses to reach the network, or None.

    Connecting a UDP socket sends no packets; it only makes the kernel
    choose the outgoing interface and source address.
    """
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            return None if ip.startswith("127.") else ip
    except OSError:
        return None


def all_ips():
    """All IPv4 addresses of the Pi (output of 'hostname -I'), or []."""
    try:
        out = subprocess.run(["hostname", "-I"], capture_output=True,
                             text=True, timeout=5).stdout
        return [a for a in out.split() if ":" not in a]  # IPv4 only
    except Exception:
        return []


@parameters([
    Property.Select(label="Mode", options=["Auto", "Interface", "All"],
                    description="Auto: address used for the network. "
                                "Interface: address of the interface below. "
                                "All: every IPv4 address of the Pi."),
    Property.Text(label="Interface", configurable=True, default_value="wlan0",
                  description="Only for Mode 'Interface', e.g. wlan0 or eth0"),
    Property.Number(label="Interval", configurable=True, default_value=30,
                    description="Seconds between checks (default 30)"),
    Property.Text(label="Prefix", configurable=True, default_value="",
                  description="Optional text before the address, e.g. 'IP: '"),
])
class IPAddressSensor(CBPiSensor):

    def __init__(self, cbpi, id, props):
        super(IPAddressSensor, self).__init__(cbpi, id, props)
        self.datatype = DataType.STRING  # show text on the dashboard
        self.value = NO_IP
        self.mode = self.props.get("Mode", "Auto") or "Auto"
        self.interface = (self.props.get("Interface", "wlan0") or "wlan0").strip()
        self.prefix = self.props.get("Prefix", "") or ""
        try:
            self.interval = max(5, int(float(self.props.get("Interval", 30) or 30)))
        except (TypeError, ValueError):
            self.interval = 30

    def read_ip(self):
        if self.mode == "Interface":
            ip = ip_of_interface(self.interface)
        elif self.mode == "All":
            ip = ", ".join(all_ips()) or None
        else:  # Auto
            ip = ip_of_default_route() or (all_ips() or [None])[0]
        return self.prefix + ip if ip else self.prefix + NO_IP

    @action(key="Refresh", parameters=[])
    async def refresh(self, **kwargs):
        """Re-read the address now (action menu on the dashboard)."""
        self.value = await asyncio.get_event_loop().run_in_executor(None, self.read_ip)
        self.push_update(self.value)

    async def run(self):
        last = None
        next_read = 0.0
        loop = asyncio.get_event_loop()
        while self.running is True:
            try:
                now = loop.time()
                if now >= next_read:
                    self.value = await loop.run_in_executor(None, self.read_ip)
                    if self.value != last:
                        logger.info("IPAddressSensor %s: %s", self.id, self.value)
                        self.push_update(self.value)  # UI + MQTT on change
                        last = self.value
                    # No address yet (network still starting): try again soon.
                    found = not self.value.endswith(NO_IP)
                    next_read = now + (self.interval if found else RETRY_NO_IP)
                # CraftBeerPi (<= 4.7) does not resend the last value to a
                # browser that (re)connects, so push to the UI often. This is
                # cheap: the IP is only re-read every Interval seconds.
                self.push_update(self.value, False)
            except Exception as e:
                logger.error("IPAddressSensor %s failed: %s", self.id, e)
            # No log_data(): the sensor logs are for numbers, not text.
            await asyncio.sleep(UI_PUSH_SECONDS)

    def get_state(self):
        return dict(value=self.value)


def setup(cbpi):
    """Called by CraftBeerPi at startup to register the plugin."""
    cbpi.plugin.register("IPAddressSensor", IPAddressSensor)
