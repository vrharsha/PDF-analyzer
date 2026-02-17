import os
import fitz  # PyMuPDF
import re
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
import pandas as pd

# Download required NLTK models with error handling
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    print("Downloading NLTK punkt tokenizer...")
    nltk.download('punkt')

# Define paths
PDF_FOLDER = "."
OUTPUT_CSV = "output/pdf_detailed_content.csv"


def clean_text(text):
    # Remove extra whitespace and normalize newlines
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def extract_pdf_text(filepath):
    try:
        doc = fitz.open(filepath)
        full_text = ""
        for page in doc:
            text = page.get_text()
            full_text += clean_text(text) + "\n"
        return full_text.strip()
    except Exception as e:
        print(f"[Read Error] {filepath}: {e}")
        return ""


def extract_structure(text):
    if not text:
        return {
            "Header": "",
            "WordCount": 0,
            "SentenceCount": 0,
            "ParagraphCount": 0,
            "Paragraphs": "",
            "Sentences": ""
        }

    # Basic header extraction: first non-empty line
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    header = lines[0] if lines else ""

    # Clean and split paragraphs
    paragraphs = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]

    # Get sentences and words
    try:
        sentences = sent_tokenize(text)
        words = word_tokenize(text)
    except Exception as e:
        print(f"[Tokenization Error]: {e}")
        sentences = []
        words = []

    return {
        "Header": header,
        "WordCount": len(words),
        "SentenceCount": len(sentences),
        "ParagraphCount": len(paragraphs),
        "Paragraphs": " ||| ".join(paragraphs[:5]),  # Store up to 5 paragraphs
        "Sentences": " ||| ".join(sentences[:5])  # Store up to 5 sentences
    }


# Analyze PDFs
results = []
for filename in os.listdir(PDF_FOLDER):
    if filename.lower().endswith(".pdf"):
        path = os.path.join(PDF_FOLDER, filename)
        print(f"Processing {filename}...")

        try:
            full_text = extract_pdf_text(path)
            structure = extract_structure(full_text)

            results.append({
                "FileName": filename,
                "Header": structure["Header"],
                "WordCount": structure["WordCount"],
                "SentenceCount": structure["SentenceCount"],
                "ParagraphCount": structure["ParagraphCount"],
                "SampleSentences": structure["Sentences"],
                "SampleParagraphs": structure["Paragraphs"]
            })
        except Exception as e:
            print(f"Error processing {filename}: {e}")

# Save to CSV
if results:
    df = pd.DataFrame(results)
    df.to_csv(OUTPUT_CSV, index=False, encoding='utf-8-sig')
    print(f"\n✅ Analysis complete! Results saved to: {OUTPUT_CSV}")
    print(f"Processed {len(results)} PDF files.")
else:
    print("No PDF files were processed successfully.")
