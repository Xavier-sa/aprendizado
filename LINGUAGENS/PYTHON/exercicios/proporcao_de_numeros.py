"""Digite inteiros separados por espaço, por exemplo -2 0 3 4."""
numeros = [int(valor) for valor in input("Números: ").split()]
total = len(numeros)
if total:
    positivos = sum(n > 0 for n in numeros)
    negativos = sum(n < 0 for n in numeros)
    zeros = numeros.count(0)
    print(f"Positivos: {positivos / total:.6f}")
    print(f"Negativos: {negativos / total:.6f}")
    print(f"Zeros: {zeros / total:.6f}")
else:
    print("Informe pelo menos um número.")
