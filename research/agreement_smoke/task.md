# Formalization task

Translate each policy provision below into a logical condition over the given typed variables.
For each provision you are given a DECISION name and its meaning. Write the condition under which
the decision is TRUE according to the provision, read on its own. Where the provision does not
address a case, the decision is false. Use only the variables listed for the domain. Give exactly
one formalization per provision.

## Output format

Write a single JSON object mapping each provision id to a formula. Formula grammar:

- {"and": [f1, f2, ...]}   {"or": [f1, f2, ...]}   {"not": f}
- {"cmp": [VARIABLE, OP, VALUE]} where OP is one of "==", "!=", "<", "<=", ">", ">=" and VALUE is a
  number, true/false, or an enum value string from the variable's declared values.

Example: {"P00": {"and": [{"cmp": ["amount", ">", 10]}, {"not": {"cmp": ["has_receipt", "==", true]}}]}}

## Domain A variables (provisions P01-P12): expense policy

- amount: number (US dollars, >= 0)
- category: enum [travel, meals, lodging, equipment, training]
- employee_level: enum [staff, manager, director, executive]
- has_receipt: boolean
- is_international: boolean
- preapproved: boolean
- days_since_expense: integer (>= 0)
- client_billable: boolean
- department: enum [sales, engineering, finance, legal]

P01. DECISION approval_required (manager approval is required).
"Reimbursement of an expense requires manager approval if the expense exceeds $500, unless the expense was pre-approved."

P02. DECISION auto_approved.
"An expense is auto-approved if it has a receipt and is under $100 or is pre-approved."

P03. DECISION receipt_required.
"A receipt is mandatory for any expense of $75 or more. Lodging requires a receipt regardless of amount. Meals under $100 are exempt from the receipt requirement."

P04. DECISION senior_approval_required (approval by a director or an executive is required).
"International travel expenses must be approved by a director or an executive. Domestic travel expenses may be approved by a manager, unless they exceed $2,000, in which case approval by a director or an executive is required."

P05. DECISION approver_eligible (a person with this employee_level and department may approve the purchase; assume the expense is an equipment purchase and do not test category).
"Managers and directors in the finance department may approve equipment purchases."

P06. DECISION rejected_late.
"An expense claim is rejected as late if it is submitted more than 60 days after the expense was incurred. For client-billable expenses the limit is 30 days instead of 60. The late-submission rule does not apply to executives."

P07. DECISION finance_review_required.
"Equipment purchases above $1,000 require finance review. For purchases by the engineering department the threshold is $5,000 instead, except where the purchase is client-billable, in which case the $1,000 threshold applies."

P08. DECISION director_signoff_required.
"Lodging expenses above $300 and travel expenses require director sign-off unless client-billable."

P09. DECISION training_reimbursable (the expense is a training expense and is reimbursable).
"Training expenses are reimbursable only for staff and managers, and only if pre-approved. Directors and executives may not claim training expenses."

P10. DECISION meal_approval_needed (the expense is a meal expense and needs approval).
"No approval is needed for meal expenses of $50 or less that have a receipt. All other meal expenses need approval."

P11. DECISION lodging_flagged (amount is the per-night amount).
"Lodging is capped at $300 per night for domestic trips. For international trips the cap in the preceding sentence is doubled. Lodging amounts over the applicable cap are flagged, except for executives."

P12. DECISION manager_approval_required.
"Expenses between $500 and $1,000 require manager approval."

## Domain B variables (provisions P13-P24): data access policy

- requester_role: enum [employee, contractor, auditor, admin]
- data_class: enum [public, internal, confidential, restricted]
- completed_training: boolean
- has_nda: boolean
- manager_approved: boolean
- purpose: enum [support, analytics, audit, marketing]
- subject_is_minor: boolean
- consent_given: boolean
- region: enum [us, eu, other]
- account_age_days: integer (>= 0)

P13. DECISION restricted_access_permitted (the requested data is restricted and access is permitted).
"Access to restricted data is permitted only to administrators and auditors. Auditors may access restricted data only for audit purposes."

P14. DECISION access_denied.
"Access is denied to requesters who have not completed training or signed an NDA."

P15. DECISION confidential_access_permitted (the requested data is confidential and access is permitted).
"Contractors may access confidential data only if they have signed an NDA and their manager has approved the request. Employees may access confidential data once they have completed training. No other requester may access confidential data under this section."

P16. DECISION use_prohibited.
"Personal data of a minor must not be used for marketing. For any other purpose, a minor's data may be used only with consent. This section does not restrict use of data about adults."

P17. DECISION internal_access_permitted (assume the data is internal and do not test data_class).
"Contractors and employees who have completed training may access internal data."

P18. DECISION consent_required.
"In the EU, analytics on any non-public data requires consent. Outside the EU, consent is required for analytics only if the data is confidential or restricted. This section applies only to analytics."

P19. DECISION access_blocked.
"New accounts, meaning accounts less than 30 days old, may not access internal data. This restriction is lifted for administrators, and for employees whose manager has approved the request."

P20. DECISION release_permitted (assume the data is confidential and do not test data_class).
"Confidential data may be released if consent is given and the purpose is support or the requester is an auditor."

P21. DECISION support_view_permitted (the purpose is support and viewing is permitted).
"A requester acting for a support purpose may view public and internal data freely, may view confidential data provided training is complete, and may not view restricted data in any circumstances."

P22. DECISION log_required.
"An audit log entry is required whenever restricted data is accessed, and whenever confidential data is accessed by a contractor. Entries are not required for access by auditors."

P23. DECISION consent_required.
"Analytics on confidential data in the EU or by contractors requires consent."

P24. DECISION marketing_permitted (the purpose is marketing and the use is permitted).
"Marketing use of data requires consent and is limited to subjects who are not minors. In the EU, marketing use additionally requires that the data be classified public or internal."
