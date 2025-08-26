import boto3
import botocore.config
import json
from datetime import datetime
from Models.GenerateRequest import GenerateRequest
from pathlib import Path
import re


bucket_name = "generalbucketsitegenerators"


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
    1. **Design & Colors**: Match the primary color **{generateRequest.companyPrimaryColor}** and accent color **{generateRequest.companyAccentColor}**.
    2. **Images**: Including provided images for **{generateRequest.companyName}**.
    3. **Company Description**: {generateRequest.companyDescription}
    4. **Animations & Transitions**: Add smooth transitions and simple animations to make the page engaging and dynamic.
    5. **Layout**: Ensure the layout is visually appealing, responsive, and highlights both the logo.
    6. **Carrousel**: Create a carousel with the images provided in the request, make sure the carrousel has arrow to move the images and the background color of the carrousel is {generateRequest.companyAccentColor}.
    7. **Contact Information**: Include the following contact details: {', '.join(generateRequest.contact)}.
    8. **Javascript**: Write the necessary javacript code so the users can interact with the carrousel of images in the same in the same html.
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
        inferenceConfig={"maxTokens": 2000, "temperature": 0.7, "topP": 0.9},
    )
    
    response = response["output"]["message"]["content"][0]

    raw_text = response['text']
    # Remove the ```html and ending ```
    clean_html = raw_text.replace('```html\\n', '').replace('```', '')

    # Replace escaped newlines and backslashes
    clean_html = clean_html.encode().decode('unicode_escape')

    listOfImagesUrl = []

    for image in generateRequest.imagesName:
        if not image:
            continue
        listOfImagesUrl.append(f"https://{bucket_name}.s3.us-east-1.amazonaws.com/{generateRequest.companyName.lower().replace(" ", "")}/{image.lower()}")
    
    stringOfImagesUrl = '   '.join(map(str, listOfImagesUrl))
    
    prompt = f"""
        Here are the instructions to modify the HTML code to include the images:
        1. **HTML Code**Using these urls that are separate by TAB {str(stringOfImagesUrl)} on this HTML document {clean_html} chage the url of the images present
        2. **Image Placement**: Ensure that the images are placed in a visually appealing manner, such as in a carousel or grid layout.
        3. **Responsiveness**: Make sure the images are responsive and look good on all devices.
        4. **Alt Text**: Add appropriate alt text to each image for accessibility.
        5. **Optimization**: Ensure that the images are optimized for web use to ensure fast loading times.
        6. **Styling**: Apply any necessary CSS styles to ensure the images blend well with the overall design of the page.
        7. **Logo placement**: Add image logo at the top or if present next to the company name, make sure to use the url that has logo on it.
        6. **Output**: Provide only the updated HTML code with the images included since it will be store in s3 bucket and remove any text in your response that is not HTML.
        """

    response = bedrock_client.converse(
        modelId="amazon.nova-lite-v1:0",
        messages=[
            {
                "role": "user",
                "content": [
                    {"text": prompt}
                ]
            }
        ],
        inferenceConfig={"maxTokens": 2000, "temperature": 0.7, "topP": 0.9},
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