from fastapi import APIRouter, Depends, HTTPException
from typing import List
from ..application.services import AlgorithmService, TrainRequest, DatasetService, DatasetPreset, TaskResult
from ..domain.interfaces import Dataset
from ..domain.kora import KoraModel, TestAlgorithmModel
from ..domain.lad import LadModel
from ..domain.covering import CoveringSetsModel
from ..domain.tree import DecisionTreeModel
from ..domain.fca import FcaModel
from ..infrastructure.algorithms.kora_trainer import KoraTrainer, TestAlgorithmTrainer
from ..infrastructure.algorithms.lad_trainer import LadTrainer
from ..infrastructure.algorithms.covering_trainer import CoveringSetsTrainer
from ..infrastructure.algorithms.tree_trainer import TreeTrainer
from ..infrastructure.algorithms.fca_trainer import FcaTrainer

router = APIRouter(prefix="/algorithms", tags=["Algorithms"])
dataset_router = APIRouter(prefix="/datasets", tags=["Datasets"])

@dataset_router.get("/presets", response_model=List[DatasetPreset])
async def get_presets():
    return DatasetService.get_presets()

@dataset_router.get("/presets/{preset_id}", response_model=Dataset)
async def get_preset_dataset(preset_id: str):
    try:
        return DatasetService.get_dataset(preset_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

def get_service():
    trainers = {
        "kora": KoraTrainer(),
        "test": TestAlgorithmTrainer(),
        "lad": LadTrainer(),
        "covering": CoveringSetsTrainer(),
        "id3": TreeTrainer(),
        "fca": FcaTrainer()
    }
    return AlgorithmService(trainers)

@router.get("/tasks/{task_id}", response_model=TaskResult)
async def get_task_status(task_id: str, service: AlgorithmService = Depends(get_service)):
    status = service.get_task_status(task_id)
    if not status:
        raise HTTPException(status_code=404, detail="Task not found")
    return status

@router.post("/kora/train", response_model=TaskResult)
async def train_kora(request: TrainRequest, service: AlgorithmService = Depends(get_service)):
    try:
        task_id = service.start_training("kora", KoraModel(), request)
        return service.get_task_status(task_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/test/train", response_model=TaskResult)
async def train_test(request: TrainRequest, service: AlgorithmService = Depends(get_service)):
    try:
        task_id = service.start_training("test", TestAlgorithmModel(), request)
        return service.get_task_status(task_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/lad/train", response_model=TaskResult)
async def train_lad(request: TrainRequest, service: AlgorithmService = Depends(get_service)):
    try:
        task_id = service.start_training("lad", LadModel(), request)
        return service.get_task_status(task_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/covering/train", response_model=TaskResult)
async def train_covering(request: TrainRequest, service: AlgorithmService = Depends(get_service)):
    try:
        task_id = service.start_training("covering", CoveringSetsModel(), request)
        return service.get_task_status(task_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/id3/train", response_model=TaskResult)
async def train_tree(request: TrainRequest, service: AlgorithmService = Depends(get_service)):
    try:
        task_id = service.start_training("id3", DecisionTreeModel(), request)
        return service.get_task_status(task_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/fca/train", response_model=TaskResult)
async def train_fca(request: TrainRequest, service: AlgorithmService = Depends(get_service)):
    try:
        task_id = service.start_training("fca", FcaModel(), request)
        return service.get_task_status(task_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
