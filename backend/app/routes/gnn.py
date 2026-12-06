
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.services.knowledge_graph.graph_builder import build_skill_graph
from app.services.knowledge_graph.gnn_inference import load_gnn_inference


router = APIRouter(
    prefix="/api/gnn",
    tags=["Experimental GNN"]
)


def get_inference_engine(db: Session):
    """
    Load GNN inference using the current database-backed graph.
    """

    try:
        graph = build_skill_graph(db=db)

        return load_gnn_inference(graph=graph)

    except (FileNotFoundError, ValueError, RuntimeError, KeyError) as error:
        raise HTTPException(
            status_code=503,
            detail=f"GNN model is currently unavailable: {error}"
        )


@router.get("/model-info")
def get_gnn_model_info(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    engine = get_inference_engine(db)
    return engine.get_model_information()


@router.get("/score")
def score_skill_career(
    skill_name: str = Query(..., min_length=1),
    career_role: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    engine = get_inference_engine(db)

    try:
        return engine.score_skill_career(
            skill_name=skill_name,
            career_role=career_role
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/skills/{career_role}")
def score_skills_for_career(
    career_role: str,
    skill_names: list[str] = Query(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    engine = get_inference_engine(db)

    try:
        return engine.score_skills_for_career(
            skill_names=skill_names,
            career_role=career_role
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
