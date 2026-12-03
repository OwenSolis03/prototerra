// Copy for the Results page: model scope and interpretation boundaries (SEC.01.5).

export interface Claim {
  lead: string;
  body: string;
}

export const NOT_TO_CLAIM: Claim[] = [
  {
    lead: "Regional scale, not outcrop-level fidelity.",
    body: "Scores evaluate 32 km patches at 500 m resolution across topography, roughness, aridity, regional lithology, and (where applicable) thermal contrast, dust seasonality, and cold-trap ice. They do not measure meter-scale rock size distributions, soil cohesion, or spectral mineralogy.",
  },
  {
    lead: "Relative similarity, not an absolute percentage.",
    body: "The Mission Similarity Index (MSI) measures similarity relative to Earth's own variability and depends on the selected mission weights. Lunar scores are systematically lower because terrestrial arid terrain rarely matches the extreme slope and relief of the lunar south pole at 32 km scale (see Algorithm for geomorphometry details).",
  },
  {
    lead: "Permanent ice sheets vs. bare ground.",
    body: "Missing NDVI values over permanent snow and ice are treated as bare ground, so the aridity layer cannot distinguish ice sheets from exposed rock in Antarctica and Greenland. Ice-surface patches are capped at 3 per ranking (exempt in the Water Ice & ISRU preset).",
  },
  {
    lead: "Artemis III region anchors.",
    body: "NASA publishes candidate lunar south pole landing regions by name rather than fixed point coordinates. Each Artemis III region in this dataset is anchored to the corresponding named feature in the USGS/IAU Gazetteer of Planetary Nomenclature.",
  },
  {
    lead: "Coverage gaps are never extrapolated.",
    body: "All rankings come from the full 40,244-patch Earth evaluation (pipeline v2). When a planetary target lacks data for a dimension, that dimension is omitted; if remaining preset weights fall below 60%, the target is left unranked. Missing Earth data scores 0 (no evidence, no credit).",
  },
];
