from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, LargeBinary
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
import pandas as pd
import io
from datetime import datetime

# ----- БАЗА ДАННЫХ -----
engine = create_engine('sqlite:///primers.db', echo=False)
Base = declarative_base()

# ----- МОДЕЛИ -----
class Project(Base):
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    experiments = relationship("Experiment", back_populates="project", cascade="all, delete-orphan")

class Experiment(Base):
    __tablename__ = 'experiments'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    project_id = Column(Integer, ForeignKey('projects.id'))
    project = relationship("Project", back_populates="experiments")
    clusters = relationship("Cluster", back_populates="experiment", cascade="all, delete-orphan")

class Cluster(Base):
    __tablename__ = 'clusters'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    experiment_id = Column(Integer, ForeignKey('experiments.id'))
    experiment = relationship("Experiment", back_populates="clusters")
    excel_data = Column(LargeBinary, nullable=True)
    excel_filename = Column(String, nullable=True)

# Новые таблицы для входных данных
class TaxonomyFile(Base):
    __tablename__ = 'taxonomy_files'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    filename = Column(String, nullable=False)
    data = Column(LargeBinary, nullable=False)
    uploaded_at = Column(String, default=lambda: str(datetime.now()))

class RdRpAaFile(Base):
    __tablename__ = 'rdrp_aa_files'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    filename = Column(String, nullable=False)
    data = Column(LargeBinary, nullable=False)
    uploaded_at = Column(String, default=lambda: str(datetime.now()))

class RdRpNtFile(Base):
    __tablename__ = 'rdrp_nt_files'
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    filename = Column(String, nullable=False)
    data = Column(LargeBinary, nullable=False)
    uploaded_at = Column(String, default=lambda: str(datetime.now()))

# Создание таблиц
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

# ----- CRUD ДЛЯ ПРОЕКТОВ, ЭКСПЕРИМЕНТОВ, КЛАСТЕРОВ -----
def get_projects():
    sess = Session()
    projects = sess.query(Project).all()
    sess.close()
    return projects

def add_project(name):
    sess = Session()
    sess.add(Project(name=name))
    sess.commit()
    sess.close()

def delete_project(project_id):
    sess = Session()
    sess.query(Project).filter(Project.id == project_id).delete()
    sess.commit()
    sess.close()

def get_experiments(project_id):
    sess = Session()
    exps = sess.query(Experiment).filter(Experiment.project_id == project_id).all()
    sess.close()
    return exps

def add_experiment(project_id, name):
    sess = Session()
    sess.add(Experiment(name=name, project_id=project_id))
    sess.commit()
    sess.close()

def delete_experiment(exp_id):
    sess = Session()
    sess.query(Experiment).filter(Experiment.id == exp_id).delete()
    sess.commit()
    sess.close()

def get_clusters(experiment_id):
    sess = Session()
    clusters = sess.query(Cluster).filter(Cluster.experiment_id == experiment_id).all()
    sess.close()
    return clusters

def add_cluster(experiment_id, name):
    sess = Session()
    sess.add(Cluster(name=name, experiment_id=experiment_id))
    sess.commit()
    sess.close()

def delete_cluster(cluster_id):
    sess = Session()
    sess.query(Cluster).filter(Cluster.id == cluster_id).delete()
    sess.commit()
    sess.close()

def get_cluster_excel(cluster_id):
    sess = Session()
    cluster = sess.query(Cluster).filter(Cluster.id == cluster_id).first()
    sess.close()
    if cluster:
        return cluster.excel_data, cluster.excel_filename
    return None, None

def update_cluster_excel(cluster_id, excel_bytes, filename):
    sess = Session()
    cluster = sess.query(Cluster).filter(Cluster.id == cluster_id).first()
    if cluster:
        cluster.excel_data = excel_bytes
        cluster.excel_filename = filename
        sess.commit()
    sess.close()

# ----- CRUD ДЛЯ ТАКСОНОМИИ (EXCEL) -----
def add_taxonomy_file(name, file_bytes, original_filename):
    sess = Session()
    sess.add(TaxonomyFile(name=name, filename=original_filename, data=file_bytes))
    sess.commit()
    sess.close()

def get_taxonomy_files():
    sess = Session()
    files = sess.query(TaxonomyFile).all()
    sess.close()
    return files

def delete_taxonomy_file(file_id):
    sess = Session()
    sess.query(TaxonomyFile).filter(TaxonomyFile.id == file_id).delete()
    sess.commit()
    sess.close()

def get_taxonomy_file_data(file_id):
    sess = Session()
    f = sess.query(TaxonomyFile).filter(TaxonomyFile.id == file_id).first()
    sess.close()
    return f.data, f.filename if f else (None, None)

# ----- CRUD ДЛЯ RdRp_AA (FASTA) -----
def add_rdrp_aa_file(name, file_bytes, original_filename):
    sess = Session()
    sess.add(RdRpAaFile(name=name, filename=original_filename, data=file_bytes))
    sess.commit()
    sess.close()

def get_rdrp_aa_files():
    sess = Session()
    files = sess.query(RdRpAaFile).all()
    sess.close()
    return files

def delete_rdrp_aa_file(file_id):
    sess = Session()
    sess.query(RdRpAaFile).filter(RdRpAaFile.id == file_id).delete()
    sess.commit()
    sess.close()

def get_rdrp_aa_file_data(file_id):
    sess = Session()
    f = sess.query(RdRpAaFile).filter(RdRpAaFile.id == file_id).first()
    sess.close()
    return f.data, f.filename if f else (None, None)

# ----- CRUD ДЛЯ RdRp_NT (FASTA) -----
def add_rdrp_nt_file(name, file_bytes, original_filename):
    sess = Session()
    sess.add(RdRpNtFile(name=name, filename=original_filename, data=file_bytes))
    sess.commit()
    sess.close()

def get_rdrp_nt_files():
    sess = Session()
    files = sess.query(RdRpNtFile).all()
    sess.close()
    return files

def delete_rdrp_nt_file(file_id):
    sess = Session()
    sess.query(RdRpNtFile).filter(RdRpNtFile.id == file_id).delete()
    sess.commit()
    sess.close()

def get_rdrp_nt_file_data(file_id):
    sess = Session()
    f = sess.query(RdRpNtFile).filter(RdRpNtFile.id == file_id).first()
    sess.close()
    return f.data, f.filename if f else (None, None)