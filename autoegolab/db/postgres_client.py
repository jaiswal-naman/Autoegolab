import psycopg2
from psycopg2.extras import RealDictCursor
import os

class PostgresClient:
    def __init__(self):
        self.host = os.environ.get("POSTGRES_HOST", "localhost")
        self.port = os.environ.get("POSTGRES_PORT", "5432")
        self.db = os.environ.get("POSTGRES_DB", "autoegolab")
        self.user = os.environ.get("POSTGRES_USER", "autoegolab")
        self.password = os.environ.get("POSTGRES_PASSWORD", "password")

        # In a real scenario we use proper connection pooling, here we use direct connections
        self._init_db()

    def _get_conn(self):
        return psycopg2.connect(
            host=self.host, port=self.port, dbname=self.db,
            user=self.user, password=self.password,
            cursor_factory=RealDictCursor
        )

    def _init_db(self):
        try:
            conn = self._get_conn()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS episodes (
                    id UUID PRIMARY KEY,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    source_video TEXT,
                    pipeline_version VARCHAR(20),
                    task TEXT,
                    category VARCHAR(30),
                    display_name TEXT,
                    complexity_score FLOAT,
                    quality_score FLOAT,
                    segment_count INT,
                    duration_sec INT,
                    vla_instruction TEXT,
                    output_path TEXT,
                    status VARCHAR(20)
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            print(f"Warning: Could not connect to Postgres to initialize. {e}")

    def insert_episode(self, episode_data):
        try:
            conn = self._get_conn()
            cur = conn.cursor()
            columns = episode_data.keys()
            values = [episode_data[column] for column in columns]
            insert_statement = f"""
                INSERT INTO episodes ({','.join(columns)})
                VALUES ({','.join(['%s' for _ in columns])})
            """
            cur.execute(insert_statement, values)
            conn.commit()
            cur.close()
            conn.close()
        except Exception as e:
            print(f"Warning: Failed to insert episode to Postgres. {e}")
