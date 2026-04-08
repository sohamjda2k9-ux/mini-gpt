import fitz  # PyMuPDF
import os

pdf_path = r"C:\Users\Parth\Downloads\Datascience_Book.pdf" # <<-- Make sure this path is correct
txt_path = "data_science.txt"  # Output text file path

if os.path.exists(pdf_path):
    doc = fitz.open(pdf_path)
    with open(txt_path, 'w', encoding='utf-8') as f:
        for page in doc:
            f.write(page.get_text())
    doc.close()
    print("✅ Success! File saved at:", txt_path)
else:
    print("❌ File not found. Please check the path.")
