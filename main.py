from fastapi import FastAPI from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random
import uuid
import sqlite3
from enum import Enum

con = sqlite3.connect("account.db", check_same_thread=False)
cur = con.cursor()

cur.execute("""CREATE TABLE IF NOT EXISTS product(
  id TEXT PRIMARY KEY,
  purchase_date DATE,
  product_name TEXT,
  warranty_period INTEGER,
  status TEXT )""")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Products(BaseModel):
  purchase_date: str
  product_name: str
  warranty_period: int

class Status(str, Enum):
    Pending = "Active"
    Claimed = "Claimed"

class Update(BaseModel):
   status: Status


@app.post("/products")
def items(products: Products):
  id = str(uuid.uuid4())
  purchase_date = products.purchase_date
  product_name = products.product_name
  warranty_period = products.warranty_period
  status = "Active"
  
  cur.execute("""
  INSERT INTO product (id, purchase_date, product_name, warranty_period, status)
  VALUES (?, ?, ?, ?, ?)
  """, (id, purchase_date, product_name, warranty_period, status))  

  con.commit()
  return {"message": "Product added", "id": id}


@app.patch("/claim/{id}")
def update_status(id: str, update: Update):
   cur.execute("SELECT * FROM product WHERE id = ?" , (id,))
   data = cur.fetchone()
   if data is None:
    return {"error": "Product not found"}
   cur.execute("UPDATE product SET status = ?   WHERE id = ?",(update.status, id ))

   con.commit()

   return {"id": id, "updated_status": update.status}



@app.get("/claim/{id}")
def get_status(id: str):
  cur.execute("SELECT * FROM product WHERE id = ?" , (id,))
  data = cur.fetchone()

  if data is None:
        return {"error": "Product not found"}

  return {
        "id": data[0],
        "product_name": data[2],
        "status": data[4]
    }





  
