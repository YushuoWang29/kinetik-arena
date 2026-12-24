(() => {
  "use strict";
  const labels = {
    name: ["中德仿真足球机器人对抗赛", "China–Germany Robot Football Simulation Cup", "Deutsch-chinesischer Roboterfußball-Simulationscup"],
    title: ["3v3 竞赛规则", "3v3 Competition Rules", "3v3-Turnierregeln"],
    top: ["回到顶部", "Back to top", "Nach oben"],
    contents: ["目录", "Contents", "Inhalt"],
    print: ["下载 PDF", "Download PDF", "PDF herunterladen"],
    kit: ["选手开发包与示例代码", "Developer kit and examples", "Entwicklungspaket und Beispiele"],
    language: ["语言", "Language", "Sprache"],
    draft: ["暂行", "Provisional", "Vorläufig"]
  };

  // All three editions use the same clauses, tables, anchors and page breaks.
  const book = [
    ["pitch", ["球队与场地", "Teams and pitch", "Teams und Spielfeld"], [
      [["阵容", "Line-up", "Aufstellung"], [
        "红、蓝两队各派三台机器人同时上场，共用一只球。每队设一名守门员和两名进攻球员。比赛中三人均可参与进攻、防守和争抢，守门员可以离开本方禁区。",
        "Two teams, red and blue, field three robots each and share one ball. Each side starts with a goalkeeper and two forwards. All three may attack, defend and challenge for the ball. The goalkeeper may leave the penalty area.",
        "Rot und Blau spielen mit je drei Robotern und einem gemeinsamen Ball. Pro Team starten ein Torwart und zwei Stürmer. Alle drei dürfen angreifen, verteidigen und um den Ball kämpfen. Der Torwart darf den Strafraum verlassen."
      ]],
      [["场地尺寸", "Dimensions", "Abmessungen"], [
        "两球门分别位于两条端线中央。大禁区由球门前较大的白色矩形标出，封面以浅蓝色标示。球心压在禁区线上视为在区内。",
        "Each goal is centred on its end line. The larger white rectangle in front of each goal marks the penalty area, shaded light blue on the cover. A ball whose centre lies on a penalty-area line is inside.",
        "Die Tore stehen mittig auf den Grundlinien. Das größere weiße Rechteck vor jedem Tor markiert den Strafraum, auf dem Titelblatt hellblau hervorgehoben. Liegt der Ballmittelpunkt auf der Strafraumlinie, zählt der Ball als im Strafraum."
      ], {rows: [
        [["项目","Feature","Merkmal"],["尺寸","Measurement","Maß"]],
        [["场地长 × 宽","Pitch length × width","Spielfeldlänge × Breite"],["5.40 m × 3.50 m","5.40 m × 3.50 m","5,40 m × 3,50 m"]],
        [["球门净宽 × 净高","Goal opening, width × height","Lichte Torbreite × Höhe"],["1.56 m × 0.93 m","1.56 m × 0.93 m","1,56 m × 0,93 m"]],
        [["大禁区深 × 宽","Penalty area, depth × width","Strafraumtiefe × Breite"],["0.74 m × 2.38 m","0.74 m × 2.38 m","0,74 m × 2,38 m"]],
        [["判定用球半径","Ball radius for decisions","Ballradius für Entscheidungen"],["0.07 m","0.07 m","0,07 m"]]
      ]}],
      [["开球", "Kick-off", "Anstoß"], [
        "每次开球时，球静置于中点。六台机器人均在己方半场，双方站位中心对称。前锋起始位置可左右镜像。双方同时争球，不指定开球队。",
        "At each kick-off the ball is stationary on the centre spot. Both teams start in their own halves in positions related by a 180° rotation. The forwards’ starting lanes may be mirrored. Both sides contest the ball at the same time.",
        "Bei jedem Anstoß ruht der Ball auf dem Mittelpunkt. Die Teams starten in der eigenen Hälfte, um 180° gegeneinander gedreht. Die Startpositionen der Stürmer können seitenverkehrt sein. Beide Teams dürfen gleichzeitig zum Ball laufen."
      ]],
      [["反弹边界", "Rebound walls", "Banden"], [
        "两条边线、两端球门以外区域及横梁上方设有不可见的反弹墙，四角设斜面。球反弹后比赛继续，不判界外球、角球或球门球。允许利用反弹传球或射门。",
        "Invisible walls run along the touchlines and across each end outside the goal opening, including above the crossbar. The corners are bevelled. Rebounds remain in play. There are no throw-ins, corners or goal kicks. Bank passes and shots are legal.",
        "Unsichtbare Banden begrenzen die Seitenlinien und die Grundlinien außerhalb der Toröffnung sowie oberhalb der Latte. Die Ecken sind abgeschrägt. Abpraller bleiben im Spiel. Es gibt weder Einwürfe noch Eckbälle oder Abstöße. Pässe und Schüsse über die Bande sind erlaubt."
      ]],
      [["争抢与倒地", "Challenges and falls", "Zweikämpfe und Stürze"], [
        "在统一模型和动作接口允许的范围内，身体接触、用手臂触球、扑救和压球均允许。无越位。倒地、被阻挡或球暂时静止均不触发裁判移球或重开。",
        "Physical contact, arm contact with the ball, diving saves and trapping the ball are allowed within the standard model and control interface. There is no offside. Falls, blocked players and a stationary ball do not trigger a referee intervention.",
        "Im Rahmen des vorgegebenen Modells und der Steuerschnittstelle sind Körperkontakt, Ballberührungen mit dem Arm, Hechtsprünge und das Festhalten des Balls erlaubt. Es gibt kein Abseits. Bei Stürzen, blockierten Spielern oder ruhendem Ball läuft das Spiel weiter."
      ]]
    ]],
    ["play", ["比赛时间与进球", "Time and scoring", "Spielzeit und Tore"], [
      [["比赛钟", "Match clock", "Spieluhr"], [
        "常规时间为连续 300 秒仿真时间，不分上下半场，不交换场地。预热不计时。进球后的停留和回合重开均计入比赛时间。仿真速度变化不改变比赛时长。",
        "Regulation time runs for 300 continuous seconds of simulation time, with no half-time or change of ends. Warm-up is excluded. The clock runs during goal celebrations and restarts. Computer speed does not change the playing time.",
        "Die reguläre Spielzeit beträgt 300 Sekunden Simulationszeit ohne Halbzeitpause oder Seitenwechsel. Die Aufwärmphase zählt nicht. Bei Toren und Neustarts läuft die Uhr weiter. Die Rechenleistung beeinflusst die Spielzeit nicht."
      ]],
      [["进球判定", "Awarding a goal", "Torentscheidung"], [
        "开球后至少有一名球员触球，随后整球在两门柱之间、横梁以下越过球门线，攻向该球门的一队得一球。乌龙球和折射球同样按球进入的球门判分。只看最后触球人不能决定得分归属。",
        "After at least one robot has touched the ball since kick-off, a goal is scored when the whole ball passes over the goal line between the posts and below the bar. The team attacking that goal scores one, including on deflections and own goals.",
        "Seit dem Anstoß muss mindestens ein Roboter den Ball berührt haben. Überquert der Ball danach vollständig die Torlinie zwischen den Pfosten und unter der Latte, erhält das angreifende Team ein Tor. Das gilt auch bei abgefälschten Bällen und Eigentoren."
      ]],
      [["进球后重开", "Restart after a goal", "Neustart nach einem Tor"], [
        "进球后保留约 0.8 秒画面，此间不重复计分。若仍有比赛时间，六台机器人和球按第 1.3 条复位，新回合开始。双方累计比分保留。",
        "After a goal, play pauses for approximately 0.8 seconds. No further goal can be scored during this interval. If time remains, all six robots and the ball reset under Article 1.3. The score carries over.",
        "Nach einem Tor ruht das Spiel für etwa 0,8 Sekunden. In dieser Zeit zählt kein weiteres Tor. Bleibt Spielzeit, werden alle sechs Roboter und der Ball nach Artikel 1.3 zurückgesetzt. Der Spielstand bleibt erhalten."
      ]],
      [["回合时限", "Round limit", "Zeitlimit je Spielabschnitt"], [
        "一次中圈开球开始一个回合。若 120 秒内没有进球，裁判在该回合满 120 秒时检查球心位置。球心在两个大禁区之外，立即按第 1.3 条全场重开，双方均不得分。",
        "Each kick-off starts a new round. If no goal has been scored after 120 seconds, the referee checks the centre of the ball. If it is outside both penalty areas, all six robots and the ball reset immediately under Article 1.3. Neither team scores.",
        "Mit jedem Anstoß beginnt ein neuer Spielabschnitt. Fällt in 120 Sekunden kein Tor, prüft der Schiedsrichter die Lage des Ballmittelpunkts. Liegt er außerhalb beider Strafräume, folgt sofort ein Neustart nach Artikel 1.3 ohne Torwertung."
      ]],
      [["禁区延时", "Penalty-area extension", "Verlängerung im Strafraum"], [
        "若此时球心在任一大禁区内，该回合继续。裁判每 8 毫秒检查一次。球心首次离开原大禁区即全场重开。延时中不考察控球方或进攻方向，进球判定优先于回合复位。",
        "If the centre of the ball is in either penalty area, the round continues. The referee checks every 8 milliseconds. The first exit from that same area triggers a full restart, regardless of possession or direction of play. A goal takes precedence over a reset.",
        "Liegt der Ballmittelpunkt in einem Strafraum, läuft der Abschnitt weiter. Alle 8 Millisekunden wird geprüft, ob er noch in diesem Strafraum liegt. Beim ersten Verlassen folgt sofort ein Neustart, unabhängig von Ballbesitz und Spielrichtung. Ein Tor hat Vorrang."
      ]],
      [["终场", "Full time", "Abpfiff"], [
        "常规时间到达 300 秒时，先计入在该时刻成立的进球，再结束比赛。禁区延时不得延长比赛钟。进球较多者胜，平局按第 3 章处理。",
        "At 300 seconds, a goal that qualifies on the final simulation step counts. The match then ends, even during a penalty-area extension. The higher score wins. Chapter 3 governs draws.",
        "Bei 300 Sekunden zählt ein im letzten Simulationsschritt erzieltes Tor noch. Dann endet die Partie, auch während einer Verlängerung im Strafraum. Wer mehr Tore erzielt, gewinnt. Für Gleichstände gilt Kapitel 3."
      ]]
    ]],
    ["format", ["赛制与晋级", "Competition format", "Turniermodus"], [
      [["小组单循环", "Group stage", "Gruppenphase"], [
        "12 支队伍分为 A、B、C、D 四组，每组三队。每两队交手一次，每队两场，每组三场，共 12 场。每组前两名晋级八强。A1 表示 A 组第一，A2 表示 A 组第二，其余类推。",
        "Twelve teams play in four groups of three, A to D. Each pair meets once. Each team plays twice, giving three matches per group and twelve in all. The top two advance. A1 and A2 mean first and second in Group A. The same notation applies to every group.",
        "Zwölf Teams spielen in vier Dreiergruppen A bis D. Jeder spielt einmal gegen jeden in der Gruppe. Das ergibt zwei Spiele pro Team, drei pro Gruppe und insgesamt zwölf. Die ersten zwei kommen weiter. A1 und A2 bezeichnen Platz eins und zwei der Gruppe A, entsprechend für B bis D."
      ]],
      [["积分与同分排序", "Points and ranking", "Punkte und Rangfolge"], [
        "胜积 3 分，平积 1 分，负积 0 分。依次比较全组积分、净胜球、进球数，均以高者在前。仍并列时，仅统计这些队伍之间的比赛，依次比较积分、净胜球、进球数。仍无法区分的名次公开抽签决定。",
        "A win earns 3 points, a draw 1 and a loss 0. Rank teams by points, goal difference and goals scored, in that order, highest first. For teams still tied, apply the same three criteria to matches among those teams only. Resolve any remaining tie by a public draw.",
        "Ein Sieg bringt 3 Punkte, ein Unentschieden 1, eine Niederlage 0. Es zählen der Reihe nach Punkte, Tordifferenz und erzielte Tore, jeweils absteigend. Bei Gleichstand gelten diese drei Kriterien für die direkten Duelle der betroffenen Teams. Besteht weiter Gleichstand, entscheidet das öffentliche Los."
      ], {draft:true}],
      [["淘汰赛对阵", "Knockout bracket", "K.-o.-Runde"], [
        "八强起单场淘汰，不重新抽签。半决赛胜者争夺冠军，负者争夺季军。其余队伍不再安排名次赛。",
        "The quarter-finals start a single-elimination bracket with no redraw. The semi-final winners play for the title and the losers for third place. No other placement matches are played.",
        "Ab dem Viertelfinale entscheidet je ein Spiel. Es wird nicht neu ausgelost. Die Sieger der Halbfinals spielen um den Titel, die Verlierer um Platz drei. Weitere Platzierungsspiele entfallen."
      ], {draft:true,rows:[
        [["轮次","Round","Runde"],["对阵","Pairings","Paarungen"]],
        [["八强","Quarter-finals","Viertelfinale"],["QF1   A1 – B2  ·  QF2   C1 – D2","QF1   A1 – B2  ·  QF2   C1 – D2","QF1   A1 – B2  ·  QF2   C1 – D2"]],
        [["八强","Quarter-finals","Viertelfinale"],["QF3   B1 – A2  ·  QF4   D1 – C2","QF3   B1 – A2  ·  QF4   D1 – C2","QF3   B1 – A2  ·  QF4   D1 – C2"]],
        [["半决赛","Semi-finals","Halbfinale"],["SF1 由 QF1、QF2 胜者对阵。SF2 由 QF3、QF4 胜者对阵。","SF1 pairs the winners of QF1 and QF2. SF2 pairs the winners of QF3 and QF4.","SF1 spielen die Sieger von QF1 und QF2, SF2 die Sieger von QF3 und QF4."]]
      ]}],
      [["淘汰赛平局", "Knockout ties", "Gleichstand in K.-o.-Spielen"], [
        "淘汰赛或季军赛常规时间战平，由主裁另行组织 3v3 金球加时。中圈开球，先得分者胜。每轮限 120 秒，禁区不延时。首轮无进球，再从中圈开始第二轮。两轮均无进球，主裁以公开抽签决定胜者。",
        "A draw in a knockout or third-place match goes to 3v3 golden-goal extra time organised by the referee. Start at centre. The first goal wins. Play up to 120 seconds without a penalty-area extension. If scoreless, restart at centre for a second period. If neither period produces a goal, the referee decides the winner by a public draw.",
        "Bei Gleichstand, auch im Spiel um Platz drei, setzt die Spielleitung eine 3v3-Verlängerung mit Golden Goal an. Anstoß am Mittelpunkt, das erste Tor entscheidet. Nach 120 Sekunden ist Schluss, auch im Strafraum. Ohne Tor folgt ein zweiter Durchgang vom Mittelpunkt. Bleiben beide torlos, entscheidet das öffentliche Los der Spielleitung."
      ],{id:"tiebreak",draft:true}],
      [["练习赛", "Practice matches", "Testspiele"], [
        "本地对阵基准队时，常规时间结束即记录比分。平局保留，不自动加赛，不计入赛事积分。",
        "Local matches against a baseline end after regulation time. Draws stand. No extra time or tournament points apply.",
        "Lokale Spiele gegen ein Baseline-Team enden nach der regulären Spielzeit. Ein Unentschieden bleibt bestehen. Es gibt keine Verlängerung und keine Turnierpunkte."
      ]]
    ]],
    ["robots", ["参赛程序与裁判", "Team software and refereeing", "Teamsoftware und Spielleitung"], [
      [["自主比赛", "Autonomous play", "Autonomes Spiel"], [
        "一支队伍使用同一份整队策略控制三台机器人。可用 Python 或 C++ 编写。比赛开始后，所有判断与动作均由程序自主完成。禁止人工遥控或通过外部服务发送战术指令。",
        "A team uses one strategy to control its three robots. Teams may write it in Python or C++. All decisions and actions during play must be autonomous. Human remote control and tactical instructions from external services are prohibited.",
        "Eine gemeinsame Strategie in Python oder C++ steuert die drei Roboter eines Teams. Während des Spiels entscheidet und handelt das Programm autonom. Fernsteuerung durch Menschen und taktische Anweisungen externer Dienste sind untersagt."
      ],{id:"entries"}],
      [["可用信息与指令", "Observations and commands", "Spieldaten und Befehle"], [
        "策略可直接读取球的位置、双方六台机器人的位置和朝向。可自行设计寻球、跑位、传切和射门决策。策略通过统一接口向本队球员发出行走或踢球指令，无需自行开发视觉识别。",
        "The strategy receives the ball position and the positions and headings of all six robots. Teams design their own tracking, movement, passing and shooting decisions. They issue walking or kicking commands to their own players through the common interface. No vision processing is required.",
        "Die Strategie erhält die Ballposition sowie Position und Ausrichtung aller sechs Roboter. Teams gestalten Laufwege, Ballverfolgung, Pässe und Schüsse selbst. Über die gemeinsame Schnittstelle senden sie Geh- oder Schussbefehle an ihre eigenen Spieler. Bilderkennung ist nicht erforderlich."
      ]],
      [["统一环境", "Standard environment", "Einheitliche Umgebung"], [
        "正式比赛统一使用赛事方指定的机器人模型、运动控制器、电机参数、球场、足球和物理设置。允许修改本队策略及其参数。不得改动正式比赛的仿真环境、裁判程序或对手程序。",
        "Official matches use the same robot model, motion controller, motor limits, pitch, ball and physics settings for both sides. Teams may change their own strategy and its parameters. Altering the official simulation, referee or opposing software is prohibited.",
        "Für beide Teams gelten dasselbe Robotermodell, dieselbe Bewegungssteuerung sowie identische Motorgrenzen, Spielfeld-, Ball- und Physikeinstellungen. Änderungen an der eigenen Strategie und ihren Parametern sind erlaubt. Eingriffe in die offizielle Simulation, das Schiedsprogramm oder die gegnerische Software sind verboten."
      ]],
      [["公平竞赛", "Fair play", "Fair Play"], [
        "机器人只可通过仿真中的实体接触影响球或其他球员。禁止直接改写位姿、施加外力、干扰仿真时钟、伪造状态、读写对手进程或利用仿真漏洞获得优势。",
        "Robots may affect the ball and other players only through simulated physical contact. Teams must not rewrite poses, inject forces, interfere with the clock, falsify state, access an opponent’s process or exploit simulator defects for advantage.",
        "Roboter dürfen den Ball oder andere Spieler nur durch simulierten Körperkontakt beeinflussen. Verboten sind direkte Änderungen von Positionen, das Einleiten externer Kräfte, Eingriffe in die Uhr, gefälschte Zustände, Zugriffe auf gegnerische Prozesse und das Ausnutzen von Simulationsfehlern."
      ]],
      [["判罚与复核", "Decisions and review", "Entscheidungen und Überprüfung"], [
        "自动裁判依据仿真状态判定进球与重开。队伍提出异议时，应说明比赛、仿真时刻及争议事件。主裁以该场裁判记录和状态日志为依据，结合回放复核。单帧画面或本地练习结果不能替代正式比赛记录。",
        "The automated referee uses simulation state to award goals and restarts. A team requesting review should identify the match, simulation time and disputed event. The head referee checks the official event and state logs together with the replay. A still image or local result alone cannot override the match record.",
        "Das Schiedsprogramm entscheidet anhand des Simulationszustands über Tore und Neustarts. Bei Einwänden nennt das Team die Partie, den Zeitpunkt in der Simulation und das Ereignis. Die Spielleitung prüft die offiziellen Ereignis- und Zustandsprotokolle sowie die Aufzeichnung. Ein Einzelbild oder ein lokales Ergebnis allein ersetzt das Spielprotokoll nicht."
      ],{id:"officials",draft:true}],
      [["技术中断", "Technical interruptions", "Technische Unterbrechungen"], [
        "若仿真器或裁判故障，主裁可中断比赛。能够恢复可信状态时从中断处继续，否则安排重赛。队伍策略失误或机器人倒地不构成重赛理由。",
        "The referee may stop play if the simulator or referee system fails. Resume from a verified state where possible. Otherwise, replay the match. Tactical errors or fallen robots do not justify a replay.",
        "Bei Ausfall der Simulation oder des Schiedsprogramms darf die Spielleitung unterbrechen. Wenn möglich, wird vom überprüften Spielstand aus fortgesetzt. Andernfalls wird die Partie wiederholt. Taktische Fehler oder gestürzte Roboter rechtfertigen keine Wiederholung."
      ],{draft:true}]
    ]]
  ];
  const languages = ["zh","en","de"];
  const requested = new URLSearchParams(location.search).get("lang");
  let preferred;
  try { preferred = localStorage.getItem("kinetik-public-language"); } catch {}
  const lang = languages.includes(requested) ? requested : (!requested && languages.includes(preferred) ? preferred : "zh");
  const index = languages.indexOf(lang);
  const t = a => a[index];
  try { localStorage.setItem("kinetik-public-language",lang); } catch {}
  const node = (tag, parent, text) => {
    const el = document.createElement(tag);
    if (text) el.textContent = text;
    parent.appendChild(el);
    return el;
  };
  document.documentElement.lang = lang === "zh" ? "zh-CN" : lang;
  document.title = t(labels.title) + " · KINETIK Arena";
  const $ = selector => document.querySelector(selector);
  $(".languages").setAttribute("aria-label", t(labels.language));
  for (const el of document.querySelectorAll("[data-i18n]")) el.textContent = t(labels[el.dataset.i18n]);
  $("#print").href = "./rulebook-" + lang + ".pdf";
  for (const a of document.querySelectorAll(".home")) a.href = "./?lang=" + lang;

  const toc = [];
  const root = $("article");
  for (const [i,[id, heading, clauses]] of book.entries()) {
    const section = node("section", root);
    section.id = id;
    section.setAttribute("aria-labelledby", id + "-title");
    const entry = node("a", node("li", $(".contents ol")));
    entry.href = "#" + id;
    toc.push([section, entry]);
    const h2 = node("h2", section);
    h2.id = id + "-title";
    for (const el of [entry, h2]) {
      node("b", el, String(i+1).padStart(2,"0"));
      node("span", el, t(heading));
    }
    node("small",entry, String(i+2).padStart(2,"0"));
    for (const [j,[title, body, options={}]] of clauses.entries()) {
      const clause = node("div", section);
      clause.className = "clause";
      if (options.id) clause.id = options.id;
      const h3 = node("h3",clause);
      h3.id = id + "-" + (j + 1);
      node("b", h3, (i+1) + "." + (j+1));
      const titleText = node("span", h3, t(title));
      if (options.draft) node("small", titleText, t(labels.draft));
      node("p", clause, t(body));
      if (options.rows) {
        const table = node("table",clause);
        table.setAttribute("aria-labelledby",h3.id);
        const head = node("thead",table), tbody = node("tbody",table);
        for (const [r,columns] of options.rows.entries()) {
          const cells = node("tr", r ? tbody : head);
          for (const [c,value] of columns.entries()) {
            if (r && c) node("td",cells,t(value));
            else node("th",cells,t(value)).scope = r ? "row" : "col";
          }
        }
      }
    }
    const back = node("a",section,"↑ " + t(labels.contents));
    back.className = "back";
    back.href = "#contents";
  }
  function updateNav() {
    for (const a of document.querySelectorAll(".languages a")) {
      a.href = "?lang=" + a.hreflang + location.hash;
      if (a.hreflang === lang) a.setAttribute("aria-current","page");
      else a.removeAttribute("aria-current");
    }
  }
  function markSection() {
    let target = 0;
    for (const [i,[section]] of toc.entries()) {
      if (section.getBoundingClientRect().top <= window.innerHeight * .23) target = i;
    }
    if (window.scrollY > 0 && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) target = toc.length-1;
    for (const [i,[,anchor]] of toc.entries()) {
      if (i === target) anchor.setAttribute("aria-current","location");
      else anchor.removeAttribute("aria-current");
    }
  }
  updateNav();
  markSection();
  window.addEventListener("hashchange",updateNav);
  window.addEventListener("resize",markSection);
  window.addEventListener("scroll",markSection,{passive:true});
})();
