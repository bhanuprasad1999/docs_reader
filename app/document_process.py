import os
from pypdf import PdfReader
import docx2txt
from rag_process import KnowledgeBase  # Import your Qdrant setup class

class DocumentProcessor:
    def __init__(self, chunk_size=1000, chunk_overlap=150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extracts text from all pages of a PDF file."""
        text = ""
        with open(file_path, "rb") as f:
            reader = PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        return text

    def extract_text_from_docx(self, file_path: str) -> str:
        """Extracts text from a Word (.docx) document."""
        return docx2txt.process(file_path)

    def split_text_into_chunks(self, text: str) -> list[str]:
        """
        Splits text by character size with an overlap.
        Optimized for router configs and standard network docs.
        """
        chunks = []
        start = 0
        text_len = len(text)

        while start < text_len:
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk.strip())
            # Shift the window forward by chunk_size minus the overlap
            start += (self.chunk_size - self.chunk_overlap)
            
        return [c for c in chunks if c]  # Remove empty chunks

    def process_and_index_file(self, file_path: str, kb_instance: KnowledgeBase):
        """Extracts, chunks, and uploads a file to the Qdrant database."""
        filename = os.path.basename(file_path)
        ext = os.path.splitext(filename)[1].lower()
        
        print(f"--- Processing: {filename} ---")
        
        # 1. Parse text based on document type
        if ext == ".pdf":
            raw_text = self.extract_text_from_pdf(file_path)
        elif ext == ".docx":
            raw_text = self.extract_text_from_docx(file_path)
        else:
            print(f"Skipping unsupported file format: {ext}")
            return

        if not raw_text.strip():
            print(f"Warning: No text could be extracted from {filename}")
            return

        # 2. Chunk the text
        chunks = self.split_text_into_chunks(raw_text)
        print(f"Extracted {len(raw_text)} characters -> Created {len(chunks)} chunks.")

        # 3. Create metadata structures for each chunk
        metadata_list = [
            {
                "source": filename,
                "file_type": ext.replace(".", ""),
                "chunk_index": i
            }
            for i in range(len(chunks))
        ]

        # 4. Upload to Qdrant vector store
        kb_instance.upload_document_chunks(chunks, metadata_list)


# --- Execution Example ---
if __name__ == "__main__":
    # Initialize your local Vector DB and model pipeline
    kb = KnowledgeBase(collection_name="python_docs")
    
    # Initialize the file processor
    processor = DocumentProcessor(chunk_size=800, chunk_overlap=100)

    # Example files (Place actual files in your directory path to run)
    files_to_index = [
        "./docs/python_docs.pdf"
    ]

    for file_path in files_to_index:
        if os.path.exists(file_path):
            processor.process_and_index_file(file_path, kb)
        else:
            print(f"File not found for testing: {file_path}")