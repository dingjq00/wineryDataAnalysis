from pypdf import PdfReader

pdf_path = "/Users/dingjq/IdeaProjects/wineryDataAnalysis/酿酒报警情况汇报.pdf"

try:
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    print(text)
except Exception as e:
    print(f"Error reading PDF: {e}")
