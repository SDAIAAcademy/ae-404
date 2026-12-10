def clean_isbn(s):
    return s.replace('-', '').replace(' ', '')


def is_valid_isbn10(s):
    s = clean_isbn(s)
    if len(s) != 10 or not s[:9].isdigit() or not (s[9].isdigit() or s[9] == 'X'):
        return False
    vals = [int(c) for c in s[:9]] + [10 if s[9] == 'X' else int(s[9])]
    return sum(v * w for v, w in zip(vals, range(10, 0, -1))) % 11 == 0


def is_valid_isbn13(s):
    s = clean_isbn(s)
    if len(s) != 13 or not s.isdigit():
        return False
    return sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(s)) % 10 == 0


def to_isbn13(isbn10):
    core = '978' + clean_isbn(isbn10)[:9]
    total = sum(int(c) * (1 if i % 2 == 0 else 3) for i, c in enumerate(core))
    return core + str((10 - total % 10) % 10)
