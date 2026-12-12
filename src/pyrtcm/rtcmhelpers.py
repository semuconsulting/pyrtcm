"""
Collection of RTCM helper methods which can be used
outside the RTCMMessage or RTCMReader classes

Created on 14 Feb 2022

:author: semuadmin (Steve Smith)
:copyright: semuadmin © 2022
:license: BSD 3-Clause
"""

from datetime import datetime, timedelta
from typing import Optional

from pyrtcm.rtcmtypes_core import GNSSMAP, RTCM_DATA_FIELDS, SSR_SPHER_COEFFS, C

_ESC = tuple(f"\\x{b:02x}" for b in range(256))  # map of escaped chars


def att2idx(att: str) -> int:
    """
    Get integer index corresponding to grouped attribute.

    e.g. DF389_06 -> 6; DF406_103 -> 103

    :param str att: grouped attribute name e.g. DF406_01
    :return: index as integer, or 0 if not grouped
    :rtype: int
    """

    try:
        att = att.split("_")
        ln = len(att)
        if ln == 2:  # one group level
            return int(att[1])
        if ln > 2:  # nested group level(s)
            return tuple(int(att[i]) for i in range(1, ln))
        return 0  # not grouped
    except ValueError:
        return 0


def att2name(att: str) -> str:
    """
    Get name of grouped attribute.

    e.g. DF389_06 -> DF389; DF406_103 -> DF406

    :param str att: grouped attribute name e.g. DF406_01
    :return: name without index e.g. DF406
    :rtype: str
    """

    return att.split("_")[0]


def _make_crc24q_table() -> tuple:
    """
    Create CRC24Q cyclic redundancy check table for performance.

    :return: table of values
    :rtype: tuple
    """

    poly = 0x1864CFB
    table = []
    for i in range(256):
        crc = i << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000:
                crc ^= poly
        table.append(crc & 0xFFFFFF)
    return tuple(table)


_CRC24Q_TABLE = _make_crc24q_table()


def calc_crc24q(message: bytes) -> int:
    """
    Perform CRC24Q cyclic redundancy check.

    If the message includes the appended CRC bytes, the
    function will return 0 if the message is valid.
    If the message excludes the appended CRC bytes, the
    function will return the applicable CRC.

    :param bytes message: message
    :return: CRC or 0
    :rtype: int
    """

    crc = 0
    for octet in message:
        crc = ((crc << 8) & 0xFFFFFF) ^ _CRC24Q_TABLE[(crc >> 16) ^ octet]
    return crc


def crc2bytes(message: bytes) -> bytes:
    """
    Generate CRC as 3 bytes, suitable for
    constructing RTCM message transport.

    :param bytes message: message including header & length but _without_ CRC
    :return: CRC as 3 bytes
    :rtype: bytes
    """

    return calc_crc24q(message).to_bytes(3, "big")


def len2bytes(payload: bytes) -> bytes:
    """
    Generate payload length as 2 bytes, suitable for
    constructing RTCM message transport.

    :param bytes payload: message payload (i.e. _without_ header, length or CRC)
    :return: payload length as 2 bytes padded with leading zeros
    :rtype: bytes
    """

    return len(payload).to_bytes(2, "big")


def datadesc(datafield: str) -> str:
    """
    Get description of data field.

    :param str datafield: datafield e.g. 'DF234'
    :return: datafield description
    :rtype: str
    """

    _, _, _, desc = RTCM_DATA_FIELDS[datafield[0:5]]
    return desc


def get_bit(data: bytes, num: int) -> int:
    """
    Get specified bit from bytes.

    :param bytes data: data
    :param int num: bit position
    :return: selected bit value
    :rtype: int
    """

    base = int(num // 8)
    shift = 7 - int(num % 8)
    return (data[base] >> shift) & 0x1


def tow2utc(tow: int) -> datetime.time:
    """
    Convert GPS Time Of Week to UTC time
    (UTC = GPS - 18 seconds; correct as from 1/1/2017).

    :param int tow: GPS Time Of Week
    :return: UTC time hh.mm.ss
    :rtype: datetime.time

    """

    utc = datetime(1980, 1, 6) + timedelta(seconds=(tow / 1000) - 18)
    return utc.time()


def hextable(raw: bytes, cols: int = 8) -> str:
    """
    Format binary data as a hex table, e.g.

    000: 2447 4e47 5341 2c41 2c33 2c33 342c 3233  | b'$GNGSA,A,3,34,23' |

    :param bytes raw: raw (binary) data
    :param int cols: number of 2-byte columns per row (default 8)
    :return: table of hex data, one newline-terminated line per row
    :rtype: str
    """

    row_bytes = cols * 2
    hex_width = cols * 5  # 4 hex digits + 1 space per column
    lines = []

    for offset in range(0, len(raw), row_bytes):
        chunk = raw[offset : offset + row_bytes]
        hexed = chunk.hex(" ", -2)  # negative groups from the left
        lines.append(f"{offset:03}: {hexed:<{hex_width}} | {chunk} |\n")

    return "".join(lines)


def escapeall(val: bytes) -> str:
    """
    Escape all byte characters e.g. b'\\\\x73' rather than b`s`

    :param bytes val: bytes
    :return: string of escaped bytes
    :rtype: str
    """

    return "b'" + "".join(map(_ESC.__getitem__, val)) + "'"


def parse_msm(msg: object) -> tuple:
    """
    Parse individual MSM message into iterable data arrays.

    :param RTCMMessage msg: RTCM MSM Message
    :return: tuple of (metadata, sat data array, cell data array)
    :rtype: tuple
    """

    if not msg.ismsm:
        return None

    meta = {}
    gmap = GNSSMAP[msg.identity[0:3]]
    meta["identity"] = msg.identity
    meta["gnss"] = gmap[0]
    meta["station"] = msg.DF003
    meta["epoch"] = getattr(msg, gmap[1])
    meta["sats"] = msg.NSat
    meta["cells"] = msg.NCell
    msmsats = []
    for i in range(1, msg.NSat + 1):  # iterate through satellites
        sats = {}
        for attr in ["PRN", "DF397", "DF398", "DF399", "DF419", "ExtSatInfo"]:
            if hasattr(msg, f"{attr}_{i:02d}"):
                sats[attr] = getattr(msg, f"{attr}_{i:02d}")
        msmsats.append(sats)
    msmcells = []
    for i in range(1, msg.NCell + 1):  # iterate through cells (satellite/signal)
        cells = {}
        for attr in [
            "CELLPRN",
            "CELLSIG",
            "DF400",
            "DF401",
            "DF402",
            "DF403",
            "DF404",
            "DF405",
            "DF406",
            "DF407",
            "DF408",
            "DF420",
        ]:
            if hasattr(msg, f"{attr}_{i:02d}"):
                cells[attr] = getattr(msg, f"{attr}_{i:02d}")
        msmcells.append(cells)

    return (meta, msmsats, msmcells)


def parse_4076_201(msg: object):
    """
    Parse individual 4076_201 message into iterable data arrays.

    :param RTCMMessage parsed: parsed 4076_201 message
    :return: dict of {metadata, [cosine coefficients], [sine coefficients]} for each layer
    :rtype: dict
    """

    if msg.identity != "4076_201":
        return None

    hmc = {}
    # for each ionospheric layer
    for lyr in range(msg.IDF035 + 1):  # number of ionospheric layers
        hmc[lyr] = {}
        hmc[lyr]["Layer Height"] = getattr(msg, f"IDF036_{lyr+1:02d}")
        # for each coefficient (cosine & sine)
        for field, coeff in SSR_SPHER_COEFFS[msg.identity].values():
            hmc[lyr][coeff] = []
            i = 0
            eof = False
            # for each coefficient value
            while not eof:
                try:
                    hmc[lyr][coeff].append(
                        getattr(msg, f"{field}_{lyr+1:02d}_{i+1:02d}")
                    )
                    i += 1
                except AttributeError:
                    eof = True

    return hmc


def pseudorange(df397: float, df398: float, df4005: float) -> float:
    """
    Calculate pseudorange in meters from raw DF values from
    MSM4, MSM5, MSM6, MSM7.

    :param float df397: rough range DF397
    :param float df398: mid range mod 1ms DF398
    :param float df4005: fine range DF400 (MSM4/5) / DF405 (MSM6/7)
    :return: pseudorange in meters
    :rtype: float
    """

    return (df397 + df398 + df4005) * C / 1000


def carrierphase(
    df397: float,
    df398: float,
    df4016: float,
    freq: float,
    glo_sig: Optional[int] = None,
    df419: Optional[int] = None,
) -> float:
    """
    Calculate carrier phase in cycles from raw DF values from
    MSM4, MSM5, MSM6, MSM7.

    Frequency can be derived from GNSS constellation and the GNSS_FREQUENCIES
    lookup table. For GLONASS, a 'k' adjustment is required:

    - signal 1 freq = freq(lookup) + 0.5625 * (k - 7)
    - signal 2 freq = freq(lookup) + 0.4376 * (k - 7)

    where k = DF419 in MSM5/MSM7 or DF040 in 1020

    :param float df397: rough range DF397
    :param float df398: mid range mod 1ms DF398
    :param float df4016: phase range DF401 (MSM4/5) / DF406 (MSM6/7)
    :param float freq: band frequency in Hz (from *_SIG_MAP & GNSS_FREQUENCIES)
    :param Optional[int] glo_sig: GLONASS signal 1 or 2
    :param Optional[int] df419: GLONASS k value (or DF040 from 1020)
    :return: carrier phase in cycles
    :rtype: float
    """

    if glo_sig is not None and df419 is not None:
        freq += (df419 - 7) * (0.5625 if glo_sig == 1 else 0.4376)
    return (df397 + df398 + df4016) * freq / 1000


def doppler(
    df399: float,
    df404: float,
    freq: float,
    glo_sig: Optional[int] = None,
    df419: Optional[int] = None,
) -> float:
    """
    Calculate Doppler shift in Hz from raw DF values from
    MSM5 and MSM7 only.

    Frequency can be derived from GNSS constellation and the GNSS_FREQUENCIES
    lookup table. For GLONASS, a 'k' adjustment is required:

    - signal 1 freq = freq(lookup) + 0.5625 * (k - 7)
    - signal 2 freq = freq(lookup) + 0.4376 * (k - 7)

    where k = DF419 in MSM5/MSM7 or DF040 in 1020

    :param float df399: rough phase range rate DF399
    :param float df404: fine phase range rate DF404
    :param float freq: band frequency in Hz (from *_SIG_MAP & GNSS_FREQUENCIES)
    :param Optional[int] glo_sig: GLONASS signal 1 or 2
    :param Optional[int] df419: df419: GLONASS k value (or DF040 from 1020)
    :return: doppler shift in Hz
    :rtype: float
    """

    if glo_sig is not None and df419 is not None:
        freq += (df419 - 7) * (0.5625 if glo_sig == 1 else 0.4376)
    return -(df399 + df404 * 0.0001) * freq / C
