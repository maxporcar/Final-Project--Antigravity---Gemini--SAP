from pypdf import PdfReader
import os

def check_pdf():
    pdf_path = "XBusiness Analytics and AI Application Term Project.pdf"
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
        return

    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    
    # Simple search for "Report" keyword context
    print("--- PDF CONTENT EXTRACT ---")
    print(text[:2000]) # First 2000 chars to check structure
    
    if "Report" in text:
        idx = text.find("Report")
        print("\n--- REPORT SECTION ---")
        print(text[idx:idx+2000])

if __name__ == "__main__":
    check_pdf()
