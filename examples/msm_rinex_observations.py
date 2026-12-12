"""
msm_rinex_observations.py

An illustration of how to extract RINEX observation data from RTCM3 MSM messages.

In this example, GPS MSM7 messages (1077) are extracted from a test file
produced by a u-blox ZED-X20P receiver operating in base station mode.

Requires pyrtcm>=1.2.4

Created on 10 Dec 2026

:author: semuadmin (Steve Smith)
:copyright: semuadmin © 2026
:license: BSD 3-Clause
"""

from pyrtcm import RTCMReader
from pyrtcm.rtcmhelpers import carrierphase, doppler, pseudorange
from pyrtcm.rtcmtables import GNSS_FREQUENCIES

INFILE = "examples/pygpsdata-msm7-gps.ubx"

_MSM = {
    "1077": "G",
    "1087": "R",
    "1097": "E",
    "1107": "S",
    "1117": "J",
    "1127": "C",
    "1137": "I",
}


def ga(msg, a, n):
    """Get attribute a for group index n"""
    return getattr(msg, f"{a}_{n+1:02d}")


sats = {}
cells = {}

with open(INFILE, "rb") as stream:
    rtr = RTCMReader(stream)

    # print column headings
    print(f"Observation data from {INFILE}")
    print(
        f"{'EPOCH s':<8} {'SV ':<3} {'SIG':>3}  {'Pseudorange m':>19} "
        f"{'Carr Phase cycles':>19} {'Doppler Hz':>19} {'CNo dbHz':>9}\n{'-' * 87}"
    )

    for _, parsed in rtr:
        if parsed.identity == "1077":  # GPS MSM7

            gc = _MSM[parsed.identity]  # e.g. "G" for GPS

            # print epoch time of week (TOW, week number not available from MSM7)
            print(int(parsed.DF004 / 1000))  # TOW in seconds

            # get rough ranges for each satellite from NSat group
            sats = {}
            for i in range(parsed.NSat):
                sv = gc + ga(parsed, "PRN", i).lstrip("0")
                sats[sv] = {
                    "df397": ga(parsed, "DF397", i),
                    "df398": ga(parsed, "DF398", i),
                    "df399": ga(parsed, "DF399", i),
                }

            # get fine ranges for each satellite/signal from NCell group
            cells = {}
            for i in range(parsed.NCell):
                sv = gc + ga(parsed, "CELLPRN", i).lstrip("0")
                sig = ga(parsed, "CELLSIG", i)
                # get satellite/signal frequency from lookup table
                freq = GNSS_FREQUENCIES[(gc, int(sig[0:1]))]
                cells[(sv, sig)] = {
                    "rp": pseudorange(
                        sats[sv]["df397"], sats[sv]["df398"], ga(parsed, "DF405", i)
                    ),
                    "cp": carrierphase(
                        sats[sv]["df397"],
                        sats[sv]["df398"],
                        ga(parsed, "DF406", i),
                        freq,
                    ),
                    "do": doppler(sats[sv]["df399"], ga(parsed, "DF404", i), freq),
                    "cn": ga(parsed, "DF408", i),
                }

            # print output in columns similar to RINEX observation file format
            for (sv, sig), vals in cells.items():
                print(
                    f"{' ':>8} {sv:<3} {sig:<3}  {vals['rp']:19.12e} "
                    f"{vals['cp']:19.12e} {vals['do']:19.12e} {f'{vals['cn']:.2f}':>9}"
                )
    print("END OF FILE")
