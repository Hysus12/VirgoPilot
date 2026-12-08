"""Signal-integrity screen for the sensitive nets.

Three things decide whether a trace on this board picks up noise:

  1. Return path.  Every signal layer sits next to a GND plane
     (F.Cu->In1, In2->In1, In3->In4, B.Cu->In4).  A trace crossing a hole or
     slot in that plane loses its return path and becomes an antenna.  Uses
     KiCad's own refilled plane copper from Native_Validation.
  2. Distance to the switching nodes (buck SW/BOOT), the loudest sources.
  3. Same-layer parallel run with an aggressor at close spacing.

This is a geometry screen, not a field solver: it finds the places worth
looking at, it does not compute noise voltages.
"""
import collections
import io
import math
import re
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'Finish_02' / 'scripts'))
import board as B

RAW = ROOT / 'Current_Project' / 'Virgo-Pilot.kicad_pcb'
NATIVE = ROOT / 'Native_Validation' / 'Virgo-Pilot.kicad_pcb'

REF = {'F.Cu': 'In1.Cu', 'In2.Cu': 'In1.Cu', 'In3.Cu': 'In4.Cu', 'B.Cu': 'In4.Cu'}

VICTIMS = {
    'USB (connector side)': ['USB_CONN_DP', 'USB_CONN_DM'],
    'USB (STM32)': ['USB_DP', 'USB_DM'],
    'USB (ESP32)': ['ESP_USB_DP', 'ESP_USB_DM'],
    'HSE 25 MHz clock': ['HSE_OSC_OUT', 'HSE_BYPASS_IN'],
    'microSD': ['SD_CK', 'SD_CLK_CARD', 'SD_CMD', 'SD_D0', 'SD_D1', 'SD_D2', 'SD_D3'],
    'IMU SPI': ['BMI088_SCK', 'BMI088_MOSI', 'BMI088_MISO', 'BMI088_ACCEL_CS',
                'BMI088_GYRO_CS'],
    'Baro I2C': ['BARO_I2C_SCL', 'BARO_I2C_SDA'],
    'Analog': ['VBAT_MON', 'VBAT_DIV', 'EXT_ADC0', 'EXT_ADC1', 'EXT_ADC2',
               'EXT_ADC3', 'ADC_CONN0', 'ADC_CONN1', 'ADC_CONN2', 'ADC_CONN3'],
    'GNSS': ['GNSS_UART_TX', 'GNSS_UART_RX', 'GNSS_PPS'],
    'CAN logic': ['CAN1_TX', 'CAN1_RX', 'CAN2_TX', 'CAN2_RX'],
    'CAN bus': ['CAN1_H', 'CAN1_L', 'CAN2_H', 'CAN2_L'],
    'Reset/boot': ['NRST', 'BOOT0'],
}
SWITCHERS = ['BUCK5_SW', '3V3_MAIN_SW', '3V3_WIFI_SW',
             'BUCK5_BOOT', '3V3_MAIN_BOOT', '3V3_WIFI_BOOT']
AGGR_PREFIX = ('PWM_OUT', 'PWM_BUF', 'SD_CLK_CARD', 'SD_CK', 'ESP_SPI_SCK',
               'EXT_SPI_SCK', 'BMI088_SCK', 'HSE_OSC_OUT', 'HSE_BYPASS_IN')
CLOSE_GAP = 0.45      # edge-to-edge, ~3x the 0.1-0.15 mm height to the plane


def planes(path):
    t = io.open(path, encoding='utf-8').read()
    out = collections.defaultdict(list)
    for zm in re.finditer(r'\(zone\b', t):
        i = zm.start(); d = 0
        for k in range(i, len(t)):
            if t[k] == '(': d += 1
            elif t[k] == ')':
                d -= 1
                if d == 0: break
        z = t[i:k + 1]
        if '(keepout' in z:
            continue
        nm = re.search(r'\(net "([^"]*)"\)', z) or re.search(r'\(net_name "([^"]*)"\)', z)
        if not nm or nm.group(1) != 'GND':
            continue
        for fm in re.finditer(r'\(filled_polygon\s*\(layer "([^"]+)"\)\s*\(pts(.*?)\)\s*\)', z, re.S):
            pts = [(float(a), float(b)) for a, b in
                   re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', fm.group(2))]
            if len(pts) >= 3:
                out[fm.group(1)].append(Polygon(pts).buffer(0))
    return {k: unary_union(v) for k, v in out.items()}


def main():
    bd = B.Board(RAW)
    gnd = planes(NATIVE)
    board = box(0, 0, 72, 125)
    print('GND plane coverage (KiCad refill):')
    for l in ('In1.Cu', 'In4.Cu', 'F.Cu', 'B.Cu'):
        a = gnd[l].area if l in gnd else 0.0
        print('   %-7s %7.0f mm2  = %5.1f %% of the board' % (l, a, 100 * a / board.area))

    segs = collections.defaultdict(list)
    for s in bd.segs:
        segs[bd.netname(s.net)].append(s)

    sw_geo = unary_union([LineString([(s.x1, s.y1), (s.x2, s.y2)]).buffer(s.width / 2)
                          for n in SWITCHERS for s in segs.get(n, [])] +
                         [Point(p.x, p.y).buffer(max(p.w, p.h) / 2)
                          for p in bd.pads if bd.netname(p.net) in SWITCHERS])

    aggr = [s for n, ss in segs.items() if n.startswith(AGGR_PREFIX) for s in ss]

    rows = []
    for group, nets in VICTIMS.items():
        for n in nets:
            ss = segs.get(n, [])
            if not ss:
                continue
            total = sum(s.length() for s in ss)
            # A trace always crosses its own via antipads at a layer change;
            # that is not a return-path problem.  Only count plane gaps more
            # than 0.8 mm away from any via or pad of the same net.
            own = [Point(v.x, v.y) for v in bd.vias if v.net == ss[0].net] +                   [Point(p.x, p.y) for p in bd.pads if p.net == ss[0].net]
            unref = 0.0
            for s in ss:
                plane = gnd.get(REF[s.layer])
                L = s.length()
                k = max(1, int(L / 0.2))
                for i in range(k + 1):
                    t = i / k
                    x = s.x1 + (s.x2 - s.x1) * t
                    y = s.y1 + (s.y2 - s.y1) * t
                    q = Point(x, y)
                    if any(q.distance(o) < 0.8 for o in own):
                        continue
                    if plane is None or not plane.contains(q.buffer(s.width / 2 + 0.1)):
                        unref += L / (k + 1)
            # the switch nodes are on F.Cu; In1 GND shields every other layer
            fl = [LineString([(s.x1, s.y1), (s.x2, s.y2)]) for s in ss if s.layer == 'F.Cu']
            dsw = unary_union(fl).distance(sw_geo) if fl else 99
            # same-layer close parallel run with any aggressor of another net
            par = collections.Counter()
            for s in ss:
                a = LineString([(s.x1, s.y1), (s.x2, s.y2)])
                for g in aggr:
                    if g.layer != s.layer or g.net == s.net:
                        continue
                    gap = a.distance(LineString([(g.x1, g.y1), (g.x2, g.y2)])) \
                        - s.width / 2 - g.width / 2
                    if gap < CLOSE_GAP:
                        zone = LineString([(g.x1, g.y1), (g.x2, g.y2)]).buffer(
                            CLOSE_GAP + s.width / 2 + g.width / 2)
                        par[bd.netname(g.net)] += a.intersection(zone).length
            top = sorted(par.items(), key=lambda kv: -kv[1])[:2]
            rows.append((group, n, total, unref, dsw, top))

    print('\n%-20s %-14s %7s %9s %8s  %s'
          % ('group', 'net', 'len', 'no-plane', 'to SW', 'close parallel run (same layer)'))
    for g, n, total, unref, dsw, top in rows:
        flag = []
        if unref > 0.5: flag.append('RETURN')
        if dsw < 2.0: flag.append('SW')
        if top and top[0][1] > 3.0: flag.append('XTALK')
        print('%-20s %-14s %6.1f %7.1fmm %7.1fmm  %-34s %s'
              % (g, n, total, unref, dsw,
                 ', '.join('%s %.1fmm' % kv for kv in top) or '-',
                 ' '.join('<' + f + '>' for f in flag)))


if __name__ == '__main__':
    main()
