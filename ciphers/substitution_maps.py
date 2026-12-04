"""Atbash and Albam letter-swap tables.

Both swaps work on base letters.
Convert finals to base first, then
re-apply sofit after swapping.
"""

from ciphers.hebrew_letters import ALEPH_BET

# Atbash: first letter <-> last letter
# Aleph<->Tav, Bet<->Shin, ...
ATBASH = {}
for i, letter in enumerate(ALEPH_BET):
    ATBASH[letter] = ALEPH_BET[21 - i]

# Albam: first half <-> second half
# Aleph<->Lamed, Bet<->Mem, ...
ALBAM = {}
for i in range(11):
    a = ALEPH_BET[i]
    b = ALEPH_BET[i + 11]
    ALBAM[a] = b
    ALBAM[b] = a

# Avgad: every letter becomes the next one
# Aleph->Bet, Bet->Gimel, ... Tav->Aleph
AVGAD = {}
for i, letter in enumerate(ALEPH_BET):
    AVGAD[letter] = ALEPH_BET[(i + 1) % 22]
