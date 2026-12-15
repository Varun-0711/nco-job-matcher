"""
FastAPI backend for NCO job matching system
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
import os
from models.search_index import build_matcher
import csv
from datetime import datetime

# ... imports ...


# Initialize FastAPI app
app = FastAPI(title="NCO Job Matching API", version="1.0.0")

# Global variables
semantic_matcher = None

# Request/Response models
class JobQueryRequest(BaseModel):
    query: str
    language: Optional[str] = "en"

class JobMatch(BaseModel):
    nco_code: str
    job_title: str
    description: str
    similarity_score: float
    rank: int
    source: str

class JobMatchResponse(BaseModel):
    matches: List[JobMatch]
    query: str
class CensusData(BaseModel):
    # Personal
    name: str
    relationship_to_head: str
    sex: str
    dob_age: str
    marital_status: str
    
    # Social
    religion: str
    caste_status: str
    disability_status: str
    mother_tongue: str
    other_languages: str
    
    # Educational
    literacy_status: str
    highest_qualification: str
    school_attendance: str
    
    # Economic
    work_status: str
    occupation_title: str
    nco_code: str  # From Job Matcher
    industry: str
    employment_nature: str
    work_place: str
    monthly_income: int  # Added salary field
    
    # Migration
    place_of_birth: str
    last_residence: str
    duration_of_stay: str
    migration_reason: str
    
    # Household
    total_members: int
    household_type: str
    head_of_household: str
    ownership_status: str
    
    # Housing
    house_type: str
    num_rooms: int
    materials: str
    construction_year: str
    
    # Amenities
    drinking_water_source: str
    electricity_avail: str
    toilet_facility: str
    drainage_system: str
    cooking_fuel: str
    bathroom_avail: str
    
    # Assets
    assets_owned: List[str]  # Checkbox values associated
    
    # Fertility/Mortality
    children_born: int
    surviving_children: int
    deaths_in_household: int


# Explicit CSV Column Order to ensure consistency
CSV_FIELDNAMES = [
    "name", "relationship_to_head", "sex", "dob_age", "marital_status",
    "religion", "caste_status", "disability_status", "mother_tongue", "other_languages",
    "literacy_status", "highest_qualification", "school_attendance",
    "work_status", "occupation_title", "nco_code", "industry", "employment_nature", "work_place", "monthly_income",
    "place_of_birth", "last_residence", "duration_of_stay", "migration_reason",
    "total_members", "household_type", "head_of_household", "ownership_status",
    "house_type", "num_rooms", "materials", "construction_year",
    "drinking_water_source", "electricity_avail", "toilet_facility", "drainage_system", "cooking_fuel", "bathroom_avail",
    "assets_owned",
    "children_born", "surviving_children", "deaths_in_household"
]



@app.on_event("startup")
async def startup_event():
    """Initialize the semantic matcher and load data"""
    global semantic_matcher

    print("Starting NCO Job Matching API...")

    semantic_matcher = build_matcher()
    print("Hybrid search ready")


@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "NCO Job Matching API", "status": "running"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "semantic_matcher_loaded": semantic_matcher is not None
    }


@app.post("/search", response_model=JobMatchResponse)
async def search_jobs(request: JobQueryRequest):
    """Search for matching NCO jobs"""
    if not semantic_matcher:
        raise HTTPException(status_code=500, detail="Semantic matcher not initialized")

    try:
        # Search for similar jobs
        results = semantic_matcher.search_similar_jobs(request.query, top_k=5)

        # Convert to response format
        matches = []
        for result in results:
            matches.append(JobMatch(
                nco_code=result.get('nco_code', ''),
                job_title=result.get('job_title', ''),
                description=result.get('description', ''),
                similarity_score=result.get('similarity_score', 0.0),
                rank=result.get('rank', 0),
                source=result.get('source', 'unknown')
            ))

        return JobMatchResponse(matches=matches, query=request.query)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")


@app.post("/feedback")
async def record_feedback(query: str, selected_job_idx: int):
    """Record user feedback for model improvement"""
    if not semantic_matcher:
        raise HTTPException(status_code=500, detail="Semantic matcher not initialized")

    try:
        semantic_matcher.fine_tune_with_feedback(query, selected_job_idx)
        return {"message": "Feedback recorded successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Feedback error: {str(e)}")


@app.post("/submit_census")
async def submit_census(data: CensusData):
    """Save census data to CSV"""
    file_exists = os.path.exists("data/census_data.csv")
    
    try:
        # Convert to dict and flatten list fields
        row_data = data.dict()
        row_data['assets_owned'] = ", ".join(row_data['assets_owned'])

        
        
        with open("data/census_data.csv", "a", newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
            
            if not file_exists:
                writer.writeheader()
            
            writer.writerow(row_data)
            
        return {"message": "Census data saved successfully"}
        
    except PermissionError:
        raise HTTPException(
            status_code=500, 
            detail="Permission denied: 'data/census_data.csv' is open in another program. Please close it and try again."
        )
    except Exception as e:
        print(f"Error saving census data: {e}")
        raise HTTPException(status_code=500, detail=f"Error saving data: {str(e)}")


@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    if not semantic_matcher:
        return {"error": "Semantic matcher not initialized"}

    return {
        "total_jobs": len(semantic_matcher.job_data),
        "model_name": os.path.basename(semantic_matcher.model_name),
        "model_loaded": semantic_matcher.model is not None,
        "search_mode": "hybrid + cross-encoder",
        "embeddings_created": semantic_matcher.embeddings is not None
    }


if __name__ == "__main__":
    import uvicorn
    from local_config import HOST, API_PORT
    uvicorn.run(app, host=HOST, port=API_PORT)
