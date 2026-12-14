#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// RESLEEVE's page (1.75.0): the sleeves in turn as four bodies standing in a row (those not in SLEEVES' list dimmed), the
// stack (a glowing disc) in the one now and crossing over as it swaps; the turn's bars along the bottom with the place
// now; across the top the sleeve now, the bars a turn and the swaps so far; under it ON, AMOUNT, SLEEVES, PITCH, TONE,
// GRIT and GLIDE.
class ResleeveDisplay final : public juce::Component,
                           public juce::SettableTooltipClient,
                           private juce::Timer
{
public:
    explicit ResleeveDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;

private:
    void timerCallback() override { repaint(); }
    ParagonX1AudioProcessor& processor;
};

class ResleevePage final : public juce::Component
{
public:
    explicit ResleevePage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    ResleeveDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    ResleeveDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
