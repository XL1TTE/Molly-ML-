from typing import List, Dict, Any, Set
from pydantic import BaseModel, Field
from .interfaces import AlgorithmModel, IAlgorithmTrainer, Dataset

class FormalConcept(BaseModel):
    id: str = Field(..., description="Unique identifier for the concept (e.g., hash of extent)")
    extent: List[int] = Field(..., description="Indices of objects belonging to this concept")
    intent: List[str] = Field(..., description="Set of attributes common to all objects in the extent")
    parents: List[str] = Field(default_factory=list, description="IDs of direct super-concepts in the Hasse diagram")

class FcaModel(AlgorithmModel):
    concepts: List[FormalConcept] = Field([], description="The complete set of formal concepts derived from the context")

    def train(self, trainer: IAlgorithmTrainer, dataset: Dataset) -> None:
        result = trainer.execute(dataset, {})
        self.concepts = result["concepts"]
