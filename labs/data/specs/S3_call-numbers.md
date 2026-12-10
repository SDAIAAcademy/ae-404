# S3 Dewey call-number ordering (ترتيب أرقام الطلب في تصنيف ديوي)
Parse Dewey call numbers and put them in shelf order.

### parse_call_number
`parse_call_number(cn: str) -> list`  (تحليل رقم الطلب)
Split into [class as a float, cutter in upper case]; ignore extra spaces.
- parse_call_number("297.122 SAL") == [297.122, "SAL"]
- parse_call_number("920 BIN") == [920.0, "BIN"]
- Must also: ignores extra spaces and lower-case cutters.

### compare_call_numbers
`compare_call_numbers(a: str, b: str) -> int`  (المقارنة بين رقمي طلب)
-1, 0 or 1 by class as a number, then by cutter.
- compare_call_numbers("100 A", "200 A") == -1
- compare_call_numbers("297.1 B", "297.1 A") == 1
- Must also: compares classes as numbers, not as text.

### shelf_order
`shelf_order(cns: list) -> list`  (ترتيب الرفوف)
Return the call numbers in shelf order (class as a number, then cutter).
- shelf_order(["900 B", "100 A", "297.1 C"]) == ["100 A", "297.1 C", "900 B"]
- Must also: puts 90 before 100 and 297.12 before 297.2.

### in_range
`in_range(cn: str, start: str, end: str) -> bool`  (هل يقع رقم الطلب ضمن نطاق الرف)
True when cn is between start and end in shelf order, both ends included.
- in_range("297.1 C", "200 A", "300 A") == true
- in_range("900 B", "200 A", "300 A") == false
- Must also: includes both ends of the range.

