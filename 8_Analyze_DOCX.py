from docx import Document

def check_docx():
    path = "Xtemplate modified max.docx"
    try:
        doc = Document(path)
        print(f"--- Document Structure: {path} ---")
        for i, para in enumerate(doc.paragraphs):
            if para.text.strip():
                print(f"[{i}] {para.text}")
    except Exception as e:
        print(f"Error reading docx: {e}")

if __name__ == "__main__":
    check_docx()
