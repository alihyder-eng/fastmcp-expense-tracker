from fastmcp import FastMCP
import aiosqlite
import os
from typing import List, Dict


DB_PATH = os.path.join(os.path.dirname(__file__),"expenses.db")
mcp = FastMCP("ExpenseTracker")

# -----------------------------
# Database Initialization
# -----------------------------

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:

        await db.execute("PRAGMA journal_mode=WAL;")
        await db.execute("PRAGMA foreign_keys=ON;")

        await db.execute("""
        CREATE TABLE IF NOT EXISTS expenses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            subcategory TEXT DEFAULT '',
            note TEXT DEFAULT ''
        )
        """)

        await db.commit()

# -----------------------------
# Add Expense Tool
# -----------------------------

@mcp.tool
async def add_expense(
    date: str,
    amount: float,
    category: str,
    subcategory: str = "",
    note: str = ""
) -> str:
    """
    Add a new expense record.

    Args:
        date: Expense date (YYYY-MM-DD)
        amount: Expense amount
        category: Expense category
        subcategory: Optional subcategory
        note: Optional note
    """

    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            INSERT INTO expenses
            (date, amount, category, subcategory, note)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                date,
                amount,
                category,
                subcategory,
                note
            )
        )
        await db.commit()
        expense_id = cursor.lastrowid
    return f"Expense added successfully with ID {expense_id}"


# -----------------------------
# Get All Expenses
# -----------------------------

@mcp.tool
async def get_expenses() -> List[Dict]:
    """
    Retrieve all expenses.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT *
            FROM expenses
            ORDER BY date DESC
            """
        )
        rows=await cursor.fetchall()
    return [dict(row) for row in rows]



# -----------------------------
# Search Expenses
# -----------------------------

@mcp.tool
async def search_expenses(
    category: str
) -> List[Dict]:
    """
    Search expenses by category.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        cursor = await db.execute(
            """
            SELECT *
            FROM expenses
            WHERE category LIKE ?
            """,
            (f"%{category}%",)
        )
        rows=await cursor.fetchall()
    return [dict(row) for row in rows]



# -----------------------------
# Delete Expense
# -----------------------------

@mcp.tool
async def delete_expense(
    expense_id: int
) -> str:
    """
    Delete an expense using its ID.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            """
            DELETE FROM expenses
            WHERE id = ?
            """,
            (expense_id,)
        )
        await db.commit()

    if cursor.rowcount == 0:
        return "Expense not found"

    return f"Expense {expense_id} deleted successfully"

# -----------------------------
# Monthly Total
# -----------------------------

@mcp.tool
async def calculate_total() -> float:
    """
    Calculate total money spent.
    """
    async with aiosqlite.connect(DB_PATH) as db:
        cursor=await db.execute(
            """
            SELECT SUM(amount)
            FROM expenses
            """
        )
        result=await cursor.fetchone()
    return result[0] or 0.0

# -----------------------------
# Run MCP Server
# -----------------------------

import asyncio

if __name__ == "__main__":
    asyncio.run(init_db())
    mcp.run()