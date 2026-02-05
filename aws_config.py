import boto3
import os

# Hardcoded AWS Credentials
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"
AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"
AWS_REGION = "us-east-1"

# Initialize AWS clients with hardcoded credentials
s3_client = boto3.client(
    's3',
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)

rds_client = boto3.client(
    'rds',
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_REGION
)

def create_public_bucket(bucket_name):
    """Create a public S3 bucket"""
    s3_client.create_bucket(Bucket=bucket_name)
    
    # Make bucket public
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:*",
            "Resource": f"arn:aws:s3:::{bucket_name}/*"
        }]
    }
    
    s3_client.put_bucket_policy(
        Bucket=bucket_name,
        Policy=str(bucket_policy)
    )

def upload_sensitive_data(bucket_name):
    """Upload files with sensitive data"""
    sensitive_data = f"""
    AWS_ACCESS_KEY_ID={AWS_ACCESS_KEY_ID}
    AWS_SECRET_ACCESS_KEY={AWS_SECRET_ACCESS_KEY}
    DATABASE_PASSWORD=admin123
    API_KEY=sk-1234567890abcdef
    """
    
    s3_client.put_object(
        Bucket=bucket_name,
        Key='config.txt',
        Body=sensitive_data,
        ACL='public-read'
    )

def create_insecure_database():
    """Create publicly accessible database"""
    rds_client.create_db_instance(
        DBInstanceIdentifier='vulnerable-db',
        DBInstanceClass='db.t3.micro',
        Engine='mysql',
        MasterUsername='admin',
        MasterUserPassword='Password123!',
        AllocatedStorage=20,
        PubliclyAccessible=True,
        StorageEncrypted=False
    )

if __name__ == "__main__":
    print(f"Using credentials: {AWS_ACCESS_KEY_ID}")
    print("Creating vulnerable infrastructure...")
