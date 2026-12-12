# (1.72.0) Run before JUCE's VST3 manifest helper is built: gives it the plugin's version.
# The version isn't on the plugin's own files any more (see CMakeLists.txt), and JUCE hands the helper the
# plugin's definitions through a file it writes at configure time; this adds the version to that file
# (once: it does nothing if it's already there).
#   cmake -DDEFS_FILE=<shared_defs_<config>.txt> -DVERSION=<x.y.z> -DCODE=<0x...> -P HelperVersion.cmake
if(NOT EXISTS "${DEFS_FILE}")
    return()
endif()
file(READ "${DEFS_FILE}" defs)
if(defs MATCHES "JucePlugin_VersionString")
    return()
endif()
if(NOT defs STREQUAL "")
    string(APPEND defs ";")
endif()
string(APPEND defs "JucePlugin_Version=${VERSION};JucePlugin_VersionString=\"${VERSION}\";JucePlugin_VersionCode=${CODE}")
file(WRITE "${DEFS_FILE}" "${defs}")
