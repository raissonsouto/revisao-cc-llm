# Protocolo da revisão

Tema: provisionamento e operação de infraestrutura para computação confidencial
aplicada a LLMs.

## Questões de pesquisa

- **QP1** — Como VMs, containers e clusters confidenciais são provisionados e
  orquestrados, e quais custos de desempenho e de operação essas abordagens impõem?
- **QP2** — Como a attestation remota e a liberação de segredos são integradas ao
  ciclo de vida de implantação, e quais desafios operacionais introduzem?
- **QP3** — Quais requisitos a inferência de LLMs (e cargas de ML em GPU) sobre TEEs
  impõe à infraestrutura?

## Fonte e strings

Semantic Scholar Academic Graph API, endpoint `/paper/search/bulk`, campos título e
resumo, anos 2022–2026. Strings canônicas em `strings.py` (S1–S4 para estudos
primários; R para estudos secundários). Execução registrada em `search_meta.json`.

## Critérios de inclusão (todos devem valer)

- **CI1** — Estudo primário: propõe sistema/arquitetura/mecanismo, faz avaliação
  empírica/medição, ou relata experiência de implantação.
- **CI2** — Trata de computação confidencial baseada em TEE de servidor/nuvem: VMs
  confidenciais (SEV-SNP, TDX, CCA em servidor), enclaves usados em nuvem/datacenter
  (SGX), ou GPUs/aceleradores confidenciais.
- **CI3** — A contribuição toca provisionamento ou operação: implantação,
  orquestração (Kubernetes, serverless, containers), attestation ou provisionamento
  de segredos como parte do ciclo de vida, caracterização de desempenho/custo que
  informe decisões de implantação, ou infraestrutura de inferência/treino de ML/LLM
  confidencial.
- **CI4** — Publicado entre 2022 e 2026, em inglês.

## Critérios de exclusão (qualquer um exclui)

- **CE1** — TEE usado apenas como bloco para outra aplicação (blockchain, federated
  learning, bancos de dados, PSI, etc.) sem contribuição de infraestrutura/operação.
- **CE2** — Ataque ou defesa microarquitetural/canal lateral sem dimensão de
  implantação ou operação.
- **CE3** — TEE móvel/embarcado/IoT (TrustZone em dispositivos, RISC-V embarcado),
  fora de nuvem/datacenter.
- **CE4** — Não é artigo científico: whitepaper de fornecedor, tese, livro, capítulo
  introdutório, editorial, patente, pôster, resumo estendido.
- **CE5** — Fora do tema (TEE/confidencial não é o objeto; termos casaram por acaso).
- **CE6** — Sem resumo e título insuficiente para decidir, ou texto completo
  indisponível.
- **SEC** — Estudo secundário (survey, SoK, revisão): não entra no corpus; é analisado
  na comparação com trabalhos relacionados.

Duplicatas: mesmo registro em várias strings conta uma vez; versões distintas do
mesmo estudo (preprint × publicado, resumo estendido × completo, republicação) são
fundidas, mantendo-se a versão revisada por pares e mais completa
(`duplicates_versions.json`).

## Triagem

1. Título e resumo (`screening.csv`): INCLUIR / EXCLUIR (código) / SEC / INCERTO.
   Em caso de dúvida, INCERTO segue para a etapa 2.
2. Texto completo dos incluídos e incertos: decisão final, extração de dados e
   avaliação de qualidade.

Triagem inicial assistida por LLM (Claude), com decisões e justificativas
registradas por item; **verificação pelo autor obrigatória** antes da submissão.

## Avaliação de qualidade (texto completo; 0 / 0,5 / 1 cada)

- **Q1** Objetivo e contribuição claramente declarados.
- **Q2** Modelo de ameaças / fronteira de confiança explícito.
- **Q3** Ambiente e configuração descritos o suficiente para reprodução (hardware,
  versões de firmware/software).
- **Q4** Avaliação empírica com metodologia descrita (cargas, repetições, métricas).
- **Q5** Limitações discutidas.
- **Q6** Artefatos (código/dados) disponibilizados.
