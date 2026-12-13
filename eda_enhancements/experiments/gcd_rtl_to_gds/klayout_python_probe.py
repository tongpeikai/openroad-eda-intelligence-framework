import sys
print(sys.version)
try:
    import pya
    print("PYA_OK", pya.Layout)
except Exception as exc:
    print("PYA_FAIL", repr(exc))
try:
    import klayout.db as db
    print("DB_OK", db.Layout)
except Exception as exc:
    print("DB_FAIL", repr(exc))
