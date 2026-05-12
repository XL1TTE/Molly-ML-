import itertools
from typing import List, Dict, Any
from ...domain.interfaces import IAlgorithmTrainer, Dataset
from ...domain.lad import LogicalPattern

class LadTrainer(IAlgorithmTrainer[Dict[str, Any]]):
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        if len(dataset.data) > 1000:
            raise ValueError("LAD is limited to 1000 objects in this lab.")

    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> Dict[str, Any]:
        df_data = dataset.data
        features = dataset.features
        target = dataset.target
        
        classes = list(set(d[target] for d in df_data))
        patterns = []
        seen_rules = set()
        
        max_degree = params.get("max_degree", 2)
        
        for target_class in classes:
            pos_samples = [d for d in df_data if d[target] == target_class]
            neg_samples = [d for d in df_data if d[target] != target_class]
            
            for degree in range(1, max_degree + 1):
                for combo in itertools.combinations(features, degree):
                    unique_vals = set(tuple(s[f] for f in combo) for s in pos_samples)
                    
                    for val_tuple in unique_vals:
                        conditions = {combo[i]: val_tuple[i] for i in range(len(combo))}
                        
                        # Use a canonical string representation to deduplicate rules
                        rule_key = (target_class, tuple(sorted(conditions.items())))
                        if rule_key in seen_rules:
                            continue
                        seen_rules.add(rule_key)

                        pos_cov = sum(1 for s in pos_samples if all(s[f] == v for f, v in conditions.items()))
                        neg_cov = sum(1 for s in neg_samples if all(s[f] == v for f, v in conditions.items()))
                        
                        if neg_cov == 0:
                            patterns.append(LogicalPattern(
                                conditions=conditions,
                                target_class=target_class,
                                pos_coverage=pos_cov,
                                neg_coverage=neg_cov
                            ))
        
        return {"patterns": patterns, "classes": classes}
