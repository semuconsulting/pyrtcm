"""
RTCM Lookup and Decode Tables

Created on 7 Jul 2022

Information sourced from RTCM STANDARD 10403.3 © 2016 RTCM

:author: semuadmin (Steve Smith)
"""

#################################################
# GPS
#################################################

GNSS_RINEX = {
    "G": "GPS",
    "R": "GLONASS",
    "E": "GALILEO",
    "C": "BEIDOU",
    "J": "QZSS",
    "S": "SBAS",
    "I": "NAVIC",
}
"""
RINEX GNSS constellation codes.
"""

GNSS_MSM_MAP = {
    "107": ("GPS", "G", "DF004"),
    "108": ("GLONASS", "R", "DF034"),  # Tk rather than TOW
    "109": ("GALILEO", "E", "DF248"),
    "110": ("SBAS", "S", "DF004"),
    "111": ("QZSS", "J", "DF428"),
    "112": ("BEIDOU", "C", "DF427"),
    "113": ("NAVIC", "I", "DF546"),
}
"""
Map of MSM message identity prefix.

- key is msg.identity[0:3] where msg = RTCM MSM
- value is (GPS Name, RINEX GNSS code, TOW field name
"""

GNSS_FREQUENCIES = {
    ("G", 1): 1575420000,
    ("G", 2): 1227600000,
    ("G", 5): 1176450000,
    ("R", 1): 1602000000,  # + k*9/16 from DF419 or DF040 -7
    ("R", 2): 1246000000,  #  + k*7/16 from DF419 or DF040 -7
    ("R", 3): 1201000000,
    ("E", 1): 1575420000,
    ("E", 5): 1176450000,
    ("E", 6): 1278750000,
    ("E", 7): 1207140000,
    ("E", 8): 1191795000,
    ("C", 1): 1575420000,
    ("C", 2): 1561098000,
    ("C", 5): 1176450000,
    ("C", 6): 1268520000,
    ("C", 7): 1207140000,
    ("J", 1): 1575420000,
    ("J", 2): 1227600000,
    ("J", 5): 1176450000,
    ("J", 6): 1278750000,
    ("S", 1): 1575420000,
    ("S", 5): 1176450000,
    ("I", 1): 1575420000,
    ("I", 2): 1227600000,
    ("I", 5): 1176450000,
}
"""
GNSS Signal Code -> Frequency Lookup.

- key is (RINEX GNSS constellation code e.g. "G", second character of Signal ID e.g. "L1")
- value is Frequency in Hz
"""

#################################################
# GPS
#################################################

GPS_PRN_MAP = {i: f"{i:03d}" for i in range(1, 64)}
GPS_SIG_MAP = {
    2: ("L1", "1C"),
    3: ("L1", "1P"),
    4: ("L1", "1W"),
    8: ("L2", "2C"),
    9: ("L2", "2P"),
    10: ("L2", "2W"),
    15: ("L2", "2S"),
    16: ("L2", "2L"),
    17: ("L2", "2X"),
    22: ("L5", "5I"),
    23: ("L5", "5Q"),
    24: ("L5", "5X"),
    30: ("L1", "1S"),
    31: ("L1", "1L"),
    32: ("L1", "1X"),
}

#################################################
# GLONASS
#################################################

GLONASS_PRN_MAP = {i: f"{i:03d}" for i in range(1, 30)}
GLONASS_SIG_MAP = {
    2: ("G1", "1C"),
    3: ("G1", "1P"),
    8: ("G2", "2C"),
    9: ("G2", "2P"),
}

#################################################
# GALILEO
#################################################

GALILEO_PRN_MAP = {i: f"{i:03d}" for i in range(1, 51)}
GALILEO_PRN_MAP[51] = "GIOVE-A"
GALILEO_PRN_MAP[52] = "GIOVE-B"
GALILEO_SIG_MAP = {
    2: ("E1", "1C"),
    3: ("E1", "1A"),
    4: ("E1", "1B"),
    5: ("E1", "1X"),
    6: ("E1", "1Z"),
    8: ("E6", "6C"),
    9: ("E6", "6A"),
    10: ("E6", "6B"),
    11: ("E6", "6X"),
    12: ("E6", "6Z"),
    14: ("E5B", "7I"),
    15: ("E5B", "7Q"),
    16: ("E5B", "7X"),
    18: ("E5AB", "8I"),
    19: ("E5AB", "8Q"),
    20: ("E5AB", "8X"),
    22: ("E5A", "5I"),
    23: ("E5A", "5Q"),
    24: ("E5A", "5X"),
}

#################################################
# SBAS
#################################################

SBAS_PRN_MAP = {i: f"{i+119:03d}" for i in range(1, 40)}
SBAS_SIG_MAP = {
    2: ("L1", "1C"),
    22: ("L5", "5I"),
    23: ("L5", "5Q"),
    24: ("L5", "5X"),
}

#################################################
# QZSS
#################################################

QZSS_PRN_MAP = {i: f"{i+192:03d}" for i in range(1, 11)}
QZSS_SIG_MAP = {
    2: ("L1", "1C"),
    9: ("LEX", "6S"),
    10: ("LEX", "6L"),
    11: ("LEX", "6X"),
    15: ("L2", "2S"),
    16: ("L2", "2L"),
    17: ("L2", "2X"),
    22: ("L5", "5I"),
    23: ("L5", "5Q"),
    24: ("L5", "5X"),
    30: ("L1", "1S"),
    31: ("L1", "1L"),
    32: ("L1", "1X"),
}

#################################################
# BEIDOU
#################################################

BEIDOU_PRN_MAP = GPS_PRN_MAP
BEIDOU_SIG_MAP = {
    2: ("B1", "2I"),
    3: ("B1", "2Q"),
    4: ("B1", "2X"),
    8: ("B3", "6I"),
    9: ("B3", "6Q"),
    10: ("B3", "6X"),
    14: ("B2", "7I"),
    15: ("B2", "7Q"),
    16: ("B2", "7X"),
    22: ("B2A", "5D"),
    23: ("B2A", "5P"),
    24: ("B2A", "5X"),
    25: ("B2B", "7D"),
    30: ("B1C", "1D"),
    31: ("B1C", "1P"),
    32: ("B1C", "1X"),
}

#################################################
# IRNSS (NavIC)
#################################################

IRNSS_PRN_MAP = {i: f"{i:03d}" for i in range(1, 15)}
IRNSS_SIG_MAP = {
    22: ("L5", "5A"),
}

_PRNSIGMAP = {
    "107": (GPS_PRN_MAP, GPS_SIG_MAP),
    "108": (GLONASS_PRN_MAP, GLONASS_SIG_MAP),
    "109": (GALILEO_PRN_MAP, GALILEO_SIG_MAP),
    "110": (SBAS_PRN_MAP, SBAS_SIG_MAP),
    "111": (QZSS_PRN_MAP, QZSS_SIG_MAP),
    "112": (BEIDOU_PRN_MAP, BEIDOU_SIG_MAP),
    "113": (IRNSS_PRN_MAP, IRNSS_SIG_MAP),
}
"""Map of MSM identity to PRN and SIG dicts"""

# map of 4076_201 and 1264 spherical coefficients
_SSR_SPHER_COEFFS = {
    "4076_201": {
        0: ("IDF039", "Cosine Coefficients"),
        1: ("IDF040", "Sine Coefficients"),
    },
    "1264": {0: ("DF476", "Cosine Coefficients"), 1: ("DF477", "Sine Coefficients")},
}
"""Map of 4076_201 and 1264 spherical coefficient data attributes"""

# map of 4076_201 and 1264 special coefficients
_SSR_COEFF = {
    "IDF038": ("IDF037", "IDF038"),  # message 4076_201
    "DF475": ("DF474", "DF475"),  # message 1264
}
"""Map of 4076_201 and 1264 special coefficient attributes"""
