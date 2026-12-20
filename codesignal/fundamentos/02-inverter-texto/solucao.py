def inverter_string(texto):
    """Visite os índices do último ao primeiro."""
    letras = []
    # O limite final de range fica de fora. Usamos -1 para incluir o índice 0.
    for indice in range(len(texto) - 1, -1, -1):
        letras.append(texto[indice])
    return "".join(letras)


if __name__ == "__main__":
    print(inverter_string("Python"))
