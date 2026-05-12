# Lab 4 Architectural Decisions

## ADR 1: Hybrid Rich Domain Model & Strategy Pattern
**Status:** Accepted

### Context
We need to follow Clean Architecture with Rich Domain Models, but also allow for easy swapping between manual algorithm implementations and external libraries.

### Decision
We will use a hybrid approach. The Domain Entities (e.g., `DecisionTreeModel`) will hold the state of the trained model. They will expose a `train` method that accepts an interface (e.g., `ITreeTrainer`). 

```python
class DecisionTreeModel(Entity):
    def train(self, trainer: ITreeTrainer, data: Dataset):
        self.root = trainer.execute(data)
```

### Consequences
- **Positive:** Models remain "rich" and own their state. Logic is decoupled and swappable via Dependency Injection in the Application layer.
- **Negative:** Slightly more complex than a simple service-based approach.

## ADR 2: Visualization Strategy
**Status:** Accepted

### Context
ML outputs like Trees and Concept Lattices require complex rendering.

### Decision
Prioritize high-quality rendering. We will use `Vue Flow` for interactive graphs if the implementation remains simple. Otherwise, we will fall back to high-quality SVG/Canvas renders. Zoom and Pan are required for dense graphs like FCA Lattices.
