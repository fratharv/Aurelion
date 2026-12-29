# AURELION – INVENTOR

## 1. Overview

INVENTOR is the mathematical expression discovery module of AURELION.

It generates, evaluates, analyses and ranks mathematical expressions using features extracted from synthetic market data.

Its objective is to discover mathematical relationships through symbolic expression generation and quantitative evaluation.

The current implementation operates on synthetic data in a controlled environment.

## 2. Main Pipeline

The pipeline consists of seven sequential modules, orchestrated by `inventor/main.py`.

| Stage | File | Responsibility |
|---|---|---|
| 1 | `data.py` | Generates synthetic market data |
| 2 | `features.py` | Creates derived mathematical features |
| 3 | `expression_generator.py` | Generates mathematical expressions |
| 4 | `expression_evaluator.py` | Evaluates expressions and calculates validation error |
| 5 | `complexity_analysis.py` | Calculates expression complexity |
| 6 | `candidate_ranker.py` | Identifies Pareto-optimal candidates |
| 7 | `inventor_export.py` | Exports the final candidate dataset |

The main pipeline stops if any module returns an unsuccessful exit status, preventing incomplete output from being treated as a successful run.

## 3. Feature Engineering

The generated dataset contains:

- Daily_Return
- MA_5
- MA_10
- Volatility_5
- Momentum_5
- Volume_Change

These features are used as inputs for mathematical expression generation.

## 4. Symbolic Expression Generation

The expression generator creates candidates using mathematical operations such as:

- Addition
- Subtraction
- Multiplication
- Division
- Absolute value
- Nested expressions

The current generator has a pool of 198 unique expressions and selects 30 candidates for evaluation.

## 5. Expression Evaluation

Each candidate is evaluated using a training, validation and final test data split.

The evaluator calculates:

- Regression coefficient
- Intercept
- Validation Mean Squared Error (MSE)
- Candidate validity

The evaluation process includes controlled AST-based expression evaluation and numerical safety checks.

## 6. Numerical Safety

INVENTOR includes safeguards against:

- Division by zero
- Near-zero denominators
- Excessively large numerical results
- Excessive exponents
- Non-finite numerical values

Only supported expression structures and operations are evaluated.

## 7. Complexity Analysis and Candidate Ranking

Each expression receives a complexity score.

The candidate ranker uses Pareto optimisation to identify candidates that balance two objectives:

1. Lower validation MSE.
2. Lower mathematical complexity.

The result distinguishes Pareto-optimal candidates from dominated candidates.

## 8. Final Output

The primary output is:

`outputs/inventor_candidates.csv`

It contains:

| Column | Description |
|---|---|
| Candidate | Candidate identifier |
| Expression | Mathematical expression |
| Features | Features used |
| Operators | Binary operators used |
| Coefficient | Regression coefficient |
| Intercept | Regression intercept |
| Validation_MSE | Validation error |
| Complexity_Score | Expression complexity |
| Selection_Status | Pareto-optimal or dominated |
| Status | Candidate validity |

Current verified output:

- Total candidates: 30
- Valid candidates: 30
- Invalid candidates: 0
- Pareto-optimal candidates: 3

## 9. Testing and Verification

The following verification tests have passed:

| Test | Result |
|---|---|
| Complete pipeline | Passed |
| Export validation | 9/9 passed |
| Numerical safety | Passed |
| Reproducibility | Passed |
| Robustness across five random seeds | Passed |
| Expression diversity audit | Completed successfully |

The robustness test evaluated 150 candidate instances across five random seeds. All were valid.

The reproducibility test confirmed identical results across two consecutive pipeline executions for six output CSV files.

## 10. Installation

Install the dependencies from the project root:

```bash
python3 -m pip install -r requirements.txt
```

## 11. Execution

Run the complete pipeline from the AURELION project root:

```bash
python3 -m inventor.main
```

The final candidate dataset is generated at:

`outputs/inventor_candidates.csv`

## 12. Integration Handover

The primary file intended for downstream integration is:

`outputs/inventor_candidates.csv`

The integration team should confirm the required columns and expected input format with the INVENTOR developer.

## 13. Limitations

- The current implementation uses synthetic market data.
- Evaluation results do not establish real-world market performance.
- Pareto-optimal status represents a trade-off within the generated candidate set.
- Full-system integration and testing are handled separately.

## 14. Conclusion

INVENTOR provides a standalone pipeline for mathematical expression generation, evaluation, numerical validation, complexity analysis and Pareto-based candidate selection.

It produces a structured candidate dataset for further processing by the other AURELION modules.