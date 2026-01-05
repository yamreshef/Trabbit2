from sqlalchemy.orm import Session
from models import Project, Task, Completion
import datetime

def create_project(db: Session, name: str):
    project = Project(name=name)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project

def get_projects(db: Session):
    return db.query(Project).all()

def create_task(db: Session, project_id: int, name: str, task_type: str, frequency_days: str = None, frequency_count: int = None):
    task = Task(
        project_id=project_id,
        name=name,
        task_type=task_type,
        frequency_days=frequency_days,
        frequency_count=frequency_count
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

def get_tasks_by_project(db: Session, project_id: int):
    return db.query(Task).filter(Task.project_id == project_id).all()

def delete_task(db: Session, task_id: int):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task:
        db.delete(task)
        db.commit()

def toggle_completion(db: Session, task_id: int, date: datetime.date):
    completion = db.query(Completion).filter(
        Completion.task_id == task_id,
        Completion.date == date
    ).first()
    
    if completion:
        completion.completed = not completion.completed
    else:
        completion = Completion(task_id=task_id, date=date, completed=True)
        db.add(completion)
    
    db.commit()
    db.refresh(completion)
    return completion

def get_completion_status(db: Session, task_id: int, date: datetime.date):
    completion = db.query(Completion).filter(
        Completion.task_id == task_id,
        Completion.date == date
    ).first()
    return completion.completed if completion else False

def get_completions_for_range(db: Session, task_id: int, start_date: datetime.date, end_date: datetime.date):
    return db.query(Completion).filter(
        Completion.task_id == task_id,
        Completion.date >= start_date,
        Completion.date <= end_date
    ).all()
