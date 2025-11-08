from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, UniqueConstraint, TIMESTAMP, func, Text
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base
from app.database import Base
from app.utils import is_valid_breed


class Cat(Base):
    __tablename__ = "cats"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    experience = Column(Integer, nullable=False)
    breed = Column(String, nullable=False)
    salary = Column(Integer, nullable=False)

    missions = relationship("Mission", back_populates="assigned_cat")

    def validate_breed(self):
        if not is_valid_breed(self.breed):
            raise ValueError("Invalid breed")
        
    def validate_experience(self):
        if self.experience < 0:
            raise ValueError("Experience cannot be negative")
        
    def validate_salary(self):
        if self.salary < 0:
            raise ValueError("Salary cannot be negative")


class Mission(Base):
    __tablename__ = "missions"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    assigned_cat_id = Column(Integer, ForeignKey("cats.id", ondelete="SET NULL"), nullable=True)
    completed = Column(Boolean, nullable=False, default=False)


    assigned_cat = relationship("Cat", back_populates="missions")
    targets = relationship("Target", back_populates="mission", cascade="all, delete-orphan", passive_deletes=True)

    def can_be_deleted(self) -> bool:
        """Application-level check before deleting."""
        return self.assigned_cat_id is None
    
    def check_and_mark_completed(self):
        """Check if all targets are completed and mark mission as completed if so."""
        if not self.targets:
            return False
        
        all_completed = all(target.completed for target in self.targets)
        if all_completed and not self.completed:
            self.completed = True
            return True
        return False


class Target(Base):
    __tablename__ = "targets"
    __table_args__ = (UniqueConstraint("mission_id", "name", name="uq_target_name_per_mission"),)

    id = Column(Integer, primary_key=True)
    mission_id = Column(Integer, ForeignKey("missions.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)
    country = Column(String, nullable=False)
    notes = Column(Text, nullable=True)
    completed = Column(Boolean, nullable=False, default=False)


    mission = relationship("Mission", back_populates="targets")

    def mark_completed(self):
        self.completed = True

    def update_notes(self, new_notes: str):
        # application-level guard: do not allow if target or mission is completed
        if self.completed:
            raise ValueError("Target is already completed; notes cannot be updated.")
        if getattr(self.mission, "completed", False):
            raise ValueError("Mission is already completed; notes cannot be updated.")
        self.notes = new_notes
