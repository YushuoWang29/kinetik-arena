(() => {
  "use strict";
  // Each key in rules.html has an English and a German rendering.
  const translations = {
    "format": ["Tournament format", "Turniermodus"],
    "pitch": ["Pitch and kick-off", "Spielfeld und Anstoß"],
    "play": ["Time and scoring", "Spielzeit und Wertung"],
    "tiebreak": ["Tie-break", "Entscheidungsrunden"],
    "entries": ["Registration and versions", "Anmeldung und Versionen"],
    "robots": ["Robots and permitted controls", "Roboter und Steuerung"],
    "officials": ["Officiating and interruptions", "Spielleitung und Störungen"],
    "format-1": ["Teams and roles", "Mannschaften und Rollen"],
    "format-1-text": ["The tournament has one combined attack and defence event. Two teams play head to head. Each fields one attacker and one defender. All four robots play at once, with one ball at each end.", "Es gibt einen gemeinsamen Wettbewerb für Angriff und Abwehr. Zwei Teams treten direkt gegeneinander an. Jedes setzt einen Roboter im Angriff und einen in der Abwehr ein. Alle vier spielen gleichzeitig, mit je einem Ball pro Hälfte."],
    "format-2": ["Draw and byes", "Auslosung und Freilose"],
    "format-2-text": ["Only teams confirmed by the head referee enter the draw. Pending and withdrawn entries are excluded. The first round pairs Chinese and German teams wherever possible. The remaining teams are paired at random. A bye advances a team directly. The bracket is then fixed.", "Nur von der Spielleitung bestätigte Teams nehmen an der Auslosung teil. Offene und zurückgezogene Anmeldungen bleiben unberücksichtigt. Die erste Runde bildet möglichst deutsch-chinesische Paarungen. Die übrigen werden ausgelost. Teams mit Freilos kommen direkt weiter. Danach steht der Turnierbaum fest."],
    "format-3": ["Single elimination", "K.-o.-System"],
    "format-3-text": ["Each pairing plays one match. Winners advance in the fixed bracket. The semi-final winners contest the final. The winner of the final takes first place and the loser takes second.", "Pro Paarung gibt es ein Spiel. Das siegreiche Team rückt im festen Turnierplan vor. Die Sieger der Halbfinalspiele treffen im Finale aufeinander. Der Finalsieger wird Erster, das unterlegene Team Zweiter."],
    "format-4": ["Third place and other finishes", "Spiel um Platz drei und weitere Platzierungen"],
    "format-4-text": ["With four or more teams, the losing semi-finalists play one match for third and fourth place. The winner takes third. Other eliminated teams remain in their bracket slots and share a finish by round, such as the last eight or last sixteen. There are no other placement matches. A 16-team tournament has 16 matches, including the third-place match.", "Ab vier Teams spielen die Verlierer der Halbfinals einmal um Platz drei und vier. Wer gewinnt, wird Dritter. Alle anderen Teams bleiben nach dem Ausscheiden im Turnierplan. Teams derselben Runde, etwa Viertel- oder Achtelfinale, sind gleich platziert. Weitere Platzierungsspiele gibt es nicht. Bei 16 Teams finden einschließlich des Spiels um Platz drei 16 Partien statt."],
    "pitch-1": ["Dimensions", "Abmessungen"],
    "pitch-1-text": ["The pitch measures 9 m by 6 m. Each goal is centred on its goal line, with an opening 2.6 m wide and 1.2 m high. The referee uses a ball radius of 7 cm for line decisions.", "Das Spielfeld ist 9 m lang und 6 m breit. Beide Tore stehen mittig auf der jeweiligen Torlinie. Die lichte Breite beträgt 2,6 m, die lichte Höhe 1,2 m. Für Linienentscheidungen gilt ein Ballradius von 7 cm."],
    "pitch-2": ["Assignment of halves", "Aufteilung der Hälften"],
    "pitch-2-text": ["Red attacks the left goal against Blue. Blue attacks the right goal against Red. Both halves start together, separated by a transparent barrier. Each player may move freely in its assigned half. Defenders may leave the goal. Robot cameras do not show the players or ball in the other half.", "Rot greift links an, Blau rechts. Das jeweils andere Team verteidigt. Eine unsichtbare Wand trennt die Hälften. Beide Seiten beginnen gleichzeitig. Alle Roboter dürfen sich in ihrer Hälfte frei bewegen, auch die Abwehr darf das Tor verlassen. Die Kameras blenden Ball und Roboter der anderen Hälfte aus."],
    "pitch-3": ["Starting positions", "Startpositionen"],
    "pitch-3-text": ["Robots return to fixed positions. The ball starts 2.7 to 3.3 m from halfway and within 0.5 m of the pitch’s long axis. Its position is generated pseudorandomly by attempt number. Matching attempts have starting points rotated 180° about the pitch centre, even if they start at different times. Tie-break positions are paired by round.", "Die Roboter kehren an feste Startpunkte zurück. Der Ball liegt 2,7 bis 3,3 m von der Mittellinie und höchstens 0,5 m von der Längsachse entfernt. Die Lage wird je Angriffsnummer pseudozufällig bestimmt. Bei gleicher Nummer sind die Punkte um 180° um die Feldmitte versetzt, auch bei zeitversetztem Beginn. In der Entscheidung gilt die Rundennummer."],
    "play-1": ["Regulation time", "Reguläre Spielzeit"],
    "play-1-text": ["Regulation lasts 5 minutes (300 seconds) of simulation time. Each end has its own attempt clock. The team with more goals at full time wins. A draw triggers the tie-break in Chapter 4.", "Die reguläre Spielzeit beträgt 5 Minuten (300 Sekunden) Simulationszeit. Jede Hälfte hat eine eigene Angriffsuhr. Wer am Ende mehr Tore erzielt hat, gewinnt. Bei Gleichstand gilt Kapitel 4."],
    "play-2": ["End of an attempt", "Ende eines Angriffs"],
    "play-2-text": ["Any of the following events ends the attempt at that end. The time limit currently in force is 60 seconds per attempt. This limit is provisional.", "Jedes der folgenden Ereignisse beendet den Angriff in der betreffenden Hälfte. Derzeit gilt eine vorläufige Grenze von 60 Sekunden pro Angriff."],
    "event0_0": ["Event", "Ereignis"],
    "event0_1": ["Decision criteria", "Kriterium"],
    "event0_2": ["Goals", "Tore"],
    "event1_0": ["Goal", "Tor"],
    "event1_1": ["The whole ball crosses the target goal line between the posts and under the bar. The attacking team scores regardless of the last touch.", "Der Ball überquert die Torlinie vollständig zwischen den Pfosten und unter der Latte. Das Tor zählt für das angreifende Team, unabhängig vom letzten Ballkontakt."],
    "event2_0": ["Halfway line", "Mittellinie"],
    "event2_1": ["The ball reaches the barrier, with its centre within 8 cm of the halfway line.", "Der Ball erreicht die Trennwand. Sein Mittelpunkt ist höchstens 8 cm von der Mittellinie entfernt."],
    "event3_0": ["Ball out", "Ball im Aus"],
    "event3_1": ["The whole ball crosses a touchline or crosses the goal line without scoring.", "Der Ball überquert die Seitenlinie oder die Torauslinie vollständig, ohne dass ein Tor fällt."],
    "event4_0": ["Attacker down", "Sturz im Angriff"],
    "event4_1": ["The attacker is down for 15 consecutive seconds. Its up axis tilts more than 60° from vertical or its torso reference point is below 20 cm.", "Der Angriffsroboter liegt 15 Sekunden durchgehend am Boden. Als Sturz gilt eine Neigung von mehr als 60° zur Vertikalen oder eine Rumpfreferenzhöhe unter 20 cm."],
    "event5_0": ["Attacker out", "Angriff im Aus"],
    "event5_1": ["The attacker is entirely out for 20 consecutive seconds. Every collision shape must project completely outside the pitch rectangle.", "Der Angriffsroboter ist 20 Sekunden durchgehend im Aus. Die Bodenprojektionen aller Kollisionskörper müssen vollständig außerhalb des Feldes liegen."],
    "event6_0": ["Time limit", "Zeitablauf"],
    "event6_1": ["The attempt reaches its time limit.", "Die Angriffszeit läuft ab."],
    "play-3": ["Order of decisions", "Reihenfolge der Entscheidungen"],
    "play-3-text": ["Within one simulation step the referee checks the ball first, then a fallen attacker, an attacker outside the pitch and finally the time limit. A goal on the last step counts.", "Im selben Simulationsschritt prüft die Spielleitung zuerst die Balllage, dann Sturz, vollständiges Verlassen des Feldes und zuletzt die Zeitgrenze. Ein Tor im letzten Schritt zählt."],
    "play-4": ["Independent restarts", "Getrennter Neustart"],
    "play-4-text": ["While regulation time remains, only the two robots and the ball at the affected end reset and restart immediately. The other end and match clock continue. A defender that falls or leaves the pitch must recover on its own. Neither event alone triggers a reset.", "Während der regulären Spielzeit werden nur die beiden Roboter und der Ball der betroffenen Hälfte sofort zurückgesetzt. Dort beginnt der nächste Angriff. Die andere Hälfte und die Spieluhr laufen weiter. Fällt ein Abwehrroboter oder verlässt er das Feld, muss er selbst zurückkehren. Dies allein löst keinen Neustart aus."],
    "tiebreak-1": ["Paired attempts", "Gleichzeitiger Anstoß"],
    "tiebreak-1-text": ["Both teams start one attempt each at the same time under Chapter 3. The first end to finish stops scoring and waits for the other. Tie-break goals count towards the score.", "Pro Runde starten beide Teams gleichzeitig je einen Angriff nach Kapitel 3. Ist eine Hälfte früher fertig, endet dort die Wertung bis zum Abschluss der anderen Hälfte. Erzielte Tore zählen zum Spielstand."],
    "tiebreak-2": ["Deciding the winner", "Entscheidung"],
    "tiebreak-2-text": ["A sole scorer wins. If both score, the faster goal wins. If neither scores, only the shortest distance to the goal mouth in that round is compared. The smaller distance wins. If still level, the teams repeat the round until one wins.", "Trifft nur ein Team, gewinnt es. Treffen beide, gewinnt das Team, das weniger Zeit dafür benötigt. Trifft keines, entscheidet allein der kleinste in dieser Runde erreichte Abstand zur Toröffnung. Der geringere Abstand gewinnt. Bei erneutem Gleichstand folgt jeweils eine weitere Runde."],
    "tiebreak-3": ["Distance to the goal mouth", "Abstand zur Toröffnung"],
    "tiebreak-3-text": ["Measure from the projection of the ball centre onto the ground to the nearest point of the goal-line segment between the inner faces of the posts. The minimum starts at the kick-off distance and updates from the first touch by either robot. A goal gives zero. Distances are rounded to six decimal places in metres.", "Gemessen wird am Boden vom projizierten Ballmittelpunkt zum nächsten Punkt der Torlinie zwischen den Innenkanten der Pfosten. Anfangswert ist der Abstand beim Anstoß. Erst ab der ersten Ballberührung durch einen der beiden Roboter wird das Minimum aktualisiert. Ein Tor zählt als null Meter. Gerundet wird auf sechs Nachkommastellen in Metern."],
    "entries-1": ["Team entry", "Teamanmeldung"],
    "entries-1-text": ["The captain registers with the invitation code using the method shown on the site. In the web portal, members join by team code. On GitHub, each team uses a private repository and the captain locks the entry with the registration account. The directory shows only team name, logo, size and country.", "Die Teamleitung meldet das Team mit dem Einladungscode über den angegebenen Weg an. Im Webportal treten Mitglieder per Teamcode bei. Auf GitHub nutzt jedes Team ein privates Repository. Die Teamleitung legt die Version mit dem Anmeldekonto fest. Öffentlich sind nur Teamname, Logo, Größe und Land."],
    "entries-2": ["Submission requirements", "Anforderungen an die Einreichung"],
    "entries-2-text": ["Submit separate attack and defence programs in Python 3.10 or C++17. Include all extra dependencies. The project ZIP is limited to 64 MiB compressed, 256 MiB unpacked and 2,048 entries. The GitHub repository archive must also fit within 64 MiB.", "Angriff und Abwehr als getrennte Programme in Python 3.10 oder C++17 mit allen zusätzlichen Abhängigkeiten einreichen. Das Projekt-ZIP darf höchstens 64 MiB komprimiert, 256 MiB entpackt und 2.048 Einträge umfassen. Auch das GitHub-Archiv ist auf 64 MiB begrenzt."],
    "entries-3": ["Practice matches", "Trainingsspiele"],
    "entries-3-text": ["Both programs must pass build and startup checks before private practice against the official baseline. Each team may have one practice match booked, queued or running at a time. Scores do not count towards the tournament.", "Beide Programme müssen vor dem privaten Baseline-Spiel den Build und den Starttest bestehen. Pro Team ist nur ein gebuchtes, wartendes oder laufendes Testspiel gleichzeitig zulässig. Das Ergebnis zählt nicht für das Turnier."],
    "entries-4": ["Version lock and confirmation", "Versionswahl und Bestätigung"],
    "entries-4-text": ["Before the draw the captain must lock a version that has completed one baseline match, including 300 seconds of regulation and any tie-break. A loss qualifies. The version is binding for all rounds. The head referee confirms entries and freezes team details and membership. Withdrawals must be recorded before the draw.", "Vor der Auslosung legt die Teamleitung eine Version für alle Runden verbindlich fest. Diese muss ein Baseline-Spiel über 300 Sekunden und etwaige Entscheidungsrunden beendet haben, auch eine Niederlage zählt. Mit der Bestätigung durch die Spielleitung sind Teamdaten und Mitgliederliste gesperrt. Abmeldungen sind vor der Auslosung einzutragen."],
    "robots-1": ["Standard equipment", "Einheitliche Bedingungen"],
    "robots-1-text": ["The robot model, sensors, motor limits, pitch and physics are fixed. All physically feasible actions through the official interface are allowed, including dribbling, hand contact and collisions. Remote control and exploiting simulation errors are prohibited.", "Robotermodell, Sensorik, Motorgrenzen, Spielfeld und Physik sind festgelegt. Alle über die Schnittstelle physikalisch möglichen Aktionen sind erlaubt, auch Dribbeln, Handspiel und Körperkontakt. Fernsteuerung und das Ausnutzen von Simulationsfehlern sind verboten."],
    "robots-2": ["Observations", "Beobachtungsdaten"],
    "robots-2-text": ["Each program receives both robot poses in its half, the goal centre, match time, attempt number, its own inertial readings, 20 joint angles, camera image and camera intrinsics. The ball position is not supplied. Teams may develop their own vision, localisation and decision algorithms.", "Jedes Programm erhält Position und Ausrichtung beider Roboter seiner Hälfte, Tormitte, Spielzeit und Angriffsnummer sowie eigene Inertialdaten, 20 Gelenkwinkel, Kamerabild und Kameraparameter. Die Ballposition wird nicht übermittelt. Bildverarbeitung, Ortung und Strategie sind frei gestaltbar."],
    "robots-3": ["Action commands", "Bewegungsbefehle"],
    "robots-3-text": ["Programs may request walking, head motion, kicking or getting up. They may instead send target angles for all 20 joints in a separate command. A kick and a get-up request cannot share a command.", "Zur Wahl stehen Gehen, Kopfbewegungen, Schießen und Aufstehen. Alternativ können alle 20 Gelenkwinkel in einem eigenen Befehl vorgegeben werden. Schießen und Aufstehen dürfen nicht gleichzeitig angefordert werden."],
    "robots-4": ["Runtime limits", "Ressourcengrenzen"],
    "robots-4-text": ["Builds and player programs run offline. Each build and each player has a limit of one CPU core equivalent and 2 GiB of memory. Programs must run without a GPU.", "Build und Spielerprogramme laufen offline. Pro Build und pro Spieler gelten ein CPU-Kern als Rechenzeitbudget und 2 GiB Arbeitsspeicher. Die Programme müssen ohne GPU laufen."],
    "officials-1": ["Match control", "Spielsteuerung"],
    "officials-1-text": ["The automated referee times play, decides attempts and records goals. One console controls kickoff, pauses and resumption. A technical pause freezes both the simulation and the match clock.", "Das automatische Schiedsrichtersystem erfasst Spielzeit, Angriffe und Tore. Eine einzige Konsole steuert Spielbeginn, Unterbrechung und Fortsetzung. In der technischen Pause stehen Simulation und Spieluhr still."],
    "officials-2": ["Player program failure", "Ausfall eines Roboterprogramms"],
    "officials-2-text": ["If a player program crashes, returns an invalid command or times out during play, that robot stops accepting commands. The platform attempts to restart it at the next kick-off in that half. The failure itself does not cause a restart of play.", "Bei einem Absturz, einer ungültigen Ausgabe oder einer Zeitüberschreitung erhält der betroffene Roboter keine weiteren Befehle. Beim nächsten Anstoß in seiner Hälfte versucht die Plattform, das Programm neu zu starten. Der Ausfall allein löst keinen Anstoß aus."],
    "officials-3": ["Disconnects, takeover and restarts", "Verbindungsabbruch, Übernahme und Neustart"],
    "officials-3-text": ["Play pauses after 15 seconds of real time without a signal from the controlling console. Spectator disconnects have no effect. A standby console must explicitly take control, which pauses play. The head referee must resume manually after reconnection or takeover. If a platform fault aborts the match, the referee may restart it with time and scores reset.", "Nach 15 Sekunden Echtzeit ohne Signal der Hauptkonsole wird pausiert. Verbindungsabbrüche im Publikum haben keine Auswirkung. Die Ersatzkonsole muss die Steuerung ausdrücklich übernehmen. Das löst eine Pause aus. Nach Wiederverbindung oder Übernahme setzt die Spielleitung manuell fort. Bei Abbruch durch einen Plattformfehler kann sie mit Zeit und Toren bei null neu starten."],
    "officials-4": ["Forfeit", "Aufgabe"],
    "officials-4-text": ["For a fixture with both teams assigned, before kickoff or after a technical abort, the referee may record the forfeiting team and reason. A second confirmation awards the opponent the win without adding goals and logs the decision.", "Bei feststehender Paarung kann die Spielleitung vor dem Anpfiff oder nach technischem Abbruch das aufgebende Team und den Grund eintragen. Nach erneuter Bestätigung wird die Entscheidung protokolliert. Das andere Team gewinnt ohne zusätzliche Tore."],
    "print": ["Download PDF", "PDF herunterladen"],
    "title": ["Competition Rules", "Wettbewerbsregeln"],
    "name": ["China–Germany Simulated Robot Football Tournament", "Chinesisch-deutsches Fußballturnier für simulierte Roboter"],
    "defBlue": ["Blue DEF", "Blau ABW"],
    "attRed": ["Red ATT", "Rot ANG"],
    "attBlue": ["Blue ATT", "Blau ANG"],
    "defRed": ["Red DEF", "Rot ABW"],
    "contents": ["Contents", "Inhalt"],
    "top": ["Back to top", "Nach oben"]
  };

  const links = [...document.querySelectorAll(".languages a")];
  const nav = document.querySelector(".languages");
  const sections = [...document.querySelectorAll("article > section")];
  const toc = [...document.querySelectorAll(".contents a")];
  const chinese = new Map();

  for (const el of document.querySelectorAll("[data-i18n]")) {
    chinese.set(el, el.textContent);
  }

  function renderLanguage() {
    const key = new URLSearchParams(location.search).get("lang");
    const index = ["en", "de"].indexOf(key);
    const lang = index < 0 ? "zh" : key;
    document.documentElement.lang = lang === "zh" ? "zh-CN" : lang;
      document.getElementById("print").href = "./rulebook-" + lang + ".pdf";
      try { localStorage.setItem("kinetik-public-language", lang); } catch {}
    nav.setAttribute("aria-label", ["语言", "Language", "Sprache"][index + 1]);
    for (const [el, original] of chinese) {
      el.textContent = index < 0 ? original : translations[el.dataset.i18n][index];
    }
    for (const link of links) {
      if (link.hreflang === lang) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    document.title = document.querySelector("h1").textContent + " · KINETIK Arena";
  }

  function markChapter() {
    let current = 0;
    for (const [i, section] of sections.entries()) {
      if (section.getBoundingClientRect().top <= 0.24 * window.innerHeight) current = i;
    }
    if (window.scrollY > 0 && window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 1) {
      current = sections.length - 1;
    }
    for (const [i, link] of toc.entries()) {
      if (i === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    }
  }

  for (const link of links) {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      const url = new URL(link.href);
      url.hash = location.hash;
      try {
        history.replaceState(null, "", url);
      } catch {
        return; // A local file may require ordinary link navigation.
      }
      event.preventDefault();
      renderLanguage();
      if (url.hash) document.getElementById(url.hash.slice(1))?.scrollIntoView?.();
      markChapter();
    });
  }
  document.querySelector(".tools").hidden = false;
  renderLanguage();
  markChapter();
  window.addEventListener("scroll", markChapter, {passive: true});
  window.addEventListener("resize", markChapter);
  window.addEventListener("popstate", () => {
    renderLanguage();
    markChapter();
  });
})();
