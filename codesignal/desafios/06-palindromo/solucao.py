def solution(input_string):
    """Compare as letras das duas pontas, ignorando caixa e pontuação."""
    minusculas = "abcdefghijklmnopqrstuvwxyzáàâãéêíóôõúüç"
    maiusculas = "ABCDEFGHIJKLMNOPQRSTUVWXYZÁÀÂÃÉÊÍÓÔÕÚÜÇ"
    equivalencias = {}
    for indice, letra in enumerate(minusculas):
        equivalencias[letra] = letra
        equivalencias[maiusculas[indice]] = letra

    esquerda = 0
    direita = len(input_string) - 1
    while esquerda < direita:
        inicio = input_string[esquerda]
        fim = input_string[direita]
        # Pule somente a ponta que não contém uma letra do alfabeto estudado.
        if inicio not in equivalencias:
            esquerda += 1
        elif fim not in equivalencias:
            direita -= 1
        elif equivalencias[inicio] != equivalencias[fim]:
            return False
        else:
            esquerda += 1
            direita -= 1
    return True


if __name__ == "__main__":
    print(solution("A sacada da casa."))
