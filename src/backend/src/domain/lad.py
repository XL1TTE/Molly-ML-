from typing import List, Dict, Any
from pydantic import BaseModel, Field
from .interfaces import AlgorithmModel, IAlgorithmTrainer, Dataset

class LogicalPattern(BaseModel):
    conditions: Dict[str, Any] = Field(..., description="Mapping of feature names to their required values for this rule")
    target_class: Any = Field(..., description="The class identified by these conditions")
    pos_coverage: int = Field(..., description="Number of positive examples covered by this rule", ge=0)
    neg_coverage: int = Field(..., description="Number of negative examples covered (should be 0 for pure LAD)", ge=0)

class LadModel(AlgorithmModel):
    patterns: List[LogicalPattern] = Field(default_factory=list, description="Extracted logical patterns/rules")
    classes: List[Any] = Field(default_factory=list, description="Unique classes in the dataset")

    def train(self, trainer: IAlgorithmTrainer, dataset: Dataset) -> None:
        result = trainer.execute(dataset, {})
        self.patterns = result["patterns"]
        self.classes = result["classes"]

    def predict(self, features: Dict[str, Any]) -> Any:
        votes = {cls: 0 for cls in self.classes}
        for pattern in self.patterns:
            matches = True
            for feat, val in pattern.conditions.items():
                if features.get(feat) != val:
                    matches = False
                    break
            if matches:
                votes[pattern.target_class] += 1
        return max(votes, key=votes.get)
