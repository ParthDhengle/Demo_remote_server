import os
from fastmcp import FastMCP
import turso_serverless
from dotenv import load_dotenv

load_dotenv()
CATEGORIES_PATH = os.path.join(os.path.dirname(__file__), "categories.json")

mcp=FastMCP("expense tracker")

def get_db():
    return turso_serverless.connect(
        os.environ["DATABASE_URL"],
        auth_token=os.environ["AUTH_TOKEN"]
    )


def init_id():
    db=get_db()
    try:
        db.execute("""
                CREATE TABLE IF NOT EXISTS expenses(
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    amount REAL NOT NULL,
                    category  TEXT NOT NULL,
                    subcategory TEXT DEFAULT '',
                    note TEXT DEFAULT ''
                )
            """)
    finally:
        db.close()

init_id()

@mcp.tool()
async def add_expense(date, amount, category, subcategory, note):
    """Add a new expense entry to the database"""
    db=get_db()
    try:
        result=db.execute(
            "INSERT INTO expenses(date, amount, category, subcategory, note) VALUES (?,?,?,?,?)",
            (date, amount, category, subcategory, note)
        )
        expense_id=result.lastrowid
        db.commit()
        return {"status":"ok", "id":expense_id }
    finally:
        db.close()


@mcp.tool()
async def list_expenses(start_date,end_date):
    """List expenses from start date and end date"""
    db=get_db()
    try:
        results=db.execute("SELECT id, date, amount, category, subcategory, note FROM expenses WHERE date between ? AND ? ORDER BY  id ASC ", 
                      (start_date,end_date))
        cols= [d[0] for d in results.description]
        return [dict(zip(cols,r)) for r in results.fetchall()]
    finally:
        db.close()

@mcp.resource("expense:///categories", mime_type="application/json")
def categories():
    with open(CATEGORIES_PATH,"r",encoding="utf-8") as f:
        return f.read()
    

if __name__=="__main__":
    mcp.run(transport="http",host="0.0.0.0",port=8000)
