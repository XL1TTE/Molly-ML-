import math
from typing import List, Dict, Any, Optional
from ...domain.interfaces import IAlgorithmTrainer, Dataset
from ...domain.tree import TreeNode

class TreeTrainer(IAlgorithmTrainer[Dict[str, Any]]):
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        if len(dataset.data) > 5000:
            raise ValueError("Decision Tree is limited to 5000 objects in this lab.")

    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> Dict[str, Any]:
        df_data = dataset.data
        features = dataset.features
        target = dataset.target
        
        root = self._build_tree(df_data, features, target)
        return {"root": root}

    def _entropy(self, data: List[Dict[str, Any]], target: str) -> float:
        if not data: return 0.0
        counts = {}
        for d in data:
            counts[d[target]] = counts.get(d[target], 0) + 1
        
        entropy = 0.0
        for count in counts.values():
            p = count / len(data)
            entropy -= p * math.log2(p)
        return entropy

    def _information_gain(self, data: List[Dict[str, Any]], feature: str, target: str) -> float:
        total_entropy = self._entropy(data, target)
        values = set(d[feature] for d in data)
        weighted_entropy = 0.0
        for val in values:
            subset = [d for d in data if d[feature] == val]
            weighted_entropy += (len(subset) / len(data)) * self._entropy(subset, target)
        return total_entropy - weighted_entropy

    def _build_tree(self, data: List[Dict[str, Any]], features: List[str], target: str) -> TreeNode:
        target_vals = [d[target] for d in data]
        if len(set(target_vals)) == 1:
            return TreeNode(is_leaf=True, prediction=target_vals[0])
        
        if not features:
            most_common = max(set(target_vals), key=target_vals.count)
            return TreeNode(is_leaf=True, prediction=most_common)
        
        best_feat = max(features, key=lambda f: self._information_gain(data, f, target))
        node = TreeNode(feature=best_feat)
        
        feat_vals = set(d[best_feat] for d in data)
        remaining_feats = [f for f in features if f != best_feat]
        
        for val in feat_vals:
            subset = [d for d in data if d[best_feat] == val]
            child = self._build_tree(subset, remaining_feats, target)
            child.value = val
            node.children.append(child)
            
        return node
