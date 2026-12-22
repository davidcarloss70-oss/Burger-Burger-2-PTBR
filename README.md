# Burger Burger 2 em português brasileiro

Tradução experimental de [davidcarloss70-oss](https://github.com/davidcarloss70-oss) para o PlayStation japonês SLPM-86246, com tradução, programação e testes assistidos pelo Codex.

![Teclado](Testes/nome.png) ![Mapa](Testes/mapa.png)

## Como jogar

Aplique o [patch PPF3](Patches/Burger-Burger-2-PTBR.ppf) uma única vez a uma cópia limpa do BIN. Use o CUE correspondente e abra o jogo desde o início. O patch não inclui o disco original.

- SHA-256 original `63517356be5c695a810fb138a2c6a9050f1d4f0c964e7c6fc389698b9fefb8af`
- SHA-256 traduzido `cf684e0761cce199409c2e073fafc80dbb099c8f070974424eb3eea83b2d29cc`

## Cobertura desta versão

- 573 entradas de interface, mensagens, destinos e perfis em Textos/ptbr.json.
- 169 registros de ingredientes e 37 de profissões, incluindo repetições e abreviações. Os nomes compartilham espaço e sufixos.
- 19 linhas da abertura, 141 linhas de apresentação de 17 destinos e sete mensagens de eventos repetidas em diferentes arquivos internos.
- 1.899 falas de tutorial, contratação, campanhas e viagens em Textos/falas.json.
- Teclado latino inicial e onze letras acentuadas. A fonte reaproveita posições raras, o que pode afetar alguns textos japoneses. No mapa, OK confirma e X cancela.

As contagens medem registros, não a porcentagem traduzida. Ainda há japonês em gráficos, ruas, diálogos e perfis. Vídeos, campanhas completas, demais eventos, salvamento e o encaixe de todos os ingredientes precisam de revisão.

![Objetivo](Testes/objetivo.png) ![Loja](Testes/loja.png)

## Testes e recompilação

No PCSX ReARMed, o teste passou pela digitação do nome, contratação, abertura, mapa, chegada a Mil Ilhas, entrada do concorrente e compra da primeira loja. Veja as [capturas](Testes).

Use Python 3.11 sem otimização. Coloque o BIN limpo e o CUE de mesmo nome em ROM. Execute `python Ferramentas/compilar.py`. O compilador gera Edicoes e Patches e compara a imagem reconstruída pelo patch com o BIN traduzido.

As 34 fichas da contratação inicial foram percorridas no emulador. Os nomes usam letras de A a Z, com abreviações para caber nos campos originais. Certas leituras são aproximadas.
