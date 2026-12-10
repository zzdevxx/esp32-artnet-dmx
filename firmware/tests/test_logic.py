#!/usr/bin/env python3
"""Logic tests for the active ZZLIGHT firmware source (artnet_dmx_v5.txt).

Two layers:
1. Source assertions: regex checks that the production source still contains
   the exact protocol expressions and structures under test.
2. Mirror models: small Python reimplementations of source expressions
   (port-address composition, opcode decode, JSON escaping byte loop,
   broadcast-address math, pacing arithmetic, and a state-machine model of
   the loop reconnect branch). Mirror models document expected behavior;
   they do not replace hardware testing.

Exit code 0 means every check passed.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "artnet_dmx_v5.txt"
TEXT = SOURCE.read_text(encoding="utf-8", errors="strict")

FAILURES: list[str] = []
PASSES = 0


def check(name: str, condition: bool, detail: str = "") -> None:
    global PASSES
    if condition:
        PASSES += 1
        print(f"[PASS] {name}")
    else:
        FAILURES.append(name)
        suffix = f" :: {detail}" if detail else ""
        print(f"[FAIL] {name}{suffix}")


def has(pattern: str) -> bool:
    return re.search(pattern, TEXT) is not None


# ---------------------------------------------------------------------------
# 1. Source structure assertions
# ---------------------------------------------------------------------------

check("validate helper exists", has(r"static bool validateArtDmxLength\(uint16_t length, size_t availablePayload\)"))
check("validate bounds 2..512 even", "length >= 2 && length <= 512" in TEXT and "(length % 2) == 0" in TEXT)
check("target port-address is 0x0000", has(r"TARGET_PORT_ADDRESS = 0x0000"))
check(
    "port-address composition expression",
    has(r"\(\(uint16_t\)\(packetBuffer\[15\] & 0x7F\) << 8\) \| packetBuffer\[14\]"),
)
check("port-address gate against target", "incomingPortAddress != TARGET_PORT_ADDRESS" in TEXT)
check(
    "opcode little-endian extraction",
    has(r"packetBuffer\[8\] \| \(\(uint16_t\)packetBuffer\[9\] << 8\)"),
)
check("protocol version gate", "protVer < ARTNET_PROT_VER" in TEXT and has(r"#define ARTNET_PROT_VER\s+14"))
check("payload from packetSize", "packetSize - 18" in TEXT)
check("negative payload guard", "availablePayload < 0" in TEXT)
check("truncated datagram dropped", "packetTruncated" in TEXT)
check("dmx period constant", has(r"DMX_PERIOD_US = 23220"))
check("triple buffer pool", "dmx_buf_pool[3][512]" in TEXT)
check("wifi modem sleep disabled", "WiFi.setSleep(false)" in TEXT)
check("i2c timeout set", "Wire.setTimeOut(25)" in TEXT)

# Post-audit expectations (fail on the pre-fix source by design).
check("scan uses synchronous no-hidden args", "WiFi.scanNetworks(false, false)" in TEXT,
      "expected scanNetworks(false, false) on core 4.0.0 signature (async, show_hidden)")
check("udp drain budget present", "drainBudget" in TEXT)
check("reconnect branch covers disconnect display states",
      TEXT.count("currentState == S_WIFI_DISCONN1") >= 2,
      "loop reconnect logic must run while DISCONN1 is displayed")
check("ingestion covers disconnect display states",
      has(r"currentState == S_RUN \|\| currentState == S_AP_MODE \|\| currentState == S_WIFI_DISCONN1"))
check("dead state S_DEV_CONN removed", "S_DEV_CONN" not in TEXT)
check("dead state S_MOD_CONN2 removed", "S_MOD_CONN2" not in TEXT)
check("wifi-not-set screen wired at boot", "setScreenState(S_WIFI_ERR, 2000, S_AP_MODE)" in TEXT)
check("farewell delays lengthened", TEXT.count("delay(1500)") >= 2,
      "connect and reset handlers should show the farewell screen about 1.5 s")

# Security-audit round 2 expectations (fail on the pre-hardening source).
check("revision label is v5.3 in banner", "Versi v5.3" in TEXT and "(v5.3)" in TEXT)
check("no cors wildcard header", "Access-Control-Allow-Origin" not in TEXT)
check("origin guard helper exists", has(r"static bool requestOriginAllowed\(\)"))
check("mutating endpoints origin-guarded", TEXT.count("requestOriginAllowed()") >= 4,
      "definition plus connect/reset/reboot call sites")
check("artpoll reply goes to source port", "remotePort ? remotePort : ARTNET_PORT" in TEXT)
check("artpoll reply throttled", "lastArtPollReplyMs" in TEXT)
check("connect checks preferences write result", "writtenSsid" in TEXT)
check("ap status is truthful without stations", '"No Device"' in TEXT)

# ArtPollReply layout parsed from assignments (base offset 10 = IP, per
# Art-Net 4 PollReply layout verified against the qmsk/dmx reference struct:
# ID[8], OpCode[2], IP[4], Port[2], VersInfo[2], NetSwitch, SubSwitch, ...
assign: dict[str, str] = {}
for idx, expr in re.findall(r"reply\[(\d+)\]\s*=\s*([^;]+);", TEXT):
    assign[idx] = expr.strip()

expected_assign = {
    "8": "0x00", "9": "0x21",
    "10": "myIP[0]", "11": "myIP[1]", "12": "myIP[2]", "13": "myIP[3]",
    "16": "0x05", "17": "0x03",
    "20": "0x00", "21": "0xFF", "22": "0x00", "23": "0x08",
    "24": "0xF0", "25": "0x7F",
    "172": "0x00", "173": "0x01", "174": "0x80", "182": "0x80",
    "200": "0x02", "211": "0x01", "212": "0x08",
}
for idx, want in expected_assign.items():
    check(f"artpollreply byte {idx} == {want}", assign.get(idx) == want, f"got {assign.get(idx)!r}")

check("artpollreply port low byte", "ARTNET_PORT & 0xFF" in assign.get("14", ""))
check("artpollreply port high byte", "ARTNET_PORT >> 8" in assign.get("15", ""))
check("artpollreply netswitch expr", "TARGET_PORT_ADDRESS >> 8" in assign.get("18", "") and "& 0x7F" in assign.get("18", ""))
check("artpollreply subswitch expr", "TARGET_PORT_ADDRESS >> 4" in assign.get("19", "") and "& 0x0F" in assign.get("19", ""))
check("artpollreply swout expr", "TARGET_PORT_ADDRESS & 0x0F" in assign.get("190", ""))
check("artpollreply bindip bytes", all(assign.get(str(i)) == f"myIP[{i - 207}]" for i in range(207, 211)))
check("artpollreply size 239", has(r"uint8_t reply\[239\]"))
check("artpollreply shortname at 26 len 17", has(r'strncpy\(\(char\*\)&reply\[26\], "ZZLIGHT NODE", 17\)'))
check("artpollreply longname at 44 len 63", has(r"strncpy\(\(char\*\)&reply\[44\],.*63\)"))
check("artpollreply nodereport at 108 len 63", has(r"strncpy\(\(char\*\)&reply\[108\],.*63\)"))
check("artpollreply mac at 201", has(r"memcpy\(&reply\[201\], mac, 6\)"))

# ---------------------------------------------------------------------------
# 2. Mirror-model functional tests
# ---------------------------------------------------------------------------

def port_address(byte14_subuni: int, byte15_net: int) -> int:
    return ((byte15_net & 0x7F) << 8) | byte14_subuni


check("model port-address universe 0 net 0", port_address(0x00, 0x00) == 0x0000)
check("model port-address universe 1 rejected", port_address(0x01, 0x00) != 0x0000)
check("model port-address subnet 1 rejected", port_address(0x10, 0x00) != 0x0000)
check("model port-address net 1 rejected", port_address(0x00, 0x01) != 0x0000)
check("model port-address net high bit masked", port_address(0x00, 0x81) == 0x0100)


def opcode_le(b8: int, b9: int) -> int:
    return b8 | (b9 << 8)


check("model opcode dmx", opcode_le(0x00, 0x50) == 0x5000)
check("model opcode poll", opcode_le(0x00, 0x21) == 0x2100)
check("model opcode swapped rejected", opcode_le(0x50, 0x00) != 0x5000)


def validate_len(length: int, available: int) -> bool:
    return 2 <= length <= 512 and length <= available and length % 2 == 0


check("model len min ok", validate_len(2, 2))
check("model len max ok", validate_len(512, 512))
check("model len odd rejected", not validate_len(3, 3))
check("model len zero rejected", not validate_len(0, 0))
check("model len 514 rejected", not validate_len(514, 514))
check("model len beyond payload rejected", not validate_len(512, 256))


def json_escape_mirror(data: bytes) -> str:
    out = ""
    for c in data:
        if c == 0x22:
            out += '\\"'
        elif c == 0x5C:
            out += "\\\\"
        elif c == 0x08:
            out += "\\b"
        elif c == 0x0C:
            out += "\\f"
        elif c == 0x0A:
            out += "\\n"
        elif c == 0x0D:
            out += "\\r"
        elif c == 0x09:
            out += "\\t"
        elif c < 32:
            out += f"\\u{c:04x}"
        else:
            out += chr(c)
    return out


check("model json quote escaped", json_escape_mirror(b'a"b') == 'a\\"b')
check("model json backslash escaped", json_escape_mirror(b"a\\b") == "a\\\\b")
check("model json newline escaped", json_escape_mirror(b"a\nb") == "a\\nb")
check("model json control unicode", json_escape_mirror(bytes([1])) == "\\u0001")
check("model json plain passes", json_escape_mirror(b"MyWiFi-5G") == "MyWiFi-5G")


def broadcast_ip(ip: tuple[int, ...], mask: tuple[int, ...]) -> tuple[int, ...]:
    return tuple((ip[i] | (~mask[i] & 0xFF)) & 0xFF for i in range(4))


check(
    "model broadcast /24",
    broadcast_ip((192, 168, 1, 50), (255, 255, 255, 0)) == (192, 168, 1, 255),
)
check(
    "model broadcast /25",
    broadcast_ip((10, 0, 0, 130), (255, 255, 255, 128)) == (10, 0, 0, 255),
)

# Pacing arithmetic (code-derived).
frame_tx_us = 513 * 10 * 1_000_000 // 250_000  # 513 bytes, 8N2 = 10 bit/byte
check("model frame tx fits period", frame_tx_us == 20520 and frame_tx_us < 23220)
break_low_us = 9 * 1_000_000 / 96_000  # start bit + 8 data bits low at 96 kbaud
check("model break low >= 88 us spec", break_low_us >= 88.0)
mab_us = 2 * 1_000_000 / 96_000  # two stop bits at 96 kbaud before 250 kbaud byte
check("model mab >= 8 us spec", mab_us >= 8.0)


# ---------------------------------------------------------------------------
# 3. Reconnect state-machine model (abstracted loop branch structure)
# ---------------------------------------------------------------------------

def simulate(gate_includes_disconn: bool, disconnect_at: int = 2, restore_at: int = 45, horizon: int = 70):
    state = "RUN"
    lost_since: int | None = None
    fallback_at: int | None = None
    visited: set[str] = set()
    for t in range(horizon):
        connected = not (disconnect_at <= t < restore_at)
        gated = state == "RUN" or (gate_includes_disconn and state in ("DISCONN1", "DISCONN2"))
        if gated:
            if not connected:
                if lost_since is None:
                    lost_since = t
                    state = "DISCONN1"
                if state == "DISCONN1" and lost_since is not None and t - lost_since > 30:
                    state = "DISCONN2"
                    fallback_at = t + 2
                elif state == "DISCONN2" and fallback_at is not None and t >= fallback_at:
                    state = "AP"
            else:
                if lost_since is not None:
                    lost_since = None
                    state = "RUN"
        if state == "AP" and connected:  # AP auto-heal branch
            state = "RUN"
            lost_since = None
        visited.add(state)
    return state, visited


old_final, old_visited = simulate(gate_includes_disconn=False)
check("model old gate traps in DISCONN1 (regression documented)", old_final == "DISCONN1")
check("model old gate never reaches fallback", "DISCONN2" not in old_visited and "AP" not in old_visited)

new_final, new_visited = simulate(gate_includes_disconn=True)
check("model fixed gate reaches fallback AP", "DISCONN2" in new_visited and "AP" in new_visited)
check("model fixed gate recovers to RUN", new_final == "RUN")

brief_old_final, _ = simulate(gate_includes_disconn=False, disconnect_at=2, restore_at=10, horizon=30)
check("model old gate traps even on brief outage", brief_old_final == "DISCONN1")
brief_new_final, _ = simulate(gate_includes_disconn=True, disconnect_at=2, restore_at=10, horizon=30)
check("model fixed gate recovers on brief outage", brief_new_final == "RUN")

print(f"\n{PASSES} passed, {len(FAILURES)} failed")
if FAILURES:
    print("FAILED:", ", ".join(FAILURES))
    sys.exit(1)
print("ALL LOGIC TESTS PASSED")
