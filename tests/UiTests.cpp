// The window: its layout, the oscillator tabs, the pages and the on-screen keyboard.
#include <catch2/catch_approx.hpp>
#include <catch2/catch_test_macros.hpp>
#include <catch2/matchers/catch_matchers_floating_point.hpp>

#include "Parameters.h"
#include "PluginEditor.h"
#include "PluginProcessor.h"
#include "ui/Finish.h"
#include "ui/CustomArt.h"
#include "rigs/RigLibrary.h"
#include "ui/ModSourceStrip.h"
#include "ui/NeonKeyboard.h"
#include "ui/ParagonLookAndFeel.h"
#include "ui/RigBrowser.h"

using Catch::Matchers::WithinAbs;

namespace
{
    template <typename Type>
    void findAll (juce::Component& parent, std::vector<Type*>& found)
    {
        for (auto* child : parent.getChildren())
        {
            if (auto* match = dynamic_cast<Type*> (child))
                found.push_back (match);
            findAll (*child, found);
        }
    }

    // Every visible component sits inside its parent and has some size.
    void checkLayout (juce::Component& parent, const juce::String& path)
    {
        for (auto* child : parent.getChildren())
        {
            if (! child->isVisible() || dynamic_cast<juce::TooltipWindow*> (child) != nullptr)
                continue;
            // A list's rows are placed by JUCE beyond its visible part, for scrolling.
            if (dynamic_cast<juce::ListBox*> (&parent) != nullptr)
                continue;
            // A scrolling view's contents are taller (or wider) than its window, and move within it: their size isn't
            // checked against it (0.48.0: the browser's expansion list). What's inside them still is.
            const auto scrolled = dynamic_cast<juce::Viewport*> (parent.getParentComponent()) != nullptr;

            const auto name = path + "/" + (child->getName().isNotEmpty() ? child->getName()
                                                                          : juce::String (typeid (*child).name()));
            INFO (name << " at " << child->getBounds().toString() << " in " << parent.getLocalBounds().toString());
            CHECK_FALSE (child->getBounds().isEmpty());
            if (! scrolled)
                CHECK (parent.getLocalBounds().expanded (1).contains (child->getBounds()));
            checkLayout (*child, name);
        }
    }

    float value (ParagonX1AudioProcessor& processor, const juce::String& id)
    {
        return processor.getParameters().getRawParameterValue (id)->load();
    }

    // The control showing `id` in the window, or nullptr.
    ParamControl* controlFor (juce::Component& root, const juce::String& id)
    {
        std::vector<ParamControl*> controls;
        findAll (root, controls);
        for (auto* control : controls)
            if (control->getParameterId() == id)
                return control;
        return nullptr;
    }

    template <typename Type>
    Type* inside (juce::Component& parent)
    {
        std::vector<Type*> found;
        findAll (parent, found);
        return found.empty() ? nullptr : found.front();
    }

    struct Window
    {
        Window()
        {
            editor.reset (processor.createEditor());
            editor->setSize (1600, 900);
            view = dynamic_cast<MainView*> (editor->getChildComponent (0));
            REQUIRE (view != nullptr);
        }
        ParagonX1AudioProcessor processor;
        std::unique_ptr<juce::AudioProcessorEditor> editor;
        MainView* view = nullptr;
    };
}

TEST_CASE ("The window lays out cleanly at every size", "[ui]")
{
    ParagonX1AudioProcessor processor;
    std::unique_ptr<juce::AudioProcessorEditor> editor (processor.createEditor());

    for (const auto width : { 960, 1280, 1920 })
    {
        DYNAMIC_SECTION (width << " wide")
        {
            editor->setSize (width, width * 9 / 16);
            REQUIRE (editor->getWidth() == width);

            // The view is scaled, not re-laid-out: its transform matches the window.
            auto* view = editor->getChildComponent (0);
            REQUIRE (view != nullptr);
            CHECK_THAT (view->getTransform().mat00, WithinAbs ((float) width / (float) MainView::width, 0.001));

            checkLayout (*view, "view");
        }
    }
}

TEST_CASE ("The window opens at 1536 x 864, smaller only where that doesn't fit above the taskbar", "[ui]")
{
    using Editor = ParagonX1AudioProcessorEditor;
    // 1080p with a 40-pixel taskbar: room left for the DAW's title bar and toolbar.
    const auto fullHd = Editor::openingSize ({ 1920, 1040 });
    CHECK (fullHd == juce::Point<int> (1536, 864));   // 1.35.0: the owner's size
    CHECK (fullHd.y + 80 <= 1040);
    CHECK (Editor::openingSize ({ 2560, 1400 }) == juce::Point<int> (1536, 864));
    const auto laptop = Editor::openingSize ({ 1366, 728 });
    CHECK (laptop.x <= 1366 - 40);
    CHECK (laptop.y + 80 <= 728);
    CHECK (Editor::openingSize ({ 800, 600 }).x == 960);   // never below the smallest size
}

TEST_CASE ("The oscillator tabs point one set of controls at the chosen oscillator", "[ui]")
{
    Window w;
    auto& oscillators = w.view->getOscillatorPanel();
    CHECK (oscillators.getSelected() == 0);
    REQUIRE (controlFor (*w.view, ParamIDs::osc (0, "Volume")) != nullptr);

    oscillators.selectOscillator (2);
    CHECK (controlFor (*w.view, ParamIDs::osc (0, "Volume")) == nullptr);
    auto* volume = controlFor (*w.view, ParamIDs::osc (2, "Volume"));
    REQUIRE (volume != nullptr);

    // Turning OSC 3's VOLUME knob turns OSC 3's volume, and leaves OSC 1's alone.
    auto* knob = inside<juce::Slider> (*volume);
    REQUIRE (knob != nullptr);
    knob->setValue (0.5, juce::sendNotificationSync);
    CHECK_THAT (value (w.processor, ParamIDs::osc (2, "Volume")), WithinAbs (0.5, 1.0e-3));
    CHECK_THAT (value (w.processor, ParamIDs::osc (0, "Volume")), WithinAbs (1.0, 1.0e-6));

    // Every setting of the tab is re-pointed, not just some. (ON is the tab's
    // own LED; TABLE is the wavetable chooser, which follows the tab too: its
    // own test is below. The SHAPER switches are on the shapers' pages, one per oscillator.
    // SFZ KEY (0.81.0) is set by presets and automation; it has no control on the panel yet. SFZ HOLD (1.6.0)
    // is a switch in the SFZ chooser's menu, not a knob.)
    for (const auto* what : ParamIDs::oscSettings)
        if (juce::String (what) != "On" && juce::String (what) != "Table" && ! juce::String (what).startsWith ("Shp")
            && juce::String (what) != "SfzKey" && juce::String (what) != "SfzKeyTrack" && juce::String (what) != "SfzHold")
            CHECK (controlFor (*w.view, ParamIDs::osc (2, what)) != nullptr);
}

TEST_CASE ("Each oscillator tab's LED switches that oscillator on and off", "[ui]")
{
    Window w;
    std::vector<juce::ToggleButton*> leds;
    findAll (w.view->getOscillatorPanel(), leds);
    // The first eight toggles in the panel are the tabs' LEDs, in order.
    REQUIRE (leds.size() >= (size_t) ParamIDs::numOscillators);
    CHECK (leds[0]->getToggleState());   // OSC 1 is on in a new sound
    CHECK_FALSE (leds[4]->getToggleState());
    leds[4]->setToggleState (true, juce::sendNotificationSync);
    CHECK (value (w.processor, ParamIDs::osc (4, "On")) > 0.5f);
}

TEST_CASE ("PRESETS and SETTINGS cover the synth panels; the keyboard stays", "[ui]")
{
    Window w;
    auto* keyboard = inside<juce::MidiKeyboardComponent> (*w.view);
    REQUIRE (keyboard != nullptr);
    w.view->setRackShownForTest (true);   // (the front panel, 0.49.0, is tested below)
    CHECK (w.view->getOscillatorPanel().isVisible());

    w.view->showPage (MainView::Page::presets);
    CHECK_FALSE (w.view->getOscillatorPanel().isVisible());
    CHECK (keyboard->isVisible());
    checkLayout (*w.view, "presets");

    w.view->showPage (MainView::Page::settings);
    CHECK_FALSE (w.view->getOscillatorPanel().isVisible());
    checkLayout (*w.view, "settings");

    w.view->showPage (MainView::Page::synth);
    CHECK (w.view->getOscillatorPanel().isVisible());
}

TEST_CASE ("The on-screen keyboard plays the synth", "[ui]")
{
    Window w;
    w.processor.setPlayConfigDetails (0, 2, 48000.0, 256);
    w.processor.prepareToPlay (48000.0, 256);

    juce::AudioBuffer<float> buffer (2, 256);
    juce::MidiBuffer midi;
    w.processor.processBlock (buffer, midi);
    CHECK (buffer.getMagnitude (0, 256) == 0.0f);   // silence until a key goes down

    w.processor.getKeyboardState().noteOn (1, 60, 0.9f);   // as clicking a key does
    for (int block = 0; block < 4; ++block)
        w.processor.processBlock (buffer, midi);
    CHECK (buffer.getMagnitude (0, 256) > 0.05f);
    CHECK (w.processor.getActiveVoices() == 1);

    w.processor.getKeyboardState().noteOff (1, 60, 0.0f);
    for (int block = 0; block < 100; ++block)
        w.processor.processBlock (buffer, midi);
    CHECK (buffer.getMagnitude (0, 256) == 0.0f);
    CHECK (w.processor.getActiveVoices() == 0);
}

TEST_CASE ("The oscillator's VOICES page: unison, vibrato and the chorder, laid out cleanly", "[ui]")
{
    Window w;
    auto& oscillators = w.view->getOscillatorPanel();
    oscillators.selectOscillator (1);
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (1, "UniMix"))->isVisible());   // on the WAVE page, hidden

    oscillators.showPage (OscillatorPanel::Page::voices);
    for (const auto* what : { "UniVoices", "UniMix", "UniDetune", "UniSpread", "UniOctaves", "VibMode", "VibRate", "VibAmount", "Ch1On", "Ch4Vol" })
    {
        INFO (what);
        auto* control = controlFor (*w.view, ParamIDs::osc (1, what));
        REQUIRE (control != nullptr);
        CHECK (control->isVisible());
    }
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (1, "Transpose"))->isVisible());
    checkLayout (*w.view, "voices");

    // Turning MIX on this page turns oscillator 2's unison up.
    auto* mix = inside<juce::Slider> (*controlFor (*w.view, ParamIDs::osc (1, "UniMix")));
    REQUIRE (mix != nullptr);
    mix->setValue (0.7, juce::sendNotificationSync);
    CHECK_THAT (value (w.processor, ParamIDs::osc (1, "UniMix")), WithinAbs (0.7, 1.0e-3));

    oscillators.showPage (OscillatorPanel::Page::wave);
    CHECK (controlFor (*w.view, ParamIDs::osc (1, "Transpose"))->isVisible());
}

TEST_CASE ("WAVETABLE: the oscillator shows TABLE, INDEX, MODE and FRAMES in place of WIDTH, without overlaps", "[ui][wavetable]")
{
    Window w;
    auto& oscillators = w.view->getOscillatorPanel();
    oscillators.selectOscillator (1);
    CHECK (controlFor (*w.view, ParamIDs::osc (1, "Width"))->isVisible());
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (1, "WtIndex"))->isVisible());
    CHECK_FALSE (oscillators.getWavetableChooser().isVisible());

    auto* wave = w.processor.getParameters().getParameter (ParamIDs::osc (1, "Wave"));
    wave->setValueNotifyingHost (wave->convertTo0to1 ((float) synth::OscWave::wavetable));
    oscillators.selectOscillator (1);   // as the panel's timer would see it
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (1, "Width"))->isVisible());
    for (const auto* what : { "WtIndex", "WtMode", "WtFrames", "Transpose", "Volume", "Voices" })
    {
        INFO (what);
        CHECK (controlFor (*w.view, ParamIDs::osc (1, what))->isVisible());
    }
    REQUIRE (oscillators.getWavetableChooser().isVisible());
    checkLayout (*w.view, "wavetable");

    // Nothing on the panel overlaps anything else.
    std::vector<juce::Component*> shown;
    for (auto* child : oscillators.getChildren())
        if (child->isVisible() && (dynamic_cast<ParamControl*> (child) != nullptr || child == &oscillators.getWavetableChooser()))
            shown.push_back (child);
    for (size_t i = 0; i < shown.size(); ++i)
        for (size_t j = i + 1; j < shown.size(); ++j)
        {
            INFO (shown[i]->getBounds().toString() << " and " << shown[j]->getBounds().toString());
            CHECK_FALSE (shown[i]->getBounds().intersects (shown[j]->getBounds()));
        }

    // Choosing a factory table from the TABLE menu sets oscillator 2's.
    auto* box = inside<juce::ComboBox> (oscillators.getWavetableChooser());
    REQUIRE (box != nullptr);
    box->setSelectedId (synth::factoryTables::names.indexOf ("Vowels") + 1, juce::sendNotificationSync);
    CHECK (juce::roundToInt (value (w.processor, ParamIDs::osc (1, "Table"))) == synth::factoryTables::names.indexOf ("Vowels"));
    CHECK (w.processor.getWavetable (1)->getName() == "Vowels");
    CHECK (box->getText() == "Vowels");
}

TEST_CASE ("The oscillator's SHAPE page: SKEW, PINCH, FORMANT and CRUSH beside the wave, laid out cleanly", "[ui][shape]")
{
    Window w;
    auto& oscillators = w.view->getOscillatorPanel();
    oscillators.selectOscillator (2);
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (2, "Skew"))->isVisible());   // on the WAVE page, hidden

    oscillators.showPage (OscillatorPanel::Page::shape);
    for (const auto* what : { "Skew", "Pinch", "Formant", "FormantMode", "Crush", "CrushMode", "Wave", "Width", "Gain" })
    {
        INFO (what);
        CHECK (controlFor (*w.view, ParamIDs::osc (2, what))->isVisible());
    }
    for (const auto* what : { "Transpose", "Noise", "UniMix" })
    {
        INFO (what);
        CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (2, what))->isVisible());
    }
    checkLayout (*w.view, "shape");

    std::vector<juce::Component*> shown;
    for (auto* child : oscillators.getChildren())
        if (child->isVisible() && dynamic_cast<juce::Button*> (child) == nullptr)
            shown.push_back (child);
    for (size_t i = 0; i < shown.size(); ++i)
        for (size_t j = i + 1; j < shown.size(); ++j)
        {
            INFO (shown[i]->getBounds().toString() << " and " << shown[j]->getBounds().toString());
            CHECK_FALSE (shown[i]->getBounds().intersects (shown[j]->getBounds()));
        }

    // Its knobs turn oscillator 3's.
    auto* skew = inside<juce::Slider> (*controlFor (*w.view, ParamIDs::osc (2, "Skew")));
    REQUIRE (skew != nullptr);
    skew->setValue (0.4, juce::sendNotificationSync);
    CHECK_THAT (value (w.processor, ParamIDs::osc (2, "Skew")), WithinAbs (0.4, 1.0e-3));
    CHECK (w.processor.getSynthSettings().oscillators[2].hasBend());
}

TEST_CASE ("The oscillator's FM page: SYNC, FM and AM beside the wave, laid out cleanly", "[ui][modulation]")
{
    Window w;
    auto& oscillators = w.view->getOscillatorPanel();
    oscillators.selectOscillator (4);
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (4, "FmAmount"))->isVisible());

    oscillators.showPage (OscillatorPanel::Page::fm);
    for (const auto* what : { "SyncAmount", "SyncMode", "SyncEnv", "SyncEnvTime", "SyncEnvCurve", "FmAmount", "FmSource", "AmAmount", "AmShape",
                              "ModRate", "ModGrid", "ModLock", "Wave", "Gain" })
    {
        INFO (what);
        CHECK (controlFor (*w.view, ParamIDs::osc (4, what))->isVisible());
    }
    for (const auto* what : { "Skew", "Transpose", "UniMix" })
    {
        INFO (what);
        CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (4, what))->isVisible());
    }
    checkLayout (*w.view, "fm");

    std::vector<juce::Component*> shown;
    for (auto* child : oscillators.getChildren())
        if (child->isVisible() && dynamic_cast<juce::Button*> (child) == nullptr)
            shown.push_back (child);
    for (size_t i = 0; i < shown.size(); ++i)
        for (size_t j = i + 1; j < shown.size(); ++j)
        {
            INFO (shown[i]->getBounds().toString() << " and " << shown[j]->getBounds().toString());
            CHECK_FALSE (shown[i]->getBounds().intersects (shown[j]->getBounds()));
        }

    auto* fm = inside<juce::Slider> (*controlFor (*w.view, ParamIDs::osc (4, "FmAmount")));
    REQUIRE (fm != nullptr);
    fm->setValue (0.3, juce::sendNotificationSync);
    CHECK (w.processor.getSynthSettings().oscillators[4].hasFm());
}

TEST_CASE ("The oscillator's FFT page: the editor, its views and knobs, laid out cleanly", "[ui][fft]")
{
    Window w;
    auto& oscillators = w.view->getOscillatorPanel();
    oscillators.selectOscillator (2);
    CHECK_FALSE (oscillators.getSpectrumEditor().isVisible());
    oscillators.showPage (OscillatorPanel::Page::fft);
    REQUIRE (oscillators.getSpectrumEditor().isVisible());
    for (const auto* what : { "FftSweep", "FftFlip", "FftLp", "FftHp", "FftSlope", "FftVSpeed", "FftVStrength", "Wave", "Gain" })
    {
        INFO (what);
        CHECK (controlFor (*w.view, ParamIDs::osc (2, what))->isVisible());
    }
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (2, "Transpose"))->isVisible());
    checkLayout (*w.view, "fft");

    std::vector<juce::Component*> shown;
    for (auto* child : oscillators.getChildren())
        if (child->isVisible() && dynamic_cast<juce::Button*> (child) == nullptr)
            shown.push_back (child);
    for (size_t i = 0; i < shown.size(); ++i)
        for (size_t j = i + 1; j < shown.size(); ++j)
        {
            INFO (shown[i]->getBounds().toString() << " and " << shown[j]->getBounds().toString());
            CHECK_FALSE (shown[i]->getBounds().intersects (shown[j]->getBounds()));
        }

    // Each view's bands sit left to right and are found again where they're drawn.
    auto& editor = oscillators.getSpectrumEditor();
    for (const auto view : { SpectrumEditor::View::free, SpectrumEditor::View::harmonic, SpectrumEditor::View::bins })
    {
        editor.setView (view);
        const auto last = view == SpectrumEditor::View::harmonic ? SpectrumEditor::harmonicColumns : synth::SpectrumEdit::bands - 1;
        for (const auto band : { 0, 1, 7, 23, last })
        {
            INFO ((int) view << " band " << band);
            CHECK (editor.bandAt (editor.xForBand (band)) == band);
        }
        CHECK (editor.xForBand (0) < editor.xForBand (last));
    }
    CHECK_THAT (editor.dbAt (editor.yForDb (-12.0f)), WithinAbs (-12.0, 0.01));
    CHECK (SpectrumEditor::intervalName (3) == "5th");
    CHECK (SpectrumEditor::intervalName (7) == "b7");
}

TEST_CASE ("The oscillator's DRAW page: drawing switches the oscillator to FREEFORM and changes what plays", "[ui][freeform]")
{
    Window w;
    auto& oscillators = w.view->getOscillatorPanel();
    oscillators.selectOscillator (1);
    CHECK_FALSE (oscillators.getFreeformEditor().isVisible());
    oscillators.showPage (OscillatorPanel::Page::draw);
    auto& editor = oscillators.getFreeformEditor();
    REQUIRE (editor.isVisible());
    CHECK (controlFor (*w.view, ParamIDs::osc (1, "Wave"))->isVisible());
    CHECK_FALSE (controlFor (*w.view, ParamIDs::osc (1, "Transpose"))->isVisible());
    checkLayout (*w.view, "draw");

    // A stroke across the top-left quarter: those points go up, the rest stay flat.
    const auto area = editor.getPlotArea();
    const auto at = [&] (float x, float y) { return juce::Point<float> (area.getX() + area.getWidth() * x, area.getY() + area.getHeight() * y); };
    const auto event = [&] (juce::Point<float> p, int clicks = 1)
    {
        return juce::MouseEvent (juce::Desktop::getInstance().getMainMouseSource(), p, juce::ModifierKeys::leftButtonModifier, 1.0f, 0.0f, 0.0f, 0.0f, 0.0f,
                                 &editor, &editor, juce::Time::getCurrentTime(), p, juce::Time::getCurrentTime(), clicks, false);
    };
    editor.mouseDown (event (at (0.02f, 0.25f)));
    editor.mouseDrag (event (at (0.23f, 0.25f)));
    editor.mouseUp (event (at (0.23f, 0.25f)));
    CHECK (juce::roundToInt (value (w.processor, ParamIDs::osc (1, "Wave"))) == (int) synth::OscWave::freeform);
    const auto& drawing = w.processor.getDrawing (1);
    CHECK_THAT (drawing.values[64], WithinAbs (0.5, 0.02));
    CHECK_THAT (drawing.values[300], WithinAbs (0.0, 1.0e-6));
    CHECK (editor.pointAt (editor.getPlotArea().getRight() + 50.0f) == synth::FreeformDrawing::points - 1);
    CHECK_THAT (editor.valueAt (area.getCentreY()), WithinAbs (0.0, 0.01));
}

TEST_CASE ("The FILTER panel's SHP tabs: each shaper's page, its controls pointed at it, laid out cleanly", "[ui][shaper]")
{
    Window w;
    auto& panel = w.view->getFilterPanel();
    CHECK (controlFor (*w.view, ParamIDs::fltCutoff)->isVisible());
    for (int k = 0; k < ParamIDs::numShapers; ++k)
    {
        INFO ("shaper " << k + 1);
        panel.showPage (k + 1);
        CHECK (panel.getPage() == k + 1);
        CHECK_FALSE (controlFor (*w.view, ParamIDs::fltCutoff)->isVisible());
        for (const auto* what : { "On", "Model", "Place", "Drive", "DriveVel", "Mix", "Output", "Eq1Gain", "Eq1Freq", "Eq1Q",
                                  "Eq2Gain", "Eq2Freq", "Eq2Q", "EqSplit" })
        {
            INFO (what);
            auto* control = controlFor (*w.view, ParamIDs::shp (k, what));
            REQUIRE (control != nullptr);
            CHECK (control->isVisible());
        }
        for (int i = 0; i < ParamIDs::numOscillators; ++i)
            CHECK (controlFor (*w.view, ParamIDs::osc (i, ParamIDs::oscSettings[ParamIDs::oscSetting ("Shp1") + k])) != nullptr);
        checkLayout (*w.view, "shaper");

        std::vector<juce::Component*> shown;
        for (auto* child : panel.getChildren())
            if (child->isVisible())
                shown.push_back (child);
        for (size_t i = 0; i < shown.size(); ++i)
            for (size_t j = i + 1; j < shown.size(); ++j)
            {
                INFO (shown[i]->getBounds().toString() << " and " << shown[j]->getBounds().toString());
                CHECK_FALSE (shown[i]->getBounds().intersects (shown[j]->getBounds()));
            }
    }
    panel.showPage (0);
    CHECK (controlFor (*w.view, ParamIDs::fltCutoff)->isVisible());
}

TEST_CASE ("The MOD page: LFOs, macros and the matrix; adding and editing a route reaches the synth", "[ui][mod]")
{
    Window w;
    w.view->showPage (MainView::Page::modulation);
    auto& page = w.view->getModPage();
    REQUIRE (page.isVisible());
    CHECK_FALSE (w.view->getOscillatorPanel().isVisible());
    checkLayout (*w.view, "mod");

    // Each LFO tab points the controls at its LFO; SYNC swaps RATE for LENGTH.
    page.getModulatorPanel().selectLfo (2);
    CHECK (controlFor (*w.view, ParamIDs::lfo (2, "Rate"))->isVisible());
    auto* sync = w.processor.getParameters().getParameter (ParamIDs::lfo (2, "Sync"));
    sync->setValueNotifyingHost (sync->convertTo0to1 ((float) synth::mod::LfoSync::straight));
    page.getModulatorPanel().selectLfo (2);
    CHECK (controlFor (*w.view, ParamIDs::lfo (2, "Division"))->isVisible());
    CHECK_FALSE (controlFor (*w.view, ParamIDs::lfo (2, "Rate"))->isVisible());
    for (const auto* id : ParamIDs::macros)
        CHECK (controlFor (*w.view, id) != nullptr);

    // + ADD ROUTE adds a row (LFO 1, no destination yet: not playing).
    auto& matrix = page.getMatrixPanel();
    CHECK (matrix.getNumRows() == 0);
    matrix.addRoute();
    REQUIRE (matrix.getNumRows() == 1);
    CHECK (w.processor.getModMatrix().routes.size() == 1);
    CHECK (w.processor.getNumPlayingRoutes() == 0);

    // A destination (as its menu would set it), a source and an amount, from the row's own controls.
    auto edited = w.processor.getModMatrix();
    edited.routes[0].destination = ParamIDs::fltCutoff;
    w.processor.setModMatrix (edited);
    auto* row = matrix.getRow (0);
    REQUIRE (row != nullptr);
    row->source.setSelectedId ((int) synth::mod::Source::modWheel + 1, juce::sendNotificationSync);
    row->amount.setValue (-0.25, juce::sendNotificationSync);
    row->mode.onClick();   // what a click runs
    const auto& route = w.processor.getModMatrix().routes[0];
    CHECK (route.source == "modWheel");
    CHECK_THAT (route.amount, WithinAbs (-0.25, 1.0e-6));
    CHECK (route.percent);
    CHECK (w.processor.getNumPlayingRoutes() == 1);
    checkLayout (*w.view, "mod with a route");

    // X deletes it.
    row->remove.onClick();
    CHECK (w.processor.getModMatrix().routes.empty());
}

TEST_CASE ("The front panel: SHOW RACK swaps it with the OSCILLATORS and FILTER panels; it shows the preset", "[ui]")
{
    Window w;
    auto& face = w.view->getFace();

    // The front panel: the face, not the panels; everything in place.
    w.view->setRackShownForTest (false);
    CHECK (face.isVisible());
    CHECK_FALSE (w.view->getOscillatorPanel().isVisible());
    CHECK_FALSE (w.view->getFilterPanel().isVisible());
    checkLayout (*w.view, "face");

    // The rack in its place, in the same space.
    w.view->setRackShownForTest (true);
    CHECK_FALSE (face.isVisible());
    CHECK (w.view->getOscillatorPanel().isVisible());
    CHECK (w.view->getFilterPanel().isVisible());
    CHECK (face.getBounds() == w.view->getOscillatorPanel().getBounds().getUnion (w.view->getFilterPanel().getBounds()));
    checkLayout (*w.view, "rack");

    // Other pages hide both.
    w.view->showPage (MainView::Page::presets);
    CHECK_FALSE (face.isVisible());
    CHECK_FALSE (w.view->getOscillatorPanel().isVisible());
    w.view->setRackShownForTest (false);
    w.view->showPage (MainView::Page::synth);
    CHECK (face.isVisible());
}


TEST_CASE ("The front panel's PRESET and RIG keys sit right of the screen and step presets and banks", "[ui]")
{
    // (1.35.0, the owner's choice of two mock-ups) PRESET up / down and RIG up / down in a row in the space
    // right of the screen, above AMP's knobs.
    Window w;
    w.view->setRackShownForTest (false);
    auto& face = w.view->getFace();
    auto& p = w.processor;
    const auto screen = face.getScreenArea();
    juce::Rectangle<int> keys;
    for (auto* b : { &face.getPresetButton (true), &face.getPresetButton (false), &face.getBankButton (true), &face.getBankButton (false) })
    {
        CHECK (b->isVisible());
        CHECK (b->getX() > screen.getRight());
        CHECK (b->getBottom() < screen.getBottom());
        keys = keys.isEmpty() ? b->getBounds() : keys.getUnion (b->getBounds());
    }
    CHECK (face.getPresetButton (true).getX() < face.getPresetButton (false).getX());
    CHECK (face.getPresetButton (false).getRight() < face.getBankButton (true).getX());
    CHECK (face.getBankButton (true).getX() < face.getBankButton (false).getX());
    CHECK (keys.getRight() < face.getRight());
    checkLayout (*w.view, "face with RIG keys");

    const auto& entries = p.getRigLibrary().getEntries();
    p.loadRig (entries.front());
    face.getPresetButton (false).onClick();
    CHECK (p.getCurrentRig().name == entries[1].rig.name);
    face.getBankButton (false).onClick();
    CHECK (p.findCurrentRigEntry() != nullptr);
    CHECK (p.findCurrentRigEntry()->rig.bank != entries.front().rig.bank);
    face.getBankButton (true).onClick();
    CHECK (p.getCurrentRig().name == entries.front().rig.name);
    face.getPresetButton (true).onClick();
    CHECK (p.getCurrentRig().name == entries.back().rig.name);
}

TEST_CASE ("The faceplate shows an expansion preset's bank picture in THE GRID's place; banks A-E keep THE GRID", "[ui]")
{
    // (1.32.0, the owner's design) Where THE GRID is drawn, a factory preset of an expansion shows its bank's wide
    // picture (RigBrowser::wideArtworkFor); a bank A preset brings THE GRID back.
    Finish::setFaceArtwork (true, false);   // (FACEPLATE ART on, as it opens)
    Window w;
    w.view->setRackShownForTest (false);
    auto& grid = w.view->getFace().getGrid();
    const auto entries = w.processor.getRigLibrary().getEntries();
    const auto firstOf = [&] (int bank) -> const RigLibrary::Entry*
    {
        for (const auto& entry : entries)
            if (entry.isFactory && entry.rig.bank == bank)
                return &entry;
        return nullptr;
    };
    for (const auto bank : { Rig::numBanks + 0, Rig::numBanks + 21, Rig::numBanks + 46 })
    {
        INFO (Rig::bankName (bank));
        const auto* entry = firstOf (bank);
        REQUIRE (entry != nullptr);
        w.processor.loadRig (*entry);
        w.view->refreshRigForTest();
        CHECK (grid.showsArtwork());
        // a new picture fades in over a quarter of a second (eight ticks of 30 a second)
        if (bank == Rig::numBanks + 0)
            CHECK (grid.getFadeForTest() == 0.0f);
        for (int tick = 0; tick < 8; ++tick)
            grid.updateForTest();
        CHECK (grid.getFadeForTest() == 1.0f);
        // drawn: the picture fills the glass (its middle is the picture's, not THE GRID's floor)
        const auto shot = grid.createComponentSnapshot (grid.getLocalBounds());
        const auto wide = RigBrowser::wideArtworkFor (bank);
        CHECK (shot.getPixelAt (shot.getWidth() / 2, shot.getHeight() / 2).getBrightness()
               == Catch::Approx (wide.getPixelAt (wide.getWidth() / 2, wide.getHeight() / 2).getBrightness()).margin (0.12));
    }
    REQUIRE (w.processor.saveCurrentRigAs ("A Plain One"));   // (1.60.0) bank A holds only the user's presets
    const RigLibrary::Entry* bankA = nullptr;
    for (const auto& entry : w.processor.getRigLibrary().getEntries())
        if (entry.rig.name == "A Plain One")
            bankA = &entry;
    REQUIRE (bankA != nullptr);
    const auto file = bankA->file;
    struct Remove { juce::File f; ~Remove() { f.deleteFile(); } } remove { file };   // (the presets folder is the real one here)
    CHECK (bankA->rig.bank == 0);
    w.processor.loadRig (*bankA);
    w.view->refreshRigForTest();
    CHECK_FALSE (grid.showsArtwork());
}

TEST_CASE ("FACEPLATE ART: THE GRID keeps the faceplate plain on an expansion preset; BANK ARTWORK brings the picture back", "[ui]")
{
    // 1.53.0 (the owner's ask): SETTINGS > FINISH's FACEPLATE ART chooses whether an expansion preset shows its bank's
    // picture. The keys are pressed as the owner presses them; the setting is put back on (its default) after.
    Finish::setFaceArtwork (true, false);
    Window w;
    w.view->setRackShownForTest (false);
    auto& grid = w.view->getFace().getGrid();
    const RigLibrary::Entry* expansion = nullptr;
    for (const auto& entry : w.processor.getRigLibrary().getEntries())
        if (entry.isFactory && Rig::isExpansionBank (entry.rig.bank) && expansion == nullptr)
            expansion = &entry;
    REQUIRE (expansion != nullptr);
    w.processor.loadRig (*expansion);
    w.view->refreshRigForTest();
    CHECK (grid.showsArtwork());

    w.view->showPage (MainView::Page::settings);
    auto& page = w.view->getSettingsPage();
    auto& theGrid = page.getFaceArtButton (false);
    auto& bankArtwork = page.getFaceArtButton (true);
    CHECK (page.getLocalBounds().contains (theGrid.getBounds()));
    CHECK (page.getLocalBounds().contains (bankArtwork.getBounds()));
    CHECK_FALSE (theGrid.getBounds().intersects (bankArtwork.getBounds()));
    theGrid.onClick();   // (triggerClick is posted, not run at once)
    CHECK_FALSE (Finish::faceArtwork());
    CHECK_FALSE (grid.showsArtwork());   // THE GRID, though an expansion preset is loaded
    w.processor.loadRig (*expansion);    // and it stays plain as presets change
    w.view->refreshRigForTest();
    CHECK_FALSE (grid.showsArtwork());

    bankArtwork.onClick();
    CHECK (Finish::faceArtwork());
    w.view->showPage (MainView::Page::synth);
    CHECK (grid.showsArtwork());
    Finish::setFaceArtwork (true);   // (the default, remembered)
}

TEST_CASE ("ART STYLE: CUSTOM puts a bank's painted picture on the faceplate (none of your own loaded), GRID its grid one", "[ui]")
{
    // 1.55.0 (the owner's ask): SETTINGS > FINISH's ART STYLE. The keys are pressed as the owner presses them; the
    // setting is put back to GRID (its default) after.
    Finish::setFaceArtwork (true, false);
    Finish::setArtStyle (Finish::ArtStyle::grid, false);
    Window w;
    w.view->setRackShownForTest (false);
    auto& grid = w.view->getFace().getGrid();
    const RigLibrary::Entry* newEden = nullptr;
    for (const auto& entry : w.processor.getRigLibrary().getEntries())
        if (entry.isFactory && Rig::bankName (entry.rig.bank) == "NEW EDEN" && newEden == nullptr)
            newEden = &entry;
    REQUIRE (newEden != nullptr);
    w.processor.loadRig (*newEden);
    w.view->refreshRigForTest();
    const auto centreOf = [] (const juce::Image& image) { return image.getPixelAt (image.getWidth() / 2, image.getHeight() / 3); };
    const auto shown = [&]
    {
        for (int tick = 0; tick < 8; ++tick)
            grid.updateForTest();
        const auto shot = grid.createComponentSnapshot (grid.getLocalBounds());
        return centreOf (shot);
    };
    const auto gridPixel = shown();

    w.view->showPage (MainView::Page::settings);
    auto& page = w.view->getSettingsPage();
    auto& painted = page.getArtStyleButton (true);
    auto& gridKey = page.getArtStyleButton (false);
    for (auto* key : { &painted, &gridKey })
    {
        CHECK (page.getLocalBounds().contains (key->getBounds()));
        CHECK_FALSE (key->getBounds().intersects (page.getFaceArtButton (true).getBounds()));
        CHECK_FALSE (key->getBounds().intersects (page.getFaceArtButton (false).getBounds()));
    }
    CHECK_FALSE (painted.getBounds().intersects (gridKey.getBounds()));
    painted.onClick();   // (triggerClick is posted, not run at once)
    CHECK (Finish::artStyle() == Finish::ArtStyle::custom);
    w.view->showPage (MainView::Page::synth);
    CHECK (grid.showsArtwork());
    const auto paintedPixel = shown();
    const auto wide = RigBrowser::wideArtworkFor (newEden->rig.bank);   // (now the painted one)
    CHECK (paintedPixel.getBrightness() == Catch::Approx (centreOf (wide).getBrightness()).margin (0.12));
    CHECK (paintedPixel != gridPixel);

    gridKey.onClick();
    CHECK (Finish::artStyle() == Finish::ArtStyle::grid);
    CHECK (shown().getBrightness() == Catch::Approx (gridPixel.getBrightness()).margin (0.02));
    Finish::setArtStyle (Finish::ArtStyle::grid);   // (the default, remembered)
}

TEST_CASE ("THE GRID: the full faceplate hides the lower panels and the mod sources, the neon keyboard under it; the sparks follow the newest note's envelopes", "[ui]")
{
    Finish::setFaceArtwork (false, false);   // (1.60.0) Init is ORIGIN's now, whose picture would cover the walls
    Window w;
    w.processor.setPlayConfigDetails (0, 2, 48000.0, 256);
    w.processor.prepareToPlay (48000.0, 256);
    auto& face = w.view->getFace();
    auto& grid = face.getGrid();
    auto* keyboard = inside<juce::MidiKeyboardComponent> (*w.view);
    REQUIRE (keyboard != nullptr);

    // The front panel up: the faceplate runs from the header to the window's foot, THE GRID in its lower half;
    // the envelopes, AMP, PLAY and the mod sources' row are hidden; the keyboard (1.1.0) is under it in its own strip.
    w.view->setRackShownForTest (false);
    CHECK (face.isVisible());
    CHECK (grid.isVisible());
    CHECK (keyboard->isVisible());
    CHECK (dynamic_cast<NeonKeyboard*> (keyboard) != nullptr);
    CHECK (face.getBottom() < keyboard->getY());
    CHECK (keyboard->getWidth() > face.getWidth());   // the full width, under the OUTPUT column too
    CHECK (keyboard->getHeight() >= 90);
    const auto fullKeys = keyboard->getBounds();
    if (auto* strip = inside<ModSourceStrip> (*w.view))
        CHECK_FALSE (strip->isVisible());
    CHECK (grid.getY() > face.getHeight() / 3);
    for (auto* child : w.view->getChildren())
        if (dynamic_cast<EnvelopePanel*> (child) != nullptr || dynamic_cast<AmpPanel*> (child) != nullptr || dynamic_cast<PlayPanel*> (child) != nullptr)
            CHECK_FALSE (child->isVisible());
    checkLayout (*w.view, "full face");

    // The rack: all of them back, the face hidden.
    w.view->setRackShownForTest (true);
    CHECK_FALSE (face.isVisible());
    CHECK (keyboard->isVisible());
    if (auto* strip = inside<ModSourceStrip> (*w.view))
        CHECK (strip->isVisible());
    CHECK (keyboard->getBottom() == fullKeys.getBottom());   // the same keys, the mod sources' row above them
    CHECK (keyboard->getHeight() == fullKeys.getHeight());   // the same keys in both
    int panels = 0;
    for (auto* child : w.view->getChildren())
        if (dynamic_cast<EnvelopePanel*> (child) != nullptr || dynamic_cast<AmpPanel*> (child) != nullptr || dynamic_cast<PlayPanel*> (child) != nullptr)
            panels += child->isVisible() ? 1 : 0;
    CHECK (panels == 4);
    w.view->setRackShownForTest (false);

    // The walls are the preset's envelopes: a slow attack is a wider first stage than a fast one.
    auto set = [&] (const char* id, float value)
    {
        auto* parameter = w.processor.getParameters().getParameter (id);
        parameter->setValueNotifyingHost (parameter->convertTo0to1 (value));
    };
    set (ParamIDs::ampAttack, 1.0f);
    set (ParamIDs::ampDecay, 200.0f);
    set (ParamIDs::ampSustain, 0.5f);
    set (ParamIDs::ampRelease, 400.0f);
    grid.updateForTest();
    const auto fastAttack = grid.getWall (1).xs[1] - grid.getWall (1).xs[0];
    set (ParamIDs::ampAttack, 900.0f);
    grid.updateForTest();
    const auto slowAttack = grid.getWall (1).xs[1] - grid.getWall (1).xs[0];
    CHECK (slowAttack > fastAttack * 3.0f);

    // No note: no spark.
    juce::AudioBuffer<float> buffer (2, 256);
    juce::MidiBuffer midi;
    auto run = [&] (double seconds)
    {
        for (int block = 0; block < (int) (seconds * 48000.0 / 256.0); ++block)
            w.processor.processBlock (buffer, midi);
        grid.updateForTest();
    };
    run (0.05);
    CHECK (w.processor.getAmpSpark() == -1);
    CHECK (grid.getSpark (1).x < 0.0f);

    // A note: the spark climbs the attack (about halfway through 900 ms after 450 ms)...
    w.processor.getKeyboardState().noteOn (1, 60, 0.9f);
    run (0.45);
    const auto attack = w.processor.getAmpSpark();
    CHECK (attack / 10000 == 1);
    CHECK ((float) (attack % 10000) / 9999.0f == Catch::Approx (0.5f).margin (0.05f));
    const auto& wall = grid.getWall (1);
    CHECK (grid.getSpark (1).x == Catch::Approx (wall.pointAt (1, (float) (attack % 10000) / 9999.0f).x).margin (0.5f));
    CHECK (grid.getSpark (1).x > wall.xs[0]);
    CHECK (grid.getSpark (1).x < wall.xs[1]);

    // ...waits on the sustain plateau, at the sustain's height...
    run (1.0);
    CHECK (w.processor.getAmpSpark() / 10000 == 4);
    CHECK (grid.getSpark (1).x > wall.xs[3]);
    CHECK (grid.getSpark (1).x < wall.xs[4]);
    CHECK (grid.getSpark (1).y == Catch::Approx (wall.yFor (0.5f)).margin (0.5f));

    // ...slides down the release when the key is let go...
    w.processor.getKeyboardState().noteOff (1, 60, 0.0f);
    run (0.2);
    CHECK (w.processor.getAmpSpark() / 10000 == 5);
    CHECK (grid.getSpark (1).x > wall.xs[4]);
    CHECK (grid.getSpark (1).y > wall.yFor (0.5f));

    // ...and is gone once the note has.
    run (1.0);
    CHECK (w.processor.getAmpSpark() == -1);
    for (int tick = 0; tick < 12; ++tick)
        grid.updateForTest();
    CHECK (grid.getSpark (1).x < 0.0f);
    Finish::setFaceArtwork (true, false);
}

TEST_CASE ("The front panel's EXPR wheel swells the volume like an expression pedal, unless the preset routes EXPRESSION", "[ui]")
{
    Window w;
    w.processor.setPlayConfigDetails (0, 2, 48000.0, 256);
    w.processor.prepareToPlay (48000.0, 256);
    w.processor.seedRandomForTest (1);
    juce::AudioBuffer<float> buffer (2, 256);
    juce::MidiBuffer midi;

    const auto levelWith = [&] (float expression)
    {
        w.view->getFace().getExpressionWheel().setValue (expression, true);   // as dragging it does
        double sum = 0.0;
        int count = 0;
        for (int block = 0; block < 60; ++block)   // the swell glides over 30 ms; measure after it settles
        {
            w.processor.processBlock (buffer, midi);
            if (block >= 30)
            {
                sum += buffer.getRMSLevel (0, 0, 256);
                ++count;
            }
        }
        return sum / count;
    };

    w.processor.getKeyboardState().noteOn (1, 60, 0.9f);
    const auto full = levelWith (1.0f);
    const auto half = levelWith (0.5f);
    const auto none = levelWith (0.0f);
    CHECK (full > 0.02);
    CHECK (half == Catch::Approx (full * 0.25).margin (full * 0.03));   // squared: half the wheel is -12 dB
    CHECK (none < full * 0.001);
    CHECK (w.view->getFace().getExpressionWheel().getValue() == Catch::Approx (0.0f));

    // A preset that routes EXPRESSION itself: the wheel drives that route, the volume stays.
    auto matrix = w.processor.getModMatrix();
    ModRouteData route;
    route.source = "expression";
    route.destination = ParamIDs::fltCutoff;
    route.amount = 0.3f;
    matrix.routes.push_back (route);
    w.processor.setModMatrix (matrix);
    CHECK (levelWith (0.0f) > full * 0.3);
}

TEST_CASE ("SETTINGS' EXPR WHEEL CONTROLS VOLUME off: the wheel at the bottom doesn't silence a preset, and stays off across presets", "[ui]")
{
    Window w;
    w.processor.setPlayConfigDetails (0, 2, 48000.0, 256);
    w.processor.prepareToPlay (48000.0, 256);
    w.processor.seedRandomForTest (1);
    juce::AudioBuffer<float> buffer (2, 256);
    juce::MidiBuffer midi;
    const auto levelWith = [&] (float expression)
    {
        w.view->getFace().getExpressionWheel().setValue (expression, true);
        double sum = 0.0;
        for (int block = 0; block < 60; ++block)
        {
            w.processor.processBlock (buffer, midi);
            if (block >= 30)
                sum += buffer.getRMSLevel (0, 0, 256);
        }
        return sum / 30.0;
    };
    auto* parameter = w.processor.getParameters().getParameter (ParamIDs::exprVolume);
    REQUIRE (parameter != nullptr);
    CHECK (parameter->getValue() > 0.5f);   // on by default: as 0.49.0 to 0.51.0
    CHECK (ParamIDs::notInRigs.contains (ParamIDs::exprVolume));

    w.processor.getKeyboardState().noteOn (1, 60, 0.9f);
    const auto full = levelWith (1.0f);
    CHECK (levelWith (0.0f) < full * 0.001);   // on: the bottom is silence

    // Switched off on the page: the wheel at the bottom leaves the volume full.
    w.view->showPage (MainView::Page::settings);
    auto& toggle = w.view->getSettingsPage().getExprVolumeSwitch();
    CHECK (toggle.isVisible());
    CHECK (w.view->getSettingsPage().isVisible());
    CHECK (! toggle.getBounds().isEmpty());
    CHECK (w.view->getSettingsPage().getLocalBounds().contains (toggle.getBounds()));
    parameter->setValueNotifyingHost (0.0f);
    CHECK (levelWith (0.0f) == Catch::Approx (full).margin (full * 0.02));

    // Loading a preset leaves it as it is (it's the player's setting, not the sound's).
    w.processor.getKeyboardState().allNotesOff (1);
    const auto entries = w.processor.getRigLibrary().getEntries();
    REQUIRE (! entries.empty());
    w.processor.loadRig (entries.front());
    CHECK (parameter->getValue() < 0.5f);
}

TEST_CASE ("SETTINGS' FINISH: three finishes, the chosen one lit; the neon rings on pearl black and pearl white + neon only", "[ui]")
{
    // 0.74.1 (as PR7-G 0.59.0): the keys and knobs are black on every finish; the neon finishes put the
    // pink-to-orange in the rings round them (and the wheels' ribs). Pearl white keeps its chrome.
    const auto before = Finish::get();
    Window w;
    w.view->showPage (MainView::Page::settings);
    auto& page = w.view->getSettingsPage();
    const auto lit = [&] (Finish::Type type)
    {
        return page.getFinishButton ((int) type).findColour (juce::TextButton::textColourOffId) == ParagonColours::accent;
    };
    for (const auto type : { Finish::Type::pearlWhite, Finish::Type::pearlBlack, Finish::Type::pearlWhiteNeon })
    {
        auto& button = page.getFinishButton ((int) type);
        CHECK (button.isVisible());
        CHECK (! button.getBounds().isEmpty());
        CHECK (page.getLocalBounds().contains (button.getBounds()));
        Finish::set (type, false);   // (what the button does, but not saved: a test mustn't change the computer's setting)
        CHECK (Finish::get() == type);
        CHECK (Finish::neonRings() == (type != Finish::Type::pearlWhite));
        CHECK (Finish::isBlack() == (type == Finish::Type::pearlBlack));
        for (const auto other : { Finish::Type::pearlWhite, Finish::Type::pearlBlack, Finish::Type::pearlWhiteNeon })
            CHECK (lit (other) == (other == type));
    }
    // The three buttons don't overlap.
    CHECK (! page.getFinishButton (0).getBounds().intersects (page.getFinishButton (1).getBounds()));
    CHECK (! page.getFinishButton (0).getBounds().intersects (page.getFinishButton (2).getBounds()));
    CHECK (! page.getFinishButton (1).getBounds().intersects (page.getFinishButton (2).getBounds()));
    Finish::set (before, false);
}

TEST_CASE ("YOUR ART: a picture of your own loaded for the preset's bank shows on the faceplate and behind the list under CUSTOM; REMOVE puts the built-in one back", "[ui]")
{
    // (1.57.0, the owner's ask) The Artwork folder in a temporary place, never the real one.
    juce::TemporaryFile temp;
    const auto folder = temp.getFile();
    folder.createDirectory();
    customart::setFolderForTest (folder);
    struct Restore { ~Restore() { customart::setFolderForTest ({}); Finish::setArtStyle (Finish::ArtStyle::grid, false); } } restore;

    // A plain green picture, as a JPEG and a PNG to choose from.
    const auto write = [&] (const juce::String& name, juce::Colour colour, int w, int h)
    {
        juce::Image image (juce::Image::RGB, w, h, true);
        juce::Graphics (image).fillAll (colour);
        const auto f = folder.getSiblingFile (name);
        f.deleteFile();
        juce::FileOutputStream out (f);
        juce::PNGImageFormat png;
        REQUIRE (png.writeImageToStream (image, out));
        return f;
    };
    const auto green = write ("pr7k-test-face.png", juce::Colour (0xff10c020), 2130, 428);
    const auto blue = write ("pr7k-test-tall.png", juce::Colour (0xff1020c0), 1100, 1260);
    const auto junk = folder.getSiblingFile ("pr7k-test-junk.png");
    junk.replaceWithText ("not a picture");

    Finish::setFaceArtwork (true, false);
    // The loaded picture's own colour (a built-in picture never fills a spot with exactly this flat green).
    const auto isGreen = [] (juce::Colour c) { return std::abs (c.getRed() - 0x10) < 10 && std::abs (c.getGreen() - 0xc0) < 10 && std::abs (c.getBlue() - 0x20) < 10; };
    Window w;
    w.view->setRackShownForTest (false);
    const RigLibrary::Entry* slingblade = nullptr;
    for (const auto& entry : w.processor.getRigLibrary().getEntries())
        if (entry.isFactory && Rig::bankName (entry.rig.bank) == "SLINGBLADE")
        {
            slingblade = &entry;
            break;
        }
    REQUIRE (slingblade != nullptr);
    const auto bank = slingblade->rig.bank;
    w.processor.loadRig (*slingblade);
    Finish::setArtStyle (Finish::ArtStyle::grid, false);
    w.view->showPage (MainView::Page::settings);
    auto& page = w.view->getSettingsPage();

    // A file that isn't a picture is refused, and nothing changes.
    juce::String error;
    CHECK_FALSE (customart::install (bank, true, junk, error));
    CHECK (error.contains ("couldn't be read"));
    CHECK (customart::fileFor (bank, true) == juce::File());

    // LOAD: copied into the Artwork folder under the bank's name, ART STYLE switched to CUSTOM.
    page.chooseArtForTest = [&] (bool wide) { return wide ? green : blue; };
    page.getArtLoadButton (true).onClick();
    page.getArtLoadButton (false).onClick();
    CHECK (Finish::artStyle() == Finish::ArtStyle::custom);
    CHECK (customart::fileFor (bank, true) == folder.getChildFile ("SLINGBLADE faceplate.png"));
    CHECK (customart::fileFor (bank, false) == folder.getChildFile ("SLINGBLADE tall.png"));
    green.deleteFile();   // (kept by its copy)
    CHECK (isGreen (RigBrowser::wideArtworkFor (bank).getPixelAt (1000, 200)));
    CHECK (RigBrowser::artworkFor (bank).getPixelAt (500, 600).getBlue() > 150);
    // Another bank keeps its own pictures.
    CHECK_FALSE (isGreen (RigBrowser::wideArtworkFor (Rig::numBanks).getPixelAt (1000, 200)));

    // The faceplate shows it.
    w.view->showPage (MainView::Page::synth);
    w.view->refreshRigForTest();
    auto& grid = w.view->getFace().getGrid();
    for (int tick = 0; tick < 8; ++tick)
        grid.updateForTest();
    const auto shot = grid.createComponentSnapshot (grid.getLocalBounds());
    const auto centre = shot.getPixelAt (shot.getWidth() / 2, shot.getHeight() / 3);
    CHECK (centre.getGreen() > centre.getRed() + 40);

    // GRID: the built-in picture again (the file kept for CUSTOM).
    Finish::setArtStyle (Finish::ArtStyle::grid, false);
    CHECK_FALSE (isGreen (RigBrowser::wideArtworkFor (bank).getPixelAt (1000, 200)));
    CHECK (customart::fileFor (bank, true).existsAsFile());

    // REMOVE: both gone; under CUSTOM SLINGBLADE shows its built-in painted faceplate again.
    Finish::setArtStyle (Finish::ArtStyle::custom, false);
    w.view->showPage (MainView::Page::settings);
    page.getRemoveArtButton().onClick();
    CHECK (customart::fileFor (bank, true) == juce::File());
    CHECK (customart::fileFor (bank, false) == juce::File());
    CHECK (RigBrowser::wideArtworkFor (bank).isValid());
    CHECK_FALSE (isGreen (RigBrowser::wideArtworkFor (bank).getPixelAt (1000, 200)));

    // Banks A-E can have their own too (they have no built-in pictures).
    CHECK_FALSE (RigBrowser::wideArtworkFor (0).isValid());
    REQUIRE (customart::install (0, true, blue, error));
    CHECK (RigBrowser::wideArtworkFor (0).isValid());
    blue.deleteFile();
    junk.deleteFile();
}

TEST_CASE ("YOUR ART's FOLDER: pictures named for a bank in the chosen folder show by themselves under CUSTOM, found again when added by hand", "[ui]")
{
    // (1.58.0, the owner's ask) Two temporary folders: the stand-in Artwork folder and a folder of your own.
    juce::TemporaryFile tempArtwork, tempMine;
    const auto artwork = tempArtwork.getFile();
    const auto mine = tempMine.getFile();
    artwork.createDirectory();
    mine.createDirectory();
    customart::setFolderForTest (artwork);
    struct Restore { ~Restore() { customart::setChosenFolder ({}); customart::setFolderForTest ({}); Finish::setArtStyle (Finish::ArtStyle::grid, false); } } restore;

    const auto write = [] (const juce::File& f, juce::Colour colour)
    {
        juce::Image image (juce::Image::RGB, 2130, 428, true);
        juce::Graphics (image).fillAll (colour);
        f.deleteFile();
        juce::FileOutputStream out (f);
        juce::PNGImageFormat png;
        REQUIRE (png.writeImageToStream (image, out));
    };
    const auto isGreen = [] (juce::Colour c) { return std::abs (c.getRed() - 0x10) < 10 && std::abs (c.getGreen() - 0xc0) < 10 && std::abs (c.getBlue() - 0x20) < 10; };
    int bank = -1;
    for (int b = Rig::numBanks; b < Rig::numBanksWithExpansions(); ++b)
        if (Rig::bankName (b) == "SLINGBLADE")
            bank = b;
    REQUIRE (bank >= 0);

    // In your folder before it's chosen, under a loose spelling of the name.
    write (mine.getChildFile ("slingblade_Faceplate.png"), juce::Colour (0xff10c020));

    Window w;
    w.view->showPage (MainView::Page::settings);
    auto& page = w.view->getSettingsPage();
    CHECK (customart::fileFor (bank, true) == juce::File());

    // FOLDER...: chosen, it's where pictures are looked for, ART STYLE goes to CUSTOM, the picture shows.
    page.chooseArtFolderForTest = [&] { return mine; };
    page.getArtFolderButton().onClick();
    CHECK (customart::folder() == mine);
    CHECK (Finish::artStyle() == Finish::ArtStyle::custom);
    CHECK (customart::fileFor (bank, true) == mine.getChildFile ("slingblade_Faceplate.png"));
    CHECK (isGreen (RigBrowser::wideArtworkFor (bank).getPixelAt (1000, 200)));

    // A picture added by hand while PR7-K is open: the next look at the folder finds it and tells the windows.
    CHECK_FALSE (customart::rescan());
    const auto before = customart::version();
    write (mine.getChildFile ("SLINGBLADE tall.PNG"), juce::Colour (0xff1020c0));
    CHECK (customart::rescan());
    CHECK (customart::version() != before);
    CHECK (customart::fileFor (bank, false) == mine.getChildFile ("SLINGBLADE tall.PNG"));
    CHECK (RigBrowser::artworkFor (bank).getPixelAt (500, 200).getBlue() > 150);

    // Your folder gone (an unplugged drive): the Artwork folder meanwhile, and it says so.
    mine.deleteRecursively();
    CHECK (customart::chosenFolderMissing());
    CHECK (customart::folder() == artwork);
    CHECK (customart::fileFor (bank, true) == juce::File());

    // Back to the Artwork folder.
    page.chooseArtFolderForTest = [] { return juce::File(); };
    page.getArtFolderButton().onClick();
    CHECK (customart::chosenFolder() == juce::File());
    CHECK_FALSE (customart::chosenFolderMissing());
}

TEST_CASE ("1.68.1: the PRESETS page opens on the preset playing, its bank shown and the preset selected in view", "[ui]")
{
    // The owner: on Reaper's Fury (SLINGBLADE's first), the PRESETS tab or the front panel's screen opened the page
    // at its first bank, as if the plugin had just opened.
    Window w;
    auto& browser = w.view->getRigBrowser();
    auto& library = w.processor.getRigLibrary();
    for (const auto* key : { "Big Rumours", "Brass Requiem" })
    {
        INFO (key);
        const auto* entry = library.findFactory (key);
        REQUIRE (entry != nullptr);
        const auto bank = entry->rig.bank;
        const auto factoryKey = entry->factoryKey;
        w.view->showPage (MainView::Page::synth);
        w.processor.loadRig (*entry);
        w.view->refreshRigForTest();
        w.view->showPage (MainView::Page::presets);
        CHECK (browser.getBankShown() == bank);
        REQUIRE (browser.getSelectedRowEntry() != nullptr);
        CHECK (browser.getSelectedRowEntry()->factoryKey == factoryKey);
        CHECK (browser.isSelectedRowInView());
    }
    // A late preset of a long bank (scrolled down to it), and a favourites filter that would hide it is set aside.
    const RigLibrary::Entry* last = nullptr;
    for (const auto& entry : library.getEntries())
        if (entry.isFactory && entry.rig.bank == library.findFactory ("Big Rumours")->rig.bank)
            last = &entry;
    REQUIRE (last != nullptr);
    const auto lastKey = last->factoryKey;
    browser.showFilter (1, -1);   // FAVOURITES, ALL BANKS
    w.view->showPage (MainView::Page::synth);
    w.processor.loadRig (*last);
    w.view->refreshRigForTest();
    w.view->showPage (MainView::Page::presets);
    REQUIRE (browser.getSelectedRowEntry() != nullptr);
    CHECK (browser.getSelectedRowEntry()->factoryKey == lastKey);
    CHECK (browser.isSelectedRowInView());
}

TEST_CASE ("1.68.1: an expansion preset's details tell its bank's story, then its macros, without the Needs line", "[ui]")
{
    for (int bank = Rig::numBanks; bank < Rig::numBanksWithExpansions(); ++bank)
    {
        INFO (Rig::bankName (bank));
        CHECK (RigBrowser::bankStory (bank).length() > 200);
    }
    CHECK (RigBrowser::bankStory (0).isEmpty());   // banks A-E: your own notes
    CHECK (RigBrowser::macrosOf ("A sound. Needs Zampler's X: its folder \"X\" (without it, silent). MACROS: ECHO (more), SPACE.")
           == "MACROS: ECHO (more), SPACE.");
    CHECK (RigBrowser::macrosOf ("A piano. MACRO 1 ROOM makes it bigger; MACRO 2 SPACE. Needs the Salamander (free; about 742 MB, once).")
           == "MACRO 1 ROOM makes it bigger; MACRO 2 SPACE.");
    CHECK (RigBrowser::macrosOf ("No macros here.").isEmpty());
}
