from app.ingestion.factory import LoaderFactory


class IngestionPipeline:

    @staticmethod
    def ingest(file_path):

        """
        Load a file using the appropriate loader.

        Returns:
            List[dict]
        """

        loader = LoaderFactory.get_loader(
            file_path
        )

        documents = loader.load(
            file_path
        )

        if not isinstance(
            documents,
            list
        ):

            raise ValueError(
                "Loader must return list"
            )

        return documents