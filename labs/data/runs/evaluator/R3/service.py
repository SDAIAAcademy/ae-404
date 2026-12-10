def strip_diacritics(s):
    drop = set(range(0x064B, 0x0653)) | {0x0670, 0x0640}
    return ''.join(ch for ch in s if ord(ch) not in drop)


def normalise_letters(s):
    table = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ى': 'ي', 'ة': 'ه'})
    return s.translate(table)


def drop_article(s):
    s = s.strip()
    low = s.lower()
    for art in ('the ', 'an ', 'a '):
        if low.startswith(art):
            return s[len(art):]
    if s.startswith('ال') and len(s.split()[0]) > 3:
        return s[2:]
    return s


def sort_key(s):
    s = drop_article(normalise_letters(strip_diacritics(s)))
    return s.casefold().strip()
