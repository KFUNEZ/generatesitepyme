import boto3
import botocore.config
import json

from Models.GenerateRequest import GenerateRequest
from GenerateHtml import generate_html
from DynamoDb import get_company_info_from_dynamodb
from DynamoDb import update_company_info_from_dynamodb
from GetBucketData import get_CompanyImagesInBucket


def lambda_handler(event, context):

    payload = json.loads(event.get("body", "{}"))
    websiteCreationRequestId = payload.get("company_id")
    # Fetch company information from DynamoDB
    try:
        if not websiteCreationRequestId or len(websiteCreationRequestId) < 1:
            return {
                "statusCode": 400,
                "body": json.dumps({
                    "error": "Invalid body input",
                    "message": "company_id is required",
                    "payload": payload
                })
            }
        #GetDyanmoDBData
        company_info = get_company_info_from_dynamodb(websiteCreationRequestId)        
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": "Unable to retrieve DyanmoDB data",
                "message": str(e)
            })
        }
    
    if not company_info:
        return {
            "statusCode": 404,
            "body": json.dumps({
                "error": "Company not found",
                "message": f"No company found with ID {websiteCreationRequestId}"
            })
        }
    try:
        company_obj = GenerateRequest.from_dict(company_info)
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": "Error parsing company data",
                "message": str(e),
                "input": company_info
            })
        }
    
    #Refactorizar para obtener imagenes desde S3
    try:    
        get_CompanyImagesInBucket(company_obj)

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": "Error fetching images from S3",
                "message": str(e),
                "input": company_info
            })
        }
    
    
    # Call the function to generate HTML
    try: 
        generate_html(company_obj)

    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "error": "Error generating HTML",
                "message": str(e)
            })
        }
    
    try:
        if company_obj.company_status == "Sitio Publicado":
            status = "Sitio Publicado"
        elif company_obj.company_status == "Registrado":
            status = "Sitio Generado"
        else:
            status = "Sitio Generado"

        update_company_info_from_dynamodb(
            partition_key=company_obj.company_id,
            nuevos_valores={
                "company_status": status
            }
        )

        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type,Authorization",
                "Access-Control-Allow-Methods": "POST,OPTIONS",
                "Access-Control-Allow-Credentials": "true",
                "Content-Type": 'application/json'
            },
            "body": json.dumps({
                "message": "company HTML successfully generated"                    
            })
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type,Authorization",
                "Access-Control-Allow-Methods": "POST,OPTIONS",
                "Access-Control-Allow-Credentials": "true",
                "Content-Type": 'application/json'
            },
            "body": json.dumps({
                "error": "Error updating DynamoDB status",
                "message": str(e)
            })
        }