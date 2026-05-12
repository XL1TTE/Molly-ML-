import uuid
import threading
import asyncio
from enum import Enum
from typing import Dict, Any, Type, Optional, List, Union
from pydantic import BaseModel, Field
from ..domain.interfaces import Dataset, IAlgorithmTrainer, AlgorithmModel
from sklearn.datasets import load_iris, load_wine, load_breast_cancer
import pandas as pd

from sklearn.model_selection import train_test_split

class TrainRequest(BaseModel):
    dataset: Dataset
    params: Dict[str, Any]
    test_size: float = Field(0.0, ge=0.0, le=0.8)

class TaskStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class TaskResult(BaseModel):
    task_id: str
    status: TaskStatus
    result: Optional[Any] = None
    error: Optional[str] = None

class DatasetPreset(BaseModel):
    id: str
    name: str
    description: str

class DatasetService:
    # ... (rest of DatasetService remains the same)
    @staticmethod
    def get_presets() -> List[DatasetPreset]:
        return [
            DatasetPreset(id="iris", name="Iris Flowers", description="Classic dataset with 3 classes of flowers."),
            DatasetPreset(id="wine", name="Wine Recognition", description="Chemical analysis of wines from three different cultivars."),
            DatasetPreset(id="cancer", name="Breast Cancer", description="Diagnostic breast cancer database.")
        ]

    @staticmethod
    def get_dataset(preset_id: str) -> Dataset:
        loader = {
            "iris": load_iris,
            "wine": load_wine,
            "cancer": load_breast_cancer
        }.get(preset_id)

        if not loader:
            raise ValueError("Preset not found")

        data_bundle = loader(as_frame=True)
        df = data_bundle.frame
        target_name = "target_class"
        
        target_col = data_bundle.target.name if hasattr(data_bundle.target, 'name') else 'target'
        df = df.rename(columns={target_col: target_name})

        # Map target numbers to actual class names if available
        if hasattr(data_bundle, 'target_names'):
            class_names = data_bundle.target_names
            df[target_name] = df[target_name].apply(lambda x: class_names[int(x)] if int(x) < len(class_names) else str(x))
        
        for col in df.columns:
            if col != target_name:
                df[col] = pd.cut(df[col], bins=3, labels=["Low", "Medium", "High"]).astype(str)
        
        return Dataset(
            features=[c for c in df.columns if c != target_name],
            target=target_name,
            data=df.to_dict(orient="records")
        )

class AlgorithmService:
    _tasks: Dict[str, TaskResult] = {}

    def __init__(self, trainers: Dict[str, IAlgorithmTrainer]):
        self._trainers = trainers

    def start_training(self, algorithm_name: str, model: AlgorithmModel, request: TrainRequest) -> str:
        trainer = self._trainers.get(algorithm_name)
        if not trainer:
            raise ValueError(f"Trainer for {algorithm_name} not found")
        
        # Immediate validation
        trainer.validate(request.dataset, request.params)
        
        task_id = str(uuid.uuid4())
        self._tasks[task_id] = TaskResult(task_id=task_id, status=TaskStatus.PENDING)
        
        # Run in background
        asyncio.create_task(self._run_task(task_id, algorithm_name, model, request))
        
        return task_id

    async def _run_task(self, task_id: str, algorithm_name: str, model: AlgorithmModel, request: TrainRequest):
        self._tasks[task_id].status = TaskStatus.PROCESSING
        try:
            trainer = self._trainers.get(algorithm_name)
            loop = asyncio.get_event_loop()
            
            # Prepare datasets
            train_dataset = request.dataset
            eval_dataset = request.dataset
            
            if request.test_size > 0:
                train_data, test_data = train_test_split(
                    request.dataset.data, 
                    test_size=request.test_size, 
                    random_state=42
                )
                train_dataset = Dataset(
                    features=request.dataset.features,
                    target=request.dataset.target,
                    data=train_data
                )
                eval_dataset = Dataset(
                    features=request.dataset.features,
                    target=request.dataset.target,
                    data=test_data
                )
            
            # Run the heavy CPU bound task in a thread pool to avoid blocking the event loop
            await loop.run_in_executor(None, model.train, trainer, train_dataset)
            
            if hasattr(model, 'predict'):
                await loop.run_in_executor(None, self._calculate_metrics, model, eval_dataset)
            
            self._tasks[task_id].status = TaskStatus.COMPLETED
            self._tasks[task_id].result = model.model_dump()
        except Exception as e:
            import logging
            logging.getLogger(__name__).error(f"Task {task_id} failed: {e}", exc_info=True)
            self._tasks[task_id].status = TaskStatus.FAILED
            self._tasks[task_id].error = str(e)

    def get_task_status(self, task_id: str) -> Optional[TaskResult]:
        return self._tasks.get(task_id)

    def train(self, algorithm_name: str, model: AlgorithmModel, request: TrainRequest) -> None:
        # Legacy synchronous method, now updated for split
        trainer = self._trainers.get(algorithm_name)
        if not trainer:
            raise ValueError(f"Trainer for {algorithm_name} not found")
        
        trainer.validate(request.dataset, request.params)
        
        train_dataset = request.dataset
        eval_dataset = request.dataset
        
        if request.test_size > 0:
            train_data, test_data = train_test_split(
                request.dataset.data, 
                test_size=request.test_size, 
                random_state=42
            )
            train_dataset = Dataset(
                features=request.dataset.features,
                target=request.dataset.target,
                data=train_data
            )
            eval_dataset = Dataset(
                features=request.dataset.features,
                target=request.dataset.target,
                data=test_data
            )

        model.train(trainer, train_dataset)
        
        if hasattr(model, 'predict'):
            self._calculate_metrics(model, eval_dataset)

    def _calculate_metrics(self, model: AlgorithmModel, dataset: Dataset):
        # ... (rest of _calculate_metrics remains the same)
        try:
            from ..domain.kora import KoraModel, TestAlgorithmModel
            from ..domain.fca import FcaModel
            
            # These algorithms don't produce predictions in a way that makes sense for a confusion matrix
            if isinstance(model, (TestAlgorithmModel, FcaModel)):
                return

            y_true = [str(d[dataset.target]) for d in dataset.data]
            y_pred = []
            
            for d in dataset.data:
                if isinstance(model, KoraModel):
                    feat_vals = [d[f] for f in dataset.features]
                    prediction = model.predict(feat_vals)
                else:
                    prediction = model.predict(d)
                
                y_pred.append(str(prediction) if prediction is not None else "None")
            
            # If all predictions are None, don't show metrics
            if all(p == "None" for p in y_pred):
                return

            labels = sorted(list(set(y_true) | set(y_pred)))
            if "None" in labels: labels.remove("None")
            
            label_to_idx = {l: i for i, l in enumerate(labels)}
            size = len(labels)
            matrix = [[0 for _ in range(size)] for _ in range(size)]
            correct = 0
            
            for true, pred in zip(y_true, y_pred):
                if true == pred:
                    correct += 1
                if true in label_to_idx and pred in label_to_idx:
                    matrix[label_to_idx[true]][label_to_idx[pred]] += 1
            
            from ..domain.interfaces import EvaluationMetrics
            model.metrics = EvaluationMetrics(
                accuracy=correct / len(y_true) if y_true else 0,
                confusion_matrix={
                    "labels": labels,
                    "matrix": matrix
                }
            )
        except Exception as e:
            import logging
            logging.getLogger(__name__).error(f"Failed to calculate metrics: {e}", exc_info=True)
