from fastapi import FastAPI,Depends,HTTPException,Request,Response
from fastapi import APIRouter
from schemas import Usercreate, Usercreated,UserUpdate,UserLogin
from sqlalchemy.orm import Session
from database import SessioLocal,Base,engine
from models import User
# from jose import JWTError,jwt
from datetime import datetime,timedelta
import time
from security import hash_password,verify_password
from auth import create_access_token, verify_access_token,oauth2_scheme
Base.metadata.create_all(bind = engine)

app = FastAPI()


# Dependency for DB session
def get_db():
    db = SessioLocal()
    try:
        yield db
    finally:
        db.close()

@app.middleware("http")
async def API_Hit_duration(request:Request,call_next):
    path = request.url
    start_time = time.time()
    response = await call_next(request)
    end_time = time.time()
    process_time = end_time - start_time
    print("Execution time: ",process_time)
    print("path:",path)

    return response

def get_current_user(
    token: str = Depends(oauth2_scheme),db: Session = Depends(get_db)):

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,detail="Invalid or expired token",headers={"WWW-Authenticate": "Bearer"})

    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(status_code=401,detail="Invalid token")

    db_user = db.query(User).filter(User.id == int(user_id)).first()

    if db_user is None:
        raise HTTPException(status_code=401,detail="User not found")

    return db_user

 

def get_current_admin(current_user:User=Depends(get_current_user)):
    if current_user.role!="admin":
        raise HTTPException(status_code=403,detail="Admin access required!")

    return current_user

def require_role(*roles: str):

    def role_checker(current_user: User = Depends(get_current_user)
    ):
        if current_user.role not in roles:
            raise HTTPException(status_code=403,detail="Access denied")

        return current_user

    return role_checker

admin_router = APIRouter(prefix="/admin", tags=["Admin"],dependencies=[Depends(require_role("admin"))])

def get_method():
    print("get request checked")

def post_method():
    print("post method checked")    

# / endpoint -> get (home page)
@app.get("/",dependencies=[Depends(get_method)])
def index_page():
    return {"message" : "Welcome to Login page" , "status" : "Server is running_200_ok","methods" : "GET,POST,PUT,PATCH,DELETE methods"}

# /create endpoint -> post  (create a new user on db)
@app.post("/create",dependencies=[Depends(post_method)],response_model=Usercreated)
def Create_user(user:Usercreate , db: Session = Depends(get_db)):
    user_data = user.model_dump()
    user_data = user.model_dump(exclude={"confirm_password"}) #removes the conform password from dict,coz we got form sqlalchemy but not in db
    user_data["password"] = hash_password(user_data["password"])
    db_user = User(**user_data)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)

    return db_user


# /updt/{__} endpoint -> put  (updating or changing user data)
@app.put("/updt/{user_id}",response_model=Usercreated)
def update_user(user_id:int,updated:Usercreate,db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="user id not found --or-- user doesn't exist.")
    for key,val in updated.model_dump().items():
        setattr(user,key,val)
    db.commit()
    db.refresh(user)
    return user  


# Update user API by any required field -> patch
@app.patch("/updt/some/{id}")
def update_user(id: int, user_data: UserUpdate, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    update_data = user_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return {
        "message": "User updated successfully",
        "user": user
    }

# /users endpoint -> get (get all user data)
@app.get("/users",dependencies=[Depends(get_method)],response_model=list[Usercreated])
def get_all_user(db:Session = Depends(get_db)):
    return db.query(User).all()


# /user/{__} endpoint -> get (getting particular user data)
@app.get("/user/{user_id}",response_model=Usercreated)
def get_user(user_id: int , db : Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="user id not found --or-- user doesn't exist.")
    else:
        return user



# /del/{__} endpoint -> delete (deleting user data)
@app.delete("/del/{user_id}")
def del_user(user_id:int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="user id not found --or-- user doesn't exist.")
    db.delete(user)
    db.commit()
    return {"message" : "User data deleted successfully."}

@app.post("/login")
def login(user:UserLogin,db:Session = Depends(get_db)):
    db_user = db.query(User).filter(User.gmail == user.gmail).first()

    if not db_user:
        raise HTTPException(status_code=404,detail="Invalid email or password")

    if not verify_password(user.password,db_user.password):
        raise HTTPException(status_code=401,detail="Invalid email or password")

    access_token = create_access_token(data={"sub":str(db_user.id),"role" : db_user.role})

    return {
        "message" : "Login successful",
        "access token" : access_token,
        "token type" : "bearer",
        "username" : db_user.name,
        "phone" : db_user.phone,
        "gmail" : db_user.gmail,
        "major" : db_user.major
    }


@app.get("/generate-token")
def generate_token():

    token = create_access_token(
        data={"sub": "1"}
    )

    return {"access_token": token}    


@app.get("/verify-token")
def verify_token():

    token = create_access_token(
        data={"sub": "1"}
    )

    result = verify_access_token(token)

    return result


@app.get("/protected")
def protected_route(
    current_user: User = Depends(get_current_user)
):

    return {
        "message": "Welcome!",
        "username": current_user.name,
        "gmail": current_user.gmail,
        "major": current_user.major
    }

@app.get("/admin")
def admin_dashboard(admin: User = Depends(get_current_admin)):
    return {
            "message" : "Welcome Admin!",
            "name" : admin.name,
            "role" : admin.role
         }

@app.get("/manager")
def manager_dashboard(user: User = Depends(require_role("manager"))):
    return {"message": "Welcome Manager!"}


@app.get("/user")
def user_dashboard(user: User = Depends(require_role("user"))):
    return {"message": "Welcome User!"}


# @app.get("/dashboard")
# def dashboard(user: User = Depends(require_role("admin", "manager"))):
#     return {
#         "message": "Welcome to dashboard",
#         "role": user.role
#     }

@admin_router.get("/dashboard")
def admin_dashboard():
    return {
        "message" : "welcome Admin"
    }

app.include_router(admin_router)
