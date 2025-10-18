# backend/app/db/models.py

import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    TIMESTAMP,
    ForeignKey,
    Text,
    Boolean, func, event,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from .session import Base



class Ativos(Base):
    """
    Ativo de rede programável no inventário.
    """
    __tablename__ = "ativos"


    id = Column(Integer, primary_key=True, index=True)

    nome = Column(String, unique=True, index=True, nullable=False) #Nome amig[avel do ativo
    endereco_ip = Column(String, nullable=False) #endereço L3 do ativo
    porta_grpc = Column(Integer, nullable=False, default=50051) #Porta gRPC do ativo
    device_id = Column(Integer, nullable=False, default=1) #ID do dispositivo no ativo
    arquitetura = Column(String, default="bmv2") # e.g., 'bmv2', 'tofino'
    status = Column(String, default="UNKNOWN") # e.g., 'ACTIVE', 'INACTIVE', 'UNKNOWN'
    localizacao = Column(String, nullable=True) #Localização física do ativo
    ultima_verificacao = Column(TIMESTAMP)
    info_adicional = Column(Text, nullable=True) #Campo para informações adicionais
    data_criacao = Column(TIMESTAMP, server_default=func.now())

    deployments = relationship("Deployment", back_populates="ativo")
    def __repr__(self):
        return f"<Ativo(id={self.id}, nome='{self.nome}')>"


class ProgramaP4(Base):
    """
    Modelo para a tabela 'p4_programs'.
    Armazena os programas P4, com o código fonte diretamente no banco.
    """
    __tablename__ = 'p4_programs'

    id = Column(Integer, primary_key=True)
    nome = Column(String(255), nullable=False, unique=True)
    nome_do_arquivo = Column(String(255), nullable=False)
    descricao = Column(Text)
    codigo_fonte = Column(Text)
    criado_por = Column(String(100))
    data_criacao = Column(TIMESTAMP, server_default=func.now())
    data_modificacao = Column(TIMESTAMP)

    # Relacionamentos
    binarios_compilados = relationship("BinarioCompilado", back_populates="programa_p4", cascade="all, delete-orphan")
    configs_deployment = relationship("ConfigDeployment", back_populates="programa_p4", cascade="all, delete-orphan")

# Event listener para replicar o trigger de `data_modificacao` do PostgreSQL
@event.listens_for(ProgramaP4, 'before_update', propagate=True)
def set_modification_date(mapper, connection, target):
    target.data_modificacao = datetime.datetime.utcnow()

class BinarioCompilado(Base):
    """
    Modelo para a tabela 'compiled_binaries'.
    Registra cada compilação de um programa P4 para uma arquitetura específica.
    """
    __tablename__ = 'compiled_binaries'

    id = Column(Integer, primary_key=True)
    p4_program_id = Column(Integer, ForeignKey('p4_programs.id', ondelete='CASCADE'), nullable=False)
    arquitetura_alvo = Column(String(100), nullable=False)
    caminho_binario = Column(String(255), nullable=False)
    caminho_p4info = Column(String(255), nullable=False)
    checksum_binario = Column(String(64))
    status_compilacao = Column(String(50), nullable=False)
    log_compilacao = Column(Text)
    data_compilacao = Column(TIMESTAMP, server_default=func.now())

    # Relacionamento: Muitos binários podem pertencer a um programa P4.
    programa_p4 = relationship("ProgramaP4", back_populates="binarios_compilados")
    # Relacionamento: Um binário pode ser usado em muitos deployments.
    deployments = relationship("Deployment", back_populates="binario")

    def __repr__(self):
        return f"<BinarioCompilado(id={self.id}, p4_program_id={self.p4_program_id}, arch='{self.arquitetura_alvo}')>"


class ConfigDeployment(Base):
    """
    Modelo para a tabela 'deployment_configs'.
    Agrupa um conjunto de regras de fluxo.
    """
    __tablename__ = 'deployment_configs'

    id = Column(Integer, primary_key=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text)
    p4_program_id = Column(Integer, ForeignKey('p4_programs.id', ondelete='CASCADE'), nullable=False)
    data_criacao = Column(TIMESTAMP, server_default=func.now())

    # Relacionamentos
    programa_p4 = relationship("ProgramaP4", back_populates="configs_deployment")
    regras_fluxo = relationship("RegraFluxo", back_populates="config", cascade="all, delete-orphan")
    deployments = relationship("Deployment", back_populates="config")

    def __repr__(self):
        return f"<ConfigDeployment(id={self.id}, nome='{self.nome}')>"


class RegraFluxo(Base):
    """
    Modelo para a tabela 'flow_rules'.
    Armazena as regras de fluxo (match/action) que compõem uma configuração.
    """
    __tablename__ = 'flow_rules'

    id = Column(Integer, primary_key=True)
    config_id = Column(Integer, ForeignKey('deployment_configs.id', ondelete='CASCADE'), nullable=False)
    nome_tabela_p4 = Column(String(255), nullable=False)
    match_fields = Column(JSONB, nullable=False)
    action_name = Column(String(255), nullable=False)
    action_params = Column(JSONB, nullable=False)
    prioridade = Column(Integer)

    # Relacionamento: Muitas regras pertencem a uma configuração.
    config = relationship("ConfigDeployment", back_populates="regras_fluxo")

    def __repr__(self):
        return f"<RegraFluxo(id={self.id}, tabela='{self.nome_tabela_p4}')>"


class Deployment(Base):
    """
    Modelo para a tabela 'deployments'.
    Tabela principal que registra o estado e o histórico dos deploys.
    """
    __tablename__ = 'deployments'

    id = Column(Integer, primary_key=True)
    ativo_id = Column(Integer, ForeignKey('ativos.id'), nullable=False)
    binary_id = Column(Integer, ForeignKey('compiled_binaries.id'), nullable=False)
    config_id = Column(Integer, ForeignKey('deployment_configs.id'), nullable=False)
    status = Column(String(50), nullable=False) # "ATIVO", "INATIVO", etc.
    data_deploy = Column(TIMESTAMP, server_default=func.now())
    data_undeploy = Column(TIMESTAMP)
    deployado_por = Column(String(100))
    log_deploy = Column(Text)

    # Relacionamentos "N-para-1"
    binario = relationship("BinarioCompilado", back_populates="deployments")
    config = relationship("ConfigDeployment", back_populates="deployments")

    def __repr__(self):
        return f"<Deployment(id={self.id}, ativo_id={self.ativo_id}, status='{self.status}')>"

    ativo = relationship("Ativos", back_populates="deployments")
