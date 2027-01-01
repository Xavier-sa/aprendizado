"""Uma função pode receber outra função e decidir quando chamá-la."""


def dizer_oi(nome):
    return f"Oi, {nome}!"


def incentivar_aprender(nome):
    return f"Oi, {nome}! Vamos aprender Python juntos?"


def criar_mensagem(funcao_mensagem, nome):
    return funcao_mensagem(nome)


if __name__ == "__main__":
    # Sem parênteses, passamos a função. A chamada ocorre em criar_mensagem.
    print(criar_mensagem(dizer_oi, "Xavier"))
    print(criar_mensagem(incentivar_aprender, "Xavier"))
