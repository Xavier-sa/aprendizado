def solution(input_string):
    """Inverta a caixa das letras de A a Z por comparação direta."""
    pares = ("aA", "bB", "cC", "dD", "eE", "fF", "gG", "hH", "iI",
             "jJ", "kK", "lL", "mM", "nN", "oO", "pP", "qQ", "rR",
             "sS", "tT", "uU", "vV", "wW", "xX", "yY", "zZ")
    resultado = ""
    for letra in input_string:
        troca = letra
        for minuscula, maiuscula in pares:
            if letra == minuscula or letra == maiuscula:
                troca = maiuscula if letra == minuscula else minuscula
                break
        resultado += troca
    return resultado


if __name__ == "__main__":
    print(solution("HelLo WoRld 123"))
