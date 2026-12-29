from fastapi import FastAPI,Depends,HTTPException,status
from schemas import Usercreate, Usercreated,Namechange,Phonechange,Gmailchange,Majorchange
from sqlalchemy.orm import Session
from database import SessioLocal , Base, engine
from models import User
from jose import JWTError,jwt
from datetime import datetime,timedelta
Base.metadata.create_all(bind = engine)

app = FastAPI()

# Dependency for DB session
def get_db():
    db = SessioLocal()
    try:
        yield db
    finally:
        db.close()


# / endpoint -> get (home page)
@app.get("/")
def index_page():
    return {"message" : "Welcome to Login page" , "status" : "Server is running_200_ok","methods" : "GET,POST,PUT,DELETE methods"}

# /create endpoint -> post  (create a new user on db)
@app.post("/create",response_model=Usercreated)
def Create_user(user:Usercreate , db: Session = Depends(get_db)):
    db_user = User(**user.model_dump())
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# @app.put("/users/{user_id}")
# def update_user(user_id: int, user_data: UserUpdate, db: Session = Depends(get_db)):

#     user = db.query(User).filter(User.user_id == user_id).first()

#     if not user:
#         raise HTTPException(status_code=404, detail="User not found")

#     update_data = user_data.model_dump(exclude_unset=True)

#     for key, value in update_data.items():
#         setattr(user, key, value)

#     db.commit()
#     db.refresh(user)

#     return {
#         "message": "User updated successfully",
#         "user": user
#     }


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

# /updt/name/{__} endpoint -> put update name only
@app.put("/updt/name/{user_id}",response_model=Usercreated)
def updt_name(user_id:int,name:Namechange,db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="User not found.")
    user.name = name.name
    db.commit()
    db.refresh(user)
    return user

# change phone number
@app.put("/updt/ph/{user_id}",response_model=Usercreated)
def updt_ph(user_id:int,phone:Phonechange,db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="User not found.")
    user.phone = phone.phone
    db.commit()
    db.refresh(user)
    return user

# chnage mail
@app.put("/updt/mail/{user_id}",response_model=Usercreated)
def updt_name(user_id:int,gmail:Gmailchange,db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="User not found.")
    user.gmail = gmail.gmail
    db.commit()
    db.refresh(user)
    return user

# changing major
@app.put("/updt/major/{user_id}",response_model=Usercreated)
def updt_major(user_id:int,major:Majorchange,db:Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404,detail="User not found.")
    user.major = major.major
    db.commit()
    db.refresh(user)
    return user


# /users endpoint -> get (get all user data)
@app.get("/users",response_model=list[Usercreated])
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

