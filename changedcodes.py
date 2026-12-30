""""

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


    -----------------------------------------------------------------------------------------------------------------------

    @app.get("/protected")
    def protected_route(token: str = Depends(oauth2_scheme)):

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    return {
        "message": "You accessed a protected route",
        "user_id": payload["sub"]
    }


    """