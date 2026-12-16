from qdrant_client import models, QdrantClient
from ..VectorDBInterface import VectorDBInterface
from ..VectorDBEnums import DistanceMethodEnums
import logging
from typing import List
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5
from models.db_schemes import RetrievedDocument


class QdrantDBProvider(VectorDBInterface):

    def __init__(self, db_path: str, distance_method: str):

        self.client = None
        self.db_path = db_path
        self.distance_method = None

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT.value:
            self.distance_method = models.Distance.DOT

        self.logger = logging.getLogger(__name__)

    def connect(self):
        self.client = QdrantClient(path=self.db_path)

    def disconnect(self):
        if self.client:
            self.client.close()
        self.client = None

    def is_collection_existed(self, collection_name: str) -> bool:
        if not self.client:
            return False
        return self.client.collection_exists(collection_name=collection_name)

    def list_all_collections(self) -> List:
        return self.client.get_collections()

    def get_collection_info(self, collection_name: str) -> dict:
        return self.client.get_collection(collection_name=collection_name)

    def delete_collection(self, collection_name: str):
        if not self.is_collection_existed(collection_name):
            return False
        return self.client.delete_collection(collection_name=collection_name)

    @staticmethod
    def normalize_record_id(record_id):
        if record_id is None:
            return str(uuid4())
        if isinstance(record_id, int):
            return record_id

        record_id = str(record_id)
        if len(record_id) == 24:
            try:
                return str(UUID(hex=record_id.zfill(32)))
            except ValueError:
                pass

        try:
            return str(UUID(record_id))
        except ValueError:
            return str(uuid5(NAMESPACE_URL, record_id))

    def create_collection(
        self, collection_name: str, embedding_size: int, do_reset: bool = False
    ):
        if not self.client:
            self.logger.error("Qdrant client was not set")
            return False
        if embedding_size is None or embedding_size <= 0:
            self.logger.error("embedding_size must be greater than zero")
            return False

        if do_reset:
            _ = self.delete_collection(collection_name=collection_name)

        if not self.is_collection_existed(collection_name):
            _ = self.client.create_collection(
                collection_name=collection_name,
                vectors_config=models.VectorParams(
                    size=embedding_size, distance=self.distance_method
                ),
            )

            return True

        return False

    def insert_one(
        self,
        collection_name: str,
        text: str,
        vector: list,
        metadata: dict = None,
        record_id: str = None,
    ):

        if not self.is_collection_existed(collection_name):
            self.logger.error(
                f"Can not insert new record to non-existed collection: {collection_name}"
            )
            return False

        try:
            _ = self.client.upload_records(
                collection_name=collection_name,
                records=[
                    models.Record(
                        id=self.normalize_record_id(record_id),
                        vector=vector,
                        payload={"text": text, "metadata": metadata},
                    )
                ],
            )
        except Exception as e:
            self.logger.error(f"Error while inserting batch: {e}")
            return False

        return True

    def insert_many(
        self,
        collection_name: str,
        texts: list,
        vectors: list,
        metadata: list = None,
        record_ids: list = None,
        batch_size: int = 50,
    ):
        if not self.is_collection_existed(collection_name):
            self.logger.error(
                f"Cannot insert records into non-existent collection: {collection_name}"
            )
            return False

        if batch_size <= 0:
            self.logger.error("batch_size must be greater than zero")
            return False

        if len(texts) != len(vectors):
            self.logger.error("texts and vectors must contain the same number of items")
            return False

        if not texts:
            return True

        if record_ids is not None and len(record_ids) != len(texts):
            self.logger.error("record_ids must match the number of texts")
            return False

        if metadata is None:
            metadata = [None] * len(texts)
        elif len(metadata) != len(texts):
            self.logger.error("metadata must match the number of texts")
            return False

        if record_ids is None:
            record_ids = list(range(0, len(texts)))

        for i in range(0, len(texts), batch_size):
            batch_records = [
                models.Record(
                    id=self.normalize_record_id(record_ids[j]),
                    vector=vectors[j],
                    payload={"text": texts[j], "metadata": metadata[j]},
                )
                for j in range(i, min(i + batch_size, len(texts)))
            ]

            try:
                _ = self.client.upload_records(
                    collection_name=collection_name,
                    records=batch_records,
                )
            except Exception as e:
                self.logger.error(f"Error while inserting batch: {e}")
                return False

        return True

    def search_by_vector(self, collection_name: str, vector: list, limit: int = 5):
        if not self.is_collection_existed(collection_name):
            self.logger.error(
                f"Cannot search non-existent collection: {collection_name}"
            )
            return None
        if limit <= 0:
            self.logger.error("limit must be greater than zero")
            return None
        results = self.client.search(
            collection_name=collection_name, query_vector=vector, limit=limit
        )

        if not results or len(results) == 0:
            return None

        return [
            RetrievedDocument(**{
                "score": result.score,
                "text": result.payload["text"],
            })
            for result in results
        ]
