from typing import List, Dict, Any, Set
from pydantic import BaseModel, Field
from .interfaces import AlgorithmModel, IAlgorithmTrainer, Dataset

class CoveringRule(BaseModel):
    features: List[str] = Field(..., description="Subset of features used in this covering rule")
    values: Dict[str, Any] = Field(..., description="Specific values for the selected features")
    target_class: Any = Field(..., description="The class this rule covers")
    coverage: int = Field(..., description="Number of samples covered by this rule", ge=0)

class CoveringSetsModel(AlgorithmModel):
    rules: List[CoveringRule] = Field(default_factory=list, description="Set of rules that cover the entire dataset")
    classes: List[Any] = Field(default_factory=list, description="Unique classes in the dataset")

    def train(self, trainer: IAlgorithmTrainer, dataset: Dataset) -> None:
        result = trainer.execute(dataset, {})
        self.rules = result["rules"]
        self.classes = result["classes"]

    def predict(self, features: Dict[str, Any]) -> Any:
        votes = {cls: 0 for cls in self.classes}
        for rule in self.rules:
            matches = True
            for feat, val in rule.values.items():
                if features.get(feat) != val:
                    matches = False
                    break
            if matches:
                votes[rule.target_class] += 1
        return max(votes, key=votes.get)
