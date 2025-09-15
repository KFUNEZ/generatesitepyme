
import boto3
import botocore
import os
import logging
from Models.GenerateRequest import GenerateRequest

BUCKET_NAME = os.environ.get('BUCKET_NAME', 'generalbucketsitegenerators')
DYNAMO_SITE_REQUEST_TABLE = os.environ['DYNAMODB_TABLE_NAME']
REGION = os.environ.get('REGION', 'us-east-1')


##TO-DO: Refactor to get images frmo S3 using company_bucket  
def get_CompanyImagesInBucket(generateRequest: GenerateRequest) -> list:
    s3 = boto3.client('s3')        
    PREFIX = f"assets/{generateRequest.company_bucket}/"
    images = []
    image_names = []

    try:
        logging.info(f"Listando objetos en bucket: {BUCKET_NAME}, prefijo: {PREFIX}")
        response = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=PREFIX)

        if 'Contents' not in response:
            raise ValueError(f"No se encontraron objetos en el bucket con el prefijo dado - BUCKET_NAME: {BUCKET_NAME}, prefijo: {PREFIX}")
      
        # Filtra solo imágenes por extensión
        imagenes = [
            obj['Key'] for obj in response['Contents']
            if obj['Key'].lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp'))
        ]
        for imagen in imagenes:
            #response = s3.get_object(Bucket=BUCKET_NAME, Key=imagen)
            #image_data = response['Body'].read()
            image_names.append(imagen.replace(f"assets/{generateRequest.company_bucket}/", ""))  # Extrae solo el nombre del archivo    
            images.append(
                {
                    "image":{
                        "format": obtenerExtension(imagen),  # Extrae la extensión sin el punto
                        'source': {
                            "s3Location": {
                                "uri": f"s3://{BUCKET_NAME}/{imagen}"
                            } 
                        }
                    } 
                }
            )            
    except Exception as e:
        raise RuntimeError(f'Error al listar objetos en S3: {str(e)}')   
    
    generateRequest.images_data = images
    generateRequest.images_name = image_names
    return []
    


def get_CompanyImageInBase64(generateRequest: GenerateRequest) -> None:
    s3 = boto3.client('s3')
    images = []

    for image in generateRequest.images_name:
        if not image:
            continue
        image_key = f"{generateRequest.company_id}/{image.lower()}"
        try:
            #response = s3.get_object(Bucket=BUCKET_NAME, Key=image_key)
           # image_data = response['Body'].read()
            images.append(
                {
                    "image":{
                        "format": "jpeg",
                        'source': {
                            "s3Location": {
                                "uri": f"s3://{BUCKET_NAME}/{image_key}"                                
                                } 
                            },
                        "name": image_key
                        } 
                }
            )
        except botocore.exceptions.ClientError as e:
            print(f"Error fetching image from S3: {e.response['Error']['Message']}")
    
    generateRequest.images_data = images
    
    
def obtenerExtension(imagen: str) -> str:
    ext = os.path.splitext(imagen)[1][1:]
    ext = ext.lower().lstrip(".")
    if ext == "jpg":
        return "jpeg"
    if ext in ["gif", "jpeg", "png", "webp"]:
        return ext
    return "unknown"  # o lanzar excepción si querés blindar
