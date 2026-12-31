"""Experimental Maya Python API 2.0 adapter. Run in a Maya Python tab.
Reads the current selection only. Never calls setWeights or changes selection.
"""
from skin_audit import audit

def _read():
    from maya.api import OpenMaya as om
    from maya.api import OpenMayaAnim as oma
    import maya.cmds as cmds
    selection = om.MGlobal.getActiveSelectionList()
    if selection.length() != 1:
        raise ValueError('Select vertices on exactly one non-instanced mesh')
    path, component = selection.getComponent(0)
    if (component.isNull() or not component.hasFn(om.MFn.kMeshVertComponent)
            or not path.hasFn(om.MFn.kMesh) or path.isInstanced()):
        raise ValueError('Choose polygon vertices on one non-instanced shape')
    indices = om.MFnSingleIndexedComponent(component)
    ids = (list(range(om.MFnMesh(path).numVertices)) if indices.isComplete
           else list(indices.getElements()))
    if not ids:
        raise ValueError('Empty vertex selection')
    history = cmds.listHistory(path.fullPathName(), pruneDagObjects=True) or []
    clusters = cmds.ls(history, type='skinCluster') if history else []
    if not clusters or len(clusters) != 1:
        raise ValueError('Expected one skinCluster in shape history')
    node = om.MSelectionList()
    node.add(clusters[0])
    skin = oma.MFnSkinCluster(node.getDependNode(0))
    bones = [d.fullPathName() for d in skin.influenceObjects()]
    if not bones or len(set(bones)) != len(bones):
        raise ValueError('Missing or ambiguous influences')
    values, count = skin.getWeights(path, component)
    return bones, split_rows(ids, bones, values, count)

def split_rows(ids, bones, values, count):
    """Physical influence order, component-major, full DAG paths."""
    if not count or count != len(bones) or len(values) != len(ids)*count:
        raise ValueError('Unexpected weight dimensions')
    return [{'id':int(i), 'weights':{bone:values[k*count+j] for j,bone
            in enumerate(bones) if values[k*count+j] != 0}} for k,i in enumerate(ids)]

def list_influences():
    """Return complete DAG paths. Pick the permitted subset manually."""
    return _read()[0]

def review(region, allowed, limit=4, epsilon=1e-5):
    bones, vertices = _read()
    if not isinstance(allowed, (list,tuple)) or not allowed:
        raise ValueError('Pass an explicit list of paths for the selected region')
    unknown = set(allowed) - set(bones)
    if unknown:
        raise ValueError('Check spelling and namespaces: ' + str(sorted(unknown)))
    data = dict(region=region, allowed=list(allowed), vertices=vertices,
                max_influences=limit, epsilon=epsilon)
    report = audit(data)
    print('Checked:',report['checked'],' Review:',report['flagged'])
    for vertex, row in zip(sorted(vertices,key=lambda v:v['id']), report['rows']):
        if row['codes']:
            print('vtx[%d]' % row['id'],row['codes'],vertex['weights'])
    return report
