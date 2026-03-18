from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from typing import List

from models.module import ModuleModel, ModuleCreate, ModuleUpdate, Module, ModuleWithDetails
from models.course import CourseModel
from services.auth import get_current_student, get_current_instructor

router = APIRouter(prefix="/modules", tags=["modules"])
security = HTTPBearer()

@router.post("/", response_model=dict)
async def create_module(
    module_data: ModuleCreate,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if course exists and belongs to current instructor
    course = CourseModel.get_course_by_id(module_data.CourseID)
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to add modules to this course"
        )
    
    # Auto-assign module order if not provided
    if module_data.ModuleOrder == 0:
        module_data.ModuleOrder = ModuleModel.get_next_module_order(module_data.CourseID)
    
    module_id = ModuleModel.create_module(module_data)
    if module_id == 0:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create module"
        )
    
    return {"message": "Module created successfully", "module_id": module_id}

@router.get("/course/{course_id}", response_model=List[ModuleWithDetails])
async def get_modules_by_course(course_id: int):
    # Anyone can view modules for a course
    modules = ModuleModel.get_modules_with_details(course_id)
    return modules

@router.get("/{module_id}", response_model=Module)
async def get_module_by_id(module_id: int):
    module = ModuleModel.get_module_by_id(module_id)
    if not module:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )
    return module

@router.put("/{module_id}", response_model=dict)
async def update_module(
    module_id: int,
    module_data: ModuleUpdate,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if module exists and belongs to current instructor
    module = ModuleModel.get_module_by_id(module_id)
    if not module:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )
    
    # Check if course belongs to current instructor
    course = CourseModel.get_course_by_id(module.CourseID)
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this module"
        )
    
    success = ModuleModel.update_module(module_id, module_data)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update module"
        )
    
    return {"message": "Module updated successfully"}

@router.delete("/{module_id}", response_model=dict)
async def delete_module(
    module_id: int,
    current_user: dict = Depends(get_current_instructor)
):
    # Check if module exists and belongs to current instructor
    module = ModuleModel.get_module_by_id(module_id)
    if not module:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Module not found"
        )
    
    # Check if course belongs to current instructor
    course = CourseModel.get_course_by_id(module.CourseID)
    if current_user["InstructorID"] != course.InstructorID:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this module"
        )
    
    success = ModuleModel.delete_module(module_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete module"
        )
    
    return {"message": "Module deleted successfully"}
