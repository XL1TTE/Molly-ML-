from abc import ABC, abstractmethod
from typing import Any, Dict, List, TypeVar, Generic, Optional
from pydantic import BaseModel, Field

T = TypeVar("T")

class Dataset(BaseModel):
    features: List[str] = Field(..., description="List of feature names in the dataset", min_length=1)
    target: str = Field(..., description="Name of the target/class column")
    data: List[Dict[str, Any]] = Field(..., description="The actual data samples as list of dictionaries", min_length=1)

class EvaluationMetrics(BaseModel):
    accuracy: float = Field(..., description="Overall accuracy of the model on the provided data")
    confusion_matrix: Dict[str, Any] = Field(..., description="Confusion matrix as labels and matrix")

class AlgorithmModel(ABC, BaseModel):
    metrics: Optional[EvaluationMetrics] = Field(None, description="Evaluation metrics for the model")

    @abstractmethod
    def train(self, trainer: "IAlgorithmTrainer", dataset: Dataset) -> None:
        pass

    def predict(self, features: Any) -> Any:
        """Predict the class for a given set of features. Not all algorithms support this."""
        return None

class IAlgorithmTrainer(ABC, Generic[T]):
    @abstractmethod
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        """Validate if the dataset is suitable for this algorithm. Raises ValueError if not."""
        pass

    @abstractmethod
    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> T:
        pass
