#include "DustPage.h"

#include "dsp/synth/Dust.h"
#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
}

DustDisplay::DustDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("Half of everything, on the beat: each point is a note. The share AMOUNT chooses (half at full) turns to "
                "dust on the next WHEN line after it's played, breaking into grains and drifting away over CRUMBLE; the rest "
                "play on. Which notes go is fixed by the note and where it falls, so the same passage loses the same notes.");
    startTimerHz (30);
}

void DustDisplay::timerCallback()
{
    drift += 0.004f + 0.02f * (float) juce::jmin (4, processor.getDustCrumbling());
    if (drift > 1000.0f)
        drift -= 1000.0f;
    repaint();
}

void DustDisplay::paint (juce::Graphics& g)
{
    namespace d = synth::dust;
    const auto bounds = getLocalBounds().toFloat();
    const auto settings = processor.getDustSettings();
    const auto share = settings.on ? settings.share() : 0.0f;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff050405));
    g.fillRoundedRectangle (view, 6.0f);

    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    g.drawText (! settings.on ? juce::String ("OFF")
                              : juce::String (juce::roundToInt (100.0f * share)) + "% OF NOTES GO   WHEN " + d::divisionNames[settings.division]
                                    + "   CRUMBLE " + juce::String (d::crumbleSeconds (settings.crumble), 2) + " S",
                bar, juce::Justification::centredLeft, false);
    g.drawText ("CHOSEN " + juce::String (processor.getDustChosen()) + "   CRUMBLING " + juce::String (processor.getDustCrumbling())
                    + "   GONE " + juce::String (processor.getDustGone()),
                bar, juce::Justification::centredRight, false);

    // A hundred notes on a grid; those whose fixed hash falls under the share drift right as ash.
    auto field = view.reduced (24.0f, 0.0f).withTrimmedTop (40.0f).withTrimmedBottom (20.0f);
    const int columns = 20, rows = 5;
    const auto cw = field.getWidth() / (float) columns, ch = field.getHeight() / (float) rows;
    const auto grainSize = 1.0f + 3.0f * settings.grain;
    for (int r = 0; r < rows; ++r)
        for (int c = 0; c < columns; ++c)
        {
            const auto k = r * columns + c;
            const auto centre = juce::Point<float> (field.getX() + ((float) c + 0.5f) * cw, field.getY() + ((float) r + 0.5f) * ch);
            const auto colour = pink.interpolatedWith (orange, (float) c / (float) (columns - 1));
            const auto gone = (float) d::hashOf (k, 7) < share;
            if (! gone)
            {
                g.setColour (colour.withAlpha (0.18f));
                g.fillEllipse (juce::Rectangle<float> (16.0f, 16.0f).withCentre (centre));
                g.setColour (colour.interpolatedWith (juce::Colours::white, 0.3f));
                g.fillEllipse (juce::Rectangle<float> (5.0f, 5.0f).withCentre (centre));
                continue;
            }
            // Ash: flecks streaming right and up from where the note was, fading as they go.
            g.setColour (juce::Colour (0xff3a3236));
            g.drawEllipse (juce::Rectangle<float> (5.0f, 5.0f).withCentre (centre), 0.8f);
            for (int f = 0; f < 6; ++f)
            {
                auto t = std::fmod (drift * (0.6f + 0.1f * (float) f) + (float) d::hashOf (k, 100 + f), 1.0f);
                const auto x = centre.x + t * cw * 2.2f;
                const auto y = centre.y - t * ch * 0.5f + std::sin ((t + (float) f) * 9.0f) * 3.0f;
                g.setColour (juce::Colour (0xff9a8c90).interpolatedWith (red, 0.25f).withAlpha (0.7f * (1.0f - t)));
                g.fillRect (juce::Rectangle<float> (grainSize, grainSize).withCentre ({ x, y }));
            }
        }
    g.setFont (juce::FontOptions (9.5f));
    g.setColour (ParagonColours::textDim);
    g.drawText ("ASH " + juce::String (juce::roundToInt (100.0f * settings.ash)) + "%   GRAIN " + juce::String (juce::roundToInt (100.0f * settings.grain)) + "%",
                view.reduced (14.0f, 4.0f).removeFromBottom (16.0f), juce::Justification::centredLeft, false);
}

//==============================================================================
DustPage::DustPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::dustOn, "ON", "DUST on or off: a share of the notes you play crumble away to dust, in time with the song.");
    make (controls, ParamIDs::dustAmount, "AMOUNT", "How many notes go: none at 0, half of them at full. Which ones is fixed by the note "
                                                    "and where it falls. FX Dust > Amount in the matrix.");
    make (controls, ParamIDs::dustWhen, "WHEN", "The grid line a chosen note crumbles on: the next 1/4, 1/2, bar or two bars after it's played.");
    make (controls, ParamIDs::dustCrumble, "CRUMBLE", "How long a chosen note takes to fall to nothing: 0.2 to 6 seconds.");
    make (controls, ParamIDs::dustGrain, "GRAIN", "What it breaks into: fine sand to coarse chunks.");
    make (controls, ParamIDs::dustAsh, "ASH", "The fine crackle of ash it leaves as it goes.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> DustPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void DustPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("DUST", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: a share of the notes crumble to dust, in time with the song",
                juce::Rectangle<int> (24, 38, 480, 16), juce::Justification::centredLeft, false);
}

void DustPage::resized()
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
