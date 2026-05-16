import chromadb

from app.config.settings import CHROMA_DIR

from app.chunking.chunk import Chunk


class VectorStore:

    _client = None

    _collection = None

    def __init__(self):

        # =========================
        # SINGLETON CLIENT
        # =========================

        if VectorStore._client is None:

            VectorStore._client = (

                chromadb.PersistentClient(
                    path=str(CHROMA_DIR)
                )
            )

        self.client = VectorStore._client

        # =========================
        # SINGLETON COLLECTION
        # =========================

        if VectorStore._collection is None:

            VectorStore._collection = (

                self.client.get_or_create_collection(
                    name="cybersec_rag"
                )
            )

        self.collection = (
            VectorStore._collection
        )

    # =========================
    # ADD CHUNKS
    # =========================

    def add_chunks(

        self,

        chunks,

        embeddings
    ):

        ids = []

        documents = []

        metadatas = []

        for chunk in chunks:

            source_name = (
                chunk.metadata["file_name"]
            )

            chunk_id = (
                chunk.metadata["chunk_id"]
            )

            ids.append(
                f"{source_name}_{chunk_id}"
            )

            documents.append(
                chunk.text
            )

            metadatas.append(
                chunk.metadata
            )

        self.collection.add(

            ids=ids,

            documents=documents,

            embeddings=embeddings,

            metadatas=metadatas
        )

    # =========================
    # SEARCH
    # =========================

    def search(

        self,

        query_embedding,

        top_k=5
    ):

        return self.collection.query(

            query_embeddings=[
                query_embedding
            ],

            n_results=top_k
        )

    # =========================
    # GET ALL CHUNKS
    # =========================

    def get_all_chunks(self):

        results = self.collection.get()

        documents = (
            results.get(
                "documents",
                []
            )
        )

        metadatas = (
            results.get(
                "metadatas",
                []
            )
        )

        chunks = []

        for doc, metadata in zip(

            documents,

            metadatas
        ):

            chunks.append(

                Chunk(

                    text=doc,

                    metadata=metadata
                )
            )

        return chunks
    

    # =========================
    # DELETE FILE CHUNKS
    # =========================

    def delete_file_chunks(

        self,

        file_name
    ):

        results = self.collection.get()

        ids = results.get(
            "ids",
            []
        )

        metadatas = results.get(
            "metadatas",
            []
        )

        ids_to_delete = []

        for idx, metadata in enumerate(
            metadatas
        ):

            if metadata.get(
                "file_name"
            ) == file_name:

                ids_to_delete.append(
                    ids[idx]
                )

        if ids_to_delete:

            self.collection.delete(
                ids=ids_to_delete
            )

    # =========================
    # RESET DATABASE
    # =========================

    def reset_database(self):

        self.client.delete_collection(
            "cybersec_rag"
        )

        VectorStore._collection = (

            self.client.get_or_create_collection(
                name="cybersec_rag"
            )
        )

        self.collection = (
            VectorStore._collection
        )