/* Public draw and scores. Preserve the order and spelling of the 12 unique names.
 * groups.A = ["North","East","South"] gives A1 North–East, A2 East–South,
 * A3 South–North. Use the same rotation for B, C, D. Empty lists await the draw.
 * Enter completed matches in matches, e.g.
 * A1: {teams:["North","East"], score:[2,1], url:"https://…"}
 * Supply live:true for ongoing matches. A live score and a live URL are optional.
 * A completed score without a URL still counts. A URL must be a public HTTPS link.
 * For a tie unresolved after head-to-head, enter the official drawing of lots
 * under lots, e.g. A:["South","North","East"]. Only tied teams are reordered.
 * QF1 = A winner v B runner-up, QF2 = C1–D2, QF3 = B1–A2, QF4 = D1–C2.
 * SF1 = winners QF1–QF2, SF2 = winners QF3–QF4; F = winners, P3 = losers.
 * A tied knockout score needs winner:"North" (the advancing team’s exact name).
 * Always supply teams in display order. Outdated results cannot advance new teams.
 * Publish only public names, scores and viewing links. Never include credentials.
 */
window.KINETIK_RESULTS = {
  groups: {A: [], B: [], C: [], D: []},
  lots: {},
  matches: {}
};
