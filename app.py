from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pymongo import MongoClient
from datetime import datetime
import certifi

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

MONGO_URI = "mongodb+srv://nani:nani5@cluster0.bkfwrqt.mongodb.net/test?appName=Cluster0&authSource=admin&readPreference=primary&ssl=true"

conn = MongoClient(
    MONGO_URI,
    tls=True,
    tlsCAFile=certifi.where(),
    serverSelectionTimeoutMS=10000
)

try:
    conn.admin.command("ping")
    print("MongoDB connected successfully!")
except Exception as e:
    print("MongoDB connection failed:", e)
    raise

@app.get("/", response_class=HTMLResponse)
async def read_item(request: Request):
    allTodo = list(conn.test.fastapi.find({}))
    return templates.TemplateResponse(
    request=request,
    name="index.html",
    context={"allTodo": allTodo}
)

@app.post('/create')
async def create_todo(request: Request, title: str = Form(...), desc: str = Form(...)):
    last_todo = conn.test.fastapi.find_one(
        sort=[("sno", -1)]
    )

    if last_todo:
        sno = last_todo["sno"] + 1
    else:
        sno = 1

    todo={
        "sno":sno,
        "title": title,
        "desc": desc,
        "date_created": datetime.now()
    }
    conn.test.fastapi.insert_one(todo)

    return RedirectResponse("/", status_code=303)

@app.get("/update/{sno}")
def update_page(request: Request, sno:int):
    todo = conn.test.fastapi.find_one({"sno":sno})
    return templates.TemplateResponse(request=request, name='update.html', context={"todo":todo})

@app.post("/update/{sno}")
def update_todo(sno:int, title: str = Form(...), desc: str = Form(...)):
    conn.test.fastapi.update_one(
        {"sno":sno},
        {"$set":{
            "title":title,
            "desc":desc,
            "date_created":datetime.now()
        }}
    )
    return RedirectResponse("/", status_code=303)

@app.get("/delete/{sno}")
def delete_page(request: Request, sno:int):
    todo = conn.test.fastapi.find_one({"sno":sno})
    return templates.TemplateResponse(request=request, name='delete.html', context={"todo":todo})

@app.post("/delete/{sno}")
def delete_todo(sno:int):
    conn.test.fastapi.delete_one(
        {"sno":sno}
    )
    return RedirectResponse("/", status_code=303)

@app.get("/about")
def about_page(request:Request):
    return templates.TemplateResponse(request=request, name='about.html', context={})