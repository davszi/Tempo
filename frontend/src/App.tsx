import { useCallback, useEffect, useMemo, useState } from "react";
import { syncReminders } from "./lib/reminders";
import { APP_PREFS_EVENT } from "./lib/appPrefs";
import { allOpeningTypes, buildFamilies, variantMoves, type OpeningSort, type OpeningType } from "./lib/catalog";
import { AppearanceContext, loadAppearance, storeAppearance, type Appearance } from "./lib/appearance";
import { playerTimeZone, practiceRequest, type OpeningLine, type Repertoire, type ReviewStart, type Session } from "./lib/practiceApi";
import { clearProgress, saveProgress, useProgress } from "./lib/progress";
import { refreshStudy } from "./lib/study";
import { isDue, passChance, recallNow } from "./lib/memory";
import { AppContext, learningSideKey, type AppData, type LearningSide, type Route } from "./lib/app";
import { Shell } from "./components/Shell";
import { Toast } from "./components/common";
import { DashboardPage } from "./components/DashboardPage";
import { LearnPage } from "./components/LearnPage";
import { FamilyPage } from "./components/FamilyPage";
import { LessonPage } from "./components/LessonPage";
import { StudyPage } from "./components/StudyPage";
import { ReviewPage } from "./components/ReviewPage";
import { RepertoirePage } from "./components/RepertoirePage";
import { SettingsPage } from "./components/SettingsPage";
import { AuthPage } from "./components/AuthPage";
import { PasswordResetPage } from "./components/PasswordResetPage";
import { ProfileSettings } from "./components/ProfileSettings";
import { fetchAuthState, logout, rememberAccount, type Account } from "./lib/auth";

function readRoute(): Route {
  const [view, ...rest] = window.location.hash.replace(/^#\/?/, "").split("/");
  const arg = rest.length ? decodeURIComponent(rest.join("/")) : undefined;
  const known = ["home", "learn", "family", "study", "lesson", "review", "repertoire", "settings", "login", "signup", "forgot-password", "reset-password"] as const;
  return { view: known.find((name) => name === view) ?? "home", arg };
}
const titles: Record<Route["view"], string> = {
  home: "Dashboard", learn: "Learning", family: "Learning", study: "Study", lesson: "Lesson", review: "Repeating", repertoire: "Repertoire", settings: "Settings",
  login: "Sign in", signup: "Create account", "forgot-password": "Forgot password", "reset-password": "Reset password",
};

export default function App() {
  const [route, setRoute] = useState(readRoute);
  const [appearance, setAppearance] = useState<Appearance>(loadAppearance);
  const [catalog, setCatalog] = useState<OpeningLine[]>([]);
  const [openingSort, setOpeningSort] = useState<OpeningSort>("easy");
  const [learningSide, setLearningSide] = useState<LearningSide>(() => {
    const saved = localStorage.getItem(learningSideKey);
    return saved === "white" || saved === "black" ? saved : "all";
  });
  const availableOpeningTypes = learningSide === "white" ? allOpeningTypes.filter((type) => type !== "defense") : allOpeningTypes;
  const [selectedOpeningTypes, setSelectedOpeningTypes] = useState<OpeningType[]>(availableOpeningTypes);
  const [repertoire, setRepertoire] = useState<Repertoire | null>(null);
  const [loadError, setLoadError] = useState("");
  const [loadVersion, setLoadVersion] = useState(0);
  const [session, setSession] = useState<(Session & { withoutHints?: boolean }) | null>(null);
  const [toast, setToast] = useState("");
  const [now, setNow] = useState(Date.now);
  const [account, setAccount] = useState<Account | null>(null);
  const [googleClientId, setGoogleClientId] = useState<string | null>(null);
  const progress = useProgress();

  // Who is signed in (the session lives in a cookie), then load their data.
  useEffect(() => {
    fetchAuthState().then(({ user, google_client_id }) => {
      setGoogleClientId(google_client_id);
      if (user) { rememberAccount(user); setAccount(user); setLoadVersion((version) => version + 1); }
    }).catch(() => { /* backend unreachable: the load banner explains it */ });
  }, []);

  const families = useMemo(() => buildFamilies(catalog), [catalog]);
  const variants = useMemo(() => variantMoves(catalog), [catalog]);
  const lineById = useMemo(() => new Map(catalog.map((line) => [line.line_id, line])), [catalog]);

  useEffect(() => {
    const update = () => { setRoute(readRoute()); window.scrollTo({ top: 0 }); };
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  useEffect(() => { document.title = `TEMPO · ${titles[route.view]}`; }, [route.view]);
  useEffect(() => {
    document.documentElement.dataset.theme = appearance.theme;
    storeAppearance(appearance);
    // The phone's status bar takes the page's colour, so the app looks native rather than like a browser tab.
    const surface = getComputedStyle(document.documentElement).getPropertyValue("--surface").trim();
    if (surface) document.querySelector('meta[name="theme-color"]')?.setAttribute("content", surface);
  }, [appearance]);
  useEffect(() => { const timer = window.setInterval(() => setNow(Date.now()), 60_000); return () => window.clearInterval(timer); }, []);

  const refreshRepertoire = useCallback(async () => {
    try {
      const fresh = await practiceRequest<Repertoire>("repertoire");
      setRepertoire(fresh);
      setNow(Date.now());
      return fresh;
    } catch (failure) { setLoadError((failure as Error).message); }
  }, []);

  useEffect(() => {
    const request = new AbortController();
    setLoadError("");
    practiceRequest<OpeningLine[]>("catalog", {}, request.signal)
      .then((lines) => { if (!request.signal.aborted) setCatalog(lines); })
      .catch((failure: Error) => { if (!request.signal.aborted) setLoadError(failure.message); });
    void refreshRepertoire();
    return () => request.abort();
  }, [loadVersion, refreshRepertoire]);

  // In the Android app, keep the phone's review reminders in step with the repertoire (lib/reminders.ts).
  useEffect(() => {
    if (!repertoire) return;
    const sync = () => void syncReminders(repertoire.lines);
    sync();
    window.addEventListener(APP_PREFS_EVENT, sync);
    return () => window.removeEventListener(APP_PREFS_EVENT, sync);
  }, [repertoire]);

  // Recall falls as time passes, so fetch fresh numbers whenever a memory view opens.
  useEffect(() => {
    if (["home", "review", "repertoire", "family"].includes(route.view)) void refreshRepertoire();
    if (["home", "learn", "family", "repertoire", "study"].includes(route.view)) void refreshStudy().catch(() => undefined);
  }, [route.view, refreshRepertoire]);

  const go = useCallback((hash: string) => {
    if (window.location.hash === hash) setRoute(readRoute());
    else window.location.hash = hash;
  }, []);
  // Swap the current history entry instead of adding one, so Back never returns to Sign in or Create account.
  const replaceRoute = useCallback((hash: string) => {
    if (window.location.hash === hash) setRoute(readRoute());
    else window.location.replace(hash);
  }, []);

  const showToast = useCallback((text: string) => {
    setToast(text);
    window.setTimeout(() => setToast((current) => (current === text ? "" : current)), 2800);
  }, []);

  const startLearning = useCallback<AppData["startLearning"]>(async (lineId, { restart = false, replayFrom, withoutHints } = {}) => {
    const line = lineById.get(lineId);
    if (!line) return;
    const side = line.family_side;          // every opening is learned from its family's side
    const saved = progress[lineId];
    const resumeAt = replayFrom ?? (!restart && saved?.side === side ? saved.ply : 0);
    const hideHints = withoutHints ?? Boolean(resumeAt && saved?.withoutHints);
    try {
      // The time zone sets when a newly learned line is first due: 04:00 on the player's next day.
      const started = await practiceRequest<Session>("learning", {
        line_id: lineId, side, ...(resumeAt ? { resume_at: resumeAt } : {}), ...playerTimeZone(),
      });
      if (restart || (replayFrom !== undefined && started.move_index <= (side === "black" ? 1 : 0))) {
        clearProgress(lineId);
      } else if (replayFrom !== undefined) {
        saveProgress(lineId, { ply: started.move_index, total: started.total_plies, side, at: Date.now(), withoutHints: hideHints });
      }
      setSession({ ...started, withoutHints: hideHints });
      go("#/lesson");
    } catch (failure) {
      if (resumeAt && replayFrom === undefined) { clearProgress(lineId); showToast("The saved lesson could not be resumed, so it starts again."); }
      else showToast((failure as Error).message);
    }
  }, [lineById, progress, go, showToast]);

  /** "Review opening" (R19, R20): every due line of one opening, lowest pass chance first, one after another. */
  const startReviewOpening = useCallback(async (familyId: number) => {
    try {
      setSession(await practiceRequest<Session>("review/opening", { family_id: familyId }));
      go("#/lesson");
    } catch (failure) { showToast((failure as Error).message); }
  }, [go, showToast]);

  /** The next line of the running review session; it may start part-way (R20). */
  const nextInOpening = useCallback(async () => {
    try {
      const next = await practiceRequest<Session | { status: "session_done" }>("review/next");
      if (next.status === "session_done") { showToast("That was the last due line of this opening."); go("#/review"); return; }
      setSession(next as Session);
      go("#/lesson");
    } catch (failure) { showToast((failure as Error).message); }
  }, [go, showToast]);

  const startReview = useCallback(async (lineId?: number) => {
    try {
      if (lineId == null) {
        // R19: the opening with the most due lines, ties to the lowest pass chance among them.
        const fresh = await practiceRequest<Repertoire>("repertoire");
        setRepertoire(fresh);
        if (!fresh.lines.length) { showToast("Learn a batch first: its lines join Repeating after its last study session."); go("#/learn"); return; }
        if (fresh.suggested_family_id == null) { showToast("Nothing is due right now. Pick a line to review early."); go("#/review"); return; }
        await startReviewOpening(fresh.suggested_family_id);
        return;
      }
      let started = await practiceRequest<ReviewStart>("review/line", { line_id: lineId });
      if (started.status === "learn_first") { showToast("Learn a line first. It joins your repertoire straight away."); go("#/learn"); return; }
      if (started.status === "none_due") { showToast("Nothing is due right now. Pick a line to review early."); go("#/review"); return; }
      if (started.status === "choose_side") {
        // The planner picked the line; play it from its opening family's side.
        const side = lineById.get(started.line_id)?.family_side ?? "white";
        started = await practiceRequest<Session>("review/side", { session_id: started.session_id, side });
      }
      setSession(started as Session);
      go("#/lesson");
    } catch (failure) { showToast((failure as Error).message); }
  }, [lineById, go, showToast, startReviewOpening]);

  const markLearned = useCallback((lineId: number) => {
    setCatalog((lines) => lines.map((line) => (line.line_id === lineId ? { ...line, learned: true } : line)));
  }, []);

  const signedIn = useCallback((user: Account) => {
    rememberAccount(user);
    setAccount(user);
    setSession(null);
    setLoadVersion((version) => version + 1);
    showToast(`Signed in as ${user.name}`);
    replaceRoute("#/home");
  }, [replaceRoute, showToast]);

  const leaveAccount = useCallback((message: string) => {
    rememberAccount(null);
    setAccount(null);
    setSession(null);
    setRepertoire(null);
    setLoadVersion((version) => version + 1);
    showToast(message);
    replaceRoute("#/login");
  }, [replaceRoute, showToast]);

  const signOut = useCallback(async () => {
    try { await logout(); } catch { /* the cookie is cleared on the next sign-in anyway */ }
    leaveAccount("Signed out");
  }, [leaveAccount]);

  const accountDeleted = useCallback(async () => leaveAccount("Your account was deleted"), [leaveAccount]);
  const accountChanged = useCallback((user: Account) => setAccount(user), []);

  // A signed-in player who lands on Sign in or Create account (for example with Back) goes to the dashboard.
  useEffect(() => {
    if (account && (route.view === "login" || route.view === "signup")) replaceRoute("#/home");
  }, [account, route.view, replaceRoute]);

  const dueCount = repertoire ? repertoire.lines.filter((line) => !line.to_relearn && isDue(line, now)).length : 0;
  // Recall and pass chance keep falling between fetches; recompute them whenever the one-minute clock ticks.
  const liveRepertoire = useMemo(() => repertoire && {
    ...repertoire,
    lines: repertoire.lines.map((line) => {
      const recall = recallNow(line, now, repertoire.decay);
      return { ...line, recall, pass_chance: recall == null ? null : passChance(recall, line.moves, line.mistake_limit, repertoire.retry_chance) };
    }),
  }, [repertoire, now]);
  const data: AppData = {
    catalog, families, variants, lineById, repertoire: liveRepertoire, progress, now, go, showToast,
    openingSort, setOpeningSort, selectedOpeningTypes, setSelectedOpeningTypes,
    availableOpeningTypes, learningSide, setLearningSide,
    startLearning, startReview, startReviewOpening, nextInOpening, refreshRepertoire, markLearned, dueCount, account, signOut, accountChanged, accountDeleted,
  };

  if (route.view === "forgot-password" || route.view === "reset-password") {
    return <AppearanceContext.Provider value={appearance}>
      <PasswordResetPage key={route.view + (route.arg ?? "")} reset={route.view === "reset-password"} token={route.arg}
        go={go} onReset={() => leaveAccount("Password updated. Sign in with your new password.")} />
    </AppearanceContext.Provider>;
  }
  if (route.view === "login" || route.view === "signup") {
    return <AppearanceContext.Provider value={appearance}>
      <AuthPage mode={route.view} googleClientId={googleClientId} onSignedIn={signedIn} go={go} />
      <Toast text={toast} />
    </AppearanceContext.Provider>;
  }

  let page;
  switch (route.view) {
    case "learn": page = <LearnPage />; break;
    case "family": page = <FamilyPage name={route.arg ?? ""} />; break;
    case "study": page = families.length ? <StudyPage key={route.arg} arg={route.arg ?? ""} /> : <div className="empty">Loading openings…</div>; break;
    case "lesson": page = session ? <LessonPage key={session.session_id} initial={session} withoutHints={session.withoutHints} onExit={(hash) => { setSession(null); go(hash); }} />
      : <LearnPage />; break;
    case "review": page = <ReviewPage />; break;
    case "repertoire": page = <RepertoirePage family={route.arg} />; break;
    case "settings": page = <SettingsPage appearance={appearance} onChange={setAppearance}
      profile={<ProfileSettings key={route.arg ?? "settings"} startEditing={route.arg === "profile"} />} />; break;
    default: page = <DashboardPage />;
  }

  return <AppearanceContext.Provider value={appearance}>
    <AppContext.Provider value={data}>
      <Shell route={route} session={session}>
        {loadError && <div className="banner" role="alert">
          <b>{loadError}</b>
          <span>Start the backend with <code>python -m backend.web</code> in the project folder, then retry.</span>
          <button className="btn sm ghost" onClick={() => setLoadVersion((v) => v + 1)}>Retry</button>
        </div>}
        {page}
      </Shell>
      <Toast text={toast} />
    </AppContext.Provider>
  </AppearanceContext.Provider>;
}
