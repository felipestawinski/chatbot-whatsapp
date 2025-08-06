
# conversas_manager.py
# Este módulo armazena temporariamente o estado da conversa de cada aluno (por número de telefone).

conversas = {}

def iniciar_conversa(telefone):
    conversas[telefone] = {
        "estado": "menu",
        "dados": {}
    }

def atualizar_estado(telefone, novo_estado):
    if telefone not in conversas:
        iniciar_conversa(telefone)
    conversas[telefone]["estado"] = novo_estado

def obter_estado(telefone):
    if telefone not in conversas:
        iniciar_conversa(telefone)
    return conversas[telefone]["estado"]

def salvar_dado(telefone, chave, valor):
    if telefone not in conversas:
        iniciar_conversa(telefone)
    conversas[telefone]["dados"][chave] = valor

def obter_dados(telefone):
    if telefone not in conversas:
        iniciar_conversa(telefone)
    return conversas[telefone]["dados"]

def resetar_conversa(telefone):
    if telefone in conversas:
        conversas[telefone] = {
            "estado": "menu",
            "dados": {}
        }
