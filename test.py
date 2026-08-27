from fastmcp import FastMCP
import os
import sqlite3

DB_PATH=os.path.join(os.path.dirname(__file__),"expenses.db")

mcp=FastMCP("ExpenseTracker")

def init_db():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
        CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        amount REAL NOT NULL,
        category TEXT NOT NULL,
        subcategory TEXT DEFAULT '',
        note TEXT DEFAULT ''
        )
        
        """)
init_db()

@mcp.tool
def add_expense(date,amount,category,subcategory='',note=''):
    with sqlite3.connect as c:
        cur=c.execute("""
        INSERT INTO EXPENSES(date)
        """)
