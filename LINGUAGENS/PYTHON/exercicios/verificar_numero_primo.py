numero = int(input("Digite um número inteiro: "))
primo = numero > 1
divisor = 2
# Se houver um par de fatores, o menor é no máximo a raiz do número.
while divisor * divisor <= numero:
    if numero % divisor == 0:
        primo = False
        break
    divisor += 1

print("É primo." if primo else "Não é primo.")
