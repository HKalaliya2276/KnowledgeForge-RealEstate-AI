from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.chunking.chunk import Chunk

from app.config.settings import (
    CHUNK_SIZE,
    CHUNK_OVERLAP
)


class SmartChunker:

    @staticmethod
    def chunk(documents):

        splitter = RecursiveCharacterTextSplitter(

            chunk_size=CHUNK_SIZE,

            chunk_overlap=CHUNK_OVERLAP
        )

        chunks = []

        chunk_id = 0

        for document in documents:

            split_texts = splitter.split_text(
                document["text"]
            )

            for split in split_texts:

                metadata = document[
                    "metadata"
                ].copy()

                metadata["chunk_id"] = chunk_id

                chunk = Chunk(

                    text=split,

                    metadata=metadata
                )

                chunks.append(chunk)

                chunk_id += 1

        return chunks