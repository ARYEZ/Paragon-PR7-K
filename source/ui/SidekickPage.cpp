#include "SidekickPage.h"

#include "ui/DockPanels.h"
#include "ui/ParagonLookAndFeel.h"

namespace
{
    const juce::Colour pink (0xffff2d6e), red (0xffff2a2e), orange (0xffff6a24);
}

SidekickDisplay::SidekickDisplay (ParagonX1AudioProcessor& p) : processor (p)
{
    setTooltip ("SIDEKICK's line: 16 sixteenths, each step on one of the notes you hold (the lowest first), higher for an "
                "octave up, bright for an accent, joined to the next for a slide. AMOUNT brings the steps in, strongest first.");
    startTimerHz (30);
}

void SidekickDisplay::paint (juce::Graphics& g)
{
    using K = effects::Sidekick;
    const auto bounds = getLocalBounds().toFloat();
    const auto settings = processor.getSidekickSettings();
    const auto& kick = processor.getSidekick();
    const auto tiers = settings.on ? K::tiersAt (settings.amount) : 0;

    auto view = bounds.reduced (2.0f);
    g.setColour (juce::Colour (0xff060405));
    g.fillRoundedRectangle (view, 6.0f);

    int in = 0;
    for (int k = 0; k < K::numSteps; ++k)
        if (const auto& st = K::stepOf (settings.pattern, k); st.note >= 0 && st.tier <= tiers)
            ++in;
    auto bar = view.reduced (14.0f, 6.0f).removeFromTop (22.0f);
    g.setFont (juce::FontOptions (11.0f, juce::Font::bold));
    g.setColour (ParagonColours::text);
    const auto note = kick.getNote();
    g.drawText (! settings.on ? juce::String ("OFF")
                              : juce::String (in) + " OF 16 STEPS IN   " + K::patternNames[juce::jlimit (0, 3, settings.pattern)]
                                    + (note >= 0.0f && kick.getLevel() > 0.01f ? "   NOW " + juce::MidiMessage::getMidiNoteName (juce::roundToInt (note), true, true, 4) : juce::String()),
                bar, juce::Justification::centredLeft, false);
    g.drawText ("NOTES " + juce::String (kick.getNotesPlayed()), bar, juce::Justification::centredRight, false);

    auto lane = view.reduced (20.0f, 0.0f).withTrimmedTop (40.0f).withTrimmedBottom (28.0f);
    const auto cell = lane.getWidth() / (float) K::numSteps;
    const auto playing = settings.on ? kick.getStep() : -1;
    for (int k = 0; k < K::numSteps; ++k)
    {
        const auto& st = K::stepOf (settings.pattern, k);
        const auto x = lane.getX() + (float) k * cell;
        const auto box = juce::Rectangle<float> (x + 2.0f, lane.getY(), cell - 4.0f, lane.getHeight());
        g.setColour (juce::Colour (k % 4 == 0 ? 0xff1c1214 : 0xff120c0e));
        g.fillRoundedRectangle (box, 3.0f);
        if (st.note >= 0)
        {
            const auto lit = st.tier <= tiers;
            const auto colour = pink.interpolatedWith (orange, (float) k / (float) (K::numSteps - 1));
            const auto height = 0.25f + 0.18f * (float) juce::jmin (st.note, 2) + (st.up ? 0.35f : 0.0f);
            const auto block = box.withTrimmedTop (box.getHeight() * (1.0f - height)).reduced (3.0f, 0.0f).withHeight (box.getHeight() * 0.12f);
            g.setColour (lit ? colour.withAlpha (st.accent ? 1.0f : 0.65f) : juce::Colour (0xff3a2a2e));
            g.fillRoundedRectangle (block, 2.0f);
            if (st.accent)
            {
                g.setColour (lit ? juce::Colours::white.withAlpha (0.8f) : ParagonColours::textDim);
                g.fillEllipse (juce::Rectangle<float> (5.0f, 5.0f).withCentre ({ box.getCentreX(), box.getBottom() - 10.0f }));
            }
            if (st.slide)
            {
                g.setColour (lit ? colour.withAlpha (0.8f) : juce::Colour (0xff3a2a2e));
                g.drawLine (block.getRight(), block.getCentreY(), block.getRight() + 7.0f, block.getCentreY(), 2.0f);
            }
        }
        if (k == playing)
        {
            g.setColour (juce::Colours::white.withAlpha (0.7f));
            g.drawRoundedRectangle (box, 3.0f, 1.5f);
        }
    }
    g.setFont (juce::FontOptions (9.5f));
    g.setColour (ParagonColours::textDim);
    g.drawText ("CUTOFF " + juce::String (juce::roundToInt (K::cutoffHz (settings.cutoff))) + " HZ   DECAY " + juce::String (juce::roundToInt (K::decaySeconds (settings.decay) * 1000.0f))
                    + " MS   OCTAVE " + K::octaveNames[juce::jlimit (0, 3, settings.octave)],
                view.reduced (14.0f, 4.0f).removeFromBottom (16.0f), juce::Justification::centredLeft, false);
}

//==============================================================================
SidekickPage::SidekickPage (ParagonX1AudioProcessor& p) : display (p)
{
    auto& state = p.getParameters();
    const auto make = [&state] (auto& list, const char* id, const juce::String& label, const juce::String& tip)
    {
        list.push_back (std::make_unique<ParamControl> (state, id, label, tip));
    };
    make (top, ParamIDs::kickOn, "ON", "SIDEKICK on or off: an acid line in sixteenths on the notes you hold, in time with the song.");
    make (controls, ParamIDs::kickAmount, "AMOUNT", "How much of the line plays: the strongest steps first, all 16 at the top. FX Sidekick > Amount in the matrix.");
    make (controls, ParamIDs::kickPattern, "PATTERN", "The line: CLASSIC squelch with rests and jumps, ROLLING sixteenths, BOUNCE on the offbeats, relentless MACHINE.");
    make (controls, ParamIDs::kickOctave, "OCTAVE", "Where the line sits against your notes: two octaves down to one up.");
    make (controls, ParamIDs::kickWave, "WAVE", "The line's voice: a saw or a square.");
    make (controls, ParamIDs::kickCutoff, "CUTOFF", "The filter at rest, 80 Hz to 2.4 kHz. FX Sidekick > Cutoff in the matrix.");
    make (controls, ParamIDs::kickResonance, "RESONANCE", "The squelch: how hard the filter rings. FX Sidekick > Resonance in the matrix.");
    make (controls, ParamIDs::kickEnvelope, "ENVELOPE", "How far each note opens the filter, up to five octaves.");
    make (controls, ParamIDs::kickDecay, "DECAY", "How fast the filter closes after each note, 40 ms to 1.2 s.");
    make (controls, ParamIDs::kickAccent, "ACCENT", "How hard the accented steps bite: brighter and louder.");
    make (controls, ParamIDs::kickLevel, "LEVEL", "The line's level against your sound, -18 to +6 dB.");
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            addAndMakeVisible (*c);
    addAndMakeVisible (display);
    back.onClick = [this] { if (onClose) onClose(); };
    addAndMakeVisible (back);
}

std::vector<ParamControl*> SidekickPage::getShownControls()
{
    std::vector<ParamControl*> result;
    for (auto* list : { &top, &controls })
        for (auto& c : *list)
            result.push_back (c.get());
    return result;
}

void SidekickPage::paint (juce::Graphics& g)
{
    DockStyle::drawPanel (g, getLocalBounds().toFloat());
    g.setFont (juce::FontOptions (15.0f, juce::Font::bold));
    g.setGradientFill (ParagonLookAndFeel::menuHighlight (juce::Rectangle<float> (24.0f, 18.0f, 160.0f, 24.0f)));
    g.drawText ("SIDEKICK", juce::Rectangle<int> (24, 14, 220, 26), juce::Justification::centredLeft, false);
    g.setColour (ParagonColours::textDim);
    g.setFont (juce::FontOptions (10.5f));
    g.drawText ("Signature: a partner's acid line on the notes you hold, in time with the song",
                juce::Rectangle<int> (24, 38, 480, 16), juce::Justification::centredLeft, false);
}

void SidekickPage::resized()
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
