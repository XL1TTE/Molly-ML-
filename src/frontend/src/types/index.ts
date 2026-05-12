export interface Dataset {
  features: string[]
  target: string
  data: Record<string, any>[]
}

export interface DatasetPreset {
  id: string
  name: string
  description: string
}

export interface EvaluationMetrics {
  accuracy: number
  confusion_matrix: {
    labels: string[]
    matrix: number[][]
  }
}

export interface AlgorithmModel {
  metrics?: EvaluationMetrics
}

export interface CharacteristicPattern {
  feature_indices: number[]
  values: any[]
  target_class: any
  coverage: number
}

export interface KoraModel extends AlgorithmModel {
  patterns: CharacteristicPattern[]
  classes: any[]
}

export interface TestAlgorithmModel extends AlgorithmModel {
  feature_weights: Record<string, number>
}

export interface LogicalPattern {
  conditions: Record<string, any>
  target_class: any
  pos_coverage: number
  neg_coverage: number
}

export interface LadModel extends AlgorithmModel {
  patterns: LogicalPattern[]
  classes: any[]
}

export interface CoveringRule {
  features: string[]
  values: Record<string, any>
  target_class: any
  coverage: number
}

export interface CoveringSetsModel extends AlgorithmModel {
  rules: CoveringRule[]
  classes: any[]
}

export interface TreeNode {
  feature?: string
  value?: any
  is_leaf: boolean
  prediction?: any
  children: TreeNode[]
}

export interface DecisionTreeModel extends AlgorithmModel {
  root: TreeNode
}

export interface FormalConcept {
  id: string
  extent: number[]
  intent: string[]
  parents: string[]
}

export interface FcaModel extends AlgorithmModel {
  concepts: FormalConcept[]
}

export enum TaskStatus {
  PENDING = "pending",
  PROCESSING = "processing",
  COMPLETED = "completed",
  FAILED = "failed"
}

export interface TaskResult {
  task_id: string
  status: TaskStatus
  result: any | null
  error: string | null
}
