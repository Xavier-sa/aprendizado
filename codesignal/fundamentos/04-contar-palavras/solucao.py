def contar_palavras(texto):
    """Conte os grupos de caracteres separados por espaços em branco."""
    palavras = texto.split()
    return len(palavras)


if __name__ == "__main__":
    print(contar_palavras("Eu amo programação"))
