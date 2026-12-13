#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// ICE AND FIRE's page (1.73.0): a crystal and a flame side by side, the side chosen lit and growing with AMOUNT (the
// crystal frosting over, the flame rising), cracks and pops flashing; a bar from FROZEN to BURNING showing where the
// sound is now; across the top the side, the amount and the cracks or pops so far; under it ON, AMOUNT, SIDE, AIR,
// CRACKLE, TONE and WIDTH.
class IceFireDisplay final : public juce::Component,
                             public juce::SettableTooltipClient,
                             private juce::Timer
{
public:
    explicit IceFireDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;

private:
    void timerCallback() override { repaint(); }
    ParagonX1AudioProcessor& processor;
};

class IceFirePage final : public juce::Component
{
public:
    explicit IceFirePage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    IceFireDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    IceFireDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
