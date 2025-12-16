import os
from os import getenv
from dotenv import load_dotenv

if not os.environ.get("ENV"):
    load_dotenv('.env', override=True)

class Config(object):
    try: 
        DATABASE_URL = getenv("DATABASE_URL")
        DATABASE_NAME = getenv("DATABASE_NAME", 'default_db')
        ADMIN_EMAIL = getenv('ADMIN_EMAIL', 'admin')
        ADMIN_PASS = getenv('ADMIN_PASS', 'admin')
    except:
        print("CORE : Essential Configs are missing")
        exit(1)

    SECRET_KEY = getenv('SECRET_KEY', 'hellouser')