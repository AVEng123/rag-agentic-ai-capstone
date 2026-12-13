# Week 4: Indian railway two-model comparison

**Method:** 10 publicly sourced railway questions; the same short, manually curated reference excerpt supplied to both models. These are real API responses, not a retrieval-pipeline evaluation. Source excerpts are paraphrases and should be checked against the linked primary documents.

**Pricing note:** Costs use the configured USD-per-million-token rates in `src/pipeline/cost.py`; verify rates against current provider pricing.

## Cost summary

| Model | Answers | Input tokens | Output tokens | Total USD | Average USD | <= $0.01 avg |
|---|---:|---:|---:|---:|---:|---|
| gpt-4o-mini | 10 | 1088 | 475 | $0.00044820 | $0.00004482 | Yes |
| gpt-4o | 10 | 1088 | 525 | $0.00797000 | $0.00079700 | Yes |

## Individual answers

### Q1 (easy): What is the safety purpose of Kavach on Indian Railways?

Reference: https://rb.indianrailways.gov.in/uploads/directorate/signal/2026/Implemenation%20of%20Appd%20Kavach%20IR-ATP%2008_12_2025.pdf

**gpt-4o-mini** (input 107, output 29, cost $0.00003345):

The safety purpose of Kavach on Indian Railways is to prevent signal passing at danger, overspeeding, and to activate braking when necessary.

**gpt-4o** (input 107, output 36, cost $0.00062750):

Kavach serves as a safety aid to locomotive pilots on Indian Railways. It helps prevent signal passing at danger and overspeeding, and it can activate braking when necessary.

### Q2 (medium): What is the relationship between a station signalling plan, interlocking table of control and a Kavach control table?

Reference: https://rdso.indianrailways.gov.in/uploads/files/KAVACH%20Control%20Guideline.pdf

**gpt-4o-mini** (input 113, output 32, cost $0.00003615):

The relationship is that the preparation of the Kavach control table is based on various elements, including the station signalling interlocking plan and the station table of control.

**gpt-4o** (input 113, output 71, cost $0.00099250):

The relationship is that the preparation of a Kavach control table is based on the station signalling interlocking plan and the station table of control. These elements, along with the approved RFID tag/TIN layout, TSRMS database, and adjacent stationary Kavach control table, are used as guidelines for preparing the Kavach control table according to RDSO guidelines.

### Q3 (medium): How does automatic block signalling determine when an automatic stop signal can clear?

Reference: https://rb.indianrailways.gov.in/uploads/directorate/signal/2023/20-Automatic%20Block%20Signalling.pdf

**gpt-4o-mini** (input 99, output 24, cost $0.00002925):

An automatic stop signal can clear only when the line to the next stop signal and an adequate distance beyond it are clear.

**gpt-4o** (input 99, output 30, cost $0.00054750):

Automatic block signalling determines when an automatic stop signal can clear by ensuring that the line to the next stop signal and an adequate distance beyond it are clear.

### Q4 (easy): How do Eastern and Western Dedicated Freight Corridors differ in their primary freight traffic focus?

Reference: https://rdso.indianrailways.gov.in/railwayboard/uploads/directorate/infra/downloads/dfc_project.pdf

**gpt-4o-mini** (input 100, output 27, cost $0.00003120):

Eastern DFC primarily serves coal and steel traffic, while Western DFC largely serves container traffic connecting western ports with the northern hinterland.

**gpt-4o** (input 100, output 31, cost $0.00056000):

The Eastern Dedicated Freight Corridor primarily serves coal and steel traffic, while the Western Dedicated Freight Corridor largely serves container traffic connecting western ports with the northern hinterland.

### Q5 (easy): Why are dedicated freight corridors important for freight capacity and reliability in India?

Reference: https://dfccil.com/Home/DynemicPages?MenuId=3

**gpt-4o-mini** (input 98, output 57, cost $0.00004890):

Dedicated freight corridors are important for freight capacity and reliability in India because they aim to address issues such as congested mixed passenger-freight trunk routes, low freight speeds, and unreliable transit. By focusing on these specific problems, dedicated freight corridors enhance capacity, reliability, and logistics competitiveness.

**gpt-4o** (input 98, output 54, cost $0.00078500):

Dedicated freight corridors are important for freight capacity and reliability in India because they address the issues of congested mixed passenger-freight trunk routes, low freight speeds, and unreliable transit. By having dedicated corridors, there is an improvement in capacity, reliability, and logistics competitiveness.

### Q6 (medium): What does the Kavach control-table guidance say about the inputs used to determine movement authority?

Reference: https://rdso.indianrailways.gov.in/uploads/Specification%20of%20KAVACH%20%28The%20Indian%20Railway%20ATP%29-KAVACH%20Control%20Table%20Guidelines-%20Amdt-4.pdf

**gpt-4o-mini** (input 105, output 16, cost $0.00002535):

The Kavach control-table guidance states that movement authority depends on applicable signalling conditions.

**gpt-4o** (input 105, output 39, cost $0.00065250):

The Kavach control-table guidance states that the movement authority depends on inputs such as signal aspects, route and overlap status, RFID tag/TIN layouts, and information from adjacent stationary Kavach systems.

### Q7 (medium): Why are onboard Kavach configuration parameters relevant to braking-curve calculations?

Reference: https://rdso.indianrailways.gov.in/uploads/Annexure-A2-Specification%20of%20Kavach%20%28The%20Indian%20Railway%20ATP%29-%20Onboard%20KAVACH%20Configurable%20Parameters%20Amdt-1.pdf

**gpt-4o-mini** (input 104, output 48, cost $0.00004440):

Onboard Kavach configuration parameters are relevant to braking-curve calculations because they include essential factors such as emergency-brake deceleration and brake build-up time, which must be defined for the rolling stock to set accurate onboard braking-curve values.

**gpt-4o** (input 104, output 52, cost $0.00078000):

The onboard Kavach configuration parameters are relevant to braking-curve calculations because they define the emergency-brake deceleration and brake build-up time, along with locomotive and wheel-related parameters. These are critical to accurately setting the braking-curve values for the rolling stock.

### Q8 (medium): What engineering controls are relevant to stationary Kavach network interface reliability?

Reference: https://rdso.indianrailways.gov.in/uploads/Annexure-A3-Specification%20of%20Kavach%20%28The%20Indian%20Railway%20ATP%29-%20Stationary%20KAVACH%20Configurable%20Parameters%20Amdt-3%2016_07_2024%20Final%20Signed.pdf

**gpt-4o-mini** (input 94, output 34, cost $0.00003450):

The relevant engineering controls for stationary Kavach network interface reliability include redundant Ethernet rings for vital entities, version checks, heartbeat messages, and station-to-station handover messages.

**gpt-4o** (input 94, output 40, cost $0.00063500):

The engineering controls relevant to stationary Kavach network interface reliability include implementing redundant Ethernet rings for vital entities. Additionally, interface requirements involve version checks, heartbeat messages, and station-to-station handover messages.

### Q9 (hard): A train passes a stop signal at danger. Does Kavach automatically authorize movement beyond it, and which operational rules still apply? Explain the limits of what can be concluded from the reference.

Reference: https://rb.indianrailways.gov.in/uploads/directorate/signal/2026/Implemenation%20of%20Appd%20Kavach%20IR-ATP%2008_12_2025.pdf

**gpt-4o-mini** (input 135, output 107, cost $0.00008445):

The reference excerpt indicates that Kavach is an additional safety aid designed to help prevent SPAD (Signal Passed At Danger) and overspeeding. However, it explicitly states that its use must not override regular train operating rules, codes, and manuals. Therefore, Kavach does not automatically authorize movement beyond a stop signal at danger; the existing operational rules still apply. The limits of what can be concluded from the reference are that while Kavach offers protection, it does not change the fundamental requirements of train operation regarding signals and safety protocols.

**gpt-4o** (input 135, output 94, cost $0.00127750):

The reference excerpt establishes that Kavach is an additional safety aid for preventing SPAD (Signal Passed At Danger) and overspeeding but does not authorize automatic movement beyond a stop signal at danger. Kavach's use must not override regular train operating rules, codes, and manuals. Therefore, operational rules still apply, and Kavach does not provide movement authority for passing a signal at danger. The reference does not detail any specific movement authority or provide instructions for such scenarios.

### Q10 (hard): Can the reference alone prove that redundant stationary Kavach Ethernet rings guarantee uninterrupted safe operation during every network failure? Identify what is known and what must still be validated.

Reference: https://rdso.indianrailways.gov.in/uploads/Annexure-A3-Specification%20of%20Kavach%20%28The%20Indian%20Railway%20ATP%29-%20Stationary%20KAVACH%20Configurable%20Parameters%20Amdt-3%2016_07_2024%20Final%20Signed.pdf

**gpt-4o-mini** (input 133, output 101, cost $0.00008055):

The reference alone does not prove that redundant stationary Kavach Ethernet rings guarantee uninterrupted safe operation during every network failure. It states that the design requirements, such as redundant Ethernet rings and related messaging, do not, by themselves, establish failure coverage, availability, or complete safety under every fault.

What is known:
- There are design requirements for redundant Ethernet rings and messaging.

What must still be validated:
- The actual failure coverage, availability, and complete safety under various fault conditions through engineering verification and testing.

**gpt-4o** (input 133, output 78, cost $0.00111250):

The reference alone does not prove that redundant stationary Kavach Ethernet rings guarantee uninterrupted safe operation during every network failure. While it mentions redundant Ethernet rings for vital entities and related interface specifications such as heartbeat and version-check messaging, it explicitly states that these design requirements do not by themselves prove failure coverage, availability, or complete safety under every fault. These aspects require engineering verification and testing to be validated.

## Quality assessment and default-model decision

### Engineering assessment

Ten Indian railway engineering questions were evaluated using
identical reference excerpts for GPT-4o-mini and GPT-4o.

The two difficult questions were reviewed in detail.

Q9 - Kavach and signal passing at danger:

Both models distinguished Kavach's protection function from
authorization to proceed beyond a stop signal.

GPT-4o explicitly acknowledged that the reference did not
provide case-specific movement instructions.

Q10 - Stationary Kavach network redundancy:

Both models correctly recognized that redundant Ethernet
rings do not independently guarantee uninterrupted safe
operation under every possible network failure.

Both identified the need for engineering verification and
testing.

### Comparative quality

The two models produced broadly consistent answers on
the two difficult questions reviewed.

GPT-4o provided slightly more explicit qualification of
the available evidence.

The observed difference was not sufficient to demonstrate
a meaningful quality advantage for this experiment.

The remaining eight responses have not received a complete
source-by-source accuracy assessment.

### Cost comparison

GPT-4o-mini:
- Total estimated cost: USD 0.00044820
- Average estimated cost: USD 0.00004482

GPT-4o:
- Total estimated cost: USD 0.00797000
- Average estimated cost: USD 0.00079700

GPT-4o was approximately 17.8 times more expensive.

Both models met the USD 0.01 average-answer budget.

Costs are calculated using configured token pricing and
require confirmation against current provider rates.

### Default-model decision

Selected default: GPT-4o-mini

Reasons:

1. Significantly lower observed cost.
2. Appropriate responses on the two difficult questions reviewed.
3. No demonstrated quality improvement sufficient to justify
   GPT-4o's higher cost in those questions.
4. Compatibility with the existing capstone architecture.

GPT-4o remains an alternative for further quality evaluation.

### Limitations

This comparison uses manually supplied reference excerpts,
not automatic document retrieval.

It does not validate an end-to-end RAG retrieval pipeline.

The sample contains only ten questions.

The detailed qualitative review focuses on Q9 and Q10.

The results do not establish suitability for safety-critical
railway operations without additional verification.
