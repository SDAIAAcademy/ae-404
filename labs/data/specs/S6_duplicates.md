# S6 Duplicate records (السجلات المكررة)
Find catalogue records that describe the same item and choose the one to keep.

### record_key
`record_key(rec: dict) -> str`  (مفتاح السجل)
The title casefolded with runs of spaces collapsed, then '|', then the year.
- record_key({"id": "R1", "title": "Rihla Ibn Battuta", "year": 1938}) == "rihla ibn battuta|1938"
- Must also: collapses spaces in the title.

### find_duplicates
`find_duplicates(records: list) -> list`  (مجموعات السجلات المكررة)
Groups of record ids that share a record_key, only groups of two or more, each sorted, the list sorted.
- find_duplicates([{"id": "R1", "title": "A", "year": 1}, {"id": "R2", "title": "a", "year": 1}, {"id": "R3", "title": "B", "year": 2}]) == [["R1", "R2"]]
- Must also: sorts the ids inside a group.

### pick_master
`pick_master(records: list) -> str`  (اختيار السجل الأساسي)
The id of the record with the most non-empty fields; on a tie, the smallest id.
- pick_master([{"id": "R1", "title": "A", "year": 1, "isbn": ""}, {"id": "R2", "title": "A", "year": 1, "isbn": "123"}]) == "R2"
- Must also: breaks a tie by the smallest id.

### duplicate_report
`duplicate_report(records: list) -> dict`  (تقرير التكرار)
{'groups': number of duplicate groups, 'to_merge': records that would be merged away (group size minus one, summed)}.
- duplicate_report([{"id": "R1", "title": "A", "year": 1}, {"id": "R2", "title": "a", "year": 1}, {"id": "R3", "title": "B", "year": 2}]) == {"groups": 1, "to_merge": 1}
- Must also: an empty catalogue has no groups.

