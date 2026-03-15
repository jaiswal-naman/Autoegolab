import time
import os
from pipeline import run_pipeline
from db.minio_client import MinioClient

class S3Watcher:
    def __init__(self, bucket_name=None):
        self.minio = MinioClient()
        if bucket_name:
            self.minio.bucket_name = bucket_name
        self.processed_files = set()

    def poll(self):
        print(f"Polling S3 bucket: {self.minio.bucket_name}")
        while True:
            try:
                files = self.minio.list_files()
                new_files = [f for f in files if f.endswith(".mp4") and f not in self.processed_files]

                for f in new_files:
                    print(f"New file detected: {f}")
                    # In a real environment we would download the file first to a local temp dir
                    # Here we simulate by passing the s3 path
                    s3_path = f"s3://{self.minio.bucket_name}/{f}"
                    try:
                        run_pipeline(s3_path)
                        self.processed_files.add(f)
                    except Exception as e:
                        print(f"Pipeline failed for {f}: {e}")
            except Exception as e:
                print(f"Error polling S3: {e}")

            time.sleep(30)

if __name__ == "__main__":
    watcher = S3Watcher()
    watcher.poll()
