from services.ocr_services import extract_text
from services.parser_service import parse_report_text

file_path = "sterling-accuris-pathology-sample-report-unlocked-pages.pdf"

with open(file_path, "rb") as file:
    content = file.read()

# Extract text
text = extract_text(content, "application/pdf")

print("EXTRACTED TEXT:")
print(text)

# Convert text into structured results
results = parse_report_text(text)

print("\nSTRUCTURED RESULTS:")
for result in results:
    print(result)