def build_report(records):
    result = ""
    for r in records:
        result += f"{r.id}: {r.value}\n"
    return result
