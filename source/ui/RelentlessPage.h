#pragma once

#include "PluginProcessor.h"
#include "ui/SynthControls.h"

// RELENTLESS's page (1.42.0): the machine's march: two cycles of 16 steps as a row of plates, the pattern's strikes
// raised (the landings tallest), lit as AMOUNT brings their tier in, the step struck now flashing; over them a red
// machine eye that flares with every strike; across the top the pattern, STEP, ACCENT and LIFT; under it ON, AMOUNT,
// PATTERN, STEP, ACCENT and LIFT.
class RelentlessDisplay final : public juce::Component,
                            public juce::SettableTooltipClient,
                            private juce::Timer
{
public:
    explicit RelentlessDisplay (ParagonX1AudioProcessor&);
    void paint (juce::Graphics&) override;
    float getFlash() const noexcept { return flash; }

private:
    void timerCallback() override;
    ParagonX1AudioProcessor& processor;
    int shownStrikes = 0;
    float flash = 0.0f;   // 1 on a strike, fading
};

class RelentlessPage final : public juce::Component
{
public:
    explicit RelentlessPage (ParagonX1AudioProcessor&);
    std::function<void()> onClose;

    void paint (juce::Graphics&) override;
    void resized() override;
    RelentlessDisplay& getDisplay() noexcept { return display; }
    std::vector<ParamControl*> getShownControls();

private:
    RelentlessDisplay display;
    std::vector<std::unique_ptr<ParamControl>> top, controls;
    juce::TextButton back { "BACK TO RACK" };
};
