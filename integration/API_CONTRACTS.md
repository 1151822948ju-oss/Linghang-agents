# Proposed API Contract (Not Implemented)

```ts
type MethodologyRequest = {
  matterId: string;
  expertId: "brandeis";
  jurisdiction: string[];
  proceduralStage: string;
  userGoal: string;
  knownFacts: FactItem[];
  sourceInventory: EvidenceRef[];
  baseAnalysis: BaseLegalAnalysis;
};

type MethodologyResult = {
  expertId: "brandeis";
  status: "complete" | "partial" | "not_applicable" | "insufficient_facts" | "insufficient_sources";
  premiseRegister: PremiseItem[];
  evidenceGaps: EvidenceGap[];
  counterarguments: Counterargument[];
  methodologySources: EvidenceRef[];
  currentLawSources: EvidenceRef[];
  recommendedNextSteps: ActionItem[];
  limitations: string[];
  disclaimer: string;
};
```

Invariants: methodology and current-law source arrays are separate; every reference is locatable; no result can contain an unapproved candidate as a rule; `not_applicable` is a successful no-op.
