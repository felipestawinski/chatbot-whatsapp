# calendar_manager.py
# Este módulo realiza a integração direta com o Google Calendar.
# Ele autentica via conta de serviço, busca eventos existentes,
# verifica horários disponíveis e gerencia agendamentos reais na agenda do professor.

from google.oauth2 import service_account
from googleapiclient.discovery import build
from datetime import datetime, timedelta, time
import pytz

# ID da agenda do professor
CALENDAR_ID = 'kauazeradornelles@gmail.com'

# Dicionário para exibir os dias da semana em português
DIAS_PT = {
    'Monday': 'Segunda-feira',
    'Tuesday': 'Terça-feira',
    'Wednesday': 'Quarta-feira',
    'Thursday': 'Quinta-feira',
    'Friday': 'Sexta-feira'
}

# Horários permitidos para agendamento (14h às 21h)
HORARIOS_VALIDOS = [f"{h}:00" for h in range(14, 22)]

# Autentica no Google Calendar com a conta de serviço
def conectar_google_calendar():
    creds = service_account.Credentials.from_service_account_file(
        'credentials.json',
        scopes=['https://www.googleapis.com/auth/calendar']
    )
    return build('calendar', 'v3', credentials=creds)

# Retorna os horários disponíveis para o próximo dia correspondente
def obter_horarios_disponiveis(dia_escolhido):
    tz = pytz.timezone('America/Sao_Paulo')
    service = conectar_google_calendar()

    # Encontra o próximo dia correspondente (ex: próxima segunda)
    hoje = datetime.now(tz).date()
    while hoje.strftime('%A') != dia_escolhido:
        hoje += timedelta(days=1)

    inicio_dia = tz.localize(datetime.combine(hoje, time(0, 0)))
    fim_dia = tz.localize(datetime.combine(hoje, time(23, 59)))

    # Lista os eventos já agendados no dia
    eventos = service.events().list(
        calendarId=CALENDAR_ID,
        timeMin=inicio_dia.isoformat(),
        timeMax=fim_dia.isoformat(),
        singleEvents=True
    ).execute()

    horarios_ocupados = []
    for evento in eventos.get('items', []):
        inicio_evento_iso = evento['start'].get('dateTime')
        if inicio_evento_iso:
            inicio_evento = datetime.fromisoformat(inicio_evento_iso)
            if inicio_evento.tzinfo is None:
                inicio_evento = tz.localize(inicio_evento)
            else:
                inicio_evento = inicio_evento.astimezone(tz)

            hora_evento = f"{inicio_evento.hour}:00"
            horarios_ocupados.append(hora_evento)

    # Retorna apenas horários que estão livres
    livres = [h for h in HORARIOS_VALIDOS if h not in horarios_ocupados]
    return livres

# Cria um novo evento no Google Calendar
def agendar_novo_evento(nome, dia_semana_en, horario_str, nivel, tipo_aula, dia_semana_pt):
    tz = pytz.timezone('America/Sao_Paulo')
    service = conectar_google_calendar()

    # Encontra o próximo dia correspondente
    data = datetime.now(tz).date()
    while data.strftime('%A') != dia_semana_en:
        data += timedelta(days=1)

    hora = int(horario_str.split(":")[0])
    inicio = tz.localize(datetime.combine(data, time(hour=hora)))
    fim = inicio + timedelta(hours=1)

    # Define evento com nome, nível e tipo de aula
    evento = {
        'summary': f'Aula de Tênis - {nome}',
        'description': f'Agendado via chatbot.\nNível: {nivel}\nTipo de aula: {tipo_aula}',
        'start': {'dateTime': inicio.isoformat(), 'timeZone': 'America/Sao_Paulo'},
        'end': {'dateTime': fim.isoformat(), 'timeZone': 'America/Sao_Paulo'},
    }

    service.events().insert(calendarId=CALENDAR_ID, body=evento).execute()
    return f"✅ Aula agendada para {nome} na {dia_semana_pt} às {horario_str}!"

# Busca a próxima aula de um aluno pelo nome (até 7 dias à frente)
def buscar_proxima_aula(nome):
    tz = pytz.timezone('America/Sao_Paulo')
    service = conectar_google_calendar()

    agora = datetime.now(tz)
    uma_semana = agora + timedelta(days=7)

    eventos = service.events().list(
        calendarId=CALENDAR_ID,
        timeMin=agora.isoformat(),
        timeMax=uma_semana.isoformat(),
        singleEvents=True,
        orderBy='startTime'
    ).execute()

    for evento in eventos.get('items', []):
        if nome.lower() in evento.get('summary', '').lower():
            return {
                'id': evento['id'],
                'start': evento['start']['dateTime'],
                'end': evento['end']['dateTime'],
                'summary': evento['summary'],
                'descricao': evento.get('description', '')  # Para recuperar nível/tipo se quiser
            }

    return None

# Cancela um evento no Calendar pelo ID
def cancelar_evento(evento_id):
    service = conectar_google_calendar()
    service.events().delete(calendarId=CALENDAR_ID, eventId=evento_id).execute()

# Reagenda uma aula: apaga a anterior (por ID) e agenda nova mantendo nível e tipo
def reagendar_evento(nome, novo_dia, novo_horario, evento_id_antigo):
    tz = pytz.timezone('America/Sao_Paulo')

    # Primeiro buscamos a aula para recuperar informações antigas
    aula_antiga = buscar_proxima_aula(nome)
    if not aula_antiga:
        return f"❌ Nenhuma aula encontrada para {nome} nos próximos dias."

    # Tenta extrair nível e tipo do campo descrição, se disponível
    descricao = aula_antiga.get('descricao', '')
    nivel = "Desconhecido"
    tipo = "Não especificado"
    for linha in descricao.splitlines():
        if linha.startswith("Nível:"):
            nivel = linha.replace("Nível:", "").strip()
        elif linha.startswith("Tipo de aula:"):
            tipo = linha.replace("Tipo de aula:", "").strip()

    # Apaga a aula anterior
    cancelar_evento(evento_id_antigo)

    dia_semana_en = novo_dia.capitalize()
    dia_semana_pt = DIAS_PT.get(dia_semana_en, "Dia desconhecido")

    # Cria novo agendamento com os dados mantidos
    return agendar_novo_evento(nome, dia_semana_en, novo_horario, nivel, tipo, dia_semana_pt)
