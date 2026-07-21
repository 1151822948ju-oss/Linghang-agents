/** Dependency-free interfaces mirroring the P3 data-model baseline. */
export interface Chunk { chunk_id: string; source_id: string; expert_id: string; text: string; content_hash: string; }
export interface CaseCard { case_card_id: string; expert_id: string; source_ids: string[]; case_name: string; review_status: string; }
export interface MethodologyCandidate { candidate_id: string; expert_id: string; candidate_name: string; source_support: string[]; human_review_status: string; }
export interface ApprovedMethodologyRule { methodology_rule_id: string; expert_id: string; name: string; source_support: string[]; status: string; }
