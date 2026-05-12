from typing import List, Dict, Any, Set
from ...domain.interfaces import IAlgorithmTrainer, Dataset
from ...domain.covering import CoveringRule

class CoveringSetsTrainer(IAlgorithmTrainer[Dict[str, Any]]):
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        if len(dataset.data) > 1000:
            raise ValueError("Covering Sets is limited to 1000 objects in this lab.")

    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> Dict[str, Any]:
        df_data = dataset.data
        features = dataset.features
        target = dataset.target
        
        classes = list(set(d[target] for d in df_data))
        all_rules = []
        
        for target_class in classes:
            uncovered_pos = [d for d in df_data if d[target] == target_class]
            neg_samples = [d for d in df_data if d[target] != target_class]
            
            while uncovered_pos:
                best_rule = None
                max_covered = -1
                
                for sample in uncovered_pos:
                    current_features = []
                    current_values = {}
                    
                    for f in features:
                        temp_values = {f: sample[f]}
                        is_valid = True
                        for neg in neg_samples:
                            if neg[f] == sample[f]:
                                is_valid = False
                                break
                        
                        if is_valid:
                            covered = sum(1 for p in uncovered_pos if p[f] == sample[f])
                            if covered > max_covered:
                                max_covered = covered
                                best_rule = CoveringRule(
                                    features=[f],
                                    values=temp_values,
                                    target_class=target_class,
                                    coverage=covered
                                )
                
                if not best_rule:
                    for sample in uncovered_pos:
                        for r in range(2, len(features) + 1):
                            import itertools
                            for combo in itertools.combinations(features, r):
                                temp_values = {f: sample[f] for f in combo}
                                is_valid = True
                                for neg in neg_samples:
                                    if all(neg[f] == sample[f] for f in combo):
                                        is_valid = False
                                        break
                                
                                if is_valid:
                                    covered = sum(1 for p in uncovered_pos if all(p[f] == sample[f] for f in combo))
                                    if covered > max_covered:
                                        max_covered = covered
                                        best_rule = CoveringRule(
                                            features=list(combo),
                                            values=temp_values,
                                            target_class=target_class,
                                            coverage=covered
                                        )
                            if best_rule: break
                        if best_rule: break

                if best_rule:
                    all_rules.append(best_rule)
                    uncovered_pos = [p for p in uncovered_pos if not all(p[f] == best_rule.values[f] for f in best_rule.features)]
                else:
                    break
                    
        return {"rules": all_rules, "classes": classes}
