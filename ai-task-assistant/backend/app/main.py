from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.core.database import get_db, create_tables
from app.core.models import Task, TaskStatus, TaskPriority
from app.config import settings
from app.services.ai_service import ai_service

# Initialize FastAPI app
app = FastAPI(
    title="AI Task Assistant",
    description="A smart task management system",
    version="1.0.0"
)

# Create database tables on startup
@app.on_event("startup")
async def startup_event():
    create_tables()

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models (temporary - will move to separate file later)
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[str] = "medium"

class TaskResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    priority: str
    status: str
    category: Optional[str] = None
    ai_summary: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Remove in-memory storage - using database now

@app.get("/")
async def root():
    return {"message": "AI Task Assistant API is running with PostgreSQL!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now()}

@app.post("/tasks", response_model=TaskResponse)
async def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    # Create basic task first
    db_task = Task(
        title=task.title,
        description=task.description,
        priority=TaskPriority(task.priority)
    )
    
    # Get AI enhancements
    if ai_service.is_available():
        try:
            # Get AI category
            category_result = await ai_service.categorize_task(task.title, task.description)
            db_task.category = category_result.get("category", "General")
            
            # Get AI summary/enhancement
            enhancement_result = await ai_service.enhance_task(task.title, task.description)
            db_task.ai_summary = enhancement_result.get("suggestions", "")
            
        except Exception as e:
            # If AI fails, continue without it
            logger.error(f"AI processing failed: {e}")
    
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task

@app.get("/tasks", response_model=List[TaskResponse])
async def get_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Task).all()
    return tasks

@app.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task

@app.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(task_id: int, task: TaskCreate, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db_task.title = task.title
    db_task.description = task.description
    db_task.priority = TaskPriority(task.priority)
    
    db.commit()
    db.refresh(db_task)
    return db_task

@app.delete("/tasks/{task_id}")
async def delete_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    db.delete(db_task)
    db.commit()
    return {"message": "Task deleted successfully"}

# AI-powered endpoints
@app.post("/tasks/{task_id}/ai-categorize")
async def ai_categorize_task(task_id: int, db: Session = Depends(get_db)):
    """Get AI categorization for an existing task"""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    result = await ai_service.categorize_task(db_task.title, db_task.description)
    
    # Update task with AI category
    db_task.category = result.get("category", "General")
    db.commit()
    
    return {"task_id": task_id, "ai_result": result}

@app.post("/tasks/{task_id}/ai-priority")
async def ai_suggest_priority(task_id: int, db: Session = Depends(get_db)):
    """Get AI priority suggestion for an existing task"""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    result = await ai_service.suggest_priority(db_task.title, db_task.description)
    return {"task_id": task_id, "ai_result": result}

@app.post("/tasks/{task_id}/ai-enhance")
async def ai_enhance_task(task_id: int, db: Session = Depends(get_db)):
    """Get AI enhancement suggestions for an existing task"""
    db_task = db.query(Task).filter(Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    result = await ai_service.enhance_task(db_task.title, db_task.description)
    
    # Update task with AI suggestions
    db_task.ai_summary = result.get("suggestions", "")
    db.commit()
    
    return {"task_id": task_id, "ai_result": result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)