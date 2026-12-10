def parse_call_number(cn):
    cls, cutter = cn.strip().split(' ', 1)
    return [float(cls), cutter]


def compare_call_numbers(a, b):
    ka, kb = parse_call_number(a), parse_call_number(b)
    return (ka > kb) - (ka < kb)


def shelf_order(cns):
    return sorted(cns, key=parse_call_number)


def in_range(cn, start, end):
    return parse_call_number(start) <= parse_call_number(cn) < parse_call_number(end)
