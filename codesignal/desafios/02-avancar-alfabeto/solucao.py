def solution(s):
    """Avance de A a Z ou de a a z, sem métodos de string."""
    resultado = ""
    for letra in s:
        if letra == "z":
            resultado += "a"
        elif letra == "Z":
            resultado += "A"
        elif "a" <= letra <= "y" or "A" <= letra <= "Y":
            # Para essas letras, o próximo código corresponde à próxima letra.
            resultado += chr(ord(letra) + 1)
        else:
            resultado += letra
    return resultado


if __name__ == "__main__":
    print(solution("zZ-9"))
