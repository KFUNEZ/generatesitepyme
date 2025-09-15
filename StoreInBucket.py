import os
import boto3

BUCKET_NAME = os.environ.get('BUCKET_NAME', 'generalbucketsitegenerators')
DYNAMO_SITE_REQUEST_TABLE = os.environ['DYNAMODB_TABLE_NAME']
REGION = os.environ.get('REGION', 'us-east-1')
# point to assets Bucket + Company Source Folder 

# point to assets Bucket + Company Source Folder 
def store_generate_html_to_s3(data: str, company_bucket: str, company_id: str) -> str:
    s3 = boto3.resource('s3')
    bucketName = BUCKET_NAME
    s3Directory = f"assets/{company_bucket}/{company_id}.html"
    s3.Object(bucketName, s3Directory).put(
        Body=data,
        ContentType='text/html'
    )
    return f"s3://{bucketName}/{s3Directory}"

def store_generate_css_to_s3(data: str, company_bucket: str, company_id: str) -> str:
    s3 = boto3.resource('s3')
    bucketName = BUCKET_NAME
    s3Directory = f"assets/{company_bucket}/{company_id}.html"
    s3.Object(bucketName, s3Directory).put(
        Body=data,
        ContentType='text/html'
    )
    return f"s3://{bucketName}/{s3Directory}"

