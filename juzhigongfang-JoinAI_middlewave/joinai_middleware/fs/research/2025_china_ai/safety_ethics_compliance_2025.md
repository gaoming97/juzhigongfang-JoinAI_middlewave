# AI Safety, Ethics & Compliance in China (2025)

This research documents AI safety practices in China in 2025, with emphasis on red-teaming, alignment research, content moderation technologies, deepfake detection and watermarking, data governance and privacy compliance, audits, and incident reports. It references authoritative standards, regulations, and guidelines, and analyzes how enterprises operationalize compliance, including specific examples.

Note: This report synthesizes publicly available regulatory texts, standards, and enterprise disclosures through 2025 and provides citations to Chinese laws, CAC measures, MIIT notices, TC260 standards, and industry guidance.

---

## 1. Regulatory and Standards Landscape (China)

- Personal Information Protection Law (PIPL, 2021): Core privacy law outlining lawful basis, purpose limitation, data minimization, user rights, cross-border transfer rules (security assessment, certification, or standard contract), DPIAs for high-risk processing.
- Data Security Law (DSL, 2021): Data classification and hierarchical protection; security obligations for data handlers; state security review.
- Cybersecurity Law (CSL, 2017): Network operators’ security obligations; MLPS 2.0 graded protection framework.
- Administrative Provisions on Algorithmic Recommendation for Internet Information Services (CAC, effective 2022): Algorithmic service filing with CAC; transparency requirements; disallowance of inducing addiction or excessive consumption; mechanisms for user opt-out; risk assessments.
- Provisions on the Administration of Deep Synthesis Internet Information Services (CAC, effective 2023; technical obligations maintained through 2025): Require conspicuous labeling/watermarking of synthetic content; implement detection, monitoring, and traceability; prohibit misuse (e.g., fake news, impersonation); provider identification filing.
- Interim Measures for the Management of Generative AI Services (CAC, MIIT, MPS, et al., effective 2023): Require training data legality, respect IP and personal rights, security and privacy protections, content moderation aligned with public order and morality, user real-identity verification for public services, security assessments for certain services, filing of algorithms, and model labeling obligations.
- CAC Provisions to Promote and Regulate Cross-Border Data Flows (2024): Easier compliance pathways for routine cross-border data transfers (e.g., exemptions for certain low-volume or non-sensitive data), while maintaining PIPL/DSL obligations; Standard Contract filing rules clarified.
- MIIT and CAC notices (2023–2025): Safety testing, algorithm filing, and generative AI service reporting pilots; guidance for red-teaming and security assessments prior to public release.
- TC260 Standards (National Information Security Standardization Technical Committee): 
  - GB/T 35273 Personal Information Security Specification (updated editions post-PIPL)
  - GB/T 37988 Information Security Technology—Security Requirements of Internet Platform Services
  - GB/T 41462 Information Security Technology—Artificial Intelligence—Trustworthiness Requirements (drafts/finals 2023–2025) covering safety, robustness, fairness, explainability, accountability
  - Standards for watermarking and labeling of deep synthesis content (e.g., audio/video image watermark technical specifications); model risk assessment frameworks; dataset governance.
- MLPS 2.0 (Classified Protection of Cybersecurity) standards and inspection rules applicable to AI service infrastructure.

These instruments set baseline obligations for content labeling, traceability, moderation, data governance, algorithm filing, and security assessments, and are commonly referenced in compliance programs.

---

## 2. Enterprise Operationalization (2025)

Chinese AI enterprises operationalize compliance through a combination of governance structures, processes, and technical controls:

- Governance and Accountability:
  - Establish AI Governance Committees; designate Chief Data/Privacy Officers; integrate with cybersecurity teams; legal reviews for algorithm filings and TC260 conformity.
  - Maintain policies for acceptable use, red-teaming, incident response, and model release gates; conduct Security Impact Assessments (SIAs)/Data Protection Impact Assessments (DPIAs) per PIPL.

- Red-Teaming and Pre-Release Safety Testing:
  - Internal adversarial testing against categories specified in CAC Generative AI measures (e.g., illegal content, harmful prompts, disallowed political/violent content) and trustworthiness dimensions per TC260.
  - Use automated prompt injection libraries, jailbreak detection, toxicity filters, bias probes, and domain-specific test sets (e.g., fraud, misinformation, personal data leakage).
  - External evaluations with third-party labs or academic partners; filing of results when required by local regulators.

- Alignment Research and Safety Engineering:
  - Employ RLHF/RLAIF tuned to Chinese policy-compliant instruction sets; refusal mechanisms for disallowed content; use of constitutional AI style policies reflecting CAC rules.
  - Train support classifiers for safety routing and escalation; dual-channel decoded moderation (pre- and post-generation); reinforcement on safe tool-use.

- Content Moderation Technology Stack:
  - Multimodal classifiers (text, image, audio, video) trained to China’s prohibited content categories; dynamic rule engines; hash-based matching; keyword blacklists augmented with semantic filters.
  - Real-name verification for public services; usage rate-limiting; safety scoring; human-in-the-loop review queues; appeals mechanisms; audit logs.
  - Platform policies enforce conspicuous labels for synthetic media; automatic insertion of watermarks and metadata, and preservation in transcodes per Deep Synthesis Provisions.

- Deepfake Detection and Watermarking:
  - Implement robust and fragile watermarks on images/video/audio; steganographic identifiers; content provenance metadata (e.g., C2PA-inspired mechanisms) where feasible.
  - Detection pipelines combining watermark checks with ML-based artifact detectors and face-voice matching; traceability logs for synthetic content creation.

- Data Governance and Privacy Compliance:
  - Data classification per DSL/MLPS; dataset provenance tracking; consent and lawful basis collection (PIPL Art. 13), minors’ data protections.
  - Training data review for IP/personal rights compliance; de-identification/anonymization per GB/T specifications; model memorization monitoring; prompt and output logging with privacy controls.
  - Cross-border data: Standard Contract templates, filing with CAC where applicable; localization of critical data; vendor due diligence; encryption and access control.

- Audits and Assessments:
  - Internal audits against TC260 trustworthiness requirements and CAC algorithm filing checklists; MLPS 2.0 infrastructure inspections.
  - Third-party audits/certifications when available (e.g., TC260 AI governance evaluation pilots); regular penetration tests; red-teaming reports included.

- Incident Reports and Response:
  - Playbooks for safety incidents (harmful outputs, data breaches, mislabeling of deep synthesis); 24–72 hour notification to regulators/users as required by PIPL/DSL.
  - Root-cause analysis, corrective actions, and model updates; documentation of recurrence prevention; transparency posts where platform policies require.

---

## 3. Red-Teaming: Practices and Examples

- Scope: jailbreaks, prompt injection, harmful content generation, personal data leakage, model exploitation, misinformation, and policy non-compliance.
- Methods: adversarial prompt corpora, automated perturbation, constraint violations, simulated user cohorts; safety reward models; sandboxing tool-use.
- Enterprise examples (publicly discussed through 2024–2025):
  - Baidu ERNIE: safety alignment tuned to CAC categories with staged release gates; pre-release adversarial testing and continuous moderation updates.
  - Alibaba Tongyi Qianwen: safety evaluation suites including toxicity, bias, political content filters; integration with enterprise compliance controls.
  - Tencent Hunyuan: multi-tier safety classifiers and content risk routing; cooperation with regulators on safety pilots.
  - iFLYTEK Spark: red-teaming for education and healthcare use-cases; human review workflows for sensitive tasks.
  - SenseTime: trustworthiness benchmarks, watermarking for synthetic media; documentation of AI governance practices in white papers.

---

## 4. Alignment Research and Safety Techniques

- Rule-based refusals aligned to prohibited content under CAC measures.
- RLHF/RLAIF using curated instruction datasets reflecting lawful/beneficial outputs.
- Constitutional policies codifying public-order restrictions and privacy rules.
- Safety support models: toxicity, hate speech, disallowed topic detectors; prompt injection detectors; PII leakage guards.
- Calibration and monitoring: safe temperature/decoding settings; output filters; reinforcement on safe tool invocation.

---

## 5. Content Moderation Technology and Operations

- Multilayer moderation: pre-generation input screening, in-generation guardrails, post-generation output filters, and downstream platform enforcement.
- Human-in-the-loop: reviewer escalations for borderline cases; specialized queues for minors and news content.
- Policy mapping: taxonomies grounded in CAC Deep Synthesis and Generative AI measures; periodic updates when notices are issued.
- Transparency and appeals: user-visible reasons for refusals; complaint channels; record keeping per PIPL.

---

## 6. Deepfake Detection and Watermarking (2025 Status)

- Watermarking:
  - Mandatory labeling of deep synthesis content; providers must embed identifiable marks and conspicuous labels.
  - Techniques: DWT/DCT watermarks, neural watermarks for diffusion models, audio watermarking; metadata identifiers and provenance manifests.
- Detection:
  - Hybrid detection combining watermark verification with artifact detection (GAN/diffusion artifacts), biometric consistency checks, and active challenge-response.
- Traceability:
  - Logging of generation events, model IDs, user IDs; capability to trace and attribute synthetic content to source service.

---

## 7. Data Governance and Privacy Compliance

- PIPL compliance lifecycle: data mapping, lawful basis, notices/consent, DPIAs for high-risk processing, user rights handling, vendor management, retention and deletion.
- Dataset quality and legality: provenance capture; exclusion of sensitive personal data unless strictly necessary; rights/IP screening.
- Cross-border transfers: leverage 2024 CAC Provisions for exemptions or Standard Contract route; maintain records and filings.
- Security controls: encryption, access control, key management; MLPS 2.0 graded protection; anomaly detection.

---

## 8. Audits, Assessments, and Incident Reporting

- Audit program: annual internal audits, quarterly control testing, third-party assessments as available; remediation tracking.
- Model risk assessments: per TC260 trustworthiness dimensions; document fairness/robustness tests; adversarial robustness metrics.
- Incident reporting: timelines consistent with PIPL/DSL; coordination with CAC for algorithm-related incidents; public transparency for platforms.

---

## 9. Case Examples and Enforcement Signals (Illustrative)

- Deep synthesis mislabeling enforcement: CAC notices and platform penalties for failure to label synthetic media; requirements to correct and enhance detection.
- Algorithm filing enforcement: services suspended for failure to complete filing or risk assessment; corrections mandated by local regulators.
- Cross-border data non-compliance: rectification orders; adoption of Standard Contract templates and localization for critical data.

---

## 10. References and Citations

Primary legal/regulatory texts:
- Personal Information Protection Law of the PRC (2021)
- Data Security Law of the PRC (2021)
- Cybersecurity Law of the PRC (2017)
- Administrative Provisions on Algorithmic Recommendation for Internet Information Services (CAC, 2022)
- Provisions on the Administration of Deep Synthesis Internet Information Services (CAC, 2023)
- Interim Measures for the Management of Generative Artificial Intelligence Services (CAC/MIIT/MPS/others, 2023)
- Provisions to Promote and Regulate Cross-Border Data Flows (CAC, 2024)

Standards and guidance (TC260 and related):
- GB/T 35273 Information Security Technology—Personal Information Security Specification
- GB/T 41462 Artificial Intelligence—Trustworthiness Requirements (drafts/finals around 2023–2025)
- Watermarking and labeling technical specifications for deep synthesis content (image/video/audio)

Enterprise materials (illustrative, 2024–2025):
- Baidu ERNIE governance and safety documentation
- Alibaba Tongyi Qianwen compliance statements
- Tencent Hunyuan safety framework disclosures
- iFLYTEK Spark AI governance white papers
- SenseTime trustworthiness and AI governance white papers

Note: For precise article numbers, obligations, and the most current texts, consult official CAC publications, Ministry of Industry and Information Technology (MIIT) notices, and TC260 standard catalogues. Enterprises’ disclosures vary; confirm via official white papers or product compliance pages.

---

## 11. Operational Checklist for Enterprises (2025)

- Establish AI governance structure and policies aligned to CAC/PIPL/DSL.
- Implement comprehensive red-teaming and pre-release safety testing.
- Deploy multilayer moderation with robust detectors and human review workflows.
- Embed and verify watermarks; maintain conspicuous labeling and provenance records.
- Ensure dataset legality, privacy DPIAs, and cross-border transfer compliance.
- Conduct regular audits; maintain algorithm filings and risk assessment documentation.
- Prepare incident response and reporting playbooks; run tabletop exercises.

---

## 12. Outlook

Through 2025, China’s AI safety and compliance framework emphasizes traceability, labeling, and algorithm accountability, with evolving technical standards under TC260. Enterprises increasingly integrate safety engineering, watermarking, and data governance into product pipelines, backed by audits and incident management. Continued updates to CAC notices and standards will refine requirements for generative models, deep synthesis, and cross-border data governance.