"""Direct-play baselines. All levels use the same Team locomotion and kicks.

Team expresses the pitch in attacking coordinates, so both colours attack +x.
Only the referee chooses the restart positions.
"""
from math import copysign

from coach import angle, clip
from tactics import Team, bearing, gap, path_margin, restart_shot


class _Direct(Team):
    """One forward presses. The other occupies a second channel for rebounds."""

    def _outfield(self, now):
        if self.phase == 'setup':
            self.phase = 'open'
            self.primary = 'a'
            if self.friends['a'][3]:
                return {'a': self.launch('a', restart_shot(self.spot, self.tier, self.seq), 'shot', self.lane),
                        'w': self._support('w')}
        self.primary = self._striker()
        i = self.primary
        j = 'w' if i == 'a' else 'a'
        # Abandon an unfinished shooting stance when a player changes roles.
        self.braking.pop(j, None)
        if not self.friends[i][3]:
            self.braking.pop(i, None)
        return {i: self.attack(i, j), j: self._support(j)}

    def _support(self, i):
        p = self.friends[i]
        dest = self._station(i)
        self.label(i, 'support', dest)
        if not p[3] or self.t-self.kicks.get(i, -3000) < 1320:
            return self.hold(i)
        # Run to the station, then watch for the next loose ball.
        face = bearing(p, dest) if gap(p, dest) > .36 else bearing(p, self.b)
        return self.drive(i, dest, face)


class Low(_Direct):
    """Fixed striker, deeper cover and a keeper who follows the current ball."""

    def _striker(self):
        a, w = self.friends['a'], self.friends['w']
        if not w[3]:
            return 'a'
        # The covering forward may finish a loose ball or replace a fallen A.
        reach = .51 if self.primary == 'w' else .33
        if not a[3] or (gap(w, self.b) < reach and gap(a, self.b) > .54):
            return 'w'
        return 'a'

    def _station(self, i):
        bx, by = self.b
        side = copysign(1., self.friends[i][1] or self.lane)
        return clip(bx-.57, 1.65), side*.57+clip(.26*by, .29)

    def attack_target(self, i, j):
        return (2.77, 0.), None, False

    def keeper(self):
        # Stay close to the line. Once the ball reaches the box, use the
        # same clearance and recovery skills as the other teams.
        bx, by = self.b
        if bx < -2.05 or self.t-self.kicks.get('d', -3000) < 1300:
            return super().keeper()
        dest = (-2.41, clip(by*.82/max(1., bx+2.7), .62))
        self.label('d', 'guard', dest)
        return self.drive('d', dest, 0., .24, True)


class Medium(_Direct):
    """Rotate the press, cover the far post and shoot through the open lane."""

    def _striker(self):
        target = self.predict(.46)
        if self.continuous and self.t-self.begin<3700 and gap(self.spot,self.b)<.22 and self.friends['a'][3]:
            return 'a'

        def cost(i):
            p = self.friends[i]
            turn = abs(angle(bearing(p, target)-p[2]))
            windup = max(0, self.kicks.get(i, -3000)+1320-self.t)/1000
            return (not p[3], gap(p, target) + .15*turn + .27*windup
                    + .36*max(0., p[0]-target[0]) + (.23 if self.primary != i else 0.))

        return min('aw', key=cost)

    def _station(self, i):
        bx, by = self.predict(.35)
        if bx < -.72:
            # Leave the near post to the keeper and cover the centre.
            return max(-1.80, bx-.38), clip(by*.27, .43)
        side = -copysign(1., by) if abs(by) > .22 else copysign(1., self.friends[i][1] or self.lane)
        return min(2.07, bx+.64), side*(.44 if bx > .9 else .77)

    def attack_target(self, i, j):
        # Rank the central shot and both corners by obstruction and turn cost.
        def value(target):
            clearance = path_margin(self.b, target, self.rivals.values())
            turn = abs(angle(bearing(self.b, target)-self.friends[i][2]))
            return min(.60, clearance) - .14*turn

        goal = max(((2.77, y) for y in (0., .48, -.48)), key=value)
        return goal, None, False


# Level 8 retains the first combination policy for archived match replays.
LEVELS = {'low': 6, 'medium': 7, 'high': 9}
POLICIES = {6: Low, 7: Medium, 8: Team, 9: Team}


def coach_for(team, level, *args):
    return POLICIES.get(level, Team)(team, level, *args)
