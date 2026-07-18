# Calculadora de Metragem Linear de Artes

Programa com interface grafica (Tkinter) que le arquivos PDF de artes
(sublimacao/estamparia), calcula o metro linear consumido por cada um e
gera um relatorio em PDF com a metragem e o valor de cada arquivo, alem
do total geral.

## Como funciona

- A maior dimensao da pagina do PDF e tratada como o comprimento
  (metro linear) consumido no rolo; a menor dimensao e a largura da arte.
- O valor de cada arquivo = metro linear x valor do metro linear (padrao
  R$ 7,00, editavel na tela).
- O resultado (largura, altura, metro linear e valor de cada arquivo, mais
  o total) aparece direto na tela, e pode ser exportado para um PDF.

## Como usar (sem instalar nada)

1. Rode `gerar_executavel.bat` uma vez (requer Python instalado) para
   gerar `CalculadoraDeArtes.exe`.
2. Depois disso, use o `.exe` normalmente, sem precisar do Python.

Instrucoes completas em [LEIA-ME.txt](LEIA-ME.txt).

## Como rodar direto com Python (alternativa)

```bash
pip install -r requirements.txt
python main.py
```

## Uso via linha de comando

```bash
python main.py arte1.pdf arte2.pdf --preco 7.00 --saida relatorio.pdf
```

## Estrutura do projeto

```
main.py                 - codigo-fonte completo do programa
requirements.txt        - bibliotecas necessarias
gerar_executavel.bat    - gera o executavel Windows (.exe)
LEIA-ME.txt             - instrucoes detalhadas em portugues
```
