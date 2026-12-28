# SPDX-License-Identifier: GPL-2.0-or-later
"""Autodesk Fusion script: draws the twisted turbine blade that programs/turbine_blade.nc machines.

Five NACA 4-digit sections with a rounded trailing edge, lofted, on a rectangular platform with a 4 mm root fillet."""
import math

import adsk.core
import adsk.fusion

CM = 0.1  # Fusion's API works in centimetres
# height, chord, twist in degrees, thickness and camber as parts of the chord
SECTIONS = [
    (0, 46, 8, 0.13, 0.09),
    (20, 43, 18, 0.115, 0.08),
    (40, 40, 28, 0.10, 0.065),
    (60, 36, 37, 0.09, 0.05),
    (80, 32, 45, 0.08, 0.04),
]


def section(chord, twist, thickness, camber, n=22, trailing_edge=0.8):
    """points of one section in mm, from the trailing edge over the upper side to the lower side"""
    upper, lower = [], []
    for i in range(n + 1):
        x = 0.5 * (1 - math.cos(math.pi * i / n))
        t = 5 * thickness * (0.2969 * math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x**3 - 0.1036 * x**4)
        t += (trailing_edge / 2 / chord) * x
        p = 0.4
        y = camber / p**2 * (2 * p * x - x * x) if x < p else camber / (1 - p) ** 2 * ((1 - 2 * p) + 2 * p * x - x * x)
        upper.append((x, y + t))
        lower.append((x, y - t))
    a = math.radians(twist)
    points = []
    for x, y in upper[::-1] + lower[1:]:
        u, v = (x - 0.42) * chord, y * chord - camber * chord * 0.6
        points.append((u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)))
    return points


def profile(root, height, *shape):
    """the section as a closed sketch profile: a spline, and an arc that rounds the trailing edge"""
    point = adsk.core.Point3D.create
    plane = root.constructionPlanes.createInput()
    plane.setByOffset(root.xYConstructionPlane, adsk.core.ValueInput.createByReal(height * CM))
    sketch = root.sketches.add(root.constructionPlanes.add(plane))
    points = section(*shape)
    through = adsk.core.ObjectCollection.create()
    for x, y in points:
        through.add(point(x * CM, y * CM, 0))
    spline = sketch.sketchCurves.sketchFittedSplines.add(through)
    start, end = spline.startSketchPoint, spline.endSketchPoint
    (ax, ay), (bx, by) = ((q.geometry.x, q.geometry.y) for q in (start, end))
    mx, my = (ax + bx) / 2, (ay + by) / 2
    radius = math.dist((ax, ay), (bx, by)) / 2
    dx, dy = mx - points[1][0] * CM, my - points[1][1] * CM
    length = math.hypot(dx, dy)
    sketch.sketchCurves.sketchArcs.addByThreePoints(start, point(mx + dx / length * radius, my + dy / length * radius, 0), end)
    return sketch.profiles.item(0)


def run(context):
    app = adsk.core.Application.get()
    app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
    design = adsk.fusion.Design.cast(app.activeProduct)
    design.designType = adsk.fusion.DesignTypes.ParametricDesignType
    root = design.rootComponent
    point, real = adsk.core.Point3D.create, adsk.core.ValueInput.createByReal
    operations = adsk.fusion.FeatureOperations

    loft = root.features.loftFeatures.createInput(operations.NewBodyFeatureOperation)
    for s in SECTIONS:
        loft.loftSections.add(profile(root, *s))
    root.features.loftFeatures.add(loft)

    sketch = root.sketches.add(root.xYConstructionPlane)
    sketch.sketchCurves.sketchLines.addTwoPointRectangle(point(-3.4, -2.4, 0), point(3.4, 2.4, 0))
    platform = adsk.core.ObjectCollection.create()
    for p in sketch.profiles:
        platform.add(p)
    extrude = root.features.extrudeFeatures.createInput(platform, operations.JoinFeatureOperation)
    extrude.setDistanceExtent(False, real(-2.0))
    root.features.extrudeFeatures.add(extrude)

    # the edges between the blade and the top of the platform
    edges = adsk.core.ObjectCollection.create()
    plane = adsk.core.SurfaceTypes.PlaneSurfaceType
    for e in root.bRepBodies.item(0).edges:
        box = e.boundingBox
        on_top = abs(box.minPoint.z) < 1e-4 and abs(box.maxPoint.z) < 1e-4
        if on_top and any(f.geometry.surfaceType != plane for f in e.faces):
            edges.add(e)
    fillet = root.features.filletFeatures.createInput()
    fillet.edgeSetInputs.addConstantRadiusEdgeSet(edges, real(0.4), True)
    root.features.filletFeatures.add(fillet)
    app.activeViewport.fit()
