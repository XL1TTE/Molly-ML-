from typing import List, Dict, Any, Set, Tuple
from ...domain.interfaces import IAlgorithmTrainer, Dataset
from ...domain.fca import FormalConcept

class FcaTrainer(IAlgorithmTrainer[Dict[str, Any]]):
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        if len(dataset.data) > 600:
            raise ValueError("FCA is limited to 600 objects for performance reasons in this lab.")
        
        # Calculate expected number of binary attributes
        attr_count = 0
        for feat in dataset.features:
            attr_count += len(set(str(d[feat]) for d in dataset.data))
        
        if attr_count > 60:
            raise ValueError(f"FCA is limited to 60 binary attributes (current: {attr_count}). Please use a smaller dataset or reduce features.")

    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> Dict[str, Any]:
        df_data = dataset.data
        features = dataset.features
        
        objects = list(range(len(df_data)))
        
        # In FCA, attributes must be binary. 
        # Since our dataset is discretized (Low, Medium, High), 
        # we treat each "feature=value" as a unique formal attribute.
        attributes = []
        for feat in features:
            unique_vals = sorted(list(set(str(d[feat]) for d in df_data)))
            for val in unique_vals:
                attributes.append(f"{feat}={val}")
        
        context = []
        for obj_idx in objects:
            obj_attrs = set()
            for attr_str in attributes:
                feat, val = attr_str.split("=")
                if str(df_data[obj_idx][feat]) == val:
                    obj_attrs.add(attr_str)
            context.append(obj_attrs)
            
        concepts_map: Dict[Tuple[int, ...], Set[str]] = {}
        
        def get_intent(extent: Set[int]) -> Set[str]:
            if not extent: return set(attributes)
            res = set(attributes)
            for obj_idx in extent:
                res &= context[obj_idx]
            return res
            
        def get_extent(intent: Set[str]) -> Set[int]:
            res = set(objects)
            for attr in intent:
                for obj_idx in objects:
                    if attr not in context[obj_idx]:
                        res.discard(obj_idx)
            return res

        queue = [set(objects)]
        processed_extents = []
        
        while queue:
            curr_extent = queue.pop(0)
            if curr_extent in processed_extents: continue
            processed_extents.append(curr_extent)
            
            curr_intent = get_intent(curr_extent)
            concepts_map[tuple(sorted(list(curr_extent)))] = curr_intent
            
            for attr in attributes:
                if attr not in curr_intent:
                    new_intent = curr_intent | {attr}
                    new_extent = get_extent(new_intent)
                    if new_extent not in processed_extents:
                        queue.append(new_extent)

        concepts_list = []
        for extent_tuple, intent_set in concepts_map.items():
            concepts_list.append(FormalConcept(
                id="_".join(map(str, extent_tuple)) if extent_tuple else "empty",
                extent=list(extent_tuple),
                intent=list(intent_set)
            ))
            
        for i in range(len(concepts_list)):
            for j in range(len(concepts_list)):
                if i == j: continue
                ext_i = set(concepts_list[i].extent)
                ext_j = set(concepts_list[j].extent)
                
                if ext_i.issubset(ext_j):
                    is_direct = True
                    for k in range(len(concepts_list)):
                        if k == i or k == j: continue
                        ext_k = set(concepts_list[k].extent)
                        if ext_i.issubset(ext_k) and ext_k.issubset(ext_j):
                            is_direct = False
                            break
                    if is_direct:
                        concepts_list[i].parents.append(concepts_list[j].id)
                        
        return {"concepts": concepts_list}
