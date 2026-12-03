import psycopg

class BaseRepository:
    #Repositories are a design pattern that have the responsibility of communicating with the database, 
    #they fetch data and convert it to objects we can use in Python.
    
    def __init__(self, connection: psycopg.Connection, source: str = "beijing"):
        self.connection = connection
        self.source = source

    def fetch(self, query: str, params: tuple = ()) -> list[tuple]:
        #we try executing a given query, if it fails, then we make sure to close the opened cursor.
        cursor = self.connection.cursor()
        try:
            cursor.execute(query, params)
            return cursor.fetchall()
        finally:
            cursor.close()
    
    def test_repository(self) -> str:
        raise NotImplementedError(f"{type(self).__name__} did not implement the function test_repository(self) -> str: fix it!")