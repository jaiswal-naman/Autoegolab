import lancedb
import pyarrow as pa
import os

class LanceDBClient:
    def __init__(self, db_path="skill_db"):
        self.db_path = db_path
        self.db = lancedb.connect(self.db_path)

        # define schema matching PRD LanceDB
        self.schema = pa.schema([
            pa.field("id", pa.string()),
            pa.field("skill_name", pa.string()),
            pa.field("verb", pa.string()),
            pa.field("noun", pa.string()),
            pa.field("task", pa.string()),
            pa.field("category", pa.string()),
            pa.field("source_video", pa.string()),
            pa.field("confidence", pa.float32()),
            pa.field("text_embedding", pa.list_(pa.float32(), 384)),
            pa.field("video_embedding", pa.list_(pa.float32(), 1024)),
            pa.field("thumbnail_bytes", pa.binary())
        ])

        if "skills" not in self.db.table_names():
            self.table = self.db.create_table("skills", schema=self.schema)
        else:
            self.table = self.db.open_table("skills")

    def upsert_skills(self, records):
        self.table.add(records)

    def search(self, query_embedding, limit=5):
        return self.table.search(query_embedding).limit(limit).to_list()
