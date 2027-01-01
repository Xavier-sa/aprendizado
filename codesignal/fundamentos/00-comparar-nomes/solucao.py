def nomes_iguais(nome, apelido):
    """Compare os textos exatamente como foram digitados."""
    return nome == apelido


if __name__ == "__main__":
    nome = input("Digite o nome: ")
    apelido = input("Digite o apelido: ")
    if nomes_iguais(nome, apelido):
        print("Os textos são iguais.")
    else:
        print("Os textos são diferentes.")
