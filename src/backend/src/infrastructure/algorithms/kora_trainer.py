import itertools
from typing import List, Dict, Any
from ...domain.interfaces import IAlgorithmTrainer, Dataset
from ...domain.kora import CharacteristicPattern

class KoraTrainer(IAlgorithmTrainer[Dict[str, Any]]):
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        if len(dataset.data) > 2000:
            raise ValueError("KORA is limited to 2000 objects in this lab.")

    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> Dict[str, Any]:
        k1 = params.get("k1", 1)
        k2 = params.get("k2", 0)
        pattern_size = params.get("pattern_size", 3)
        
        df_data = dataset.data
        features = dataset.features
        target = dataset.target
        
        classes = list(set(d[target] for d in df_data))
        patterns = []
        
        feature_indices = list(range(len(features)))
        
        for target_class in classes:
            pos_samples = [d for d in df_data if d[target] == target_class]
            neg_samples = [d for d in df_data if d[target] != target_class]
            
            for combo in itertools.combinations(feature_indices, pattern_size):
                unique_patterns = set()
                for sample in pos_samples:
                    pattern_vals = tuple(sample[features[i]] for i in combo)
                    unique_patterns.add(pattern_vals)
                
                for p_vals in unique_patterns:
                    pos_count = sum(1 for s in pos_samples if tuple(s[features[i]] for i in combo) == p_vals)
                    neg_count = sum(1 for s in neg_samples if tuple(s[features[i]] for i in combo) == p_vals)
                    
                    if pos_count >= k1 and neg_count <= k2:
                        patterns.append(CharacteristicPattern(
                            feature_indices=list(combo),
                            values=list(p_vals),
                            target_class=target_class,
                            coverage=pos_count
                        ))
        
        return {"patterns": patterns, "classes": classes}

class TestAlgorithmTrainer(IAlgorithmTrainer[Dict[str, Any]]):
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        pass

    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> Dict[str, Any]:
        df_data = dataset.data
        features = dataset.features
        target = dataset.target
        
        classes = list(set(d[target] for d in df_data))
        diff_matrices = []
        
        for i in range(len(df_data)):
            for j in range(i + 1, len(df_data)):
                if df_data[i][target] != df_data[j][target]:
                    diff = [f for f in features if df_data[i][f] != df_data[j][f]]
                    diff_matrices.append(set(diff))
        
        weights = {f: 0.0 for f in features}
        if not diff_matrices:
            return {"weights": weights}
            
        for diff_set in diff_matrices:
            for f in diff_set:
                weights[f] += 1.0 / len(diff_matrices)
                
        return {"weights": weights}
