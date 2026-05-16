from pathlib import Path
from app.embeddings.vector_store import VectorStore
from app.ingestion.file_registry import FileRegistry

from app.config.settings import (
    PROCESSED_DATA_DIR
)

from app.config.settings import (
    RAW_DATA_DIR
)


class FileManager:

    @staticmethod
    def get_uploaded_files():

        files = []

        for file_path in RAW_DATA_DIR.rglob("*"):

            if file_path.is_file():

                files.append(file_path)

        return sorted(files)

    @staticmethod
    def delete_file(file_path):

        path = Path(file_path)

        if not path.exists():

            return False

        file_name = path.name

        # =========================
        # DELETE RAW FILE
        # =========================

        path.unlink()

        # =========================
        # DELETE CHROMA DATA
        # =========================

        vector_store = VectorStore()

        vector_store.delete_file_chunks(
            file_name
        )

        # =========================
        # DELETE REGISTRY ENTRY
        # =========================

        registry = FileRegistry(

            PROCESSED_DATA_DIR
            / "file_registry.json"
        )

        registry.remove_file(
            file_name
        )

        return True