import { useEffect, useRef, useState } from "react";
import {
  BookOpen,
  Check,
  CircleAlert,
  Clock3,
  FileText,
  Gavel,
  History,
  Landmark,
  LoaderCircle,
  LockKeyhole,
  LogOut,
  Mail,
  Menu,
  RotateCcw,
  Scale,
  ShieldCheck,
  Sparkles,
  Swords,
  Trash2,
  X,
} from "lucide-react";
import { api, type ActiveModels } from "./api";
import type { Citation, CourtCase, CrossExamination, LegalArgument } from "./types";

const SUGGESTIONS = [
  "Can the executive impose tariffs without congressional approval?",
  "Do existing constitutional protections extend to digital privacy?",
  "What limits apply to emergency executive powers?",
];

const DEFAULT_MODELS: ActiveModels = {
  prosecutor: import.meta.env.VITE_PROSECUTOR_MODEL ?? "gpt-4.1",
  defence: import.meta.env.VITE_DEFENCE_MODEL ?? "gpt-5.6-luna",
  cross_examiner: import.meta.env.VITE_CROSS_MODEL ?? "gpt-5.4-mini",
  judge: import.meta.env.VITE_JUDGE_MODEL ?? "gpt-5.1",
};

const HISTORY_KEY = "courtroom-case-history-v1";

function loadCaseHistory(): CourtCase[] {
  try {
    const value = JSON.parse(localStorage.getItem(HISTORY_KEY) ?? "[]");
    return Array.isArray(value) ? value : [];
  } catch {
    return [];
  }
}

function persistCaseHistory(items: CourtCase[]) {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(items.slice(0, 30)));
}

const TERMINAL_EVENTS = ["case.completed", "case.failed", "case.cancelled", "stream.closed"];
const SYNC_EVENTS = [
  "case.started",
  "round.started",
  "argument.completed",
  "cross_examination.completed",
  "verdict.completed",
  ...TERMINAL_EVENTS,
];

function SignInGate({ onEnter }: { onEnter: (email: string) => void }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const submit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    onEnter(email.trim());
  };

  return (
    <main className="signin-gate">
      <header className="signin-header">
        <div className="brand signin-brand">
          <span className="brand-mark"><Landmark size={22} /></span>
          <span><b>The Bench</b><small>AI Courtroom</small></span>
        </div>
        <span className="preview-badge">Private preview</span>
      </header>

      <div className="signin-layout">
        <section className="signin-story">
          <div className="signin-story-copy">
            <span className="eyebrow">Structured legal reasoning, on demand</span>
            <h1>Every question deserves a fair hearing.</h1>
            <p className="signin-lead">
              Convene four specialized AI agents to examine a legal question from opposing
              perspectives, test the record, and produce a reasoned verdict.
            </p>
          </div>

          <div className="justice-showpiece" aria-hidden="true">
            <span className="justice-glow" />
            <img src="/courtroom-justice.png" alt="" />
          </div>

          <div className="capability-grid">
            <article>
              <span><Swords size={18} /></span>
              <div><h2>Hear both sides</h2><p>Prosecution and defence build distinct, evidence-led arguments.</p></div>
            </article>
            <article>
              <span><Scale size={18} /></span>
              <div><h2>Test every claim</h2><p>A neutral cross-examiner surfaces weaknesses and unanswered questions.</p></div>
            </article>
            <article>
              <span><BookOpen size={18} /></span>
              <div><h2>Trace the sources</h2><p>Inspect supporting passages and citations from the admitted legal record.</p></div>
            </article>
            <article>
              <span><Gavel size={18} /></span>
              <div><h2>Receive a verdict</h2><p>Review the judge’s analysis, holding, and final conclusion in one opinion.</p></div>
            </article>
          </div>
        </section>

        <section className="signin-card" aria-labelledby="signin-title">
          <div className="signin-card-icon"><LockKeyhole size={23} /></div>
          <span className="eyebrow">Enter the courtroom</span>
          <h2 id="signin-title">Sign in to The Bench</h2>
          <p>Access the simulator and begin a new proceeding.</p>
          <form onSubmit={submit}>
            <label htmlFor="signin-email">Email address</label>
            <div className="field-with-icon">
              <Mail size={17} />
              <input
                id="signin-email"
                type="email"
                autoComplete="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
                required
              />
            </div>
            <div className="password-label"><label htmlFor="signin-password">Password</label><span>Demo access</span></div>
            <div className="field-with-icon">
              <LockKeyhole size={17} />
              <input
                id="signin-password"
                type="password"
                autoComplete="current-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Enter any password"
                required
              />
            </div>
            <button className="primary-button signin-button" type="submit">
              <Landmark size={18} /> Enter the courtroom
            </button>
          </form>
          <div className="demo-notice"><Sparkles size={15} /><span>This is a demo gate. Any email and password will work.</span></div>
          <p className="legal-note">AI-generated analysis is educational and does not constitute legal advice.</p>
        </section>
      </div>
    </main>
  );
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat("en", {
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  }).format(new Date(value));
}

function CitationList({ citations }: { citations: Citation[] }) {
  if (!citations.length) return null;
  return (
    <details className="citations">
      <summary><BookOpen size={15} /> {citations.length} source{citations.length === 1 ? "" : "s"}</summary>
      <div className="citation-list">
        {citations.map((citation, index) => (
          <blockquote key={`${citation.source}-${index}`}>
            <p>{citation.excerpt}</p>
            <cite>{citation.source}{citation.page ? ` · p. ${citation.page}` : ""}</cite>
          </blockquote>
        ))}
      </div>
    </details>
  );
}

function ArgumentCard({
  role,
  argument,
  model,
}: {
  role: "prosecutor" | "defence";
  argument: LegalArgument;
  model: string;
}) {
  const isProsecutor = role === "prosecutor";
  return (
    <article className={`argument-card ${role}`}>
      <div className="argument-head">
        <span className="role-icon">{isProsecutor ? <Swords size={18} /> : <ShieldCheck size={18} />}</span>
        <div>
          <span className="eyebrow">{isProsecutor ? "For the challenge" : "For the defence"}</span>
          <h3>{isProsecutor ? "Prosecution" : "Defence"}</h3>
        </div>
        <span className="model-badge">{model}</span>
      </div>
      <div className="result-scroll" tabIndex={0} aria-label={`${isProsecutor ? "Prosecution" : "Defence"} response`}>
        <p className="argument-summary">{argument.summary}</p>
        <p className="argument-body">{argument.argument}</p>
        {!!argument.key_claims.length && (
          <ul className="claims">
            {argument.key_claims.map((claim, index) => <li key={index}>{claim}</li>)}
          </ul>
        )}
        <CitationList citations={argument.citations} />
      </div>
    </article>
  );
}

function CrossCard({ examination, model }: { examination: CrossExamination; model: string }) {
  return (
    <article className="cross-card">
      <div className="argument-head">
        <span className="role-icon"><Scale size={18} /></span>
        <div><span className="eyebrow">Neutral scrutiny</span><h3>Cross-examination</h3></div>
        <span className="model-badge">{model}</span>
      </div>
      <div className="result-scroll cross-scroll" tabIndex={0} aria-label="Cross-examination response">
        <p className="argument-summary">{examination.summary}</p>
        <div className="weakness-grid">
          <div><h4>Prosecution tested</h4><ul>{examination.prosecution_weaknesses.map((item, i) => <li key={i}>{item}</li>)}</ul></div>
          <div><h4>Defence tested</h4><ul>{examination.defence_weaknesses.map((item, i) => <li key={i}>{item}</li>)}</ul></div>
        </div>
        {!!examination.questions_for_the_record.length && (
          <div className="record-questions"><h4>Questions for the record</h4>{examination.questions_for_the_record.map((q, i) => <p key={i}>{q}</p>)}</div>
        )}
        <CitationList citations={examination.citations} />
      </div>
    </article>
  );
}

function EmptySeat({ label, active }: { label: string; active?: boolean }) {
  return (
    <div className={`empty-seat ${active ? "active" : ""}`}>
      {active ? <LoaderCircle className="spin" size={18} /> : <Clock3 size={18} />}
      <span>{active ? `${label} is addressing the court…` : `${label} awaits the floor`}</span>
    </div>
  );
}

function getActiveRole(item: CourtCase) {
  if (item.status !== "running") return null;
  const round = item.rounds[item.current_round - 1];
  if (!round?.prosecutor) return "Prosecution";
  if (!round.defence) return "Defence";
  if (!round.cross_examination) return "Cross-examiner";
  return item.current_round < item.max_rounds ? "Prosecution" : "The judge";
}

export default function App() {
  const [isSignedIn, setIsSignedIn] = useState(() => sessionStorage.getItem("courtroom-demo-session") === "active");
  const [signedInEmail, setSignedInEmail] = useState(() => sessionStorage.getItem("courtroom-demo-email") ?? "");
  const [caseRecord, setCaseRecord] = useState<CourtCase | null>(null);
  const [question, setQuestion] = useState("");
  const [rounds, setRounds] = useState(2);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [backendOnline, setBackendOnline] = useState<boolean | null>(null);
  const [models, setModels] = useState<ActiveModels>(DEFAULT_MODELS);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [historyOpen, setHistoryOpen] = useState(false);
  const [caseHistory, setCaseHistory] = useState<CourtCase[]>(loadCaseHistory);
  const eventSourceRef = useRef<EventSource | null>(null);

  useEffect(() => {
    if (!isSignedIn) return;
    api.health().then(() => setBackendOnline(true)).catch(() => setBackendOnline(false));
    api.models().then(setModels).catch(() => setModels(DEFAULT_MODELS));
    return () => eventSourceRef.current?.close();
  }, [isSignedIn]);

  const rememberCase = (record: CourtCase) => {
    setCaseRecord(record);
    setCaseHistory((current) => {
      const next = [record, ...current.filter((item) => item.id !== record.id)]
        .sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime())
        .slice(0, 30);
      persistCaseHistory(next);
      return next;
    });
  };

  const enterCourtroom = (email: string) => {
    sessionStorage.setItem("courtroom-demo-session", "active");
    sessionStorage.setItem("courtroom-demo-email", email);
    setSignedInEmail(email);
    setIsSignedIn(true);
  };

  const signOut = () => {
    eventSourceRef.current?.close();
    sessionStorage.removeItem("courtroom-demo-session");
    sessionStorage.removeItem("courtroom-demo-email");
    setCaseRecord(null);
    setQuestion("");
    setError(null);
    setBusy(false);
    setBackendOnline(null);
    setSignedInEmail("");
    setIsSignedIn(false);
  };

  const refreshCase = async (id: string) => {
    try {
      const latest = await api.getCase(id);
      rememberCase(latest);
      if (["completed", "failed", "cancelled"].includes(latest.status)) {
        eventSourceRef.current?.close();
        setBusy(false);
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Could not update the proceeding.");
    }
  };

  const subscribe = (id: string) => new Promise<void>((resolve) => {
    eventSourceRef.current?.close();
    const source = new EventSource(api.eventUrl(id));
    eventSourceRef.current = source;
    source.onopen = () => resolve();
    source.onerror = () => {
      if (source.readyState === EventSource.CLOSED) setBackendOnline(false);
    };
    SYNC_EVENTS.forEach((eventName) => {
      source.addEventListener(eventName, () => void refreshCase(id));
    });
    window.setTimeout(resolve, 1500);
  });

  const startProceeding = async () => {
    if (question.trim().length < 3) {
      setError("Enter a legal question for the court to consider.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const created = await api.createCase(question.trim(), rounds);
      rememberCase(created);
      setBackendOnline(true);
      await subscribe(created.id);
      const started = await api.startCase(created.id);
      rememberCase(started);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The proceeding could not be started.");
      setBusy(false);
      setBackendOnline(false);
    }
  };

  const cancelProceeding = async () => {
    if (!caseRecord) return;
    try {
      const cancelled = await api.cancelCase(caseRecord.id);
      rememberCase(cancelled);
      setBusy(false);
      eventSourceRef.current?.close();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "The proceeding could not be cancelled.");
    }
  };

  const reset = () => {
    eventSourceRef.current?.close();
    setCaseRecord(null);
    setQuestion("");
    setError(null);
    setBusy(false);
    setMobileOpen(false);
  };

  const openHistoricalCase = async (savedCase: CourtCase) => {
    eventSourceRef.current?.close();
    setCaseRecord(savedCase);
    setHistoryOpen(false);
    setError(null);
    setBusy(savedCase.status === "running");
    try {
      const latest = await api.getCase(savedCase.id);
      rememberCase(latest);
      if (latest.status === "running") await subscribe(latest.id);
      else setBusy(false);
    } catch {
      setBusy(false);
    }
  };

  const removeHistoricalCase = (id: string) => {
    setCaseHistory((current) => {
      const next = current.filter((item) => item.id !== id);
      persistCaseHistory(next);
      return next;
    });
  };

  const activeRole = caseRecord ? getActiveRole(caseRecord) : null;
  const completedSteps = caseRecord
    ? caseRecord.rounds.reduce((sum, round) => sum + Number(!!round.prosecutor) + Number(!!round.defence) + Number(!!round.cross_examination), 0) + Number(!!caseRecord.verdict)
    : 0;
  const totalSteps = caseRecord ? caseRecord.max_rounds * 3 + 1 : rounds * 3 + 1;

  if (!isSignedIn) return <SignInGate onEnter={enterCourtroom} />;

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="mobile-menu" onClick={() => setMobileOpen(true)} aria-label="Open case details"><Menu /></button>
        <button className="brand" onClick={reset} aria-label="The Bench home">
          <span className="brand-mark"><Landmark size={22} /></span>
          <span><b>The Bench</b><small>AI Courtroom</small></span>
        </button>
        <div className="topbar-right">
          <span className={`connection ${backendOnline === false ? "offline" : ""}`}>
            <i /> {backendOnline === false ? "Court offline" : backendOnline ? "Court online" : "Connecting"}
          </span>
          <button className="quiet-button history-button" onClick={() => setHistoryOpen(true)} aria-label="Open case history">
            <History size={16} /> History {caseHistory.length > 0 && <span>{caseHistory.length}</span>}
          </button>
          {caseRecord && <button className="quiet-button" onClick={reset}><RotateCcw size={16} /> New case</button>}
          <button className="quiet-button signout-button" onClick={signOut} title={`Signed in as ${signedInEmail}`}><LogOut size={16} /> Sign out</button>
        </div>
      </header>

      {historyOpen && (
        <>
          <button className="history-backdrop" onClick={() => setHistoryOpen(false)} aria-label="Close case history" />
          <aside className="history-drawer" aria-label="Case history">
            <div className="history-heading">
              <div><span className="eyebrow">Your record</span><h2>Case history</h2></div>
              <button className="close-mobile history-close" onClick={() => setHistoryOpen(false)} aria-label="Close case history"><X /></button>
            </div>
            <p className="history-intro">Cases and verdicts saved on this device.</p>
            <div className="history-list">
              {caseHistory.length === 0 ? (
                <div className="history-empty"><History size={28} /><h3>No cases yet</h3><p>Your completed proceedings will appear here.</p></div>
              ) : caseHistory.map((savedCase) => (
                <article className="history-item" key={savedCase.id}>
                  <button className="history-case-button" onClick={() => void openHistoricalCase(savedCase)}>
                    <span className="history-item-top"><span>NO. {savedCase.id.slice(0, 8).toUpperCase()}</span><time>{formatDate(savedCase.created_at)}</time></span>
                    <strong>{savedCase.question}</strong>
                    <span className="history-item-bottom">
                      <span className={`status ${savedCase.status}`}>{savedCase.status}</span>
                      {savedCase.verdict && <b className={`mini-holding ${savedCase.verdict.holding.toLowerCase().replaceAll("_", "-")}`}>{savedCase.verdict.holding.replaceAll("_", " ")}</b>}
                    </span>
                  </button>
                  <button className="history-delete" onClick={() => removeHistoricalCase(savedCase.id)} aria-label={`Remove case ${savedCase.id.slice(0, 8)} from history`}><Trash2 size={15} /></button>
                </article>
              ))}
            </div>
            <div className="history-foot"><LockKeyhole size={14} /> Stored locally in this browser</div>
          </aside>
        </>
      )}

      <div className="workspace">
        {caseRecord && (
          <aside className={`case-sidebar ${mobileOpen ? "mobile-open" : ""}`}>
            <button className="close-mobile" onClick={() => setMobileOpen(false)} aria-label="Close case details"><X /></button>
            <div className="case-label"><FileText size={16} /> Case file</div>
            <p className="case-number">NO. {caseRecord.id.slice(0, 8).toUpperCase()}</p>
            <h2>{caseRecord.question}</h2>
            <dl className="case-meta">
              <div><dt>Status</dt><dd className={`status ${caseRecord.status}`}>{caseRecord.status}</dd></div>
              <div><dt>Filed</dt><dd>{formatDate(caseRecord.created_at)}</dd></div>
              <div><dt>Rounds</dt><dd>{caseRecord.max_rounds}</dd></div>
            </dl>
            <div className="progress-block">
              <div><span>Proceeding</span><strong>{Math.round((completedSteps / totalSteps) * 100)}%</strong></div>
              <div className="progress-track"><span style={{ width: `${(completedSteps / totalSteps) * 100}%` }} /></div>
            </div>
            <nav className="docket" aria-label="Proceeding stages">
              {Array.from({ length: caseRecord.max_rounds }, (_, index) => {
                const round = caseRecord.rounds[index];
                const done = !!round?.cross_examination;
                const current = caseRecord.current_round === index + 1 && !done;
                return <div className={done ? "done" : current ? "current" : ""} key={index}><span>{done ? <Check size={14} /> : index + 1}</span><div><b>Round {index + 1}</b><small>{done ? "Arguments entered" : current ? activeRole ?? "In session" : "Awaiting session"}</small></div></div>;
              })}
              <div className={caseRecord.verdict ? "done" : activeRole === "The judge" ? "current" : ""}><span>{caseRecord.verdict ? <Check size={14} /> : <Gavel size={14} />}</span><div><b>Verdict</b><small>{caseRecord.verdict ? "Opinion issued" : "Final judgment"}</small></div></div>
            </nav>
            {caseRecord.status === "running" && <button className="cancel-button" onClick={cancelProceeding}>End proceeding</button>}
          </aside>
        )}

        <main className={caseRecord ? "proceeding-view" : "intake-view"}>
          {!caseRecord ? (
            <div className="intake-wrap">
              <img className="intake-justice" src="/courtroom-justice.png" alt="" aria-hidden="true" />
              <div className="court-seal" aria-hidden="true"><Scale size={36} /></div>
              <span className="eyebrow centered">The court is now in session</span>
              <h1>Put the question<br />before the court.</h1>
              <p className="intro">Four specialized AI advocates examine the record, test each argument, and deliver a structured, source-grounded opinion.</p>
              <section className="intake-card">
                <label htmlFor="question">Question presented</label>
                <textarea
                  id="question"
                  value={question}
                  onChange={(event) => setQuestion(event.target.value)}
                  placeholder="State the legal or constitutional question…"
                  maxLength={4000}
                  rows={5}
                  disabled={busy}
                />
                <div className="input-footer"><span>{question.length.toLocaleString()} / 4,000</span><span>Be specific for a sharper opinion</span></div>
                <div className="round-picker">
                  <div><label htmlFor="rounds">Depth of proceedings</label><small>More rounds allow deeper rebuttal</small></div>
                  <select id="rounds" value={rounds} onChange={(event) => setRounds(Number(event.target.value))} disabled={busy}>
                    <option value={1}>1 round · Swift</option>
                    <option value={2}>2 rounds · Standard</option>
                    <option value={3}>3 rounds · Thorough</option>
                    <option value={4}>4 rounds · Extended</option>
                    <option value={5}>5 rounds · Exhaustive</option>
                  </select>
                </div>
                {error && <div className="error-message"><CircleAlert size={17} />{error}</div>}
                <button className="primary-button" onClick={startProceeding} disabled={busy}>
                  {busy ? <><LoaderCircle className="spin" size={19} /> Filing case…</> : <><Gavel size={19} /> Convene the court</>}
                </button>
              </section>
              <div className="suggestions"><span>Questions to explore</span><div>{SUGGESTIONS.map((item) => <button key={item} onClick={() => setQuestion(item)}>{item}</button>)}</div></div>
              <div className="roles-strip">
                <div><Swords /><span><b>Prosecution</b><small>{models.prosecutor}</small></span></div>
                <div><ShieldCheck /><span><b>Defence</b><small>{models.defence}</small></span></div>
                <div><Scale /><span><b>Cross-examiner</b><small>{models.cross_examiner}</small></span></div>
                <div><Gavel /><span><b>Judge</b><small>{models.judge}</small></span></div>
              </div>
            </div>
          ) : (
            <div className="proceeding-wrap">
              <div className="proceeding-heading">
                <div><span className="eyebrow">Official proceeding</span><h1>Arguments before the court</h1></div>
                <span className={`session-pill ${caseRecord.status}`}><i /> {caseRecord.status === "running" ? "Live session" : caseRecord.status}</span>
              </div>
              <div className="question-banner"><Scale size={20} /><div><span>Question presented</span><p>{caseRecord.question}</p></div></div>

              {caseRecord.rounds.map((round) => (
                <section className="round-section" key={round.number}>
                  <div className="round-divider"><span>Round {round.number}</span></div>
                  <div className="argument-grid">
                    {round.prosecutor ? <ArgumentCard role="prosecutor" argument={round.prosecutor} model={models.prosecutor} /> : <EmptySeat label="Prosecution" active={activeRole === "Prosecution" && caseRecord.current_round === round.number} />}
                    {round.defence ? <ArgumentCard role="defence" argument={round.defence} model={models.defence} /> : <EmptySeat label="Defence" active={activeRole === "Defence" && caseRecord.current_round === round.number} />}
                  </div>
                  {round.cross_examination ? <CrossCard examination={round.cross_examination} model={models.cross_examiner} /> : <EmptySeat label="Cross-examiner" active={activeRole === "Cross-examiner" && caseRecord.current_round === round.number} />}
                </section>
              ))}

              {caseRecord.status === "running" && caseRecord.rounds.length === 0 && (
                <div className="court-waiting"><div className="pulse-rings"><Gavel size={26} /></div><h2>The court is assembling</h2><p>The first advocate is reviewing the admitted record.</p></div>
              )}

              {activeRole === "The judge" && !caseRecord.verdict && (
                <section className="judgment-loading" aria-live="polite" aria-label="The judge is preparing the final judgment">
                  <div className="deliberation-emblem">
                    <span className="deliberation-ring" />
                    <Gavel size={30} />
                  </div>
                  <span className="eyebrow">Final judgment</span>
                  <h2>The judge is deliberating</h2>
                  <p>Reviewing the complete record, weighing both arguments, and preparing the court’s reasoned opinion.</p>
                  <span className="model-badge deliberation-model">{models.judge}</span>
                  <div className="deliberation-progress" aria-hidden="true"><span /><span /><span /></div>
                </section>
              )}

              {caseRecord.verdict && (
                <section className="verdict-card">
                  <div className="verdict-top"><span className="verdict-seal"><Gavel size={25} /></span><div><span className="eyebrow">Opinion of the court</span><h2>Final judgment</h2><span className="model-badge judge-model">{models.judge}</span></div><strong className={`holding ${caseRecord.verdict.holding.toLowerCase().replaceAll("_", "-")}`}>{caseRecord.verdict.holding.replaceAll("_", " ")}</strong></div>
                  <div className="verdict-issue"><span>Issue</span><p>{caseRecord.verdict.issue}</p></div>
                  <div className="verdict-columns"><div className="verdict-scroll" tabIndex={0}><h3>Summary of arguments</h3><p>{caseRecord.verdict.summary_of_arguments}</p></div><div className="verdict-scroll" tabIndex={0}><h3>Legal analysis</h3><p>{caseRecord.verdict.legal_analysis}</p></div></div>
                  <div className="conclusion"><Sparkles size={19} /><div><span>Conclusion</span><p>{caseRecord.verdict.conclusion}</p></div></div>
                  <CitationList citations={caseRecord.verdict.citations} />
                </section>
              )}

              {caseRecord.status === "failed" && <div className="terminal-message error-message"><CircleAlert /><div><b>The proceeding was interrupted</b><p>{caseRecord.error ?? "The court could not complete this case."}</p></div></div>}
              {caseRecord.status === "cancelled" && <div className="terminal-message"><CircleAlert /><div><b>Proceeding ended</b><p>This case was cancelled before a verdict was issued.</p></div></div>}
            </div>
          )}
        </main>
      </div>
      <footer><span>AI-generated legal analysis for educational use</span><span>Not legal advice</span></footer>
    </div>
  );
}
