#include "BloodrushPage.h"

#include "dsp/synth/Bloodrush.h"
#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
}

BloodrushDisplay::BloodrushDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("The club's rush: the held notes struck again in swung house and rave rhythms, in time with the song. The "
                "lights are two cycles of 16 steps; the raised ones are the pattern's strikes (the first tier tallest, the "
                "swung ones set late), lit as AMOUNT brings them in; the step struck now flashes, and the black sun's "
                "corona flares with every strike.");
    startTimerHz (30);
}

void BloodrushDisplay::timerCallback()
{
    const auto strikes = processor.getBloodrushStrikes();
    if (strikes != shownStrikes)
    {
        shownStrikes = strikes;
        flash = 1.0f;
    }
    else
        flash = juce::jmax (0.0f, flash - 0.1f);
    repaint();
}

void BloodrushDisplay::paint (juce::Graphics& g)
{
    namespace rl = synth::bloodrush;
    const auto bounds = getLocalBounds().toFloat();
    const auto settings = processor.getBloodrushSettings();
    const auto live = settings.playing();
    const auto tiers = settings.on ? settings.tiers() : 0;
    const auto step = live ? processor.getBloodrushStep() : -1;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff070304));
    g.fillRoundedRectangle (view, 6.0f);

    // The top bar: the pattern and the settings.
    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! settings.on ? juce::String ("OFF")
                              : rl::patternNames[settings.pattern] + "   STEP " + rl::divisionNames[settings.division]
                                    + (tiers == 0 ? juce::String ("   WAITING") : tiers == 1 ? juce::String ("   OFFBEATS") : tiers == 2 ? juce::String ("   GROOVE") : juce::String ("   FULL RUSH")),
                bar, juce::Justification::centredLeft, false);
    g.drawText ("SWING " + juce::String (juce::roundToInt (100.0f * settings.swing)) + "%   ACCENT " + juce::String (juce::roundToInt (100.0f * settings.accent)) + "%   LIFT "
                    + juce::String (juce::roundToInt (100.0f * settings.lift)) + "%", bar, juce::Justification::centredRight, false);

    // The black sun: a dark disc in a burning corona that flares with each strike.
    auto scene = view.reduced (14.0f, 0.0f).withTrimmedTop (32.0f).withTrimmedBottom (96.0f);
    {
        const auto glow = live ? 0.3f + 0.7f * flash : settings.on ? 0.12f : 0.04f;
        const auto c = scene.getCentre();
        const auto r = juce::jmin (scene.getHeight() * 0.36f, scene.getWidth() * 0.2f);
        g.setGradientFill (juce::ColourGradient (red.withAlpha (0.55f * glow), c.x, c.y, red.withAlpha (0.0f), c.x + r * (1.6f + 0.8f * glow), c.y, true));
        g.fillEllipse (juce::Rectangle<float> (2.0f * r * (1.6f + 0.8f * glow), 2.0f * r * (1.6f + 0.8f * glow)).withCentre (c));
        for (int k = 0; k < 48; ++k)
        {
            const auto a = juce::MathConstants<float>::twoPi * (float) k / 48.0f;
            const auto length = r * (0.25f + 0.35f * glow * (0.6f + 0.4f * std::sin (7.0f * a)));
            const auto colour = pink.interpolatedWith (orange, 0.5f + 0.5f * std::cos (a));
            g.setColour (colour.withAlpha (0.2f + 0.6f * glow));
            g.drawLine (c.x + r * 1.02f * std::cos (a), c.y + r * 1.02f * std::sin (a),
                        c.x + (r + length) * std::cos (a), c.y + (r + length) * std::sin (a), 1.5f);
        }
        g.setColour (orange.interpolatedWith (juce::Colours::white, 0.4f * glow).withAlpha (0.4f + 0.6f * glow));
        g.drawEllipse (juce::Rectangle<float> (2.0f * r, 2.0f * r).withCentre (c), 2.0f);
        g.setColour (juce::Colour (0xff040002));
        g.fillEllipse (juce::Rectangle<float> (2.0f * r - 3.0f, 2.0f * r - 3.0f).withCentre (c));
    }

    // Two cycles of steps as plates: the pattern's strikes raised by tier (landings tallest), lit when AMOUNT brings
    // their tier in; the step struck now (in the second cycle's place too) flashing white.
    auto lower = view.reduced (14.0f, 8.0f).removeFromBottom (88.0f);
    auto labels = lower.removeFromBottom (16.0f);
    const auto steps = 2 * rl::stepsPerCycle;
    const auto cell = lower.getWidth() / (float) steps;
    for (int k = 0; k < steps; ++k)
    {
        const auto s = k % rl::stepsPerCycle;
        const auto tier = rl::tierOf (settings.pattern, s);
        const auto height = tier == 1 ? 1.0f : tier == 2 ? 0.75f : tier == 3 ? 0.55f : 0.16f;
        const auto late = (k % 2 == 1) ? juce::jlimit (0.0f, 1.0f, settings.swing) / 3.0f : 0.0f;   // swung steps set late
        const auto column = juce::Rectangle<float> (lower.getX() + ((float) k + late) * cell, lower.getY(), cell, lower.getHeight()).reduced (1.5f, 0.0f);
        const auto plate = column.withTop (column.getBottom() - column.getHeight() * height);
        const auto in = tier > 0 && tier <= tiers;
        const auto now = step == s && (k < rl::stepsPerCycle);
        if (now && in)
        {
            g.setColour (juce::Colours::white.withAlpha (0.4f + 0.6f * flash));
            g.fillRoundedRectangle (plate, 2.0f);
        }
        else if (in)
        {
            g.setColour ((tier == 1 ? red : tier == 2 ? pink : orange).withAlpha (k < rl::stepsPerCycle ? 1.0f : 0.6f));
            g.fillRoundedRectangle (plate, 2.0f);
        }
        else
        {
            g.setColour (juce::Colour (tier > 0 ? 0xff2e2427 : 0xff1a1315));
            g.fillRoundedRectangle (plate, 2.0f);
        }
        if (step == s && ! in)
        {
            g.setColour (ParagonColours::textDim);
            g.drawRoundedRectangle (plate, 2.0f, 1.0f);
        }
    }
    // The beats under the plates (a step's length by STEP).
    g.setFont (juce::FontOptions (9.5f));
    g.setColour (ParagonColours::textDim);
    const auto perStep = rl::beatsPerStep (settings.division);
    for (int k = 0; k < steps; ++k)
    {
        const auto beats = (double) k * perStep;
        if (std::abs (beats - std::round (beats)) < 1.0e-9)
        {
            const auto b = (int) std::round (beats);
            g.drawText (b % 4 == 0 ? "BAR " + juce::String (b / 4 + 1) : juce::String (b % 4 + 1),
                        juce::Rectangle<float> (lower.getX() + (float) k * cell, labels.getY(), cell * 4.0f, labels.getHeight()),
                        juce::Justification::centredLeft, false);
        }
    }
}

//==============================================================================
BloodrushPage::BloodrushPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::rushOn, "ON", "BLOODRUSH on or off: the held notes struck again in swung house and rave rhythms, in time with the song.");
    make (controls, ParamIDs::rushAmount, "AMOUNT", "How much of the rush: off at 0, then the offbeats (to 40%), the groove (to 70%), "
                                                    "every strike. FX Bloodrush > Amount in the matrix.");
    make (controls, ParamIDs::rushPattern, "PATTERN", "CLUB: the offbeats, the stab groove, the rolling sixteenths. STAB: the '90s organ-stab "
                                                      "groove. ROLL: the rave's rolling sixteenths. SKIP: a broken two-step.");
    make (controls, ParamIDs::rushDivision, "STEP", "A step's length: 1/16 (a cycle a bar), 1/8 (two bars), 1/32 (half a bar).");
    make (controls, ParamIDs::rushSwing, "SWING", "How late the odd steps fall: up to a third of a step (the house shuffle).");
    make (controls, ParamIDs::rushAccent, "ACCENT", "How much softer the strikes off the first tier are (ghost hits).");
    make (controls, ParamIDs::rushLift, "LIFT", "How far the sound dips just before each strike: high, every strike stands apart "
                                                "(even on a held pad); low, they only push.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> BloodrushPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void BloodrushPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("BLOODRUSH", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: the held notes struck again in swung house and rave rhythms",
                juce::Rectangle<int> (24, 38, 480, 16), juce::Justification::centredLeft, false);
}

void BloodrushPage::resized()
{
    auto area = getLocalBounds().reduced (14, 10);
    auto bar = area.removeFromTop (54);
    bar.removeFromLeft (500);
    back.setBounds (bar.removeFromRight (150).withSizeKeepingCentre (150, 30));
    bar.removeFromRight (20);
    top[0]->setBounds (bar.removeFromLeft (70));
    area.removeFromTop (8);
    auto controlRow = area.removeFromBottom (ParamControl::knobHeight);
    area.removeFromBottom (10);
    display.setBounds (area);
    std::vector<juce::Component*> row;
    for (auto& c : controls)
        row.push_back (c.get());
    SynthPanel::layoutRow (controlRow, row, 96);
}
