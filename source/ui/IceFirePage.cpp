#include "IceFirePage.h"

#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24), frost (0xffffd6e2);

    // A six-armed crystal, each arm with two pairs of barbs; `grow` 0 to 1 draws it out from the middle.
    void drawCrystal (juce::Graphics& g, juce::Point<float> centre, float radius, float grow, juce::Colour colour)
    {
        juce::Path p;
        for (int arm = 0; arm < 6; ++arm)
        {
            const auto angle = juce::MathConstants<float>::twoPi * (float) arm / 6.0f - juce::MathConstants<float>::halfPi;
            const juce::Point<float> dir (std::cos (angle), std::sin (angle));
            const auto reach = radius * (0.35f + 0.65f * grow);
            p.startNewSubPath (centre);
            p.lineTo (centre + dir * reach);
            for (const auto at : { 0.45f, 0.72f })
            {
                const auto base = centre + dir * (reach * at);
                const auto barb = reach * (0.82f - at) * 0.9f;
                for (const auto side : { -1.0f, 1.0f })
                {
                    const auto a2 = angle + side * 0.75f;
                    p.startNewSubPath (base);
                    p.lineTo (base + juce::Point<float> (std::cos (a2), std::sin (a2)) * barb);
                }
            }
        }
        g.setColour (colour.withAlpha (0.25f));
        g.strokePath (p, juce::PathStrokeType (6.0f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
        g.setColour (colour);
        g.strokePath (p, juce::PathStrokeType (2.0f, juce::PathStrokeType::curved, juce::PathStrokeType::rounded));
    }

    // A flame: three tongues, taller with `grow`, swaying with `sway`.
    void drawFlame (juce::Graphics& g, juce::Rectangle<float> area, float grow, float sway, float alpha)
    {
        const auto base = juce::Point<float> (area.getCentreX(), area.getBottom());
        for (int tongue = 0; tongue < 3; ++tongue)
        {
            const auto scale = tongue == 0 ? 1.0f : 0.62f;
            const auto offset = (tongue - 1) * area.getWidth() * 0.18f;
            const auto height = area.getHeight() * scale * (0.35f + 0.65f * grow);
            const auto halfWidth = area.getWidth() * 0.22f * scale;
            const auto tip = base.translated (offset + sway * halfWidth * (tongue == 1 ? 1.0f : -0.6f), -height);
            juce::Path f;
            f.startNewSubPath (base.translated (offset - halfWidth, 0.0f));
            f.cubicTo (base.translated (offset - halfWidth * 1.1f, -height * 0.45f), tip.translated (-halfWidth * 0.5f, height * 0.25f), tip);
            f.cubicTo (tip.translated (halfWidth * 0.5f, height * 0.25f), base.translated (offset + halfWidth * 1.1f, -height * 0.45f),
                       base.translated (offset + halfWidth, 0.0f));
            f.closeSubPath();
            const auto colour = tongue == 0 ? red : orange;
            g.setGradientFill (juce::ColourGradient (orange.withAlpha (alpha), base, colour.withAlpha (alpha * 0.25f), tip, false));
            g.fillPath (f);
            g.setColour (pink.withAlpha (alpha * 0.8f));
            g.strokePath (f, juce::PathStrokeType (1.4f));
        }
    }
}

IceFireDisplay::IceFireDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("ICE AND FIRE: the crystal or the flame, whichever side this sound takes, growing as AMOUNT rises; the bar "
                "shows the sound from FROZEN to BURNING. ICE thins the sound, makes it glassy and hangs a frozen cloud "
                "behind it with cracks; FIRE warms, drives and shimmers it with a roar and pops.");
    startTimerHz (30);
}

void IceFireDisplay::paint (juce::Graphics& g)
{
    using I = effects::IceFire;
    const auto bounds = getLocalBounds().toFloat();
    const auto settings = processor.getIceFireSettings();
    const auto& fx = processor.getIceFire();
    const auto heat = settings.on ? fx.getHeat() : 0.0f;
    const auto flash = settings.on ? fx.getFlash() : 0.0f;
    const auto ice = settings.side == 0;
    const auto amount = settings.on ? settings.amount : 0.0f;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff060405));
    g.fillRoundedRectangle (view, 6.0f);

    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! settings.on ? juce::String ("OFF")
                              : I::sideNames[juce::jlimit (0, 1, settings.side)] + "   " + juce::String (juce::roundToInt (amount * 100.0f)) + "%",
                bar, juce::Justification::centredLeft, false);
    g.drawText ((ice ? "CRACKS " : "POPS ") + juce::String (fx.getSparks()), bar, juce::Justification::centredRight, false);

    auto body = view.reduced (14.0f, 0.0f).withTrimmedTop (34.0f).withTrimmedBottom (10.0f);
    auto meter = body.removeFromBottom (34.0f);
    body.removeFromBottom (10.0f);

    // The crystal (left) and the flame (right): the side chosen lit and grown, the other dim.
    auto left = body.removeFromLeft (body.getWidth() * 0.5f).reduced (10.0f);
    auto right = body.reduced (10.0f);
    const auto iceGrow = ice ? amount : 0.0f, fireGrow = ice ? 0.0f : amount;
    {
        const auto centre = left.getCentre();
        const auto radius = juce::jmin (left.getWidth(), left.getHeight()) * 0.45f;
        if (ice && settings.on)
        {
            g.setGradientFill (juce::ColourGradient (pink.withAlpha (0.18f + 0.25f * fx.getCloud()), centre,
                                                     pink.withAlpha (0.0f), centre.translated (radius, 0.0f), true));
            g.fillEllipse (juce::Rectangle<float> (radius * 2.0f, radius * 2.0f).withCentre (centre));
        }
        const auto colour = ice && settings.on ? frost.interpolatedWith (juce::Colours::white, flash * 0.6f) : juce::Colour (0xff3a2a2e);
        drawCrystal (g, centre, radius, iceGrow, colour);
    }
    {
        const auto sway = (float) std::sin (juce::Time::getMillisecondCounter() * 0.004);
        const auto alpha = ! ice && settings.on ? 0.55f + 0.45f * juce::jmin (1.0f, amount + flash * 0.5f) : 0.18f;
        auto flameArea = right.withSizeKeepingCentre (juce::jmin (right.getWidth(), right.getHeight() * 0.8f), right.getHeight() * 0.9f);
        drawFlame (g, flameArea, fireGrow, ! ice && settings.on ? sway * (0.3f + 0.7f * amount) : 0.0f, alpha);
    }

    // FROZEN ... BURNING: where the sound is now.
    g.setFont (juce::FontOptions (9.0f, juce::Font::bold));
    g.setColour (ParagonColours::textDim);
    g.drawText ("FROZEN", meter.removeFromLeft (60.0f), juce::Justification::centredLeft, false);
    g.drawText ("BURNING", meter.removeFromRight (60.0f), juce::Justification::centredRight, false);
    auto track = meter.withSizeKeepingCentre (meter.getWidth(), 8.0f);
    g.setGradientFill (juce::ColourGradient (frost.withAlpha (0.35f), track.getTopLeft(), orange.withAlpha (0.35f), track.getTopRight(), false));
    g.fillRoundedRectangle (track, 4.0f);
    g.setColour (ParagonColours::textDim);
    g.drawVerticalLine ((int) track.getCentreX(), track.getY() - 4.0f, track.getBottom() + 4.0f);
    const auto x = track.getCentreX() + heat * track.getWidth() * 0.5f;
    const auto lit = heat < 0.0f ? frost : orange;
    g.setColour (lit.withAlpha (0.3f));
    g.fillEllipse (juce::Rectangle<float> (22.0f, 22.0f).withCentre ({ x, track.getCentreY() }));
    g.setColour (lit);
    g.fillEllipse (juce::Rectangle<float> (11.0f, 11.0f).withCentre ({ x, track.getCentreY() }));
}

//==============================================================================
IceFirePage::IceFirePage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::icefireOn, "ON", "ICE AND FIRE on or off: the sound freezes or burns as AMOUNT rises.");
    make (controls, ParamIDs::icefireAmount, "AMOUNT", "How far the sound freezes (ICE) or burns (FIRE). At 0 it's untouched. FX Ice And Fire > Amount in the matrix.");
    make (controls, ParamIDs::icefireSide, "SIDE", "ICE: thinner, glassy, a frozen cloud hung behind it and cracking. FIRE: warmer, driven, shimmering in the heat, a roar and pops.");
    make (controls, ParamIDs::icefireAir, "AIR", "ICE: the frozen cloud, how big and how long it rings (3 to 12 s). FIRE: the fire's roar. FX Ice And Fire > Air in the matrix.");
    make (controls, ParamIDs::icefireCrackle, "CRACKLE", "ICE: ice cracking, up to 8 a second. FIRE: burning wood's pops, up to 25 a second. They follow your level. FX Ice And Fire > Crackle in the matrix.");
    make (controls, ParamIDs::icefireTone, "TONE", "ICE: how thin (the body taken out up to 150-600 Hz). FIRE: how dark (the top from 9 kHz down to 2.5 kHz).");
    make (controls, ParamIDs::icefireWidth, "WIDTH", "How wide the cracks, pops and heat shimmer spread.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> IceFirePage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void IceFirePage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("ICE AND FIRE", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: the sound freezes or burns, each preset taking the side of its place in the world",
                juce::Rectangle<int> (24, 38, 500, 16), juce::Justification::centredLeft, false);
}

void IceFirePage::resized()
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
