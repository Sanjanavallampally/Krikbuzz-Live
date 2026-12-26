from sqlalchemy import Column, Integer,String,ForeignKey
from backend.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, default="fan")

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    predicted_runs = Column(Integer, nullable=False)
    actual_runs = Column(Integer, nullable=True)
    points = Column(Integer, default=0)
class ChatMessage(Base):
    __tablename__="chat_messages"
    id =Column(Integer,primary_key=True, index=True)
    user_id = Column(Integer,ForeignKey("users.id"),nullable= False)
    message = Column(String,nullable=False)
    status = Column(String,default="approved")