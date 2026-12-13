#include "ZeroGPage.h"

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
}

ZeroGDisplay::ZeroGDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("ZERO G: the cycle runs left to right; the raised part floats (the lows fall away, the sound drifts up and "
                "spreads, the shimmer rises) and on the bar line it lands with a boom and a pump. AMOUNT sets how much of "
                "the cycle floats.");
    startTimerHz (30);
}

void ZeroGDisplay::paint (juce::Graphics& g)
{
    using Z = effects::ZeroG;
    const auto bounds = getLocalBounds().toFloat();
    const auto s = processor.getZeroGSettings();
    const auto& fx = processor.getZeroG();
    const auto on = s.on;
    const auto weightless = on ? fx.getWeightless() : 0.0f;
    const auto phase = on ? fx.getCyclePhase() : 0.0f;
    const auto share = on ? (float) (Z::floatBeats (s.amount, s.cycle) / Z::cycleBeats (s.cycle)) : 0.0f;
    const auto boom = on ? fx.getBoom() : 0.0f;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff060405));
    g.fillRoundedRectangle (view, 6.0f);

    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! on ? juce::String ("OFF")
                     : "WEIGHTLESS " + juce::String (juce::roundToInt (weightless * 100.0f)) + "%   +"
                           + juce::String (fx.getLift(), 1) + " ST",
                bar, juce::Justification::centredLeft, false);
    g.drawText ("LANDINGS " + juce::String (fx.getLandings()), bar, juce::Justification::centredRight, false);

    auto body = view.reduced (14.0f, 0.0f).withTrimmedTop (34.0f).withTrimmedBottom (12.0f);
    auto track = body.removeFromBottom (40.0f);
    body.removeFromBottom (8.0f);

    // The floor, flashing with the boom.
    const auto floorY = body.getBottom();
    g.setColour (neonAt (0.5f).withAlpha (0.25f + 0.6f * boom));
    g.fillRect (body.getX(), floorY - 2.0f, body.getWidth(), 3.0f);
    for (int k = 0; k < 12; ++k)
    {
        const auto x = body.getX() + body.getWidth() * ((float) k + 0.5f) / 12.0f;
        g.setColour (neonAt ((float) k / 11.0f).withAlpha (0.12f + 0.3f * boom));
        g.drawLine (x, floorY, body.getCentreX() + (x - body.getCentreX()) * 0.4f, body.getY() + body.getHeight() * 0.55f, 1.0f);
    }

    // The figure: a dancer rising as the weight goes, the shimmer glowing round it.
    const auto rise = weightless * body.getHeight() * 0.5f;
    const auto size = juce::jmin (body.getHeight() * 0.32f, body.getWidth() * 0.12f);
    const juce::Point<float> centre (body.getCentreX(), floorY - size * 1.1f - rise);
    if (weightless > 0.0f)
    {
        g.setGradientFill (juce::ColourGradient (pink.withAlpha (0.35f * weightless), centre, pink.withAlpha (0.0f),
                                                 centre.translated (size * 2.4f, 0.0f), true));
        g.fillEllipse (juce::Rectangle<float> (size * 4.8f, size * 4.8f).withCentre (centre));
    }
    {
        const auto spread = 0.35f + 0.65f * weightless;   // arms and legs open as it floats
        juce::Path p;
        const auto head = centre.translated (0.0f, -size * 0.7f);
        p.addEllipse (juce::Rectangle<float> (size * 0.36f, size * 0.36f).withCentre (head));
        const auto hip = centre.translated (0.0f, size * 0.35f);
        p.startNewSubPath (head.translated (0.0f, size * 0.18f));
        p.lineTo (hip);
        for (const auto side : { -1.0f, 1.0f })
        {
            p.startNewSubPath (centre.translated (0.0f, -size * 0.25f));
            p.lineTo (centre.translated (side * size * 0.6f, -size * (0.05f + 0.55f * spread)));
            p.startNewSubPath (hip);
            p.lineTo (hip.translated (side * size * (0.15f + 0.35f * spread), size * (0.75f - 0.25f * spread)));
        }
        g.setColour (neonAt (0.5f).withAlpha (0.3f));
        g.strokePath (p, juce::PathStrokeType (5.0f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
        g.setColour (on ? neonAt (0.2f + 0.6f * weightless) : juce::Colour (0xff3a2a2e));
        g.strokePath (p, juce::PathStrokeType (2.0f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
    }

    // The cycle: its bars, the floating part raised, the place now.
    const auto bars = (int) (Z::cycleBeats (s.cycle) / 4.0);
    auto lane = track.withSizeKeepingCentre (track.getWidth(), 14.0f).translated (0.0f, 6.0f);
    g.setColour (juce::Colour (0xff1c1418));
    g.fillRoundedRectangle (lane, 3.0f);
    if (share > 0.0f)
    {
        auto lifted = lane.withLeft (lane.getRight() - lane.getWidth() * share).translated (0.0f, -10.0f);
        g.setGradientFill (juce::ColourGradient (pink.withAlpha (0.5f), lifted.getTopLeft(), orange.withAlpha (0.8f), lifted.getTopRight(), false));
        g.fillRoundedRectangle (lifted, 3.0f);
    }
    g.setFont (juce::FontOptions (9.0f, juce::Font::bold));
    for (int b = 0; b <= bars; ++b)
    {
        const auto x = lane.getX() + lane.getWidth() * (float) b / (float) bars;
        g.setColour (ParagonColours::textDim);
        g.drawVerticalLine ((int) x, lane.getY() - 12.0f, lane.getBottom());
        if (b < bars)
            g.drawText ("BAR " + juce::String (b + 1), juce::Rectangle<float> (x + 4.0f, lane.getBottom() + 1.0f, 60.0f, 11.0f),
                        juce::Justification::centredLeft, false);
    }
    const auto x = lane.getX() + lane.getWidth() * phase;
    g.setColour (orange.withAlpha (0.35f));
    g.fillEllipse (juce::Rectangle<float> (18.0f, 18.0f).withCentre ({ x, lane.getCentreY() - 10.0f * weightless }));
    g.setColour (orange);
    g.fillEllipse (juce::Rectangle<float> (9.0f, 9.0f).withCentre ({ x, lane.getCentreY() - 10.0f * weightless }));
}

//==============================================================================
ZeroGPage::ZeroGPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::zerogOn, "ON", "ZERO G on or off: the sound floats at the end of every cycle and lands on the bar line.");
    make (controls, ParamIDs::zerogAmount, "AMOUNT", "How much of each cycle floats, up to its second half. At 0 it's untouched. FX Zero G > Amount in the matrix.");
    make (controls, ParamIDs::zerogCycle, "CYCLE", "How long each cycle is: 1, 2 or 4 bars, its end floating.");
    make (controls, ParamIDs::zerogRise, "RISE", "How far the sound drifts up as it floats: 0 to 12 semitones by the float's end. FX Zero G > Rise in the matrix.");
    make (controls, ParamIDs::zerogAir, "AIR", "The shimmer: the float an octave up, ringing 2 to 8 s into the landing.");
    make (controls, ParamIDs::zerogDrop, "DROP", "The landing on the bar line: a boom and a pump on each beat of the next bar. FX Zero G > Drop in the matrix.");
    make (controls, ParamIDs::zerogWidth, "WIDTH", "How wide the sound spreads as it floats.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> ZeroGPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void ZeroGPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("ZERO G", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: the sound floats at the end of every cycle and lands on the bar line",
                juce::Rectangle<int> (24, 38, 500, 16), juce::Justification::centredLeft, false);
}

void ZeroGPage::resized()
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
