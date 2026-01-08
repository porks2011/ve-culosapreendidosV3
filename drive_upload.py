import os
import json
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ['https://www.googleapis.com/auth/drive.file']

def autenticar_drive():
    # Lê o conteúdo da variável de ambiente
    json_str = os.environ.get('GOOGLE_CREDENTIALS_JSON')
    if not json_str:
        raise Exception('Faltando variável de ambiente GOOGLE_CREDENTIALS_JSON')
    
    # Converte o texto JSON em um dicionário
    info = json.loads(json_str)
    
    # Cria as credenciais
    creds = Credentials.from_service_account_info(info, scopes=SCOPES)
    
    # Cria o serviço do Google Drive
    service = build('drive', 'v3', credentials=creds)
    return service

def upload_arquivo(drive_service, arquivo_caminho):
    pasta_id = '1sEwesIx8BlmbB5I_6ZU98DGPWO9c5JDz'  # ID da pasta do Google Drive
    file_metadata = {
        'name': os.path.basename(arquivo_caminho),
        'parents': [pasta_id]
    }
    media = MediaFileUpload(arquivo_caminho, mimetype='application/pdf')
    arquivo = drive_service.files().create(
        body=file_metadata,
        media_body=media,
        fields='id'
    ).execute()
    return arquivo.get('id')
