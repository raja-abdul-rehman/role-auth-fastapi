from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from database import get_connection
import auth

app = FastAPI()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Authenticate user with raw psycopg2
def authenticate_user(username: str, password: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT username, password, role FROM users WHERE username = %s",
        (username,)
    )
    result = cur.fetchone()

    cur.close()
    conn.close()

    if result:
        db_username, db_password, db_role = result
        if auth.verify_password(password, db_password):
            return {"username": db_username, "role": db_role}
    return None

# Dependency to get current user from token
def get_current_user(token: str = Depends(oauth2_scheme)):
    payload = auth.decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    return payload

# Dependency to check admin role
def admin_required(user=Depends(get_current_user)):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    return user

@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = auth.create_access_token({"sub": user["username"], "role": user["role"]})
    return {"access_token": token, "token_type": "bearer"}

@app.get("/admin")
def read_admin_data(user=Depends(admin_required)):
    return {"message": f"Hello Admin {user['sub']}"}
