from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Literal
from uuid import uuid4
import json
import os
import random

app = FastAPI(title="API de Livros",
              description="Uma API simples para gerenciar uma coleção de livros.", 
              version="1.0.0")

BOOKS_FILE = "books.json"

# =========================
# 📚 MODEL
# =========================

class Book(BaseModel):
    book_id: str = Field(default_factory=lambda: uuid4().hex)
    title: str
    author: str
    genre: Literal[
        "Fiction", 
        "Non-Fiction", 
        "Science Fiction", 
        "Fantasy", 
        "Mystery", 
        "Biography"]
    price: float



# =========================
# 📂 DATABASE FUNCTIONS
# =========================

def load_books() -> list[dict]:
    if os.path.exists(BOOKS_FILE):
        with open(BOOKS_FILE, "r") as f:
            return json.load(f)
    return []

def save_books(books: list[dict]) -> None:
    with open(BOOKS_FILE, "w") as f:
        json.dump(books, f, indent=4)   
        
BOOKS_DB = load_books()
       

# =========================
# 🏠 HOME
# =========================

@app.get("/")
async def home():
    return {"message": "Bem-vindo à API de Livros!"}


# =========================
# 📖 LIST ALL BOOKS
# =========================

@app.get("/list-books", response_model=list[Book])
async def list_books():
    return BOOKS_DB

# =========================
# 🔎 GET BOOK BY ID
# =========================

@app.get("/list-books/{id}", response_model=Book)
async def get_book(book_id: str):
    for book in BOOKS_DB:
        if book["book_id"] == book_id:
            return book
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND, 
        detail="Livro não encontrado"
    )

# =========================
# 🎲 RANDOM BOOK
# =========================

@app.get("/get-random-book", response_model=Book)
async def get_random_book():    
    if not BOOKS_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Nenhum livro disponível"
        )
    return random.choice(BOOKS_DB)

# =========================
# ➕ ADD BOOK
# =========================

@app.post("/books", response_model=Book, status_code=status.HTTP_201_CREATED)
async def add_book(book: Book):
    BOOKS_DB.append(book.model_dump())
    save_books(BOOKS_DB)
    return book

# =========================
# ✏ UPDATE BOOK
# =========================

@app.put("/update-book/{book_id}", response_model=Book)
async def update_book(book_id: str, updated_book: Book):
    for index, book in enumerate(BOOKS_DB):
        if book["book_id"] == book_id:
            BOOKS_DB[index] = updated_book.model_dump()
            BOOKS_DB[index]["book_id"] = book_id  # Manter o mesmo ID
            save_books(BOOKS_DB)
            return BOOKS_DB[index]
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Livro não encontrado"
        )


# =========================
# ❌ DELETE BOOK
# =========================

@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: str):
    global BOOKS_DB
    
    new_books = [book for book in BOOKS_DB if book["book_id"] != book_id]
    
    if len(new_books) == len(BOOKS_DB):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Livro não encontrado"
        )
        
    BOOKS_DB = new_books
    save_books(BOOKS_DB)
