import numpy as np
from typing import List, Dict, Any, Set, Tuple
from ...domain.interfaces import IAlgorithmTrainer, Dataset
from ...domain.fca import FormalConcept

class FcaTrainer(IAlgorithmTrainer[Dict[str, Any]]):
    def validate(self, dataset: Dataset, params: Dict[str, Any]) -> None:
        if len(dataset.data) > 1000:
            raise ValueError("FCA is limited to 1000 objects for performance reasons.")
        
        # Calculate expected number of binary attributes
        attr_count = 0
        for feat in dataset.features:
            attr_count += len(set(str(d[feat]) for d in dataset.data))
        
        if attr_count > 100:
            raise ValueError(f"FCA is limited to 100 binary attributes (current: {attr_count}).")

    def execute(self, dataset: Dataset, params: Dict[str, Any]) -> Dict[str, Any]:
        df_data = dataset.data
        features = dataset.features
        num_objects = len(df_data)
        
        # Binary attribute mapping
        attributes = []
        for feat in features:
            unique_vals = sorted(list(set(str(d[feat]) for d in df_data)))
            for val in unique_vals:
                attributes.append((feat, val, f"{feat}={val}"))
        
        num_attributes = len(attributes)
        
        # Create binary context matrix (Objects x Attributes)
        # context[i, j] = 1 if object i has attribute j
        context_matrix = np.zeros((num_objects, num_attributes), dtype=bool)
        for i, obj in enumerate(df_data):
            for j, (feat, val, _) in enumerate(attributes):
                if str(obj[feat]) == val:
                    context_matrix[i, j] = True

        # Precompute attribute extents for fast intersection
        attr_extents = [context_matrix[:, j] for j in range(num_attributes)]
        
        # Dictionary to store found concepts: bitset_extent_tuple -> intent_bitset
        # We use a tuple of the bitset as a key
        concepts_found = {}

        def get_intent(extent_mask: np.ndarray) -> np.ndarray:
            if not np.any(extent_mask):
                return np.ones(num_attributes, dtype=bool)
            # Intent is intersection of attributes of all objects in extent
            subset_matrix = context_matrix[extent_mask]
            return np.all(subset_matrix, axis=0)

        def get_extent(intent_mask: np.ndarray) -> np.ndarray:
            if not np.any(intent_mask):
                return np.ones(num_objects, dtype=bool)
            # Extent is intersection of extents of all attributes in intent
            # Start with all True
            res = np.ones(num_objects, dtype=bool)
            indices = np.where(intent_mask)[0]
            for idx in indices:
                res &= attr_extents[idx]
            return res

        # Generate all concepts using a level-by-level approach (starting from top)
        # Top concept (all objects or their closure)
        top_extent = np.ones(num_objects, dtype=bool)
        top_intent = get_intent(top_extent)
        top_extent = get_extent(top_intent) # closure
        
        queue = [top_extent]
        concepts_found[tuple(top_extent)] = top_intent
        
        idx = 0
        while idx < len(queue):
            curr_extent = queue[idx]
            curr_intent = concepts_found[tuple(curr_extent)]
            idx += 1
            
            # Try adding each attribute to the intent to find new concepts
            for a_idx in range(num_attributes):
                if not curr_intent[a_idx]:
                    new_intent = curr_intent.copy()
                    new_intent[a_idx] = True
                    new_extent = get_extent(new_intent)
                    
                    ext_tuple = tuple(new_extent)
                    if ext_tuple not in concepts_found:
                        actual_intent = get_intent(new_extent)
                        concepts_found[ext_tuple] = actual_intent
                        queue.append(new_extent)

        # Convert to Domain Objects
        attr_names = [a[2] for a in attributes]
        concepts_list = []
        for ext_tuple, intent_mask in concepts_found.items():
            extent_indices = np.where(list(ext_tuple))[0].tolist()
            intent_labels = [attr_names[i] for i in np.where(intent_mask)[0]]
            
            concepts_list.append(FormalConcept(
                id="_".join(map(str, extent_indices)) if extent_indices else "empty",
                extent=extent_indices,
                intent=intent_labels
            ))

        # Sort concepts by intent length (to build Hasse diagram)
        # Concepts with smaller extents (more attributes) are lower in the lattice
        concepts_list.sort(key=lambda x: len(x.extent))

        # Build Hasse Diagram (Direct Super-concepts)
        # A is a sub-concept of B if extent(A) subset extent(B)
        # It's direct if there's no C such that extent(A) subset extent(C) subset extent(B)
        for i in range(len(concepts_list)):
            sub = concepts_list[i]
            sub_ext_set = set(sub.extent)
            
            # Potential parents are concepts with larger extents
            for j in range(i + 1, len(concepts_list)):
                sup = concepts_list[j]
                sup_ext_set = set(sup.extent)
                
                # Check if sub is a proper subset of sup
                if sub_ext_set.issubset(sup_ext_set) and sub_ext_set != sup_ext_set:
                    # Check if it's direct (no concept in between)
                    is_direct = True
                    for k in range(len(concepts_list)):
                        if k == i or k == j:
                            continue
                        
                        mid_ext_set = set(concepts_list[k].extent)
                        # If there exists mid such that sub < mid < sup, then sub -> sup is not direct
                        if (sub_ext_set.issubset(mid_ext_set) and sub_ext_set != mid_ext_set and
                            mid_ext_set.issubset(sup_ext_set) and mid_ext_set != sup_ext_set):
                            is_direct = False
                            break
                    
                    if is_direct:
                        sub.parents.append(sup.id)
                        
        return {"concepts": concepts_list}
