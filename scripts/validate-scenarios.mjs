import fs from "node:fs";

const scenarios = JSON.parse(fs.readFileSync(new URL("../src/data/scenarios.json", import.meta.url)));
const required = [
  "id",
  "title",
  "summary",
  "symptoms",
  "rootCauses",
  "focusAreas",
  "managementPillars",
  "coachingInterventions",
  "followUpMetrics",
  "collection",
];
const ids = new Set();

if (scenarios.length !== 103) {
  throw new Error(`Expected 103 scenarios, received ${scenarios.length}`);
}

for (const [index, scenario] of scenarios.entries()) {
  for (const field of required) {
    if (!(field in scenario) || scenario[field] === "" || scenario[field] == null) {
      throw new Error(`Scenario ${index + 1} is missing ${field}`);
    }
  }
  if (ids.has(scenario.id)) {
    throw new Error(`Duplicate scenario id: ${scenario.id}`);
  }
  ids.add(scenario.id);
}

const aiCount = scenarios.filter((scenario) => scenario.aiGtm).length;
const foundationCount = scenarios.filter((scenario) => scenario.collection === "foundation").length;
if (aiCount !== 20 || foundationCount !== 43) {
  throw new Error(`Expected 20 AI-GTM and 43 foundation scenarios; received ${aiCount} and ${foundationCount}`);
}

console.log(`Validated ${scenarios.length} scenarios (${foundationCount} foundation, ${aiCount} AI-GTM).`);
