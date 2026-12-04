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
  "source",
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
const originalCount = scenarios.filter((scenario) => scenario.source === "Simple Excellence").length;
if (aiCount !== 20 || originalCount !== 43) {
  throw new Error(`Expected 20 AI-GTM and 43 original scenarios; received ${aiCount} and ${originalCount}`);
}

console.log(`Validated ${scenarios.length} scenarios (${originalCount} original, ${aiCount} AI-GTM).`);
