import boto3
import botocore.config
import json
from datetime import datetime
from Models.GenerateRequest import GenerateRequest
from pathlib import Path
import re





def lambda_handler(event, context):

    websiteCreationRequestId = event["WebsiteCreationRequestId"]
    # Fetch company information from DynamoDB
    company_info = get_company_info_from_dynamodb(websiteCreationRequestId)
    company_obj = GenerateRequest.from_dict(json.loads(company_info))
    
    get_CompanyImageInBase64(company_obj)
    

    # Call the function to generate HTML
    response = generate_html(company_obj)

def generate_html(generateRequest: GenerateRequest):

    bedrock_client = boto3.client("bedrock-runtime", region_name="us-east-1")

    prompt = f"""Create an innovative static HTML page that showcases the **{generateRequest.companyName}** brand. Incorporate the following elements:
    1. **Design & Colors**: Match the primary color **{generateRequest.companyPrimaryColor}** and accent color **{generateRequest.companyAccentColor}** from the provided images.
    2. **Images**: Including provided images for **{generateRequest.companyName}**.
    3. **Company Description**: {generateRequest.companyDescription}
    4. **Animations & Transitions**: Add smooth transitions and simple animations to make the page engaging and dynamic.
    5. **Layout**: Ensure the layout is visually appealing, responsive, and highlights both the logo and product image create a carrusel with images we are adding to the request and use their s3 url.
    6. **Contact Information**: Include the following contact details: {', '.join(generateRequest.contact)}.
    """

    content = [
        {"text": prompt}
    ]
    for image in generateRequest.imagesData:
        content.append(image)

    # Call Bedrock with MCP S3 tool
    response = bedrock_client.converse(
        modelId="amazon.nova-lite-v1:0",
        messages=[
            {
                "role": "user",
                "content": content
            }
        ],
        inferenceConfig={"maxTokens": 800, "temperature": 0.5, "topP": 0.9},
    )
    
    response = response["output"]["message"]["content"][0]

    raw_text = response['text']
    # Remove the ```html and ending ```
    clean_html = raw_text.replace('```html\\n', '').replace('```', '')

    # Replace escaped newlines and backslashes
    clean_html = clean_html.encode().decode('unicode_escape')
        
    store_generate_html_to_s3(clean_html, generateRequest.companyName.lower().replace(" ", ""))
    return {
        "statusCode": 200,
        "body": response
    }

def get_company_info_from_dynamodb(requestId: str):

    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = dynamodb.Table('SitesCreationRequests')
    
    try:
        response = table.get_item(Key={'SiteCreationRequestId': requestId})
        if 'Item' in response:
            return json.dumps(response['Item'])
        else:
            return None
        
        
    except botocore.exceptions.ClientError as e:
        print(f"Error fetching data from DynamoDB: {e.response['Error']['Message']}")
        return None

def store_generate_html_to_s3(data: str, companyName: str) -> str:
    s3 = boto3.resource('s3')
    bucketName = "generalbucketsitegenerators"
    s3Directory = "generates/" + companyName + "/index.html"
    s3.Object(bucketName, s3Directory).put(
        Body=data,
        ContentType='text/html'
    )



def get_CompanyImageInBase64(generateRequest: GenerateRequest) -> list:
    s3 = boto3.client('s3')
    bucket_name = "generalbucketsitegenerators"
    images = []

    for image in generateRequest.imagesName:
        if not image:
            continue
        image_key = f"{generateRequest.companyName.lower().replace(" ", "")}/{image.lower()}"
        try:
            response = s3.get_object(Bucket=bucket_name, Key=image_key)
            image_data = response['Body'].read()
            images.append(
                {
                    "image":{
                        "format": "jpeg",
                        'source': {
                            "s3Location": {
                                "uri": f"s3://{bucket_name}/{image_key}",
                                "bucketOwner": "515966538406"
                                } 
                            }
                        } 
                }
            )
        except botocore.exceptions.ClientError as e:
            print(f"Error fetching image from S3: {e.response['Error']['Message']}")
            return None
    generateRequest.imagesData = images