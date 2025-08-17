import boto3
from jinja2 import Template

def print_hi(name):
    print(f'Hallo nochmal     {name}')


def generate_html_pyme(pyme):
    s3 = boto3.resource('s3')
    name_bucket = "pruebacapstone-default"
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
        if key==s3_template_dir:
            data = obj.get()['Body'].read().decode('utf-8')
            template = Template(data)
            output_template = template.render(pymes=pymes, total=len(pymes))
            print(output_template)

            s3.Object(name_bucket, s3_generate_dir).put(
                Body=output_template
            )

def lambda_handler(event, context):
    pyme = event.get("pyme", "KSOFT")  # valor por defecto
    return generate_html_pyme(pyme)
