#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// SEVEN SEALS' page (1.64.0): seven wax seals in a row on a scroll, each named; those AMOUNT has opened are broken and
// glowing, the one opening now half broken, its light rising; the storm's level as clouds over them and a flash on each
// thunder strike; across the top the seals open, the one opening and the strikes; under it ON, AMOUNT, DARKNESS,
// QUAKE, TRUMPETS, CHOIR, STORM and THUNDER.
class SevenSealsDisplay final : public juce::Component,
                                public juce::SettableTooltipClient,
                                private juce::Timer
{
public:
    explicit SevenSealsDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;

private:
    void timerCallback() override;
    ParagonX1AudioProcessor& processor;
    float glow = 0.0f;   // the light's flicker
};

class SevenSealsPage final : public juce::Component
{
public:
    explicit SevenSealsPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    SevenSealsDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    SevenSealsDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
