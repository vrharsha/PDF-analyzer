import os
import csv
import PyPDF2
import nltk

# Download NLTK data files (only first run)
nltk.download('punkt')
nltk.data.path.append(r'C:\Users\harsh\AppData\Roaming\nltk_data')

def extract_pdf_info(file_path):
    with open(file_path, 'rb') as f:
        reader = PyPDF2.PdfReader(f)
        metadata = reader.metadata if reader.metadata else {}
        text = ''
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + '\n'
    return metadata, text

def split_content(text):
    words = nltk.word_tokenize(text)
    sentences = nltk.sent_tokenize(text)
    paragraphs = [p for p in text.split('\n') if p.strip()]
    return words, sentences, paragraphs

def process_pdfs(folder_path, output_csv):
    data = []
    for filename in os.listdir(folder_path):
        if filename.lower().endswith('.pdf'):
            file_path = os.path.join(folder_path, filename)
            metadata, content = extract_pdf_info(file_path)
            words, sentences, paragraphs = split_content(content)
            data.append([
                filename,
                'PDF',
                dict(metadata),
                content,
                words,
                sentences,
                paragraphs
            ])
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow([
            'File Name', 'File Type', 'Metadata', 'Full Content',
            'Words', 'Sentences', 'Paragraphs'
        ])
        for row in data:
            writer.writerow([
                row[0], row[1], str(row[2]), row[3],
                ' | '.join(row[4]), ' | '.join(row[5]), ' || '.join(row[6])
            ])

if __name__ == '__main__':
    folder_path = '.'  # CHANGE to your folder path
    output_csv = 'output.csv'              # CHANGE to your desired output path
    process_pdfs(folder_path, output_csv)