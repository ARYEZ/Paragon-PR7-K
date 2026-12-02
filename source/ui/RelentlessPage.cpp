#include "RelentlessPage.h"

#include "dsp/synth/Relentless.h"
#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
}

RelentlessDisplay::RelentlessDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("The machine's march: the held notes struck again in a limping pattern locked to the bar. The plates are "
                "two cycles of 16 steps; the raised ones are the pattern's strikes (the landings tallest), lit as AMOUNT "
                "brings them in; the step struck now flashes, and the eye flares with every strike.");
    startTimerHz (30);
}

void RelentlessDisplay::timerCallback()
{
    const auto strikes = processor.getRelentlessStrikes();
    if (strikes != shownStrikes)
    {
        shownStrikes = strikes;
        flash = 1.0f;
    }
    else
        flash = juce::jmax (0.0f, flash - 0.1f);
    repaint();
}

void RelentlessDisplay::paint (juce::Graphics& g)
{
    namespace rl = synth::relentless;
    const auto bounds = getLocalBounds().toFloat();
    const auto settings = processor.getRelentlessSettings();
    const auto live = settings.playing();
    const auto tiers = settings.on ? settings.tiers() : 0;
    const auto step = live ? processor.getRelentlessStep() : -1;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff070304));
    g.fillRoundedRectangle (view, 6.0f);

    // The top bar: the pattern and the settings.
    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! settings.on ? juce::String ("OFF")
                              : rl::patternNames[settings.pattern] + "   STEP " + rl::divisionNames[settings.division]
                                    + (tiers == 0 ? juce::String ("   STANDING BY") : tiers == 1 ? juce::String ("   LANDINGS") : tiers == 2 ? juce::String ("   LANDINGS + PUSH") : juce::String ("   FULL MARCH")),
                bar, juce::Justification::centredLeft, false);
    g.drawText ("ACCENT " + juce::String (juce::roundToInt (100.0f * settings.accent)) + "%   LIFT "
                    + juce::String (juce::roundToInt (100.0f * settings.lift)) + "%", bar, juce::Justification::centredRight, false);

    // The eye: a red slit in a dark steel brow, flaring with each strike.
    auto scene = view.reduced (14.0f, 0.0f).withTrimmedTop (32.0f).withTrimmedBottom (96.0f);
    {
        const auto glow = live ? 0.3f + 0.7f * flash : settings.on ? 0.12f : 0.04f;
        const auto c = scene.getCentre();
        const auto w = juce::jmin (scene.getWidth() * 0.5f, scene.getHeight() * 2.4f);
        const auto brow = juce::Rectangle<float> (w, w * 0.32f).withCentre (c);
        g.setGradientFill (juce::ColourGradient (juce::Colour (0xff2a2427), brow.getCentreX(), brow.getY(),
                                                 juce::Colour (0xff0c0a0b), brow.getCentreX(), brow.getBottom(), false));
        g.fillRoundedRectangle (brow, brow.getHeight() * 0.3f);
        g.setColour (juce::Colour (0xff3e3539));
        g.drawRoundedRectangle (brow, brow.getHeight() * 0.3f, 1.5f);
        for (int side = 0; side < 2; ++side)
        {
            const auto eye = juce::Rectangle<float> (w * 0.26f, w * 0.06f)
                                 .withCentre ({ c.x + (side == 0 ? -1.0f : 1.0f) * w * 0.21f, c.y });
            g.setGradientFill (juce::ColourGradient (red.withAlpha (0.5f * glow), eye.getCentreX(), eye.getCentreY(),
                                                     red.withAlpha (0.0f), eye.getCentreX() + eye.getWidth() * 1.2f, eye.getCentreY(), true));
            g.fillEllipse (eye.expanded (eye.getWidth() * 0.5f, eye.getHeight() * 3.0f));
            g.setColour (red.interpolatedWith (juce::Colours::white, 0.5f * glow * glow).withAlpha (0.25f + 0.75f * glow));
            g.fillRoundedRectangle (eye, eye.getHeight() * 0.5f);
        }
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
        const auto column = juce::Rectangle<float> (lower.getX() + (float) k * cell, lower.getY(), cell, lower.getHeight()).reduced (1.5f, 0.0f);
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
RelentlessPage::RelentlessPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::relentlessOn, "ON", "RELENTLESS on or off: the held notes struck again in a limping march, locked to the bar.");
    make (controls, ParamIDs::relentlessAmount, "AMOUNT", "How much of the march: off at 0, then the landings (to a third), the strike "
                                                          "before each (to two thirds), every strike. FX Relentless > Amount in the matrix.");
    make (controls, ParamIDs::relentlessPattern, "PATTERN", "MARCH: four even strikes and a longer step onto the bar line (3+3+3+3+4). "
                                                            "HEARTBEAT: a lopsided pulse, 3+3+2 twice.");
    make (controls, ParamIDs::relentlessDivision, "STEP", "A step's length: 1/16 (a cycle a bar), 1/8 (two bars), 1/32 (half a bar).");
    make (controls, ParamIDs::relentlessAccent, "ACCENT", "How much softer the strikes off the landings are.");
    make (controls, ParamIDs::relentlessLift, "LIFT", "How far the sound dips just before each strike: high, every strike stands apart "
                                                      "(even on a held pad); low, they only push.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> RelentlessPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void RelentlessPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("RELENTLESS", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: the held notes struck again in a limping march, locked to the bar",
                juce::Rectangle<int> (24, 38, 480, 16), juce::Justification::centredLeft, false);
}

void RelentlessPage::resized()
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
