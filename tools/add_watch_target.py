"""Adds the RunsetWatch watchOS app target to App.xcodeproj, embedded in the iPhone app (Embed Watch Content).
Modeled on the RunsetWidgets target: a file-system-synchronized folder, so files in RunsetWatch/ compile on their own."""
import sys, random, re
p = sys.argv[1]
s = open(p).read()
assert 'RunsetWatch' not in s, 'already added'
used = set(re.findall(r'\b[0-9A-F]{24}\b', s))
def nid():
    while True:
        x = ''.join(random.choice('0123456789ABCDEF') for _ in range(24))
        if x not in used: used.add(x); return x
APP, PROJ = '504EC3031FED79650016851F', '504EC2FC1FED79650016851F'
T, PROD, GRP, EXC, BF, CP, PROXY, DEP, SRC, FW, RES, CL, DBG, REL = (nid() for _ in range(14))
def ins(after_marker, text):
    global s
    assert s.count(after_marker) == 1, after_marker
    s = s.replace(after_marker, after_marker + text)
ins('/* Begin PBXBuildFile section */\n', f'\t\t{BF} /* RunsetWatch.app in Embed Watch Content */ = {{isa = PBXBuildFile; fileRef = {PROD} /* RunsetWatch.app */; settings = {{ATTRIBUTES = (RemoveHeadersOnCopy, ); }}; }};\n')
ins('/* Begin PBXContainerItemProxy section */\n', f'\t\t{PROXY} /* PBXContainerItemProxy */ = {{\n\t\t\tisa = PBXContainerItemProxy;\n\t\t\tcontainerPortal = {PROJ} /* Project object */;\n\t\t\tproxyType = 1;\n\t\t\tremoteGlobalIDString = {T};\n\t\t\tremoteInfo = RunsetWatch;\n\t\t}};\n')
ins('/* Begin PBXCopyFilesBuildPhase section */\n', f'\t\t{CP} /* Embed Watch Content */ = {{\n\t\t\tisa = PBXCopyFilesBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tdstPath = "$(CONTENTS_FOLDER_PATH)/Watch";\n\t\t\tdstSubfolderSpec = 16;\n\t\t\tfiles = (\n\t\t\t\t{BF} /* RunsetWatch.app in Embed Watch Content */,\n\t\t\t);\n\t\t\tname = "Embed Watch Content";\n\t\t\trunOnlyForDeploymentPostprocessing = 0;\n\t\t}};\n')
ins('/* Begin PBXFileReference section */\n', f'\t\t{PROD} /* RunsetWatch.app */ = {{isa = PBXFileReference; explicitFileType = wrapper.application; includeInIndex = 0; path = RunsetWatch.app; sourceTree = BUILT_PRODUCTS_DIR; }};\n')
ins('/* Begin PBXFileSystemSynchronizedBuildFileExceptionSet section */\n', f'\t\t{EXC} /* PBXFileSystemSynchronizedBuildFileExceptionSet */ = {{\n\t\t\tisa = PBXFileSystemSynchronizedBuildFileExceptionSet;\n\t\t\tmembershipExceptions = (\n\t\t\t\tInfo.plist,\n\t\t\t);\n\t\t\ttarget = {T} /* RunsetWatch */;\n\t\t}};\n')
ins('/* Begin PBXFileSystemSynchronizedRootGroup section */\n', f'\t\t{GRP} /* RunsetWatch */ = {{isa = PBXFileSystemSynchronizedRootGroup; exceptions = ({EXC} /* PBXFileSystemSynchronizedBuildFileExceptionSet */, ); explicitFileTypes = {{}}; explicitFolders = (); path = RunsetWatch; sourceTree = "<group>"; }};\n')
ins('/* Begin PBXFrameworksBuildPhase section */\n', f'\t\t{FW} /* Frameworks */ = {{\n\t\t\tisa = PBXFrameworksBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tfiles = (\n\t\t\t);\n\t\t\trunOnlyForDeploymentPostprocessing = 0;\n\t\t}};\n')
ins('\t\t\t\t2C61660A30E01CEA00D4F7E3 /* RunsetWidgets */,\n\t\t\t\t2C61660530E01CEA00D4F7E3 /* Frameworks */,', '')  # sanity only
s = s.replace('\t\t\t\t2C61660A30E01CEA00D4F7E3 /* RunsetWidgets */,\n\t\t\t\t2C61660530E01CEA00D4F7E3 /* Frameworks */,', f'\t\t\t\t2C61660A30E01CEA00D4F7E3 /* RunsetWidgets */,\n\t\t\t\t{GRP} /* RunsetWatch */,\n\t\t\t\t2C61660530E01CEA00D4F7E3 /* Frameworks */,', 1)
ins('\t\t\t\t2C61660430E01CEA00D4F7E3 /* RunsetWidgetsExtension.appex */,\n', f'\t\t\t\t{PROD} /* RunsetWatch.app */,\n')
ins('/* Begin PBXNativeTarget section */\n', f'''\t\t{T} /* RunsetWatch */ = {{
\t\t\tisa = PBXNativeTarget;
\t\t\tbuildConfigurationList = {CL} /* Build configuration list for PBXNativeTarget "RunsetWatch" */;
\t\t\tbuildPhases = (
\t\t\t\t{SRC} /* Sources */,
\t\t\t\t{FW} /* Frameworks */,
\t\t\t\t{RES} /* Resources */,
\t\t\t);
\t\t\tbuildRules = (
\t\t\t);
\t\t\tdependencies = (
\t\t\t);
\t\t\tfileSystemSynchronizedGroups = (
\t\t\t\t{GRP} /* RunsetWatch */,
\t\t\t);
\t\t\tname = RunsetWatch;
\t\t\tpackageProductDependencies = (
\t\t\t);
\t\t\tproductName = RunsetWatch;
\t\t\tproductReference = {PROD} /* RunsetWatch.app */;
\t\t\tproductType = "com.apple.product-type.application";
\t\t}};
''')
ins('\t\t\t\t2C61661930E01CEB00D4F7E3 /* Embed Foundation Extensions */,\n', f'\t\t\t\t{CP} /* Embed Watch Content */,\n')
ins('\t\t\t\t2C61661730E01CEB00D4F7E3 /* PBXTargetDependency */,\n', f'\t\t\t\t{DEP} /* PBXTargetDependency */,\n')
ins('\t\t\t\tTargetAttributes = {\n', f'\t\t\t\t\t{T} = {{\n\t\t\t\t\t\tCreatedOnToolsVersion = 27.3;\n\t\t\t\t\t}};\n')
ins('\t\t\t\t2C61660330E01CEA00D4F7E3 /* RunsetWidgetsExtension */,\n\t\t\t);\n\t\t};\n/* End PBXProject section */', '')
s = s.replace('\t\t\t\t2C61660330E01CEA00D4F7E3 /* RunsetWidgetsExtension */,\n\t\t\t);\n\t\t};\n/* End PBXProject section */', f'\t\t\t\t2C61660330E01CEA00D4F7E3 /* RunsetWidgetsExtension */,\n\t\t\t\t{T} /* RunsetWatch */,\n\t\t\t);\n\t\t}};\n/* End PBXProject section */', 1)
ins('/* Begin PBXResourcesBuildPhase section */\n', f'\t\t{RES} /* Resources */ = {{\n\t\t\tisa = PBXResourcesBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tfiles = (\n\t\t\t);\n\t\t\trunOnlyForDeploymentPostprocessing = 0;\n\t\t}};\n')
ins('/* Begin PBXSourcesBuildPhase section */\n', f'\t\t{SRC} /* Sources */ = {{\n\t\t\tisa = PBXSourcesBuildPhase;\n\t\t\tbuildActionMask = 2147483647;\n\t\t\tfiles = (\n\t\t\t);\n\t\t\trunOnlyForDeploymentPostprocessing = 0;\n\t\t}};\n')
ins('/* Begin PBXTargetDependency section */\n', f'\t\t{DEP} /* PBXTargetDependency */ = {{\n\t\t\tisa = PBXTargetDependency;\n\t\t\ttarget = {T} /* RunsetWatch */;\n\t\t\ttargetProxy = {PROXY} /* PBXContainerItemProxy */;\n\t\t}};\n')
def cfg(i, name):
    dbg = name == 'Debug'
    return f'''\t\t{i} /* {name} */ = {{
\t\t\tisa = XCBuildConfiguration;
\t\t\tbuildSettings = {{
\t\t\t\tASSETCATALOG_COMPILER_APPICON_NAME = AppIcon;
\t\t\t\tASSETCATALOG_COMPILER_GLOBAL_ACCENT_COLOR_NAME = AccentColor;
\t\t\t\tCODE_SIGN_STYLE = Automatic;
\t\t\t\tCURRENT_PROJECT_VERSION = 12;
\t\t\t\tDEVELOPMENT_TEAM = 258X5SUNPF;
\t\t\t\tENABLE_PREVIEWS = YES;
\t\t\t\tGENERATE_INFOPLIST_FILE = YES;
\t\t\t\tINFOPLIST_FILE = RunsetWatch/Info.plist;
\t\t\t\tINFOPLIST_KEY_CFBundleDisplayName = Runset;
\t\t\t\tINFOPLIST_KEY_UISupportedInterfaceOrientations = "UIInterfaceOrientationPortrait UIInterfaceOrientationPortraitUpsideDown";
\t\t\t\tINFOPLIST_KEY_WKCompanionAppBundleIdentifier = fit.runset.app;
\t\t\t\tLD_RUNPATH_SEARCH_PATHS = (
\t\t\t\t\t"$(inherited)",
\t\t\t\t\t"@executable_path/Frameworks",
\t\t\t\t);
\t\t\t\tMARKETING_VERSION = 1.1;
\t\t\t\tPRODUCT_BUNDLE_IDENTIFIER = fit.runset.app.watchkitapp;
\t\t\t\tPRODUCT_NAME = "$(TARGET_NAME)";
\t\t\t\tSDKROOT = watchos;
\t\t\t\tSKIP_INSTALL = YES;
\t\t\t\tSWIFT_ACTIVE_COMPILATION_CONDITIONS = {'"DEBUG $(inherited)"' if dbg else '"$(inherited)"'};
\t\t\t\tSWIFT_EMIT_LOC_STRINGS = YES;
\t\t\t\tSWIFT_VERSION = 5.0;
\t\t\t\tTARGETED_DEVICE_FAMILY = 4;
\t\t\t\tWATCHOS_DEPLOYMENT_TARGET = 10.0;
\t\t\t}};
\t\t\tname = {name};
\t\t}};
'''
ins('/* Begin XCBuildConfiguration section */\n', cfg(DBG, 'Debug') + cfg(REL, 'Release'))
ins('/* Begin XCConfigurationList section */\n', f'\t\t{CL} /* Build configuration list for PBXNativeTarget "RunsetWatch" */ = {{\n\t\t\tisa = XCConfigurationList;\n\t\t\tbuildConfigurations = (\n\t\t\t\t{DBG} /* Debug */,\n\t\t\t\t{REL} /* Release */,\n\t\t\t);\n\t\t\tdefaultConfigurationIsVisible = 0;\n\t\t\tdefaultConfigurationName = Release;\n\t\t}};\n')
assert s.count('{') == s.count('}') and s.count('(') == s.count(')')
open(p, 'w').write(s)
print('added target', T)
