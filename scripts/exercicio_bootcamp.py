#--------------------------------------------------------------------
valores = list(map(int, input().split()))

i = 0
Resultado = ''

while i < len(valores) - 2:
    if valores[i] < valores[i + 1] < valores[i + 2]:
        Resultado = 'CRESCENTE'

    elif valores[i] > valores[i + 1] > valores[i + 2]:
        Resultado = 'DECRESCENTE'

    else:
        Resultado = 'DESORDENADO'
        break

    i += 1

print(Resultado)



valores = list(map(int, input().split()))

i = 0
Resultado = ''

if len(valores) -2 > 0:
    while i < len(valores) - 2:
        if valores[i] <= valores[i + 1] <= valores[i + 2]:
            Resultado = 'crescente'

        elif valores[i] >= valores[i + 1] >= valores[i + 2]:
            Resultado = 'decrescente'

        else:
            Resultado = 'Misto'

        i += 1
else:
    Resultado = 'misto'


print(Resultado)
