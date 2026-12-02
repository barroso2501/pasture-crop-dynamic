# Incorporação do suplemento do Victor — lacunas e reentrada

**2 de dezembro de 2026.** Este pacote acrescenta o teste do Victor para o recorte de pixels do Cerrado, com crédito, versão das fontes, tabelas, figura em inglês e textos no rascunho completo. A contabilidade canônica mantém matriz v4.4, eventos-v6 e os 35 achados.

## Onde começar

1. [Avaliação em português](docs/results/victor_gap_sensitivity_review_v1.md).
2. [Rascunho integrado v2 completo, em inglês](manuscript/integrated_v2/pasture_crop_dynamics_integrated_draft_v2.md).
3. [Suplemento completo, tabelas e figura](manuscript/supplementary/victor_gap_sensitivity_v1/README.md).
4. [Adendo ao congelamento](docs/governance/adendo_congelamento_suplemento_victor_v1.md).
5. [Fonte e atribuição ao Victor](provenance/victor_gap_sensitivity_v1/README.md).

## Instalação no GitHub

Extraia `suplemento_victor_lacunas_github_v1.zip` e envie **o conteúdo**, preservando as pastas e incluindo este arquivo solto na raiz. O pacote é incremental para o commit `7a59745c49400da40ada489676f00ed8f31d39b1` do seu repositório; não substitui o repositório inteiro. Todos os arquivos são inferiores ao limite de 25 MB. O inventário da entrega é `VICTOR_GAP_SUPPLEMENT_PACKAGE_SHA256_v1.csv`. A publicação deve ser feita na sua cópia do repositório, não no repositório do Victor.

Os READMEs e manuscritos históricos têm hashes protegidos pelos validadores. Este novo README e os índices das novas pastas fornecem a navegação sem alterar esses registros. O pequeno `.gitignore` aceito na edição v4.4, ausente no envio anterior pelo navegador, é restaurado com seus bytes originais para permitir a execução do validador histórico; não altera resultados.

## Conferência

Na raiz do repositório:

```bash
python analysis/22a_review_victor_gap_sensitivity_v1.py --synthetic
python analysis/22b_plot_victor_gap_sensitivity_v1.py
python analysis/22c_validate_victor_gap_incorporation_v1.py
```

A primeira execução requer NumPy apenas para os casos sintéticos; pode ser usada sem `--synthetic` para uma conferência aritmética com biblioteca padrão. A figura usa Matplotlib. Os validadores históricos `analysis/20i_validate_rq2_entry_reentry_v4_4.py` e `analysis/21b_validate_integrated_manuscript_v1.py` também permanecem operacionais. Não é preciso executar novas tarefas GEE para reproduzir esta incorporação.

O rascunho continua em revisão científica. O suplemento não valida acurácia temática nem atribui rotação de manejo, e os seus números não substituem os resultados canônicos ou representam a Amazônia.
