#include "ClosingInPage.h"

#include "dsp/effects/ClosingIn.h"
#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
}

ClosingInDisplay::ClosingInDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("The hunt: YOU at the front of the arena, the hunter coming in from its side as the cycle runs, nearer, "
                "brighter and louder as AMOUNT brings it; it strikes on the cycle's last bar line (the flash) and starts "
                "far off again from the other side.");
    startTimerHz (30);
}

void ClosingInDisplay::timerCallback()
{
    const auto strikes = processor.getClosingIn().getStrikes();
    if (strikes != shownStrikes)
    {
        shownStrikes = strikes;
        flash = 1.0f;
    }
    else
        flash = juce::jmax (0.0f, flash - 0.06f);
    repaint();
}

void ClosingInDisplay::paint (juce::Graphics& g)
{
    using C = effects::ClosingIn;
    const auto& fx = processor.getClosingIn();
    const auto settings = processor.getClosingInSettings();
    const auto amount = settings.on ? fx.getAmount() : 0.0f;
    const auto place = fx.getPlace();
    const auto nearness = C::nearnessAt (place);
    const auto side = (float) fx.getSide();
    const auto bounds = getLocalBounds().toFloat();

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff070304));
    g.fillRoundedRectangle (view, 6.0f);

    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! settings.on ? juce::String ("OFF")
                              : amount < 0.001f ? juce::String ("WAITING IN THE WINGS")
                                                : "THE HUNTER  " + juce::String (juce::roundToInt (100.0f * nearness * amount)) + "% NEAR",
                bar, juce::Justification::centredLeft, false);
    g.drawText ("CYCLE " + C::lengthNames[juce::jlimit (0, C::lengthNames.size() - 1, settings.length)] + "   GROWL "
                    + juce::String (juce::roundToInt (100.0f * settings.growl)) + "%   STRIKE "
                    + juce::String (juce::roundToInt (100.0f * settings.strike)) + "%",
                bar, juce::Justification::centredRight, false);

    // The arena floor: a grid in perspective under three spotlights.
    auto scene = view.reduced (14.0f, 0.0f).withTrimmedTop (32.0f).withTrimmedBottom (40.0f);
    {
        juce::Graphics::ScopedSaveState state (g);
        g.reduceClipRegion (scene.toNearestInt());
        const auto horizon = scene.getY() + scene.getHeight() * 0.18f;
        const auto cx = scene.getCentreX();
        g.setColour (red.withAlpha (0.18f + 0.25f * flash));
        for (int k = -10; k <= 10; ++k)
            g.drawLine (cx + (float) k * scene.getWidth() * 0.02f, horizon, cx + (float) k * scene.getWidth() * 0.14f, scene.getBottom(), 1.0f);
        for (int k = 0; k < 9; ++k)
        {
            const auto t = std::pow ((float) k / 8.0f, 1.8f);
            const auto y = horizon + (scene.getBottom() - horizon) * t;
            g.drawHorizontalLine ((int) y, scene.getX(), scene.getRight());
        }
        for (int k = 0; k < 3; ++k)
        {
            const auto x = scene.getX() + scene.getWidth() * (0.2f + 0.3f * (float) k);
            g.setGradientFill (juce::ColourGradient (orange.withAlpha (0.12f + 0.2f * flash), x, scene.getY(),
                                                     orange.withAlpha (0.0f), x, scene.getBottom(), false));
            juce::Path beam;
            beam.addTriangle (x, scene.getY(), x - scene.getWidth() * 0.12f, scene.getBottom(), x + scene.getWidth() * 0.12f, scene.getBottom());
            g.fillPath (beam);
        }

        // YOU, at the front.
        const juce::Point<float> you (cx, scene.getBottom() - scene.getHeight() * 0.12f);
        const auto youSize = scene.getHeight() * 0.08f;
        g.setColour (juce::Colours::white.withAlpha (0.85f));
        g.fillEllipse (juce::Rectangle<float> (youSize, youSize).withCentre (you));
        g.setFont (juce::FontOptions (10.0f, juce::Font::bold));
        g.drawText ("YOU", juce::Rectangle<float> (60.0f, 14.0f).withCentre (you.translated (0.0f, youSize)), juce::Justification::centred, false);

        // The hunter's path, from its side far back to you, and where it is now.
        const auto width = settings.width;
        const auto pointAt = [&] (float n)
        {
            const juce::Point<float> start (cx + side * width * scene.getWidth() * 0.42f, horizon + scene.getHeight() * 0.04f);
            return start + (you.translated (0.0f, -youSize * 1.2f) - start) * n;
        };
        juce::Path path;
        for (int k = 0; k <= 32; ++k)
        {
            const auto p = pointAt (C::nearnessAt ((double) k / 32.0));
            k == 0 ? path.startNewSubPath (p) : path.lineTo (p);
        }
        g.setColour (pink.withAlpha (settings.on ? 0.35f : 0.12f));
        g.strokePath (path, juce::PathStrokeType (1.2f, juce::PathStrokeType::curved));
        const auto glow = settings.on ? 0.15f + 0.85f * amount * nearness : 0.05f;
        for (int k = 6; k >= 0; --k)
        {
            const auto n = C::nearnessAt (juce::jmax (0.0, (double) place - 0.025 * k));
            const auto p = pointAt (n);
            const auto size = scene.getHeight() * (0.03f + 0.09f * n);
            g.setColour (red.interpolatedWith (orange, n).withAlpha (glow * (k == 0 ? 1.0f : 0.25f / (float) k)));
            g.fillEllipse (juce::Rectangle<float> (size, size).withCentre (p));
        }
        if (flash > 0.0f)
        {
            g.setColour (juce::Colours::white.withAlpha (0.5f * flash));
            g.fillRect (scene);
        }
    }

    // The cycle in beats, the place now lit.
    auto lane = view.reduced (14.0f, 8.0f).removeFromBottom (24.0f);
    const auto beats = (int) C::lengthBeats[(size_t) juce::jlimit (0, 2, settings.length)];
    const auto cell = lane.getWidth() / (float) beats;
    const auto now = juce::jlimit (0, beats - 1, (int) (place * beats));
    g.setFont (juce::FontOptions (9.5f));
    for (int b = 0; b < beats; ++b)
    {
        const auto r = juce::Rectangle<float> (lane.getX() + (float) b * cell, lane.getY(), cell, lane.getHeight()).reduced (1.5f, 4.0f);
        const auto n = C::nearnessAt ((b + 1.0) / beats);
        g.setColour (b == now && settings.on ? juce::Colours::white.withAlpha (0.85f)
                                             : red.interpolatedWith (orange, n).withAlpha (0.2f + 0.6f * n * (settings.on ? 1.0f : 0.3f)));
        g.fillRoundedRectangle (r, 2.0f);
    }
    g.setColour (ParagonColours::textDim);
    g.drawText ("STRIKE", lane.withTrimmedLeft (lane.getWidth() - cell * 2.0f).translated (0.0f, -14.0f), juce::Justification::centredRight, false);
}

//==============================================================================
ClosingInPage::ClosingInPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::closeOn, "ON", "CLOSING IN on or off: a hunter's copy of your sound creeping nearer through each cycle, striking on the bar line.");
    make (controls, ParamIDs::closeAmount, "AMOUNT", "How close the hunter gets and how loud: off at 0. FX Closing In > Amount in the matrix.");
    make (controls, ParamIDs::closeLength, "LENGTH", "How long the hunter takes to close in: 1, 2 or 4 bars, then it strikes on the bar line.");
    make (controls, ParamIDs::closeTone, "TONE", "How muffled the hunter is far off: low, a dull thud behind a wall; high, clearer.");
    make (controls, ParamIDs::closeGrowl, "GROWL", "How hard the hunter's copy is driven as it nears. FX Closing In > Growl in the matrix.");
    make (controls, ParamIDs::closeStrike, "STRIKE", "The hit on the bar line: a boom and a crack, as loud as you're playing. FX Closing In > Strike in the matrix.");
    make (controls, ParamIDs::closeWidth, "WIDTH", "How far to the side the hunter starts (each cycle the other side).");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> ClosingInPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void ClosingInPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("CLOSING IN", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: a hunter's copy of your sound creeping nearer, striking on the bar line",
                juce::Rectangle<int> (24, 38, 480, 16), juce::Justification::centredLeft, false);
}

void ClosingInPage::resized()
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
