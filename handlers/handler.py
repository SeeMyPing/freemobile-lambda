import requests
import boto3
import json
import os

ENDPOINT_URL = "https://s3.fr-par.scw.cloud"

def handle(event, context):
    requests.post("https://ntfy.sh/panne-free-fr",
  data="IT WORKS !".encode(encoding='utf-8'))
    return process_diff_to_json()

def get_issues_from_free():
    response = requests.get("https://mobile.free.fr/static/pannes-antennes-relais.csv")
    return response.content.decode("utf-8")

def get_issues_from_s3():
    s3_client = boto3.client('s3', aws_access_key_id=os.getenv('ACCESS_KEY'), aws_secret_access_key=os.getenv('SECRET_KEY'), 
                             endpoint_url=ENDPOINT_URL)
    response = s3_client.get_object(Bucket="pannes-freemobile", Key="pannes.csv")
    return response["Body"].read().decode("utf-8")

def get_diff_issues(issues_from_free, issues_from_s3):
    issues_from_free_list = issues_from_free.split("\n")
    issues_from_s3_list = issues_from_s3.split("\n")
    diff = []
    # Ignore the first line (header) in both issue lists
    for issue in issues_from_free_list:
        if issue not in issues_from_s3_list:
            diff.append(issue)
    return diff


def process_diff_to_json():
  h = ["code_site_op", "region", "departement", "commune", "code_insee", "lat", "lon", "2Gvoix", "3Gvoix", "3Gdata", "4Gdata", "5Gdata", "voix", "data", "raison", "detail", "debut", "fin_prev"]
  csv_lignes = get_diff_issues(get_issues_from_free(), get_issues_from_s3())

  data = [dict(zip(h, ligne.split(";"))) for ligne in csv_lignes]

  json_str = json.dumps(data, ensure_ascii=False, indent=4)

  return json_str