"""
msm_rinex_observations.py

An illustration of how to extract RINEX observation data from RTCM3 MSM messages.

In this example, GPS MSM7 messages (1077) are extracted from a test file.

Requires pyrtcm>=1.2.4

Created on 10 Dec 2026

:author: semuadmin (Steve Smith)
:copyright: semuadmin © 2026
:license: BSD 3-Clause
"""

from pyrtcm import RTCMReader
from pyrtcm.rtcmhelpers import carrierphase, doppler, pseudorange
from pyrtcm.rtcmtables import GNSS_FREQUENCIES

INFILE = "tests/pygpsdata-RTCM3.log"
_MSM = {
    "1077": "G",
    "1087": "R",
    "1097": "E",
    "1107": "S",
    "1117": "J",
    "1127": "C",
    "1137": "G",
}


def ga(msg, a, n):
    """Get attribute a for group index n"""
    return getattr(msg, f"{a}_{n+1:02d}")


sats = {}
cells = {}

with open(INFILE, "rb") as stream:
    rtr = RTCMReader(stream)
    for _, parsed in rtr:
        if parsed.identity == "1077":  # GPS MSM7
            # print(parsed)
            # get rough ranges for each satellite from NSat group
            sats = {}
            for i in range(parsed.NSat):
                prn = ga(parsed, "PRN", i)
                sats[prn] = {
                    "df397": ga(parsed, "DF397", i),
                    "df398": ga(parsed, "DF398", i),
                    "df399": ga(parsed, "DF399", i),
                }
            # get fine ranges for each satellite/signal from NCell group
            cells = {}
            for i in range(parsed.NCell):
                prn = ga(parsed, "CELLPRN", i)
                sig = ga(parsed, "CELLSIG", i)
                # get satellite/signal frequency from lookup table
                freq = GNSS_FREQUENCIES[(_MSM[parsed.identity], int(sig[0:1]))]
                cells[(prn, sig)] = {
                    "rp": pseudorange(
                        sats[prn]["df397"], sats[prn]["df398"], ga(parsed, "DF405", i)
                    ),
                    "cp": carrierphase(
                        sats[prn]["df397"],
                        sats[prn]["df398"],
                        ga(parsed, "DF406", i),
                        freq,
                    ),
                    "do": doppler(sats[prn]["df399"], ga(parsed, "DF404", i), freq),
                    "cn": ga(parsed, "DF408", i),
                }

# print output in columns similar to RINEX observation file format
print(f"{'PRN':<3} {'SIG':<3}  {'Pseudorange m':>19} {'Carr Phase cycles':>19} "
      f"{'Doppler Hz':>19} {'CNo dbHz':>9}\n{'-' * 78}")
for (prn, sig), vals in cells.items():
    print(
        f"{prn.lstrip("0"):>3} {sig:>3}  {vals['rp']:19.12e} {vals['cp']:19.12e} "
        f"{vals['do']:19.12e} {f'{vals['cn']:.2f}':>9}"
    )
