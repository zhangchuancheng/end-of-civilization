"""Small mechanical assemblies on the camera-facing stretches of the elevator."""
from __main__ import *
from metal import *


def details():
    # Retain the angular subdivisions of the 78.4-unit primary hoop. Each
    # service bay sits between its transverse frames, including the short spans.
    hoop = axis(19, 10.3)
    radius = 78.4
    arcs = [(-170, -82), (-81, -37), (-32, -7), (-5, 8), (11, 13),
            (32, 41), (44, 105), (116, 124)]
    rng = random.Random(346291)
    u, rr, pick = rng.uniform, rng.random, rng.choice
    web = Batch('腹桁架  /  Warren service trusses', tracks)
    conduit = Batch('馈电梳  /  Busbars and jumpers', tracks)
    cranes = Batch('吊运臂  /  Stranded travelling cranes', tracks)
    locks = Batch('气闸  /  Berthing locks and pumps', tracks)
    freight = Batch('末班货列  /  Last freight service', tracks)
    wreck = Batch('剪断面  /  Separated umbilicals', tracks)

    def frame(angle):
        x, y, z = tangent(hoop, angle)
        return C + z*radius - y*.5, x, y, z

    def cable(group, a, b, c, d, th, mat, count=14):
        start = a
        for j in range(1, count+1):
            t = j/count
            v = 1-t
            end = a*(v*v*v) + b*(3*v*v*t) + c*(3*v*t*t) + d*(t*t*t)
            group.rod(start, end, th, mat)
            start = end

    def panel(m, p, x, y, z, width, height, depth, mat):
        m.slab(p, x, y, z, width, height, depth, mat, min(width, height)*.17)

    def service(p, x, y, z, length, broken, nearest):
        # Local +z faces the observer. The positive and negative chords meet
        # the upper and lower corners of the structural web, leaving it open.
        L = length*.5
        curvature = (1 if (p-C).dot(z) > 0 else -1) / radius
        def pt(s, h, r):
            return p + x*(s*(1+r*curvature)) + y*h + z*(r-.5*s*s*curvature)

        for sign in (-1, 1):
            a0, a1 = (-L, L) if not broken else (u(-L, -.18), u(.15, L))
            count = 8 if nearest else 5
            if broken:
                count = 4
            top = .222*sign
            tone = pick([6, 6, 3, 7])
            web.rod(pt(a0, top, .721), pt(a1, top, .721), .033, tone, .018)
            web.rod(pt(a0, .062*sign, 1.198), pt(a1, .062*sign, 1.198), .026, 6)
            for j in range(count+1):
                s = a0+(a1-a0)*j/count
                A, B = pt(s, top, .721), pt(s, .062*sign, 1.198)
                if j%2 == 0:
                    web.rod(pt(s, top, .583), B, .027, 1)
                    web.box(A, x, y, z, .054, .052, .094, 6)
                    web.rod(B, pt(s, .01, 1.26), .035, 7)
                if j < count:
                    end = s+(a1-a0)/count
                    if not broken or rr() < .72:
                        if j%2:
                            web.rod(B, pt(end, top, .721), .019, tone)
                        else:
                            web.rod(A, pt(end, .062*sign, 1.198), .019, tone)
                if nearest and j%2 and not broken:
                    web.box(B, x, y, z, .076, .053, .023, 4)
            if nearest and not broken:
                # An exposed I-beam with a flange in front of the cable trough.
                web.rod(pt(-L, sign*.313, .559), pt(L, sign*.313, .559), .041, 5)
                web.rod(pt(-L, sign*.321, .606), pt(L, sign*.321, .606), .023, 3, .044)
                for j in range(13):
                    s = L*(j-6)/6.5
                    web.box(pt(s, sign*.315, .576), x, y, z, .021, .068, .127, 6)

        # Lower section of tray carries insulated power lines. A rising bundle
        # transfers the load to the main housing just before every cut.
        for j in range(5 if nearest else 3):
            h = -.216+j*.041
            r = .671+(j%2)*.016
            mat = [6, 7, 4, 5, 6][j]
            if broken:
                c = pt(-L, h, r)
                d = pt(L, h, r)
                cable(conduit, c, c+x*.74-z*.19, d-x*.55+y*.13, d, .017, mat, 7)
            else:
                conduit.rod(pt(-L, h, r), pt(L, h, r), .018 if j != 2 else .026, mat)
        for j in range(4):
            s = L*(j-1.5)*.49
            conduit.box(pt(s, -.136, .649), x, y, z, .051, .243, .113, 0)
            conduit.box(pt(s, -.136, .708), x, y, z, .029, .215, .016, 6)
            if nearest:
                for h in (-.22, -.05):
                    conduit.box(pt(s, h, .718), x, y, z, .017, .016, .012, 7)
        if broken:
            return
        # Clip-on switch boxes with hinged fronts, louvres, intake grills and
        # very occasional watch lamps. Clusters alternate with empty spans.
        if rr() < .74:
            n = rng.randint(2, 5)
            s = pick([-1, 1]) * .61
            mat = pick([0, 1, 1, 3])
            a = pt(s, -.391, .515)
            conduit.box(a, x, y, z, n*.152+.06, .147, .146, 5)
            for j in range(n):
                b = a+x*((j-(n-1)*.5)*.152)
                panel(conduit, b+z*.077, x, y, z, .145, .146, .052, mat)
                for h in range(4):
                    conduit.box(b+y*(h-1.5)*.021+z*.107, x, y, z, .084, .008, .01, 6)
                if rr() < .09:
                    conduit.box(b+z*.108+x*.052+y*.041, x, y, z, .012, .021, .008, 8)
        if nearest and rr() < .73:
            # Coolant manifold under the near rail with paired hydraulic pistons.
            s = pick([-1, 1]) * .59
            for k in range(2):
                a = pt(s, .261+k*.091, .706)
                conduit.cylinder(a, y, z, x, .037, .643, 4 if k else 6, 9)
                for j in (-1, 1):
                    b = a+x*j*.272
                    conduit.cylinder(b, y, z, x, .049, .027, 5, 9)
                    conduit.rod(b, b-z*.149, .032, 6)
                    conduit.box(a+x*j*.086, x, y, z, .016, .094, .09, 7)
            for j in range(9):
                a = pt(-s+(j-4)*.063, .329, .534)
                conduit.box(a, x, y, z, .043, .098, .19, 1 if j%3 else 4)
                conduit.box(a+z*.102, x, y, z, .039, .061, .014, 6)

    def berth(p, x, y, z):
        # A lock occupies the projecting end of each existing collar. Separate
        # concentric rims leave a recessed dark throat with split shutter leaves.
        a = p+z*1.279
        for r, depth, h, mat in [(.287, .045, .09, 0), (.255, .091, .033, 6),
                                 (.223, .113, .027, 7), (.200, .124, .013, 5)]:
            locks.cylinder(a+z*depth, x, y, z, r, h, mat, 28)
        for j in range(18):
            v = tau*j/18
            radial = x*cos(v)+y*sin(v)
            side = z.cross(radial)
            b = a+radial*.232+z*.146
            locks.box(b, radial, side, z, .065, .044, .073, 6 if j%3 else 4)
            locks.cylinder(b+z*.041, radial, side, z, .009, .016, 5, 6)
            if j%3 == 1:
                arm = radial*.080+side*.018
                locks.rod(b-radial*.04-z*.008, b-arm-z*.008, .018, 6)
            if j%6 == 2:
                locks.box(b+z*.055, radial, side, z, .021, .009, .007, 8)
        for j in range(-5, 6):
            h = j*.031
            length = sqrt(.186**2-h*h)*.77
            for side in (-1, 1):
                b = a+y*h+x*(side*(.032+.5*length))+z*.136
                locks.box(b, x, y, z, length, .027, .013, 1 if (j+5)%3 else 0)
        for sign in (-1, 1):
            b = p+x*(sign*.564)+z*.936
            panel(locks, b, x, y, z, .368, 1.24, .098, 1)
            locks.box(b+z*.055, x, y, z, .299, 1.13, .067, 5)
            for j in range(4):
                c = b+y*((j-1.5)*.254)+z*.176
                locks.cylinder(c, x, y, z, .109, .206, 3, 12)
                locks.cylinder(c+z*.113, x, y, z, .088, .056, 4, 12)
                locks.cylinder(c+z*.144, x, y, z, .063, .022, 5, 12)
                for k in range(4):
                    v = k*1.571
                    t = c+x*cos(v)*.067+y*sin(v)*.067+z*.156
                    locks.box(t, x, y, z, .015, .015, .015, 6)
            for k in (-1, 1):
                c = b+x*k*.14+z*.245
                locks.cylinder(c, z, x, y, .022, 1.09, 6, 8)
                for j in range(5):
                    s = c+y*((j-2)*.252)
                    locks.rod(s, s-z*.191, .035, 7)
            b = a+y*sign*.334+x*.01
            locks.box(b+z*.033, x, y, z, .497, .059, .065, 5)
            for j in range(9):
                c = b+x*(j-4)*.053+z*.075
                locks.rod(c-y*.023-x*.016, c+y*.023+x*.016, .022, 4 if j%2 else 6)
            # Vertical service ladder and handrails in the recess.
            b = p+x*sign*.329+z*1.28
            for k in (-1, 1):
                locks.rod(b-y*.52+x*k*.036, b+y*.53+x*k*.036, .011, 6)
            for j in range(19):
                c = b+y*(j-9)*.055
                locks.rod(c-x*.036, c+x*.036, .009, 6)
                if j%4 == 0:
                    locks.rod(c, c-z*.30, .018, 1)

    def crane(p, x, y, z, side, reach, lift, disabled):
        # Bearing, slewing platform and travelling machinery above the collar.
        a = p+y*.676+z*.22
        for h, r, d, mat in [(0, .367, .136, 0), (.073, .342, .051, 6),
                              (.112, .274, .062, 7), (.166, .301, .063, 1)]:
            cranes.cylinder(a+y*h, z, x, y, r, d, mat, 18)
        for j in range(16):
            t = tau*j/16
            c = a+y*.108+(x*cos(t)+z*sin(t))*.312
            cranes.box(c, x, y, z, .032, .042, .032, 6)
        X = (x*side+z*.32).normalized()
        Z = X.cross(y)
        root = a+y*.257
        cranes.slab(root, X, y, Z, 1.04, .171, .514, 0, .057)
        b = root-X*.39+y*.18
        for j in range(5):
            cranes.box(b-X*j*.063, X, y, Z, .057, .306, .413, 6 if j%3 else 4)
        tip = root+X*reach+y*lift
        peak = root-X*.16+y*(.634+.36*lift)
        boom = tip-root
        width = boom.normalized()
        normal = Z.cross(width)
        for sign in (-1, 1):
            k = Z*sign
            clevis = root+k*.114
            cranes.rod(clevis-X*.34, peak+k*.077, .043, 7)
            cranes.rod(clevis+X*.25, peak+k*.077, .036, 6)
            cranes.rod(peak+k*.077, tip+k*.036, .011, 6)
            cranes.rod(peak+k*.077, root-X*.573+k*.179, .012, 6)
            for h in (-1, 1):
                cranes.rod(clevis+normal*h*.092, tip+k*.05+normal*h*.052, .027, 4)
            def joint(i, high):
                t = i/11
                return root+boom*t+k*(.114-.064*t)+normal*high*(.092-.04*t)
            for j in range(11):
                v = 1 if j%2 else -1
                cranes.rod(joint(j, v), joint(j+1, -v), .014, 6)
                if j%2 == 0:
                    cranes.rod(joint(j, -1), joint(j, 1), .018, 7)
                if sign == 1:
                    a1 = joint(j, 1)
                    cranes.rod(a1, a1-k*(.228-.128*j/11), .012, 6)
            # Telescoping cylinders, tip pulleys, and a stalled hoist.
            a1 = clevis+X*.39
            b1 = joint(5, -1)
            cranes.rod(a1, b1, .022, 6)
            cranes.rod(a1, a1*.44+b1*.56, .044, 1)
            for c in [peak+k*.072, tip+k*.068, clevis, root-X*.29+k*.177+y*.28]:
                cranes.cylinder(c, X, y, Z, .061, .058, 5, 12)
                cranes.cylinder(c, X, y, Z, .032, .075, 6, 10)
        cranes.box(peak, X, y, Z, .124, .058, .144, 1)
        # Glazed bridge cab and roof aerials.
        cab = root+Z*(.261*side)+X*.057+y*.201
        panel(cranes, cab, X, y, Z, .36, .269, .21, 1)
        cranes.box(cab+y*.032, X, y, Z, .368, .122, .213, 5)
        for j in range(5):
            c = cab+X*(j-2)*.087+Z*(side*.113)+y*.031
            cranes.box(c, X, y, Z, .012, .134, .016, 6)
        cranes.rod(cab-X*.111+y*.123, cab-X*.111+y*.318, .011, 6)
        if not disabled:
            cranes.box(peak+y*.046, X, y, Z, .027, .021, .027, 8)
        weight = tip-y*(.35+lift*.772)+X*(.146 if disabled else -.035)+Z*.11
        for k in (-1, 1):
            start = tip+Z*(.069*k)
            end = weight+Z*(.076*k)
            if disabled and k == 1:
                cable(cranes, start, start+y*.318, end+X*.262, end+X*.18+y*.34, .009, 7)
            else:
                cranes.rod(start, end, .008, 6)
        cranes.box(weight, X, y, Z, .161, .079, .218, 7)
        for k in (-1, 1):
            q = weight+X*k*.062
            cranes.rod(q, q-y*.088+X*k*.041, .022, 6)
            cranes.rod(q-y*.088+X*k*.041, q-y*.128, .018, 6)

    def train(t, stock, drift=False):
        # Bogies grip the upper flange of the outer rail. Individually posed
        # bodies follow its curvature, with a coupler and jumper at each gap.
        last = None
        for j, kind in enumerate(stock):
            p, x, y, z = frame(rad(t)+j*1.828/(radius+1.265))
            a = p+z*1.267+y*.227
            if drift and j == 0:
                a -= x*.14
                a += y*.22+z*.19
                x = (x-y*.18-z*.24).normalized()
                z = x.cross(y+z*.19).normalized()
                y = z.cross(x)
            body = a+y*.205
            if last is not None:
                cable(freight, last, last-y*.14, a-x*.789-y*.14, a-x*.789, .024, 7, 6)
                freight.rod(last+y*.021, a-x*.785+y*.021, .05, 1)
            last = a+x*.79
            panel(freight, a, x, y, z, 1.68, .112, .466, 0)
            for sign in (-1, 1):
                b = a+x*sign*.555-y*.065
                freight.box(b, x, y, z, .368, .074, .287, 5)
                for side in (-1, 1):
                    c = b+z*side*.106
                    freight.box(c, x, y, z, .341, .151, .068, 3)
                    for k in (-1, 1):
                        d = c+x*k*.094-y*.027
                        freight.cylinder(d, x, y, z, .071, .101, 5, 12)
                        freight.cylinder(d, x, y, z, .038, .108, 7, 10)
                        freight.cylinder(d, x, y, z, .015, .117, 6, 8)
                freight.box(a+z*sign*.237, x, y, z, 1.51, .026, .016, 6)
                freight.box(a+x*sign*.835+y*.029, x, y, z, .025, .114, .503, 7)
            if kind == 'cab':
                # The nose and windshield share a slanted front plane.
                outline = [(-.842, .031), (.781, .031), (.781, .413),
                           (.676, .486), (-.515, .486), (-.756, .262), (-.842, .19)]
                pts = [a+x*s+y*h-z*.231 for s,h in outline]
                freight.add(pts, [v+z*.462 for v in pts], 2)
                fwd = (x*.241+y*.224).normalized()
                up = z.cross(fwd)
                nose = a-x*.635+y*.374+up*.007
                for side in (-1, 1):
                    freight.box(nose+z*side*.098, fwd, up, z, .245, .019, .173, 5)
                    c = a+z*side*.234
                    for k in range(3):
                        freight.box(c+x*(k*.127-.466)+y*.331, x, y, z, .111, .179, .017, 5)
                    freight.box(c+x*.282+y*.244, x, y, z, .737, .28, .024, 0)
                    for k in range(19):
                        freight.box(c+x*(.009+.032*k)+y*.248+z*side*.021, x, y, z,
                                    .015, .222, .014, 6 if k%6 else 4)
                    freight.box(c+y*.109-x*.407, x, y, z, .703, .031, .017, 4)
                    for k in range(3):
                        c = a-x*.849+y*.151+z*side*(.094+k*.043)
                        freight.box(c, x, y, z, .018, .035, .036, 6 if k != 1 else 8)
                for k in range(2):
                    c = a+y*.494+x*(.116+k*.334)
                    freight.cylinder(c, z, x, y, .147, .042, 6, 14)
                    freight.cylinder(c+y*.028, z, x, y, .117, .022, 5, 14)
                    for n in range(8):
                        v = n*tau/8
                        d = x*cos(v)+z*sin(v)
                        freight.rod(c+y*.042, c+y*.042+d*.106, .012, 1)
                freight.rod(a-x*.292+y*.464, a-x*.292+y*.687, .009, 6)
            elif kind == 'tank':
                b = body+y*.06
                freight.cylinder(b, y, z, x, .205, 1.33, 3, 18)
                for side in (-1, 1):
                    for k in range(4):
                        c = b+x*side*(.68+.035*k)
                        freight.cylinder(c, y, z, x, .197-.017*k*k, .038, 6, 16)
                    freight.box(a+x*side*.53+y*.119, x, y, z, .082, .151, .423, 1)
                    freight.rod(b+x*side*.102+y*.193, b+x*side*.102+y*.28, .028, 6)
                for k in range(6):
                    c = b+x*(k-2.5)*.22
                    freight.cylinder(c, y, z, x, .219, .038, 4 if k in (0, 5) else 5, 18)
                freight.cylinder(b+y*.218, z, x, y, .115, .086, 1, 12)
                freight.cylinder(b+y*.265, z, x, y, .136, .019, 6, 12)
                freight.rod(b-x*.633+y*.271, b+x*.633+y*.271, .013, 6)
            else:
                for k in (-1, 1):
                    q = a+x*k*.407+y*.235
                    if kind == 'open' and k < 0:
                        for h in range(8):
                            freight.box(q-y*.155+x*(h-3.5)*.081, x, y, z, .031, .053, .403, 6)
                        continue
                    mat = pick([4, 2, 1, 3])
                    panel(freight, q, x, y, z, .766, .379, .437, mat)
                    for h in range(9):
                        c = q+x*(h-4)*.072
                        freight.box(c, x, y, z, .019, .396, .459, 7 if mat == 4 else 6)
                    for side in (-1, 1):
                        for sign in (-1, 1):
                            c = q+x*side*.352+y*sign*.148
                            freight.box(c, x, y, z, .059, .067, .479, 5)
                    freight.box(q+z*.237, x, y, z, .183, .109, .013, 2 if mat != 2 else 7)
                    for h in range(4):
                        freight.box(q+z*.249+x*(h-1.5)*.03, x, y, z, .012, .061, .009, 5)

    def fracture(p, x, y, z, side, size):
        toward = x*side
        # Ends terminate in different planes. The two collars are fixed to
        # the surviving main flanges and never bridge the actual missing span.
        for face in (-1, 1):
            a = p+z*face*.51
            wreck.box(a-toward*.05, x, y, z, .121, .593, .206, 0)
            for k in range(4):
                b = a+y*(k-1.5)*.131
                wreck.cylinder(b+toward*.027, y, z, x, .057, .069, 7, 10)
                wreck.cylinder(b+toward*.067, y, z, x, .044, .017, 5, 9)
            for h in range(3):
                b = a+y*(h-1)*.128
                far = b+toward*u(.34, .87)*size+y*u(-.26,.26)+z*u(-.21,.21)
                mid = b+toward*.151
                wreck.rod(b, mid, .051, 6)
                wreck.rod(mid, far, .026, pick([1, 6, 7]), .067)
                for k in range(5):
                    c = mid+(far-mid)*(k/6)
                    wreck.rod(c, c+y*u(-.097,.12)+z*.059, .014, 6)
            for bank in (-1, 1):
                anchor = a+y*(bank*.229)-toward*.041
                finish = anchor+toward*u(.41,1.38)*size+z*u(-.74,.53)+y*u(-.57,.64)
                elbow = anchor+toward*(size*.56)+y*u(-.18,.18)
                neck = finish-toward*.18+z*u(-.37,.27)+y*u(-.44,.44)
                for k in range(5):
                    shift = z*((k-2)*.026)
                    tip = finish+shift*2.1+toward*u(-.13,.11)+y*u(-.122,.084)
                    cable(wreck, anchor+shift, elbow+shift, neck+shift*1.4,
                          tip, .011 if k else .019, pick([4, 5, 6, 7]), 14)
                    if rr() < .46:
                        wreck.rod(tip, tip+(tip-neck).normalized()*.054, .023, 3)
        for k in range(8):
            c = p+y*u(-.29,.29)+z*u(-.43,.43)
            t = (toward+y*u(-.68,.65)+z*u(-.21,.24)).normalized()
            r = t.cross(y).normalized()
            left = r.cross(t)
            L = u(.11,.46)*size
            wreck.box(c+t*L*.43, t, left, r, L, .029, .134, pick([1, 3, 6]))
            wreck.box(c+t*L*.51+r*.067, t, left, r, L, .041, .027, 4)

    for j, (lo, hi) in enumerate(arcs):
        n = round(rad(hi-lo)*radius/2.3)
        dt = rad(hi-lo)/n
        for i in range(n):
            t = rad(lo)+(i+.5)*dt
            if t < rad(-127):
                continue
            p, x, y, z = frame(t)
            broken = i < 2 or i >= n-2
            is_lock = i%9 == 3 and not broken
            if (eye-p).dot(z) < 0:
                z, x = -z, -x
            if is_lock:
                berth(p, x, y, z)
                lifts = {(0,30):(-1,1.62,.63,True), (1,21):(1,1.53,.91,True),
                         (2,3):(1,2.031,1.035,False), (2,12):(-1,1.66,.56,True),
                         (3,3):(-1,1.853,.736,False), (6,3):(1,1.95,.84,True),
                         (6,30):(-1,1.42,.61,False)}
                if (j, i) in lifts:
                    crane(p, x, y, z, *lifts[j, i])
            else:
                service(p, x, y, z, dt*radius, broken, abs(t) < rad(53))
        for edge, side in [(lo, -1), (hi, 1)]:
            if edge > -127:
                fracture(*frame(rad(edge)), side, .37 if edge in (-81, -82) else 1.)
    train(-24.35, ['cab', 'box', 'tank', 'tank', 'open', 'box', 'box', 'tank', 'open'])
    train(31.97, ['cab', 'open', 'box', 'tank', 'open'], True)
    train(-56.85, ['box', 'tank', 'open', 'box', 'tank', 'box'])
    for batch in (web, conduit, cranes, locks, freight, wreck):
        batch.flush()
