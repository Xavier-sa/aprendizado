def solution(s):
    """Retorne os índices das vogais do alfabeto inglês."""
    posicoes = []
    for indice, letra in enumerate(s):
        if letra in "aeiouAEIOU":
            posicoes.append(indice)
    return posicoes


if __name__ == "__main__":
    print(solution("Hello WORLD"))
