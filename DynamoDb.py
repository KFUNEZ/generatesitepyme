import boto3
import botocore
from botocore.exceptions import ClientError
import os
import json

DYNAMO_SITE_REQUEST_TABLE = os.environ['DYNAMODB_TABLE_NAME']

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(DYNAMO_SITE_REQUEST_TABLE)

def update_company_info_from_dynamodb(partition_key, sort_key=None, nuevos_valores={}):
    # Validación previa
    if not partition_key or not nuevos_valores:
        raise ValueError("Se requiere PartitionKey y al menos un valor a actualizar")

    # Construcción de expresión de actualización
    update_expr = "SET " + ", ".join([f"#{k}=:{k}" for k in nuevos_valores])
    expr_attr_names = {f"#{k}": k for k in nuevos_valores}
    expr_attr_values = {f":{k}": v for k, v in nuevos_valores.items()}

    # Clave primaria
    key = {'company_id': partition_key}    
    try:
        response = table.update_item(
            Key=key,
            UpdateExpression=update_expr,
            ExpressionAttributeNames=expr_attr_names,
            ExpressionAttributeValues=expr_attr_values,
            ReturnValues="ALL_NEW"
        )        
        return response.get('Attributes', {})
    except ClientError as e:
        raise RuntimeError(f"Error actualizando el item: {e.response['Error']['Message']}")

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

