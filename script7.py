import json
import requests
import boto3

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
    request = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headersAuth, data=json,
                            verify=True)
    data = request.json()
    content = data["choices"][0]["message"]["content"]  #
    return content

def generate_pyme_html(data: str, pyme: str) -> str:
    s3 = boto3.resource('s3')
    name_bucket = "pruebacapstone"
    s3_generate_dir = "site/generate/" + pyme + "/index.html"
    s3.Object(name_bucket, s3_generate_dir).put(
        Body=data,
        ContentType='text/html'
    )

def lambda_handler(event, context):
    # content_prompt = "Create an innovative static HTML page that showcases the jugos brand. Incorporate the following elements: 1. *Design & Colors*: Match the primary and accent colors from the provided images (classic jugos orange, blue and black). 2. *Images*: Include both provided images url exist (the jugos logo and a bottle of jugo) in the design. 3. *Company Description*: Jugos is a globally recognized beverage company founded in 1886, known for its signature cola and commitment to refreshing the world with moments of happiness. The brand’s identity blends tradition with innovation, making it one of the most iconic names in the industry. 4. *Animations & Transitions*: Add smooth transitions and simple animations to make the page engaging and dynamic. 5. *Layout*: Ensure the layout is visually appealing, responsive, and highlights both the logo and product image."
    body = json.loads(event['body'])
    prompt = body['prompt']
    pyme = body['pyme']
    respuesta=groq(prompt)
    generate_pyme_html(respuesta,pyme)
    return {
        'statusCode': 200,
        'headers': "",
        'body': json.dumps("Exitoso")
    }