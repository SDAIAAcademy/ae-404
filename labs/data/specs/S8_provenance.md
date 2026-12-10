# S8 Provenance chains (سلاسل المصدر والملكية)
Read the ownership events of a manuscript and check the chain.

### parse_event
`parse_event(line: str) -> dict`  (قراءة حدث ملكية)
'1932|gift|Household F-0003' gives {'year': 1932, 'kind': 'gift', 'party': 'Household F-0003'}; spaces trimmed.
- parse_event("1932|gift|Household F-0003") == {"year": 1932, "kind": "gift", "party": "Household F-0003"}
- Must also: trims spaces around each part.

### is_chronological
`is_chronological(events: list) -> bool`  (هل الأحداث مرتبة زمنيا)
True when the years never go down; two events in one year are allowed.
- is_chronological([{"year": 1875}, {"year": 1932}]) == true
- is_chronological([{"year": 1932}, {"year": 1875}]) == false
- Must also: allows two events in the same year.

### gaps
`gaps(events: list, max_years: int) -> list`  (الفجوات في سلسلة الملكية)
Pairs [year1, year2] of consecutive events more than max_years apart.
- gaps([{"year": 1875}, {"year": 1932}, {"year": 1940}], 30) == [[1875, 1932]]
- Must also: a gap of exactly max_years is not a gap.

### chain_summary
`chain_summary(events: list) -> str`  (ملخص سلسلة الملكية)
Events sorted by year, each as 'year kind party', joined with ' > '.
- chain_summary([{"year": 1875, "kind": "waqf", "party": "Ribat"}, {"year": 1932, "kind": "gift", "party": "Library"}]) == "1875 waqf Ribat > 1932 gift Library"
- Must also: sorts the events by year first.

