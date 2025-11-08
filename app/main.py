from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload
from typing import List
from app.database import get_db
from app.models import Cat, Mission, Target
from app.schemas import (
    CatCreate, CatResponse, CatUpdate,
    MissionCreate, MissionResponse, MissionAssign,
    TargetCreate, TargetResponse, TargetUpdate
)

app = FastAPI(title="Cat Agency API", description="API for managing spy cats")


@app.post("/cats", response_model=CatResponse, status_code=status.HTTP_201_CREATED, tags=["cats"])
def create_spy_cat(cat: CatCreate, db: Session = Depends(get_db)):
    """
    Create a new spy cat in the system.
    
    - **name**: Name of the spy cat
    - **experience**: Years of experience (must be non-negative)
    - **breed**: Cat breed (must be a valid breed from TheCatAPI)
    - **salary**: Salary (must be non-negative)
    """
    db_cat = Cat(
        name=cat.name,
        experience=cat.experience,
        breed=cat.breed,
        salary=cat.salary
    )
    
    db_cat.validate_experience()
    db_cat.validate_salary()
    
    db.add(db_cat)
    db.commit()
    db.refresh(db_cat)
    return db_cat


@app.get("/cats", response_model=List[CatResponse], tags=["cats"])
def list_spy_cats(db: Session = Depends(get_db)):
    """
    List all spy cats in the system.
    """
    cats = db.query(Cat).all()
    return cats


@app.get("/cats/{cat_id}", response_model=CatResponse, tags=["cats"])
def get_spy_cat(cat_id: int, db: Session = Depends(get_db)):
    """
    Get a single spy cat by ID.
    """
    cat = db.query(Cat).filter(Cat.id == cat_id).first()
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Spy cat with id {cat_id} not found"
        )
    return cat


@app.patch("/cats/{cat_id}", response_model=CatResponse, tags=["cats"])
def update_spy_cat(cat_id: int, cat_update: CatUpdate, db: Session = Depends(get_db)):
    """
    Update a spy cat's information (currently only salary can be updated).
    """
    db_cat = db.query(Cat).filter(Cat.id == cat_id).first()
    if not db_cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Spy cat with id {cat_id} not found"
        )
    
    db_cat.salary = cat_update.salary
    db_cat.validate_salary()
    
    db.commit()
    db.refresh(db_cat)
    return db_cat


@app.delete("/cats/{cat_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["cats"])
def remove_spy_cat(cat_id: int, db: Session = Depends(get_db)):
    """
    Remove a spy cat from the system.
    """
    db_cat = db.query(Cat).filter(Cat.id == cat_id).first()
    if not db_cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Spy cat with id {cat_id} not found"
        )
    
    db.delete(db_cat)
    db.commit()
    return None


@app.post("/missions", response_model=MissionResponse, status_code=status.HTTP_201_CREATED, tags=["missions"])
def create_mission(mission: MissionCreate, db: Session = Depends(get_db)):
    """
    Create a new mission in the system along with targets in one single request.
    
    - **title**: Title of the mission
    - **description**: Optional description of the mission
    - **assigned_cat_id**: Optional ID of the cat assigned to this mission
    - **completed**: Whether the mission is completed (default: False)
    - **targets**: List of targets for this mission (minimum: 1, maximum: 3)
    """
    if mission.assigned_cat_id is not None:
        cat = db.query(Cat).filter(Cat.id == mission.assigned_cat_id).first()
        if not cat:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cat with id {mission.assigned_cat_id} not found"
            )
                
        active_mission = db.query(Mission).filter(
            Mission.assigned_cat_id == mission.assigned_cat_id,
            Mission.completed == False
        ).first()
        
        if active_mission:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cat with id {mission.assigned_cat_id} already has an active mission (mission id: {active_mission.id}). A cat can only have one mission at a time."
            )
    
    db_mission = Mission(
        title=mission.title,
        description=mission.description,
        assigned_cat_id=mission.assigned_cat_id,
        completed=mission.completed
    )
    
    db.add(db_mission)
    db.flush()
    
    target_names = set()
    for target_data in mission.targets:
        if target_data.name in target_names:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Duplicate target name '{target_data.name}' in the same mission"
            )
        target_names.add(target_data.name)
        
        db_target = Target(
            mission_id=db_mission.id,
            name=target_data.name,
            country=target_data.country,
            notes=target_data.notes,
            completed=target_data.completed
        )
        db.add(db_target)
    
    db.commit()
    db.refresh(db_mission)
    _ = db_mission.targets
    return db_mission


@app.get("/missions", response_model=List[MissionResponse], tags=["missions"])
def list_missions(db: Session = Depends(get_db)):
    """
    List all missions in the system.
    """
    missions = db.query(Mission).options(selectinload(Mission.targets)).all()
    return missions


@app.get("/missions/{mission_id}", response_model=MissionResponse, tags=["missions"])
def get_mission(mission_id: int, db: Session = Depends(get_db)):
    """
    Get a single mission by ID.
    """
    mission = db.query(Mission).options(selectinload(Mission.targets)).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    return mission


@app.delete("/missions/{mission_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["missions"])
def delete_mission(mission_id: int, db: Session = Depends(get_db)):
    """
    Delete a mission from the system.
    A mission cannot be deleted if it is already assigned to a cat.
    """
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    
    if not mission.can_be_deleted():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete mission {mission_id}: mission is assigned to a cat"
        )
    
    db.delete(mission)
    db.commit()
    return None


@app.patch("/missions/{mission_id}/assign", response_model=MissionResponse, tags=["missions"])
def assign_cat_to_mission(mission_id: int, assignment: MissionAssign, db: Session = Depends(get_db)):
    """
    Assign a cat to a mission.
    A cat can only have one active (non-completed) mission at a time.
    """
    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    if not mission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Mission with id {mission_id} not found"
        )
    
    cat = db.query(Cat).filter(Cat.id == assignment.assigned_cat_id).first()
    if not cat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cat with id {assignment.assigned_cat_id} not found"
        )
    
    active_mission = db.query(Mission).filter(
        Mission.assigned_cat_id == assignment.assigned_cat_id,
        Mission.completed == False,
        Mission.id != mission_id
    ).first()
    
    if active_mission:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cat with id {assignment.assigned_cat_id} already has an active mission (mission id: {active_mission.id}). A cat can only have one mission at a time."
        )
    
    mission.assigned_cat_id = assignment.assigned_cat_id
    db.commit()
    db.refresh(mission)
    return mission


# Target Endpoints
@app.patch("/targets/{target_id}", response_model=TargetResponse, tags=["targets"])
def update_target(target_id: int, target_update: TargetUpdate, db: Session = Depends(get_db)):
    """
    Update a mission target.
    - Ability to mark it as completed
    - Ability to update Notes (notes cannot be updated if either the target or the mission is completed)
    """
    target = db.query(Target).options(
        joinedload(Target.mission).selectinload(Mission.targets)
    ).filter(Target.id == target_id).first()
    if not target:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target with id {target_id} not found"
        )
    
    if target_update.notes is not None:
        try:
            target.update_notes(target_update.notes)
        except ValueError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(e)
            )
    
    if target_update.completed is not None:
        if target_update.completed:
            target.mark_completed()
        else:
            target.completed = False
            if target.mission.completed:
                target.mission.completed = False
    
    mission_auto_completed = target.mission.check_and_mark_completed()
    
    db.commit()
    db.refresh(target)
    
    if mission_auto_completed:
        db.refresh(target.mission)
    
    return target
