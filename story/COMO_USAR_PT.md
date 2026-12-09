# Página narrativa (PT/EN): como usar e como subir no GitHub

## O que é

`story/` guarda uma página web bilíngue que conta os resultados da contabilidade em cinco movimentos. Ela usa só tabelas já aceitas deste repositório. A página não recalcula nada. A seção "Fontes" mostra cada arquivo de origem e o seu sha256.

## Subir no GitHub

1. Descompacte o .zip **na raiz** do repositório `pasture-crop-dynamic`. Vai aparecer a pasta `story/`.
2. No GitHub Desktop (ou `git add story && git commit`), faça o commit com uma mensagem como "Add bilingual story page (story/)".
3. Não é preciso mexer em nenhum outro arquivo do repositório.

Para publicar a página com um endereço próprio (GitHub Pages), há duas opções:
- **Sem mudar a estrutura:** um workflow do GitHub Actions publica só `story/site/`. Isso acrescenta um arquivo em `.github/workflows/` e eu posso preparar se você quiser.
- **Mais simples:** copie `story/site/` para um repositório separado e ative o Pages na raiz dele.

## Quando chegar o CSV das trajetórias do GEE

1. Coloque o CSV em `story/data/trajetorias_exemplo_v1.csv`.
2. Na raiz do repositório, rode:
   `python3 -I story/scripts/04_build_site.py --trajectories story/data/trajetorias_exemplo_v1.csv`
3. O script recalcula o tipo de cada candidato em Python e descarta quem não bate com o GEE. Depois escolhe, por tipo, o candidato com menor `sorteio` e grava `story/site/trajetorias.json`. A página passa a mostrar os pixels reais sozinha.
4. Faça o commit do CSV, de `trajetorias.json` e do `PACKAGE_SHA256.csv` atualizado.

## Seção 2020–2025

Os números dessa seção vêm de `03b_compare_2020_2025.py`, que grava `data/diag_2020_2025.json`. A contagem de células com fluxo acima de 100 ha e a correlação de postos são cálculos novos, feitos sobre a tabela reduzida. Eles não fazem parte das tabelas aceitas do repositório, e a página diz isso na seção "Fontes".

## Regenerar tudo do zero

Veja a seção "Rebuild" do `README.md`. Rodar os passos 01 → 04 com as mesmas entradas reproduz `story/site/` byte a byte.

## O que pode quebrar e como você percebe

- **Mapa vazio ao abrir `index.html` direto do disco.** O navegador bloqueia a leitura de `geo.json` por `file://`. Use `python3 -m http.server` dentro de `story/site/`.
- **01 para com erro de arquivo.** Alguma tabela de `outputs/` mudou de nome ou de versão. Os números da página precisam ser revistos antes de regerar.
- **03 para com "assert".** A grade não tem 24.889 hexágonos de 6 cantos, ou os `cell_id` não batem com a tabela reduzida. Provavelmente é a versão errada da grade.
- **04 termina com "falta pelo menos um tipo".** O sorteio do GEE não achou candidatos válidos de algum tipo. Aumente `N_CELLS` no script 21a.
