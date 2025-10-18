# schemas.py

from datetime import datetime
from typing import List, Optional, Any
from pydantic import BaseModel, Field

# -----------------------------------------------------
# Configuração Base para os Schemas
# Habilita o `orm_mode` para que o Pydantic possa ler dados
# diretamente de objetos SQLAlchemy.
# -----------------------------------------------------
class OrmBaseModel(BaseModel):
    class Config:
        orm_mode = True

# =====================================================
# Schemas para RegraFluxo (FlowRule)
# =====================================================
class RegraFluxoBase(BaseModel):
    nome_tabela_p4: str = Field(..., example="MyIngress.ipv4_lpm")
    match_fields: Any = Field(..., example={"hdr.ipv4.dstAddr": ["192.168.1.0/24"]})
    action_name: str = Field(..., example="MyIngress.set_egress_port")
    action_params: Any = Field(..., example={"port": 10})
    prioridade: Optional[int] = None

class RegraFluxoCreate(RegraFluxoBase):
    pass

class RegraFluxo(RegraFluxoBase, OrmBaseModel):
    id: int
    config_id: int

# =====================================================
# Schemas para ConfigDeployment (DeploymentConfig)
# =====================================================
class ConfigDeploymentBase(BaseModel):
    nome: str = Field(..., example="Configuração Firewall Básico")
    descricao: Optional[str] = None

class ConfigDeploymentCreate(ConfigDeploymentBase):
    p4_program_id: int

class ConfigDeployment(ConfigDeploymentBase, OrmBaseModel):
    id: int
    p4_program_id: int
    data_criacao: datetime
    regras_fluxo: List[RegraFluxo] = []

# =====================================================
# Schemas para BinarioCompilado (CompiledBinary)
# =====================================================
class BinarioCompiladoBase(BaseModel):
    arquitetura_alvo: str = Field(..., example="v1model")
    caminho_binario: str
    caminho_p4info: str
    checksum_binario: Optional[str] = None
    status_compilacao: str = Field(..., example="SUCESSO")
    log_compilacao: Optional[str] = None

class BinarioCompiladoCreate(BinarioCompiladoBase):
    p4_program_id: int

class BinarioCompilado(BinarioCompiladoBase, OrmBaseModel):
    id: int
    p4_program_id: int
    data_compilacao: datetime

# =====================================================
# Schemas para ProgramaP4 (P4Program)
# =====================================================
class ProgramaP4Base(BaseModel):
    nome: str = Field(..., example="firewall.p4")
    descricao: Optional[str] = None
    codigo_fonte: Optional[str] = None
    criado_por: Optional[str] = Field(None, example="admin")

class ProgramaP4Create(ProgramaP4Base):
    pass

class ProgramaP4Update(BaseModel):
    nome: Optional[str] = None
    descricao: Optional[str] = None
    codigo_fonte: Optional[str] = None
    criado_por: Optional[str] = None

class ProgramaP4(ProgramaP4Base, OrmBaseModel):
    id: int
    data_criacao: datetime
    data_modificacao: Optional[datetime] = None
    # Relacionamentos aninhados para leitura completa
    binarios_compilados: List[BinarioCompilado] = []
    configs_deployment: List[ConfigDeployment] = []

# =====================================================
# Schemas para Deployment
# =====================================================
class DeploymentBase(BaseModel):
    status: str = Field(..., example="ATIVO")
    deployado_por: Optional[str] = Field(None, example="automacao")
    log_deploy: Optional[str] = None

class DeploymentCreate(DeploymentBase):
    ativo_id: int
    binary_id: int
    config_id: int

class Deployment(DeploymentBase, OrmBaseModel):
    id: int
    data_deploy: datetime
    data_undeploy: Optional[datetime] = None
    # Relações aninhadas para fornecer contexto completo no retorno da API
    # Usamos schemas "read" para evitar expor dados desnecessários
    binario: BinarioCompilado
    config: ConfigDeployment

    # O campo `ativo` é omitido aqui para evitar referência circular imediata
    # Se precisar dele, veja a nota sobre referências circulares abaixo.
    ativo_id: int


# =====================================================
# Schemas para Ativo (Switch)
# =====================================================
class AtivoBase(BaseModel):
    nome: str = Field(..., example="switch-borda-01")
    endereco_ip: str = Field(..., example="192.168.1.10")
    porta_grpc: int = 50051
    device_id: int = 1
    arquitetura: str = Field(..., example="v1model")
    status: Optional[str] = Field("UNREACHABLE", example="ONLINE")
    ultima_verificacao: Optional[datetime] = None
    localizacao: Optional[str] = Field(None, example="Rack 5, Sala A")
    info_adicional: Optional[Any] = None

class AtivoCreate(AtivoBase):
    pass

class Ativo(AtivoBase, OrmBaseModel):
    id: int
    data_criacao: datetime
    ultima_verificacao: Optional[datetime] = None
    # Aqui incluímos a lista de deployments relacionados ao ativo
    deployments: List[Deployment] = []

# =====================================================
# Atualização de Referências Circulares
# =====================================================
# Pydantic precisa disso para resolver dependências aninhadas que se referem umas às outras.
# Por exemplo, `Ativo` contém `Deployment` e `Deployment` se refere a `ativo_id`.
# Se `Deployment` precisasse do objeto `Ativo` completo, a referência circular seria mais complexa.
# No nosso caso, como `Deployment` só tem `ativo_id`, o problema é mais simples,
# mas esta é a maneira robusta de lidar com isso.
Ativo.update_forward_refs()
Deployment.update_forward_refs()
# ... adicione outros modelos aqui se eles tiverem referências circulares complexas.