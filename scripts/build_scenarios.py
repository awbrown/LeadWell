#!/usr/bin/env python3
"""Build the public Lead Well scenario database.

The original 43 Simple Excellence scenarios remain the foundation. The script
normalizes their fields, replaces unsupported outcome claims with an observable
leadership move, and adds hand-authored GTM and AI-GTM scenarios.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from pathlib import Path


FOCUS_AREAS = {"Stakeholder Alignment", "Operational Rigor", "GTM Execution"}
MANAGEMENT_PILLARS = {"Innovation at Scale", "Predictable Revenue", "Sustainable Teams"}


def split_items(value: str) -> list[str]:
    value = (value or "").strip()
    if not value:
        return []
    parts = re.split(r"\s*;\s*|\n+", value)
    cleaned = []
    for part in parts:
        item = re.sub(r"^\s*\d+[.)]\s*", "", part).strip(" -\t")
        if item:
            cleaned.append(item)
    return cleaned


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", normalized.lower()).strip("-")


def infer_philosophies(focus_areas: list[str], pillars: list[str]) -> list[str]:
    values: list[str] = []
    if "Stakeholder Alignment" in focus_areas or "Innovation at Scale" in pillars:
        values.append("Innovation That Serves")
    if "Operational Rigor" in focus_areas or "Predictable Revenue" in pillars:
        values.append("Obsess Over Fundamentals")
    if "GTM Execution" in focus_areas or "Sustainable Teams" in pillars:
        values.append("Empower Through Values")
    values.append("Customer-Driven Culture")
    return list(dict.fromkeys(values))


def normalize_focus(values: list[str]) -> list[str]:
    aliases = {
        "Go-to-Market": "GTM Execution",
        "Go-to-Market Execution": "GTM Execution",
        "GTM": "GTM Execution",
    }
    normalized = [aliases.get(value, value) for value in values]
    return [value for value in normalized if value in FOCUS_AREAS]


def parse_original(path: Path) -> list[dict]:
    """Parse a CSV whose rows were exported with one extra quote wrapper."""
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    if not lines:
        return []
    header_line = lines[0]
    if header_line.startswith('"') and header_line.endswith('"'):
        header_line = header_line[1:-1].replace('""', '"')
    header = next(csv.reader([header_line]))
    scenarios = []
    for raw in lines[1:]:
        line = raw
        if line.startswith('"') and line.endswith('"'):
            line = line[1:-1].replace('""', '"')
        values = next(csv.reader([line]))
        if len(values) != len(header):
            raise ValueError(f"Unexpected source row width {len(values)}: {values[:2]}")
        row = dict(zip(header, values))
        focus = normalize_focus(split_items(row["Pillars"])) or ["Operational Rigor"]
        pillars = [item for item in split_items(row["Principles"]) if item in MANAGEMENT_PILLARS]
        if not pillars:
            pillars = ["Predictable Revenue"]
        summary = row["Summary"].strip()
        title = row["Title"].strip()
        scenarios.append(
            {
                "id": slugify(title),
                "title": title,
                "stage": "Diagnose",
                "category": "Field Leadership",
                "summary": summary,
                "symptoms": split_items(row["Symptoms"]),
                "rootCauses": split_items(row["Root Causes"]),
                "focusAreas": focus,
                "managementPillars": pillars,
                "philosophies": infer_philosophies(focus, pillars),
                "coachingInterventions": split_items(row["Coaching Interventions"]),
                "enablementActions": split_items(row["Enablement Actions"]),
                "followUpMetrics": split_items(row["Follow-Up Metrics"]),
                "leadershipNarrative": (
                    f"Make the condition visible: {summary.rstrip('.')} Then coach the observable "
                    "behavior, install the smallest useful system, and inspect it in cadence."
                ),
                "tags": sorted(set(focus + pillars + ["coaching", "field scenario"])),
                "source": "Simple Excellence",
                "aiGtm": False,
            }
        )
    return scenarios


def make_scenario(
    title: str,
    stage: str,
    category: str,
    summary: str,
    symptoms: str,
    roots: str,
    focus: str,
    pillar: str,
    coaching: str,
    metric: str,
    tags: str,
    *,
    ai: bool = False,
) -> dict:
    focus_areas = normalize_focus(split_items(focus))
    pillars = [item for item in split_items(pillar) if item in MANAGEMENT_PILLARS]
    interventions = split_items(coaching)
    return {
        "id": slugify(title),
        "title": title,
        "stage": stage,
        "category": category,
        "summary": summary,
        "symptoms": split_items(symptoms),
        "rootCauses": split_items(roots),
        "focusAreas": focus_areas,
        "managementPillars": pillars,
        "philosophies": infer_philosophies(focus_areas, pillars),
        "coachingInterventions": interventions,
        "enablementActions": [
            "Give the team one shared artifact for the new behavior",
            "Practice the motion in the next manager or deal review",
        ],
        "followUpMetrics": split_items(metric),
        "leadershipNarrative": (
            f"{summary.rstrip('.')} The leadership move is to name the gap, coach the decision "
            "behind it, and make the expected behavior inspectable."
        ),
        "tags": sorted(set(split_items(tags) + focus_areas + pillars)),
        "source": "Lead Well AI-GTM expansion" if ai else "Lead Well expansion",
        "aiGtm": ai,
    }


CORE_EXPANSION = [
    ("Low Quality Work", "Execute", "Individual", "Work reaches customers or leaders before it meets the team standard.", "Rework is common; basic errors recur; reviewers fix the work themselves", "The standard is implied; feedback arrives late; speed is rewarded without a quality check", "Operational Rigor", "Sustainable Teams", "Define a visible quality bar; review one recent example against it; add a short pre-send check", "First-pass approval rate; repeat error count", "quality; feedback; craft"),
    ("Team Not Improving", "Coach", "Team", "The team repeats the same misses even after reviews and training.", "The same deal risks recur; retrospectives produce no owner; coaching notes do not change behavior", "Feedback is broad; practice is absent; managers do not revisit commitments", "GTM Execution", "Sustainable Teams", "Pick one behavior for the next two weeks; rehearse it; inspect one example per rep", "Behavior adoption rate; repeated miss count", "learning; coaching; behavior"),
    ("Constantly Hiring New Team Members", "Build", "Organization", "Hiring is masking an operating problem instead of adding healthy capacity.", "Roles turn over quickly; managers are always onboarding; productivity ramps vary widely", "Role expectations are unclear; selection and onboarding are disconnected; weak management goes unaddressed", "Operational Rigor", "Sustainable Teams", "Separate capacity need from attrition cause; audit the role scorecard; inspect the first 30 days", "Regrettable attrition; time to first qualified opportunity", "hiring; onboarding; capacity"),
    ("Rep Missed Deadlines", "Execute", "Individual", "A rep repeatedly misses internal or customer commitments.", "Follow-ups arrive late; handoffs surprise partners; dates move without warning", "Too many priorities; weak planning; the rep does not renegotiate early", "Operational Rigor", "Sustainable Teams", "Map current commitments; rank the vital few; require early renegotiation when a date is at risk", "Commitments met on time; advance-warning rate", "accountability; planning; trust"),
    ("Low Team Morale", "Coach", "Team", "Energy is falling because effort, clarity, and progress no longer connect.", "Meetings go quiet; collaboration drops; small setbacks feel final", "Priorities change without context; wins are invisible; the team lacks control over the work", "GTM Execution", "Sustainable Teams", "Name what is hard without theater; restore decision rights; show weekly evidence of progress", "Pulse confidence; voluntary peer support; regrettable attrition", "morale; clarity; culture"),
    ("Reps Not Getting Executive Customer Contacts", "Advance", "Opportunity", "Deals remain below the level where business priorities and tradeoffs are owned.", "Meetings stay technical; value is translated through one contact; access requests stall", "The rep has no executive hypothesis; the current contact sees access as a risk; value is too generic", "Stakeholder Alignment", "Innovation at Scale", "Draft a role-specific executive point of view; coach a give-get for access; use an internal sponsor", "Executive meetings secured; opportunities with a sponsor", "executive access; stakeholders; value"),
    ("Lack of Clarity on Team", "Build", "Team", "People cannot explain what matters now or who owns the next decision.", "Work duplicates; priorities conflict; meetings end without owners", "Strategy was announced but not translated; decision rights are vague; too many goals compete", "Operational Rigor", "Sustainable Teams", "Write the quarter on one page; assign decision owners; stop work that does not support the vital few", "Priority recall; decisions with named owner; stopped work", "clarity; ownership; focus"),
    ("Growing Bureaucracy in Sales Org", "Build", "Organization", "Controls meant to reduce risk are slowing customer work and weakening ownership.", "Approvals multiply; sellers maintain duplicate fields; leaders join routine decisions", "Exceptions became process; systems do not share data; trust is replaced with checkpoints", "Operational Rigor", "Predictable Revenue", "Trace one deal through the system; remove checks with no decision value; publish clear exception rules", "Cycle time; approval steps per deal; duplicate data entry", "bureaucracy; process; velocity"),
    ("Rep Disagreement with an Ecosystem Team Member", "Coach", "Partner", "A channel or internal partner conflict is spilling into the customer motion.", "Mixed messages reach the buyer; tasks stall; people defend territory", "Success measures differ; roles were never negotiated; the conflict is treated as personality", "Stakeholder Alignment", "Sustainable Teams", "Restate the shared customer outcome; map roles and decision rights; agree on one next proof point", "Joint actions completed; unresolved role conflicts", "partner; conflict; alignment"),
    ("Rep Not Hitting Targets", "Diagnose", "Individual", "A performance gap is visible, but the cause is still being guessed.", "Quota gap persists; activity changes weekly; coaching jumps between tactics", "The manager has not separated coverage, conversion, deal size, and cycle time", "Operational Rigor", "Predictable Revenue", "Decompose the gap; choose the leading constraint; write a two-week behavior plan", "Constraint-specific leading indicator; plan completion", "performance; diagnosis; targets"),
    ("Retail Customer Has Fragmented, Siloed Data", "Discover", "Customer", "The buyer cannot build a shared view of customers, inventory, or performance.", "Teams reconcile reports manually; definitions conflict; decisions arrive late", "Data ownership is split; integration priorities follow systems rather than decisions", "Stakeholder Alignment", "Innovation at Scale", "Anchor discovery in one costly decision; map the data and owners behind it; define the first usable view", "Time to decision; manual reconciliation hours; agreed data owners", "retail; data; discovery"),
    ("Omnichannel is a Strategy, Not a Reality", "Discover", "Customer", "The customer talks about connected journeys while teams and measures remain channel-bound.", "Handoffs break; offers conflict; leaders report channel success but customer friction rises", "No shared journey owner; incentives stay local; data arrives after the moment", "Stakeholder Alignment", "Innovation at Scale", "Choose one journey; map the breakpoints and owners; tie the first change to a customer outcome", "Journey completion; handoff failure rate; shared measures", "retail; omnichannel; journey"),
    ("Retail Buyer Skeptical of AI/Automation Value", "Advance", "Customer", "The buyer hears an AI claim but cannot connect it to a decision, risk, or operating metric.", "Interest stays polite; security questions arrive early; pilots lack a business owner", "The pitch leads with capability; proof is generic; governance is treated as a late objection", "Stakeholder Alignment", "Innovation at Scale", "Start with one expensive workflow; define human accountability; bring evidence and governance into discovery", "Named workflow owner; agreed baseline; pilot exit criteria", "retail; AI; value"),
    ("Lack of Content Management Strategy", "Build", "Enablement", "Sellers cannot find, trust, or adapt the material they need.", "Old decks circulate; reps rebuild assets; proof is hard to locate", "No owner or retirement rule; content follows launches rather than buyer decisions", "GTM Execution", "Innovation at Scale", "Audit content by buyer decision; assign owners and expiry dates; create a short path to approved proof", "Search success; asset reuse; expired content removed", "content; enablement; proof"),
    ("Inability to Leverage Data & Analytics for Sales Motion", "Diagnose", "Organization", "The team has dashboards but cannot turn them into a next move.", "Reports are reviewed without decisions; definitions differ; analysis arrives after the window", "Metrics lack owners and thresholds; data is not tied to cadence", "Operational Rigor", "Predictable Revenue", "Choose one decision per dashboard; define the threshold and owner; retire measures with no action", "Decision latency; measures with named action; dashboard usage", "analytics; metrics; decisions"),
    ("Customer Journeys Are Fragmented or Unmapped", "Discover", "Customer", "No one can see the full path from first interest through value realization.", "Handoffs lose context; messages repeat; expansion signals are missed", "Functions optimize local steps; journey ownership is absent; feedback is not shared", "Stakeholder Alignment", "Innovation at Scale", "Map one priority journey with customers; mark friction and evidence; assign owners to the seams", "Handoff defects; time between stages; journey owner coverage", "journey; handoffs; customer"),
    ("CRM Underutilization by Sales Team", "Execute", "System", "The CRM does not reflect the decisions managers and sellers are actually making.", "Fields are stale; side spreadsheets dominate; review time is spent repairing data", "Required fields do not serve the motion; leaders tolerate workarounds; automation adds friction", "Operational Rigor", "Predictable Revenue", "Reduce fields to decision value; run reviews from CRM; fix one friction point each week", "Field freshness; reviews run from CRM; duplicate trackers", "CRM; hygiene; system"),
    ("Inconsistent or Inaccessible Reporting", "Diagnose", "System", "Leaders debate whose report is right before they can discuss the business.", "Totals conflict; access depends on one analyst; definitions change across meetings", "Metric definitions and ownership are missing; source systems are not reconciled", "Operational Rigor", "Predictable Revenue", "Publish a metrics glossary; assign source and owner; validate the vital few before adding more", "Definition coverage; report reconciliation time; access failures", "reporting; metrics; truth"),
    ("AI Tools Not Adopted by Sales Reps", "Build", "AI-GTM", "AI tools were launched, but sellers do not trust them enough to change their work.", "Usage drops after training; outputs are copied then rewritten; managers avoid the tool", "The workflow was not chosen with reps; quality varies; success is measured as logins", "GTM Execution", "Sustainable Teams", "Choose one repeatable job; compare assisted and unassisted work; let reps shape the guardrails", "Weekly active workflow use; accepted output rate; time saved per completed job", "AI; adoption; workflow"),
    ("Supply Chain Disruptions Affect Sales Motion", "Advance", "Customer", "Operational uncertainty is changing what the customer can commit to and when.", "Dates move; deal scope narrows; procurement seeks flexibility", "The business case assumes stable inputs; risk owners are absent; scenarios are not modeled", "Stakeholder Alignment", "Predictable Revenue", "Bring operations and finance into the deal; model credible scenarios; design commercial options around risk", "Risk owners engaged; scenario plan agreed; date credibility", "supply chain; risk; commercial"),
    ("Customer Service Feedback Doesn’t Influence Sales", "Build", "Organization", "Sales keeps repeating promises and patterns that service teams know create friction.", "Objections recur; handoffs disappoint; renewal risk surprises sellers", "Feedback lives in another system; no cross-functional cadence turns it into action", "Stakeholder Alignment", "Sustainable Teams", "Bring service evidence into account reviews; tag recurring themes; change one play from the signal", "Themes closed; playbook changes; repeat complaint rate", "service; feedback; learning"),
    ("Engaging the Chief Revenue Officer (CRO)", "Advance", "Executive", "The CRO conversation is not yet tied to a revenue-system decision.", "Discussion stays at feature level; impact is framed as activity; no operating tradeoff is named", "The rep has not linked the problem to coverage, conversion, capacity, or predictability", "Stakeholder Alignment", "Predictable Revenue", "Frame the decision in revenue mechanics; show the cost of the current constraint; ask for the operating priority", "CRO priority confirmed; decision metric agreed", "CRO; executive; revenue"),
    ("Engaging the Chief Marketing Officer (CMO)", "Advance", "Executive", "The CMO cannot see how the proposal changes demand quality, brand trust, or growth efficiency.", "Conversation centers on output volume; sales and marketing measures conflict", "The point of view ignores audience and attribution realities", "Stakeholder Alignment", "Innovation at Scale", "Connect the motion to a customer segment and buying moment; align on one quality measure; show proof", "CMO priority confirmed; shared quality measure", "CMO; marketing; executive"),
    ("Engaging the VP of Commerce", "Advance", "Executive", "The commerce leader cannot connect the proposal to conversion, margin, and experience together.", "Pitch isolates a channel; operating constraints stay hidden; metrics compete", "Discovery did not map the full buying journey or commercial tradeoffs", "Stakeholder Alignment", "Innovation at Scale", "Map the priority journey; quantify the breakpoint; show how the operating model changes", "Journey owner engaged; breakpoint metric agreed", "commerce; executive; journey"),
    ("Engaging the VP of Supply Chain", "Advance", "Executive", "The supply-chain leader sees technology talk without a credible resilience or flow outcome.", "Discussion stalls on integration; risk and exception handling dominate", "The proposal does not start from a decision, constraint, or service level", "Stakeholder Alignment", "Innovation at Scale", "Lead with one flow constraint; map exception ownership; define the service and risk measure", "Constraint confirmed; service-level measure agreed", "supply chain; executive; operations"),
    ("Engaging the Chief Data Officer (CDO)", "Advance", "Executive", "The CDO sees another use case that may increase data risk or fragmentation.", "Questions center on lineage, access, and ownership; business sponsorship is weak", "The seller separates business value from data governance", "Stakeholder Alignment", "Innovation at Scale", "Pair the business decision with its data contract; name owners and controls; define a governed first use", "Data owner engaged; controls agreed; first use approved", "CDO; data; governance"),
    ("Engaging the Chief Technology Officer (CTO)", "Advance", "Executive", "The CTO cannot see why this change deserves architecture and delivery capacity now.", "Technical fit is discussed without priority; integration effort is vague", "The rep has not connected architecture choices to business urgency and operating risk", "Stakeholder Alignment", "Innovation at Scale", "Show the decision, constraint, and technical path together; make tradeoffs explicit; bring delivery evidence", "Technical sponsor named; path and tradeoffs agreed", "CTO; technology; executive"),
    ("Engaging the Chief Financial Officer (CFO)", "Advance", "Executive", "The CFO sees cost but not a controlled path to measurable value.", "Benefits are broad; assumptions are hidden; risk sits outside the model", "The business case relies on activity or aspiration instead of decision-grade economics", "Stakeholder Alignment", "Predictable Revenue", "Expose assumptions; tie value to a baseline; stage investment against proof and risk", "Baseline approved; assumptions owned; investment gates agreed", "CFO; finance; business case"),
    ("Manager Focuses Too Much on Forecast, Not Enough on Coaching", "Coach", "Manager", "The manager reports the number but does not improve the decisions that create it.", "1:1s become deal updates; reps wait for answers; the same risks return", "Forecast pressure crowds out practice; coaching has no protected cadence", "Operational Rigor", "Sustainable Teams", "Separate forecast and coaching sessions; choose one behavior per rep; inspect progress next week", "Coaching commitments completed; repeated risk rate", "manager; coaching; forecast"),
    ("Customer Sees Vendor as Commodity", "Advance", "Opportunity", "The customer cannot see a meaningful difference beyond price and feature coverage.", "Procurement takes control; demos look interchangeable; discount pressure rises", "Discovery stayed generic; the point of view lacks a hard choice or proof", "Stakeholder Alignment", "Innovation at Scale", "Name the costly status quo; show a distinct path and tradeoff; bring customer-relevant proof", "Business problem confirmed; non-price decision criteria", "differentiation; value; proof"),
    ("Lack of Buyer Consensus in Large Deals", "Advance", "Opportunity", "Stakeholders support different outcomes and no one owns the shared decision.", "Meetings repeat; requirements conflict; approval dates slip", "Stakeholder map is incomplete; tradeoffs stay private; the economic buyer is absent", "Stakeholder Alignment", "Predictable Revenue", "Map goals and vetoes; run a decision session; document shared criteria and unresolved tradeoffs", "Consensus map coverage; shared criteria agreed; open vetoes", "consensus; stakeholders; enterprise"),
    ("Sales Plays Not Followed by Team", "Execute", "Enablement", "A playbook exists, but it is not shaping live account or opportunity decisions.", "Reps improvise; managers coach differently; assets are opened only during training", "The play is too broad; it is not embedded in cadence; managers did not help build it", "GTM Execution", "Sustainable Teams", "Reduce the play to key decisions and artifacts; practice on live work; inspect it in manager rhythm", "Play artifact use; manager inspection rate; stage conversion", "playbook; enablement; adoption"),
    ("Territory Planning is Unclear or Imbalanced", "Plan", "Organization", "Coverage does not match market potential, capacity, or account needs.", "Some books are overloaded; whitespace is ignored; ownership disputes persist", "Segmentation and capacity assumptions are stale; exceptions are undocumented", "Operational Rigor", "Predictable Revenue", "Rebuild around potential and workload; publish rules; review exceptions with data", "Potential per rep; account coverage; ownership disputes", "territory; coverage; planning"),
    ("No Clear ICP or Target Account Strategy", "Plan", "Organization", "The team is spreading effort across accounts that do not share a reason to buy.", "Low response quality; messaging stays generic; pipeline does not convert", "ICP is a label, not evidence; product fit and urgency are mixed together", "Stakeholder Alignment", "Innovation at Scale", "Score accounts on problem, change event, fit, and access; test the pattern; narrow the list", "Qualified response rate; conversion by score; list concentration", "ICP; targeting; focus"),
    ("Executive Meetings Don’t Advance the Deal", "Advance", "Opportunity", "Executive time is secured, but the meeting creates no decision or change in access.", "Conversation is pleasant; next steps are vague; attendees delegate follow-up", "The meeting lacks a sharp point of view, decision, and give-get", "Stakeholder Alignment", "Innovation at Scale", "Write the decision objective; lead with a business tension; close on owner, evidence, and date", "Meetings with decision outcome; executive next steps", "executive meeting; decision; access"),
    ("Deals Die in Legal or Procurement", "Close", "Opportunity", "Commercial and legal work begins after urgency and sponsorship have already weakened.", "Redlines start late; security surprises appear; discounts replace tradeoffs", "Close planning omitted procurement, legal, security, and fallback positions", "Operational Rigor", "Predictable Revenue", "Map the paper process early; agree give-gets and escalation paths; keep the business sponsor active", "Paper-process start date; unresolved redlines; sponsor engagement", "legal; procurement; close"),
    ("Product-Led Demos Confuse the Buyer", "Advance", "Opportunity", "The demo shows capability without helping the buyer see a new operating path.", "Questions scatter; features pile up; stakeholders leave with different takeaways", "The story is not anchored in a priority workflow or decision", "Stakeholder Alignment", "Innovation at Scale", "Choose one before-and-after workflow; show only the evidence that changes the decision; confirm meaning", "Buyer restates value; demo-to-next-step conversion", "demo; storytelling; workflow"),
    ("Reps Not Personalizing Pitches by Persona", "Advance", "Opportunity", "Different stakeholders receive the same story even though they own different risks and outcomes.", "Decks barely change; questions stay generic; internal forwards lose relevance", "Personas are treated as titles, not decisions and tradeoffs", "Stakeholder Alignment", "Innovation at Scale", "Map each role's decision, risk, and proof; adapt the opening and evidence; keep one shared narrative", "Role-specific hypotheses confirmed; multi-thread depth", "persona; message; stakeholders"),
    ("Team Ignores Competitive Intel", "Execute", "Team", "Competitive signals are collected but do not change account strategy or the playbook.", "Loss notes stay in CRM; objections recur; battlecards age", "Intel has no owner, decision, or feedback loop", "GTM Execution", "Sustainable Teams", "Review one signal in cadence; decide what changes; test the response on a live deal", "Signals converted to action; repeated objection rate", "competitive intel; learning; playbook"),
    ("Account Plans Are Created, Then Forgotten", "Plan", "Account", "Account plans are completed as documents instead of used as decision systems.", "Plans are stale; activity is not tied to hypotheses; reviews rebuild the story", "The plan is too long; no cadence or owner keeps it alive", "Operational Rigor", "Predictable Revenue", "Cut the plan to priorities, people, proof, and next bets; update it in reviews; archive dead assumptions", "Plan freshness; hypothesis tests; stakeholder coverage", "account planning; cadence; strategy"),
]


AI_GTM_EXPANSION = [
    ("AI-Generated Outreach Erodes Trust", "Execute", "AI-GTM", "Automated messages are reaching buyers faster than the team can protect relevance and tone.", "Prospects cite generic messages; unsubscribe and complaint rates rise; reps cannot explain why a message was sent", "Automation is optimized for volume; account context is thin; no human owns the final standard", "Stakeholder Alignment", "Innovation at Scale", "Pause the weak sequence; sample messages with reps; define context, review, and stop rules", "Positive reply rate; complaint rate; human review coverage", "AI; outreach; trust"),
    ("Customer Data Entered into Unapproved AI Tools", "Govern", "AI-GTM", "Reps are using public AI tools with customer or deal information outside approved controls.", "Sensitive details appear in prompts; tool use is hidden; security questions surprise managers", "The approved path is unclear or slow; training focused on features instead of data boundaries", "Operational Rigor", "Sustainable Teams", "Stop unsafe use; involve security and legal; publish examples of allowed, restricted, and prohibited data", "Approved-tool usage; policy acknowledgements; incidents", "AI; governance; security"),
    ("AI Meeting Notes Record the Wrong Next Step", "Execute", "AI-GTM", "Generated notes look polished but misstate decisions, owners, or customer commitments.", "Follow-ups conflict with the call; owners dispute tasks; CRM updates copy the error", "No one verifies decision fields; confidence in fluent output is too high", "Operational Rigor", "Predictable Revenue", "Require owner and decision verification before CRM sync; compare a sample with recordings; fix the template", "Verified-note rate; corrected commitments; CRM error rate", "AI; meetings; accuracy"),
    ("Hallucinated Account Research Reaches the Buyer", "Discover", "AI-GTM", "AI-generated research includes claims the team cannot source or defend.", "Reps repeat false initiatives; buyers correct basic facts; citations do not resolve", "Speed is rewarded; sources are not required; generated text is mistaken for research", "Stakeholder Alignment", "Innovation at Scale", "Trace every material claim to a source; label hypotheses; remove anything the rep cannot defend", "Sourced-claim rate; buyer corrections; research review rate", "AI; research; credibility"),
    ("Model-Driven Lead Scores Are Ignored", "Diagnose", "AI-GTM", "A scoring model ranks leads, but sellers still follow habit and intuition.", "High-score leads age; reps cannot explain features; routing is bypassed", "The score is opaque; feedback is not captured; managers do not use it in cadence", "Operational Rigor", "Predictable Revenue", "Explain the few signals that matter; review misses with reps; create a feedback path to the model owner", "High-score response time; override reason coverage; score conversion", "AI; lead scoring; adoption"),
    ("Prompt Library Fragments Across the Team", "Build", "AI-GTM", "Useful prompts live in private documents and produce inconsistent customer work.", "Several versions circulate; quality depends on one power user; improvements are not shared", "No owner, testing method, or retirement rule exists", "GTM Execution", "Sustainable Teams", "Centralize prompts by job; store examples and guardrails; review changes in enablement cadence", "Approved prompt use; duplicate prompts retired; accepted output rate", "AI; prompts; enablement"),
    ("AI Copilot Usage Drops After Launch", "Build", "AI-GTM", "Initial curiosity does not become a durable seller workflow.", "Logins fall; managers stop mentioning the tool; outputs remain outside live systems", "The launch solved no recurring job; coaching and measurement stop after training", "GTM Execution", "Sustainable Teams", "Pick one high-friction job; embed it in the existing workflow; coach managers to inspect the result", "Weekly completed jobs; repeat users; manager inspection rate", "AI; copilot; adoption"),
    ("AI Qualification Conflicts with the Sales Method", "Diagnose", "AI-GTM", "The assistant labels deal quality using signals that do not match how leaders qualify opportunities.", "AI and manager calls disagree; reps shop for the preferred answer; forecast debates grow", "The model taxonomy and sales method were never mapped", "Operational Rigor", "Predictable Revenue", "Map fields and thresholds to the qualification method; document exceptions; test on closed deals", "Agreement rate; exception reasons; forecast variance", "AI; qualification; method"),
    ("Synthetic Customer Proof Is Used as Evidence", "Advance", "AI-GTM", "Generated examples are being presented as if they were customer outcomes or references.", "Case stories lack a source; numbers cannot be verified; buyers ask who achieved the result", "Teams need proof faster than it is approved; synthetic text is not labeled", "Stakeholder Alignment", "Innovation at Scale", "Remove unsupported proof; label illustrative examples; build an approved evidence library", "Sourced-proof rate; unsupported claims removed; evidence reuse", "AI; proof; credibility"),
    ("AI-Generated Proposals Lose the Point of View", "Advance", "AI-GTM", "Proposals are longer and faster but sound interchangeable and avoid the hard decision.", "Executive summary repeats discovery; alternatives are vague; differentiation disappears", "The prompt requests completeness, not judgment; account strategy is absent", "Stakeholder Alignment", "Innovation at Scale", "Write the decision and point of view first; use AI for structure and checks; require an owner to sharpen the tradeoff", "Decision clarity review; proposal-to-next-step conversion", "AI; proposal; differentiation"),
    ("Automation Creates Activity, Not Pipeline", "Diagnose", "AI-GTM", "AI expands touches and tasks without improving qualified customer movement.", "Activity rises; reply quality falls; stage creation does not change", "The system optimizes the easiest count; qualification and customer value are outside the goal", "Operational Rigor", "Predictable Revenue", "Change the objective from volume to qualified movement; cap low-signal activity; inspect buyer response", "Qualified opportunities per sequence; positive reply quality; wasted touches", "AI; automation; pipeline"),
    ("AI Agent Handoffs Have No Clear Owner", "Govern", "AI-GTM", "An automated agent completes part of the motion, but no person owns exceptions or the final customer promise.", "Tasks disappear between systems; customers receive conflicting updates; teams blame the workflow", "Human accountability and escalation were not designed with the automation", "Operational Rigor", "Sustainable Teams", "Name the human owner at each handoff; define exception thresholds; log and review failed transfers", "Unhandled exceptions; handoff time; owner coverage", "AI; agents; handoff"),
    ("AI Forecast Conflicts with Manager Judgment", "Forecast", "AI-GTM", "A model and the manager produce different calls without a disciplined way to learn from the gap.", "Leaders choose whichever number they prefer; reps game fields; trust in both views falls", "Inputs and assumptions are opaque; disagreements are not recorded or scored later", "Operational Rigor", "Predictable Revenue", "Record the difference and reason; preserve the manager call; score both after the outcome; improve inputs", "Disagreement rate; reason coverage; calibration by source", "AI; forecast; judgment"),
    ("Model Drift Changes Account Priorities", "Govern", "AI-GTM", "Scores or recommendations shift over time without a business explanation.", "Target lists change suddenly; conversion declines by segment; no release is visible", "Input data, buyer behavior, or the model changed without monitoring", "Operational Rigor", "Predictable Revenue", "Set a performance baseline; monitor segment movement; assign an owner for review and rollback", "Score distribution shift; conversion by segment; reviewed changes", "AI; drift; scoring"),
    ("AI Tool Sprawl Has No Business Owner", "Plan", "AI-GTM", "Teams buy overlapping AI tools without shared standards, adoption plans, or value measures.", "Duplicate licenses grow; data paths differ; reps switch between tools", "Purchases follow demos; ownership stops at procurement; the job to be done is unclear", "Operational Rigor", "Sustainable Teams", "Inventory tools by workflow and owner; keep the vital few; set renewal evidence before expanding", "Active licenses; overlapping workflows; renewal evidence coverage", "AI; tools; spend"),
    ("AI SDR Over-Contacts the Market", "Execute", "AI-GTM", "Automated prospecting exceeds the frequency and relevance the brand can defend.", "Accounts receive duplicate messages; domain reputation weakens; strategic buyers complain", "Systems are not coordinated; suppression and frequency limits are missing", "Stakeholder Alignment", "Innovation at Scale", "Create account-level contact limits; coordinate channels; stop sequences when human engagement begins", "Duplicate-contact rate; complaints; engaged-account suppression", "AI; SDR; brand"),
    ("AI ROI Claim Cannot Be Defended", "Advance", "AI-GTM", "The business case uses productivity or revenue claims without a credible baseline or causal path.", "Finance challenges assumptions; benefits mix avoided cost and growth; proof changes by slide", "The team borrowed category claims; measurement was not designed before the pilot", "Stakeholder Alignment", "Predictable Revenue", "Set the current baseline; separate value types; define what the pilot can actually prove", "Baseline approval; measured pilot outcomes; assumption ownership", "AI; ROI; business case"),
    ("Buyer Asks About AI Governance and the Rep Cannot Answer", "Advance", "AI-GTM", "A legitimate governance question stalls the deal because the seller lacks a clear, bounded response.", "Answers vary by rep; security joins late; commitments exceed policy", "Product, legal, and sales guidance is scattered or too technical", "Stakeholder Alignment", "Innovation at Scale", "Create an approved governance brief; teach reps what they can answer; define the expert handoff", "First-response accuracy; expert handoff time; repeated governance questions", "AI; governance; buyer trust"),
    ("AI Demo Is Not Tied to a Business Process", "Advance", "AI-GTM", "The demo is impressive but leaves the buyer unsure where work changes or who owns the result.", "Audience asks what happens next; features branch endlessly; risks stay abstract", "The story begins with model capability instead of a priority workflow", "Stakeholder Alignment", "Innovation at Scale", "Show the current workflow, assisted decision, human control, and measurable exit condition", "Workflow owner identified; next-step conversion; exit criteria agreed", "AI; demo; workflow"),
    ("Post-Sale AI Adoption Data Is Missing for Expansion", "Grow", "AI-GTM", "The account team cannot show whether the deployed AI capability is used, trusted, or changing the target workflow.", "Expansion relies on anecdotes; champions lack evidence; usage and outcome data are separate", "Success measures were not agreed at launch; telemetry lacks business context", "Stakeholder Alignment", "Sustainable Teams", "Define adoption and outcome measures with the customer; review them together; tie expansion to proven use", "Active workflow use; verified outcome measure; success-review cadence", "AI; adoption; expansion"),
]


def build(source: Path) -> list[dict]:
    original = parse_original(source)
    expanded = [make_scenario(*row) for row in CORE_EXPANSION]
    ai_scenarios = [make_scenario(*row, ai=True) for row in AI_GTM_EXPANSION]
    scenarios = original + expanded + ai_scenarios
    seen: set[str] = set()
    for scenario in scenarios:
        if scenario["id"] in seen:
            raise ValueError(f"Duplicate scenario id: {scenario['id']}")
        seen.add(scenario["id"])
    scenarios.sort(key=lambda item: item["title"].lower())
    return scenarios


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Path to the original 43-scenario CSV")
    parser.add_argument("output", type=Path, help="Path for scenarios.json")
    args = parser.parse_args()
    scenarios = build(args.source)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(scenarios, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(scenarios)} scenarios to {args.output}")
    print(f"Original: {sum(item['source'] == 'Simple Excellence' for item in scenarios)}")
    print(f"Core expansion: {sum(item['source'] == 'Lead Well expansion' for item in scenarios)}")
    print(f"AI-GTM expansion: {sum(item['aiGtm'] for item in scenarios)}")


if __name__ == "__main__":
    main()
