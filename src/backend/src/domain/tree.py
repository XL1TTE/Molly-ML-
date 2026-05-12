from typing import List, Dict, Any, Optional, Union
from pydantic import BaseModel, Field
from .interfaces import AlgorithmModel, IAlgorithmTrainer, Dataset

class TreeNode(BaseModel):
    feature: Optional[str] = Field(None, description="Feature name used for splitting at this node")
    value: Optional[Any] = Field(None, description="The value of the parent feature that leads to this node")
    is_leaf: bool = Field(False, description="Whether this node is a leaf (terminal) node")
    prediction: Optional[Any] = Field(None, description="The predicted class (only if is_leaf=True)")
    children: List["TreeNode"] = Field(default_factory=list, description="Child nodes connected via different values of the split feature")

class DecisionTreeModel(AlgorithmModel):
    root: Optional[TreeNode] = Field(None, description="The root node of the trained decision tree")

    def train(self, trainer: IAlgorithmTrainer, dataset: Dataset) -> None:
        result = trainer.execute(dataset, {})
        self.root = result["root"]

    def predict(self, features: Dict[str, Any]) -> Any:
        if not self.root: return None
        return self._traverse(self.root, features)

    def _traverse(self, node: Optional[TreeNode], features: Dict[str, Any]) -> Any:
        if not node: return None
        if node.is_leaf: return node.prediction
        
        feat_val = features.get(node.feature)
        for child in node.children:
            if child.value == feat_val:
                return self._traverse(child, features)
        
        if node.children:
            return self._traverse(node.children[0], features)
        return None
