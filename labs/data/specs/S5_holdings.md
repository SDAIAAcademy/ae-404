# S5 Branch holdings (مقتنيات الفروع)
Read and combine the copies each branch holds.

### parse_holdings
`parse_holdings(s: str) -> dict`  (قراءة سطر المقتنيات)
'RYD-01:3;JED-02:1' gives {'RYD-01': 3, 'JED-02': 1}; spaces around parts are ignored.
- parse_holdings("RYD-01:3;JED-02:1") == {"RYD-01": 3, "JED-02": 1}
- Must also: ignores spaces around codes and counts.

### total_copies
`total_copies(h: dict) -> int`  (مجموع النسخ)
The number of copies over all branches.
- total_copies({"RYD-01": 3, "JED-02": 1}) == 4
- Must also: an empty holding has 0 copies.

### empty_branches
`empty_branches(h: dict) -> list`  (الفروع التي لا تملك نسخا)
The codes of branches with 0 copies, sorted.
- empty_branches({"RYD-01": 3, "JED-02": 0}) == ["JED-02"]
- Must also: returns the codes sorted.

### merge_holdings
`merge_holdings(a: dict, b: dict) -> dict`  (دمج مقتنيات سجلين)
Add the copies of b to a, branch by branch.
- merge_holdings({"RYD-01": 3}, {"RYD-01": 2, "JED-02": 1}) == {"RYD-01": 5, "JED-02": 1}
- Must also: works when one side is empty.

