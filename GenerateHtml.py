import os
import re
import boto3
import html
from StoreInBucket import store_generate_html_to_s3
from Models.GenerateRequest import GenerateRequest

BUCKET_NAME = os.environ.get('BUCKET_NAME', 'generalbucketsitegenerators')
DYNAMO_SITE_REQUEST_TABLE = os.environ['DYNAMODB_TABLE_NAME']
REGION = os.environ.get('REGION', 'us-east-1')

def generate_html(generateRequest: GenerateRequest):

    bedrock_client = boto3.client("bedrock-runtime", region_name=REGION)

    socials_raw = generateRequest.company_socials  # string plano
    if isinstance(socials_raw, str):
        socials_list = [s.strip() for s in socials_raw.split(",") if s.strip()]
    elif isinstance(socials_raw, list):
        socials_list = [s.strip() for s in socials_raw if isinstance(s, str) and s.strip()]
    else:
        socials_list = []

    if socials_list:
        contact_info = f"7. **Contact Information**: Include the following contact details: {', '.join(socials_list)}."
    else:
        contact_info = "7. **Contact Information**: No contact details available."



    prompt = f"""Create an innovative responsive and googlooking HTML page that showcases the **{generateRequest.company_name}** brand. Incorporate the following elements:
    1. **Design & Colors**: Match the primary color **{generateRequest.company_primary_color}** and accent color **{generateRequest.company_secondary_color}**.
    2. **Images**: Including provided images for **{generateRequest.company_name}**.
    3. **Company Description**: {generateRequest.company_description}
    4. **Animations & Transitions**: Add smooth transitions and simple animations to make the page engaging and dynamic.
    5. **Layout**: Ensure the layout is visually appealing, responsive, and highlights both the logo.
    6. **Carrousel**: Create a carousel with the images provided in the request on a framed section of the page.,
    7. **Behavior**: make sure the carrousel has arrow to move the images and the background color of the carrousel is {generateRequest.company_secondary_color}.    
    8. **Contact Information**: Include the following contact details: {contact_info}.
    9. **Address**: Include the following address details: {generateRequest.company_address}.
    10. **email**: Include the following email details: {generateRequest.company_email}.
    11. **Phone**: Include the following phone details: {generateRequest.company_phone}.    
    12. **Javascript**: Write the necessary javacript code so the users can interact with the carrousel of images in the same in the same html.    
    13. **Bootstrap**: Use bootstrap css and js to make it look better.
    14. **Output**: Provide only the HTML code since it will be store in s3 bucket and remove any text in your response that is not HTML.
    15. Consider the input prompt text in {generateRequest.company_prompt}
    16. DO NOT INCLUDE IMAGES YET, JUST THE HTML AND JAVASCRIPT CODE TO MAKE IT WORK.    
    17. Make sure the carrousel is responsive and works well on mobile devices. and images are centered and ajusted to size of the images
    18. Include the trademark "Emprendedoor"on the footer of the generated HTML
    """

    content = [
        {"text": prompt}
    ]
    
    try:
        for image in generateRequest.images_data:
            content.append(image)

    except Exception as e:
        raise  ValueError(f"Error appending images to prompt: {str(e)}")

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

    clean_html = html.unescape(clean_html)
    if re.search(r'\\[ntrbfua]', clean_html):  # Detecta secuencias escapadas
        # Replace escaped newlines and backslashes
        clean_html = clean_html.encode().decode('unicode_escape')


    #listOfImagesUrl: list[str] = []

    # *****  Validate once integratino is finish 
    imagenes_texto = ""
    try:
        imagenes_texto = "\n".join([
            f'<img src="{image}" alt="Gallery Image" style="max-height: {"150px" if "logo/" in image.lower() else "400px"};">'
            for image in generateRequest.images_name if image
        ])

    except Exception as e:
        raise ValueError(f"Error creating image tags: {str(e)}")
    
    prompt = f""" 
        Here are the instructions to modify the HTML code to include the images:
        1. **HTML Code**: THIS TAGS SHOULD BE USED >> {imagenes_texto} and include it on this HTML document {clean_html}
        2. **IMAGE TAGS**: Use the appropriate HTML tags to include the images in the document, do not mix them with other tags.
        3. **IMAGE FORMAT** : Ensure that the images has its HEIGHT and WIDTH set to fit well within the design of the page.
        4. **Logo placement**: Add image logo at the top, next to the company name, make sure to use the url that has logo on it. Use the tag that includes logo in the src.
        5. **LOGO SIZE**: If the image name contains "logo", set its height to 150px.
        6. **Image SIZE**: If the image name contains "logo", set its max height to 450px.
        7. **Input Prompt**: Consider the input prompt text in {generateRequest.company_prompt}
        8. **Image Format**: Ensure that the images are in a web-friendly format
        9. **Image Placement**: Ensure that the images are placed in a visually appealing manner, such as in a carousel or grid layout.
        10. **Image size**: set the appropiate html tags to adjust the size of the images to fit well within the design of the page.
        11. **Responsiveness**: Make sure the images are responsive and look good on all devices.
        12. **Alt Text**: Add appropriate alt text to each image for accessibility.
        13. **Optimization**: Ensure that the images are optimized for web use to ensure fast loading times.
        14. **Styling**: Apply any necessary CSS styles to ensure the images blend well with the overall design of the page and include it into the html.
        15. **Include bootstrap css and js**: Add the bootstrap css and js to the html to make it look better.
        16. **Output**: Provide only the updated HTML code with the images included since it will be store in s3 bucket and remove any text in your response that is not HTML.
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

    if clean_html.startswith('html'):
        clean_html = clean_html[4:]
    
    
    clean_html = html.unescape(clean_html)
    if re.search(r'\\[ntrbfua]', clean_html):  # Detecta secuencias escapadas
        # Replace escaped newlines and backslashes
        clean_html = clean_html.encode().decode('unicode_escape')

    try:        
        store_generate_html_to_s3(clean_html, generateRequest.company_bucket, generateRequest.company_id)
        return {
            "status": "success",
            "message": "HTML generated and stored successfully",
            "s3_path": f"s3://{BUCKET_NAME}/assets/{generateRequest.company_bucket}/{generateRequest.company_id}.html"
        }    
    except Exception as e:
        raise RuntimeError(f"Error storing HTML to S3: {str(e)}")   
    

def get_company_info_from_dynamodb(requestId: str):
    dynamodb = boto3.resource('dynamodb')
    table = dynamodb.Table(DYNAMO_SITE_REQUEST_TABLE)
        
    try:
        response = table.get_item(Key={'company_id': requestId})
        item = response.get('Item')
        return item
            
    except botocore.exceptions.ClientError as e:
        raise RuntimeError(f"Error fetching data from DynamoDB: {e.response['Error']['Message']}")
        
    except botocore.exceptions.ClientError as e:
        raise RuntimeError(f"Error fetching data from DynamoDB: {e.response['Error']['Message']}")
    
