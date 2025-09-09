from fastapi import APIRouter

from app.api.v1.endpoints import users, auth, projects, tasks, comments, labels

api_router = APIRouter()

# Include all the API endpoints
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["tasks"])
api_router.include_router(comments.router, prefix="/comments", tags=["comments"])
api_router.include_router(labels.router, prefix="/labels", tags=["labels"])
