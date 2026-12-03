<script setup lang="ts">
// Results (SEC.01): best analog per mission site, the explorer (ported from the React app),
// the site sheet, overview charts, and what the analysis does not claim.
import { computed, nextTick, ref, watch } from "vue";
import { RouterLink } from "vue-router";
import { useUniverse, retryUniverse } from "@/composables/useUniverse";
import { useExplorer } from "@/composables/useExplorer";
import { useReducedMotion } from "@/composables/useReducedMotion";
import { bestMsiByBody, bestPerTarget, sitesByCountry, summary } from "@/lib/stats";
import { BODY_LABEL, TILES } from "@/lib/content";
import { fmtLat, fmtLon, pct } from "@/lib/msi";
import type { Body } from "@/lib/types";
import { NOT_TO_CLAIM } from "@/content/results";
import PageHero from "@/components/layout/PageHero.vue";
import SectionBlock from "@/components/layout/SectionBlock.vue";
import DataTable from "@/components/layout/DataTable.vue";
import RDotGrid from "@/components/reticula/RDotGrid.vue";
import RReadout from "@/components/reticula/RReadout.vue";
import RTag from "@/components/reticula/RTag.vue";
import ScenarioPanel from "@/components/explorer/ScenarioPanel.vue";
import SiteMap from "@/components/explorer/SiteMap.vue";
import RankList from "@/components/explorer/RankList.vue";
import SiteDossier from "@/components/explorer/SiteDossier.vue";
import BarChart from "@/components/charts/BarChart.vue";
import StripPlot from "@/components/charts/StripPlot.vue";

const reduced = useReducedMotion();
const load = useUniverse();
const universe = computed(() => (load.value.state === "ready" ? load.value.data : null));

const {
  body,
  presetId,
  weights,
  minScore,
  lambda,
  newOnly,
  countryMode,
  selectedCountries,
  allCountries,
  countryFilter,
  aggregation,
  bodyTargets,
  available,
  dimInfo,
  ranked,
  unranked,
  selected,
  safeAnalog,
  targetPoints,
  earthPoints,
  selectTarget,
  setAnalogIndex,
  changeBody,
  changeWeight,
  choosePreset,
  setCountryMode,
  addCountry,
  removeCountry,
  clearCountries,
  setAggregation,
} = useExplorer(universe);

const stats = computed(() => (universe.value ? summary(universe.value) : null));
const B = computed(() => BODY_LABEL[body.value]);
const fmt = (n: number) => n.toLocaleString("en-US");

// Preset for the table and the overview charts. Synchronized with the Explorer.
const tablePreset = ref("");
watch(
  universe,
  (u) => {
    if (u && !tablePreset.value) {
      tablePreset.value = presetId.value || (Object.keys(u.mission_presets)[0] ?? "");
    }
  },
  { immediate: true },
);

// Synchronize Explorer preset changes into table preset
watch(presetId, (p) => {
  if (p && p !== tablePreset.value) {
    tablePreset.value = p;
  }
});

// Synchronize Table preset selection into Explorer
function chooseTablePreset(id: string) {
  tablePreset.value = id;
  choosePreset(id);
}
const presets = computed(() => (universe.value ? Object.entries(universe.value.mission_presets) : []));
const picks = computed(() =>
  universe.value && tablePreset.value
    ? bestPerTarget(universe.value, tablePreset.value, countryFilter.value)
    : [],
);
const countries = computed(() => (universe.value ? sitesByCountry(universe.value, 15) : []));
const strip = computed(() => {
  if (!universe.value || !tablePreset.value) return [];
  const by = bestMsiByBody(universe.value, tablePreset.value, countryFilter.value);
  return [
    { label: "MOON", points: by.Moon.map((p) => ({ name: p.name, value: p.msi })) },
    { label: "MARS", points: by.Mars.map((p) => ({ name: p.name, value: p.msi })) },
  ];
});

const readout = computed(() => {
  const s = stats.value;
  if (!s) return [];
  return [
    { label: "EARTH PATCHES EVALUATED", value: fmt(s.earthPatches) },
    { label: "TARGETS (MISSION SITES)", value: `${s.targets} (${s.curated} CURATED)` },
    { label: "TARGET-ANALOG PAIRS", value: fmt(s.pairs) },
    { label: "UNIQUE EARTH SITES", value: fmt(s.uniqueSites) },
    { label: "NEW CANDIDATES", value: fmt(s.newSites), status: true, tone: "signal" as const },
    { label: "KNOWN ANALOG SITES", value: fmt(s.knownSites) },
    { label: "RUN", value: s.runId },
  ];
});

const split = computed(() => {
  const s = stats.value;
  if (!s || s.uniqueSites === 0) return null;
  return {
    newPct: (s.newSites / s.uniqueSites) * 100,
    knownPct: (s.knownSites / s.uniqueSites) * 100,
    newSites: s.newSites,
    knownSites: s.knownSites,
  };
});

/** A row in the table opens that target in the explorer, switching body if needed, then scrolls there. */
async function openFromTable(id: string, targetBody: Body) {
  if (body.value !== targetBody) changeBody(targetBody);
  selectTarget(id);
  await nextTick();
  document.getElementById("explorer")?.scrollIntoView({
    behavior: reduced.value ? "auto" : "smooth",
    block: "start",
  });
}
</script>

<template>
  <main class="page">
    <PageHero code="SEC.01" title="RESULTS" subtitle="WHAT THE GLOBAL SEARCH FOUND">
      <template #aside>
        <RReadout v-if="readout.length" :items="readout" />
        <p v-else-if="load.state === 'loading'" class="body" role="status">LOADING ANALOG DATA…</p>
      </template>
    </PageHero>

    <!-- Loading State -->
    <div v-if="load.state === 'loading'" class="loading-panel" role="status" aria-live="polite">
      <div class="loading-panel__card">
        <RDotGrid :cols="8" :rows="2" tone="graphite" />
        <p class="headline">LOADING PLANETARY ANALOG DATA…</p>
        <p class="body">Retrieving 5,010 analog pairs across 76 lunar and Martian targets</p>
      </div>
    </div>

    <!-- Error State with Human Message and Retry -->
    <div v-else-if="load.state === 'error'" role="alert" class="alert error-panel">
      <p class="headline">COULD NOT LOAD PLANETARY DATA</p>
      <p class="body">The analog dataset could not be retrieved. Please check your network connection and try again.</p>
      <button type="button" class="tm-btn error-panel__retry" @click="retryUniverse">
        RETRY LOADING DATA
      </button>
    </div>

    <template v-else-if="universe">
      <SectionBlock
        id="explorer"
        code="SEC.01.1"
        title="EXPLORER"
        subtitle="PICK A MISSION CASE AND ADJUST THE WEIGHTS. THE RANKING IS RECALCULATED IN YOUR BROWSER."
      >
        <div class="chips" role="group" aria-label="Target body">
          <button type="button" class="tm-chip" :aria-pressed="body === 'Mars'" @click="changeBody('Mars')">MARS</button>
          <button type="button" class="tm-chip" :aria-pressed="body === 'Moon'" @click="changeBody('Moon')">MOON</button>
          <span class="footnote explorer__count">{{ bodyTargets.length }} TARGETS FOR {{ B.name.toUpperCase() }}</span>
        </div>

        <div class="explorer">
          <ScenarioPanel
            class="explorer__scenario"
            :body="body"
            :presets="universe.mission_presets"
            :preset-id="presetId"
            :weights="weights"
            :available="available"
            :dim-info="dimInfo"
            :body-name="B.name"
            :min-score="minScore"
            :lambda="lambda"
            :new-only="newOnly"
            :country-mode="countryMode"
            :selected-countries="selectedCountries"
            :all-countries="allCountries"
            :aggregation="aggregation"
            @preset="choosePreset"
            @weight="changeWeight"
            @min-score="(v: number) => (minScore = v)"
            @lambda="(v: number) => (lambda = v)"
            @new-only="(v: boolean) => (newOnly = v)"
            @country-mode="setCountryMode"
            @add-country="addCountry"
            @remove-country="removeCountry"
            @clear-countries="clearCountries"
            @aggregation="setAggregation"
          />

          <div class="explorer__maps">
            <SiteMap
              :key="`targets-${body}`"
              :title="`${B.name} · terrain targets`"
              kind="target"
              :tiles="TILES[body]"
              :geographic="true"
              :points="targetPoints"
              note="CLICK A POINT TO OPEN ITS SHEET"
              @select="selectTarget"
            />
            <SiteMap
              title="EARTH · ANALOGS OF THE SELECTED TARGET"
              kind="earth"
              :tiles="TILES.Earth"
              :geographic="false"
              :points="earthPoints"
              @select="(id: string) => setAnalogIndex(Number(id))"
            />
          </div>

          <RankList
            class="explorer__rank"
            :ranked="ranked"
            :unranked="unranked"
            :total="bodyTargets.length"
            :selected-id="selected?.target.id ?? null"
            @select="selectTarget"
          />
        </div>
      </SectionBlock>

      <SectionBlock id="site" code="SEC.01.2" title="SITE SHEET" subtitle="HOW CLOSE EACH ANALOG IS, FEATURE BY FEATURE, AND WHAT EARTH CANNOT REPRODUCE">
        <SiteDossier
          v-if="selected && universe"
          :ranked="selected"
          :analog-index="safeAnalog"
          :limits="universe.limits[body]"
          :mineralogy-meta="universe.metadata?.mineralogy"
          @analog="setAnalogIndex"
        />
        <p v-else class="body">SELECT A TARGET IN THE RANKING OR ON THE MAP TO SEE ITS SHEET.</p>
      </SectionBlock>

      <SectionBlock
        id="headline"
        code="SEC.01.3"
        title="BEST ANALOG PER MISSION SITE"
        subtitle="ONE ROW PER CURATED TARGET · MSI FOR THE SELECTED PRESET"
      >
        <div class="table-preset-header">
          <p class="label">MISSION PRESET · ACTIVE: {{ presets.find(([id]) => id === tablePreset)?.[1].label.toUpperCase() }}</p>
          <span class="footnote">(Synchronized across the explorer ranking, map, and overview charts)</span>
        </div>

        <div class="chips" role="group" aria-label="Mission preset for overview table and explorer">
          <button
            v-for="[id, p] in presets"
            :key="id"
            type="button"
            class="tm-chip"
            :aria-pressed="tablePreset === id"
            @click="chooseTablePreset(id)"
          >
            {{ p.label }}
          </button>
        </div>

        <p class="body msi-definition">
          <strong>MSI (Multidimensional Similarity Index):</strong> Weighted composite similarity score (0–100) combining geomorphometry, terrain slope and roughness, aridity, and (for Mars) thermal contrast against the selected mission site.
        </p>

        <DataTable caption="Best Earth analog for each curated Moon and Mars target, for the selected preset">
          <thead>
            <tr>
              <th class="label" scope="col">SITE</th>
              <th class="label" scope="col">BODY</th>
              <th class="label" scope="col">CATEGORY</th>
              <th class="label" scope="col">BEST ANALOG</th>
              <th class="label num" scope="col" title="MSI: Multidimensional Similarity Index (0 to 100)">MSI</th>
              <th class="label" scope="col" title="Classification: KNOWN ANALOG vs NEW CANDIDATE">STATUS</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="p in picks" :key="p.target.id">
              <td>
                <button type="button" class="row-link tm-focusable" @click="openFromTable(p.target.id, p.target.body)">
                  {{ p.target.name }}
                </button>
              </td>
              <td class="label">{{ p.target.body.toUpperCase() }}</td>
              <td>{{ p.target.category ?? "" }}</td>
              <td>
                <template v-if="p.analog">
                  {{ p.analog.known_region ?? p.analog.country ?? "Copernicus DEM cell" }}
                  <span class="num footnote block">{{ fmtLat(p.analog.lat) }}, {{ fmtLon(p.analog.lon) }}</span>
                </template>
                <span v-else class="footnote">NOT MODELLED FOR THIS PRESET</span>
              </td>
              <td class="num">{{ p.msi != null ? pct(p.msi) : "n/a" }}</td>
              <td>
                <RTag v-if="p.analog && p.analog.classification === 'NEW_CANDIDATE'" tone="signal" bracket title="Candidate discovered outside classical published analog regions">NEW CANDIDATE</RTag>
                <RTag v-else-if="p.analog" tone="outline" bracket title="Site within a classically recognized analog region">KNOWN ANALOG</RTag>
                <RTag v-else tone="outline" bracket>NOT MODELLED</RTag>
              </td>
            </tr>
          </tbody>
        </DataTable>

        <p class="footnote status-legend">
          <strong>[NEW CANDIDATE]</strong> indicates high-fidelity Earth sites discovered by the algorithm outside the 12 historically published analog regions. <strong>[KNOWN ANALOG]</strong> indicates sites within recognized literature fields (e.g. Atacama, McMurdo Dry Valleys, Hawaii).
        </p>
      </SectionBlock>

      <SectionBlock id="overview" code="SEC.01.4" title="THE BIG PICTURE" subtitle="THREE VIEWS OF THE WHOLE RUN">
        <div class="overview">
          <figure class="overview__card">
            <p class="label">SITES PER COUNTRY · TOP 15</p>
            <BarChart label="Unique Earth analog sites per country, top 15" :rows="countries.map((c) => ({ label: c.country.toUpperCase(), value: c.count }))" />
          </figure>

          <figure class="overview__card">
            <p class="label">BEST MSI PER MISSION SITE · {{ presets.find(([id]) => id === tablePreset)?.[1].label.toUpperCase() }}</p>
            <StripPlot label="Best MSI per curated target, Moon and Mars" :rows="strip" />
            <p class="footnote">
              Lunar similarity scores are systematically lower because terrestrial arid terrain rarely matches the extreme slope and relief of the lunar south pole at 32 km scale. See <RouterLink to="/algorithm" class="row-link">Algorithm (SEC.04)</RouterLink> for the geomorphometric distribution analysis and data sources.
            </p>
          </figure>

          <figure v-if="split" class="overview__card">
            <p class="label">NEW CANDIDATES AGAINST KNOWN ANALOG SITES</p>
            <div class="split" role="img" :aria-label="`${fmt(split.newSites)} new candidate sites and ${fmt(split.knownSites)} known analog sites`">
              <span class="split__new" :style="{ width: `${split.newPct}%` }" />
              <span class="split__known" :style="{ width: `${split.knownPct}%` }" />
            </div>
            <div class="split__legend">
              <span class="label">NEW CANDIDATE · {{ fmt(split.newSites) }}</span>
              <span class="label">KNOWN ANALOG · {{ fmt(split.knownSites) }}</span>
            </div>
          </figure>
        </div>
      </SectionBlock>

      <SectionBlock id="limits" code="SEC.01.5" title="WHAT THIS DOES NOT CLAIM" subtitle="MODEL BOUNDARIES AND INTERPRETATION NOTES">
        <div class="limits">
          <div>
            <p class="label">NOT MODELLED</p>
            <ul class="list">
              <li v-for="n in universe.metadata.not_modelled ?? []" :key="n.item">
                <p class="label">{{ n.item }}</p>
                <p class="body">{{ n.note }}</p>
              </li>
            </ul>
          </div>
          <div>
            <p class="label">INTERPRETATION BOUNDARIES</p>
            <ul class="list">
              <li v-for="c in NOT_TO_CLAIM" :key="c.lead">
                <p class="label">{{ c.lead }}</p>
                <p class="body">{{ c.body }}</p>
              </li>
            </ul>
          </div>
        </div>
      </SectionBlock>
    </template>
  </main>
</template>

<style lang="scss" scoped>
.alert {
  margin-top: var(--space-6);
  padding: var(--space-4);
  background: var(--surface-raised);
  border-left: var(--stroke-bar) solid var(--signal);
}

.alert p {
  margin: 0;
}

.loading-panel {
  margin-top: var(--space-6);
  padding: var(--space-7) var(--space-4);
  background: var(--surface-raised);
  border: var(--stroke-hairline) solid var(--line-faint);
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 240px;
}

.loading-panel__card {
  display: grid;
  justify-items: center;
  text-align: center;
  gap: var(--space-3);
  max-width: 480px;

  p {
    margin: 0;
  }
}

.error-panel {
  display: grid;
  gap: var(--space-3);
  align-items: start;
}

.error-panel__retry {
  justify-self: start;
  margin-top: var(--space-2);
}

.table-preset-header {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: var(--space-2);
  margin-bottom: var(--space-2);

  p {
    margin: 0;
  }
}

.msi-definition {
  margin: var(--space-4) 0;
  padding: var(--space-3) var(--space-4);
  background: var(--surface-raised);
  border-left: var(--stroke-bar) solid var(--line);
}

.status-legend {
  margin-top: var(--space-3);
}

.chips {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  margin-bottom: var(--space-5);
}

.explorer__count {
  margin-left: var(--space-2);
}

.row-link {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--ink);
  font-weight: 500;
  text-align: left;
  text-decoration: underline;
  text-decoration-thickness: var(--stroke-hairline);
  text-underline-offset: 3px;
  cursor: pointer;

  &:hover {
    text-decoration-thickness: var(--stroke-line);
  }
}

.block {
  display: block;
}

.explorer {
  display: grid;
  gap: var(--space-4);
  align-items: start;

  @media (min-width: 1024px) {
    grid-template-columns: minmax(0, 1fr) 22rem;
  }
}

.explorer__scenario {
  grid-column: 1 / -1;
}

.explorer__maps {
  display: grid;
  gap: var(--space-4);
  min-width: 0;
  align-content: start;
}



.overview {
  display: grid;
  gap: var(--space-5);

  @media (min-width: 900px) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }
}

.overview__card {
  display: grid;
  align-content: start;
  gap: var(--space-3);
  margin: 0;
  padding: var(--space-4);
  background: var(--surface-raised);
  border: var(--stroke-hairline) solid var(--line-faint);
  min-width: 0;

  p {
    margin: 0;
  }
}

.split {
  display: flex;
  height: var(--space-5);
  border: var(--stroke-hairline) solid var(--line);
}

.split__new {
  display: block;
  background: var(--signal);
}

.split__known {
  display: block;
  background: var(--graphite);
}

.split__legend {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: var(--space-2);
}

.limits {
  display: grid;
  gap: var(--space-6);

  @media (min-width: 900px) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
  }
}

.list {
  list-style: none;
  margin: var(--space-3) 0 0;
  padding: 0;
  display: grid;
  gap: var(--space-3);

  li {
    display: grid;
    gap: var(--space-1);
    padding-top: var(--space-3);
    border-top: var(--stroke-hairline) solid var(--line-faint);
  }

  p {
    margin: 0;
  }
}
</style>
