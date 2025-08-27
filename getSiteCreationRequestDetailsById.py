import boto3
import json

def lambda_handler(event, context):
    site_creation_request_id = event.get("SiteCreationRequestId")
    if not site_creation_request_id:
        return {
            "statusCode": 400,
            "body": "SiteCreationRequestId is required in the event."
        }

    dynamodb = boto3.client('dynamodb', region_name='us-east-1')
    table_name = 'SitesCreationRequests'

    try:
        response = dynamodb.get_item(
            TableName=table_name,
            Key={
                'SiteCreationRequestId': {'S': site_creation_request_id}
            }
        )
        if 'Item' in response:
            item = response['Item']
            result = {
                "SiteCreationRequestId": item["SiteCreationRequestId"]["S"],
                "CompanyAccentColor": item["CompanyAccentColor"]["S"],
                "CompanyDescription": item["CompanyDescription"]["S"],
                "CompanyName": item["CompanyName"]["S"],
                "CompanyOwner": item["CompanyOwner"]["S"],
                "CompanyPrimaryColor": item["CompanyPrimaryColor"]["S"],
                "Contact": [c["S"] for c in item["Contact"]["L"]],
                "Images": [img["S"] for img in item["Images"]["L"]]
            }
            return {
                "statusCode": 200,
                "body": json.dumps(result)
            }
        else:
            return {
                "statusCode": 404,
                "body": "No se encontró la solicitud con el ID proporcionado."
            }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": f"Error al consultar DynamoDB: {str(e)}"
        }