# Burger Burger 2 em português brasileiro

Tradução experimental de [davidcarloss70-oss](https://github.com/davidcarloss70-oss) para o PlayStation japonês SLPM-86246, com tradução, programação e testes assistidos pelo Codex.

![Teclado](Testes/nome.png) ![Mapa](Testes/mapa.png)

## Como jogar

Aplique o [patch PPF3](Patches/Burger-Burger-2-PTBR.ppf) uma única vez a uma cópia limpa do BIN. Use o CUE correspondente e abra o jogo desde o início. O patch não inclui o disco original.

- SHA-256 original `63517356be5c695a810fb138a2c6a9050f1d4f0c964e7c6fc389698b9fefb8af`
- SHA-256 traduzido `b2ced52715522b2a89de03fd202dc8d7bbdf61933fb8e81f2ecd4d49d4ba7cb5`

## Cobertura desta versão

- 573 entradas de interface, mensagens, destinos e perfis em Textos/ptbr.json.
- 169 registros de ingredientes e 37 de profissões, incluindo repetições e abreviações. Os nomes compartilham espaço e sufixos.
- 19 linhas da abertura, 141 linhas de apresentação de 17 destinos e sete mensagens de eventos repetidas em diferentes arquivos internos.
- 4.254 falas em Textos/falas.json (tutorial, campanhas, viagens, rivais, relatórios, premiação e finais).
- Criação de receitas, descrições dos hambúrgueres, minijogos e avisos em Textos/dados.json.
- Textos do programa (comidas, ruas, personagens, relatórios, menus e enquetes) em Textos/programa.json, abreviados para caber no espaço original.
- 220 desenhos (incluindo os botões de cardápio e combos) redesenhados em português: botões, menus, bairros dos mapas, nomes das cidades, escolha de modo e dificuldade, instruções dos minijogos, relatório de vendas, cartazes sazonais, bebidas e nomes dos lanches. A lista está em Textos/imagens.json e o desenho é feito por Ferramentas/graficos.py a partir da imagem do próprio disco, sem distribuir a arte original.
- Revisão de partículas que tinham ficado em japonês nos comentários das enquetes, do símbolo de iene (aparecia como Y) e de frases truncadas.
- Teclado latino inicial e onze letras acentuadas. A fonte reaproveita posições raras, o que pode afetar alguns textos japoneses. No mapa, OK confirma e X cancela.

As contagens medem registros, não a porcentagem traduzida. Continuam em japonês os logotipos (título e três minijogos), as miniaturas de telas do tutorial e algumas mensagens de depuração que o jogo não mostra. A busca pelos desenhos foi visual, então pode haver outros. Várias telas redesenhadas (minijogos, cartazes, prêmios, carimbo e placas de lanches) foram conferidas apenas como imagem, não dentro do jogo. Vídeos, campanhas completas, demais eventos, salvamento e o encaixe de todos os ingredientes precisam de revisão.

![Objetivo](Testes/objetivo.png) ![Loja](Testes/loja.png)

## Testes e recompilação

No PCSX ReARMed, o teste passou pela digitação do nome, contratação, abertura, mapa, chegada a Mil Ilhas, entrada do concorrente e compra da primeira loja. Veja as [capturas](Testes).

Use Python 3.11 sem otimização. Coloque o BIN limpo e o CUE de mesmo nome em ROM. Execute `python Ferramentas/compilar.py`. O compilador gera Edicoes e Patches e compara a imagem reconstruída pelo patch com o BIN traduzido.

As 34 fichas da contratação inicial foram percorridas no emulador. Os nomes usam letras de A a Z, com abreviações para caber nos campos originais. Certas leituras são aproximadas.
