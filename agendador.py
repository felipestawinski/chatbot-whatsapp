# agendador.py
# Este módulo gerencia as interações do aluno com o sistema de agendamento.
# Ele conecta com o Google Calendar para agendar, reagendar ou cancelar aulas,
# garantindo que os horários estejam disponíveis e que não ocorram conflitos.

from calendar_manager import (
    obter_horarios_disponiveis,
    agendar_novo_evento,
    reagendar_evento,
    buscar_proxima_aula,
    cancelar_evento
)
from sheets_manager import registrar_na_lista_de_espera
from datetime import datetime
from dateutil import parser

# Dicionário para converter dias da semana de português para inglês
# Inclui variações sem acento e formas comuns
dias_portugues_para_ingles = {
    'segunda': 'Monday', 'segundafeira': 'Monday',
    'terça': 'Tuesday', 'terçafeira': 'Tuesday', 'terca': 'Tuesday', 'tercafeira': 'Tuesday',
    'quarta': 'Wednesday', 'quartafeira': 'Wednesday',
    'quinta': 'Thursday', 'quintafeira': 'Thursday',
    'sexta': 'Friday', 'sextafeira': 'Friday'
}

def agendar_aula():
    print("\n🗕 Vamos agendar sua aula!")

    # Coleta informações do aluno
    nome = input("Qual é o seu nome? ").strip()
    nivel = input("Qual seu nível? (iniciante, intermediário, avançado) ").strip().capitalize()
    tipo_aula = input("Prefere qual tipo de aula? (individual ou em grupo) ").strip().capitalize()

    # Loop principal para escolha de dia e horário
    while True:
        dia_input = input("Qual dia da semana deseja agendar? (ex: Segunda, Terça-feira...) ").strip().lower()
        dia_input = dia_input.replace("-", "").replace(" ", "")
        dia = dias_portugues_para_ingles.get(dia_input)

        if not dia:
            print("❌ Dia inválido. Atendimento de segunda a sexta-feira.")
            continue

        horarios = obter_horarios_disponiveis(dia)

        if not horarios:
            # Oferece entrada na lista de espera caso não haja horários
            print("❌ Nenhum horário disponível para esse dia.")
            print("📬 Deseja entrar na lista de espera para esse dia e ser avisado caso uma vaga abra?")
            print("1. Sim, quero entrar na lista de espera")
            print("2. Não, quero tentar outro dia")
            escolha = input("Digite 1 ou 2: ").strip()

            if escolha == "1":
                horario_desejado = input("⏰ Qual o horário que você gostaria de ter aula? (ex: 14:00, 15:00): ").strip()
                registrar_na_lista_de_espera(
                    nome,
                    dia_input.capitalize(),
                    horario_desejado,
                    nivel,
                    tipo_aula
                )
                print("📝 Você foi adicionado à lista de espera com seu horário desejado. Avisaremos assim que surgir uma vaga!")
                return
            elif escolha == "2":
                continue
            else:
                print("⛔ Opção inválida. Agendamento cancelado.")
                return

        # Mostra horários disponíveis e opção de escolher outro dia
        print(f"\nHorários disponíveis na {dia_input.capitalize()}:")
        for i, h in enumerate(horarios):
            print(f"{i+1}. {h}")
        print("0. Escolher outro dia")

        escolha = input("Digite o número do horário desejado: ").strip()
        if escolha == "0":
            continue  # Volta ao início para novo dia
        if not escolha.isdigit() or int(escolha) < 1 or int(escolha) > len(horarios):
            print("❌ Opção inválida.")
            return

        # Realiza o agendamento
        horario_selecionado = horarios[int(escolha)-1]
        mensagem = agendar_novo_evento(nome, dia, horario_selecionado, nivel, tipo_aula, dia_input.capitalize())
        print(mensagem)
        return

def reagendar_aula():
    print("\n🔄 Vamos reagendar sua aula.")

    nome = input("Qual é o seu nome? ").strip()
    aula = buscar_proxima_aula(nome)

    if not aula:
        print("❌ Nenhuma aula encontrada nos próximos dias.")
        return

    # Formata a data/hora da aula atual para padrão brasileiro
    data_inicio = parser.parse(aula['start'])
    data_formatada = data_inicio.strftime('%d/%m/%Y')
    hora_formatada = data_inicio.strftime('%H:%M')
    print(f"\n📌 Aula atual encontrada:\n🗓️ {data_formatada} Horário {hora_formatada}")

    while True:
        novo_dia_input = input("\nQual novo dia da semana? (ex: Segunda, Terça-feira...) ").strip().lower()
        novo_dia_input = novo_dia_input.replace("-", "").replace(" ", "")
        novo_dia = dias_portugues_para_ingles.get(novo_dia_input)

        if not novo_dia:
            print("❌ Dia inválido. Atendimento de segunda a sexta-feira.")
            continue

        horarios = obter_horarios_disponiveis(novo_dia)

        if not horarios:
            print("❌ Nenhum horário disponível para esse dia.")
            continue

        print(f"\nHorários disponíveis na {novo_dia_input.capitalize()}:")
        for i, h in enumerate(horarios):
            print(f"{i+1}. {h}")

        escolha = input("Digite o número do novo horário: ").strip()
        if not escolha.isdigit() or int(escolha) < 1 or int(escolha) > len(horarios):
            print("❌ Opção inválida.")
            return

        novo_horario = horarios[int(escolha)-1]
        # Reagenda e cancela a aula anterior (aula['id'] é usado)
        mensagem = reagendar_evento(nome, novo_dia, novo_horario, aula['id'])
        print(mensagem)
        return

def cancelar_aula():
    print("\n❌ Vamos cancelar sua aula.")

    nome = input("Qual é o seu nome? ").strip()
    aula = buscar_proxima_aula(nome)

    if not aula:
        print("❌ Nenhuma aula encontrada nos próximos dias.")
        return

    # Formata a data/hora da aula para exibir ao aluno
    data_inicio = parser.parse(aula['start'])
    data_formatada = data_inicio.strftime('%d/%m/%Y')
    hora_formatada = data_inicio.strftime('%H:%M')
    print(f"\n📌 Aula encontrada:\n🗓️ {data_formatada} Horário {hora_formatada}")

    confirmacao = input("Tem certeza que deseja cancelar? (s/n): ").strip().lower()

    if confirmacao == 's':
        cancelar_evento(aula['id'])
        print("✅ Aula cancelada com sucesso.")
    else:
        print("👍 Cancelamento abortado.")

def falar_com_professor():
    print("\n📨 Ok! Sua mensagem será encaminhada ao professor.")
    mensagem = input("Digite sua mensagem: ")
    print("\n✅ Mensagem enviada! O professor responderá em breve.\n")
