def to_western_digits(s):
    return ''.join(str(ord(ch) - 0x0660) if 0x0660 <= ord(ch) <= 0x0669 else ch for ch in s)


def parse_year(s):
    t = to_western_digits(s)
    digits = ''.join(ch for ch in t if ch.isdigit())
    cal = 'H' if ('هـ' in t or 'AH' in t.upper()) else 'G'
    return [cal, int(digits)]


def hijri_to_gregorian(h):
    import math
    return math.floor(h * 0.97 + 621.57)


def decade_label(year):
    cal, y = year
    return f"{y // 10 * 10}s" + (' AH' if cal == 'H' else '')
