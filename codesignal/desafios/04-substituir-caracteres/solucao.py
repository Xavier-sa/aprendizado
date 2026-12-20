def replace_character(input_string, c1, c2):
    """Substitua cada ocorrência de c1 por c2 sem métodos auxiliares."""
    resultado = ""
    for letra in input_string:
        if letra == c1:
            resultado += c2
        else:
            resultado += letra
    return resultado


if __name__ == "__main__":
    print(replace_character("banana", "a", "o"))
