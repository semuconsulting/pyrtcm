"""
rtcm_rinex_obs.py

An illustration of how to extract RINEX observation data from RTCM3 MSM messages.
NB: NOT a rigorous RINEX conversion routine.

Requires pyrtcm>=1.2.4

Usage:

python3 rtcm_rinex_obs.py "pygpsdata_msm_sample.rtcm3"

Created on 10 Dec 2026

:author: semuadmin (Steve Smith)
:copyright: semuadmin © 2026
:license: BSD 3-Clause
"""

import sys
from pyrtcm import RTCMReader
from pyrtcm.rtcmhelpers import carrierphase, doppler, glo_freq, pseudorange
from pyrtcm.rtcmtables import GNSS_FREQUENCIES, GNSS_MSM_MAP


def ga(msg, a, n):
    """Get attribute a for group index n"""
    return getattr(msg, f"{a}_{n+1:02d}")


def fn(val, l=16, d=3):
    """Format value as left padded string"""
    v = "" if val == "" else f"{val:.{d}f}"
    return f"{v:>{l}}"


def main(args):
    """Main routine"""

    if len(args) != 1:
        raise ValueError("Fully-qualifed path to binary RTCM3 file must be provided")

    inpath = args[0]
    outpath = inpath + ".obs"

    with open(outpath, "w", encoding="utf-8") as log:
        with open(inpath, "rb") as stream:

            print(f"Processing {inpath} ...")
            rtr = RTCMReader(stream)

            # print column headings
            log.write(f"log: {inpath}\nformat: RTCM3 MSM\n")
            log.write(
                f"{'EPOCH s':<8}{'SV ':<4}{'SIG':<4}{'C m':>16}"
                f"{'L cycles':>16}{'D Hz':>16}{'S dbHz':>8}\n{'-' * 72}\n"
            )

            sats = {}
            cells = {}
            data_cache = {}
            for _, parsed in rtr:

                # print(parsed)
                got_doppler = True
                got_phase = True
                _, gc, towf = GNSS_MSM_MAP.get(parsed.identity[0:3], (_, None, _))
                # GLONASS carrier phase & doppler observations require the frequency
                # channel 'k' of the PRN. This is available from field DF419 in MSM5/7
                # or, failing that, field DF040 in 1020 (GLONASS ephemerides). If neither
                # is available for a given PRN, the observation data will be blank.
                if parsed.identity == "1020":
                    prn = parsed.DF038
                    sv = f"R{prn:02d}"
                    data_cache[sv] = data_cache.get(sv, {})
                    data_cache[sv]["DF040"] = parsed.DF040

                if gc is None: # not an MSM message
                    continue
                msmtype = int(parsed.identity[3:4])

                # This illustration uses TOW/Tk to represent epoch for simplicity.
                # In a rigorous RINEX conversion, the epoch would typically be derived
                # from the constellation week number (WN) and TOW in another data source.
                log.write(f"{(getattr(parsed, towf) / 1000)}\n")

                # get rough ranges for each satellite from NSat group
                sats = {}
                for i in range(parsed.NSat):
                    prn = int(ga(parsed, "PRN", i))
                    sv = f"{gc}{prn:02d}"
                    sats[sv] = {
                        "DF397": ga(parsed, "DF397", i),
                        "DF398": ga(parsed, "DF398", i),
                    }
                    # phase range rate (and hence doppler) only available with MSM 5/7
                    if msmtype in (5, 7):
                        sats[sv].update({"DF399": ga(parsed, "DF399", i)})
                        if gc == "R":
                            sats[sv].update({"DF419": ga(parsed, "DF419", i)})
                    else:
                        got_doppler = False

                # get fine ranges for each satellite/signal from NCell group
                cells = {}
                for i in range(parsed.NCell):
                    prn = int(ga(parsed, "CELLPRN", i))
                    sv = f"{gc}{prn:02d}"
                    sig = ga(parsed, "CELLSIG", i)
                    # get signal frequency from lookup table
                    freq = GNSS_FREQUENCIES[(gc, int(sig[0:1]))]
                    if gc == "R":  # GLONASS needs frequency channel adjustment
                        if msmtype in (5, 7):
                            k = sats[sv]["DF419"]
                        else:
                            k = data_cache.get(sv, {}).get("DF040")
                        if k is None:
                            got_phase = False
                        else:
                            freq = glo_freq(freq, int(sig[0:1]), k)
                    # different MSM use different DF field names
                    rpf = "DF405" if msmtype in (6, 7) else "DF400"
                    cpf = "DF406" if msmtype in (6, 7) else "DF401"
                    lli = "DF407" if msmtype in (6, 7) else "DF402"
                    cno = "DF408" if msmtype in (6, 7) else "DF403"
                    rp = pseudorange(
                        sats[sv]["DF397"], sats[sv]["DF398"], ga(parsed, rpf, i)
                    )
                    # if available data supports carrier phase observations
                    if got_phase:
                        cp = carrierphase(
                            sats[sv]["DF397"],
                            sats[sv]["DF398"],
                            ga(parsed, cpf, i),
                            freq,
                        )
                    else:
                        cp = ""
                    # if available data supports doppler observations
                    if got_doppler:
                        do = doppler(sats[sv]["DF399"], ga(parsed, "DF404", i), freq)
                    else:
                        do = ""
                    cn = ga(parsed, cno, i)
                    cells[(sv, sig)] = {"rp": rp, "cp": cp, "do": do, "cn": cn}

                # write output in columns similar to RINEX observation file format
                for (sv, sig), vals in cells.items():
                    log.write(
                        f"{' ':>8}{sv:<4}{sig:<4}{fn(vals['rp'])}"
                        f"{fn(vals['cp'])}{fn(vals['do'])}{fn(vals['cn'],8)}\n"
                    )
            log.write("END OF FILE\n")
            print(f"Processing complete, output in {outpath}")


if __name__ == "__main__":

    sys.exit(main(sys.argv[1:]))
