import os 
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.environ["COSMOS_API_BASE_URL"]
AUTH0_DOMAIN = os.environ["VITE_AUTH0_DOMAIN"]
AUTH0_AUDIENCE = os.environ["AUTH0_AUDIENCE"]
AUTH0_CLIENT_ID = os.environ["VITE_AUTH0_CLIENT_ID"]