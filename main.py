from fastapi import FastAPI,Depends,HTTPException,Request,Response
from schemas import Usercreate, Usercreated,UserUpdate,UserLogin
from sqlalchemy.orm import Session
from database import SessioLocal,Base,engine
from models import User
from jose import JWTError,jwt
from datetime import datetime,timedelta
import time
from security import hash_password,verify_password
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

    return {
        "message" : "Login successful",
        "username" : db_user.name,
        "phone" : db_user.phone,
        "gmail" : db_user.gmail,
        "major" : db_user.major
    }