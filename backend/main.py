
from pathlib import Path
from dotenv import load_dotenv

from document_loader import load_documents
from document_processor import preprocess_documents
from text_splitter import split_documents

load_dotenv()

DATA_DIR = Path(__file__).resolve().parent / "data"


# Step 1: Load documents
documents = load_documents(str(DATA_DIR))

print("\nTotal raw documents:", len(documents))


# Step 2: Preprocess documents
processed_documents = preprocess_documents(documents)

print("Total processed documents:", len(processed_documents))


# Step 3: Split documents
chunks = split_documents(processed_documents)

print("Total chunks:", len(chunks))


# Inspect first two chunks
for chunk in chunks[:2]:

    print("\n" + "=" * 50)

    print("Chunk Content:")
    print(chunk.page_content)

    print("\nChunk Metadata:")

    for key, value in chunk.metadata.items():
        print(f"{key}: {value}")
