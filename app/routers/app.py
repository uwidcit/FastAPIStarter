from fastapi import APIRouter, Form, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlmodel import select
from ..utilities.flash import flash
from ..database import SessionDep
from ..models import *
from ..models import Todo
from ..auth import *
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from fastapi import status
from . import templates

app_router = APIRouter()

@app_router.get("/app", response_class=HTMLResponse)
async def app(
    request: Request,
    user: AuthDep,
    db:SessionDep
):
    return templates.TemplateResponse(
        request=request, 
        name="app.html",
        context={
            "user": user
        }
    )

@app_router.get("/todos", response_class=HTMLResponse)
def get_user_todos(
    request: Request,
    db: SessionDep,
    user: AuthDep
):
    todos = db.exec(select(Todo).where(Todo.user_id == user.id)).all()
    return templates.TemplateResponse(
        request=request,
        name="todos.html",
        context={
            "current_user": user,
            "todos": todos
        }
    )

@app_router.post("/todos/create")
def create_todo(
    request: Request,
    db: SessionDep,
    user: AuthDep,
    text: str = Form(...)
):
    new_todo = Todo(
        text=text,
        done=False,
        user_id=user.id
    )
    db.add(new_todo)
    db.commit()
    flash(request, "Todo added!", "success")
    return RedirectResponse(url="/todos", status_code=303)


@app_router.post("/todos/{todo_id}/toggle")
def toggle_todo(
    todo_id: int,
    db: SessionDep,
    user: AuthDep
):
    todo = db.get(Todo, todo_id)
    if not todo or todo.user_id != user.id:
        raise HTTPException(404, "Todo not found")
    
    todo.done = not todo.done
    db.add(todo)
    db.commit()
    return RedirectResponse(url="/todos", status_code=303)


@app_router.post("/todos/{todo_id}/delete")
def delete_todo(
    todo_id: int,
    db: SessionDep,
    user: AuthDep
):
    todo = db.get(Todo, todo_id)
    if not todo or todo.user_id != user.id:
        raise HTTPException(404, "Todo not found")
    
    db.delete(todo)
    db.commit()
    flash(request, "Todo deleted!", "success")
    return RedirectResponse(url="/todos", status_code=303)