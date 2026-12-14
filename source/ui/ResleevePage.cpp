#include "ResleevePage.h"

#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);

    juce::Colour neonAt (float t)
    {
        t = juce::jlimit (0.0f, 1.0f, t);
        return t < 0.5f ? pink.interpolatedWith (red, t * 2.0f) : red.interpolatedWith (orange, (t - 0.5f) * 2.0f);
    }

    // A body: its shape by sleeve (ORIGINAL plain, HEAVY broad, SYNTHETIC tall and thin, SCARRED bent).
    juce::Path bodyFor (int sleeve, juce::Point<float> feet, float size)
    {
        const auto wide = sleeve == 1 ? 1.45f : sleeve == 2 ? 0.75f : 1.0f;
        const auto tall = sleeve == 1 ? 0.88f : sleeve == 2 ? 1.15f : 1.0f;
        const auto lean = sleeve == 3 ? 0.12f * size : 0.0f;
        juce::Path p;
        const auto hip = feet.translated (lean * 0.3f, -size * 0.9f * tall);
        const auto neck = hip.translated (lean, -size * 0.85f * tall);
        const auto head = neck.translated (lean * 0.4f, -size * 0.3f);
        p.addEllipse (juce::Rectangle<float> (size * 0.38f, size * 0.38f).withCentre (head));
        p.startNewSubPath (neck);
        p.lineTo (hip);
        for (const auto side : { -1.0f, 1.0f })
        {
            p.startNewSubPath (neck.translated (side * size * 0.28f * wide, size * 0.05f));
            p.lineTo (neck.translated (side * size * 0.42f * wide, size * 0.75f * tall));
            p.startNewSubPath (neck.translated (-size * 0.28f * wide, size * 0.05f));
            p.lineTo (neck.translated (size * 0.28f * wide, size * 0.05f));
            p.startNewSubPath (hip);
            p.lineTo (feet.translated (side * size * 0.28f * wide, 0.0f));
        }
        if (sleeve == 3)   // the scar
        {
            p.startNewSubPath (neck.translated (-size * 0.12f, size * 0.25f));
            p.lineTo (neck.translated (size * 0.14f, size * 0.42f));
        }
        return p;
    }
}

ResleeveDisplay::ResleeveDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("RESLEEVE: at each turn the same notes jump into a new sleeve: ORIGINAL (your sound), HEAVY (lower and "
                "darker), SYNTHETIC (higher and thinner), SCARRED (driven and damaged). AMOUNT sets how often (every 4, 2 "
                "or 1 bars) and how far each sleeve goes.");
    startTimerHz (30);
}

void ResleeveDisplay::paint (juce::Graphics& g)
{
    using R = effects::Resleeve;
    const auto bounds = getLocalBounds().toFloat();
    const auto s = processor.getResleeveSettings();
    const auto& fx = processor.getResleeve();
    const auto on = s.on;
    const auto count = R::sleevesIn (s.sleeves);
    const auto current = on ? fx.getSleeve() : 0;
    const auto previous = on ? fx.getPrevious() : 0;
    const auto fade = on ? fx.getFade() : 1.0f;
    const auto depth = on ? fx.getDepth() : 0.0f;
    const auto bars = on ? fx.getBarsEvery() : R::barsEvery (s.amount);

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff060405));
    g.fillRoundedRectangle (view, 6.0f);

    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! on ? juce::String ("OFF")
                     : "SLEEVE  " + R::sleeveNames[juce::jlimit (0, R::numSleeves - 1, current)] + "   EVERY "
                           + juce::String (bars) + (bars == 1 ? " BAR" : " BARS"),
                bar, juce::Justification::centredLeft, false);
    g.drawText ("SWAPS " + juce::String (fx.getSwaps()), bar, juce::Justification::centredRight, false);

    auto body = view.reduced (14.0f, 0.0f).withTrimmedTop (34.0f).withTrimmedBottom (12.0f);
    auto track = body.removeFromBottom (40.0f);
    body.removeFromBottom (8.0f);

    // The sleeves in a row, the stack's glow in the one now (crossing from the one before as it swaps).
    const auto slot = body.getWidth() / (float) R::numSleeves;
    const auto size = juce::jmin (body.getHeight() * 0.42f, slot * 0.4f);
    const auto floorY = body.getBottom() - 16.0f;
    auto centreOf = [&] (int k) { return juce::Point<float> (body.getX() + slot * ((float) k + 0.5f), floorY - size * 1.1f); };
    const auto eased = 0.5f - 0.5f * std::cos (juce::MathConstants<float>::pi * fade);
    const auto glowAt = centreOf (previous) + (centreOf (current) - centreOf (previous)) * eased;
    if (on)
    {
        g.setGradientFill (juce::ColourGradient (pink.withAlpha (0.25f + 0.35f * depth), glowAt, pink.withAlpha (0.0f),
                                                 glowAt.translated (size * 1.6f, 0.0f), true));
        g.fillEllipse (juce::Rectangle<float> (size * 3.2f, size * 3.2f).withCentre (glowAt));
    }
    g.setFont (juce::FontOptions (10.0f, juce::Font::bold));
    for (int k = 0; k < R::numSleeves; ++k)
    {
        const auto inUse = k < count;
        const auto lit = on && k == current ? eased : on && k == previous && fade < 1.0f ? 1.0f - eased : 0.0f;
        const auto feet = juce::Point<float> (body.getX() + slot * ((float) k + 0.5f), floorY);
        const auto path = bodyFor (k, feet, size);
        g.setColour (neonAt ((float) k / 3.0f).withAlpha (inUse ? 0.18f + 0.3f * lit : 0.06f));
        g.strokePath (path, juce::PathStrokeType (5.0f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
        g.setColour (! inUse ? juce::Colour (0xff2a1e22) : neonAt ((float) k / 3.0f).withAlpha (0.4f + 0.6f * lit));
        g.strokePath (path, juce::PathStrokeType (2.0f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
        g.setColour (inUse ? (lit > 0.5f ? ParagonColours::text : ParagonColours::textDim) : juce::Colour (0xff3a2a2e));
        g.drawText (R::sleeveNames[k], juce::Rectangle<float> (feet.x - slot * 0.5f, floorY + 2.0f, slot, 13.0f),
                    juce::Justification::centred, false);
    }
    // The stack itself: a small disc moving between bodies.
    if (on)
    {
        const auto stack = glowAt.translated (0.0f, size * 0.15f);
        g.setColour (orange);
        g.fillEllipse (juce::Rectangle<float> (size * 0.22f, size * 0.22f).withCentre (stack));
    }

    // The turn: its bars, the place now.
    auto lane = track.withSizeKeepingCentre (track.getWidth(), 14.0f).translated (0.0f, 6.0f);
    g.setColour (juce::Colour (0xff1c1418));
    g.fillRoundedRectangle (lane, 3.0f);
    g.setFont (juce::FontOptions (9.0f, juce::Font::bold));
    for (int b = 0; b <= bars; ++b)
    {
        const auto x = lane.getX() + lane.getWidth() * (float) b / (float) bars;
        g.setColour (ParagonColours::textDim);
        g.drawVerticalLine ((int) x, lane.getY() - 4.0f, lane.getBottom());
        if (b < bars)
            g.drawText ("BAR " + juce::String (b + 1), juce::Rectangle<float> (x + 4.0f, lane.getBottom() + 1.0f, 60.0f, 11.0f),
                        juce::Justification::centredLeft, false);
    }
    const auto x = lane.getX() + lane.getWidth() * (on ? fx.getTurnPhase() : 0.0f);
    g.setColour (orange.withAlpha (0.35f));
    g.fillEllipse (juce::Rectangle<float> (18.0f, 18.0f).withCentre ({ x, lane.getCentreY() }));
    g.setColour (orange);
    g.fillEllipse (juce::Rectangle<float> (9.0f, 9.0f).withCentre ({ x, lane.getCentreY() }));
}

//==============================================================================
ResleevePage::ResleevePage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::resleeveOn, "ON", "RESLEEVE on or off: the same notes jump into a new sleeve at each turn, in time with the song.");
    make (controls, ParamIDs::resleeveAmount, "AMOUNT", "How often (every 4 bars, then 2, then every bar) and how far each sleeve goes from your sound. At 0 it's untouched. FX Resleeve > Amount in the matrix.");
    make (controls, ParamIDs::resleeveSleeves, "SLEEVES", "How many sleeves take turns: ORIGINAL and HEAVY; then SYNTHETIC; then SCARRED. The first is always your own sound.");
    make (controls, ParamIDs::resleevePitch, "PITCH", "How far HEAVY drops and SYNTHETIC rises: 0 to 12 semitones. FX Resleeve > Pitch in the matrix.");
    make (controls, ParamIDs::resleeveTone, "TONE", "How dark HEAVY is and how thin SYNTHETIC is.");
    make (controls, ParamIDs::resleeveGrit, "GRIT", "SCARRED's damage: drive and a held, crushed edge. FX Resleeve > Grit in the matrix.");
    make (controls, ParamIDs::resleeveGlide, "GLIDE", "How the swap crosses over: 5 ms (a cut) to 250 ms (a blend).");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> ResleevePage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void ResleevePage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("RESLEEVE", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: the same notes jump into a new sleeve at each turn, in time with the song",
                juce::Rectangle<int> (24, 38, 500, 16), juce::Justification::centredLeft, false);
}

void ResleevePage::resized()
{
    auto area = getLocalBounds().reduced (14, 10);
    auto bar = area.removeFromTop (54);
    bar.removeFromLeft (520);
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
    SynthPanel::layoutRow (controlRow, row, 76);
}
