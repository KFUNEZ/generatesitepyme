import boto3
import json

def lambda_handler(event, context):
    # Inicializar el cliente DynamoDB
    dynamodb = boto3.client('dynamodb', region_name='us-east-1')
    table_name = 'SitesCreationRequests'

    try:
        # Escanear la tabla para obtener solo SiteCreationRequestId y CompanyName
        response = dynamodb.scan(
            TableName=table_name,
            ProjectionExpression="SiteCreationRequestId, CompanyName"
        )
        items = response.get('Items', [])

        # Extraer SiteCreationRequestId y CompanyName
        results = [
            {
                "SiteCreationRequestId": item["SiteCreationRequestId"]["S"],
                "CompanyName": item["CompanyName"]["S"]
            }
            for item in items
        ]

        return {
            "statusCode": 200,
            "body": json.dumps(results)
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": f"Error al consultar DynamoDB: {str(e)}"
        }