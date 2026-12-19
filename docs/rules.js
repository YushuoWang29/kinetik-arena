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
    "format-2-text": ["The draw takes place once all teams have locked their entries. The first round pairs teams from China and Germany wherever possible. The remaining teams are drawn at random. Byes fill any gaps in the bracket and count as advancement to the next round.", "Die Auslosung erfolgt, sobald alle Teams ihre Version festgelegt haben. In der ersten Runde treffen möglichst Teams aus China und Deutschland aufeinander. Die übrigen Paarungen werden ausgelost. Bei freien Plätzen im Turnierplan kommen Teams mit Freilos direkt weiter."],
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
    "entries-1-text": ["The captain creates a team with a tournament invitation. Members join by team invitation. Each submission creates a new version with separate attack and defence programs. Both must pass the build and startup checks before the version can play.", "Die Teamleitung meldet das Team mit einem Einladungscode des Veranstalters an. Mitglieder nutzen den Teamcode. Jede Einreichung erzeugt eine neue Version mit getrennten Programmen für Angriff und Abwehr. Beide müssen die Build- und Starttests bestehen."],
    "entries-2": ["Submission requirements", "Anforderungen an die Einreichung"],
    "entries-2-text": ["Python 3.10 and C++17 are supported. A ZIP archive may contain up to 2,048 entries and occupy at most 64 MiB compressed and 256 MiB unpacked. Builds and matches run offline. Include additional dependencies in the archive.", "Unterstützt werden Python 3.10 und C++17. Das ZIP-Archiv darf höchstens 2.048 Einträge umfassen, komprimiert 64 MiB und entpackt 256 MiB. Kompilierung und Spiel laufen ohne Internetzugriff. Zusätzliche Abhängigkeiten müssen im Archiv enthalten sein."],
    "entries-3": ["Practice matches", "Trainingsspiele"],
    "entries-3-text": ["Teams may practise privately against the official baseline team using any approved version. Each team may have one practice match booked, queued or in progress at a time. Results do not affect the tournament.", "Freigegebene Versionen können in privaten Trainingsspielen gegen das offizielle Referenzteam antreten. Pro Team darf es jeweils nur ein reserviertes, wartendes oder laufendes Trainingsspiel geben. Das Ergebnis zählt nicht für das Turnier."],
    "entries-4": ["Version lock", "Verbindliche Version"],
    "entries-4-text": ["Before the draw, the captain locks one approved version. The lock is final. The team plays every official match with that version.", "Vor der Auslosung legt die Teamleitung eine freigegebene Version verbindlich fest. Danach ist kein Wechsel möglich. Diese Version spielt alle Turnierpartien."],
    "robots-1": ["Standard equipment", "Einheitliche Bedingungen"],
    "robots-1-text": ["Teams may not modify the standard robot model, sensors, motor limits, pitch or physics. Any physical action achievable through the official interface is allowed, including contact. Robots must operate autonomously. Remote control is prohibited.", "Robotermodell, Sensorik, Motorgrenzen, Spielfeld und Physik dürfen nicht verändert werden. Alle über die offizielle Schnittstelle physikalisch möglichen Aktionen sind erlaubt, auch Körperkontakt. Die Roboter spielen autonom. Fernsteuerung ist verboten."],
    "robots-2": ["Observations", "Beobachtungsdaten"],
    "robots-2-text": ["Each program receives both robot poses in its half, the goal centre, match time, attempt number, its own inertial readings, 20 joint angles, camera image and camera intrinsics. The ball position is not supplied. Teams may develop their own vision, localisation and decision algorithms.", "Jedes Programm erhält Position und Ausrichtung beider Roboter seiner Hälfte, Tormitte, Spielzeit und Angriffsnummer sowie eigene Inertialdaten, 20 Gelenkwinkel, Kamerabild und Kameraparameter. Die Ballposition wird nicht übermittelt. Bildverarbeitung, Ortung und Strategie sind frei gestaltbar."],
    "robots-3": ["Action commands", "Bewegungsbefehle"],
    "robots-3-text": ["Programs may request walking, head motion, kicking or getting up. They may instead send target angles for all 20 joints in a separate command. A kick and a get-up request cannot share a command.", "Zur Wahl stehen Gehen, Kopfbewegungen, Schießen und Aufstehen. Alternativ können alle 20 Gelenkwinkel in einem eigenen Befehl vorgegeben werden. Schießen und Aufstehen dürfen nicht gleichzeitig angefordert werden."],
    "officials-1": ["Match control", "Spielsteuerung"],
    "officials-1-text": ["The automated referee uses simulation data to time play, decide attempts and record goals. The head referee starts, pauses and resumes official matches. Once paused, the simulation and match clock freeze together.", "Das automatische Schiedsrichtersystem wertet die Simulation aus, misst die Zeit und erfasst Tore und Angriffe. Die Spielleitung startet, unterbricht und setzt Spiele fort. Während einer Pause stehen Simulation und Spieluhr still."],
    "officials-2": ["Player program failure", "Ausfall eines Roboterprogramms"],
    "officials-2-text": ["If a player program crashes, returns an invalid command or times out during play, that robot stops accepting commands. The platform attempts to restart it at the next kick-off in that half. The failure itself does not cause a restart of play.", "Bei einem Absturz, einer ungültigen Ausgabe oder einer Zeitüberschreitung erhält der betroffene Roboter keine weiteren Befehle. Beim nächsten Anstoß in seiner Hälfte versucht die Plattform, das Programm neu zu starten. Der Ausfall allein löst keinen Anstoß aus."],
    "officials-3": ["Lost connection and platform failure", "Verbindungsabbruch und Plattformausfall"],
    "officials-3-text": ["In an official match, a gap of more than 15 seconds of real time since the last heartbeat from the referee console triggers a technical pause. The head referee must confirm resumption after reconnecting. If a platform failure prevents resumption, the head referee may restart the match with time and scores reset to zero.", "Vergehen im Turnierspiel seit dem letzten Lebenszeichen der Spielleitung mehr als 15 Sekunden Echtzeit, wird das Spiel technisch unterbrochen. Nach Wiederverbindung muss die Spielleitung die Fortsetzung bestätigen. Verhindert ein Plattformausfall die Fortsetzung, kann sie bei 0:0 und Spielzeit null neu starten."],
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
