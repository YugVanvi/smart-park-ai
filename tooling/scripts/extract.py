import fitz

doc = fitz.open(r'c:\Users\YUG\OneDrive\Desktop\Smart Park\Help me build the code with this two.pdf')
text = '\n'.join([page.get_text() for page in doc])

with open(r'c:\Users\YUG\OneDrive\Desktop\Smart Park\extracted_text.txt', 'w', encoding='utf-8') as f:
    f.write(text)
