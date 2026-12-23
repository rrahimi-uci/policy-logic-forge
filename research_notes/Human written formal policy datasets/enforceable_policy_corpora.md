# Open corpora of human-written machine-enforceable policies paired with human-written descriptions

Research date: 2026-12-20. Scope: cloud governance, access control, security, compliance, admission control.

**How to read the evidence tags.** Every fact carries one of these:

- **[repo]** — I shallow-cloned the primary repository on 2026-12-20 and counted or read the files myself (counts are from `find`/`grep`/small parsing scripts on the default branch unless a branch is named).
- **[paper-full]** — read in the paper's full text (HTML or PDF).
- **[abstract]** — read only on the arXiv abstract page.
- **[page]** — read on a primary web page (docs, dataset card, vendor blog).
- **[snippet]** — seen only in a search-result summary; not opened. Treat as a lead, not a fact.
- **[memory]** — from prior knowledge, not verified in this session.

Web pages and papers were read through a fetch tool that returns a model-written digest of the page; quotations tagged [paper-full], [abstract] or [page] are as that tool returned them and should be re-checked against the source before being quoted in a paper. Quotations tagged [repo] were copied from the cloned files. The one exception is the AutoCedar paper, whose PDF text I extracted and read directly.

"Usable gold" means either (a) a human-written formal policy per description, or (b) concrete resources/requests with the expected allow/deny or pass/fail outcome.

---

## 1. Which corpora exist, who writes each side, and is there evidence both sides are human-written?

### Takeaway
There are at least a dozen open, actively maintained corpora where engineers wrote both a formal policy and a prose description of it; the strongest for this purpose are Kyverno policies, the AWS CloudFormation Guard rules registry, Azure built-in policy definitions, the OPA Gatekeeper library, Kubescape's two libraries and the Kubernetes Pod Security Standards. None of them states authorship per item, so "human-written" rests on circumstantial evidence (maintainer organisations, review process, snapshot dates), and several repos now show signs of AI-assisted contributions in 2025–2026.

### Cited Findings

Inventory (all counts **[repo]** unless tagged otherwise):

| # | Corpus | What it is | Formal side written by | Description written by | Evidence of human authorship / caveats |
|---|---|---|---|---|---|
| 1 | **Kyverno policies** — [kyverno/policies](https://github.com/kyverno/policies) | Kubernetes admission policies (validate / mutate / generate) with a `policies.kyverno.io/description` annotation in each policy file | Kyverno maintainers (Nirmata) and community PRs | Same authors, in the same file | Branch `release-1.8` has its last commit on 2022-09-12, before ChatGPT (191 policies). `main` in 2026 has 18 branches named `copilot/...`, so recent CEL rewrites are at least partly agent-authored. Pin an old branch for a clean claim. |
| 2 | **AWS Guard rules registry** — [aws-cloudformation/aws-guard-rules-registry](https://github.com/aws-cloudformation/aws-guard-rules-registry) | CloudFormation Guard rules mirroring AWS Config managed rules; each `.guard` file opens with a "Description" and Gherkin-style "Scenarios" block | AWS engineers | AWS engineers, in the rule header | Last commit 2024-03-22; no AI-agent files in the repo. Authorship not stated per rule. |
| 3 | **Azure Policy built-ins** — [Azure/azure-policy](https://github.com/Azure/azure-policy) | "the direct representation of built-in definitions published to Azure" (README) | Microsoft product teams | Microsoft (`description` and `displayName` fields in each JSON) | No authorship statement; contributions from outside are redirected to a separate community repo, so this is vendor-authored. |
| 4 | **OPA Gatekeeper library** — [open-policy-agent/gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library) | Rego ConstraintTemplates with a `description` annotation, sample constraints and allowed/disallowed example objects | Gatekeeper maintainers and community | Same | Repo now contains an `AGENTS.md`; older templates predate that. |
| 5 | **Kubescape regolibrary** — [kubescape/regolibrary](https://github.com/kubescape/regolibrary) and **CEL admission library** — [kubescape/cel-admission-library](https://github.com/kubescape/cel-admission-library) | Security "controls" (JSON with `description`, `long_description`, `remediation`, sometimes `test`) implemented twice: Rego rules and CEL ValidatingAdmissionPolicies | ARMO / Kubescape community | Same; some control text is taken from CIS and NSA/MITRE frameworks | regolibrary has an `AGENTS.md`. One description, two independent formal implementations, is unusual and useful. |
| 6 | **Kubernetes Pod Security Standards (PSS)** text + **pod-security-admission** — [kubernetes/pod-security-admission](https://github.com/kubernetes/pod-security-admission) | The normative prose standard (kubernetes.io docs) and its reference Go implementation; each check file starts with a comment restating the rule as "Restricted Fields / Allowed Values" | Kubernetes SIG Auth | Kubernetes SIG Auth | Strongest provenance: a reviewed upstream standard. The formal side is Go code, not a policy language, but Kyverno (#1), Gatekeeper (#4), Kubescape (#5) and Trivy (#7) each ship an independent implementation of the same standard. |
| 7 | **Trivy checks** — [aquasecurity/trivy-checks](https://github.com/aquasecurity/trivy-checks) | Rego misconfiguration checks (AWS/Azure/GCP/etc., Kubernetes, Dockerfile) with a `# METADATA` block (title, description, recommended action) | Aqua Security and community | Same | Formerly tfsec/defsec. No AI-agent markers seen. |
| 8 | **ComplianceAsCode content** (SCAP Security Guide) — [ComplianceAsCode/content](https://github.com/ComplianceAsCode/content) | OS and OpenShift hardening rules: `rule.yml` with `title`, `description`, `rationale`, `ocil` (manual check text) plus an OVAL check, usually generated from a typed `template:` with variables | Red Hat, SUSE, Oracle, Canonical and community | Same | Long history (copyright "2012-2017, Red Hat" in LICENSE). Very active (last commit 2026-12-18). |
| 9 | **Checkov** — [bridgecrewio/checkov](https://github.com/bridgecrewio/checkov) | IaC checks: Python checks and declarative YAML "graph checks" with a one-line `name` | Bridgecrew / Palo Alto and community | Same | — |
| 10 | **KICS** — [Checkmarx/kics](https://github.com/Checkmarx/kics) | Rego queries with `metadata.json` (`queryName`, `descriptionText`) and positive/negative fixture files | Checkmarx and community | Same | — |
| 11 | **Cedar examples** — [cedar-policy/cedar-examples](https://github.com/cedar-policy/cedar-examples) and [cedar-policy/cedar-integration-tests](https://github.com/cedar-policy/cedar-integration-tests) | Seven worked authorization use cases with README prose, Cedar policies, schemas, entity stores and ALLOW/DENY request files; plus "handwritten integration tests" | AWS Cedar team | AWS Cedar team | The integration-tests README says the suite is "a mixture of handwritten tests and auto-generated tests"; only `tests/` is handwritten. |
| 12 | **AWS SCP examples** — [aws-samples/service-control-policy-examples](https://github.com/aws-samples/service-control-policy-examples) and [aws-samples/data-perimeter-policy-examples](https://github.com/aws-samples/data-perimeter-policy-examples) | Service control / resource control policy JSON with a per-policy rationale in README tables | AWS solutions architects | Same | — |
| 13 | **PSRule for Azure** — [microsoft/PSRule.Rules.Azure](https://github.com/microsoft/PSRule.Rules.Azure) | Azure IaC rules with a full Markdown doc per rule (Synopsis, Description, Recommendation, Examples) | Microsoft and community | Same | Rule docs carry a `reviewed:` date. |
| 14 | **OpenFGA sample stores** — [openfga/sample-stores](https://github.com/openfga/sample-stores) | 40 relationship-based authorization models with README requirements, tuples and assertions | OpenFGA team (Okta) and community | Same | Relationship-based, not attribute-based. |
| 15 | **Sigma rules** — [SigmaHQ/sigma](https://github.com/SigmaHQ/sigma) | Log detection rules with `description`, named `author`, `date` | Named individual authors | Same | Per-rule `author:` and `date:` fields give the best per-item provenance of any corpus here. Domain is threat detection, not governance. |
| 16 | **Quacky AWS IAM samples** — [vlab-cs-ucsb/quacky](https://github.com/vlab-cs-ucsb/quacky) | Real IAM policies posted by users on AWS forums, plus mutations | AWS forum users | No description; `info.txt` holds only the forum thread URL and sometimes a quote | Formal side is certainly human-written; the natural-language side does not exist in the repo. |
| 17 | **HashiCorp Sentinel** — [hashicorp/terraform-sentinel-policies](https://github.com/hashicorp/terraform-sentinel-policies) | Example Sentinel policies with pass/fail mock tests | HashiCorp | Comments in code | The CIS policy sets are under the Business Source License (not open source). |
| 18 | Smaller or stale: [GoogleCloudPlatform/policy-library](https://github.com/GoogleCloudPlatform/policy-library), [tenable/terrascan](https://github.com/tenable/terrascan), [open-policy-agent/library](https://github.com/open-policy-agent/library), [falcosecurity/rules](https://github.com/falcosecurity/rules), [Azure/Community-Policy](https://github.com/Azure/Community-Policy), [awslabs/aws-config-rules](https://github.com/awslabs/aws-config-rules) | See section 6 | — | — | — |

- Azure README states the repo "contains the direct representation of built-in definitions published to Azure" and sends custom contributions to the Community repo — [Azure/azure-policy README](https://github.com/Azure/azure-policy/blob/master/README.md) **[repo]**
- Kyverno's remote has 18 branches whose names begin `copilot/` (for example `copilot/split-1482-validatingpolicy-main`), seen with `git ls-remote --heads` — [kyverno/policies branches](https://github.com/kyverno/policies/branches) **[repo]**
- Kyverno `release-1.8` last commit: 2022-09-12 ("Bump to Go 1.18 (#392)") — [kyverno/policies release-1.8](https://github.com/kyverno/policies/tree/release-1.8) **[repo]**
- Cedar integration tests: "a mixture of handwritten tests and auto-generated tests produced using our fuzzing infrastructure"; `tests/` is "Handwritten integration tests" — [cedar-integration-tests README](https://github.com/cedar-policy/cedar-integration-tests/blob/main/README.md) **[repo]**
- Quacky `info.txt` example content: a `forums.aws.amazon.com/thread.jspa?threadID=...` URL and one quoted forum sentence — [quacky samples](https://github.com/vlab-cs-ucsb/quacky/tree/master/samples) **[repo]**
- Sigma rules carry `author:` and `date:` per rule, e.g. "author: Florian Roth (Nextron Systems), Jonhnathan Ribeiro, oscd.community, Nasreddine Bencherchali (Nextron Systems)", "date: 2023-02-15" — [proc_creation_win_certutil_download.yml](https://github.com/SigmaHQ/sigma/blob/master/rules/windows/process_creation/proc_creation_win_certutil_download.yml) **[repo]**

### Inferences
- No corpus proves human authorship item by item. The defensible reviewer-facing argument is a dated snapshot: Kyverno `release-1.8` (September 2022) and the Guard registry (frozen March 2024, no agent tooling) are the cleanest. Note that GitHub Copilot was generally available before ChatGPT, so even a 2022 snapshot is "pre-ChatGPT", not provably "pre-AI-assistance" **[memory]** for the Copilot date.
- For any corpus, the full git history can be used to restrict to items first committed before a chosen date; I only verified a dated snapshot for Kyverno.
- A corpus where one description has several independent formal implementations (PSS: Go, Kyverno, Gatekeeper, Kubescape Rego, Kubescape CEL, Trivy) lets a paper report agreement between human-written implementations as a ceiling, which pre-empts the reviewer question "is the gold itself right?".

### Gaps
- I did not check per-file commit dates or commit authors in any repo (shallow clones), so the share of each corpus that is pre-2023 is unknown except for Kyverno `release-1.8`.
- The `AGENTS.md` files in gatekeeper-library and regolibrary show agent tooling is configured; I did not measure how many policies were actually agent-written.

---

## 2. Size, and how long and specific the descriptions are (with verbatim pairs)

### Takeaway
Usable sizes range from about 20 (Pod Security Standards checks) to several thousand (ComplianceAsCode, Azure), but description quality varies more than size: Kyverno descriptions are longest (median about 50 words) and usually end with a sentence stating the exact condition, while Guard, Trivy, Kubescape, KICS and Checkov descriptions are one-liners (median 13–20 words) that name the goal but rarely the exact fields and values.

### Cited Findings

Sizes and description length (word counts computed by me over the description field) **[repo]**:

| Corpus | Policies with a usable description | Description length (words) | Specificity |
|---|---|---|---|
| Kyverno `release-1.13` (2024-09-09) | 459 with description annotation; 358 contain a `validate` rule; 315 non-CEL policy directories plus 133 `-cel` duplicates of the same policies | median 54, p10 27, p90 87 | High: rationale, then "This policy validates that …" |
| Kyverno `release-1.8` (2022-09-12) | 191; 139 validate | median 52, p10 27, p90 81 | High |
| Kyverno `main` (2026-11-27) | 207 (134 ValidatingPolicy, 53 MutatingPolicy, 10 GeneratingPolicy, 5 DeletingPolicy, 5 ImageValidatingPolicy) | median 51, p10 28, p90 79 | High |
| AWS Guard rules registry | 209 `.guard` rules; 193 with test files | "Description" line: median 13, p10 7, p90 20 — but each rule also has a "Scenarios" block stating PASS/FAIL conditions in prose | Medium alone, high with Scenarios |
| Azure built-ins | 5,228 definitions; 3,564 `BuiltIn` + 1,664 `Static`; 583 deprecated; **718** are non-deprecated, control-plane, audit/deny-capable; **458** of those use only plain field conditions | all: median 21, p10 6, p90 52; the 718 subset: median 37.5, p10 18, p90 64 | Medium: rationale-heavy, condition often implied |
| Gatekeeper library | 49 templates (30 general, 19 pod-security-policy) | median 20, min 7, max 104 | Medium to high; parameters described in the CRD schema |
| Kubescape regolibrary | 295 control JSON files, 310 rule directories; 125 controls have a `test` field describing the check | control `description`: median 17 | Medium; many per-rule `description` fields are empty |
| Kubescape CEL library | 73 control directories (72 with tests) | uses the control text above | Medium |
| Pod Security Standards / PSA | 20 check files | Rule comment: one sentence plus explicit "Restricted Fields" and "Allowed Values" lists | Very high — fully determines the check |
| Trivy checks | 563 (366 cloud, 169 Kubernetes, 28 Docker) | median 19, p10 9, p90 49 | Low to medium: mostly rationale |
| ComplianceAsCode | 2,614 `rule.yml`; 1,721 of the 2,563 under `linux_os` and `applications` declare a typed `template:`; 416 OpenShift rules | multi-sentence description + rationale + OCIL check text | High (the description often quotes the exact config line) |
| Checkov | 196 Terraform YAML graph checks (256 YAML graph checks over all frameworks); about 1,000 Python resource checks | one-line `name` | Low |
| KICS | 1,840 queries with `metadata.json` | one-sentence `descriptionText` | Low |
| Cedar examples | 7 use cases; 69 `permit`/`forbid` statements in `cedar-example-use-cases`, counting static and templated variants separately (15 + 9 + 6 + 2 + 3 + 12 hotel + 22 sales) | README sections of several paragraphs; some policies carry a "Rule 1a: …" comment | High for use-case rules, but one README covers many policies |
| Cedar integration tests (handwritten) | 28 JSON test files, 78 requests | one-line scenario comment per policy file, one-line description per request | Medium |
| AWS SCP examples | 63 JSON policies in 9 categories | README table "Rationale" column, 1–3 sentences | Medium |
| AWS data perimeter examples | 33 JSON policies | README prose | not measured |
| PSRule for Azure | 544 rule docs (`docs/en/rules`); 334 PowerShell `Rule` definitions and 207 YAML rules | Synopsis (1 sentence) + Description (paragraph) + Recommendation + Examples | High |
| OpenFGA sample stores | 40 stores | README "Requirements" bullet lists | High at model level |
| Sigma | 3,163 in `rules/`, 475 emerging-threats, 141 threat-hunting | median 17, p10 8, p90 46 | Low: "Detects …" without the strings matched |
| Quacky | 765 JSON files under `samples`; 61 under the `iam`, `ec2`, `manual_s3`, `benchmark` folders; 113 `info.txt` | none | none |
| Falco | 96 rules (25 stable, 32 incubating, 39 sandbox) | multi-sentence `desc` | Medium |
| Sentinel (terraform-sentinel-policies) | 111 `.sentinel` policy files (excluding tests and mocks) | code comments | not measured |
| GCP policy-library | 85 constraint templates | one-liners in `docs/index.md` | Low |
| Terrascan | 790 rule JSON files, 330 Rego files | one-line `description` | Low |

Verbatim example pairs **[repo]** (description, then the core condition):

**Kyverno** — [require-ro-rootfs](https://github.com/kyverno/policies/blob/release-1.13/best-practices/require-ro-rootfs/require-ro-rootfs.yaml)
- Description: "A read-only root file system helps to enforce an immutable infrastructure strategy; the container only needs to write on the mounted volume that persists the state. An immutable root filesystem can also prevent malicious binaries from writing to the host system. This policy validates that containers define a securityContext with `readOnlyRootFilesystem: true`."
- Formal: `match: kinds: [Pod]`; `validate.pattern: spec.containers[]: securityContext: readOnlyRootFilesystem: true`

**Kyverno** — [disallow-host-ports-range](https://github.com/kyverno/policies/blob/release-1.13/pod-security/baseline/disallow-host-ports-range/disallow-host-ports-range.yaml)
- Description: "Access to host ports allows potential snooping of network traffic and should not be allowed by requiring host ports be undefined (recommended) or at minimum restricted to a known list. This policy ensures the `hostPort` field, if defined, is set to either a port in the specified range or to a value of zero. …"
- Formal: deny when `request.object.spec.[ephemeralContainers, initContainers, containers][].ports[].hostPort` is `AnyNotIn 5000-6000` and `AnyNotIn [0]`. Note the description says "the specified range" but never states 5000–6000.

**Kyverno (CEL, main)** — [disallow-latest-tag](https://github.com/kyverno/policies/tree/main/best-practices-vpol/disallow-latest-tag)
- Description: "The ':latest' tag is mutable and can lead to unexpected errors if the image changes. A best practice is to use an immutable tag that maps to a specific version of an application Pod. This policy validates that the image specifies a tag and that it is not called `latest`."

**AWS Guard** — [s3_bucket_versioning_enabled.guard](https://github.com/aws-cloudformation/aws-guard-rules-registry/blob/main/rules/aws/amazon_s3/s3_bucket_versioning_enabled.guard)
- Description: "Checks if versioning is enabled for your S3 buckets." Scenarios: "b) PASS: when all S3 resources Versioning Configuration status is set to Enabled; c) FAIL: when all S3 resources have Versioning Configuration status property not set or set to Suspended"
- Formal: `%s3_buckets_versioning_enabled.Properties.VersioningConfiguration exists` and `….VersioningConfiguration.Status == 'Enabled'` over `Resources.*[ Type == 'AWS::S3::Bucket' … ]`

**Azure** — [ServiceBusNamespaces-TLS_Audit.json](https://github.com/Azure/azure-policy/tree/master/built-in-policies/policyDefinitions/Network)
- Name: "Azure Service Bus namespaces should be running TLS version 1.2 or newer". Description: "Setting the minimum TLS version to 1.2 or newer improves security by ensuring your Azure Service Bus namespace can only be accessed from clients using TLS 1.2 or newer. …"
- Formal: `allOf[ type == "Microsoft.ServiceBus/namespaces", anyOf[ minimumTlsVersion exists false, minimumTlsVersion less "1.2" ] ]` → effect parameter (audit/deny)

**Azure** — [ElasticSan PublicNetworkAccess_Audit.json](https://github.com/Azure/azure-policy/tree/master/built-in-policies/policyDefinitions/ElasticSan)
- Description: "Disable public network access for your ElasticSan so that it's not accessible over the public internet. This can reduce data leakage risks."
- Formal: `allOf[ type == "Microsoft.ElasticSan/elasticSans", publicNetworkAccess notEquals "Disabled" ]`

**Azure (under-determined example)** — [FunctionApp_AuditHTTP_Audit.json](https://github.com/Azure/azure-policy/tree/master/built-in-policies/policyDefinitions/App%20Service)
- Name: "Function apps should only be accessible over HTTPS". Description: "Use of HTTPS ensures server/service authentication and protects data in transit from network layer eavesdropping attacks."
- Formal: `type == "Microsoft.Web/sites"` and `kind contains "functionapp"` and `kind notContains "workflowapp"` and `kind notContains "azurecontainerapps"` and (`httpsOnly` missing or false). The scoping by `kind` is not recoverable from the text.

**Gatekeeper** — [httpsonly/template.yaml](https://github.com/open-policy-agent/gatekeeper-library/blob/master/library/general/httpsonly/template.yaml)
- Description: "Requires Ingress resources to be HTTPS only. Ingress resources must include the `kubernetes.io/ingress.allow-http` annotation, set to `false`. By default a valid TLS {} configuration is required, this can be made optional by setting the `tlsOptional` parameter to `true`."
- Formal (Rego): violation when kind is Ingress and not (`spec.tls` non-empty and annotation `kubernetes.io/ingress.allow-http == "false"`), with a `tlsOptional` branch.

**Gatekeeper** — [requiredlabels/template.yaml](https://github.com/open-policy-agent/gatekeeper-library/blob/master/library/general/requiredlabels/template.yaml)
- Description: "Requires resources to contain specified labels, with values matching provided regular expressions."

**Kubescape** — control C-0009 in [regolibrary/controls](https://github.com/kubescape/regolibrary/tree/master/controls) and [cel-admission-library/controls/C-0009](https://github.com/kubescape/cel-admission-library/tree/main/controls)
- Description: "CPU and memory resources should have a limit set for every container or a namespace to prevent resource exhaustion. This control identifies all the pods without resource limit definitions by checking their yaml definition file as well as their namespace LimitRange objects. …" Test field: "Check for each container if there is a 'limits' field defined for both cpu and memory"
- Formal (CEL): `variables.containers.all(container, has(container.resources) && has(container.resources.limits) && has(container.resources.limits.memory) && has(container.resources.limits.cpu))`

**Pod Security Standards** — [check_hostPorts.go](https://github.com/kubernetes/pod-security-admission/blob/master/policy/check_hostPorts.go)
- Text: "HostPort ports must be forbidden. Restricted Fields: spec.containers[*].ports[*].hostPort, spec.initContainers[*].ports[*].hostPort. Allowed Values: undefined/0"

**Trivy** — [enable_versioning.rego](https://github.com/aquasecurity/trivy-checks/blob/main/checks/cloud/aws/s3/enable_versioning.rego)
- Title: "S3 Data should be versioned". Description: "Versioning in Amazon S3 is a means of keeping multiple variants of an object in the same bucket. …"
- Formal: `deny contains res if { some bucket in input.aws.s3.buckets; not bucket.versioning.enabled.value; … }`

**ComplianceAsCode** — [sshd_disable_root_login/rule.yml](https://github.com/ComplianceAsCode/content/blob/master/linux_os/guide/services/ssh/ssh_server/sshd_disable_root_login/rule.yml)
- Description: "The root user should never be allowed to login to a system directly over a network. To disable root login via SSH, add or correct the following line in {{{ sshd_config_file() }}} `PermitRootLogin no`"
- Formal: `template: name: sshd_lineinfile; vars: parameter: PermitRootLogin, value: 'no', datatype: string`

**Checkov** — graph check `CKV2_AWS_53` in [checkov/terraform/checks/graph_checks/aws](https://github.com/bridgecrewio/checkov/tree/main/checkov/terraform/checks/graph_checks/aws)
- Name: "Ensure AWS API gateway request is validated"
- Formal: `cond_type: attribute; resource_types: [aws_api_gateway_method]; attribute: request_validator_id; operator: exists`

**KICS** — [s3_bucket_without_versioning](https://github.com/Checkmarx/kics/tree/master/assets/queries/terraform/aws/s3_bucket_without_versioning)
- `descriptionText`: "S3 bucket should have versioning enabled"; formal: Rego over `input.document[i].resource.aws_s3_bucket[bucketName]`.

**Cedar** — [tax_preparer](https://github.com/cedar-policy/cedar-examples/tree/main/cedar-example-use-cases/tax_preparer)
- README: "A `Professional` needs to access a `Client`'s `Document` … 1. That the `Professional` has been granted access to the document. This could be because a. she belongs to an _organization_ whose features (service line, location, etc.) are a match for features of the `Document` …"
- Formal: `permit(principal, action == Taxpreparer::Action::"viewDocument", resource) when { principal.assigned_orgs.contains({organization: resource.owner.organization, serviceline: resource.serviceline, location: resource.location}) };`
- README test narration: "Alice requests access to ABC -- this time the request is denied because rule 2 is not satisfied: the provided consent does not include Alice's location"

**Cedar integration test** — [tests/example_use_cases/policies_2a.cedar](https://github.com/cedar-policy/cedar-integration-tests/tree/main/tests/example_use_cases)
- "Scenario 2A: Anyone in a given group can view a given photo" → `permit(principal in UserGroup::"jane_friends", action == Action::"view", resource == Photo::"VacationPhoto94.jpg");` with request "alice should be able to view the photo" → `"decision": "allow"`.

**AWS SCP** — [Enforce-30-days-for-KMS-deletion.json](https://github.com/aws-samples/service-control-policy-examples/blob/main/Protect-cloud-platform-resource/Enforce-30-days-for-KMS-deletion.json)
- Rationale: "Safeguards production KMS keys by enforcing a minimum 30-day cooldown period before key deletion. …"
- Formal: `Effect: Deny, Action: kms:ScheduleKeyDeletion, Resource: *, Condition: NumericLessThan: kms:ScheduleKeyDeletionPendingWindowInDays: "30"`

**Sigma** — [proc_creation_win_certutil_download.yml](https://github.com/SigmaHQ/sigma/blob/master/rules/windows/process_creation/proc_creation_win_certutil_download.yml)
- Description: "Detects the execution of certutil with certain flags that allow the utility to download files."
- Formal: `Image|endswith '\certutil.exe' or OriginalFileName 'CertUtil.exe'`; `CommandLine|contains ['urlcache ', 'verifyctl ', 'URL ']`; `CommandLine|contains 'http'`; `condition: all of selection_*`

### Inferences
- "Is the formal policy determined by the description?" — my reading of the samples: yes for Pod Security Standards, most ComplianceAsCode templated rules, Guard rules when the Scenarios block is included, and most Kyverno validate policies; partly for Azure (the main property is recoverable, the resource `kind` filters, default parameter values and "missing counts as non-compliant" conventions are not); no for Sigma, Trivy, KICS, Checkov and Terrascan one-liners.
- Parameter values are the recurring leak: Kyverno's "the specified range" (actually 5000–6000), Azure's `[parameters('listOfAllowedSKUs')]`, Gatekeeper constraint parameters. A fair evaluation must either supply parameter values with the description or score the policy modulo parameters.
- For Azure, restricting to the 458 plain-condition, audit/deny, non-deprecated definitions is the natural benchmark subset; the 1,664 `Static` definitions are "Regulatory Compliance" entries with no evaluable rule and must be excluded.

### Gaps
- I judged determinacy by reading about 30 pairs, not by a systematic annotation. A solo researcher should measure it (for example: can a careful reader write the condition from the description alone, on a random 50).
- Guard "Scenarios" block length was not measured separately.
- Checkov has longer prose in its hosted policy documentation; I did not locate an openly licensed copy.

---

## 3. Formal language, and difficulty of translating to quantifier-free logic over typed attributes

### Takeaway
Azure Policy JSON, Checkov YAML checks, ComplianceAsCode templates, AWS SCP/IAM conditions and Sigma detections are already close to quantifier-free formulas over named attributes; Kubernetes admission corpora (Kyverno, Gatekeeper, Kubescape, PSS) almost always quantify over the containers array, so they need bounded-quantifier expansion; Rego-based and Python/PowerShell/Go corpora need per-rule manual or semantic translation.

### Cited Findings

| Corpus | Language | Translation to quantifier-free typed logic | Evidence |
|---|---|---|---|
| Azure built-ins | Azure Policy JSON: `allOf`/`anyOf`/`not` over `field` with `equals`, `notEquals`, `in`, `notIn`, `exists`, `like`, `contains`, `less`, `greater` | **Easy** for 458 of 718: Boolean combination of comparisons on aliases. 168 of the 718 use `count` (array quantification), 156 use template functions other than `parameters()`. Operator frequencies in the 718: `equals` 1,752, `exists` 386, `notEquals` 446, `in` 143, `notIn` 130, `like` 117, `contains` 96, `less` 95, `greater` 161, `count` 259. String `less "1.2"` on version strings needs care. | [repo] [policyDefinitions](https://github.com/Azure/azure-policy/tree/master/built-in-policies/policyDefinitions) |
| Checkov YAML | Declarative: `cond_type: attribute`, `operator: exists/equals/…`, `and`/`or`, plus `connection` conditions between resources | **Easy** for attribute conditions; connection conditions are relational | [repo] [graph_checks](https://github.com/bridgecrewio/checkov/tree/main/checkov/terraform/checks/graph_checks) |
| ComplianceAsCode | Typed templates (`sshd_lineinfile`, `sysctl`, `file_permissions`, `package_removed`, `yamlfile_value`, `sebool` …) expanding to OVAL | **Easy** at template level: each is "setting X has value V". Top templates: `sebool` 296, `yamlfile_value` 187, `file_permissions` 132, `file_owner` 123, `file_groupowner` 117, `package_removed` 91, `package_installed` 86, `sysctl` 82 | [repo] [rule.yml files](https://github.com/ComplianceAsCode/content/tree/master/linux_os/guide) |
| AWS SCP / IAM | IAM JSON: Effect, Action (with wildcards), Resource (ARN patterns), Condition operators | **Medium**: quantifier-free but needs string-pattern (glob) reasoning; Quacky already encodes IAM to SMT | [repo] [SCP examples](https://github.com/aws-samples/service-control-policy-examples), [quacky](https://github.com/vlab-cs-ucsb/quacky) |
| Sigma | YAML selections (`field|modifier: values`) plus a Boolean `condition` | **Easy–medium**: Boolean over string predicates (`contains`, `endswith`, regex); `1 of selection_*` is finite | [repo] [sigma rules](https://github.com/SigmaHQ/sigma/tree/master/rules) |
| AWS Guard | Guard DSL: filters over `Resources.*[ Type == … ]`, clauses `exists`, `==`, `in`, `!empty` | **Medium**: per-resource clauses are attribute comparisons; the outer "all resources of type T" is a universal over a template, which disappears if each resource is one case | [repo] [rules](https://github.com/aws-cloudformation/aws-guard-rules-registry/tree/main/rules/aws) |
| Kyverno (ClusterPolicy) | YAML `pattern` / `deny.conditions` with JMESPath; 1.13 also has CEL variants | **Medium**: patterns over `spec.containers[]` are universal over an array; 67 of 459 (1.13) call external data (`apiCall`, ConfigMap, image registry) and must be dropped | [repo] [release-1.13](https://github.com/kyverno/policies/tree/release-1.13) |
| Kyverno (`main`) | CEL `ValidatingPolicy` etc. | **Medium**: CEL `all`/`exists` macros over containers; 21 of 207 use external lookups (`resource.List`, `http`, etc.) | [repo] [main](https://github.com/kyverno/policies) |
| Kubescape CEL library | CEL `ValidatingAdmissionPolicy` | **Medium**: same container quantification | [repo] [controls](https://github.com/kubescape/cel-admission-library/tree/main/controls) |
| Pod Security Standards | Prose tables; reference implementation in Go | **Medium**: every rule is "for all containers, field ∈ allowed set"; finite sets of enum values | [repo] [policy/](https://github.com/kubernetes/pod-security-admission/tree/master/policy) |
| Cedar | Cedar (`permit`/`forbid`, `when`/`unless`, entity hierarchy `in`, sets, records) | **Medium**: Cedar has a published SMT encoding; hierarchy membership needs the entity graph as extra relations; templates and `contains` on sets of records appear | [repo] [cedar-examples](https://github.com/cedar-policy/cedar-examples/tree/main/cedar-example-use-cases) |
| Gatekeeper, Trivy, Kubescape Rego, KICS, Terrascan, GCP policy-library | Rego | **Hard in general**: helper rules, comprehensions, `sprintf`, library imports; Gatekeeper templates are parameterised (the policy is template + constraint); 5 of 49 Gatekeeper templates read `data.inventory` or external data; Trivy checks run on Trivy's normalised cloud state, not on raw IaC | [repo] [gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library/tree/master/library), [trivy-checks](https://github.com/aquasecurity/trivy-checks/tree/main/checks) |
| OpenFGA | Relationship models (Zanzibar-style) | **Hard / different shape**: graph reachability, not attribute logic | [repo] [sample-stores](https://github.com/openfga/sample-stores) |
| Falco | Condition language over syscall event fields with macros and lists | **Medium–hard**: deep macro expansion; event streams | [repo] [falco_rules.yaml](https://github.com/falcosecurity/rules/tree/main/rules) |
| PSRule for Azure, awslabs Config rules, Checkov Python checks, Sentinel | PowerShell / Python / Sentinel code | **Hard**: general-purpose code; PSRule's 207 YAML rules are declarative and easier | [repo] [PSRule rules](https://github.com/microsoft/PSRule.Rules.Azure/tree/main/src/PSRule.Rules.Azure/rules) |

### Inferences
- If "decide concrete cases" is the metric (gold type b), the formal language of the corpus matters little: only the description, the test inputs and the expected outcomes are needed. That makes Rego corpora with good tests (Gatekeeper, Kubescape, Trivy) usable without translating Rego.
- If "equivalence with the human formal policy" is the metric (gold type a), Azure's plain subset is the only large corpus that maps almost one-to-one onto quantifier-free typed logic.
- Container-array quantification can be handled by evaluating per container and aggregating with a fixed "all" — a bounded expansion a reviewer will accept if stated.

### Gaps
- I did not attempt an actual mechanical translation of any corpus, so the "easy/medium/hard" grades are judgements from reading samples and operator counts.
- The share of Guard rules that use cross-resource references was not measured.

---

## 4. Do test cases with expected outcomes ship with each policy, and how many?

### Takeaway
Yes for most Kubernetes and IaC corpora — Kyverno (about 3,300 labelled resources on `release-1.13`), Kubescape (about 3,100 across both libraries), Guard (942 PASS/FAIL cases), Gatekeeper (270), Trivy (1,228 good/bad snippets plus 1,935 Rego tests), KICS, Checkov, ComplianceAsCode and Pod Security Admission (4,841 fixtures) — and notably **no** for Azure built-ins, the largest and most logic-friendly corpus.

### Cited Findings

| Corpus | Test artefact | Count | Evidence |
|---|---|---|---|
| Kyverno `release-1.13` | `.kyverno-test/kyverno-test.yaml` listing resources with `result: pass/fail/skip` | 353 test files; **1,689 pass, 1,650 fail**, 51 skip resource-level expectations; 303 validate policies have a test directory | [repo] [example](https://github.com/kyverno/policies/tree/release-1.13/best-practices/require-ro-rootfs) |
| Kyverno `release-1.8` | same | 144 test files; 700 pass, 675 fail, 45 skip | [repo] [release-1.8](https://github.com/kyverno/policies/tree/release-1.8) |
| Kyverno `main` | same, plus 216 Chainsaw end-to-end tests | 174 test documents; 1,033 pass, 996 fail, 60 skip, 2 error | [repo] [main](https://github.com/kyverno/policies) |
| Gatekeeper library | `suite.yaml` (gator) + `samples/*/example_allowed*.yaml`, `example_disallowed*.yaml`, `constraint.yaml` | 49 suites, **270 cases: 134 expect no violation, 136 expect violations**; 332 sample YAML files | [repo] [httpsonly/suite.yaml](https://github.com/open-policy-agent/gatekeeper-library/blob/master/library/general/httpsonly/suite.yaml) |
| Kubescape regolibrary | `rules/<rule>/test/<case>/input` + `expected.json` | **1,860 cases: 705 expect no alert, 1,155 expect alerts** | [repo] [rules](https://github.com/kubescape/regolibrary/tree/master/rules) |
| Kubescape CEL library | `controls/<id>/tests.json` with `expected: pass/fail` | 72 controls; **581 pass, 690 fail**, 1 warn | [repo] [controls](https://github.com/kubescape/cel-admission-library/tree/main/controls) |
| AWS Guard registry | `tests/*_tests.yml` with `expectations: rules: <RULE>: PASS/FAIL/SKIP` | 193 test files; **366 PASS, 576 FAIL**, 811 SKIP expectation lines | [repo] [example tests](https://github.com/aws-cloudformation/aws-guard-rules-registry/blob/main/rules/aws/amazon_s3/tests/s3_bucket_versioning_enabled_tests.yml) |
| Pod Security Admission | `test/testdata/{baseline,restricted}/v1.N/{pass,fail}/*.yaml` | **4,841 fixtures (1,167 pass, 3,674 fail)** over versions v1.0–v1.38; at v1.38: baseline 15 pass / 34 fail, restricted 25 pass / 78 fail | [repo] [testdata](https://github.com/kubernetes/pod-security-admission/tree/master/test/testdata) |
| Trivy checks | `*_test.rego` unit tests; `*.yaml` example files with `good:` / `bad:` Terraform and CloudFormation snippets | 540 test files with 1,935 `test_` rules; 393 example files with **615 good, 613 bad** snippets | [repo] [enable_versioning.yaml](https://github.com/aquasecurity/trivy-checks/blob/main/checks/cloud/aws/s3/enable_versioning.yaml) |
| KICS | `test/positive*.{tf,yaml,…}`, `test/negative*`, `positive_expected_result.json` | 6,825 positive and 4,098 negative fixture files over 1,840 queries | [repo] [query folder](https://github.com/Checkmarx/kics/tree/master/assets/queries/terraform/aws/s3_bucket_without_versioning) |
| Checkov | `tests/terraform/graph/checks/resources/<check>/main.tf` + `expected.yaml` (`pass:` / `fail:` resource lists) | 202 `expected.yaml` for graph checks; Python checks have similar fixtures (not counted) | [repo] [tests](https://github.com/bridgecrewio/checkov/tree/main/tests/terraform/graph/checks/resources) |
| ComplianceAsCode | `tests/*.pass.sh`, `*.fail.sh` scenario scripts that put a machine into a state | **1,784 pass, 2,332 fail** scripts | [repo] [content](https://github.com/ComplianceAsCode/content) |
| Cedar examples | `ALLOW/*.json`, `DENY/*.json` request files with entities | **49 ALLOW, 23 DENY** request files across 7 use cases | [repo] [cedar-example-use-cases](https://github.com/cedar-policy/cedar-examples/tree/main/cedar-example-use-cases) |
| Cedar integration tests | JSON with `requests[].decision` | 78 handwritten requests (40 allow, 38 deny); large auto-generated corpus in `corpus-tests.tar.gz` (fuzzer-made, not human) | [repo] [tests](https://github.com/cedar-policy/cedar-integration-tests/tree/main/tests) |
| OpenFGA sample stores | `store.fga.yaml` with `check` assertions | roughly 1,000 `true` and 600 `false` assertion lines (rough grep count) | [repo] [github store](https://github.com/openfga/sample-stores/tree/main/stores/github) |
| Sentinel | `test/<policy>/pass*.hcl`, `fail*.hcl` with mocks | 225 test files (103 pass, 121 fail) | [repo] [terraform-sentinel-policies](https://github.com/hashicorp/terraform-sentinel-policies) |
| PSRule for Azure | Pester tests | 808 `It` blocks | [repo] [tests](https://github.com/microsoft/PSRule.Rules.Azure/tree/main/tests/PSRule.Rules.Azure.Tests) |
| Sigma | `regression_data/**/info.yml` with an `.evtx` log and `match_count` | 475 `info.yml`; the one I opened had only a "Positive Detection Test" | [repo] [regression_data](https://github.com/SigmaHQ/sigma/tree/master/regression_data) |
| GCP policy-library | `validator/*_test.rego` + fixtures | 85 test files | [repo] [validator](https://github.com/GoogleCloudPlatform/policy-library/tree/main/validator) |
| **Azure built-ins** | **none** for policy rules (only a JS test for the samples folder and 3 `BuiltInPolicyTest` versioning stubs) | 0 | [repo] [azure-policy](https://github.com/Azure/azure-policy) |
| AWS SCP examples, Quacky, Falco, Terrascan | none found in repo | 0 | [repo] |

### Inferences
- The Kyverno, Guard, Gatekeeper and Kubescape test sets are nearly balanced between pass and fail, which is what a decision benchmark needs; Pod Security Admission and KICS are skewed toward failing cases.
- For Azure, gold of type (b) would have to be generated by evaluating the human-written rule on synthesised resources. That is legitimate (the oracle is the human policy) but a reviewer may note the test inputs are synthetic; pair it with a corpus that has human-written tests.
- ComplianceAsCode tests are shell scripts that mutate an OS, so using them as cases requires either executing them in containers or parsing the script into an attribute state — costly for a solo researcher.
- Guard's 811 SKIP expectations are "rule not applicable" cases — useful if the system has an explicit not-applicable outcome, otherwise drop them.

### Gaps
- Counts of pass/fail are at the granularity each repo uses (resource-level for Kyverno, case-level for Gatekeeper, expectation lines for Guard); I did not deduplicate or run any test suite.
- I did not find any IAM policy-simulator fixture set (requests with expected allow/deny for published IAM policies).
- Whether Sigma regression data includes negative (non-matching) logs was not established.

---

## 5. Is there a typed vocabulary / schema of attributes?

### Takeaway
Kubernetes corpora inherit the Kubernetes OpenAPI schema, Cedar examples ship explicit schemas, Guard rules sit on CloudFormation resource-type schemas, and Gatekeeper templates declare a typed parameter schema; Azure aliases and Terraform provider schemas exist but live outside the policy repos.

### Cited Findings
- Cedar examples: 19 `*.cedarschema*` files alongside 20 `.cedar` policy files; each use case has `policies.cedarschema` and `entities.json` — [cedar-example-use-cases](https://github.com/cedar-policy/cedar-examples/tree/main/cedar-example-use-cases) **[repo]**
- Gatekeeper: each ConstraintTemplate has `spec.crd.spec.validation.openAPIV3Schema` typing its parameters (e.g. `tlsOptional: type: boolean`) — [httpsonly template](https://github.com/open-policy-agent/gatekeeper-library/blob/master/library/general/httpsonly/template.yaml) **[repo]**
- Azure: the policy `field` values are aliases such as `Microsoft.ServiceBus/namespaces/minimumTlsVersion`; the README describes aliases as mapping "to the paths in different API versions for a given resource type"; parameters carry `type`, `allowedValues`, `defaultValue` — [Azure/azure-policy README](https://github.com/Azure/azure-policy/blob/master/README.md) **[repo]**
- Trivy: checks declare `schemas: - input: schema["cloud"]` (366 checks), `schema["kubernetes"]` (168) or `schema["dockerfile"]` (28) — [trivy-checks](https://github.com/aquasecurity/trivy-checks/tree/main/checks) **[repo]**; the schema JSON files are not in this repo
- ComplianceAsCode: templates take typed variables, e.g. `datatype: string` in `sshd_lineinfile` — [rule.yml](https://github.com/ComplianceAsCode/content/blob/master/linux_os/guide/services/ssh/ssh_server/sshd_disable_root_login/rule.yml) **[repo]**
- Pod Security Standards: each rule lists the exact field paths and allowed values — [check_hostPorts.go](https://github.com/kubernetes/pod-security-admission/blob/master/policy/check_hostPorts.go) **[repo]**
- AWS SCP example uses typed condition keys with typed operators (`NumericLessThan` on `kms:ScheduleKeyDeletionPendingWindowInDays`) — [example](https://github.com/aws-samples/service-control-policy-examples/blob/main/Protect-cloud-platform-resource/Enforce-30-days-for-KMS-deletion.json) **[repo]**
- Sigma has `tests/logsource.json` in the repo — [tests](https://github.com/SigmaHQ/sigma/tree/master/tests) **[repo]** (file seen, not opened)

### Inferences
- Kubernetes OpenAPI, CloudFormation resource-provider schemas, Terraform provider schemas, the AWS service authorization reference (condition keys and types) and Azure alias lists are all publicly downloadable typed vocabularies **[memory]** — not opened in this session.
- A typed attribute vocabulary can also be induced from the test fixtures themselves (the union of fields used in pass/fail resources), which keeps the pipeline self-contained.

### Gaps
- I did not download or verify any of the external schema sources (Kubernetes OpenAPI, CloudFormation schemas, Azure alias export, Trivy's cloud schema).

---

## 6. Licence, exact download URL, last activity

### Takeaway
All top candidates are under permissive licences (Apache-2.0, MIT or BSD-3-Clause) and were active within the last weeks, except the Guard registry (last commit March 2024) and several stale or archived repos; licences to avoid or handle carefully are CIS Benchmark text (CC BY-NC-SA), HashiCorp's CIS Sentinel sets (Business Source License), Semgrep rules (custom licence) and Sigma (Detection Rule License).

### Cited Findings

| Corpus | Licence | Download | Last commit (default branch) |
|---|---|---|---|
| Kyverno policies | Apache-2.0 | `git clone https://github.com/kyverno/policies` (branches `release-1.8` … `release-1.20`, `main`) | 2026-11-27 (main); 2024-09-09 (release-1.13); 2022-09-12 (release-1.8) |
| AWS Guard rules registry | Apache-2.0 | https://github.com/aws-cloudformation/aws-guard-rules-registry | 2024-03-22 |
| Azure built-ins | MIT | https://github.com/Azure/azure-policy (`built-in-policies/policyDefinitions`) | 2026-12-05 |
| Gatekeeper library | Apache-2.0 | https://github.com/open-policy-agent/gatekeeper-library (`library/`) | 2026-12-14 |
| Kubescape regolibrary | Apache-2.0 | https://github.com/kubescape/regolibrary | 2026-12-19 |
| Kubescape CEL library | Apache-2.0 | https://github.com/kubescape/cel-admission-library | 2026-12-17 |
| Pod Security Admission (code + fixtures) | Apache-2.0 | https://github.com/kubernetes/pod-security-admission | 2026-12-17 |
| Pod Security Standards text | CC-BY-4.0 (kubernetes/website licence per GitHub API) | https://github.com/kubernetes/website | not checked |
| Trivy checks | MIT | https://github.com/aquasecurity/trivy-checks | 2026-12-15 |
| ComplianceAsCode | BSD-3-Clause | https://github.com/ComplianceAsCode/content | 2026-12-18 |
| Checkov | Apache-2.0 | https://github.com/bridgecrewio/checkov | 2026-12-13 |
| KICS | Apache-2.0 | https://github.com/Checkmarx/kics | 2026-12-15 |
| Cedar examples | Apache-2.0 | https://github.com/cedar-policy/cedar-examples | 2026-11-03 |
| Cedar integration tests | Apache-2.0 | https://github.com/cedar-policy/cedar-integration-tests | 2026-12-16 |
| AWS SCP examples | docs CC BY-SA 4.0; sample code MIT-0 (LICENSE-SUMMARY) | https://github.com/aws-samples/service-control-policy-examples | 2026-11-30 |
| AWS data perimeter examples | CC BY-SA 4.0 + sample-code licence | https://github.com/aws-samples/data-perimeter-policy-examples | 2026-12-17 |
| PSRule for Azure | MIT | https://github.com/microsoft/PSRule.Rules.Azure | 2026-11-19 |
| OpenFGA sample stores | Apache-2.0 | https://github.com/openfga/sample-stores | 2026-10-09 |
| Sigma | Detection Rule License (DRL) 1.1 | https://github.com/SigmaHQ/sigma | 2026-12-19 |
| Quacky | BSD-style, "Copyright (c) 2015, The Regents of the University of California" | https://github.com/vlab-cs-ucsb/quacky | 2026-05-11 |
| terraform-sentinel-policies | MPL-2.0 | https://github.com/hashicorp/terraform-sentinel-policies | 2026-02-20 |
| HashiCorp CIS policy set for AWS | **Business Source License** | https://github.com/hashicorp/policy-library-CIS-Policy-Set-for-AWS-Terraform | 2026-11-18 |
| Falco rules | Apache-2.0 | https://github.com/falcosecurity/rules | 2026-10-22 |
| Azure Community-Policy | MIT; 572 `azurepolicy.json` | https://github.com/Azure/Community-Policy | 2026-12-16 |
| awslabs Config rules | CC0-1.0; 113 Python rule folders with tests, 125 conformance packs | https://github.com/awslabs/aws-config-rules | 2026-12-07 |
| GCP policy-library | Apache-2.0 | https://github.com/GoogleCloudPlatform/policy-library | **2023-06-20 (stale)** |
| OPA library | Apache-2.0 | https://github.com/open-policy-agent/library | **2023-10-16 (stale)** |
| Terrascan | Apache-2.0 | https://github.com/tenable/terrascan | 2025-11-20, commit message "Added archival messages" |
| Semgrep rules | "Semgrep Rules License v1.0" (custom; terms not read) | https://github.com/semgrep/semgrep-rules | not checked |

All rows **[repo]** (LICENSE file header and `git log -1`), except the kubernetes/website licence, which is from the GitHub licence API.

- CIS Benchmarks PDFs are under CC BY-NC-SA 4.0 and CIS Controls under CC BY-NC-ND 4.0 — [CIS terms of use for non-member products](https://www.cisecurity.org/terms-of-use-for-non-member-cis-products) **[snippet]**
- The archived [awsdocs/iam-user-guide](https://github.com/awsdocs/iam-user-guide) repository now holds only a README, LICENSE and CONTRIBUTING file; its README says "This repository is archived, read-only, and no longer updated" **[repo]**
- The live AWS page "Example IAM identity-based policies" lists at least 62 example policies, each with a one-line description such as "Denies access to AWS based on the requested Region." and "Allows full S3 access, but explicitly denies access to the Production bucket if the administrator has not signed in using MFA within the last thirty minutes" — [AWS IAM User Guide](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_examples.html) **[page]**; no licence statement was visible on the fetched page

### Inferences
- Kubescape control text that reproduces CIS Kubernetes Benchmark wording, and HashiCorp's CIS docs, inherit the CIS non-commercial restriction risk; prefer controls not sourced from CIS.
- Sigma's DRL requires attribution to rule authors; fine for research, but it is not an OSI licence.
- The AWS IAM example policies are the best human-written description/policy pairs for IAM, but without a clear open licence on the current docs they are risky to redistribute; evaluate on them without re-hosting, or use the CC BY-SA/MIT-0 `aws-samples` repos instead.

### Gaps
- Licence terms of Semgrep Rules License v1.0 and DRL 1.1 were not read in full.
- The current licence of AWS documentation content was not established.
- I did not confirm the CIS licence on cisecurity.org directly (snippet only).

---

## 7. Prior use as an ML/NLP benchmark, and whether the recent benchmarks have human-written natural language

### Takeaway
I found no peer-reviewed benchmark that uses Azure built-ins, the Guard registry, the Gatekeeper library or Kubescape as natural-language-to-policy gold; the benchmarks that do exist either have LLM-written natural language (AutoCedar's gold set; Quacky-based work), have human-written requirement sentences but no gold formal policy (the ACRE/RAGent line, Prose2Policy), or point the other way (IaC-Eval). The closest precedent for Kyverno is a vendor benchmark, not a paper.

### Cited Findings

**AutoCedar / CedarBench** (Vatsa, Shome, Zhou, Eiers; arXiv 2607.03656, v2 15 Nov 2026; no venue listed)
- CedarBench has 221 tasks: 79 mutations of eight base policies "from the official Cedar examples" and 142 "hand-authored real-world tasks" — [arXiv 2607.03656](https://arxiv.org/pdf/2607.03656) **[paper-full]**
- The 200-case gold-reference set is explicitly synthetic: "A deterministic compiler translated each specification … into a gold Cedar policy and schema. Finally, an LLM rewrote each specification as an organizational requirement in natural language." — [arXiv 2607.03656](https://arxiv.org/pdf/2607.03656) **[paper-full]**; the repo README confirms: "200 synthetic authorization cases spanning 43 application domains … A deterministic renderer first expressed the complete rules as controlled English. An LLM then used the saved rewrite prompt…" — [gold-reference README](https://github.com/neselab/cedar-synthesis-engine/tree/main/dataset/gold-reference-dataset) **[repo]**
- The paper states "Existing natural-language corpora do not provide gold" policies, and uses "the IBM course registration, CyberChair, and iTrust-for-Text2Policy document folds released with RAGent", taking NLACP-classified subsets "containing 135 IBM, 116 CyberChair, and 368 iTrust sentences" — [arXiv 2607.03656](https://arxiv.org/pdf/2607.03656) **[paper-full]**
- Repo licence Apache-2.0, last commit 2026-10-31; the repo README says CedarBench has 226 scenarios (79 mutation + 147 realworld) while the paper says 221 — [cedarbench README](https://github.com/neselab/cedar-synthesis-engine/tree/main/cedarbench) **[repo]**; contradicted on the count by [the paper](https://arxiv.org/pdf/2607.03656)
- The repo's `dataset/` folder is a copy of the official Cedar example use cases — [dataset README](https://github.com/neselab/cedar-synthesis-engine/tree/main/dataset) **[repo]**

**ACRE / RAGent line (human-written requirement sentences, no formal gold)**
- RAGent (Jayasundara, Arachchilage, Russello; arXiv 2409.07489): real-world part is five document folds from Slankas et al. totalling 1,523 sentences (1,104 access-control sentences, 419 others) from iTrust, IBM course registration and CyberChair; the full dataset has 3,056 sentences because the authors add "LLM-based synthetic data generation" (1,011 synthetic access-control sentences); annotations are subject/action/resource plus decision, purpose, condition; target is a JSON structure, not an enforceable policy language — [arXiv 2409.07489v2](https://arxiv.org/html/2409.07489v2) **[paper-full, first 100k characters]**
- The paper gives `github.com/accessframework/RAGent` as the release location; on 2026-12-20 `git clone` of that URL returned "repository not found" and the GitHub API returned 404 for the organisation — [RAGent repo URL](https://github.com/accessframework/RAGent) **[repo — failed]**
- A related release "Access Control Policy Generation and Verification Datasets" (DOI 10.21227/hqea-vp47, CC BY 4.0, updated 2025-02-15) is on IEEE DataPort but requires a DataPort login/subscription — [IEEE DataPort](https://ieee-dataport.org/documents/access-control-policy-generation-and-verification-datasets) **[page]**
- Gated Hugging Face datasets under the author's account exist (e.g. `Sakuna/llama3_collected_reasoning_chat`) — [Hugging Face](https://huggingface.co/datasets/Sakuna/llama3_collected_reasoning_chat/tree/main/data) **[snippet]**
- Original ACRE paper: Slankas, Xiao, Williams, Xie, "Relation Extraction for Inferring Access Control Rules from Natural Language Artifacts", ACSAC 2014 — [author PDF](https://xusheng-xiao.github.io/papers/xusheng-acsac2014.pdf) **[snippet]**

**Prose2Policy** (Gupta, Sreenivasamurthy; arXiv 2603.15799, 16 Mar 2026; Apple)
- Evaluated on ACRE using "the output file generated by RAGent, consisting of 485 access control statements"; 389 accepted; no human gold Rego; "Unit tests are automatically generated by the system based on extracted policy components"; reports compile rate 95.3%, positive-test pass 82.2%, negative-test pass 98.9%; code "will be made publicly available upon acceptance" — [arXiv 2603.15799](https://arxiv.org/html/2603.15799v1) **[paper-full]**
- Follow-up "Structured Decomposition for Reliable LLM-Generated Access Control Policies" (arXiv 2609.24036, 21 Sep 2026): 372 statements from ACRE, Rego target, 50.3% end-to-end correctness vs 15.3% single-prompt baseline — [arXiv 2609.24036](https://arxiv.org/abs/2609.24036) **[abstract]**

**Quacky-based AWS IAM work (human formal policies, LLM-written natural language)**
- "The benchmark consists of 41 original policies from AWS user forums and was extended to 580 through policy mutations"; the natural-language side is produced by the model ("we first prompt the LLM to generate a complete explanation"), then a policy is re-synthesised and compared by SMT equivalence with Quacky; reasoning models reach 86.4–93.7% semantic equivalence, non-reasoning 15.4–45.8% — Vatsa, Hall, Eiers, [arXiv 2510.20692](https://arxiv.org/html/2510.20692v1) **[paper-full]**
- Earlier: Vatsa, Patel, Eiers, "Synthesizing Access Control Policies using Large Language Models" (arXiv 2503.11573) started from 40 Quacky policies plus 7 hand-written ones — [arXiv 2503.11573](https://arxiv.org/abs/2503.11573v1) **[snippet]**
- "RAISE: Reinforcing Access Control Policy Synthesis in LLMs via Symbolic Evaluation" (arXiv 2609.33796) — title only — [arXiv 2609.33796](https://arxiv.org/pdf/2609.33796) **[snippet]**

**IaC-Eval** (NeurIPS 2024 Datasets and Benchmarks)
- 458 "human-curated" scenarios; columns include `Prompt` (natural language), `Rego intent` (Rego that validates a Terraform program), `Reference output` (Terraform), `Intent` (plain-English checklist), `Difficulty`; dataset licence CC-BY-4.0; code MIT, last commit 2024-12-11 — [Hugging Face dataset card](https://huggingface.co/datasets/autoiac-project/iac-eval) **[page]**, [autoiac-project/iac-eval](https://github.com/autoiac-project/iac-eval) **[repo]**, [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f26b29298ae8acd94bd7e839688e329b-Abstract.html) **[snippet]**
- Direction is prompt → Terraform; the Rego is a checker of the generated infrastructure, not a governance policy. GPT-4 pass@1 was 19.36% — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2024/hash/f26b29298ae8acd94bd7e839688e329b-Abstract.html) **[snippet]**

**Kyverno: Nirmata policy-bench** (vendor benchmark, June 2026)
- 50 tasks, mostly converting ClusterPolicies "from the kyverno/policies community library" to CEL policy types, plus Gatekeeper/OPA/Sentinel conversion and some generation from plain-English descriptions; every task has a functional test suite run through `kyverno test`; compares the vendor's tool (98%) with Claude Code (62%) and Cursor (58%); the post itself says "This benchmark has an inherent conflict of interest" and results are single-run — [Nirmata blog](https://nirmata.com/2026/06/15/kyverno-policy-benchmarks/) **[page]**
- Repo is MIT-licensed, last commit 2026-05-20; `dataset/index.yaml` has 50 entries whose `description` values are lower-cased fragments of the Kyverno policy descriptions and whose tests are in `imported/kyverno-tests/` — [nirmata/policy-bench](https://github.com/nirmata/policy-bench) **[repo]**

**Other 2025–2026 work (not benchmarks with human gold)**
- Reparo (arXiv 2610.41800): 228 GitHub repositories using Cedar, OpenFGA or Rego; an LLM builds the allow/deny oracle from repo evidence; 390 sampled oracle tests were checked manually; 40.6–55.7% of the existing repository policies failed validation — [arXiv 2610.41800](https://arxiv.org/abs/2610.41800) **[abstract]**
- "Autoformalization of Agent Instructions into Policy-as-Code" (arXiv 2606.26649; ICML 2026 AIWILD workshop): agent prompts and tool descriptions → Cedar, evaluated on MedAgentBench — [arXiv 2606.26649](https://arxiv.org/abs/2606.26649) **[abstract]**
- NGAC-IR (arXiv 2611.26941): natural language → NGAC policy graph via a JSON intermediate form; "four public datasets" (unnamed in the abstract); 390 test requests in NIST Policy Machine — [arXiv 2611.26941](https://arxiv.org/abs/2611.26941) **[abstract]**
- RegoMender (arXiv 2610.29456): Rego repair; dataset mined from 2,847 GitHub repositories — [arXiv 2610.29456](https://arxiv.org/pdf/2610.29456) **[snippet]**
- AgentODRL (arXiv 2512.00602): 770-case natural-language-to-ODRL benchmark; authorship of the text not established — [arXiv 2512.00602](https://arxiv.org/html/2512.00602v1) **[snippet]**; LLM4ODRL: 12 use cases — [arXiv 2506.03301](https://arxiv.org/abs/2506.03301) **[snippet]**
- LMN (arXiv 2502.12460), Text2NGAC (arXiv 2611.12572), "Executable Governance for AI" / Policy→Tests (arXiv 2512.04408), "Towards Harnessing the Power of LLMs for ABAC Policy Mining" (arXiv 2511.18098) — titles only **[snippet]**: [2502.12460](https://arxiv.org/pdf/2502.12460), [2611.12572](https://arxiv.org/pdf/2611.12572), [2512.04408](https://arxiv.org/html/2512.04408v1), [2511.18098](https://arxiv.org/pdf/2511.18098)

**XACML**
- XACML 3.0 conformance tests (draft v0.5, January 2014): several hundred tests (about 24 attribute-reference, 55 target-matching, 260 function-evaluation, 30 combining-algorithm in the part I could read), each a Policy/Request/Response triple with a one-line description such as "Case: Permit: RuleCombiningAlgorithm DenyOverrides"; the index itself warns "The <Description> in many *Policy.xml files is incorrect"; no licence statement on the page — [Apache OpenAZ mirror](https://apache.googlesource.com/incubator-retired-openaz/+/9cc406d19e2e690baeec25a66abd274aadafe3dd/openaz-xacml-test/testsets/conformance/xacml3.0-ct-v.0.4/ConformanceTests.html) **[page, first 100k characters]**

### Inferences
- The gap a paper can claim: there is no accepted benchmark pairing **human-written descriptions** with **human-written enforceable policies and human-written test outcomes** for natural-language-to-policy translation. Building one from Kyverno + Guard + Gatekeeper + Kubescape + PSS (and Azure for equivalence) would be a contribution in itself; the AutoCedar paper's sentence about corpora lacking gold policies is a citable statement of the gap for the access-control requirement corpora.
- XACML conformance tests are engine-semantics tests (their "descriptions" name the feature exercised, not a policy intent) — unsuitable as description→policy gold.
- The ACRE-derived sentences are the only widely reused human-written access-control requirement text, but (i) there is no gold formal policy, (ii) the release channels are currently a dead GitHub URL, a gated Hugging Face page and a subscription-gated DataPort entry, and (iii) the RAGent version mixes in LLM-generated sentences. Not safe as the main benchmark.
- The Nirmata benchmark is evidence that Kyverno descriptions + Kyverno tests work as task + oracle, and a useful related-work citation, but a reviewer will not accept a vendor blog as validation.

### Gaps
- I searched a handful of queries; I did not systematically scan USENIX Security, CCS, S&P, NDSS, FSE/ICSE/ASE or SACMAT proceedings. Absence of a benchmark on Azure/Guard/Gatekeeper/Kubescape is "not found", not "does not exist".
- The original Slankas ACRE data, Xiao et al. Text2Policy data and Narouei et al. data: I did not find a working open download for any of them.
- IaC-Eval: whether the Rego intent specifications were written fully by hand or with LLM assistance was not established (the card says "human-curated").
- The datasets used by NGAC-IR, LMN, Text2NGAC and AgentODRL were not examined.
- Prior ML use of Sigma, ComplianceAsCode or Checkov as natural-language-to-rule gold was not searched.

---

## 8. Problems: weak descriptions, external data, contamination

### Takeaway
The three recurring threats are (1) descriptions that give a rationale or a title rather than the condition, (2) policies whose outcome depends on parameters or external cluster/cloud state not present in the description, and (3) contamination, since every corpus is a popular public repository that is almost certainly in LLM training data — and some now contain LLM-written content.

### Cited Findings
- Azure: 1,664 of 5,228 definitions are `policyType: Static` (2,221 are in the "Regulatory Compliance" category, 557 have default effect `manual`) and have no evaluable rule; 583 are deprecated; 1,352 non-deprecated definitions are `deployIfNotExists`/`auditIfNotExists` whose outcome depends on the existence of a related resource; 180 use data-plane modes (Kubernetes, Key Vault) — [policyDefinitions](https://github.com/Azure/azure-policy/tree/master/built-in-policies/policyDefinitions) **[repo]**
- Azure: no description is identical to its display name (0 of 5,228), but 1,023 of 5,228 descriptions (about 20%) have 6 words or fewer — [policyDefinitions](https://github.com/Azure/azure-policy/tree/master/built-in-policies/policyDefinitions) **[repo]**
- Kyverno `release-1.13`: 133 of the policy directories are `-cel` duplicates of the same policy; 67 of 459 policies use external lookups; 71 are mutate, 18 generate, 11 verifyImages (not allow/deny checks) — [release-1.13](https://github.com/kyverno/policies/tree/release-1.13) **[repo]**
- Kyverno description under-specifies parameters: text says "a port in the specified range", policy hard-codes `5000-6000` — [disallow-host-ports-range](https://github.com/kyverno/policies/blob/release-1.13/pod-security/baseline/disallow-host-ports-range/disallow-host-ports-range.yaml) **[repo]**
- Gatekeeper: policies are template + constraint; the template description does not contain the constraint's parameter values (those are in `samples/*/constraint.yaml`); 5 of 49 templates use `data.inventory` or external data — [library](https://github.com/open-policy-agent/gatekeeper-library/tree/master/library) **[repo]**
- Kubescape: the Rego rule I opened has an empty `"description": ""` in `rule.metadata.json`; prose lives at control level, and one control can map to several rules (`rulesNames` list) — [psp-deny-privileged-container](https://github.com/kubescape/regolibrary/tree/master/rules/psp-deny-privileged-container) **[repo]**
- Trivy: descriptions are mostly background ("Versioning in Amazon S3 is a means of keeping multiple variants…"); the operative statement is in `title` and `recommended_action` — [enable_versioning.rego](https://github.com/aquasecurity/trivy-checks/blob/main/checks/cloud/aws/s3/enable_versioning.rego) **[repo]**
- ComplianceAsCode: descriptions and checks contain Jinja macros (`{{{ sshd_config_file() }}}`, `{{{ complete_ocil_entry_sshd_option(...) }}}`) that must be rendered per product before use — [rule.yml](https://github.com/ComplianceAsCode/content/blob/master/linux_os/guide/services/ssh/ssh_server/sshd_disable_root_login/rule.yml) **[repo]**
- Contamination by LLM-written content inside the corpora: Kyverno `copilot/*` branches; `AGENTS.md` in gatekeeper-library and regolibrary — [kyverno branches](https://github.com/kyverno/policies/branches), [gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library), [regolibrary](https://github.com/kubescape/regolibrary) **[repo]**
- Benchmark fragility precedent: the Nirmata post reports that some earlier tests passed vacuously and were later fixed, and that a bug in the benchmark's own instructions changed results — [Nirmata blog](https://nirmata.com/2026/06/15/kyverno-policy-benchmarks/) **[page]**
- Developer-written policies in the wild are often broken: Reparo reports 40.6–55.7% of existing repository policies failing validation — [arXiv 2610.41800](https://arxiv.org/abs/2610.41800) **[abstract]**; this is about arbitrary GitHub repos, not the curated libraries above.

### Inferences
- Training-data contamination cannot be removed, only bounded. Practical mitigations a reviewer will recognise: (i) score by behaviour on held-out cases or by semantic equivalence, not text match; (ii) report results separately on items added after the evaluated model's cutoff (git history gives dates; Kyverno's 2025–2026 CEL policies and new Azure definitions are candidates); (iii) perturb parameter values and resource names so memorised policies fail; (iv) a "description-only vs. name-only" ablation to show the description, not recall of the repo, drives accuracy.
- Using post-cutoff items conflicts with the "human-written" requirement where recent items are agent-authored (Kyverno main). State this trade-off openly rather than hide it.
- Curated libraries have maintainers and CI-run tests, so the "gold is wrong" risk is far lower than for scraped repositories, but not zero; the multi-implementation agreement check on Pod Security Standards is a cheap way to quantify it.

### Gaps
- No measurement of how much of each corpus current models can reproduce verbatim.
- No count of Azure definitions added after any particular model cutoff.

---

## 9. Ranked shortlist: the five best corpora for a solo researcher

### Takeaway
Recommended order: (1) Kyverno policies pinned to an old release, (2) AWS Guard rules registry, (3) Azure built-in policies (plain audit/deny subset), (4) Kubescape regolibrary + CEL library, (5) OPA Gatekeeper library — with the Kubernetes Pod Security Standards as a small, fully determined anchor set that cuts across 1, 4 and 5.

### Cited Findings

| Rank | Corpus | Why | Main obstacle | Are descriptions specific enough to determine the policy? |
|---|---|---|---|---|
| 1 | **Kyverno policies**, `release-1.13` (or `release-1.8` for a pre-ChatGPT snapshot) | Apache-2.0; about 300 validate policies with tests; longest descriptions (median 54 words); about 1,700 pass + 1,650 fail human-written labelled resources; typed by Kubernetes OpenAPI; a vendor benchmark already used it as task + oracle | Array quantification over containers; 67 policies need external data and must be filtered; `-cel` duplicates; `main` is partly agent-written | **Mostly yes** — the last sentence usually states the check; hard-coded parameter values are sometimes missing from the text |
| 2 | **AWS Guard rules registry** | Apache-2.0; 209 rules; 366 PASS + 576 FAIL human-written cases; "Scenarios" block states pass/fail conditions in prose; frozen March 2024 with no agent tooling; cloud-governance domain (complements Kubernetes) | One-line descriptions (median 13 words) unless the Scenarios block is used as part of the description; repo is dormant; "all resources of type T" wrapper | **Yes with Scenarios, no with the Description line alone** |
| 3 | **Azure built-in policies**, 458–718 audit/deny subset | MIT; largest vendor-authored set; formal language is already a Boolean combination of typed field comparisons, so equivalence checking (gold type a) is feasible; descriptions median 37 words | **No shipped test cases**; descriptions lean on rationale; resource-kind filters and "missing means non-compliant" conventions are not in the text; many definitions are parameterised | **Partly** — the central property is recoverable; scoping conditions and defaults often are not |
| 4 | **Kubescape regolibrary + CEL admission library** | Apache-2.0; 1,860 Rego rule cases + 1,271 CEL cases; one control text with two independent human implementations; 125 controls have an explicit `test` sentence | Control descriptions are short (median 17 words); control-to-rule mapping is one-to-many and rule-level descriptions are often empty; some text derives from CIS; `AGENTS.md` present | **Partly** — good when the `test` field exists, weak otherwise |
| 5 | **OPA Gatekeeper library** | Apache-2.0; small but clean: 49 templates, 270 balanced allowed/disallowed cases, typed parameter schemas; the best-known policy library, so reviewers recognise it | Small N; template + constraint split means the description must be combined with constraint parameters; Rego is hard to compare formally | **Yes once parameters are supplied** |
| anchor | **Kubernetes Pod Security Standards** + pod-security-admission fixtures | Normative standard text (CC-BY-4.0) with exact fields and allowed values; 4,841 pass/fail pod fixtures; implemented independently in corpora 1, 4, 5 and Trivy | Only 20 checks; fixtures are skewed to failures and are generated by Go fixture code; reference implementation is Go | **Yes — fully** |

Supporting counts and licences are cited in sections 2, 4 and 6 (all **[repo]**): [kyverno/policies](https://github.com/kyverno/policies/tree/release-1.13), [aws-guard-rules-registry](https://github.com/aws-cloudformation/aws-guard-rules-registry), [Azure/azure-policy](https://github.com/Azure/azure-policy), [kubescape/regolibrary](https://github.com/kubescape/regolibrary), [kubescape/cel-admission-library](https://github.com/kubescape/cel-admission-library), [gatekeeper-library](https://github.com/open-policy-agent/gatekeeper-library), [pod-security-admission](https://github.com/kubernetes/pod-security-admission).

### Inferences
- A two-track design fits the data: **decision accuracy** on human-written test cases (Kyverno, Guard, Kubescape, Gatekeeper, PSS: roughly 8,000 labelled cases in total) and **formal equivalence** against the human policy (Azure plain subset; Cedar examples as a small access-control add-on with 72 requests).
- Runners-up: Trivy checks (MIT, 563 checks, 1,228 good/bad snippets — strong tests, weak descriptions); ComplianceAsCode (BSD-3, 1,721 templated rules, descriptions that state the exact setting — strong pairs, but OS-configuration domain and shell-script tests); Cedar examples (cleanest access-control gold with schemas and requests, but only 7 use cases).
- Not recommended as primary gold: Sigma (descriptions do not determine the strings matched), KICS/Checkov/Terrascan (title-like descriptions), Quacky (no human natural language), ACRE/RAGent (no formal gold, access problems), XACML conformance tests (engine tests), HashiCorp CIS sets (BSL licence), CIS Benchmark text (non-commercial licence).

### Gaps
- The ranking weighs determinacy and test availability by my reading of samples; it is not based on running any system over the data.
- I did not estimate annotation-free preprocessing effort (e.g. hours to convert Kyverno test folders into attribute/outcome rows).

---

## 10. Things I looked for and did not find

### Takeaway
No open corpus was found for several requested categories, and several named research datasets could not be downloaded.

### Cited Findings
- **RAGent / ACRE release**: the GitHub location named in the paper returns "not found" today — [github.com/accessframework/RAGent](https://github.com/accessframework/RAGent) **[repo — failed]**; alternatives are gated ([Hugging Face](https://huggingface.co/datasets/Sakuna/llama3_collected_reasoning_chat/tree/main/data) **[snippet]**) or subscription-only ([IEEE DataPort](https://ieee-dataport.org/documents/access-control-policy-generation-and-verification-datasets) **[page]**).
- **A human-written natural-language side for the Quacky IAM policies**: only forum URLs in `info.txt` — [quacky samples](https://github.com/vlab-cs-ucsb/quacky/tree/master/samples) **[repo]**.
- **Azure built-in policy test fixtures**: none in the repo — [Azure/azure-policy](https://github.com/Azure/azure-policy) **[repo]**.
- **An open copy of the AWS IAM User Guide examples**: the archived repo is emptied — [awsdocs/iam-user-guide](https://github.com/awsdocs/iam-user-guide) **[repo]**.
- **A benchmark with human-written text and human-written gold Cedar**: AutoCedar's authors built a synthetic one because none existed — [arXiv 2607.03656](https://arxiv.org/pdf/2607.03656) **[paper-full]**.
- **A Hugging Face dataset of natural-language/policy-as-code pairs (Rego, Kyverno, Cedar, IAM)**: one search found none besides the gated RAGent sets — [search result lead](https://huggingface.co/datasets/Sakuna/llama3_collected_reasoning_chat/tree/main/data) **[snippet]**.

### Inferences
- The absence of an accepted human-gold benchmark is itself the opening for a dataset contribution; assembling one from permissively licensed libraries requires no annotators because both sides and the test labels already exist.

### Gaps
Looked for, not found (one or two searches each, so "not found" is weak evidence):
- SQL row-level-security policy corpora with descriptions.
- Google Cloud Organization Policy constraints in an open formal form (only the stale `policy-library` was examined; custom-constraint CEL samples not searched).
- XACML research policy sets with natural-language descriptions (iTrust, IBM course management, CyberChair as XACML; "continue-a" and similar sets) — no working download located.
- Original downloads for Slankas et al. ACRE, Xiao et al. Text2Policy, Narouei et al.
- IAM Policy Simulator fixtures (requests with expected decisions).
- GDPR/consent policy corpora in an enforceable language; ODRL was only seen through two paper snippets.
- Any peer-reviewed paper using Azure built-ins, Guard registry, Gatekeeper library or Kubescape as natural-language-to-policy gold.

Candidates named in the brief that I did not open at all: AWS managed IAM policies and their `Description` fields; AWS Config managed-rule documentation and the Config RDK; NIST 800-53 / OSCAL content; MITRE InSpec profiles; OpenSCAP data streams as shipped; Conftest policy collections; Styra examples; Prowler; Steampipe/Powerpipe mods; Cloud Custodian (cloned, not examined); Kubewarden (catalog repo holds charts only); Semgrep rule contents; Regula.
