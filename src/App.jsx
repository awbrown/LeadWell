import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowDown,
  ArrowRight,
  BarChart3,
  BookOpenCheck,
  BrainCircuit,
  Check,
  ChevronRight,
  CircleAlert,
  Compass,
  Crosshair,
  Gauge,
  Menu,
  MessageSquareText,
  Route,
  Search,
  ShieldCheck,
  Target,
  Users,
  Wrench,
  X,
} from "lucide-react";
import scenarios from "./data/scenarios.json";

const principles = [
  "Accountability over blame",
  "Compete against potential",
  "Remove what does not compound",
  "Build systems that contain risk",
  "Feedback is a feature",
  "Invest in the vital few",
];

const layers = [
  {
    key: "do",
    number: "01",
    label: "What we do",
    title: "Strategic focus",
    description: "The work sellers and leaders must make visible.",
    items: ["Stakeholder alignment", "Operational rigor", "GTM execution"],
  },
  {
    key: "win",
    number: "02",
    label: "How we win",
    title: "Management pillars",
    description: "The operating habits that turn judgment into repeatable work.",
    items: ["Innovation at scale", "Predictable revenue", "Sustainable teams"],
  },
  {
    key: "show",
    number: "03",
    label: "How we show up",
    title: "Leadership philosophy",
    description: "The behavior that holds when the pressure rises.",
    items: [
      "Innovation that serves",
      "Obsess over fundamentals",
      "Empower through values",
      "Customer-driven culture",
    ],
  },
];

const quarterRail = [
  {
    label: "Current Q",
    intent: "Execute",
    target: "Turn proof into a credible close plan.",
    evidence: "Mutual plan · business case · paper process",
  },
  {
    label: "Next Q",
    intent: "Mature",
    target: "Move qualified work toward customer decisions.",
    evidence: "Point of view · value case · stakeholder map",
  },
  {
    label: "Q + 1",
    intent: "Build",
    target: "Create enough quality pipeline to preserve choice.",
    evidence: "Use case · qualification · first proof",
  },
  {
    label: "Q + 2",
    intent: "Earn trust",
    target: "Form sharp hypotheses before the market window opens.",
    evidence: "Account thesis · trigger · relevant outreach",
  },
];

const ninetyDays = [
  {
    day: "30",
    title: "Listen",
    description: "Map the people, numbers, customer truth, and unwritten rules before adding mandates.",
  },
  {
    day: "60",
    title: "Familiarize",
    description: "Set the baseline, install manager rhythm, and connect the cross-functional seams.",
  },
  {
    day: "90",
    title: "Immerse",
    description: "Put the growth blueprint in the team’s hands and run the first full learning cycle.",
  },
];

const systemModules = [
  { icon: Gauge, name: "Revenue diagnostic", detail: "Coverage, conversion, cycle, risk" },
  { icon: Route, name: "Playbook operationalization", detail: "Decisions, artifacts, manager cadence" },
  { icon: Users, name: "Team system", detail: "Roles, hiring, onboarding, coaching" },
  { icon: BarChart3, name: "Forecasting & metrics", detail: "Definitions, evidence, inspection" },
  { icon: Target, name: "Coverage & segmentation", detail: "Potential, capacity, account focus" },
  { icon: MessageSquareText, name: "Transformation narrative", detail: "Shared truth, choice, proof" },
];

const playbooks = [
  {
    number: "01",
    title: "Innovation at scale",
    prompt: "What customer priority are we solving, and what proof changes the decision?",
    behavior: "Value selling · clear point of view · customer proof",
  },
  {
    number: "02",
    title: "Predictable revenue",
    prompt: "Is this forecast built on truth, hope, or insight?",
    behavior: "Deal mechanics · weekly hygiene · ecosystem influence",
  },
  {
    number: "03",
    title: "Sustainable teams",
    prompt: "What are we learning, teaching, and improving this week?",
    behavior: "High-trust feedback · peer learning · team ownership",
  },
];

function scrollToId(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
}

function ListBlock({ title, icon: Icon, items }) {
  if (!items?.length) return null;
  return (
    <section className="detail-block">
      <h4>
        <Icon size={17} strokeWidth={1.8} aria-hidden="true" />
        {title}
      </h4>
      <ul>
        {items.map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </section>
  );
}

function App() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [activeLayer, setActiveLayer] = useState("do");
  const [query, setQuery] = useState("");
  const [focusFilter, setFocusFilter] = useState("All focus areas");
  const [typeFilter, setTypeFilter] = useState("All scenarios");
  const [visibleCount, setVisibleCount] = useState(12);
  const [selected, setSelected] = useState(null);

  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) entry.target.classList.add("is-visible");
        });
      },
      { threshold: 0.12 },
    );
    const elements = document.querySelectorAll("[data-reveal]");
    elements.forEach((element) => observer.observe(element));
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    document.body.classList.toggle("panel-open", Boolean(selected));
    const closeOnEscape = (event) => {
      if (event.key === "Escape") setSelected(null);
    };
    window.addEventListener("keydown", closeOnEscape);
    return () => {
      document.body.classList.remove("panel-open");
      window.removeEventListener("keydown", closeOnEscape);
    };
  }, [selected]);

  useEffect(() => {
    setVisibleCount(12);
  }, [query, focusFilter, typeFilter]);

  const filteredScenarios = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return scenarios.filter((scenario) => {
      const searchable = [
        scenario.title,
        scenario.summary,
        scenario.category,
        ...(scenario.tags || []),
        ...(scenario.symptoms || []),
      ]
        .join(" ")
        .toLowerCase();
      const queryTokens = needle.split(/\s+/).filter(Boolean);
      const matchesQuery = !needle || queryTokens.every((token) => searchable.includes(token));
      const matchesFocus =
        focusFilter === "All focus areas" || scenario.focusAreas.includes(focusFilter);
      const matchesType =
        typeFilter === "All scenarios" ||
        (typeFilter === "AI-GTM" && scenario.aiGtm) ||
        (typeFilter === "Original 43" && scenario.source === "Simple Excellence") ||
        (typeFilter === "Lead Well expansion" && scenario.source === "Lead Well expansion");
      return matchesQuery && matchesFocus && matchesType;
    });
  }, [query, focusFilter, typeFilter]);

  const originalCount = scenarios.filter((scenario) => scenario.source === "Simple Excellence").length;
  const aiCount = scenarios.filter((scenario) => scenario.aiGtm).length;
  const expansionCount = scenarios.length - originalCount - aiCount;

  return (
    <>
      <a className="skip-link" href="#main-content">
        Skip to content
      </a>

      <header className="site-header">
        <a className="wordmark" href="#top" aria-label="Lead Well home">
          <span aria-hidden="true" />
          LEAD WELL
        </a>
        <button
          className="menu-button"
          type="button"
          aria-label={menuOpen ? "Close menu" : "Open menu"}
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((open) => !open)}
        >
          {menuOpen ? <X /> : <Menu />}
        </button>
        <nav className={menuOpen ? "site-nav is-open" : "site-nav"} aria-label="Primary navigation">
          {[
            ["Method", "method"],
            ["Operating system", "operating-system"],
            ["Scenarios", "scenarios"],
            ["90 days", "ninety-days"],
          ].map(([label, id]) => (
            <button
              type="button"
              key={id}
              onClick={() => {
                scrollToId(id);
                setMenuOpen(false);
              }}
            >
              {label}
            </button>
          ))}
        </nav>
      </header>

      <main id="main-content">
        <section className="hero" id="top">
          <div className="hero-copy" data-reveal>
            <p className="section-index">A GTM leadership operating system</p>
            <h1>
              Lead well when the quarter gets <em>complicated</em>
            </h1>
            <p className="hero-summary">
              Diagnose what is breaking, coach the work, and build habits the team can repeat.
            </p>
            <div className="hero-actions">
              <button className="button button-primary" type="button" onClick={() => scrollToId("method")}>
                Explore the method <ArrowDown size={18} aria-hidden="true" />
              </button>
              <button className="button button-secondary" type="button" onClick={() => scrollToId("scenarios")}>
                Open the scenario library <ArrowRight size={18} aria-hidden="true" />
              </button>
            </div>
          </div>

          <div className="hero-object" data-reveal>
            <div className="hero-orbit hero-orbit-one" aria-hidden="true" />
            <div className="hero-orbit hero-orbit-two" aria-hidden="true" />
            <img
              src="/assets/lead-well-compass.webp"
              alt="An engraved brass compass and celestial instrument under glass"
              width="1448"
              height="1086"
              fetchPriority="high"
            />
            <span className="object-caption">Direction under pressure</span>
          </div>

          <div className="hero-stats" data-reveal>
            <div>
              <strong>{scenarios.length}</strong>
              <span>field scenarios</span>
            </div>
            <div>
              <strong>{aiCount}</strong>
              <span>AI-GTM cases</span>
            </div>
            <div>
              <strong>3</strong>
              <span>connected layers</span>
            </div>
            <p>Built for 1:1s, pipeline reviews, team sessions, and the calls that cannot wait.</p>
          </div>
        </section>

        <section className="principles-band" aria-label="Lead Well principles">
          <p>Under pressure, return to first principles.</p>
          <div>
            {principles.map((principle, index) => (
              <span key={principle}>
                <b>{String(index + 1).padStart(2, "0")}</b> {principle}
              </span>
            ))}
          </div>
        </section>

        <section className="section method-section" id="method">
          <div className="section-heading" data-reveal>
            <p className="section-index">01 — The method</p>
            <h2>Three layers. One operating system.</h2>
            <p>
              Execution sits on management operations. Management operations sit on leadership
              philosophy. The strongest coaching move connects all three.
            </p>
          </div>

          <div className="method-layout">
            <div className={`plate-stack active-${activeLayer}`} data-reveal aria-hidden="true">
              <div className="plate plate-do"><span>WHAT WE DO</span></div>
              <div className="plate plate-win"><span>HOW WE WIN</span></div>
              <div className="plate plate-show"><span>HOW WE SHOW UP</span></div>
              <div className="plate-axis" />
            </div>

            <div className="layer-list" data-reveal>
              {layers.map((layer) => (
                <button
                  className={activeLayer === layer.key ? "layer-row is-active" : "layer-row"}
                  type="button"
                  key={layer.key}
                  onMouseEnter={() => setActiveLayer(layer.key)}
                  onFocus={() => setActiveLayer(layer.key)}
                  onClick={() => setActiveLayer(layer.key)}
                >
                  <span className="layer-number">{layer.number}</span>
                  <span className="layer-copy">
                    <small>{layer.label}</small>
                    <strong>{layer.title}</strong>
                    <em>{layer.description}</em>
                  </span>
                  <span className="layer-items">
                    {layer.items.map((item) => (
                      <span key={item}>{item}</span>
                    ))}
                  </span>
                  <ChevronRight size={20} aria-hidden="true" />
                </button>
              ))}
            </div>
          </div>

          <div className="connection-map" data-reveal>
            <div className="map-head">
              <span>Strategic focus</span>
              <span>Management pillar</span>
              <span>Leadership behavior</span>
            </div>
            {[
              ["Stakeholder alignment", "Innovation at scale", "Innovation that serves"],
              ["Operational rigor", "Predictable revenue", "Obsess over fundamentals"],
              ["GTM execution", "Sustainable teams", "Empower through values"],
              ["All areas", "All pillars", "Customer-driven culture"],
            ].map((row) => (
              <div className="map-row" key={row[0]}>
                {row.map((item, index) => (
                  <span key={item} className={index === 2 ? "map-value" : ""}>
                    {item}
                  </span>
                ))}
              </div>
            ))}
          </div>
        </section>

        <section className="section operating-section" id="operating-system">
          <div className="section-heading section-heading-light" data-reveal>
            <p className="section-index">02 — The operating system</p>
            <h2>See the system. Coach the moment.</h2>
            <p>
              The quarter is one connected flow. Leaders protect today’s commitments while they
              mature, build, and earn the work that comes next.
            </p>
          </div>

          <div className="quarter-rail" data-reveal>
            {quarterRail.map((quarter, index) => (
              <article key={quarter.label}>
                <div className="rail-point">
                  <span>{String(index + 1).padStart(2, "0")}</span>
                </div>
                <small>{quarter.label}</small>
                <h3>{quarter.intent}</h3>
                <p>{quarter.target}</p>
                <em>{quarter.evidence}</em>
              </article>
            ))}
          </div>

          <div className="playbook-intro" data-reveal>
            <p>Three pillars. Three coaching playbooks.</p>
            <span>Every prompt should change a live decision or behavior.</span>
          </div>
          <div className="playbook-grid" data-reveal>
            {playbooks.map((playbook) => (
              <article key={playbook.title}>
                <span>{playbook.number}</span>
                <h3>{playbook.title}</h3>
                <blockquote>{playbook.prompt}</blockquote>
                <p>{playbook.behavior}</p>
              </article>
            ))}
          </div>
        </section>

        <section className="section ninety-section" id="ninety-days">
          <div className="ninety-heading" data-reveal>
            <div>
              <p className="section-index">03 — The first 90 days</p>
              <h2>Listen. Familiarize. Immerse.</h2>
            </div>
            <p>
              Start with the truth of the system. Then make a small number of operating commitments
              the team can see and use.
            </p>
          </div>

          <div className="ninety-path" data-reveal>
            {ninetyDays.map((phase) => (
              <article key={phase.day}>
                <span className="day-number">{phase.day}</span>
                <div>
                  <h3>{phase.title}</h3>
                  <p>{phase.description}</p>
                </div>
              </article>
            ))}
          </div>

          <div className="module-layout">
            <div className="module-copy" data-reveal>
              <p className="section-index">The toolkit</p>
              <h3>Six modules. One management rhythm.</h3>
              <p>
                Use only the artifact that helps the team make the next decision. Retire the rest.
              </p>
              <button className="text-link" type="button" onClick={() => scrollToId("scenarios")}>
                Start with a live scenario <ArrowRight size={18} aria-hidden="true" />
              </button>
            </div>
            <div className="module-list" data-reveal>
              {systemModules.map(({ icon: Icon, name, detail }, index) => (
                <article key={name}>
                  <span>{String(index + 1).padStart(2, "0")}</span>
                  <Icon size={21} strokeWidth={1.6} aria-hidden="true" />
                  <div>
                    <h4>{name}</h4>
                    <p>{detail}</p>
                  </div>
                </article>
              ))}
            </div>
          </div>
        </section>

        <section className="section library-section" id="scenarios">
          <div className="library-heading" data-reveal>
            <div>
              <p className="section-index">04 — Scenario library</p>
              <h2>Find the next coaching move.</h2>
            </div>
            <div className="library-count">
              <strong>{scenarios.length}</strong>
              <span>field scenarios</span>
            </div>
          </div>

          <div className="library-mix" data-reveal>
            <div className="mix-label">
              <p>Library mix</p>
              <span>Preserved foundation, applied expansion, current AI-GTM pressure.</span>
            </div>
            {[
              [originalCount, "Original scenarios", "mix-original"],
              [expansionCount, "New core scenarios", "mix-core"],
              [aiCount, "AI-GTM scenarios", "mix-ai"],
            ].map(([count, label, className]) => (
              <div className="mix-item" key={label}>
                <span className="mix-percent">{Math.round((count / scenarios.length) * 100)}%</span>
                <div className="mix-track" aria-hidden="true">
                  <i className={className} style={{ width: `${(count / scenarios.length) * 100}%` }} />
                </div>
                <small>{label}</small>
              </div>
            ))}
          </div>

          <div className="scenario-controls" data-reveal>
            <label className="search-control">
              <Search size={20} aria-hidden="true" />
              <span className="sr-only">Search scenarios</span>
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="Search a symptom, scenario, or tag"
              />
            </label>
            <label>
              <span className="sr-only">Filter by focus area</span>
              <select value={focusFilter} onChange={(event) => setFocusFilter(event.target.value)}>
                <option>All focus areas</option>
                <option>Stakeholder Alignment</option>
                <option>Operational Rigor</option>
                <option>GTM Execution</option>
              </select>
            </label>
            <label>
              <span className="sr-only">Filter by scenario type</span>
              <select value={typeFilter} onChange={(event) => setTypeFilter(event.target.value)}>
                <option>All scenarios</option>
                <option>Original 43</option>
                <option>Lead Well expansion</option>
                <option>AI-GTM</option>
              </select>
            </label>
          </div>

          <div className="scenario-table" data-reveal>
            <div className="scenario-table-head" aria-hidden="true">
              <span>Scenario</span>
              <span>Focus</span>
              <span>System</span>
              <span />
            </div>
            {filteredScenarios.slice(0, visibleCount).map((scenario) => (
              <button className="scenario-row" type="button" key={scenario.id} onClick={() => setSelected(scenario)}>
                <span className="scenario-title">
                  {scenario.aiGtm && <BrainCircuit size={18} strokeWidth={1.6} aria-hidden="true" />}
                  <span>
                    <strong>{scenario.title}</strong>
                    <small>{scenario.summary}</small>
                  </span>
                </span>
                <span className="scenario-focus">{scenario.focusAreas[0]}</span>
                <span className="scenario-tags">
                  {scenario.tags.slice(0, 2).map((tag) => (
                    <i key={tag}>{tag}</i>
                  ))}
                </span>
                <ArrowRight size={19} aria-hidden="true" />
              </button>
            ))}
            {!filteredScenarios.length && (
              <div className="empty-state">
                <Compass size={30} strokeWidth={1.4} aria-hidden="true" />
                <h3>No exact match.</h3>
                <p>Try the behavior you can see: slips, silence, stale pipeline, weak proof, or AI.</p>
              </div>
            )}
          </div>

          <div className="scenario-footer">
            <span>
              Showing {Math.min(visibleCount, filteredScenarios.length)} of {filteredScenarios.length}
            </span>
            {visibleCount < filteredScenarios.length && (
              <button className="button button-secondary" type="button" onClick={() => setVisibleCount((count) => count + 12)}>
                Show 12 more <ArrowDown size={17} aria-hidden="true" />
              </button>
            )}
          </div>
        </section>

        <section className="closing-section" data-reveal>
          <div>
            <p className="section-index">The work starts here</p>
            <h2>Make the next move visible</h2>
          </div>
          <p>
            Pick the live condition. Name what is happening. Coach the decision behind it. Put one
            useful habit into the team’s rhythm.
          </p>
          <button className="button button-inverse" type="button" onClick={() => scrollToId("scenarios")}>
            Find the scenario <ArrowRight size={18} aria-hidden="true" />
          </button>
        </section>
      </main>

      <footer className="site-footer">
        <a className="wordmark wordmark-footer" href="#top">
          <span aria-hidden="true" />
          LEAD WELL
        </a>
        <p>A practical leadership method for the GTM work that matters most.</p>
        <span>© {new Date().getFullYear()} Lead Well</span>
      </footer>

      {selected && (
        <div className="detail-overlay" role="presentation" onMouseDown={() => setSelected(null)}>
          <aside
            className="detail-panel"
            role="dialog"
            aria-modal="true"
            aria-labelledby="scenario-detail-title"
            onMouseDown={(event) => event.stopPropagation()}
          >
            <div className="detail-topbar">
              <div>
                <span>{selected.stage}</span>
                {selected.aiGtm && <span className="detail-ai">AI-GTM</span>}
              </div>
              <button autoFocus type="button" aria-label="Close scenario" onClick={() => setSelected(null)}>
                <X size={21} />
              </button>
            </div>
            <div className="detail-content">
              <p className="section-index">{selected.category}</p>
              <h2 id="scenario-detail-title">{selected.title}</h2>
              <p className="detail-summary">{selected.summary}</p>

              <div className="detail-framework">
                {selected.focusAreas.map((item) => <span key={item}>{item}</span>)}
                {selected.managementPillars.map((item) => <span key={item}>{item}</span>)}
              </div>

              <ListBlock title="What you can see" icon={CircleAlert} items={selected.symptoms} />
              <ListBlock title="What may be underneath" icon={Crosshair} items={selected.rootCauses} />
              <ListBlock title="Coaching moves" icon={Wrench} items={selected.coachingInterventions} />
              <ListBlock title="Enable the behavior" icon={BookOpenCheck} items={selected.enablementActions} />
              <ListBlock title="Inspect next" icon={Activity} items={selected.followUpMetrics} />

              <section className="leadership-note">
                <ShieldCheck size={22} strokeWidth={1.6} aria-hidden="true" />
                <div>
                  <h4>Leadership lens</h4>
                  <p>{selected.leadershipNarrative}</p>
                </div>
              </section>
              <p className="source-note">Source: {selected.source}</p>
            </div>
          </aside>
        </div>
      )}
    </>
  );
}

export default App;
