from sqlalchemy import Column, Integer, String, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.models.base import Base

class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    description = Column(String)
    
    topics = relationship("Topic", back_populates="subject")

class Topic(Base):
    __tablename__ = "topics"

    id = Column(Integer, primary_key=True, index=True)
    subject_id = Column(Integer, ForeignKey("subjects.id"), nullable=False)
    name = Column(String, nullable=False)
    unit = Column(String, nullable=False)
    order_index = Column(Integer, nullable=False)
    prerequisite_topic_id = Column(Integer, ForeignKey("topics.id"), nullable=True)

    subject = relationship("Subject", back_populates="topics")
    questions = relationship("Question", back_populates="topic")

class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    text = Column(String, nullable=False)
    options = Column(JSON, nullable=False) # List of strings
    correct_answer = Column(String, nullable=False)
    difficulty = Column(String, nullable=False) # easy, medium, hard
    is_verified = Column(Boolean, default=False, nullable=False)

    topic = relationship("Topic", back_populates="questions")
