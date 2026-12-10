#include "SevenSealsPage.h"

#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
}

SevenSealsDisplay::SevenSealsDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("Seven seals, opened one at a time as AMOUNT rises: RUMBLE, DARKNESS, QUAKE, TRUMPETS, CHOIR, STORM, "
                "JUDGMENT. Each opened seal adds its layer to the sound; the last brings thunder on every bar line.");
    startTimerHz (30);
}

void SevenSealsDisplay::timerCallback()
{
    glow += 0.07f;
    if (glow > 1000.0f)
        glow -= 1000.0f;
    repaint();
}

void SevenSealsDisplay::paint (juce::Graphics& g)
{
    using Seals = effects::SevenSeals;
    const auto bounds = getLocalBounds().toFloat();
    const auto settings = processor.getSevenSealsSettings();
    const auto& seals = processor.getSevenSeals();
    const auto amount = settings.on ? settings.amount : 0.0f;   // the seals as set (the knob or the matrix)
    const auto open = settings.on ? Seals::sealsOpen (settings.amount) : 0;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff060405));
    g.fillRoundedRectangle (view, 6.0f);

    // The storm's clouds and the thunder's flash.
    const auto storm = settings.on ? seals.getStormLevel() : 0.0f;
    const auto flash = settings.on ? seals.getThunder() : 0.0f;
    if (storm > 0.0f || flash > 0.0f)
    {
        juce::ColourGradient sky (juce::Colour (0xff2a0a12).withAlpha (0.25f + 0.6f * storm), view.getCentreX(), view.getY(),
                                  juce::Colours::transparentBlack, view.getCentreX(), view.getCentreY(), false);
        g.setGradientFill (sky);
        g.fillRoundedRectangle (view, 6.0f);
        if (flash > 0.0f)
        {
            g.setColour (juce::Colours::white.withAlpha (0.35f * flash));
            g.fillRoundedRectangle (view, 6.0f);
        }
    }

    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! settings.on ? juce::String ("OFF")
                              : juce::String (open) + " OF 7 SEALS OPEN" + (open > 0 ? "   NOW " + Seals::sealNames[open - 1] : juce::String()),
                bar, juce::Justification::centredLeft, false);
    g.drawText ("THUNDER " + juce::String (seals.getStrikes()) + "   LEVEL " + juce::String (seals.getGainDb(), 1) + " DB",
                bar, juce::Justification::centredRight, false);

    // The seals on a scroll.
    auto scroll = view.reduced (30.0f, 0.0f).withTrimmedTop (44.0f).withTrimmedBottom (26.0f);
    g.setColour (juce::Colour (0xff1c1416));
    g.fillRoundedRectangle (scroll, 10.0f);
    g.setColour (juce::Colour (0xff3a2a2e));
    g.drawRoundedRectangle (scroll, 10.0f, 1.2f);
    const auto cell = scroll.getWidth() / (float) Seals::numSeals;
    const auto radius = juce::jmin (cell * 0.32f, scroll.getHeight() * 0.3f);
    for (int k = 0; k < Seals::numSeals; ++k)
    {
        const auto o = Seals::sealOpen (amount, k);
        const auto colour = pink.interpolatedWith (orange, (float) k / (float) (Seals::numSeals - 1));
        const auto centre = juce::Point<float> (scroll.getX() + ((float) k + 0.5f) * cell, scroll.getCentreY() - radius * 0.25f);
        if (o > 0.0f)
        {
            const auto flicker = 0.85f + 0.15f * std::sin (glow * 3.0f + (float) k);
            g.setColour (colour.withAlpha (0.25f * o * flicker));
            g.fillEllipse (juce::Rectangle<float> (radius * 2.9f, radius * 2.9f).withCentre (centre));
            g.setColour (colour.withAlpha (0.4f * o * flicker));
            g.fillEllipse (juce::Rectangle<float> (radius * 2.3f, radius * 2.3f).withCentre (centre));
        }
        // The wax, broken apart as it opens: two halves drifting up and down.
        const auto gap = radius * 0.22f * o;
        juce::Path top, bottom;
        top.addPieSegment (juce::Rectangle<float> (radius * 2.0f, radius * 2.0f).withCentre (centre.translated (0.0f, -gap)),
                           -juce::MathConstants<float>::halfPi, juce::MathConstants<float>::halfPi, 0.0f);
        bottom.addPieSegment (juce::Rectangle<float> (radius * 2.0f, radius * 2.0f).withCentre (centre.translated (0.0f, gap)),
                              juce::MathConstants<float>::halfPi, juce::MathConstants<float>::pi * 1.5f, 0.0f);
        const auto wax = juce::Colour (0xff5a0d18).interpolatedWith (colour, 0.25f + 0.5f * o);
        for (auto* half : { &top, &bottom })
        {
            g.setColour (wax);
            g.fillPath (*half, juce::AffineTransform::rotation (juce::MathConstants<float>::halfPi, centre.x, centre.y));
            g.setColour (colour.withAlpha (0.6f + 0.4f * o));
            g.strokePath (*half, juce::PathStrokeType (1.2f), juce::AffineTransform::rotation (juce::MathConstants<float>::halfPi, centre.x, centre.y));
        }
        g.setFont (juce::FontOptions (radius * 0.9f, juce::Font::bold));
        g.setColour (o > 0.0f ? juce::Colours::white.withAlpha (0.4f + 0.6f * o) : juce::Colour (0xffb08890));
        g.drawText (juce::String (k + 1), juce::Rectangle<float> (radius * 2.0f, radius * 2.0f).withCentre (centre), juce::Justification::centred, false);
        g.setFont (juce::FontOptions (10.0f, juce::Font::bold));
        g.setColour (o > 0.0f ? colour.interpolatedWith (juce::Colours::white, 0.3f) : ParagonColours::textDim);
        g.drawText (Seals::sealNames[k], juce::Rectangle<float> (cell, 16.0f).withCentre ({ centre.x, centre.y + radius * 1.6f }),
                    juce::Justification::centred, false);
    }
    g.setFont (juce::FontOptions (9.5f));
    g.setColour (ParagonColours::textDim);
    g.drawText ("STORM " + juce::String (Seals::stormSeconds (settings.storm), 1) + " S   DARK TO " + juce::String (juce::roundToInt (Seals::darkHz (settings.dark))) + " HZ",
                view.reduced (14.0f, 4.0f).removeFromBottom (16.0f), juce::Justification::centredLeft, false);
}

//==============================================================================
SevenSealsPage::SevenSealsPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::sealsOn, "ON", "SEVEN SEALS on or off: seven stages of the end of the world, opened one at a time by AMOUNT.");
    make (controls, ParamIDs::sealsAmount, "AMOUNT", "How many seals are open: each takes a seventh of the knob, in turn RUMBLE, DARKNESS, "
                                                     "QUAKE, TRUMPETS, CHOIR, STORM, JUDGMENT. FX Seven Seals > Amount in the matrix.");
    make (controls, ParamIDs::sealsDark, "DARKNESS", "How dark the second seal makes the sound: its top falls to 4 kHz, or as low as 500 Hz.");
    make (controls, ParamIDs::sealsQuake, "QUAKE", "How hard the third seal shakes the ground: the pitch wanders and the level trembles.");
    make (controls, ParamIDs::sealsTrumpets, "TRUMPETS", "The fourth seal's herald, a brassy octave above the sound.");
    make (controls, ParamIDs::sealsChoir, "CHOIR", "How much the fifth seal sings the sound, through a choir's vowels. FX Seven Seals > Choir.");
    make (controls, ParamIDs::sealsStorm, "STORM", "The sixth seal's storm: a vast dark space from 3 to 12 seconds, and wind. FX Seven Seals > Storm.");
    make (controls, ParamIDs::sealsThunder, "THUNDER", "The seventh seal's thunder on every bar line, as loud as the music lets it be.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> SevenSealsPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void SevenSealsPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("SEVEN SEALS", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: seven stages of the end of the world, opened one at a time",
                juce::Rectangle<int> (24, 38, 480, 16), juce::Justification::centredLeft, false);
}

void SevenSealsPage::resized()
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
    SynthPanel::layoutRow (controlRow, row, 84);
}
