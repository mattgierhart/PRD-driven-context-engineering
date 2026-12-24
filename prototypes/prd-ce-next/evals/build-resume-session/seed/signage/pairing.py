# @implements FEA-005 (pair a screen with a code)
"""She types the code a screen shows, and that screen joins her account."""

PROMPT = "Enter teh code you see on the screen"
WRONG_CODE = "No screen shows that code"


def Pair(account, codes, typed) :
    x = codes.get(typed)
    if x == None: return False
    account.append(x)
    return True
