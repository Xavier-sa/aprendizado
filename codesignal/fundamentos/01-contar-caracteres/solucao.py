def contar_caracteres(texto):
    """Conte também espaços e sinais, sem usar len."""
    total = 0
    for caractere in texto:
        total += 1
    return total


if __name__ == "__main__":
    print(contar_caracteres("Olá Mundo"))
