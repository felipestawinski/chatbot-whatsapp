# menu.py
# Este módulo exibe o menu principal do chatbot e valida a entrada do usuário.

def exibir_menu():
    """
    Exibe as opções disponíveis no menu principal de forma amigável.
    """
    print("\n👇 Escolha uma das opções abaixo para continuar:")
    print("1️⃣  Agendar uma nova aula")
    print("2️⃣  Reagendar minha próxima aula")
    print("3️⃣  Cancelar uma aula marcada")
    print("4️⃣  Enviar uma mensagem para o professor 🎾")

def validar_opcao(entrada):
    """
    Verifica se a entrada do usuário é uma opção válida do menu (1 a 4).
    Retorna True se for válida, False se não for.
    """
    return entrada in ["1", "2", "3", "4"]
