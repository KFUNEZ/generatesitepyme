import boto3
import botocore.config
import json
from datetime import datetime
from Models.GenerateRequest import GenerateRequest
import requests


def lambda_handler(event, context):

    websiteCreationRequestId = event.get("WebsiteCreationRequestId", "74417b3e-2b97-408f-9268-bc9f9dbba376")
    # Fetch company information from DynamoDB
    company_info = get_company_info_from_dynamodb(websiteCreationRequestId)
    company_obj = GenerateRequest.from_dict(json.loads(company_info))
    # Call the function to generate HTML
    response = generate_html(company_obj)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "HTML generation initiated successfully.",
            "html": response["body"]
        })
    }


def generate_html(generateRequest: GenerateRequest):

    bedrock_client = boto3.client("bedrock-runtime", region_name="us-east-1")

    prompt = f"""Create an innovative static HTML page that showcases the **{generateRequest.companyName}** brand. Incorporate the following elements:
    1. **Design & Colors**: Match the primary color **{generateRequest.companyPrimaryColor}** and accent color **{generateRequest.companyAccentColor}** from the provided images.
    2. **Images**: Including provided images for **{generateRequest.companyName}**.
    3. **Company Description**: {generateRequest.companyDescription}
    4. **Animations & Transitions**: Add smooth transitions and simple animations to make the page engaging and dynamic.
    5. **Layout**: Ensure the layout is visually appealing, responsive, and highlights both the logo and product image.
    6. **Contact Information**: Include the following contact details: {', '.join(generateRequest.contact)}.
    """

    # Call Bedrock with MCP S3 tool
    response = groq(prompt)
    return response

def groq(prompt: str) -> str:
    json = f"""{{
                "model": "meta-llama/llama-4-scout-17b-16e-instruct",
                "messages": [{{
                    "role": "user",
                    "content": "{prompt}"
                }}]
            }}"""
    headersAuth = {
        'Authorization': 'Bearer ' + "YOURAPIKEY",
    }
    request = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headersAuth, data=json,verify=True)
    data = request.json()
    content = data["choices"][0]["message"]["content"]  #
    return content

def get_company_info_from_dynamodb(requestId: str):

    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = dynamodb.Table('WebsitesCreationRequests')
    
    try:
        response = table.get_item(Key={'WebsiteCreationRequestId': requestId})
        if 'Item' in response:
            return json.dumps(response['Item'])
        else:
            return None
        
        
    except botocore.exceptions.ClientError as e:
        print(f"Error fetching data from DynamoDB: {e.response['Error']['Message']}")
        return None

def store_generate_html_to_s3(data: str, pyme: str) -> str:
    s3 = boto3.resource('s3')
    bucketName = "generalUserSitesBuckets"
    s3Directory = "generates/" + pyme + "/index.html"
    s3.Object(bucketName, s3Directory).put(
        Body=data,
        ContentType='text/html'
    )



def get_CompanyImageInBase64(generateRequest: GenerateRequest) -> str:
    s3 = boto3.client('s3')
    bucket_name = "generalUserSitesBuckets"

    for image in generateRequest.imagesName:
        if not image:
            continue
        image_key = f"/uploadImages/{generateRequest.companyName}/{image}"
        try:
            response = s3.get_object(Bucket=bucket_name, Key=image_key)
            image_data = response['Body'].read()
            generateRequest.imagesData.append(image_data.decode('utf-8'))
        except botocore.exceptions.ClientError as e:
            print(f"Error fetching image from S3: {e.response['Error']['Message']}")
            return None