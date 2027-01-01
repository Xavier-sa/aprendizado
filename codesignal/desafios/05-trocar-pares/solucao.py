def solution(s):
    """Troque os vizinhos de cada par e preserve a última letra sem par."""
    resultado = ""
    pendente = ""
    for letra in s:
        if pendente:
            resultado += letra + pendente
            pendente = ""
        else:
            # Guarde a primeira letra até aparecer a segunda.
            pendente = letra
    return resultado + pendente


if __name__ == "__main__":
    print(solution("abcde"))
