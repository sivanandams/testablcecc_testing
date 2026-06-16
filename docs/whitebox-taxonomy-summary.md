# White Box Taxonomy Summary

Source: `Testable_Strategy_Metrics_Mapping_v0.3-2.xlsx`, `White Box` sheet.

The Code Generation Engine should initially focus on Python mini repos that exercise these White Box families:

| Testing Type | Technique | Example Classifications |
| --- | --- | --- |
| Structural Analysis | Cyclomatic Complexity | Static Analysis Metric, Decision Coverage, Condition Coverage, Logic Coverage Metric, Maintainability Analysis |
| Readability / Maintainability | Cognitive Complexity | Maintainability Evaluation, Testability Analysis, Risk Detection, Refactoring Guidance, Code Review Support |
| Code Quality Auditing | Code Duplication | Defect Propagation Risk Detection, Refactoring Identification, Structural Cleanliness Score, Synchronization Verification |
| Static Code Analysis | Lint / Rule Violations | Rule Detection Test, Unused Variable Detection, Naming Convention Validation, Complexity Rule Detection |
| Control Flow Testing | Statement Coverage | Dead Code Detection, Coverage Gap Analysis, Statement Coverage % |
| Control Flow Testing | Branch Coverage | Conditional Logic Testing, Loop Condition Testing, Edge Case Detection, Decision Outcome Verification |
| Control Flow Testing | Path Coverage | Full Logic Validation, Gap Identification, Exception Path Handling, Path Coverage % |
| Mutation Testing | Mutation Score | Fault Detection Capability, Test Rigor Assessment, Boundary Mutant Analysis |
| Data Flow Testing | All Definition Coverage | All-Defs Coverage %, Definition-Use Mapping, Dead Data Identification, Null and Boundary Flow Analysis |
| Data Flow Testing | All Uses Coverage | C-Use, P-Use, All-Uses Coverage %, Ghost Use Identification |
| Development Process Analysis | Code Churn | Risk-Based Testing Prioritization, Regression Testing Focus, Fault Probability Modeling |

The full workbook contains more rows than this summary. This document captures the first implementation target set.

## Implemented Python Scenario Coverage

Current Python scenarios cover:

- Structural Analysis / Cyclomatic Complexity
- Readability / Maintainability / Cognitive Complexity
- Security White-box Testing / Input Validation
- Control Flow Testing / Branch and Path Coverage
- Data Flow Testing / Null and Boundary Flow
- Code Quality Auditing / Code Duplication
- Static Code Analysis / Lint and Rule Violations
- Control Flow Testing / Statement Coverage
- Data Flow Testing / All-Defs and All-Uses Coverage
- Mutation Testing / Mutation Score
