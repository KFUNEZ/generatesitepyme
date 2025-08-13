import boto3
import botocore.config
import json
from datetime import datetime
from Models.GenerateRequest import GenerateRequest





def lambda_handler(event, context):

    websiteCreationRequestId = event.get("WebsiteCreationRequestId", "74417b3e-2b97-408f-9268-bc9f9dbba376")

    # Fetch company information from DynamoDB

    company_info = get_CompanyInfoFromDynamoDb(websiteCreationRequestId)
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
    2. **Images**: Include both provided images for **{generateRequest.companyName}** (logo and product image).
    3. **Company Description**: {generateRequest.companyDescription}
    4. **Animations & Transitions**: Add smooth transitions and simple animations to make the page engaging and dynamic.
    5. **Layout**: Ensure the layout is visually appealing, responsive, and highlights both the logo and product image."""

    # Call Bedrock with MCP S3 tool
    response = bedrock_client.converse(
        modelId="amazon.nova-lite-v1:0",
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ],
        inferenceConfig={"maxTokens": 512, "temperature": 0.5, "topP": 0.9},
    )

    # Extract model output
    model_output = response["output"][0]["content"][0]["text"]

    return {
        "statusCode": 200,
        "body": json.dumps({"html": model_output})
    }

def get_CompanyInfoFromDynamoDb(requestId: str):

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