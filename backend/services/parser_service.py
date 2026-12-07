
import re

RESULT_PATTERN = re.compile(
    r"^(?P<name>.+?)\s+"
    r"(?P<value>[<>]?\s*-?\d+(?:\.\d+)?)\s*"
    r"(?P<unit>[A-Za-zµμ/%0-9.^*]+(?:/[A-Za-zµμ0-9.^*]+)?)?\s+"
    r"(?P<low>-?\d+(?:\.\d+)?)\s*[-–]\s*"
    r"(?P<high>-?\d+(?:\.\d+)?)$"
)

def determine_status(value, low, high):

    # Do not compare values like <5 or >100 numerically yet.
    try:
        numeric_value = float(value)
    except ValueError:
        return "Unknown"

    if numeric_value < low:
        return "Low"

    elif numeric_value > high:
        return "High"

    return "Normal"

def parse_report_text(extracted_text: str):

    results = []

    for line in extracted_text.splitlines():

        line = line.strip()

        if not line:
            continue

        match = RESULT_PATTERN.match(line)

        if not match:
            continue

        data = match.groupdict()

        value = data["value"].replace(" ", "")
        low = float(data["low"])
        high = float(data["high"])

        status = determine_status(value, low, high)

        results.append({
            "test_name": data["name"].strip(),
            "test_value": value,
            "unit": data["unit"] or "",
            "reference_range": f"{low} - {high}",
            "status": status
        })

    return results