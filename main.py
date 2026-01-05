from fastapi import FastAPI
import requests as r
import sqlite3
from typing import Any

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
@app.get("/sum")
def sum(x: int = 0, y: int = 10):
    return x+y

@app.get("/geocode")
def sum(lat: float, lon: float):
    response = r.get(
        f"https://nominatim.openstreetmap.org/reverse?lat={lat}&lon={lon}&format=jsonv2",
        headers={"User-Agent": "Mozilla/5.0"}
    )
    return response.json()

@app.get("/movies")
def get_movies():
    otp = []
    #http://127.0.0.1:8000/
    db = sqlite3.connect('movies.db')
    cursor = db.cursor()
    cursor.execute(f'''
                    select * from movies
                    ''')
    for movie in cursor:
        moviex = {'id': movie[0], 'title': movie[1], 'year':movie[2], 'actors':movie[3]}
        otp.append(moviex)
    db.close()
    return(otp)

@app.get("/movies/{name}")

#exact name
def get_single_movie(name):
    db = sqlite3.connect('movies.db')
    cursor = db.cursor()
    cursor.execute(f'''
                    select * from movies where title = '{name}'
                    ''')
    for movie in cursor:
        moviex = {'id': movie[0], 'title': movie[1], 'year':movie[2], 'actors':movie[3]}
    db.close()
    return moviex

#part of name
@app.get("/movies/like/{name}")
def get_like_movies(name):
    otp = []
    db = sqlite3.connect('movies.db')
    cursor = db.cursor()
    cursor.execute(f'''
                    select * from movies where lower(title) like '%{name}%'
                    ''')
    for movie in cursor:
        moviex = {'id': movie[0], 'title': movie[1], 'year':movie[2], 'actors':movie[3]}
        otp.append(moviex)
    db.close()
    return(otp)

#part of name
@app.post("/movies")
def add_movie(params: dict[str, Any]):

    try:
        title = params['title']
        year = params['year']
        actors = params['actors']
    except Exception as e:
        return {"message", e.args()}
    
    if None in (title, year, actors):
        return {"message", f'''
        Please review your input parameters as one or more might be empty: 
        - title {title}
        - year {year}
        - actors {actors}'''}
    
    db = sqlite3.connect('movies.db')
    cursor = db.cursor()
    cursor.execute(f'''
                        INSERT INTO movies 
                       (title, year, actors)
                       values(
                       '{title}',
                       '{year}',
                       '{actors}'
                       )
                       ''')
    db.commit()
    return {"message": f"Movie {title} added successfully"}

