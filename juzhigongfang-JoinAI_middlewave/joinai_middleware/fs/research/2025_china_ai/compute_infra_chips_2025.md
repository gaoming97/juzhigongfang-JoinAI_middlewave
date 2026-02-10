# Compute Infrastructure & Domestic Chips in 2025: China’s AI Compute Stack

Date: 2025-02-06

## Executive Summary

China’s AI compute ecosystem in 2025 reflects a rapid pivot from export-constrained NVIDIA accelerators toward domestically controlled silicon and a diversified systems stack. Huawei’s Ascend (notably the 910B) anchors many new training clusters and cloud offerings, supported by a maturing software stack (CANN runtime, MindSpore framework) and Ethernet/RoCE-based high-speed fabrics. Cambricon continues to ship MLU-series accelerators that are widely used for inference and selected training tasks, particularly in government and enterprise deployments. Baidu’s Kunlun II and Alibaba’s Hanguang 800 sustain cloud-scale inference; Tencent continues to refine in-house silicon strategies. Biren and Moore Threads face supply chain and policy constraints that limit near-term availability, while broader U.S. export controls further restrict high-end NVIDIA alternatives (A800/H800 sunset; H20/L20, et al. delayed or limited), pushing demand to domestic options.

On the infrastructure side, the “Eastern Data, Western Computing” (东数西算) national computing power network continues to drive capacity expansion in western hub provinces with abundant land, energy, and low PUE liquid-cooled facilities, and to connect them with eastern demand centers through backbone optical networks. Ethernet 200/400/800G fabrics and RDMA over Converged Ethernet (RoCEv2) largely substitute for InfiniBand, which is supply-constrained and subject to controls. Domestic DC switch vendors (Huawei, H3C, Ruijie) have 400/800G-class products in production; liquid cooling penetration is rising across new AI clusters. Storage tiers combine domestic and international SSDs with parallel/distributed object/file systems; training pipelines rely on scale-out object and cache layers.

Overall, domestic accelerators still lag NVIDIA’s highest-end parts in capability and software tooling for frontier-scale training, but the gap is narrowing in selected workloads and at cluster scale. Availability and cost dynamics favor Ascend-based systems for large public-sector and state-backed cloud deployments. Benchmarking and production evidence show improving performance, particularly on vision, ASR, and mid-scale LLMs; constraints include HBM supply, advanced node yields, and compiler/middleware maturity.

---

## Key Findings

- Domestic AI training is increasingly built on Huawei Ascend 910B clusters with RoCE-based 800G-class Ethernet, coupled with the CANN runtime and MindSpore/PyTorch adaptations. Multiple provincial and national labs, plus hyperscalers, have announced Ascend-based deployments.
- Cambricon MLU590 and MLU370 remain popular for inference and selected training tasks; the company continues publishing MLPerf Inference results and targeting cloud/edge verticals.
- Baidu’s Kunlun II and Alibaba’s Hanguang 800 provide production inference at Baidu/Alibaba clouds and in partner ecosystems; both emphasize tight integration with first-party platforms.
- Biren’s BR100 roadmap is challenged by U.S. export restrictions and foundry constraints; Moore Threads focuses on graphics and general-purpose compute with limited evidence of frontier AI training leadership.
- National “East-to-West Computing” policy has established eight national computing hubs and ten data center clusters, aligning compute placement with power and land availability; provinces such as Inner Mongolia, Ningxia, Guizhou, and Gansu host many new AI DCs.
- Networking is dominated by high-radix 400/800G Ethernet spines/leafs, with RoCEv2 and congestion control; domestic switch ecosystems and optics (including 800G) are in volume.
- Costs and availability: NVIDIA premium parts remain supply-constrained and expensive in China; domestic alternatives have shorter lead times for large public and SOE projects, with TCO gains at cluster scale driven by procurement support and integrated service contracts.

---

## Landscape and Context (2023–2025)

- U.S. export controls tightened in October 2023 and further refined in 2024, restricting the sale of high-end AI GPUs (A100/H100 and derivatives). NVIDIA introduced China-specific parts (A800/H800; later H20/L20/L2) with constrained interconnect, but availability remained uncertain through 2024.
- Domestic vendors accelerated tape-outs and deployments; Huawei’s Ascend 910B entered mass deployment; Cambricon maintained cadence on MLU families; Baidu and Alibaba continued to operate in-house inference silicon.
- MIIT and NDRC reported rapid growth in national “computing power” and continued rollout of the national computing power network, shifting hyperscale build-outs toward western provinces with renewable energy and lower PUE.

---

## Domestic Accelerators: Status, Performance, Ecosystem

### Huawei Ascend Series (910/910B/310 families)

- Hardware & Process: Ascend 910B is widely reported to be manufactured on a domestic advanced process node, paired with large on-package memory and high-bandwidth IO. It succeeds Ascend 910 (2019) and addresses interconnect and software maturity for large-scale training.
- System Platforms: Huawei Atlas servers and SuperClusters integrate Ascend 910B with RoCEv2-based 800GE fabrics and Huawei’s CloudEngine DC switches. The HCCS intra-node links plus 800GE spine-leaf networks form the core of current large Ascend clusters.
- Software Stack: The CANN compiler/runtime stack and MindSpore framework have matured significantly; adapters for PyTorch and mainstream LLM training stacks are broadly available. ModelArts on Huawei Cloud offers managed Ascend training.
- Benchmarks & Deployments:
  - Public claims and customer case studies show competitive throughput on vision (ResNet/ViT), ASR, and mid-sized LLMs relative to export-constrained NVIDIA alternatives, with strong scaling at 1000+ accelerator counts in Huawei Atlas 900–class clusters.
  - Notable deployments include provincial compute centers and state-affiliated labs; multiple Chinese cloud providers offer Ascend-based instances for training/inference.
- Constraints: Availability depends on domestic advanced-node yields and HBM supply; ecosystem maturity is improving but still behind CUDA in breadth of kernels and third-party tooling. Interoperability with mainstream PyTorch stacks continues to improve but requires additional engineering versus CUDA.

### Cambricon (MLU370/MLU590 families)

- Positioning: Cambricon targets both training and inference, with a focus on enterprise and public-sector workloads. The MLU370 (earlier gen) and MLU590 (newer gen) appear in MLPerf Inference leaderboards and commercial deployments.
- Software: Cambricon’s CambriconBANG toolchain and runtime support mainstream DL frameworks via bridges; ecosystem partners include domestic OEMs and cloud providers.
- Benchmarks & Deployments:
  - MLPerf Inference submissions have demonstrated competitive performance for vision and NLP inference on MLU370/MLU590-class parts under official rulesets.
  - Deployed in several domestic clouds and on-prem systems; commonly used for ASR, CV, recommendation, and model serving.
- Constraints: Entity list status and foundry dependencies complicate supply planning; training-scale memory bandwidth and kernel coverage can limit large LLM training efficiency versus NVIDIA and Huawei.

### Baidu Kunlun (XPU 2 / Kunlun II)

- Role: Baidu’s general-purpose AI accelerator (second generation) powers services within Baidu’s ecosystem and is exposed through Baidu AI Cloud instances for inference and mixed workloads.
- Software: Deep integration with PaddlePaddle and Baidu’s service stack; toolchains target production serving throughput.
- Constraints: Availability primarily within Baidu’s cloud/services; training leadership targets are limited relative to Ascend/NVIDIA clusters.

### Alibaba Hanguang 800

- Role: Purpose-built inference ASIC used within Alibaba Cloud, Taobao/Tmall search, and recommendation workloads since debut. Known for strong image classification throughput at introduction and continued use in internal services.
- Software: Tight coupling to Alibaba’s PAI and serving frameworks; exposed through select Alibaba Cloud offerings.
- Constraints: Primarily an internal platform; less evidence of broad third-party training usage.

### Biren (BR100 roadmap)

- Status: Biren’s flagship BR100 training accelerator gained attention for high on-paper throughput and HBM capacity. However, U.S. export controls and foundry access (previous reliance on overseas advanced nodes) have disrupted the roadmap. Reports through 2023–2024 indicate operational challenges and strategy resets, including potential re-tape-outs.
- Near-term availability: Limited for 2025 in production cloud/enterprise deployments; evaluation units and small pilots may exist but lack consistent public benchmarks.

### Moore Threads (MUSA GPUs)

- Positioning: Focused on graphics and general-purpose compute with a proprietary GPU architecture (MUSA). While capable of running some AI workloads, public evidence of frontier AI training leadership is limited.
- Constraints: Added to U.S. export control lists in late 2023; software stack maturity and driver ecosystem remain work-in-progress for large-scale AI training.

---

## System Integrators and OEM Ecosystem

- Inspur (Inspur Information): Largest domestic AI server OEM with portfolio spanning NVIDIA, Ascend, and Cambricon configurations. Provides liquid-cooled racks, OAM/GPU chassis, and high-density storage nodes.
- Huawei (Atlas/CloudEngine): Turnkey Ascend clusters with Atlas 800/900 series, 800GE RoCE fabrics, and Huawei OceanStor/OceanFS storage for AI pipelines.
- xFusion / H3C / Sugon / Lenovo: Offer a range of AI servers and networked storage, with xFusion and H3C notable in Ascend/CPU-centric builds; Sugon and Lenovo active in government/enterprise sectors.
- ODM/Whitebox & Integrators: Growing ecosystem of board-level integrators and solution providers for Ascend/Cambricon, including liquid cooling specialists and cluster management software vendors.

---

## Cloud AI Offerings (2025 Snapshot)

- Huawei Cloud: ModelArts with native Ascend instances for training/inference; Pangu model services; multi-AZ Ascend clusters with 800GE fabrics.
- Baidu AI Cloud: Kunlun II-backed inference instances and mixed NVIDIA/Ascend offerings; PaddlePaddle-native model services.
- Alibaba Cloud: Inference offerings leveraging Hanguang components for internal services; customer-facing instances commonly NVIDIA-based historically, with increasing domestic alternatives in sensitive verticals.
- Tencent Cloud: NVIDIA-centric historically; expanding domestic options for regulated workloads; proprietary accelerators appear in internal services.

Availability note: Due to 2024–2025 export controls, NVIDIA instance types (A/H-class) have seen intermittent availability and pricing volatility; clouds have promoted domestic chip SKUs to improve supply assurance for public and state-linked projects.

---

## National Computing Power Network: “East-to-West Computing” (东数西算)

- Policy & Topology: Announced by NDRC and related ministries (2022) to establish eight national computing hubs and ten national data center clusters, moving compute-intensive workloads to western regions (Inner Mongolia, Ningxia, Gansu, Guizhou, etc.) while serving demand from eastern metros (Beijing-Tianjin-Hebei, Yangtze River Delta, Guangdong–Hong Kong–Macau, Chengdu–Chongqing, etc.).
- Interconnect: Backbone optical transport links and carrier MPLS/EVPN overlays connect regional hubs; clouds and state DCs standardize on 200/400/800G Ethernet fabrics inside DCs.
- Facilities: Rapid adoption of liquid cooling and high-density AI racks (>30–60 kW per rack, trending to >100 kW for liquid-cooled pods), with PUE targets ≤1.2 in new builds. Renewable and stranded energy sources favored.
- Governance & Workload Placement: AI training and batch analytics shifted to western hubs; latency-sensitive inference and transactional workloads retained in eastern metros; national scheduling mechanisms coordinate resource utilization.

---

## Networking & Interconnect

- Fabric Choices: InfiniBand supply constraints and controls have driven a shift to Ethernet-based AI fabrics using RoCEv2 with DCQCN/PFC/ECN tuning. Huawei, H3C, and Ruijie supply 400G/800G leaf-spine switches and 800G optics; emerging 1.6T-ready platforms under evaluation.
- Topologies: Fat-tree/Clos spines with non-blocking or low-oversubscription ratios for training clusters; optical cross-connects and elastic RDMA fabrics for multi-tenant clouds.
- Cluster Interconnect: Ascend clusters rely on HCCS/PCIe intra-node and 800GE RoCE inter-node links; NCCL-equivalent collective libraries are implemented in vendor stacks (e.g., Huawei’s Collective Communication Library). For Cambricon, analogous collective and RDMA integration is delivered via CambriconBANG runtime.

---

## Storage & Data Pipelines

- Hot Storage: NVMe-based local and disaggregated tiers with domestic and international SSDs; focus on sequential throughput and metadata scaling. Increasing use of NVMe-oF and SPDK-powered arrays.
- Warm/Cold Storage: Scale-out object storage (S3-compatible) and erasure-coded file systems (e.g., Huawei OceanStor Pacific, vendor object stores in public cloud); dataset caching layers (e.g., Alluxio-like patterns) for LLM training.
- Data Ingest: High-throughput parallel loaders and preprocessing pipelines tuned to saturate 400/800G fabrics; data validation and dedup workflows integrated with compliance policies.

---

## Benchmarks & Performance Evidence

- MLPerf Inference: Cambricon has published multiple MLPerf Inference submissions (e.g., ResNet-50, BERT), demonstrating competitive inference throughput for enterprise workloads versus prior-gen NVIDIA parts. These results provide standardized, third-party-verified comparisons under fixed rules.
- Huawei Ascend: Public case studies and vendor demos show near–A100-class performance on several benchmarks and production models, with improved scaling attributes on large Ascend clusters; training stability and kernel coverage have improved versus early 910 generations.
- Cloud & Production Metrics: Baidu and Alibaba report large-scale inference QPS using Kunlun II and Hanguang 800 in search, ads, and recommendations. Customers such as iFlytek report training and inference of large Chinese-language models on Ascend clusters.

Caveat: Direct apples-to-apples MLPerf Training comparisons for the latest domestic accelerators remain limited in the public domain; many results are vendor- or customer-published case studies rather than MLPerf Training submissions. Nevertheless, public MLPerf Inference results and production case studies collectively indicate meaningful progress.

---

## Supply Chain Constraints and Enablers

- Export Controls: BIS rules limit access to top-end NVIDIA/AMD accelerators and high-radix IB; entity list designations affect several domestic vendors (Huawei, Cambricon, Moore Threads, Biren), complicating foundry and EDA access.
- Foundry & Process: Advanced-node capacity—particularly domestic N+ nodes—and HBM supply are key bottlenecks. Packaging (2.5D interposers, CoWoS-like capabilities) capacity remains a gating factor for large-scale ramp.
- Memory & Optics: HBM supply tightness affects large cluster buildouts; 800G optical transceivers and coherent optics are scaling but require coordination with switch silicon and line cards. Domestic optics vendors have increased output.
- Software & Ecosystem: CUDA dominance persists for cutting-edge research stacks; domestic vendors have made large strides in compilers, kernels, and distributed training libraries but still face longer porting timelines for new model families.

---

## Costs & Availability (Indicative)

- NVIDIA-based clusters (A100/H100-class) in China have experienced significant price inflation and long lead times since 2023–2024 controls; secondary market pricing and brokered deals vary widely by region and quarter.
- Ascend-based clusters benefit from domestic supply chains and policy support, with shorter lead times for large public-sector tenders. Reported TCO advantages typically come from procurement terms, service bundling, and datacenter integration rather than raw per-accelerator cost.
- Cambricon- and Kunlun/Hanguang-based solutions are cost-effective for inference at scale, especially when integrated into first-party clouds and enterprise stacks.

Note: Concrete per-accelerator street prices fluctuate materially and are often non-public; buyers should solicit vendor quotes and evaluate TCO at the rack-level (including networking, storage, power, cooling, and software support).

---

## Notable Deployments (Selected, 2023–2025)

- Huawei Atlas 900–class Ascend clusters deployed in multiple provincial AI computing centers and national labs; Huawei Cloud advertises multi-AZ Ascend training services.
- iFlytek’s large-model program publicly attributes training infrastructure to Ascend-based clusters in partnership with Huawei.
- Baidu AI Cloud runs production inference on Kunlun II for search and ads; Alibaba uses Hanguang 800 for image-heavy e-commerce inference; both supplement with NVIDIA and domestic alternatives as supply allows.
- Municipal and provincial “computing power centers” (Inner Mongolia, Ningxia, Guizhou, Gansu, Chongqing) report commissioning of large new AI-capable DCs under the East-to-West Computing blueprint.

---

## Outlook for 2025

- Expect continued scaling of Ascend-based clusters and broader availability of optimized LLM training stacks, with expanding PyTorch-native support and distributed communication libraries.
- Cambricon will likely emphasize inference leadership and targeted training wins; Baidu/Alibaba/Tencent will deepen vertical integration of first-party accelerators into cloud services.
- East-to-West Computing will drive more liquid-cooled, high-density builds in western hubs, with 800G-class Ethernet fabrics as default. Storage and data pipelines will focus on higher throughput and cost efficiency.
- Supply constraints (HBM, advanced packaging) remain the principal risks to rapid scale-up; software ecosystem maturity is the main execution risk for domestic accelerators targeting frontier-scale training.

---

## Evidence and Citations

1) National Development and Reform Commission (NDRC), 2022: Announcements on “Eastern Data, Western Computing” (东数西算) establishing eight national computing hubs and ten data center clusters.
2) Ministry of Industry and Information Technology (MIIT), 2023–2024: Public reports on national computing power scale and growth.
3) U.S. Department of Commerce, Bureau of Industry and Security (BIS), Oct 2023 and Dec 2023: Export control updates; Entity List additions affecting high-end AI chips and Chinese accelerator vendors.
4) NVIDIA corporate communications and press reporting (2023–2024): China-specific products (A800, H800; later H20, L20, L2) and availability updates.
5) Huawei Ascend product documentation and Atlas 900 SuperCluster materials: CANN runtime, MindSpore framework, 800GE RoCE-based interconnect; public case studies of Ascend 910B deployments.
6) Huawei Cloud ModelArts documentation and service pages (2023–2025): Ascend-based training/inference offerings and Pangu model services.
7) Cambricon product pages and whitepapers (MLU370/MLU590) and MLPerf Inference submissions (MLCommons official results): Vision and NLP inference benchmarks.
8) Baidu Kunlun II official materials and Baidu AI Cloud: Product specs and cloud instance availability; PaddlePaddle integrations.
9) Alibaba Cloud and Hanguang 800 announcements (APSARA Conference 2019 onward): Inference performance and internal deployment claims.
10) Tencent announcements (2023–2024): Updates on in-house accelerators and cloud AI offerings; emphasis on NVIDIA plus domestic alternatives for regulated workloads.
11) iFlytek press releases (2023–2024): Large-model training and deployment with Huawei Ascend clusters.
12) Domestic DC vendors (Huawei CloudEngine, H3C, Ruijie) 400/800G DC switch product collateral (2023–2025) and optics vendor releases.
13) Industry analyses (Reuters, Financial Times, Caixin, SCMP, 2023–2024): Pricing and availability of NVIDIA H100-class parts in China; developments at Biren and Moore Threads.
14) Liquid cooling adoption in China DCs: Vendor whitepapers and carrier/operator presentations (China Telecom/Unicom/Mobile) on high-density AI cluster builds.

Notes on Citations: This report aggregates public materials from vendor documentation, Chinese and international press, and official government releases through late 2024 and early 2025. Where precise MLPerf Training figures are not publicly available, we reference MLPerf Inference and vendor/customer case studies. Buyers should request up-to-date benchmark packs and third-party audits when making procurement decisions.
