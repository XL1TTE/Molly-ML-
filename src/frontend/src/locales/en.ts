export default {
  common: {
    back: 'Back',
    loading: 'Loading...',
    retry: 'Retry',
    step: 'Step',
    next: 'Next'
  },
  header: {
    title: 'Molly',
    step: 'Step'
  },
  steps: {
    data: {
      title: 'Analyze Your Data',
      subtitle: 'Choose an algorithm and get deep insights from your datasets.',
      dropzone: 'Drop your CSV here',
      browse: 'or click to browse your computer',
      templateTitle: 'Or use a template',
      loadBtn: 'Load Dataset'
    },
    algorithm: {
      title: 'Choose Intelligence',
      subtitle: 'Select the logic to apply to your dataset.',
      backBtn: 'Back to Data',
      splitTitle: 'Data Split (Train/Test)',
      splitSubtitle: 'Determine how much data is used for validation',
      testData: 'Testing Data',
      splitTrain: 'Training Set',
      splitTest: 'Testing Set',
      splitInfoTitle: 'Evaluation Method',
      splitInfoText: 'The model trains on the training set and is evaluated on the unseen testing set.'
    },
    result: {
      title: 'Insight Report',
      status: 'Analysis Complete',
      listBtn: 'Algorithm List',
      newBtn: 'New Analysis',
      processing: 'Deep Analysis in Progress...',
      initializing: 'Initializing Intelligence...',
      failed: 'Analysis Failed',
      returnBtn: 'Return to Algorithms'
    }
  },
  results: {
    interpretationGuide: 'Interpretation Guide',
    goal: 'Goal',
    howToRead: 'How to read',
    instructionBelow: 'Instruction below',
    visualView: 'Visual view',
    overallAccuracy: 'Overall Accuracy',
    precisionFocus: 'Precision Focus',
    recallBalance: 'Recall Balance',
    accuracy: {
      title: 'Confusion Matrix',
      subtitle: 'Validating model performance across classes',
      actual: 'Actual',
      predicted: 'Predicted',
      match: 'Match',
      accurate: 'Accurate',
      mismatch: 'Mismatch',
      classMatch: 'Class Match',
      errorDensity: 'Error Density'
    },
    table: {
      filterPlaceholder: 'Filter data...',
      noRecords: 'No matching records found',
      showing: 'Showing {start} to {end} of {total}'
    },
    tabs: {
      view: 'View',
      data: 'Data',
      diagram: 'Diagram',
      accuracy: 'Accuracy'
    },
    legends: {
      kora: {
        title: "KORA Pattern Recognition",
        description: "Identifies stable combinations of features that are unique to specific classes.",
        howToRead: "Each card shows a 'Pattern'. If a new sample has these specific feature values, the model 'votes' for the associated class. Higher coverage means the pattern is more common.",
        tabs: {
          list: "Lists all discovered characteristic patterns with their identifying features and target classes.",
          table: "The raw source data used to find these patterns.",
          metrics: "Shows how well these combined patterns correctly predict the classes across the entire dataset."
        }
      },
      test: {
        title: "Dead-end Test Algorithm",
        description: "Determines feature significance by finding minimal sets of features that can distinguish between classes.",
        howToRead: "The progress bars show the 'Weight' of each feature. A 100% weight means this feature is absolutely essential for distinguishing between classes in the 'dead-end tests'.",
        tabs: {
          list: "A ranking of features by their information value and importance.",
          table: "The raw source data processed for importance testing."
        }
      },
      lad: {
        title: "Logical Analysis of Data (LAD)",
        description: "Extracts Boolean rules that describe each class using logical 'AND' conditions.",
        howToRead: "Rules are pure logic. If Feature A is X AND Feature B is Y, then the result IS Class Z. 'Pure Coverage' counts samples that match this rule without any contradictions.",
        tabs: {
          list: "Displays the logical functions discovered for each class.",
          table: "The binary/discretized source data.",
          metrics: "Evaluates the precision of these logical rules in classification."
        }
      },
      covering: {
        title: "Minimal Covering Sets",
        description: "Finds the smallest possible sets of features that 'cover' (explain) every sample in the dataset.",
        howToRead: "These are 'Minimal Rules'. The algorithm tries to explain as much data as possible with the fewest feature constraints.",
        tabs: {
          list: "Shows the minimal feature sets and the classes they cover.",
          table: "Raw data being 'covered' by these rules.",
          metrics: "Measures the completeness and accuracy of the covering rules."
        }
      },
      id3: {
        title: "ID3 / C4.5 Decision Tree",
        description: "Hierarchical classifier that splits data based on Information Gain (Entropy).",
        howToRead: "Follow the paths from the top. Each 'Split' node asks a question. Follow the edge that matches your data value until you reach a 'Class' leaf. The tree minimizes the number of questions needed to reach a conclusion.",
        tabs: {
          graphics: "Interactive visual representation of the decision hierarchy.",
          table: "Raw data used to calculate entropy splits.",
          metrics: "Classic accuracy metrics and confusion matrix for the tree's predictions."
        }
      },
      fca: {
        title: "Formal Concept Analysis",
        description: "Mathematical method for data analysis based on Lattice Theory.",
        howToRead: "Nodes are 'Concepts'. An arrow from Concept A up to Concept B means B is a 'Generalization' of A. A node shows a set of Attributes and the number of Objects that share ALL of those attributes simultaneously.",
        tabs: {
          graphics: "The Hasse Diagram showing the hierarchy of formal concepts.",
          table: "The formal context (objects vs attributes) used to build the lattice."
        }
      }
    }
  },
  algorithms: {
    kora: {
      name: 'KORA Algorithm',
      description: 'Pattern recognition using characteristic feature combinations.'
    },
    test: {
      name: 'Test Algorithm (Dead-end Tests)',
      description: 'Feature importance based on dead-end test matrices.'
    },
    lad: {
      name: 'Logical Analysis of Data (LAD)',
      description: 'Logical Analysis of Data using Boolean functions.'
    },
    covering: {
      name: 'Greedy Sequential Covering Algorithm',
      description: 'Finding minimal covering feature sets using greedy heuristic.'
    },
    id3: {
      name: 'ID3, C4.5 Algorithms',
      description: 'Decision tree induction using entropy and information gain.'
    },
    fca: {
      name: 'Formal Concept Analysis (FCA)',
      description: 'Formal Concept Analysis and Hasse diagrams.'
    }
  }
}
