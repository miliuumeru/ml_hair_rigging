# Auther: 'huan-huan.chen@ubisoft.com'
# Date: 2022-9-16
# Description: Used for creating hair system in MAYA.

import maya.cmds as cmds
import maya.mel as mm
from math import pow, sqrt

global grp_hairSys
global grp_follicle
global grp_outputCrv
global grp_Ik
global grp_jnts
grp_hairSys = []
grp_follicle = []
grp_outputCrv = []
grp_Ik = []
grp_jnts = []

####################################################################################
def mlCreateLocator(*args):
    mm.eval('ConvertSelectionToVertices')
    body_pointList = []
    body_pointList = cmds.ls(sl=1, fl=1)
    bodyTop = [0, 0, 0]
    for vtx in body_pointList:
        bodyVtxPos = cmds.xform(vtx, q=1, ws=1, t=1)
        if bodyTop[1] <= bodyVtxPos[1]:
            bodyTop = bodyVtxPos
    cmds.CreateLocator()
    cmds.rename('loc_headTop')
    cmds.setAttr('loc_headTop.overrideEnabled', 1)
    cmds.setAttr('loc_headTop.overrideColor', 14)
    cmds.xform('loc_headTop', ws=1, t=(bodyTop[0], bodyTop[1], bodyTop[2]))


####################################################################################
def mlCreateCrv(*args):
    selorin = cmds.listRelatives(ad=1, f=1, type='mesh')
    selobj = []
    lastA = cmds.listRelatives(selorin[0], f=1, p=1)[0]
    selobj.append(lastA)
    for obj in selorin:
        newA = cmds.listRelatives(obj, f=1, p=1)[0]
        if newA != lastA:
            selobj.append(newA)
        lastA = newA

    amount = float(0)
    cmds.progressWindow(title='yee', progress=amount, status='creating: 0%', isInterruptable=True)
    hairError = []
    outputCrvs = []

    def mlcreate(hair, hairName):
        
        # find start edgeloop
        cmds.select(hair, r=1)
        mm.eval('polySelectConstraint -mode 3 -type 0x8000 -where 1')
        hairEdges = cmds.ls(sl=1, fl=1)
        mm.eval('polySelectConstraint -disable')
        if hairEdges == []:
            hairError.append(hair)
        else:
            edgeLsa = []
            edgeLsb = []
            cmds.select(hairEdges[0])
            mm.eval('polySelectSp -loop')
            edgeLsa = cmds.ls(sl=1, fl=1)
            for hairEdge in hairEdges:
                if hairEdge not in edgeLsa:
                    edgeLsb.append(hairEdge)
            if edgeLsa == [] or edgeLsb == []:
                hairError.append(hair)
            else:
                cmds.select(edgeLsa[0])
                mm.eval('ConvertSelectionToVertices')
                vtxA = cmds.ls(sl=1)[0]
                cmds.select(edgeLsb[0])
                mm.eval('ConvertSelectionToVertices')
                vtxB = cmds.ls(sl=1)[0]

                if cmds.objExists('loc_headTop'): 
                    posssH = cmds.xform('loc_headTop', q=1, ws=1, t=1)
                else:
                    posssH = [1, 0, 0]
                posssA = cmds.xform(vtxA, q=1, ws=1, t=1)
                posssB = cmds.xform(vtxB, q=1, ws=1, t=1)
                disttt_HA = sqrt(pow(posssH[0] - posssA[0], 2) + pow(posssH[1] - posssA[1], 2) + pow(posssH[2] - posssA[2], 2))
                disttt_HB = sqrt(pow(posssH[0] - posssB[0], 2) + pow(posssH[1] - posssB[1], 2) + pow(posssH[2] - posssB[2], 2))
                if disttt_HA < disttt_HB:
                    selEdgeOrin = edgeLsa
                    selEdgeFin = edgeLsb
                else:
                    selEdgeOrin = edgeLsb
                    selEdgeFin = edgeLsa
                mm.eval('ConvertSelectionToEdges')

                # judge direction
                cmds.select(selEdgeOrin, r=1)
                cmds.pickWalk(d='right', type='edgeloop')
                cmds.pickWalk(d='right', type='edgeloop')
                cmds.pickWalk(d='left', type='edgeloop')
                if cmds.ls(sl=1, fl=1) == selEdgeOrin:
                    dirct = 'right'
                else:
                    dirct = 'left'
                    cmds.pickWalk(d='left', type='edgeloop')
                    cmds.pickWalk(d='right', type='edgeloop')

                # create cluster
                clusterList = []
                for i in range(100):
                    selEdge = cmds.ls(sl=1, fl=1)
                    cmds.CreateCluster()
                    selClu = cmds.ls(sl=1)[0]
                    selClu = cmds.rename(selClu, '{}_{}'.format(hair, i))
                    clusterList.append(selClu)
                    cmds.pickWalk(d=dirct, type='edgeloop')
                    if selEdge[0] in selEdgeFin:
                        break
                cmds.group(clusterList, n='grp_cluster')

                # create curves
                cmds.select(cl=1)
                for cluster in clusterList:
                    cmds.select(cluster, add=1)
                cmd = 'cmds.curve(d=3, p=['
                mlclusters = cmds.ls(sl=1)
                for mlcluster in mlclusters:
                    pos = cmds.xform(mlcluster, q=1, ws=1, piv=1)[0:3]
                    cmd += str(pos) + ','
                cmd += '])'
                eval(cmd)
                cmds.rename(str(hairName) + '_Driver')
                outputCrvs.append(str(hairName) + '_Driver')
                sel_d = cmds.ls(sl=1)
                cmds.setAttr(sel_d[0] + '.overrideEnabled', 1)
                cmds.setAttr(sel_d[0] + '.overrideColor', 20)
                cmds.delete('grp_cluster')
                cmds.setAttr(hair + '.visibility', 0)
        return hairError

    for hair in selobj:
        if cmds.progressWindow(query=True, isCancelled=True):
            break
        if cmds.progressWindow(query=True, progress=True) >= 100:
            break
        hairName = hair.split('|')[-1]
        hairError = mlcreate(hair, hairName)
        amount += 100.0 / float(len(selobj))
        amount = round(amount, 1)
        print(amount)
        cmds.progressWindow(edit=True, progress=amount, status=('creating: ' + str(amount) + '%'))
        cmds.pause(seconds=1)
    cmds.progressWindow(endProgress=1)

    # log
    if hairError != []:
        cmds.confirmDialog(title='error',
                           message='Please check topology:\n%s' % '\n'.join(hairError),
                           button='Yes', defaultButton='Yes', dismissString='No')
        cmds.select(hairError, r=1)
    print (outputCrvs, hairError)
    return outputCrvs, hairError

####################################################################################
def mlExtractCurve(*args):
    selobj = cmds.ls(sl=1)[0]
    selobj = selobj.split('.e')[-2]
    name = selobj.split('|')[-1]
    cmds.CreateCurveFromPoly()
    crv = cmds.rename('%s_Driver' % name)
    cmds.setAttr(crv + '.overrideEnabled', 1)
    cmds.setAttr(crv + '.overrideColor', 20)

    pointNum = cmds.getAttr(crv + '.controlPoints', size=1)
    firstP = crv + '.cv[0]'
    lastP = crv + '.cv[%s]' % str(pointNum)
    print(firstP, lastP)

    if cmds.objExists('loc_headTop'): 
        posssH = cmds.xform('loc_headTop', q=1, ws=1, t=1)
    else:
        posssH = [0, 1, 0]
    posssA = cmds.xform(firstP, q=1, ws=1, t=1)
    posssB = cmds.xform(lastP, q=1, ws=1, t=1)
    disttt_HA = sqrt(pow(posssH[0] - posssA[0], 2) + pow(posssH[1] - posssA[1], 2) + pow(posssH[2] - posssA[2], 2))
    disttt_HB = sqrt(pow(posssH[0] - posssB[0], 2) + pow(posssH[1] - posssB[1], 2) + pow(posssH[2] - posssB[2], 2))
    print(disttt_HA, disttt_HB)
    if disttt_HA > disttt_HB:
        cmds.reverseCurve(crv, ch=1, rpo=1)
    cmds.setAttr(selobj + '.visibility', 0)


####################################################################################
# FK
def mlCreateFk(*args):   
    driver_list = cmds.ls(sl=1)
    for driver_crv in driver_list:

        # duplicate and rename
        hairName = driver_crv.split('_')[0]
        dupJoint = cmds.duplicate(hairName+'_Joint0')[0]
        dupJointb = cmds.rename(dupJoint, hairName+'_FkJoint0')
        cmds.parent(dupJointb, w=1)
        
        # delete unnessacery ik effectors
        ikEffector = cmds.listRelatives('pSphere1_FkJoint0', ad=1, type='ikEffector', f=1)
        cmds.delete(ikEffector)

        # rename all descendent joints
        FkJoints = cmds.listRelatives(dupJointb, ad=1, type='joint', f=1)
        for FkJoint in FkJoints:  
            jntName = FkJoint.split('|') [-1]             
            renameJoint = cmds.rename(FkJoint, jntName.replace('_Joint', '_FkJoint'))
        
        fkchain = cmds.ls(hairName+'_FkJoint*')

        # create controls
        for FkJiont in fkchain:
            FkName = FkJiont.split('|')[-1]
            jointIndex = int(FkName.split('_FkJoint')[-1])
            # create control dependency
            control = cmds.circle(ch=1, n=FkName + '_ctl', o=1, nr=(0, 1, 0), r=1)[0]
            cmds.setAttr(control + '.overrideEnabled', 1)
            cmds.setAttr(control + '.overrideColor', 21)
            zeroGrp = cmds.createNode('transform', n=FkName + '_zero')
            offsetGrp = cmds.createNode('transform', n=FkName + '_offset', p=zeroGrp)
            cmds.group(control, p=offsetGrp)
            driverGrp = cmds.listRelatives(control, p=1)[0]
            cmds.rename(driverGrp, FkName + '_driver')

            # match position and rotation
            cmds.matchTransform(zeroGrp, FkName.replace('_Joint', '_FkJoint'), position=1, rotation=1)

            # chain
            if jointIndex != 0:
                cmds.group(zeroGrp, p=hairName+'_FkJoint'+str(jointIndex-1)+'_ctl')
                outputGrp = cmds.listRelatives(zeroGrp, p=1)
                print(outputGrp)
                cmds.rename(outputGrp, hairName+'_FkJoint'+str(jointIndex-1)+'_output')

            # constrain
            cmds.parentConstraint(FkName+'_ctl', FkName, weight=1)


            

####################################################################################
# create joints
def mlCreateJnt(*args):
    selCrv = cmds.listRelatives(ad=1, type='nurbsCurve')
    selCrv = cmds.listRelatives(selCrv, p=1)
    crvNum = len(selCrv)
    jntNum = int(cmds.intField('intFieldCon1', q=1, v=1))
    global grp_jnts
    grp_jnts = []

    # incase CBdeleteConnection dont work
    cmds.select(cl=1)
    mm.eval('channelBoxCommand -break;')

    for i in range(crvNum):
        hairName = ''
        hairName = selCrv[i].split('_Driver')[0]
        crvName = hairName + '_Driver'
        cmds.rename(selCrv[i], crvName)
        cmds.rebuildCurve(crvName, ch=1, rpo=1, rt=0, end=1, kr=0, kcp=0, kep=1, kt=0, s=int(jntNum), d=3, tol=0.01)
        
        for k in range(jntNum + 1):
            perP = 1 / jntNum
            cmds.select(cl=1)
            moJoint = cmds.joint(p=(0, 0, 0), n=crvName.split('_Driver')[0] + '_Joint' + str(k))

            crvMotionPath = cmds.pathAnimation(moJoint, c=crvName)
            
            # Dont know what use
            # inputUValue = cmds.listConnections(crvMotionPath + '.uValue', s=1, d=0)
            # cmds.delete(inputUValue)

            jntOffset = float(k) / jntNum
            cmds.setAttr(crvMotionPath + '.uValue', jntOffset)
            cmds.select(moJoint, r=1)

            for attr in ['tx', 'ty', 'tz', 'rx', 'ry', 'rz']:
                jntTemp = hairName + '_Joint' + str(k) + '.' + attr
                mm.eval('CBdeleteConnection ' + str(jntTemp))
            cmds.DeleteMotionPaths()
            cmds.makeIdentity(a=1, t=0, r=1, s=0, n=0)

        for m in range(jntNum):
            cmds.select(hairName + '_Joint' + str(m + 1), hairName + '_Joint' + str(m), r=1)
            cmds.parent()
        grp_jnts.append(hairName + '_Joint0')

        # Joint orient
        cmds.joint(hairName + '_Joint0', e=1, oj='xyz', secondaryAxisOrient='yup', ch=1, zso=1)
                
    clName = cmds.textFieldGrp('collectionName', q=1, tx=1)

    if clName != '':
        pass
    else:
        clName = 'grp'
    if cmds.objExists('%s_jnt' % clName) == True:
        cmds.select(grp_jnts, '%s_jnt' % clName, r=1)
        try:
            cmds.parent()
        except:
            pass
    else:
        cmds.group(grp_jnts, n='%s_jnt' % clName)
    # cmds.setAttr('%s_jnt.visibility' % clName, 0)
    cmds.select(selCrv)




####################################################################################
# create joints auto
def mlCreateJntAuto(*args):
    grp_jnts = []
    selCrv = cmds.listRelatives(ad=1, type='nurbsCurve')
    selCrv = cmds.listRelatives(selCrv, p=1)
    for crv in selCrv:
        crvShape = cmds.listRelatives(crv, s=1)[0]
        hairName = crv.split('_Driver')[0]
        maxU = cmds.getAttr('%s.maxValue' % crvShape)
        arcL = cmds.arcLengthDimension('%s.u[%s]' % (crvShape, maxU))
        length = cmds.getAttr('%s.arcLength' % arcL)
        cmds.delete(cmds.listRelatives(arcL, p=1))
        ratio = cmds.xform('loc_headTop', q=1, ws=1, t=1)[1] / 170
        length /= ratio
        if length <= 25:
            jntNum = int(length / 3)
        if length > 25 and length <= 70:
            jntNum = int(length / 4.5)
        if length > 70:
            jntNum = int(length / 7)

        cmds.rebuildCurve(crv, ch=1, rpo=1, rt=0, end=1, kr=0, kcp=0, kep=1, kt=0, s=jntNum, d=3, tol=0.01)
        for i in range(jntNum + 1):
            pos = cmds.xform(str(crv) + '.ep[' + str(i) + ']', q=1, ws=1, t=1)
            cmds.joint(p=(pos[0], pos[1], pos[2]))
            cmds.rename(hairName + '_Joint' + str(i))
            grp_jnts.append(hairName + '_Joint0')

    clName = cmds.textFieldGrp('collectionName', q=1, tx=1)
    if clName != '':
        pass
    else:
        clName = 'grp'
    if cmds.objExists('%s_jnt' % clName) == True:
        cmds.select(grp_jnts, '%s_jnt' % clName, r=1)
        try:
            cmds.parent()
        except:
            pass
    else:
        cmds.group(grp_jnts, n='%s_jnt' % clName)
    cmds.setAttr('%s_jnt.visibility' % clName, 0)
    cmds.select(selCrv)


####################################################################################
# create hair system
def mlCreateDyCrv(*args):
    hairSystems = []
    hairSystems = cmds.ls(type='hairSystem')

    if (cmds.window('hairSystemsWin', exists=1) == True):
        cmds.deleteUI('hairSystemsWin')

    cmds.window('hairSystemsWin', t='choose system', s=0, w=300, h=100)
    cmds.columnLayout(adj=1)
    cmds.textScrollList('hairSystemsScroll', h=100, w=300)
    cmds.textScrollList('hairSystemsScroll', e=1, ra=1)

    for eachSys in hairSystems:
        eachSys = eachSys.split('Shape')[0]
        cmds.textScrollList('hairSystemsScroll', e=1, append=eachSys)

    cmds.button(label='use selected hair system', command=mlAssignExistingSys)
    cmds.textFieldGrp('dynamicName', label='name', w=100)
    cmds.button(label='create new hair system', command=mlAssignNewSys)

    cmds.showWindow('hairSystemsWin')

####################################################################################
# clean
def mlClean(*args):
    log = {}
    clName = cmds.textFieldGrp('collectionName', q=1, tx=1)
    if clName != '':
        pass
    else:
        clName = 'grp'

    if cmds.objExists('%s_ik' % clName) == True:
        cmds.select(grp_Ik, r=1)
        cmds.select('%s_ik' % clName, add=1)
        try:
            cmds.parent()
        except:
            pass
    else:
        cmds.group(grp_Ik, n='%s_ik' % clName)
    cmds.setAttr('%s_ik.visibility' % clName, 0)

    if cmds.objExists('%s_follicle' % clName) == True:
        cmds.select(grp_follicle, r=1)
        cmds.select('%s_follicle' % clName, add=1)
        try:
            cmds.parent()
        except:
            pass
    else:
        cmds.group(grp_follicle, n='%s_follicle' % clName)
        cmds.parent(w=1)
    cmds.setAttr('%s_follicle.visibility' % clName, 0)

    if cmds.objExists('%s_outputCrv' % clName) == True:
        cmds.select(grp_outputCrv, r=1)
        cmds.select('%s_outputCrv' % clName, add=1)
        try:
            cmds.parent()
        except:
            pass
    else:
        cmds.group(grp_outputCrv, n='%s_outputCrv' % clName)
        cmds.parent(w=1)
    return log


####################################################################################
def mlAssignExistingSys(*args):
    global grp_hairSys
    global grp_follicle
    global grp_outputCrv
    global grp_Ik
    grp_hairSys = []
    grp_follicle = []
    grp_outputCrv = []
    grp_Ik = []
    grp_delete = []
    sysName = ''
    sysName = cmds.textScrollList('hairSystemsScroll', q=1, si=1)[0]
    selCrv = cmds.ls(sl=1)
    mm.eval('makeCurvesDynamic 2 { "1", "0", "1", "1", "0"}')
    # rename
    for i in range(len(selCrv)):
        hairName = selCrv[i].split('_Driver')[0]
        cmds.select(selCrv[i], r=1)
        cmds.pickWalk(d='up')
        cmds.rename(hairName + '_follicle')
        cmds.select(selCrv[i], r=1)
        mm.eval('convertHairSelection "follicles"')
        cmds.pickWalk(d='down')
        outCrv = cmds.listConnections(str(cmds.ls(sl=1)[0]) + '.outCurve')
        cmds.select(outCrv, r=1)
        outCrv = cmds.rename(hairName + '_Output')
        grp_outputCrv.append(outCrv)
        grp_follicle.append(hairName + '_follicle')
        jntttttta = hairName + '_Joint0'
        cmds.select(jntttttta, hi=1, r=1)
        jnttttttb = cmds.ls(sl=1, type='joint')[-1]
        cmds.select(jntttttta, jnttttttb, outCrv, r=1)
        cmds.ikHandle(outCrv, sol='ikSplineSolver', ccv=False)
        cmds.rename(hairName + '_ikHnd')
        grp_Ik.append(hairName + '_ikHnd')
        cmds.select(hairName + '_follicleShape')
        mm.eval('assignHairSystem "' + str(sysName) + '"')
    # setting
    cmds.select(sysName)
    mm.eval('''convertHairSelection "follicles"''')
    follicles = cmds.ls(sl=1)
    for follicle in follicles:
        cmds.setAttr(follicle + 'Shape.restPose', 1)
        cmds.setAttr(follicle + 'Shape.pointLock', 1)
    cmds.deleteUI('hairSystemsWin')
    log = mlClean()
    cmds.delete('hairSystem1')
    if cmds.objExists('hairSystem1Follicles') == True:
        cmds.delete('hairSystem1Follicles')
    if cmds.objExists('hairSystem1OutputCurves') == True:
        cmds.delete('hairSystem1OutputCurves')
    cmds.delete(str(sysName) + 'Follicles')
    cmds.delete(str(sysName) + 'OutputCurves')
    print(log)


####################################################################################
def mlAssignNewSys(*args):
    global grp_hairSys
    global grp_follicle
    global grp_outputCrv
    global grp_Ik
    grp_hairSys = []
    grp_follicle = []
    grp_outputCrv = []
    grp_Ik = []
    sysName = ''
    if (cmds.window('hairSystemsWin', exists=1) == False):
        sysName = 'hair_sys'
    else:
        if (len(cmds.textFieldGrp('dynamicName', q=1, tx=1)) == 0):
            cmds.confirmDialog(title='error',
                               message='Please name',
                               button='Yes', defaultButton='Yes', dismissString='No')
        else:
            sysName = cmds.textFieldGrp('dynamicName', q=1, tx=1) + '_sys'
        cmds.deleteUI('hairSystemsWin')
    if sysName != '':
        selCrv = cmds.listRelatives(ad=1, type='nurbsCurve')
        selCrv = cmds.listRelatives(selCrv, p=1)
        mm.eval('makeCurvesDynamic 2 { "1", "0", "1", "1", "0"}')
        mm.eval('convertHairSelection "hairSystems"')
        cmds.rename(cmds.listRelatives(p=1), sysName)

        for i in range(len(selCrv)):
            hairName = selCrv[i].split('_Driver')[0]
            cmds.select(selCrv[i], r=1)
            cmds.pickWalk(d='up')
            cmds.rename(hairName + '_follicle')
            grp_follicle.append(hairName + '_follicle')
            cmds.select(selCrv[i], r=1)
            mm.eval('convertHairSelection "follicles"')
            cmds.pickWalk(d='down')
            outCrva = cmds.listConnections(str(cmds.ls(sl=1)[0]) + '.outCurve')
            cmds.select(outCrva, r=1)
            outCrv = cmds.rename(hairName + '_Output')
            grp_outputCrv.append(outCrv)
            jntttttta = hairName + '_Joint0'
            cmds.select(jntttttta, hi=1, r=1)
            jnttttttb = cmds.ls(sl=1, type='joint')[-1]
            cmds.select(jntttttta, jnttttttb,  r=1)
            cmds.select(outCrv, add=1)
            cmds.ikHandle(outCrv, sol='ikSplineSolver', ccv=False)
            cmds.rename(hairName + '_ikHnd')
            grp_Ik.append(hairName + '_ikHnd')

        # setting
        cmds.select(sysName)
        mm.eval('''convertHairSelection "follicles"''')
        follicles = cmds.ls(sl=1)
        for follicle in follicles:
            cmds.setAttr(follicle + 'Shape.restPose', 1)
            cmds.setAttr(follicle + 'Shape.pointLock', 1)
        grp_hairSys.append(sysName)
        log = mlClean()

        clName = cmds.textFieldGrp('collectionName', q=1, tx=1)
        if clName != '':
            pass
        else:
            clName = 'grp'
        if cmds.objExists('%s_hairSys' % clName) == True:
            cmds.select(grp_hairSys, r=1)
            cmds.select('%s_hairSys' % clName, add=1)
            cmds.parent()
        else:
            cmds.group(grp_hairSys, n='%s_hairSys' % clName)
        if cmds.objExists('hairSystem1Follicles') == True:
            cmds.delete('hairSystem1Follicles')
        if cmds.objExists('hairSystem1OutputCurves') == True:
            cmds.delete('hairSystem1OutputCurves')
        print(log)

####################################################################################
def mlCreateSkin(*args):
    max_influence = int(cmds.intField('intFieldCon2', q=1, v=1))
    drop_off = int(cmds.intField('intFieldCon3', q=1, v=1))
    selorin = cmds.listRelatives(ad=1, f=1, type='mesh')
    selobj = []
    lastA = cmds.listRelatives(selorin[0], f=1, p=1)[0]
    selobj.append(lastA)
    for obj in selorin:
        newA = cmds.listRelatives(obj, f=1, p=1)[0]
        if newA != lastA:
            selobj.append(newA)
        lastA = newA

    for eachHair in selobj:
        hairName = eachHair.split('|')[-1]
        if cmds.objExists(hairName + '_Joint0') == 1:
            cmds.select(hairName + '_Joint0', eachHair)
            cmds.skinCluster(bindMethod=0, maximumInfluences=max_influence, normalizeWeights=1, weightDistribution=0, omi=True, dr=drop_off, rui=True)
        else:
            pass
                
           
####################################################################################
def mlConstraint(*args):
    selCrv = cmds.listRelatives(ad=1, type='nurbsCurve')
    selCrv = cmds.listRelatives(selCrv, p=1)
    for crv in selCrv:
        cmds.select('%s.cv[0:2]' % crv, add=1)


####################################################################################
def mlQuickHair(*args):
    global selGrp
    selorin = cmds.listRelatives(ad=1, f=1, type='mesh')
    selobj = []
    lastA = cmds.listRelatives(selorin[0], f=1, p=1)[0]
    selobj.append(lastA)
    for obj in selorin:
        newA = cmds.listRelatives(obj, f=1, p=1)[0]
        if newA != lastA:
            selobj.append(newA)
        lastA = newA

    cmds.select(selobj)
    selCrvs, errorObjs = mlCreateCrv()
    if selCrvs != []:
        cmds.select(selCrvs)
        mlCreateJnt()
        cmds.select(selCrvs)
        mlAssignNewSys()
        cmds.select(selobj)
        mlCreateSkin()
        for selObj in selobj:
            cmds.setAttr('%s.visibility' % selObj, 1)

        matName = cmds.shadingNode('lambert', name='checkright', asShader=1)
        shaderName = cmds.sets(name='checkrightShader', renderable=1, noSurfaceShader=1, empty=1)
        cmds.connectAttr('%s.outColor' % matName, '%s.surfaceShader' % shaderName, f=1)
        cmds.setAttr('%s.color' % matName, 0.28, 0.61, 0.28, type='double3')
        cmds.select(selGrp, r=1)
        cmds.sets(e=1, forceElement=shaderName)

        matName = cmds.shadingNode('lambert', name='checkwrong', asShader=1)
        shaderName = cmds.sets(name='checkwrongShader', renderable=1, noSurfaceShader=1, empty=1)
        cmds.connectAttr('%s.outColor' % matName, '%s.surfaceShader' % shaderName, f=1)
        cmds.setAttr('%s.color' % matName, 0.61, 0.09, 0.09, type='double3')
        cmds.select(errorObjs, r=1)
        cmds.sets(e=1, forceElement=shaderName)

####################################################################################
def mlResetTest(*args):
    mm.eval('playButtonStart')
    cmds.delete('grp_jnt', 'nucleus1', 'grp_ik', 'grp_follicle', 'grp_outputCrv', 'grp_hairSys')
    cmds.delete('checkright', 'checkwrong')
    global selGrp
    cmds.select(selGrp)
    cmds.sets(e=1, forceElement='initialShadingGroup')

####################################################################################
def mlShowWindow(*args):
    name = "mlHairSysUI"
    if cmds.window(name, query=1, exists=1):
        cmds.deleteUI(name)
    cmds.window(name, width=300, height=400, s=False)

    column1 = cmds.columnLayout(bgc=(0.2, 0.2, 0.2))
    
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(100, 200), height=25, p=column1)
    cmds.text('select model(body)')
    cmds.button(label='>create locator<', bgc=(0, 1, 0), command=mlCreateLocator, width=200)
    cmds.text(l='-----------------------------------------------------------------------------', p=column1)

    row2 = cmds.rowLayout(numberOfColumns=2, columnWidth2=(100, 200), p=column1)
    column4 = cmds.columnLayout(p=row2, w=100)
    column5 = cmds.columnLayout(p=row2, w=200)
    cmds.text('select models(hairs)', p=column4)
    cmds.setParent(column5)
    cmds.button(label='>create curves<', bgc=(1, 0.5, 0.5), command=mlCreateCrv, width=200)
    cmds.button(label='>extract curve<', bgc=(0.1, 0.1, 0.1), command=mlExtractCurve, width=100)
    cmds.text(l='-----------------------------------------------------------------------------', p=column1)

    row1 = cmds.rowLayout(numberOfColumns=2, columnWidth2=(100, 200), p=column1)
    column2 = cmds.columnLayout(p=row1, w=100)
    column3 = cmds.columnLayout(p=row1, w=200)
    cmds.text('select curves(drivers)', p=column2)
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(40, 65), p=column3)
    cmds.intField('intFieldCon1', value=6)
    cmds.text('joint number')
    cmds.textFieldGrp('collectionName', label='collection name', w=200, p=column3)
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(100, 100), p=column3)
    cmds.button(label='>create joint<', bgc=(0, 0.7, 1), command=mlCreateJnt, width=100)
    cmds.button(label='>auto match<', bgc=(0, 0.7, 1), command=mlCreateJntAuto, width=100)
    cmds.text(l='-----------------------------------------------------------------------------', p=column1)

    row3 = cmds.rowLayout(numberOfColumns=2, columnWidth2=(100, 200), p=column1)
    column6 = cmds.columnLayout(p=row3, w=100)
    column7 = cmds.columnLayout(p=row3, w=200)
    cmds.checkBox('checkbox1', l='create Fk', v=0, changeCommand=mlCreateFk)
    cmds.text('select curves(drivers)', p=column6)
    cmds.setParent(column7)
    cmds.button(label='>create hair system<', bgc=(0.5, 0.5, 0.8), command=mlCreateDyCrv, width=200)
    cmds.text(l='-----------------------------------------------------------------------------', p=column1)

    row5 = cmds.rowLayout(numberOfColumns=2, columnWidth2=(100, 200), p=column1)
    cmds.text(' ')
    cmds.button(label='>create FK control<', bgc=(0.5, 0.5, 0.5), command=mlCreateFk, width=200)
    cmds.text(l='-----------------------------------------------------------------------------', p=column1)

    row4 = cmds.rowLayout(numberOfColumns=2, columnWidth2=(100, 200), p=column1)
    column8 = cmds.columnLayout(p=row4, w=100)
    column9 = cmds.columnLayout(p=row4, w=200)
    cmds.text('select models(hairs)', p=column8)
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(40, 65), p=column9)
    cmds.intField('intFieldCon2', value=5)
    cmds.text('max influence')
    cmds.rowLayout(numberOfColumns=2, columnWidth2=(40, 65), p=column9)
    cmds.intField('intFieldCon3', value=8)
    cmds.text('drop off (0-10)')
    cmds.button(label='>auto bind skin<', bgc=(1, 0.5, 0.1), command=mlCreateSkin, width=200, p=column9)

    cmds.text(l='-----------------------------------------------------------------------------', p=column1)
    cmds.setParent(column1)
    cmds.button(label='>constraint<', width=300, height=25, command=mlConstraint)
    cmds.button(label='>clean<', width=300, height=25, command=mlClean)

    cmds.text(l='\n\n=======================================', p=column1)
    cmds.button(label='>quick hair<', bgc=(0.15, 0.15, 0.15), width=300, height=25, command=mlQuickHair)
    cmds.button(label='>reset<', bgc=(0.15, 0.15, 0.15), width=300, height=25, command=mlResetTest)

    cmds.text('\n\n\n\n                                             ^_^')

    cmds.showWindow()

mlShowWindow()