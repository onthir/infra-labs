from dbfread import DBF

DBF_PATH = "PATIENTS.DBF"
CODEPAGE = "cp1252"

table = DBF(DBF_PATH, encoding=CODEPAGE)

# --- 1. THE STRUCTURE: every field, its FoxPro type, and its size ---
print("=" * 55)
print("FIELD DEFINITIONS")
print("=" * 55)
print(f"{'NAME':<12} {'TYPE':<6} {'LENGTH':<7} {'DECIMALS'}")
print("-" * 55)

type_meaning = {
    "C": "C  (text)",
    "N": "N  (number)",
    "D": "D  (date)",
    "L": "L  (true/false)",
    "M": "M  (memo / long text)",
    "F": "F  (float)",
    "I": "I  (integer)",
    "T": "T  (datetime)",
    "Y": "Y  (currency)",
}

for f in table.fields:
    pretty = type_meaning.get(f.type, f.type)
    print(f"{f.name:<12} {pretty:<14} {f.length:<7} {f.decimal_count}")

# --- 2. THE DATA: the live rows ---
print("\n" + "=" * 55)
print("ROWS (live records only; deleted ones are hidden)")
print("=" * 55)
for rec in table:
    print(dict(rec))