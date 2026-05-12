from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from .interfaces import AlgorithmModel, IAlgorithmTrainer, Dataset

class CharacteristicPattern(BaseModel):
    feature_indices: List[int] = Field(..., description="Indices of the features forming the pattern")
    values: List[Any] = Field(..., description="The specific values of the features in this pattern")
    target_class: Any = Field(..., description="The class this pattern identifies")
    coverage: int = Field(..., description="Number of positive samples covered by this pattern", ge=0)

class KoraModel(AlgorithmModel):
    patterns: List[CharacteristicPattern] = Field(default_factory=list, description="The set of characteristic patterns found")
    classes: List[Any] = Field(default_factory=list, description="Unique classes present in the dataset")

    def train(self, trainer: IAlgorithmTrainer, dataset: Dataset) -> None:
        result = trainer.execute(dataset, {})
        self.patterns = result["patterns"]
        self.classes = result["classes"]

    def predict(self, features: List[Any]) -> Any:
        votes = {cls: 0 for cls in self.classes}
        for pattern in self.patterns:
            matches = True
            for i, idx in enumerate(pattern.feature_indices):
                if features[idx] != pattern.values[i]:
                    matches = False
                    break
            if matches:
                votes[pattern.target_class] += 1
        return max(votes, key=votes.get)

class TestAlgorithmModel(AlgorithmModel):
    feature_weights: Dict[str, float] = Field(default_factory=dict, description="Importance weights for each feature based on dead-end tests")

    def train(self, trainer: IAlgorithmTrainer, dataset: Dataset) -> None:
        result = trainer.execute(dataset, {})
        self.feature_weights = result["weights"]
