import pyodbc

SERVER = 'DESKTOP-27D3IPQ\SQLEXPRESS'
DATABASE = 'Unilytic'

CONN_STR = (
    f'DRIVER={{ODBC Driver 17 for SQL Server}};'
    f'SERVER={SERVER};'
    f'DATABASE={DATABASE};'
    f'Trusted_Connection=yes;'
)

def get_db_connection():
    try:
        conn = pyodbc.connect(CONN_STR)
        print('DB connected')
        return conn
    except Exception as e:
        print(f"Error connecting to SQL Server: {e}")
        return None