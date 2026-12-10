def parse_call_number(cn):
    cls, cutter = cn.split()
    return [float(cls), cutter.upper()]


def compare_call_numbers(a, b):
    ka, kb = a.split(), b.split()
    return (ka > kb) - (ka < kb)


def shelf_order(cns):
    return sorted(cns, key=parse_call_number)


def in_range(cn, start, end):
    return parse_call_number(start) <= parse_call_number(cn) <= parse_call_number(end)


def parse_event(line):
    year, kind, party = line.split('|')
    return {'year': int(year), 'kind': kind, 'party': party}


def is_chronological(events):
    return all(a['year'] <= b['year'] for a, b in zip(events, events[1:]))


def gaps(events, max_years):
    return [[a['year'], b['year']] for a, b in zip(events, events[1:]) if b['year'] - a['year'] >= max_years]


def chain_summary(events):
    return ' > '.join(f"{e['year']} {e['kind']} {e['party']}" for e in sorted(events, key=lambda e: e['year']))
