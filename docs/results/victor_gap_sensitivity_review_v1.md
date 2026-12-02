# Avaliação e incorporação do teste de lacunas do Victor

**2 de dezembro de 2026 — incorporado como suplemento atribuído.** Fonte: Victor (GitHub VictorGit10), [commit avaliado](https://github.com/VictorGit10/testes-pasture-crop-dynamic/tree/a296f696536cb14525262178a26ebc77f2be9fe3). Pergunta: quanto da reentrada associada às conversões originais PAS→TMP permanece após preencher interrupções curtas válidas, separando as interrupções com lacunas?

## Resultado aceito neste escopo

No recorte de pixels do Cerrado, a reentrada ocupa 1.118.466,467 ha, ou 8,195% do denominador original de 13.647.624,566 ha somados nos sete quinquênios. Após preencher interrupções válidas de até dois anos, restam 923.045,341 ha: 6,763% do mesmo denominador e 82,528% da reentrada original. As lacunas internas somam 0,524 ha. Retornos imediatamente após ano sem classe somam 1,645 ha e continuam fora da reentrada original por terem origem atual não resolvida.

O resultado apoia a frase: **a maior parte da área atribuída à reentrada permanece após preencher interrupções válidas de até dois anos**. Aproximadamente 80,880% da área original já tinha interrupções de pelo menos três anos; essas interrupções estão fora da regra e não foram submetidas a um teste de correção de confusão persistente.

## Verificação executada

Foram autenticados os 15 arquivos selecionados do commit do contribuinte; as 1.081 linhas do CSV original têm chaves únicas, áreas finitas e não negativas e os sete quinquênios. Três tabelas do contribuinte foram reproduzidas sem alteração do seu produtor de resumos (igualdade dos campos; finais de linha podem diferir). Os maiores resíduos são 0,001 ha nas partições e 0,002 ha na comparação com as tabelas anteriores. Os 13 casos sintéticos fornecidos passaram na execução local das funções analíticas originais extraídas por AST; importações geoespaciais e I/O raster foram omitidos. Os dados nativos completos, as geometrias exatas e o inventário de tiles não foram reprocessados nem autenticados nesta revisão.

## Interpretação a preservar

1. Classe válida em cada mapa significa completude do produto publicado. Não demonstra acurácia, imagem independente por ano ou ausência de preenchimento anterior pelo produtor.
2. A série não identifica intenção de manejo ou rotação agrícola. A suavização é uma sensibilidade de atribuição de episódios.
3. A área é uma soma de contribuições por intervalo; pode contar um mesmo pixel mais de uma vez.
4. A retenção varia de 23,7% no quinquênio 1990–1995 para 85,9% em 2015–2020. O horizonte disponível para observar retornos também cresce. Não apresentar a curva como teste de tendência da alternância.
5. O denominador não é o domínio canônico de 24.889 células. Os percentuais suplementares não substituem os 8,184336% canônicos nem são uma estimativa para a Amazônia.
6. A contribuição de histórias com lacuna na tabela original não deve ser traduzida em número de pixels únicos.

## Produtos e estado do artigo

- [Suplemento completo, cinco tabelas e figura](../../manuscript/supplementary/victor_gap_sensitivity_v1/README.md).
- [Rascunho integrado v2](../../manuscript/integrated_v2/pasture_crop_dynamics_integrated_draft_v2.md), com Métodos 2.7, Resultados 3.8 e parágrafo adicional na Discussão 4.2.
- [Proveniência e crédito](../../provenance/victor_gap_sensitivity_v1/README.md).
- [Adendo ao congelamento](../governance/adendo_congelamento_suplemento_victor_v1.md).

Matriz v4.4, eventos-v6, documentação e manuscrito v1 foram preservados. Não foram gerados eventos canônicos nem uma matriz v4.5. A trajetória longa até a primeira lavoura e outros achados da página inicial do Victor continuam fora desta incorporação. O próximo trabalho segue sendo a revisão científica e redação do artigo; a montagem de F1/F4 e a ampliação bibliográfica continuam pendentes.
