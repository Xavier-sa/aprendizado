from unicodedata import normalize


def remover_vogais(texto):
    """Remova vogais do português, inclusive as acentuadas."""
    vogais = "aeiouáàâãéêíóôõúüAEIOUÁÀÂÃÉÊÍÓÔÕÚÜ"
    restantes = []
    # NFC reúne, quando possível, a letra e o acento em um único caractere.
    for letra in normalize("NFC", texto):
        if letra not in vogais:
            restantes.append(letra)
    return "".join(restantes)


if __name__ == "__main__":
    print(remover_vogais("Olá Mundo"))
