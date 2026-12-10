# S4 Hijri and Gregorian catalogue years (سنوات الفهرسة الهجرية والميلادية)
Read publication years written in either calendar and either digit set.

### to_western_digits
`to_western_digits(s: str) -> str`  (تحويل الأرقام إلى الأرقام الغربية)
Replace Arabic-Indic digits (U+0660 to U+0669) and Eastern Arabic-Indic digits (U+06F0 to U+06F9) with 0 to 9.
- to_western_digits("١٤٣٥") == "1435"
- to_western_digits("2014") == "2014"
- Must also: handles Eastern Arabic-Indic digits too.

### parse_year
`parse_year(s: str) -> list`  (قراءة السنة وتقويمها)
Return ['H', year] when the text has هـ or AH, otherwise ['G', year]; digits in any set.
- parse_year("1435 هـ") == ["H", 1435]
- parse_year("2014") == ["G", 2014]
- Must also: reads هـ written without a space.

### hijri_to_gregorian
`hijri_to_gregorian(h: int) -> int`  (السنة الميلادية التي تبدأ فيها السنة الهجرية)
The Gregorian year in which Hijri year h begins: floor(h * 0.97 + 621.57).
- hijri_to_gregorian(1446) == 2024
- hijri_to_gregorian(1410) == 1989
- Must also: uses floor, not rounding.

### decade_label
`decade_label(year: list) -> str`  (تسمية العقد)
['G', 2014] gives '2010s'; ['H', 1435] gives '1430s AH'.
- decade_label(["G", 2014]) == "2010s"
- decade_label(["G", 1999]) == "1990s"
- Must also: labels Hijri decades with AH.

