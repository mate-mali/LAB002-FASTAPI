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

@app.get("/movies/{id}")
#movie by id
def get_single_movie(id):
    db = sqlite3.connect('movies.db')
    cursor = db.cursor()
    cursor.execute(f'''
                    select * from movies where ID = '{id}'
                    ''')
    for movie in cursor:
        moviex = {'id': movie[0], 'title': movie[1], 'year':movie[2], 'actors':movie[3]}
    db.close()
    return moviex


@app.get("/movies/title/{name}")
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

#add movie
@app.post("/movies")
def add_movie(params: dict[str, Any]):

    try:
        title = params['title']
        year = params['year']
        actors = params['actors']
    except Exception as e:
        return {"message", e.args}
    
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
    db.close()
    return {"message": f"Movie {title} added successfully"}

#delete movie
@app.delete("/movies/{id}")
def delete_movie(id):

    try:
        movie_id = int(id)
    except Exception as e:
        return {"message", e.args}
    
    db = sqlite3.connect('movies.db')
    cursor = db.cursor()
    cursor.execute(f'''
                        select * from movies where ID = '{id}'
                       ''')

    lenx = len(cursor.fetchall())
    print(lenx)
    if lenx == 0:
        return {
            "message": f"no movie with id {id} found"
        }
    else:
        try:
            cursor.execute(f'''
                            delete from movies where ID = '{id}'
                        ''')
            db.commit()
        except Exception as e:
            db.close()
            return {"message", e.args}
        db.close()
        return {"message": f"Movie {id} was removed successfully"}
    

#update or add new one
@app.put("/movies/{id}")
def put_movie(id, params: dict[str, Any]):

    try:
        movie_id = int(id)
        title = params['title']
        year = params['year']
        actors = params['actors']
    except Exception as e:
        return {"message", e.args}
    
    if params == None:
        return {
            "message" : "please review your input parameters - it was found empty"
        }
    
    db = sqlite3.connect('movies.db')
    cursor = db.cursor()

    #check if movie exists with given id 
    cursor.execute(f'''
                        select * from movies where id = '{id}'
                       ''')
    
    lenx = len(cursor.fetchall())
    print(lenx)
    if lenx == 0:
        print("insertin new record")
        try:
            cursor.execute(f'''
                       INSERT INTO movies 
                       (ID, title, year, actors)
                       values(
                       '{id}',
                       '{title}',
                       '{year}',
                       '{actors}'
                       )
                       ''')
            db.commit()
            db.close()
        except Exception as e:
            db.close()
            return {"message": e.args}
            
        #successful insertion into the blank id 
        return {
            "message": f"no movie with id {id} found, inserting new record movie under this id"
        }
    else:
        print("updatin existin record")
        try:
            cursor.execute(f'''
                       UPDATE movies 
                       SET
                       title = '{title}',
                       year = '{year}',
                       actors = '{actors}'
                       where ID = '{id}'
                       ''')
            db.commit()
            db.close()
        except Exception as e:
            db.close()
            return {"message": e.args}
        
        return {"message": f"Record {id} was update with movie title {title}"}
    


    
