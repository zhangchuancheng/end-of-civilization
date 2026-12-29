"""Uncrewed interstellar observatory. Local X is the span, +Y the bow, +Z the instrument deck."""
import bpy
import random
from math import cos, sin, tau
from mathutils import Vector, Matrix

X, Y, Z = (Vector(v) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))


def _surface(name, rgb, metal, roughness, light=0.0, wrinkle=False):
    m = bpy.data.materials.new('Probe · ' + name)
    m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'
    tree = m.node_tree
    bsdf = tree.nodes.get('Principled BSDF')
    m.diffuse_color = (*rgb, 1)
    for field, value in [('Base Color', (*rgb, 1)), ('Roughness', roughness),
                         ('Metallic', metal), ('Emission Color', (*rgb, 1)), ('Emission Strength', light)]:
        bsdf.inputs[field].default_value = value
    if wrinkle:
        coords = tree.nodes.new('ShaderNodeTexCoord')
        coords.location = (-1300, 0)
        n = tree.nodes.new('ShaderNodeTexNoise')
        n.location = (-1070, 0)
        n.inputs['Scale'].default_value = 18
        n.inputs['Detail'].default_value = 3
        n.inputs['Distortion'].default_value = .31
        tree.links.new(coords.outputs['Object'], n.inputs['Vector'])
        # Sharp creases crossing the softer wrinkles of the metallized polymer.
        fold = tree.nodes.new('ShaderNodeTexVoronoi')
        fold.feature = 'DISTANCE_TO_EDGE'
        fold.location = (-1080, -425)
        fold.inputs['Scale'].default_value = 8.3
        tree.links.new(coords.outputs['Object'], fold.inputs['Vector'])
        creases = tree.nodes.new('ShaderNodeBump')
        creases.location = (-680, -300)
        creases.inputs['Strength'].default_value = .53
        creases.inputs['Distance'].default_value = .094
        tree.links.new(fold.outputs['Distance'], creases.inputs['Height'])
        b = tree.nodes.new('ShaderNodeBump')
        b.location = (-420, 0)
        b.inputs['Strength'].default_value = .45
        b.inputs['Distance'].default_value = .042
        tree.links.new(creases.outputs['Normal'], b.inputs['Normal'])
        tree.links.new(n.outputs['Fac'], b.inputs['Height'])
        tree.links.new(b.outputs[0], bsdf.inputs['Normal'])
    return m


def _xenon():
    # Additive radiance over the background. A rim fade avoids hard cone silhouettes.
    m = bpy.data.materials.new('Probe · Xenon afterglow')
    m.use_nodes = True
    m.cycles.emission_sampling = 'NONE'
    tree = m.node_tree
    tree.nodes.clear()

    def node(kind, x, y):
        n = tree.nodes.new('ShaderNode' + kind)
        n.location = (x, y)
        return n

    flux = node('Attribute', -770, 0)
    flux.attribute_name = 'flux'
    side = node('LayerWeight', -1010, -240)
    side.inputs['Blend'].default_value = .5
    width = node('Math', -780, -240)
    width.operation = 'SUBTRACT'
    width.inputs[0].default_value = 1.
    tree.links.new(side.outputs['Facing'], width.inputs[1])
    fade = node('Math', -510, 0)
    fade.operation = 'MULTIPLY'
    tree.links.new(flux.outputs['Fac'], fade.inputs[0])
    tree.links.new(width.outputs[0], fade.inputs[1])
    emit = node('Emission', -280, 0)
    emit.inputs[0].default_value = (.067, .43, 1, 1)
    tree.links.new(fade.outputs[0], emit.inputs[1])
    clear = node('BsdfTransparent', -280, 170)
    add = node('AddShader', -40, 110)
    tree.links.new(clear.outputs[0], add.inputs[0])
    tree.links.new(emit.outputs[0], add.inputs[1])
    tree.links.new(add.outputs[0], node('OutputMaterial', 180, 110).inputs[0])
    return m


class _Part:
    """Batch rigid subcomponents by assembly and keep each independently editable."""
    def __init__(self, name):
        self.name = name
        self.verts, self.faces, self.surfaces, self.slots, self.smooth = [], [], [], [], []

    def insert(self, verts, faces, mat, smooth=False):
        i0 = len(self.verts)
        self.verts.extend(verts)
        if mat not in self.surfaces:
            self.surfaces.append(mat)
        slot = self.surfaces.index(mat)
        for face in faces:
            self.faces.append(tuple(i + i0 for i in face))
            self.slots.append(slot)
            self.smooth.append(smooth)

    def box(self, p, a, b, c, mat):
        # Three full edge vectors in right-handed order.
        verts = [p + a * i + b * j + c * k for k in (-.5, .5)
                 for i, j in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]
        self.insert(verts, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                            (2, 3, 7, 6), (3, 0, 4, 7)], mat)

    def lathe(self, p, axis, profile, mat, sides=40, smooth=True, caps=False):
        """Radius vs. distance along a local spindle."""
        axis = axis.normalized()
        u = axis.orthogonal().normalized()
        v = axis.cross(u)
        ring = [u * cos(tau * i / sides) + v * sin(tau * i / sides) for i in range(sides)]
        verts = [p + axis * t + r * arm for t, r in profile for arm in ring]
        faces = [(a + i, a + (i + 1) % sides, a + (i + 1) % sides + sides, a + i + sides)
                 for a in range(0, len(verts) - sides, sides) for i in range(sides)]
        if caps:
            faces += [tuple(reversed(range(sides))), tuple(range(len(verts) - sides, len(verts)))]
        self.insert(verts, faces, mat, smooth)
        if caps:
            self.smooth[-2:] = [False, False]

    def rod(self, a, b, r, mat, sides=10):
        self.lathe(a, b - a, [(0, r), ((b - a).length, r)], mat, sides, False, True)

    def wire(self, points, radius, mat, segments=4, sides=7):
        """Sweep a round cable on a Catmull-Rom path, transporting its frame along the route."""
        pts = [points[0], *points, points[-1]]
        path = []
        for i in range(1, len(pts) - 2):
            a, b, c, d = pts[i-1:i+3]
            for j in range(segments):
                t = j / segments
                path.append(b + .5 * t * (c - a + t * (2*a - 5*b + 4*c - d +
                                                           t * (-a + 3*b - 3*c + d))))
        path.append(points[-1])
        u = (path[1] - path[0]).orthogonal().normalized()
        verts = []
        for j, p in enumerate(path):
            axis = (path[min(j+1, len(path)-1)] - path[max(j-1, 0)]).normalized()
            v = axis.cross(u).normalized()
            u = v.cross(axis)
            for k in range(sides):
                phi = k * tau / sides
                verts.append(p + radius * (cos(phi)*u + sin(phi)*v))
        self.insert(verts, [(i+j, i+(j+1) % sides, i+(j+1) % sides+sides, i+j+sides)
                            for i in range(0, len(verts)-sides, sides) for j in range(sides)], mat, True)

    def strip(self, p, a, b, mat):
        self.insert([p - .5*a - .5*b, p + .5*a - .5*b, p + .5*a + .5*b, p - .5*a + .5*b],
                    [(0, 1, 2, 3)], mat)

    def finish(self, collection, root, basis, bevel=0.0):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.verts, [], self.faces)
        for surface in self.surfaces:
            mesh.materials.append(surface)
        mesh.polygons.foreach_set('material_index', self.slots)
        mesh.polygons.foreach_set('use_smooth', self.smooth)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        collection.objects.link(obj)
        obj.parent = root
        obj.matrix_basis = basis
        if bevel:
            mod = obj.modifiers.new('Machined edges', 'BEVEL')
            mod.width, mod.segments, mod.harden_normals = bevel, 2, True
        return obj


def build_probe():
    """Return an origin-centred Empty in its own collection, framed for a +Y camera."""
    collection = bpy.data.collections.new('08   /   远帆   •   Interstellar probe')
    bpy.context.scene.collection.children.link(collection)
    root = bpy.data.objects.new('远帆 · Flight frame', None)
    collection.objects.link(root)
    root.empty_display_size = 1
    direction = Vector((-.775, .54, .35)).normalized()
    dorsal = Vector((.63, .58, .44)).cross(direction).normalized()
    span = direction.cross(dorsal)
    basis = Matrix((span, direction, dorsal)).transposed().to_4x4()
    rng = random.Random(1831)

    def finish(batch, bevel=0):
        return batch.finish(collection, root, basis, bevel)

    white = _surface('Ceramic', (.84, .80, .66), .16, .32, .045)
    alloy = _surface('Silver alloy', (.56, .60, .64), .64, .31, .037)
    black = _surface('Graphite', (.025, .037, .057), .48, .38)
    carbon = _surface('Carbon composite', (.088, .109, .143), .47, .34, .040)
    gold = _surface('Multilayer insulation', (.985, .496, .072), .72, .235, .094, True)
    copper = _surface('Copper', (.61, .265, .085), .75, .33, .063)
    glass = [_surface('Photovoltaic %d' % i, (.021, .076 + i * .006, .235 + i * .032),
                      .35, .32, .24) for i in range(4)]
    grid = _surface('Cell contacts', (.21, .34, .55), .53, .3, .12)
    blue = _surface('Ion ring', (.03, .44, 1), .08, .22, 13)
    hot = _surface('Ion optics', (.26, .79, 1), .08, .19, 24)
    status = _surface('Beacon', (1, .10, .015), .15, .31, 5)
    orange = _surface('Safety orange', (.86, .13, .022), .21, .31, .065)
    brass = _surface('Gilded traces', (.93, .59, .17), .66, .27, .12)
    teal = _surface('Circuit substrate', (.016, .097, .1), .22, .35, .076)
    enamel = _surface('Instrument enamel', (.787, .827, .843), .23, .34, .077)
    lens = _surface('Optical coating', (.006, .062, .107), .42, .118, .075)

    # Octagonal service module with separated thermal blankets and ceramic access panels.
    hull = _Part('01 · Service module')
    hull.lathe(0 * X, Y, [(-1.63, .78), (-1.34, .96), (.97, .96), (1.32, .68)],
               black, 8, False, True)
    hull.rod(-1.36 * Y, .98 * Y, .972, gold, 8)
    for y in (-1.38, -.89, .23, .98):
        hull.rod((y - .044) * Y, (y + .044) * Y, .997, alloy, 8)
        hull.rod((y + .044) * Y, (y + .086) * Y, .991, black, 8)
    for i in range(8):
        angle = tau * (i + .5) / 8
        n = X * cos(angle) + Z * sin(angle)
        u = Y.cross(n)
        hull.box(n * .939 - Y * .34, u * .638, Y * .93, n * .10, white)
        if i not in (3, 4):
            hull.box(n * .992 - Y * .34, u * .45, Y * .65, n * .035, alloy if i % 2 else white)
            for j in range(5):
                hull.box(n * 1.013 - Y * (.17 + j * .086), u * .33, Y * .044, n * .017, carbon)
        hull.box(n * .958 - Y * 1.1, u * .28, Y * .22, n * .058, carbon)
        hull.box(n * .984 - Y * 1.1, u * .16, Y * .083, n * .025, status if i == 1 else copper)
        hull.rod(Y * -1.55 + n * .765, Y * 1.09 + n * .948, .024, alloy)
    hull.rod(-1.66 * Y, -1.44 * Y, .88, copper, 12)
    hull.rod(-1.73 * Y, -1.64 * Y, .83, carbon, 12)
    hull.rod(.56 * Z + .52 * Y, 1.19 * Z + .52 * Y, .29, white, 36)
    hull.rod(1.18 * Z + .52 * Y, 1.32 * Z + .52 * Y, .22, carbon, 16)
    hull.rod(1.32 * Z + .52 * Y, 1.35 * Z + .52 * Y, .14, glass[0], 16)
    finish(hull, .014)

    fittings = _Part('01b · Thermal straps and panel fittings')
    for i in range(8):
        angle = tau * (i + .5) / 8
        n = X * cos(angle) + Z * sin(angle)
        u = Y.cross(n)
        for side in (-1, 1):
            for end in (-1, 1):
                bolt = n * .986 + u * (.26 * side) + Y * (-.34 + .391 * end)
                fittings.rod(bolt, bolt + n * .016, .022, black, 6)
                fittings.rod(bolt, bolt + n * .020, .012, alloy, 6)
        # Clamp the harness where it crosses the insulated joint.
        edge = n * cos(tau / 16) + u * sin(tau / 16)
        for y in (-1.17, -.76, .33, .83):
            fittings.rod(edge * .963 + Y * (y - .037), edge * .998 + Y * (y - .037), .042, carbon)
        fittings.rod(edge * .982 - 1.32 * Y, edge * .982 + .94 * Y, .016, alloy)
    for i in range(12):
        angle = tau * i / 12
        n = X * cos(angle) + Z * sin(angle)
        fittings.rod(n * .774 - 1.723 * Y, n * .774 - 1.755 * Y, .028, alloy, 6)
    finish(fittings)

    # Identification stencil on the outward-facing ceramic hatch. The insignia and
    # registration are vector outlines, so the packed asset needs no font file.
    marks = _Part('01c · Sail insignia and registration')
    n = X * cos(tau * 3.5 / 8) + Z * sin(tau * 3.5 / 8)
    up, right = Y.cross(n), -Y
    center = n * .992 - Y * .34

    def decal(p, w, h, contour, material=black):
        if sum(x*v - y*u for (x,y),(u,v) in zip(contour, contour[1:]+contour[:1])) < 0:
            contour = contour[::-1]
        marks.insert([p + right * (w*x) + up * (h*y) for x, y in contour],
                     [tuple(range(len(contour)))], material)

    marks.strip(center + up * .214, .664 * right, .020 * up, carbon)
    marks.strip(center - up * .145, .664 * right, .007 * up, carbon)
    marks.strip(center - up * .215, .664 * right, .031 * up, orange)
    emblem = center - .329 * right - .083 * up
    decal(emblem, .151, .235, [(0, .04), (.88, .19), (.65, .83)], orange)
    decal(emblem, .151, .235, [(.74, 1), (1, .25), (.93, .21)], black)
    decal(emblem, .151, .235, [(.04, 0), (1, .024), (.98, .14)], black)
    stencil = [
        [((0,1),(.25,1),(.5,.61),(.75,1),(1,1),(.61,.39),(.61,0),(.39,0),(.39,.39))],
        [((0,0),(.23,0),(.23,.41),(.86,.41),(.86,.59),(.23,.59),(.23,.82),(1,.82),(1,1),(0,1))],
        [((0,.43),(.83,.43),(.83,.58),(0,.58))],
        [((0,.15),(.2,0),(.8,0),(1,.15),(1,.47),(.77,.47),(.77,.22),(.7,.17),(.3,.17),(.23,.22),(.23,.47),(0,.47)),
         ((0,.53),(.23,.53),(.23,.78),(.30,.83),(.70,.83),(.77,.78),(.77,.53),(1,.53),(1,.85),(.80,1),(.20,1),(0,.85))],
        [((0,1),(1,1),(1,.82),(.47,0),(.20,0),(.72,.82),(0,.82))],
    ]
    for i, glyph in enumerate(stencil):
        for contour in glyph:
            decal(center + right * (-.128 + i * .097) - up * .024, .08, .151, contour)
    for j in range(34):
        w = (.002, .006, .004, .003, .007, .0035, .0025, .005)[j % 8]
        marks.strip(center + right * (.056 + .008*j) - up * .088, w*right, .06*up, black)
    marks.strip(center - right * .048 - up * .088, .154 * right, .036 * up, carbon)
    finish(marks)

    # Individually routed circuits in the instrument bay and aft power distribution unit.
    electronics = _Part('01d · Power converters and telemetry board')

    def pcb(p, a, b, normal, scale=1.):
        a, b, c = scale * a, scale * b, scale * normal
        electronics.box(p, a*.571, b*.403, c*.039, carbon)
        electronics.box(p + c*.023, a*.534, b*.368, c*.013, teal)
        for i in range(3):
            mid = p + a * (i * .167 - .167)
            electronics.box(mid + c*.049, a*.11, b*.145, c*.038, black)
            electronics.box(mid + c*.069, a*.082, b*.12, c*.005, carbon)
            electronics.strip(mid + c*.072 + b*.024, a*.051, b*.008, alloy)
            electronics.strip(mid + c*.072 + b*.003, a*.030, b*.006, alloy)
            for s in (-1,1):
                for j in range(6):
                    pin = mid + a * (.016*j - .04) + b*(.078*s)
                    electronics.box(pin + c*.04, a*.009, b*.026, c*.018, alloy)
                    electronics.strip(pin + b*(.033*s) + c*.030, a*.004, b*.060, brass)
                for k in range(4):
                    electronics.box(mid + b*(.144*s) + a*(k*.036-.054) + c*.043, a*.022, b*.044, c*.027, copper)
        for s in (-1,1):
            for j in range(9):
                electronics.box(p + a*(.245*s) + b*(.035*j-.14) + c*.038,
                                a*.020, b*.017, c*.016, brass)

    n = X * cos(tau*4.5/8) + Z * sin(tau*4.5/8)
    pcb(.997*n - .34*Y, -Y, Y.cross(n), n, 1.17)
    pcb(-1.748*Y + .413*Z, X, Z, -Y, .824)
    for t, h, radius, material in [(1.215,1.23,.233,alloy),(1.289,1.30,.235,copper),
                                    (1.322,1.35,.185,alloy),(1.348,1.355,.141,black),
                                    (1.354,1.357,.117,lens),(1.356,1.358,.07,glass[0])]:
        electronics.rod(.52*Y + t*Z, .52*Y + h*Z, radius, material, 48)
    for t,h,radius,material in [(.949,.99,.308,carbon), (1.007,1.029,.294,copper),
                                 (1.148,1.166,.302,alloy), (1.185,1.194,.29,carbon)]:
        electronics.rod(.52*Y+t*Z, .52*Y+h*Z, radius, material, 48)
    for i in range(14):
        n = cos(i*tau/14)*X + sin(i*tau/14)*Y
        electronics.rod(.52*Y + .289*n + 1.038*Z, .52*Y + .289*n + 1.134*Z, .009, alloy)
        electronics.rod(.52*Y + .197*n + 1.298*Z, .52*Y + .197*n + 1.324*Z, .01, alloy, 6)
    for i in range(8):
        angle = tau * (i + .5) / 8
        n = X * cos(angle) + Z * sin(angle)
        u = Y.cross(n)
        if i not in (3, 4):
            for j in range(5):
                p = n * 1.023 - Y * (.17 + j * .086)
                electronics.box(p + Y*.014, u*.33, Y*.012, n*.013, alloy)
                for k in range(8):
                    electronics.strip(p + u*(.036*k-.126), u*.005, Y*.039, black)
            for j in range(4):
                p = n * 1.011 - Y * .606 + u * (j*.04 - .07)
                electronics.strip(p, u*.025, Y*.043, orange if j == 0 else carbon)
        for j in (-1,1):
            p = n * .993 - Y * .34 + u * (j*.295)
            electronics.box(p, u*.013, Y*.68, n*.009, carbon)
            for k in (-1,1):
                electronics.rod(p+Y*(.23*k-.065), p+Y*(.23*k+.065), .013, copper, 8)
        for j in (-1,1):
            p = n*.915 + u*(j*.33)
            electronics.box(p - Y*1.11, u*.023, Y*.367, n*.027, copper)
            electronics.box(p + Y*.62, u*.023, Y*.614, n*.027, copper)
        # Gasket and reinforcing bands around the aft equipment doors.
        p = n*.960 - Y*1.10
        electronics.box(p, u*.315, Y*.244, n*.012, black)
        for j in (-1,1):
            for k in (-1,1):
                corner = p + u*(.116*j) + Y*(.082*k)
                electronics.rod(corner+.02*n, corner+.034*n, .009, alloy, 6)
    finish(electronics)

    harness = _Part('01e · Redundant harnesses and coolant returns')
    for s in (-1,1):
        def ends(x,y,z):
            return X*(s*x) + Y*y + Z*(z+k)
        for j, mat in enumerate([carbon, orange, alloy, black]):
            k = (j - 1.5) * .036
            harness.wire([ends(.22,-1.76,.402), ends(.274,-1.83,.45), ends(.463,-1.934,.537),
                          ends(.797,-1.94,.567), ends(.984,-1.734,.506),
                          ends(.975,-1.35,.384), ends(.909,-1.12,.379)], .0143, mat)
            harness.wire([ends(.644,.36,.626), ends(.765,.343,.666),
                          ends(.944,.271,.594), ends(1.037,.257,.495),
                          ends(1.15,.312,.344), ends(1.165,.355,.273)], .0128, mat)
        for x,y,z in [(.766,-1.94,.562),(.951,.273,.585),(.285,-1.838,.45)]:
            p = X*(s*x) + Y*y + Z*z
            harness.box(p, X*.051, Y*.064, Z*.155, carbon)
            harness.box(p + Z*.079, X*.046, Y*.062, Z*.009, brass)
        for j, mat in enumerate([alloy,copper]):
            k = .069*j
            harness.wire([ends(.45,-1.56,-.55), ends(.38,-1.748,-.54), ends(.18,-1.827,-.345),
                          ends(.16,-1.873,-.118), ends(.284,-1.92,.063)], .027, mat)
    finish(harness)

    # Steerable high-gain antenna. The parabolic shell carries separate ribs and a focal feed.
    dish = _Part('02 · High-gain reflector')
    a = (Y + .19 * Z - .14 * X).normalized()
    o = 1.90 * Y + .34 * Z
    u = a.orthogonal().normalized()
    v = a.cross(u)
    dish.rod(Y, o + .01 * a, .39, black, 24)
    dish.rod(Y * 1.32 + Z * .12, o - a * .25, .46, gold, 16)
    dish.rod(o - a * .25, o, .54, alloy, 64)
    dish.rod(o - a * .20, o - a * .07, .573, carbon, 64)
    rmax = 1.524
    profile = [(.48 * (i / 24) ** 2, rmax * i / 24) for i in range(1, 25)]
    dish.lathe(o, a, profile, white, 96)
    dish.lathe(o, a, [(h - .036, r) for h, r in reversed(profile)], white, 96)
    dish.rod(o - .04 * a, o + .04 * a, .23, black, 24)
    dish.lathe(o, a, [(.431, 1.493), (.43, 1.53), (.46, 1.55), (.496, 1.542), (.5, 1.512)], alloy, 96)
    dish.lathe(o, a, [(.416, 1.506), (.432, 1.536), (.447, 1.544)], copper, 96)
    def rib(p, k):
        return o + p * (k * rmax / 7) + a * (.48 * (k / 7) ** 2 - .055)

    for i in range(18):
        p = u * cos(i * tau / 18) + v * sin(i * tau / 18)
        for j in range(2, 7):
            dish.rod(rib(p, j), rib(p, j + 1), .024 if j < 5 else .017, alloy, 6)
        if i % 6 == 0:
            dish.rod(o + a * .436 + p * 1.43, o + a * 1.21 + p * .066, .023, alloy)
    dish.rod(o + a * 1.05, o + a * 1.35, .12, black, 16)
    dish.rod(o + a * 1.12, o + a * 1.27, .154, gold, 16)
    dish.rod(o + a * 1.34, o + a * 1.64, .034, alloy)
    # Concentric reinforcement, hub fasteners, rim clips and corrugated feed horn.
    for q in (.437, .706, .96):
        h, r = .48*q*q - .036, q*rmax
        dish.lathe(o, a, [(h+.017,r+.02), (h-.004,r+.007), (h-.012,r), (h-.013,r-.008),
                          (h-.010,r-.015), (h+.004,r-.017)], alloy, 140)
    for r,t,h,mat in [(.546,-.239,-.226,copper),(.578,-.185,-.164,alloy),(.576,-.105,-.096,copper)]:
        dish.rod(o+t*a, o+h*a, r, mat, 64)
    for i in range(36):
        b = u * cos(i * tau / 36) + v * sin(i * tau / 36)
        dish.rod(o + b*.572 - a*.155, o + b*.591 - a*.155, .016, alloy, 6)
        dish.rod(o + b*1.523 + a*.42, o + b*1.523 + a*.404, .014, carbon, 6)
        if i%2 == 0:
            dish.rod(o + b*.562 - a*.066, o + b*.668 + a*.018, .024, carbon)
            dish.rod(o + b*.532 - a*.052, o + b*.636 + a*.015, .031, alloy)
            dish.rod(o + b*1.414 + a*.346, o + b*1.424 + a*.316, .022, alloy, 6)
    for i in range(6):
        t = 1.34 + i * .043
        dish.rod(o+t*a, o+(t+.018)*a, .089-.008*i, copper, 20)
    finish(dish)

    # Hinged cell banks. Individual shingles, silver busbars and dark gaps scale to close shots.
    chord = (.965 * Y + .262 * Z).normalized()
    normal = X.cross(chord)
    yoke = .43 * Y

    # Photovoltaic shingles have clipped corners, thin current collectors and corner pads.
    def shingle(batch, p):
        cut = .019
        w, h = .1025, .0975
        frame = [(-w+cut,-h), (w-cut,-h), (w,-h+cut), (w,h-cut),
                 (w-cut,h), (-w+cut,h), (-w,h-cut), (-w,-h+cut)]
        batch.insert([p + X*x + chord*y + normal*z for z in (-.0095,.0095) for x,y in frame],
                     [(i, (i+1)%8, 8+(i+1)%8, 8+i) for i in range(8)] + [tuple(range(8,16))],
                     rng.choice(glass))
        for i in range(1,12):
            batch.strip(p + chord*(i*.016-.096) + .0099*normal, .162*X, .00145*chord, grid)
        for j in (-1,1):
            batch.strip(p + X*(j*.04) + chord*.087 + .0152*normal, .014*X, .012*chord, brass)
        batch.strip(p + chord*.099 + X*.101 + normal*.007, .012*X, .023*chord, copper)

    for s, name in [(-1, 'Port'), (1, 'Starboard')]:
        hub = _Part('03 · ' + name + ' array drive')
        panel = _Part('04 · ' + name + ' solar cells')
        hub.rod(yoke + s * .7 * X, yoke + s * 1.374 * X, .32, carbon, 20)
        hub.rod(yoke + s * .985 * X, yoke + s * 1.29 * X, .349, white, 20)
        hub.rod(yoke + s * 1.317 * X, yoke + s * 1.61 * X, .151, gold, 16)
        for k in (-1, 1):
            hub.rod(yoke + s * 1.39 * X + k * .108 * chord,
                    yoke + s * 1.86 * X + k * .78 * chord, .042, alloy)
        hub.rod(yoke + s * 1.44 * X, yoke + s * 1.91 * X, .08, alloy)
        for i in range(4):
            p = yoke + s * X * (2.496 + i * 1.40)
            hub.box(p, 1.36 * X, 1.73 * chord, .064 * normal, black)
            for k in (-1, 1):
                hub.box(p + k * .865 * chord, 1.37 * X, .042 * chord, .086 * normal, alloy)
                hub.box(p + k * .672 * X, .037 * X, 1.74 * chord, .09 * normal, copper)
                hub.rod(p + s * .61 * X + k * .63 * chord,
                        p + s * .80 * X + k * .63 * chord, .049, white, 8)
            for j in range(6):
                for k in range(8):
                    c = p + (j - 2.5) * .216 * X + (k - 3.5) * .206 * chord + .043 * normal
                    shingle(panel, c)
                for t in (-.04, .04):
                    panel.box(p + ((j - 2.5) * .216 + t) * X + .055 * normal,
                              .0042 * X, 1.628 * chord, .004 * normal, grid)
            for k in (-1, 0, 1):
                panel.box(p + k * .412 * chord + .054 * normal, 1.29 * X, .01 * chord, .006 * normal, grid)
            hub.box(p - .070 * normal, 1.316 * X, .139 * chord, .104 * normal, carbon)
        finish(hub, .008)
        finish(panel)

        loom = _Part('04b · ' + name + ' servo, latches and array harness')
        for j in range(16):
            phi = j*tau/16
            r = chord*cos(phi) + normal*sin(phi)
            loom.rod(yoke + s*.998*X + .348*r, yoke + s*1.227*X + .348*r, .012, alloy)
        for t,h,r,mat in [(1.231,1.264,.353,carbon), (1.276,1.295,.353,orange),
                          (1.349,1.395,.202,alloy), (1.54,1.565,.167,copper), (1.64,1.69,.095,carbon)]:
            loom.rod(yoke+s*t*X, yoke+s*h*X, r, mat, 32)
        for k in (-1,1):
            plug = yoke + s*1.847*X + k*.644*chord + .075*normal
            loom.box(plug, X*.064, chord*.087, normal*.11, carbon)
            loom.box(plug + .056*normal, X*.042, chord*.033, normal*.008, brass)
            for j, mat in enumerate([black,orange,alloy]):
                p = yoke + normal*(.043+.03*j)
                loom.wire([p+X*(1.248*s)+chord*(k*.298), p+X*(1.435*s)+chord*(k*.409),
                           p+X*(1.554*s)+chord*(k*.532), p+X*(1.682*s)+chord*(k*.612),
                           p+X*(1.83*s)+chord*(k*.644)], .011, mat)
        for i in range(4):
            p = yoke + s * X * (2.496 + i * 1.40)
            for k in (-1,1):
                for j in range(9):
                    loom.strip(p + k*.865*chord + .045*normal + X*(j*.151 - .60),
                               X*.027, chord*.022, carbon)
                bar = p + s*.672*X + k*.623*chord
                loom.box(bar + normal*.046, X*.113, chord*.108, normal*.052, carbon)
                loom.box(bar + normal*.073, X*.064, chord*.068, normal*.012, alloy)
                loom.rod(bar + normal*.077, bar + normal*.086, .019, black, 6)
                loom.rod(bar + X*(s*.029) - chord*.062 + normal*.054,
                         bar + X*(s*.029) + chord*.062 + normal*.054, .020, brass)
            if i == 3:
                # Wraparound end-stop protecting the outboard edge of the last cassette.
                for k in (-1,1):
                    loom.rod(p + s*.72*X + k*.63*chord, p + s*.81*X + k*.63*chord, .056, copper)
            else:
                for k in (-1,1):
                    for j, mat in enumerate([carbon, orange]):
                        a = p + chord*(k*(.45+.044*j))
                        loom.wire([a + s*.664*X, a + s*.678*X + normal*.084,
                                   a + s*.707*X + normal*.10, a + s*.73*X + normal*.084,
                                   a + s*.742*X], .012, mat, segments=3)
        finish(loom)

    # Separate booms and balance masses offset from the dish and engine volumes.
    mast = _Part('05 · Instrument booms')
    p = .805 * Z - .50 * Y
    d = (Z + .22 * X + .102 * Y).normalized()
    for t, h, r, mat in [(0, .47, .182, gold), (.38, 1.19, .074, carbon), (.46, 1.01, .08, white),
                         (1, 1.91, .042, alloy), (1.89, 2.07, .099, gold), (2, 2.56, .016, alloy)]:
        mast.rod(p + t * d, p + h * d, r, mat)
    for k in (-1, 1):
        mast.rod(p + 1.24 * d, p + 1.24 * d + k * .48 * X, .025, alloy)
        mast.rod(p + 1.22 * d, p + X * k * .38 + .06 * d, .018, alloy)
    mast.rod(p + 2.54 * d, p + 2.60 * d, .026, status)
    for t,h,r,mat in [(.38,.416,.20,alloy),(.44,.484,.099,carbon),(.53,.558,.085,orange),
                      (.934,.98,.085,alloy),(1.17,1.302,.097,carbon),(1.218,1.254,.101,copper),
                      (1.862,1.896,.115,alloy),(2.048,2.075,.119,carbon),(2.079,2.142,.041,alloy)]:
        mast.rod(p+t*d, p+h*d, r, mat, 24)
    for k in (-1,1):
        mast.rod(p+1.24*d+.39*k*X, p+1.24*d+.501*k*X, .041, carbon)
        mast.rod(p+1.24*d+.497*k*X, p+1.24*d+.523*k*X, .036, copper)
        mast.wire([p+.38*d+k*.104*X, p+.61*d+k*.132*X, p+.99*d+k*.127*X,
                   p+1.16*d+k*.097*X, p+1.24*d+k*.067*X], .0095, carbon)
    p = -.65 * Z - .39 * Y
    d = (-Z - .61 * X - .05 * Y).normalized()
    mast.rod(p, p + d * 1.83, .054, alloy)
    mast.rod(p + d * 1.68, p + d * 2.32, .154, black, 12)
    for j in range(6):
        mast.rod(p + d * (1.703 + j * .106), p + d * (1.76 + j * .106), .194, copper, 12)
    mast.rod(p + d * 2.32, p + d * 2.44, .11, white)
    mast.rod(p + d * 2.36, p + d * 3.12, .023, alloy)
    finish(mast)

    jet = _xenon()
    for s, name in [(-1, 'Port'), (1, 'Starboard')]:
        engine = _Part('06 · ' + name + ' ion drive')
        o = s * .69 * X - 1.48 * Y
        d = -Y
        for t, h, r, mat in [(0, .29, .39, alloy), (.18, .69, .46, gold), (.24, .31, .474, black),
                             (.59, .71, .48, black), (.708, 1.01, .384, carbon)]:
            engine.rod(o + t * d, o + h * d, r, mat, 20)
        engine.lathe(o, d, [(.66, .456), (.68, .497), (.77, .51), (1.05, .428), (1.098, .417),
                            (1.098, .352), (.95, .277)], white, 40)
        engine.lathe(o, d, [(.866, .491), (.979, .463), (1.052, .449), (1.083, .43)], black)
        engine.lathe(o, d, [(1.03, .438), (1.05, .462), (1.119, .447),
                            (1.126, .369), (1.088, .354)], alloy)
        for j in range(12):
            n = X * cos(tau * j / 12) + Z * sin(tau * j / 12)
            engine.rod(o + d * .28 + n * .445, o + d * .61 + n * .445, .029, copper)
            engine.rod(o + d * .82 + n * .49, o + d * 1.027 + n * .45, .017, alloy)
            engine.rod(o + d * 1.114 + n * .402, o + d * 1.134 + n * .402, .014, carbon, 6)
            engine.rod(o + d * .695 + n * .488, o + d * .789 + n * .49, .024, carbon, 6)
            engine.rod(o + d * .738 + n * .496, o + d * .738 + n * .52, .013, brass, 6)
        for t,h,r,mat in [(.248,.27,.482,alloy),(.32,.335,.469,copper),(.575,.59,.47,alloy),
                          (.62,.64,.485,brass),(.69,.71,.507,copper),(.826,.84,.505,carbon),
                          (.919,.936,.482,copper),(.97,.99,.47,alloy)]:
            engine.rod(o + t*d, o + h*d, r, mat, 64)
        engine.lathe(o, d, [(1.078,.444), (1.081,.462), (1.096,.462), (1.10,.439)], copper, 64)
        for j in range(24):
            n = X*cos(tau*j/24) + Z*sin(tau*j/24)
            engine.rod(o + d*.61 + n*.479, o + d*.664 + n*.479, .013, black, 6)
        engine.rod(o + d * 1.01, o + d * 1.095, .359, blue, 48)
        engine.rod(o + d * 1.089, o + d * 1.109, .263, hot, 48)
        engine.rod(o + d * 1.102, o + d * 1.127, .132, blue, 36)
        finish(engine)
        plume = _Part('07 · ' + name + ' plasma')
        values = []
        for rad, length, strength in [(.327, 2.84, .53), (.182, 3.13, .91), (.095, 2.64, 1.35)]:
            profile = []
            for i in range(19):
                t = i / 18
                profile.append((length * t, rad * (1 + t * .66)))
                values.extend([strength * (1 - t) ** 2.65] * 32)
            plume.lathe(o + d * 1.1, d, profile, jet, 32)
        obj = finish(plume)
        attr = obj.data.attributes.new('flux', 'FLOAT', 'POINT')
        attr.data.foreach_set('value', values)
        obj.visible_shadow = obj.visible_diffuse = obj.visible_glossy = False

    return root
