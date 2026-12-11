import os
import sqlite3
from fastmcp import FastMCP
import aiosqlite  # Changed: sqlite3 → aiosqlite
import tempfile

TEMP_DIR = tempfile.gettempdir()
DB_PATH=os.path.join(os.path.dirname(__file__) , "expenses.db")
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

mcp=FastMCP("expense tracker")
print(f"Database path: {DB_PATH}")

def init_id():
    with sqlite3.connect(DB_PATH) as c:
        c.execute("""
            CREATE TABLE IF NOT EXISTS expenses(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                amount REAL NOT NULL,
                category  TEXT NOT NULL,
                subcategory TEXT DEFAULT '',
                note TEXT DEFAULT ''
            )
        """)

init_id()

@mcp.tool()
async def add_expense(date, amount, category, subcategory, note):
    """Add a new expense entry to the database"""
    async with aiosqlite.connect(DB_PATH) as c:
        cur=await c.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note)
        )
        expense_id=cur.lastrowid
        await c.commit()
        return {"status":"ok", "id":expense_id }


@mcp.tool()
async def list_expenses(start_date,end_date):
    """List expenses from start date and end date"""
    async with aiosqlite.connect(DB_PATH) as c:
        cur=c.execute("SELECT id, date, amount, category, subcategory, note FROM expenses WHERE date between ? AND ? ORDER BY  id ASC ", 
                      (start_date,end_date))
        cols= [d[0] for d in cur.description]
        return [dict(zip(cols,r)) for r in cur.fetchall()]

@mcp.resource("expense:///categories", mime_type="application/json")
def categories():
    with open(CATEGORIES_PATH,"r",encoding="utf-8") as f:
        return f.read()
    

if __name__=="__main__":
    mcp.run(transport="http",host="0.0.0.0",port=8000)
