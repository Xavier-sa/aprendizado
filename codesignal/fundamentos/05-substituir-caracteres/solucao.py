def substituir_caracteres(texto, antigo, novo):
    """Troque um caractere respeitando maiúsculas e minúsculas."""
    resultado = []
    for letra in texto:
        if letra == antigo:
            resultado.append(novo)
        else:
            resultado.append(letra)
    return "".join(resultado)


if __name__ == "__main__":
    print(substituir_caracteres("Olá Mundo", "o", "0"))
