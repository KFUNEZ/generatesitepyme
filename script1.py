# This is a sample Python script.

# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
import boto3
from jinja2 import Template, Environment, FileSystemLoader

def print_hi(name):
    print(f'Hola {name}')


def generate_html_pyme(pyme):
    s3 = boto3.resource('s3')
    name_bucket = "pruebacapstone"
    bucket = s3.Bucket(name_bucket)

    s3_template_dir = "site/template/index.jinja"
    s3_generate_dir = "site/generate/"+pyme+"/index.html"

    pymes = [
        {"url": "/capstoneCRCH/pyme/189", "name": "189-KSOFT"},
        {"url": "/capstoneCRCH/pyme/190", "name": "190-ELIECER"},
        {"url": "/capstoneCRCH/pyme/191", "name": "191-FABIAN"},
        {"url": "/capstoneCRCH/pyme/192", "name": "192-EWALD"},
        {"url": "/capstoneCRCH/pyme/193", "name": "193-SARA"}
    ]



    for obj in bucket.objects.all():
        key = obj.key
        #body = obj.get()['Body'].read()
        #print(f"{key}: {body}")
        if key==s3_template_dir:
            #print(f"{key}: {body}")
            data = obj.get()['Body'].read().decode('utf-8')
            template = Template(data)
            output_template = template.render(pymes=pymes, total=len(pymes))
            print(output_template)

            s3.Object(name_bucket, s3_generate_dir).put(
                Body=output_template
            )


def list_s3_buckets():
    try:
        s3 = boto3.client('s3')
        response = s3.list_buckets()

        print('S3 Buckets Existentes:')
        if response['Buckets']:
            for bucket in response['Buckets']:
                print(f"  - Nombre: {bucket['Name']}, Fecha de Creación: {bucket['CreationDate']}")
        else:
            print("No S3 buckets found in this account.")

    except Exception as e:
        print(f"An error occurred: {e}")

def insert_pyme(pyme):
    try:
        table = "pymes"
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table(table)

        table.put_item(
            Item={
                'id':2,
                'name': pyme,
                'age': 35,
                'account_type': 'premier_user'
            }
        )
        print("Insertó")
    except Exception as e:
        print(f"An error occurred: {e}")
# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    print_hi('KSOFT: hoy si conectado al AWS')
    #list_s3_buckets()
    generate_html_pyme("KSOFT")
    #insert_pyme("pymes")
# See PyCharm help at https://www.jetbrains.com/help/pycharm/
