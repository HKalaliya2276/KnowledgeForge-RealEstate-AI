from pypdf import PdfReader


class PDFLoader:

    @staticmethod
    def load(file_path):

        reader = PdfReader(file_path)

        documents = []

        for page_number, page in enumerate(
            reader.pages,
            start=1
        ):

            extracted = page.extract_text()

            if not extracted:

                continue

            documents.append({

                "text": extracted,

                "metadata": {

                    "source": str(file_path),

                    "file_name": file_path.split("/")[-1],

                    "file_type": "pdf",

                    "page": page_number
                }
            })

        return documents