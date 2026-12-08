# Problem statement, objectives, and scope

## Introduction

People often record purchases, refunds, and budgets in separate places. That makes monthly tracking and category comparisons difficult. This project demonstrates a small data workflow that cleans transaction records, stores them in a relational database, and presents budget and spending measures in a Power BI report.

## Problem statement

A beginner-friendly and repeatable method is needed to validate an expense CSV, classify transactions, calculate monthly net spending after refunds, and compare that result with a configured monthly budget.

## Objectives

- Validate transaction identifiers, required values, dates, amounts, transaction types, and payment methods.
- Assign a category using documented description keywords.
- Preserve refund rows and subtract them when calculating net spending.
- Provide Oracle tables, SQL analysis queries, and a PL/SQL budget check.
- Build a Power BI model, measures, and dashboard for expense and budget review.

## Scope and assumptions

The included 30-row dataset is synthetic sample data for a class demonstration. Amounts are INR and stored as positive values; `transaction_type` determines whether amounts add to expenses or subtract as refunds. The category assignment is a simple keyword rule. The solution is a local academic prototype, not a production banking system. No official HCLTech rubric/specification was supplied, so the implementation follows the project brief in this repository rather than claiming alignment with an unavailable official checklist.
