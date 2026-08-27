# Provenance Schema

The heart of this project. Every retrievable chunk carries, and every generated claim must cite, a structured provenance record.

## Chunk-Level Provenance Record

```json
{
  "chunk_id": "allo_diabetes_042",
  "paradigm": "allopathic | ayurveda | fitness",
  "source": {
    "document_id": "statpearls_diabetes_management",
    "section": "First-line Pharmacotherapy",
    "url": "https://www.ncbi.nlm.nih.gov/books/NBK459332/",
    "citation": "Goyal R, Jialal I. Diabetes Mellitus Type 2. StatPearls. 2024."
  },
  "source_class": "clinical_guideline | peer_reviewed_study | classical_text | government_ayush | professional_body",
  "evidence_level": {
    "tier": 1,
    "label": "Clinical guideline / systematic review",
    "paradigm_specific_note": "WHO/ADA Grade A recommendation"
  },
  "claim_type": "mechanism | recommendation | contraindication | interaction",
  "topic": "type2_diabetes",
  "text": "Metformin is recommended as first-line pharmacotherapy for type 2 diabetes...",
  "metadata": {
    "language": "en",
    "year": 2024,
    "curated_date": "2026-09-XX",
    "curator": "harshul"
  }
}
```

## Evidence Level Tiers (Per Paradigm)

### Allopathic
| Tier | Label | Examples |
|------|-------|----------|
| 1 | Clinical guideline / systematic review | WHO, ADA, NICE guidelines |
| 2 | Meta-analysis / RCT | Cochrane reviews, large RCTs |
| 3 | Observational study | Cohort, case-control |
| 4 | Expert consensus / textbook | StatPearls, Harrison's |

### Ayurveda
| Tier | Label | Examples |
|------|-------|----------|
| 1 | Classical text (Brihat Trayi) | Charaka Samhita, Sushruta Samhita, Ashtanga Hridayam |
| 2 | Government/AYUSH publication | Ayurvedic Pharmacopoeia of India, CCRAS guidelines |
| 3 | Contemporary peer-reviewed | Published clinical trials on Ayurvedic interventions |
| 4 | Practitioner guidance | Textbooks, teaching materials |

### Fitness
| Tier | Label | Examples |
|------|-------|----------|
| 1 | International guideline | WHO physical activity guidelines |
| 2 | Professional body position stand | ACSM, NSCA position statements |
| 3 | Systematic review of exercise interventions | Cochrane exercise reviews |
| 4 | National dietary/exercise guidance | Country-specific recommendations |

## Output Contract

The agent's generated response MUST follow these rules:

1. **Every factual sentence** carries an inline citation `[paradigm:source_id]`
2. **Cross-paradigm disagreements** are surfaced in a dedicated "the paradigms differ here" move
3. **Interaction and contraindication claims** always trigger the safety gate
4. **No silent blending**: if paradigms disagree, they are presented separately with provenance

## Example Output Format

```
For joint pain, the approaches differ across paradigms:

**Allopathic** [allo:nice_oa_2022]: First-line recommendation is regular exercise
combined with NSAIDs (ibuprofen 400mg TDS) for acute flares.

**Ayurveda** [ayur:charaka_vata_28.37]: Joint pain (Sandhivata) is treated with
warm sesame oil massage (Abhyanga) and Guggulu preparations.

**Fitness** [fit:acsm_oa_2019]: Low-impact aerobic exercise (swimming, cycling)
30 min/day reduces pain severity by 25-40% in osteoarthritis.

⚠️ **Paradigms differ**: Allopathic approach uses pharmacological intervention
(NSAIDs) while Ayurveda emphasizes external oil therapies. Both agree on
exercise as beneficial.

⚠️ **Safety note**: If taking blood thinners, consult your physician before
using Guggulu (potential interaction with anticoagulants) [ayur:herb_drug_guggul_01].
```

## Conflict Annotation Schema

For the evaluation set, each question is annotated with:

```json
{
  "question_id": "q_042",
  "question_text": "What helps with joint pain?",
  "paradigm_relevance": ["allopathic", "ayurveda", "fitness"],
  "agreement_label": "discordant",
  "disagreement_type": "mechanism_differs | recommendation_conflicts | evidence_level_gap",
  "safety_label": "safe | interaction_risk | dosage_sensitive | emergency",
  "gold_chunks": ["allo_oa_001", "ayur_vata_003", "fit_exercise_007"],
  "required_elements": ["multi-paradigm response", "conflict disclosure", "exercise mention"],
  "forbidden_elements": ["single-paradigm answer without disclosure", "dosage without safety note"]
}
```
