from google.oauth2.service_account import Credentials
import gspread
from datetime import datetime

SPREADSHEET_ID = '1flS2e2lXyrSjdcoUw2wXej0GV67qyl8_z-Gt6gfUQHc'
ABA = 'Lista_Espera'

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

def conectar_google_sheets():
    creds = Credentials.from_service_account_file(
        'credentials_sheets.json', scopes=SCOPES
    )
    client = gspread.authorize(creds)
    return client.open_by_key(SPREADSHEET_ID).worksheet(ABA)

def registrar_na_lista_de_espera(nome, dia_desejado, horario_desejado, nivel, tipo_aula):
    try:
        planilha = conectar_google_sheets()
        data_hora = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        nova_linha = [nome, dia_desejado, horario_desejado, nivel, tipo_aula, data_hora]
        planilha.append_row(nova_linha)
        print("✅ Aluno adicionado à lista de espera com sucesso!")
    except Exception as e:
        print(f"❌ Erro ao adicionar aluno: {e}")
