"""Cloud storage service for AWS S3 integration."""
import boto3
import uuid
from typing import Optional
from botocore.exceptions import ClientError
import os

from app.config import settings


class CloudStorageService:
    """AWS S3 storage service for scalable file storage."""
    
    def __init__(self):
        self.bucket_name = getattr(settings, 's3_bucket', 'wrong-way-violations')
        self.aws_region = getattr(settings, 'aws_region', 'us-east-1')
        self.access_key = getattr(settings, 'aws_access_key', '')
        self.secret_key = getattr(settings, 'aws_secret_key', '')
        self.cloudfront_url = getattr(settings, 'cloudfront_url', '')
        
        # Initialize S3 client
        if self.access_key and self.secret_key:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=self.access_key,
                aws_secret_access_key=self.secret_key,
                region_name=self.region
            )
            self.use_cloud = True
        else:
            self.s3_client = None
            self.use_cloud = False
    
    def upload_file(self, file_path: str, folder: str = "violations") -> str:
        """Upload file to S3 and return URL."""
        if not self.use_cloud:
            # Return local path if S3 not configured
            return file_path
        
        file_ext = os.path.splitext(file_path)[1]
        s3_key = f"{folder}/{uuid.uuid4()}{file_ext}"
        
        try:
            self.s3_client.upload_file(
                file_path,
                self.bucket_name,
                s3_key,
                ExtraArgs={
                    'ContentType': 'image/jpeg' if file_ext in ['.jpg', '.jpeg'] else 'video/mp4'
                }
            )
            
            # Return CloudFront URL if available
            if self.cloudfront_url:
                return f"{self.cloudfront_url}/{s3_key}"
            return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
        
        except ClientError as e:
            print(f"S3 upload error: {e}")
            return file_path
    
    def upload_bytes(self, data: bytes, filename: str, folder: str = "violations") -> str:
        """Upload bytes to S3."""
        if not self.use_cloud:
            return filename
        
        s3_key = f"{folder}/{uuid.uuid4()}_{filename}"
        
        try:
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=data,
                ContentType='image/jpeg'
            )
            
            if self.cloudfront_url:
                return f"{self.cloudfront_url}/{s3_key}"
            return f"https://{self.bucket_name}.s3.{self.region}.amazonaws.com/{s3_key}"
        
        except ClientError as e:
            print(f"S3 upload error: {e}")
            return filename
    
    def delete_file(self, url: str) -> bool:
        """Delete file from S3."""
        if not self.use_cloud:
            return True
        
        # Extract key from URL
        if 'amazonaws.com' in url:
            key = url.split('.amazonaws.com/')[-1]
        elif self.cloudfront_url and self.cloudfront_url in url:
            key = url.replace(self.cloudfront_url + '/', '')
        else:
            return False
        
        try:
            self.s3_client.delete_object(Bucket=self.bucket_name, Key=key)
            return True
        except ClientError as e:
            print(f"S3 delete error: {e}")
            return False
    
    def get_presigned_url(self, key: str, expires: int = 3600) -> str:
        """Generate presigned URL for private file access."""
        if not self.use_cloud:
            return key
        
        try:
            return self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': key},
                ExpiresIn=expires
            )
        except ClientError:
            return key


# Singleton instance
_storage_service = None


def get_storage_service() -> CloudStorageService:
    """Get singleton storage service."""
    global _storage_service
    if _storage_service is None:
        _storage_service = CloudStorageService()
    return _storage_service
