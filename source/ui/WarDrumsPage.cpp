#include "WarDrumsPage.h"

#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
}

WarDrumsDisplay::WarDrumsDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("WAR DRUMS: a drum circle round a fire, each drum glowing as it's struck; below, the pattern's 16 steps a "
                "drum. AMOUNT brings the drums in, strongest first, and brings the circle nearer: louder, brighter, drier.");
    startTimerHz (30);
}

void WarDrumsDisplay::paint (juce::Graphics& g)
{
    using W = effects::WarDrums;
    const auto bounds = getLocalBounds().toFloat();
    const auto settings = processor.getWarDrumsSettings();
    const auto& war = processor.getWarDrums();
    const auto tiers = settings.on ? W::tiersAt (settings.amount) : 0;
    const auto near = settings.on ? war.getNearness() : 0.0f;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff060405));
    g.fillRoundedRectangle (view, 6.0f);

    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    const juce::String stage = tiers == 0 ? "SILENT" : tiers == 1 ? "DISTANT" : tiers == 2 ? "NEARER" : "THE CHASE";
    g.drawText (! settings.on ? juce::String ("OFF")
                              : stage + "   " + W::patternNames[juce::jlimit (0, 3, settings.pattern)] + "   NEAR " + juce::String (juce::roundToInt (near * 100.0f)) + "%",
                bar, juce::Justification::centredLeft, false);
    g.drawText ("STRIKES " + juce::String (war.getStrikes()), bar, juce::Justification::centredRight, false);

    auto body = view.reduced (14.0f, 0.0f).withTrimmedTop (34.0f).withTrimmedBottom (8.0f);
    auto circleArea = body.removeFromLeft (juce::jmin (body.getHeight(), body.getWidth() * 0.36f));
    body.removeFromLeft (14.0f);

    // The circle: a fire in the middle, the six drums round it, the ring drawn in as it comes nearer.
    const auto centre = circleArea.getCentre();
    const auto radius = circleArea.getWidth() * 0.5f * (0.55f + 0.4f * near);
    const auto fire = 0.25f + 0.75f * war.getDrumLevel (0);
    g.setGradientFill (juce::ColourGradient (orange.withAlpha (0.55f * fire), centre, orange.withAlpha (0.0f),
                                             centre.translated (radius * 0.6f, 0.0f), true));
    g.fillEllipse (juce::Rectangle<float> (radius * 1.2f, radius * 1.2f).withCentre (centre));
    g.setColour (red.withAlpha (0.35f + 0.4f * near));
    g.drawEllipse (juce::Rectangle<float> (radius * 1.7f, radius * 1.7f).withCentre (centre), 1.2f);
    for (int d = 0; d < W::numDrums; ++d)
    {
        const auto angle = juce::MathConstants<float>::twoPi * (float) d / (float) W::numDrums - juce::MathConstants<float>::halfPi;
        const auto place = centre.translated (std::cos (angle) * radius * 0.85f, std::sin (angle) * radius * 0.85f);
        const auto size = (d == 0 ? 0.34f : 0.24f) * radius;
        const auto lit = war.getDrumLevel (d);
        const auto colour = pink.interpolatedWith (orange, (float) d / (float) (W::numDrums - 1));
        g.setColour (juce::Colour (0xff1a1012));
        g.fillEllipse (juce::Rectangle<float> (size, size).withCentre (place));
        g.setColour (colour.withAlpha (0.35f + 0.65f * lit));
        g.drawEllipse (juce::Rectangle<float> (size, size).withCentre (place), 1.5f + 2.5f * lit);
        if (lit > 0.05f)
        {
            g.setColour (colour.withAlpha (0.25f * lit));
            g.fillEllipse (juce::Rectangle<float> (size * 1.6f, size * 1.6f).withCentre (place));
        }
    }

    // The pattern: a lane a drum.
    const auto laneHeight = body.getHeight() / (float) W::numDrums;
    const auto labelWidth = 70.0f;
    const auto cell = (body.getWidth() - labelWidth) / (float) W::numSteps;
    const auto playing = settings.on ? war.getStep() : -1;
    g.setFont (juce::FontOptions (9.0f, juce::Font::bold));
    for (int d = 0; d < W::numDrums; ++d)
    {
        const auto y = body.getY() + (float) d * laneHeight;
        g.setColour (ParagonColours::textDim);
        g.drawText (W::drumNames[d], juce::Rectangle<float> (body.getX(), y, labelWidth - 4.0f, laneHeight), juce::Justification::centredLeft, false);
        for (int k = 0; k < W::numSteps; ++k)
        {
            const auto box = juce::Rectangle<float> (body.getX() + labelWidth + (float) k * cell + 1.5f, y + 2.0f, cell - 3.0f, laneHeight - 4.0f);
            g.setColour (juce::Colour (k % 4 == 0 ? 0xff1c1214 : 0xff120c0e));
            g.fillRoundedRectangle (box, 2.0f);
            if (const auto tier = W::tierOf (settings.pattern, d, k); tier > 0)
            {
                const auto in = tier <= tiers;
                const auto colour = pink.interpolatedWith (orange, (float) k / (float) (W::numSteps - 1));
                g.setColour (in ? colour.withAlpha (tier == 1 ? 1.0f : tier == 2 ? 0.75f : 0.5f) : juce::Colour (0xff3a2a2e));
                g.fillRoundedRectangle (box.reduced (2.0f), 2.0f);
            }
            if (k == playing)
            {
                g.setColour (juce::Colours::white.withAlpha (0.6f));
                g.drawRoundedRectangle (box, 2.0f, 1.2f);
            }
        }
    }
}

//==============================================================================
WarDrumsPage::WarDrumsPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::warOn, "ON", "WAR DRUMS on or off: a ritual drum circle under what you play, in time with the song.");
    make (controls, ParamIDs::warAmount, "AMOUNT", "How many drums and how near: distant beats first, then more drums nearer, then the chase. FX War Drums > Amount in the matrix.");
    make (controls, ParamIDs::warPattern, "PATTERN", "The circle's rhythm: slow, heavy RITUAL; a steady MARCH; a running GALLOP; THUNDER, the whole circle at once.");
    make (controls, ParamIDs::warTone, "TONE", "The circle's tuning: the war drum 42 to 80 Hz, the others with it.");
    make (controls, ParamIDs::warSpace, "SPACE", "The jungle's echo: more of it while the circle is far off. FX War Drums > Space in the matrix.");
    make (controls, ParamIDs::warWidth, "WIDTH", "How wide the drums spread across the circle.");
    make (controls, ParamIDs::warLevel, "LEVEL", "The drums against your sound, -18 to +6 dB. They follow your level: silence stays silent. FX War Drums > Level in the matrix.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> WarDrumsPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void WarDrumsPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("WAR DRUMS", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: a ritual drum circle under what you play, coming nearer, in time with the song",
                juce::Rectangle<int> (24, 38, 480, 16), juce::Justification::centredLeft, false);
}

void WarDrumsPage::resized()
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
    SynthPanel::layoutRow (controlRow, row, 76);
}
