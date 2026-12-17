cmake_minimum_required(VERSION 3.24)

# macOS: build one universal binary for Apple Silicon and Intel Macs.
# These must be set before project().
set(CMAKE_OSX_DEPLOYMENT_TARGET "11.0" CACHE STRING "Minimum macOS version")
set(CMAKE_OSX_ARCHITECTURES "arm64;x86_64" CACHE STRING "macOS architectures")

project(ParagonX1 VERSION 1.79.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
    set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

option(PARAGON_BUILD_TESTS "Build the unit tests" ON)

include(cmake/Dependencies.cmake)

juce_add_plugin(ParagonX1
    PRODUCT_NAME             "Paragon PR7-K" # the synthesizer of the PR7 family: its own name, bundle ID and plugin code, so it installs beside the others
    COMPANY_NAME             "Paragon"
    BUNDLE_ID                "com.paragon.paragonpr7k"
    PLUGIN_MANUFACTURER_CODE Prgn     # four characters, at least one upper case
    PLUGIN_CODE              Pr7k     # four characters, exactly one upper case; never PR7-G's Px1a, PR7-B's Pr7b, PR7-V's Pr7v, PR7-C's Pr7c or PR7-E's Pr7e
    FORMATS                  VST3
    IS_SYNTH                 TRUE     # an instrument: MIDI in, sound out
    NEEDS_MIDI_INPUT         TRUE
    NEEDS_MIDI_OUTPUT        FALSE
    IS_MIDI_EFFECT           FALSE
    VST3_CATEGORIES          Instrument Synth
    ARA_FACTORY_ID           "\"com.paragon.paragonpr7k.arafactory\"" # (1.72.0) JUCE's default adds the version, putting it on every file (ARA isn't used)
    NEEDS_CURL               TRUE     # 0.71.0, GET THE PIANO: HTTPS downloads on Linux (Windows and macOS use their own)
    COPY_PLUGIN_AFTER_BUILD  FALSE)

# Inter (SIL Open Font License, see resources/fonts/OFL-LICENSE.txt), built
# into the plugin so it looks the same on every computer, as in the mockup.
juce_add_binary_data(ParagonX1Fonts
    HEADER_NAME ParagonFonts.h
    NAMESPACE   ParagonFonts
    SOURCES
        resources/fonts/Inter-Regular.ttf
        resources/fonts/Inter-SemiBold.ttf
        resources/fonts/InterDisplay-BlackItalic.ttf
        resources/fonts/BebasNeue-Regular.ttf)   # (1.70.0) the PRESETS page's NOW PLAYING sign (SIL OFL, BebasNeue-OFL.txt)

# (1.25.0) The expansions' artwork for the preset list: pictures made by tools/expansion_art/art.py, one a bank.
file(GLOB PARAGON_EXPANSION_ART CONFIGURE_DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/resources/expansion-art/*.jpg)
juce_add_binary_data(ParagonX1Art
    HEADER_NAME ParagonArt.h
    NAMESPACE   ParagonArt
    SOURCES     ${PARAGON_EXPANSION_ART}
                resources/preset_names.txt
                resources/bank_stories.txt)   # (1.68.1) what each expansion is based on   # (1.68.0) every factory preset's themed name

target_sources(ParagonX1
    PRIVATE
        source/Parameters.cpp
        source/RackParameters.cpp
        source/ModDestinations.cpp
        source/PluginProcessor.cpp
        source/PluginEditor.cpp
        source/dsp/synth/WaveTables.cpp
        source/dsp/synth/Engine.cpp
        source/dsp/synth/Wavetable.cpp
        source/dsp/synth/Mimic.cpp
        source/dsp/synth/Sfz.cpp
        source/dsp/synth/SfzStreamer.cpp
        source/SampleLibraries.cpp
        source/engine/Updates.cpp     # (1.36.0) CHECK FOR UPDATES: PR7-S 0.299.1's, copied unchanged
        source/PluginUpdater.cpp
        source/RarArchive.cpp
        source/ElevatedStart.cpp      # (1.39.0) the updater asks for administrator rights for a protected VST3 folder
        source/thirdparty/dmc_unrar/dmc_unrar.c   # (1.2.0) RAR archives (GPL-2.0-or-later): see its README
        # PR7-E's effects, kept for the effects rack (a later stage): built and tested, not yet in the sound.
        source/dsp/dominion/Dominion.cpp
        source/dsp/effects/Compressor.cpp
        source/dsp/effects/MultibandComp.cpp
        source/dsp/effects/Limiter.cpp
        source/dsp/effects/MasterLimiter.cpp
        source/dsp/effects/Loudness.cpp
        source/dsp/effects/Delay.cpp
        source/dsp/effects/Reverb.cpp
        source/dsp/effects/Aeon.cpp
        source/dsp/effects/Modulation.cpp
        source/dsp/effects/LoFi.cpp
        source/dsp/effects/Wah.cpp
        source/dsp/effects/Echoes.cpp
        source/dsp/effects/Crackle.cpp
        source/dsp/effects/Downpour.cpp
        source/dsp/effects/TalkBack.cpp
        source/dsp/effects/Cartridge.cpp
        source/dsp/effects/Scratch.cpp
        source/dsp/effects/Flip.cpp
        source/dsp/effects/Infernal.cpp
        source/dsp/effects/Afterglow.cpp
        source/dsp/effects/LightTrail.cpp
        source/dsp/effects/BlackHole.cpp
        source/dsp/effects/Dilation.cpp
        source/dsp/effects/Remnant.cpp
        source/dsp/effects/Proximity.cpp
        source/dsp/effects/Haze.cpp
        source/dsp/effects/Spectre.cpp
        source/dsp/effects/Leviathan.cpp
        source/dsp/effects/NuclearSpring.cpp
        source/dsp/effects/Bloom.cpp
        source/dsp/effects/Legion.cpp
        source/dsp/effects/Overcharge.cpp
        source/dsp/effects/Aftermath.cpp
        source/dsp/effects/Submerge.cpp
        source/dsp/effects/Lockstep.cpp
        source/dsp/effects/ClosingIn.cpp
        source/dsp/effects/Dust.cpp
        source/dsp/effects/SevenSeals.cpp
        source/dsp/effects/Sidekick.cpp
        source/dsp/effects/WarDrums.cpp
        source/dsp/effects/IceFire.cpp
        source/dsp/effects/ZeroG.cpp
        source/dsp/effects/Resleeve.cpp
        source/dsp/effects/Colossus.cpp
        source/dsp/effects/Canyon.cpp
        source/dsp/effects/JackIn.cpp
        source/dsp/effects/Sweep.cpp
        source/dsp/effects/Redline.cpp
        source/dsp/effects/FreezeTag.cpp
        source/dsp/effects/Crossroads.cpp
        source/dsp/effects/Gearworks.cpp
        source/dsp/effects/Sort.cpp
        source/dsp/effects/Wobble.cpp
        source/dsp/effects/TranceGate.cpp
        source/dsp/effects/Drive.cpp
        source/dsp/effects/Glitch.cpp
        source/dsp/effects/Abyss.cpp
        source/dsp/effects/Chimera.cpp
        source/dsp/effects/Cosmonaut.cpp
        source/dsp/effects/Halo.cpp
        source/dsp/effects/Rabid.cpp
        source/dsp/effects/PitchShifter.cpp
        source/dsp/eq/EqDesign.cpp
        source/dsp/eq/ParametricEq.cpp
        source/dsp/eq/EqMatch.cpp
        source/dsp/eq/EqMatchSession.cpp
        source/rigs/Rig.cpp
        source/rigs/FactoryRigs.cpp
        source/rigs/ExpansionRigs.cpp
        source/rigs/DistinctPass.cpp
        source/rigs/RigPatch.cpp
        source/rigs/MimicRig.cpp
        source/rigs/CompPresets.cpp
        source/rigs/DominionPresets.cpp
        source/rigs/RigLibrary.cpp
        source/ui/LevelMeter.cpp
        source/ui/Logo.cpp
        source/ui/RigBrowser.cpp
        source/ui/CustomArt.cpp
        source/ui/MimicPanel.cpp
        source/MimicRefiner.cpp
        source/ui/Icons.cpp
        source/ui/DockPanels.cpp
        source/ui/UpdatePanel.cpp
        source/ui/SynthControls.cpp
        source/ui/SynthDisplays.cpp
        source/ui/SynthPanels.cpp
        source/ui/PedalBody.cpp
        source/ui/EchoesPage.cpp
        source/ui/CracklePage.cpp
        source/ui/DownpourPage.cpp
        source/ui/SiroccoPage.cpp
        source/ui/InfernalPage.cpp
        source/ui/AfterglowPage.cpp
        source/ui/LightTrailPage.cpp
        source/ui/BlackHolePage.cpp
        source/ui/DilationPage.cpp
        source/ui/RemnantPage.cpp
        source/ui/ProximityPage.cpp
        source/ui/HazePage.cpp
        source/ui/SpectrePage.cpp
        source/ui/LeviathanPage.cpp
        source/ui/NuclearSpringPage.cpp
        source/ui/BloomPage.cpp
        source/ui/LegionPage.cpp
        source/ui/OverchargePage.cpp
        source/ui/AftermathPage.cpp
        source/ui/SubmergePage.cpp
        source/ui/LockstepPage.cpp
        source/ui/ColossusPage.cpp
        source/ui/CanyonPage.cpp
        source/ui/JackInPage.cpp
        source/ui/SweepPage.cpp
        source/ui/RedlinePage.cpp
        source/ui/FreezeTagPage.cpp
        source/ui/CrossroadsPage.cpp
        source/ui/GearworksPage.cpp
        source/ui/RagtimePage.cpp
        source/ui/SortPage.cpp
        source/ui/WobblePage.cpp
        source/ui/TranceGatePage.cpp
        source/ui/TalkBackPage.cpp
        source/ui/CartridgePage.cpp
        source/ui/ScratchPage.cpp
        source/ui/FlipPage.cpp
        source/ui/RunnerPage.cpp
        source/ui/RelentlessPage.cpp
        source/ui/ClosingInPage.cpp
        source/ui/BloodrushPage.cpp
        source/ui/DustPage.cpp
        source/ui/SevenSealsPage.cpp
        source/ui/SidekickPage.cpp
        source/ui/WarDrumsPage.cpp
        source/ui/IceFirePage.cpp
        source/ui/ZeroGPage.cpp
        source/ui/ResleevePage.cpp
        source/ui/PressPage.cpp
        source/ui/PolymeterPage.cpp
        source/ui/OrnamentPage.cpp
        source/ui/SynthFace.cpp
        source/ui/EnvelopeGrid.cpp
        source/ui/FreeformEditor.cpp
        source/ui/ModPage.cpp
        source/ui/MultiPointEditor.cpp
        source/ui/StepSeqEditor.cpp
        source/ui/TravelPatternEditor.cpp
        source/ui/ModSourceStrip.cpp
        source/ui/ArpPage.cpp
        source/ui/FxPage.cpp
        source/ui/SendPages.cpp
        source/ui/ModFxPages.cpp
        source/ui/InsertPages.cpp
        source/ui/EqPage.cpp
        source/ui/EqDisplay.cpp
        source/ui/EqMatchPanel.cpp
        source/ui/CompPage.cpp
        source/ui/DominionPage.cpp
        source/ui/LimiterPage.cpp
        source/ui/PresetButton.cpp
        source/ui/RackUnit.cpp
        source/ui/RackSpecs.cpp
        source/ui/Footswitch.cpp
        source/ui/LedDisplay.cpp
        source/ui/SpectrumEditor.cpp
        source/ui/MainView.cpp
        source/ui/NeonKeyboard.cpp
        source/ui/ParagonLookAndFeel.cpp
        source/ui/Finish.cpp)

target_include_directories(ParagonX1 PUBLIC source)

target_compile_definitions(ParagonX1
    PUBLIC
        JUCE_WEB_BROWSER=0
        JUCE_VST3_CAN_REPLACE_VST2=0
        JUCE_USE_MP3AUDIOFORMAT=0)

# dmc_unrar is someone else's C, compiled as written: its warnings aren't ours to fix.
set_source_files_properties(source/thirdparty/dmc_unrar/dmc_unrar.c PROPERTIES
    COMPILE_OPTIONS "$<IF:$<C_COMPILER_ID:MSVC>,/w,-w>")

# (1.72.0) The version reaches only the files that need it. JUCE puts JucePlugin_Version* on every file of the
# plugin and the tests, so each new version recompiled all of them (about 480 files); now a release rebuilds
# only what changed. The VST3 wrapper (the version the host sees), JUCE's VST3 manifest helper (through
# cmake/HelperVersion.cmake) and the few files that show the version keep it.
_juce_version_code(${PROJECT_VERSION} paragonVersionCode)
set(PARAGON_VERSION_DEFINES
    JucePlugin_Version=${PROJECT_VERSION}
    JucePlugin_VersionString="${PROJECT_VERSION}"
    JucePlugin_VersionCode=${paragonVersionCode})
foreach(definitions COMPILE_DEFINITIONS INTERFACE_COMPILE_DEFINITIONS)
    get_target_property(kept ParagonX1 ${definitions})
    list(FILTER kept EXCLUDE REGEX "^JucePlugin_Version")
    set_target_properties(ParagonX1 PROPERTIES ${definitions} "${kept}")
endforeach()
target_compile_definitions(ParagonX1_VST3 PRIVATE ${PARAGON_VERSION_DEFINES})
set_source_files_properties(source/PluginUpdater.cpp source/ui/DockPanels.cpp source/ui/UpdatePanel.cpp
    PROPERTIES COMPILE_DEFINITIONS "${PARAGON_VERSION_DEFINES}")
if(TARGET ParagonX1_vst3_helper)
    add_custom_target(ParagonX1_helper_version
        COMMAND "${CMAKE_COMMAND}" "-DDEFS_FILE=${CMAKE_BINARY_DIR}/vst3_helpers/ParagonX1/shared_defs_$<CONFIG>.txt"
                "-DVERSION=${PROJECT_VERSION}" "-DCODE=${paragonVersionCode}"
                -P "${CMAKE_CURRENT_SOURCE_DIR}/cmake/HelperVersion.cmake"
        VERBATIM)
    add_dependencies(ParagonX1_vst3_helper ParagonX1_helper_version)
endif()

target_link_libraries(ParagonX1
    PRIVATE
        ParagonX1Fonts
        ParagonX1Art
        juce::juce_audio_utils
        juce::juce_dsp
        juce::juce_recommended_warning_flags   # strict warnings for our code only
    PUBLIC
        juce::juce_recommended_config_flags
        juce::juce_recommended_lto_flags)

if(PARAGON_BUILD_TESTS)
    enable_testing()
    add_subdirectory(tests)
endif()
