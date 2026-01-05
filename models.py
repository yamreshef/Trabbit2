from sqlalchemy import create_engine, Column, Integer, String, Boolean, Date, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
import datetime
import os

Base = declarative_base()

class Project(Base):
    __tablename__ = 'projects'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    created_at = Column(Date, default=datetime.date.today)
    tasks = relationship("Task", back_populates="project", cascade="all, delete-orphan")

class Task(Base):
    __tablename__ = 'tasks'
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('projects.id'))
    name = Column(String, nullable=False)
    task_type = Column(String, nullable=False)  # 'daily', 'weekly'
    frequency_days = Column(String, nullable=True) # JSON or comma separated
    frequency_count = Column(Integer, nullable=True)
    created_at = Column(Date, default=datetime.date.today)
    
    project = relationship("Project", back_populates="tasks")
    completions = relationship("Completion", back_populates="task", cascade="all, delete-orphan")

class Completion(Base):
    __tablename__ = 'completions'
    id = Column(Integer, primary_key=True)
    task_id = Column(Integer, ForeignKey('tasks.id'))
    date = Column(Date, nullable=False)
    completed = Column(Boolean, default=False)
    
    task = relationship("Task", back_populates="completions")
