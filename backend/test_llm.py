from services.llm_service import generate_summary
from services.rag_service import (
    retrieve_report_context,
    build_context
)

report_text = """
Hemoglobin: 10.2 g/dL
WBC: 12000 cells/µL
Platelet Count: 250000 /µL
MCV: 75 fL
"""

# Retrieve relevant medical knowledge
chunks = retrieve_report_context(report_text)

# Convert retrieved chunks into context
medical_context = build_context(chunks)

# Generate summary
summary = generate_summary(
    report_text=report_text,
    medical_context=medical_context
)

print("\n========== GENERATED SUMMARY ==========\n")
print(summary)