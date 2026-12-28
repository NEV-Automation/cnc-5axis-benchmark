# SPDX-License-Identifier: GPL-2.0-or-later
"""Autodesk Fusion script: the finishing toolpath of programs/turbine_blade.nc on the blade of turbine_blade_model.py.

Needs the blade as the active document, a 6 mm ball end mill that reaches 60 mm below a slim holder as the first tool of
the document's tool library, and in POST the path of Fusion's own Fanuc post processor (fanuc.cps)."""
import os
import time

import adsk.cam
import adsk.core
import adsk.fusion

POST = ""
OUTPUT = os.path.expanduser("~")
BLADE, AROUND = [3], [0, 1, 2, 10]  # face numbers of the body: floor and wall surfaces of the operation
PARAMETERS = {
    "multiAxisFinishingType": "'wall'",
    "cuttingMode": "'morph'",
    "stepdown": "0.5 mm",
    "direction": "'climb'",
    "spiral": "true",
    "tolerance": "0.01 mm",
    "tool_feedCutting": "3000 mm/min",
    "tool_spindleSpeed": "18000 rpm",
    "highFeedrateMode": "'always'",
    "highFeedrate": "42000 mm/min",
    "group_axislimits": "true",
    "toolAxisLimitReferenceZ": "'setup'",
    "minimumTilt5Axis": "0 deg",
    "maximumTilt5Axis": "50 deg",
}


def run(context):
    app = adsk.core.Application.get()
    app.userInterface.workspaces.itemById("CAMEnvironment").activate()
    adsk.doEvents()
    products = app.activeDocument.products
    cam = adsk.cam.CAM.cast(products.itemByProductType("CAMProductType"))
    body = adsk.fusion.Design.cast(products.itemByProductType("DesignProductType")).rootComponent.bRepBodies.item(0)

    if cam.setups.count == 0:
        new = cam.setups.createInput(adsk.cam.OperationTypes.MillingOperation)
        new.models = [body]
        cam.setups.add(new)
    setup = cam.setups.item(0)

    new = setup.operations.createInput("multiaxis_finishing")
    new.tool = cam.documentToolLibrary.item(0)
    new.displayName = "TURBINE_BLADE_FINISH"
    operation = setup.operations.add(new)
    for name, numbers in (("floorSurfaces", BLADE), ("wallSurfaces", AROUND)):
        operation.parameters.itemByName(name).value.value = [body.faces.item(i) for i in numbers]
    for name, value in PARAMETERS.items():
        operation.parameters.itemByName(name).expression = value

    made = cam.generateToolpath(operation)
    while not made.isGenerationCompleted:
        adsk.doEvents()
        time.sleep(0.2)

    chosen = adsk.core.ObjectCollection.create()
    chosen.add(operation)
    post = adsk.cam.PostProcessInput.create("1005", POST, OUTPUT, adsk.cam.PostOutputUnitOptions.DocumentUnitsOutput)
    post.isOpenInEditor = False
    cam.postProcess(chosen, post)
