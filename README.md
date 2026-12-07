# Revisão sistemática — computação confidencial para LLMs (POI/PPGCC-UFCG)

Duas versões do artigo (template SBC), geradas dos mesmos dados:

- `main.tex` — versão curta (10 páginas de texto, `references_curta.bib`). Analisa em profundidade um núcleo de 14 estudos (`protocolo/nucleo.json`, avaliação de qualidade em `protocolo/sintese/qa_nucleo.json` e `qa_QP*.json`) e usa como conjunto de controle os 6 estudos de `protocolo/seeds.json` marcados com `controle_final`;
- `main_completo.tex` + `secoes/` — versão completa (33 páginas, `references.bib`).

Artefatos da revisão: `protocolo/`.

## Compilar

```sh
cd protocolo && python3 stats.py && python3 build_bib.py && cd ..
for d in main main_completo; do pdflatex $d && bibtex $d && pdflatex $d && pdflatex $d; done
```

`stats.py` gera todos os números do texto (`secoes/numeros.tex`) e as tabelas/figuras
(`tab_duplicatas`, `tab_mapa`, `fig_mapa`, `tab_temas`, `tab_qa`, e as versões resumidas
`tab_relacionados_resumo` e `tab_qa_resumo`). As contagens do corpus no texto vêm dessas macros;
alguns percentuais derivados e os valores relatados pelos próprios estudos estão escritos no texto.
`build_bib.py` monta `references.bib` com os estudos citados na versão completa (metadados do
Semantic Scholar + Crossref, cache em `crossref_cache.json`) e filtra dele
`references_curta.bib` com as chaves citadas em `main.tex`. A lista completa dos 266
elegíveis está em `protocolo/corpus.csv`.

## Reproduzir a revisão (`protocolo/`)

| Etapa | Script / arquivo | Saída |
|---|---|---|
| Protocolo | `protocolo.md`, `strings.py` | QPs, critérios, strings S1–S4 e R |
| Busca | `search_s2.py` | `raw_S*.jsonl`, `raw_R.jsonl`, `search_meta.json` |
| Validação da string | `seeds.json`, `recall.py` | revocação sobre o conjunto de controle |
| Duplicatas (pré-triagem) | `dedup.py` | `screening.csv`, `candidates.json`, `duplicates_versions.json` |
| Triagem 1ª/2ª passada, 3º julgamento | `triagem/` (decisões JSON por lote), `merge_screening.py` | `screening.csv` |
| Duplicatas (pós-triagem) | `dedup_pass2.py` | `duplicates_versions.json` |
| Decisão final e facetas | `build_corpus.py` | `screening_final.csv`, `corpus.csv` (266 estudos) |
| Síntese temática | `sintese/QP*_entrada.txt`, `sintese/QP*_sintese.json` | temas, estudos e achados por QP |
| Avaliação de qualidade | `sintese/amostra_texto_completo.json`, `sintese/qa_QP*.json` | notas Q1–Q6 com evidência por critério |
| Trabalhos relacionados | `related_ids.txt`, `related.bib`, `related_coverage_final.json` | Tabela 1 |

`search.py`/`oa.py` (OpenAlex) foram abandonados por limite de cota e ficam apenas
como registro.

## Aviso

A triagem, a síntese e a avaliação de qualidade foram executadas com assistência de
LLM (Claude), com decisões e justificativas registradas por item. A verificação pelo
autor é condição para a versão final (ver Seções 4.5 e 6 do artigo).
