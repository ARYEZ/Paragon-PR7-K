#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// CLOSING IN's page (1.51.0): an arena from above under spotlights: YOU at the front, the hunter coming in from its side
// through the cycle, its trail behind it, nearer and brighter as AMOUNT and the cycle bring it; a flash on each strike;
// along the bottom the cycle in beats, the place now lit. Across the top LENGTH, TONE, GROWL, STRIKE, WIDTH; under it ON,
// AMOUNT, LENGTH, TONE, GROWL, STRIKE and WIDTH.
class ClosingInDisplay final : public juce::Component,
                               public juce::SettableTooltipClient,
                               private juce::Timer
{
public:
    explicit ClosingInDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;
    float getFlash() const noexcept { return flash; }

private:
    void timerCallback() override;
    ParagonX1AudioProcessor& processor;
    int shownStrikes = 0;
    float flash = 0.0f;
};

class ClosingInPage final : public juce::Component
{
public:
    explicit ClosingInPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    ClosingInDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    ClosingInDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
