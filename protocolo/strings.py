"""Strings de busca da revisão (fonte única usada por search_s2.py e reproduzida no artigo)."""
# Blocos de conceitos (OR entre sinônimos; AND entre blocos)
CC   = '("confidential computing" OR "confidential virtual machine" OR "confidential virtual machines" OR "confidential VM" OR "confidential VMs" OR "confidential container" OR "confidential containers" OR "SEV-SNP" OR "Intel TDX" OR "trust domain extensions")'
CVM  = '("confidential virtual machine" OR "confidential virtual machines" OR "confidential VM" OR "confidential VMs" OR "SEV-SNP" OR "Intel TDX" OR "trust domain extensions")'
TEE  = '("trusted execution environment" OR "trusted execution environments")'
ORQ  = '(Kubernetes OR orchestration OR provisioning OR "cloud-native" OR container OR containers OR serverless)'
ATT  = '("remote attestation" OR "attestation service" OR "key broker" OR "secret provisioning" OR vTPM)'
GPU  = '(GPU OR GPUs OR accelerator OR accelerators)'
LLM  = '("large language model" OR "large language models" OR LLM OR LLMs)'
CTX  = '(cloud OR inference OR serving OR datacenter OR "data center")'
PERF = '(performance OR overhead OR overheads OR benchmark OR benchmarking OR characterization)'
REV  = '(survey OR "literature review" OR "systematic review" OR "systematic mapping" OR "systematization of knowledge" OR SoK)'
STRINGS = {  # estudos primários
    "S1": f"({CC} OR {TEE}) AND {ORQ}",                                   # QP1: orquestração/provisionamento
    "S2": f"({CC} OR {TEE}) AND {ATT}",                                   # QP2: attestation/segredos
    "S3": f"({CC} AND ({GPU} OR {LLM})) OR ({TEE} AND ({GPU} OR {LLM}) AND {CTX})",  # QP3: GPU/LLM
    "S4": f"{CVM} AND {PERF}",                                            # QP1: custo de desempenho de CVMs
}
REVIEWS = {"R": f"({CC} OR {TEE}) AND {REV}"}  # estudos secundários (trabalhos relacionados)
YEARS = "2022-2026"
