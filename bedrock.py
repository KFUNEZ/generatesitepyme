import boto3
import botocore.config
import json
from datetime import datetime
from Models.GenerateRequest import GenerateRequest





def lambda_handler(event, context):

    company_name = event.get("company_name", "RevivalStreetwear")
    companyPrimaryColor = event.get("primary_color", "#1e1e1e")
    accent_color = event.get("accent_color", "#f5f5f5")
    company_description = event.get(
        "company_description",
        "Revival Streetwear is a contemporary fashion brand blending urban style with cultural storytelling..."
    )


    generateRequest = GenerateRequest(
        companyName=company_name,
        companyDescription=company_description, 
        companyPrimaryColor=companyPrimaryColor,
        companyAccentColor=accent_color)

    # Call the function to generate HTML
    response = generate_html(generateRequest)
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
        modelId="anthropic.claude-3-sonnet-20240229-v1:0",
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
