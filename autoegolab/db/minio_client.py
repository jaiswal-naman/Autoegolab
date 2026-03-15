import os
import boto3
from botocore.exceptions import NoCredentialsError

class MinioClient:
    def __init__(self):
        self.endpoint_url = os.environ.get("S3_ENDPOINT_URL", "http://localhost:9000")
        self.access_key = os.environ.get("AWS_ACCESS_KEY_ID", "minioadmin")
        self.secret_key = os.environ.get("AWS_SECRET_ACCESS_KEY", "minioadmin")
        self.bucket_name = os.environ.get("S3_BUCKET_NAME", "autoegolab-raw")
        self.region_name = os.environ.get("AWS_REGION", "us-east-1")

        self.s3_client = boto3.client(
            's3',
            endpoint_url=self.endpoint_url,
            aws_access_key_id=self.access_key,
            aws_secret_access_key=self.secret_key,
            region_name=self.region_name
        )

        # Create bucket if it doesn't exist
        try:
            self.s3_client.create_bucket(Bucket=self.bucket_name)
        except Exception as e:
            pass # Bucket might already exist or S3 client might fail on init

    def upload_file(self, file_path, object_name=None):
        if object_name is None:
            object_name = os.path.basename(file_path)

        try:
            self.s3_client.upload_file(file_path, self.bucket_name, object_name)
            return True
        except Exception as e:
            print(f"Error uploading file to MinIO/S3: {e}")
            return False

    def list_files(self):
        try:
            response = self.s3_client.list_objects_v2(Bucket=self.bucket_name)
            if 'Contents' in response:
                return [obj['Key'] for obj in response['Contents']]
            return []
        except Exception as e:
            print(f"Error listing files from MinIO/S3: {e}")
            return []
